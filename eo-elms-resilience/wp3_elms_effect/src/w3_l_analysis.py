"""W3-L analyses 1-2 (wp3_elms_effect/results/w3_l_galileo_supervised_protocol.md, registered 18 December 2026; code
registered by the record entry of 19 December 2026, before any GA or SV statistic).

Products  GA     Galileo base embeddings (w3_l_galileo_extract.py); pre = mean of 2018 and 2019, as every embedding
          SV     task-trained temporal network on the same monthly point inputs (spec below, fixed in the protocol)
          N+GA, N+SV   ΔAI as Addendum 5 section 3 (N = Sentinel-2 indices + NDTI + Sentinel-1)
SV        12 months x 14 channels (10 S2 bands, VV, VH, ERA5 temperature, precipitation), standardised with the training
          fold's channel mean and SD (over its parcels, months and the set's seasons), missing -> 0 plus one indicator
          channel each (28 in); Conv1d(28,64,3)-ReLU-Conv1d(64,64,3)-ReLU-mean over months; pre = mean of the 2018 and
          2019 encodings; pre+post = [pre, 2025]; pre+2020 = [pre, 2020]; linear head to a logit. One network per
          sample x period set x leave-one-region-out fold; Adam lr 1e-3, weight decay 1e-4, batch 256, 30 epochs,
          class-weighted loss (pos_weight = negatives / positives), seed 41, float32. A season with no inputs counts as
          all missing. Training-fold AUC kept for the "not read" rule.
N+SV      per fold: the fold's SV encodings (the set's seasons) appended to N's features, the frame's classifier
          (HistGradientBoosting, 200 iterations, random_state 0, as w3_4_metric.loro_pred) fitted on the training regions.
Frame     dai.samples(), comparison B for options and A for controls; I*; 1,000 paired resamples (seed 29) of parcels
          and of 10 km blocks within held-out regions; ΔAI Holm within each family over the six embeddings
          (AlphaEarth, TESSERA, Presto, OE13 from the cached registered runs; GA, SV).
Router    W3-R unchanged, chain N -> TESSERA -> OlmoEarth v1.3 -> GA -> SV -> abstain. Eligibility for GA: score present
          and not out of range (Step 1's leave-one-region-out Mahalanobis percentile on GA, any period, same threshold);
          SV uses GA's out-of-range flag (same inputs). Extended minus W3-R router, Holm over the six families.
Fresh     W3-Z2 fresh samples (cover crops, in-field plots; controls): GA, SV, N+GA, N+SV fitted within the fresh
          samples as Part A did; ΔAI and router gains confirmed there only where the original samples show them.

Usage   python w3_l_analysis.py           (main .venv; needs torch)
Output  wp3_elms_effect/results/w3_l.md, .json (aggregates only); predictions in logs/w3l_cache (private)
"""
import glob, json, os, pickle, sys
import numpy as np, pandas as pd, torch
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import roc_auc_score

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import option_detection as od
import w3_4_model_comparison as mc
import w3_x_delta_ai as dai
import w3_z_step1 as s1
import w3_z_step3 as z3
import w3_r_router as rr
from w3_x_oe13 import holm_rows

ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
GA_DIR = os.path.join(ROOT, 'shared', 'data', 'embeddings', 'galileo')
INP = os.path.join(ROOT, 'shared', 'data', 'presto', 'inputs')
CACHE = os.path.join(ROOT, 'logs', 'w3l_cache'); RES = os.path.join(ROOT, 'wp3_elms_effect', 'results')
SEAS = {'pre': [2018, 2019], 'y2020': [2020], 'post': [2025]}
SETS = {'pre': ['pre'], 'pre+post': ['pre', 'post'], 'pre+2020': ['pre', 'y2020']}
CHN = ['B2', 'B3', 'B4', 'B5', 'B6', 'B7', 'B8', 'B8A', 'B11', 'B12', 'VV', 'VH', 'temperature_2m', 'total_precipitation']
EMB6 = ['AlphaEarth', 'TESSERA', 'Presto', 'OE13', 'GA', 'SV']
NEW = ['GA', 'SV', 'N+GA', 'N+SV']
FRESH_FAMS = ['Cover crops', 'In-field flower and bird-food plots']
torch.set_num_threads(4); torch.set_default_dtype(torch.float32)


def T_(a):
    """numpy -> torch via a raw float32 buffer (this .venv's torch 2.2.2 has no NumPy 2 bridge; exact copy)."""
    a = np.ascontiguousarray(a, dtype='float32')
    return torch.frombuffer(bytearray(a.tobytes()), dtype=torch.float32).reshape(a.shape)


def N_(t):
    import ctypes
    t = t.detach().contiguous().float()
    return np.frombuffer((ctypes.c_float * t.numel()).from_address(t.data_ptr()), dtype='float32').reshape(tuple(t.shape)).copy()


# ---------------------------------------------------------------- inputs
def ga(years, keep):
    d = pd.concat([pd.read_parquet(f) for y in years for f in glob.glob(os.path.join(GA_DIR, str(y), '*.parquet'))])
    return d[d.parcref.isin(keep)].groupby('parcref').mean()


def monthly(keep):
    """season -> DataFrame (parcref index; 14 x 12 values per row, channel-major)."""
    cols = [f'{c}_m{m:02d}' for c in CHN for m in range(1, 13)]
    out = {}
    for s in sorted({y for v in SEAS.values() for y in v}):
        d = pd.concat([pd.read_parquet(f, columns=['parcref'] + cols) for f in glob.glob(os.path.join(INP, f'i_*_{s}.parquet'))])
        out[s] = d[d.parcref.isin(keep)].drop_duplicates('parcref').set_index('parcref')[cols]
    return out


def sample_months(M, parcref):
    """season -> float32 array (n, 14, 12), NaN where missing (a season without inputs = all NaN)."""
    return {s: M[s].reindex(parcref).values.astype('float32').reshape(-1, len(CHN), 12) for s in M}


# ---------------------------------------------------------------- SV
class Enc(torch.nn.Module):
    def __init__(self):
        super().__init__()
        self.c = torch.nn.Sequential(torch.nn.Conv1d(2 * len(CHN), 64, 3), torch.nn.ReLU(), torch.nn.Conv1d(64, 64, 3), torch.nn.ReLU())

    def forward(self, x):
        return self.c(x).mean(-1)


class SV(torch.nn.Module):
    def __init__(self, k):
        super().__init__(); self.enc = Enc(); self.head = torch.nn.Linear(64 * k, 1)

    def encode(self, xs):           # xs: list of per-period tensors; 'pre' = list of two seasons
        return torch.cat([torch.stack([self.enc(x) for x in per]).mean(0) for per in xs], 1)

    def forward(self, xs):
        return self.head(self.encode(xs)).squeeze(1)


def season_list(per):
    return SEAS[per]


def prep(X, seasons, tr):
    """Standardise with the training fold's channel mean and SD; missing -> 0 plus indicator channels."""
    A = np.concatenate([X[s][tr] for s in seasons], 0)
    mu = np.nanmean(A, axis=(0, 2)); sd = np.nanstd(A, axis=(0, 2)) + 1e-6
    out = {}
    for s in seasons:
        z = (X[s] - mu[None, :, None]) / sd[None, :, None]; ind = np.isnan(z)
        out[s] = T_(np.concatenate([np.where(ind, 0, z), ind], 1))
    return out


def fit_sv(X, y, tr, set_name):
    pers = SETS[set_name]; seasons = sorted({s for p in pers for s in season_list(p)})
    T = prep(X, seasons, tr)
    xs = lambda ix: (lambda t: [[T[s][t] for s in season_list(p)] for p in pers])(torch.tensor(np.asarray(ix).tolist(), dtype=torch.long))
    torch.manual_seed(41)
    net = SV(len(pers)); opt = torch.optim.Adam(net.parameters(), lr=1e-3, weight_decay=1e-4)
    yt = T_(y); itr = np.where(tr)[0]
    pw = torch.tensor(float((y[tr] == 0).sum() / max((y[tr] == 1).sum(), 1)), dtype=torch.float32)
    lossf = torch.nn.BCEWithLogitsLoss(pos_weight=pw); g = torch.Generator().manual_seed(41)
    net.train()
    for _ in range(30):
        for b in torch.randperm(len(itr), generator=g).split(256):
            ix = itr[b.tolist()]
            opt.zero_grad(); lossf(net(xs(ix)), yt[torch.tensor(ix.tolist(), dtype=torch.long)]).backward(); opt.step()
    net.eval()
    with torch.no_grad():
        allx = np.arange(len(y)); logit = N_(net(xs(allx))); enc = N_(net.encode(xs(allx)))
    return logit, enc, float(roc_auc_score(y[tr], logit[tr]))


def nset(N, df, set_name):
    return np.hstack([N[p].reindex(df.parcref).values for p in SETS[set_name]])


def sv_preds(df, X, N):
    y = df.y.values; reg = df.region.values
    P = {'SV': {}, 'N+SV': {}}; auc = {}
    for sn in SETS:
        p1, p2 = np.full(len(df), np.nan), np.full(len(df), np.nan); auc[sn] = []
        Xn = nset(N, df, sn)
        for r in sorted(np.unique(reg)):
            te = reg == r
            if len(np.unique(y[te])) < 2 or len(np.unique(y[~te])) < 2:      # as loro_pred
                continue
            logit, enc, a = fit_sv(X, y, ~te, sn)
            p1[te] = logit[te]; auc[sn].append(a)
            Z = np.hstack([Xn, enc])
            p2[te] = HistGradientBoostingClassifier(max_iter=200, random_state=0).fit(Z[~te], y[~te]).predict_proba(Z[te])[:, 1]
        P['SV'][sn], P['N+SV'][sn] = p1, p2
    return P, auc


def new_preds(df, key, G, N, M, cache):
    f = os.path.join(cache, f'w3l_{key}.pkl')
    if os.path.exists(f):
        return pickle.load(open(f, 'rb'))
    P = {'GA': {}, 'N+GA': {}}
    for sn in SETS:
        Xg = np.hstack([G[p].reindex(df.parcref).values for p in SETS[sn]])
        P['GA'][sn] = mc.m.loro_pred(df, Xg)
        P['N+GA'][sn] = mc.m.loro_pred(df, np.hstack([nset(N, df, sn), Xg]))
    Ps, auc = sv_preds(df, sample_months(M, df.parcref.values), N)
    out = ({**P, **Ps}, auc)
    pickle.dump(out, open(f, 'wb')); print('  predictions', key, flush=True)
    return out


# ---------------------------------------------------------------- ladder (analysis 1)
def ladder(S, NP, xy):
    res = {}
    for (fam, comp), df in S.items():
        key = f'{fam}_{comp}'.replace(' ', '_')
        Pd = pickle.load(open(os.path.join(z3.LOGS, 'dai_cache_ndti', f'dai__{key}.pkl'), 'rb'))
        Po = pickle.load(open(os.path.join(z3.LOGS, 'oe13_cache', f'oe13_{key}.pkl'), 'rb'))
        P = {'N': Pd['N'], **{f'N+{e}': Pd[e] for e in dai.EMB}, 'N+OE13': Po['N+OE13'], **NP[(fam, comp)][0]}
        y = df.y.values
        ok = np.all([np.isfinite(v) for mp in P.values() for v in mp.values()], axis=0); idx = np.where(ok)[0]
        point = {n: dai.istar(y, P[n], idx) for n in P}
        r = {'n': int(len(idx)), 'n_sample': int(len(df)), 'Istar': point}
        for lab, Gr in (('parcel', dai.groups_parcel(df, idx)), ('block_10km', dai.groups_block(df, idx, xy))):
            D = dai.draws(y, P, Gr)
            r[lab] = {'Istar_ci': {n: [float(np.quantile(D[n], .025)), float(np.quantile(D[n], .975))] for n in P},
                      'dAI': holm_rows([(e, D[f'N+{e}'] - D['N'], point[f'N+{e}'] - point['N']) for e in EMB6])}
        res[(fam, comp)] = r
        print(fam, comp, {n: round(v, 3) for n, v in point.items()}, flush=True)
    names = ['GA', 'SV', 'N', 'N+GA', 'N+SV']
    calib = {n: {c: res[(c, 'A')]['Istar'][n] for c in mc.CONTROLS} for n in names}
    passes = {n: all(abs(v) <= 0.02 for v in calib[n].values()) for n in names}
    inv = {f: {n: abs(res[(f, 'A')]['Istar'][n] - res[(f, 'B')]['Istar'][n]) for n in names} for f in mc.OPTIONS}
    read = {}
    for f in mc.OPTIONS:
        rb = res[(f, 'B')]
        for e in ('GA', 'SV'):
            d = rb['parcel']['dAI'][e]; up = d['ci_holm'][0] > 0
            read[f'{f} | {e}'] = dict(ci_above_zero=bool(up), calibrated=passes[f'N+{e}'], invariance=inv[f][f'N+{e}'],
                                      adds=bool(up and passes[f'N+{e}'] and inv[f][f'N+{e}'] < 0.03),
                                      alone_detected=bool(rb['parcel']['Istar_ci'][e][0] > 0))
    return res, calib, passes, inv, read


def sv_reading(auc, calib, read):
    tr = {f: float(np.mean(auc[(f, 'B')]['pre+post'])) if auc[(f, 'B')]['pre+post'] else np.nan for f in mc.OPTIONS}
    if all(not (v >= 0.55) for v in tr.values()):
        return 'not read (did not train)', tr
    if any(v > 0.02 for v in calib['SV'].values()):
        return 'trained model also in the trap', tr
    if all(abs(v) <= 0.02 for v in calib['SV'].values()) and any(read[f'{f} | SV']['alone_detected'] for f in mc.OPTIONS):
        return 'trained model escapes', tr
    return 'neither (controls calibrated or below -0.02, no family detected)', tr


# ---------------------------------------------------------------- router (analysis 2)
def ga_ood(G, region):
    return {per: s1.ood(G[per], region) for per in G}


def extend_router():
    if 'GA' not in z3.CHAIN:
        z3.CHAIN.extend(['GA', 'SV'])          # same list object as rr.CHAIN; compose() follows it
    assert rr.CHAIN == ['N', 'TESSERA', 'OlmoEarth v1.3', 'GA', 'SV']
    orig = rr.eligible

    def eligible(d, gap):
        el = orig(d, gap)
        for m in ('GA', 'SV'):
            el[m] = ~(d['ood'][m] | ~d['has'][m])
        return el
    rr.eligible = eligible


def signals(sig, oo):
    """Step 1 signals with GA's out-of-range percentile added (SV takes GA's)."""
    W = sig.pivot_table(index='parcref', columns='period', values=['s2_gap', 's2_clear'] + [f'ood_pct|{m}' for m in rr.CHAIN[:3]])
    for m in ('GA', 'SV'):
        for per in W['s2_gap'].columns:
            W[(f'ood_pct|{m}', per)] = oo[per].reindex(W.index).values
    return W


def router(S, NP, G, xy):
    sig = pd.read_parquet(z3.SIG)
    region = pd.concat([d[['parcref', 'region']] for d in S.values()]).drop_duplicates('parcref').set_index('parcref').region
    W = signals(sig, ga_ood(G, region))
    D = {}
    for key, df in S.items():
        P, _ = z3.load(key[0], key[1], df)
        P = {**P, 'GA': NP[key][0]['GA'], 'SV': NP[key][0]['SV']}
        D[key] = rr.prepare(df, P, W)
    bk = {c: rr.blocks(D[(c, 'A')]['df'], xy) for c in mc.CONTROLS}
    ub = np.unique(np.concatenate(list(bk.values())))
    side = dict(zip(ub, np.random.default_rng(31).integers(0, 2, len(ub))))
    half = {c: np.array([side[b] for b in bk[c]]) for c in mc.CONTROLS}
    stat, admit = rr.audit(D, half, rr.TAU)
    admit_w3r = {m: (v if m in rr.CHAIN[:3] else {r: False for r in v}) for m, v in admit.items()}
    out = {'admit': admit, 'audit_stat': stat, 'fam': {}, 'controls_check': {}, 'share': {}}
    Pr = {}
    for key, d in D.items():
        rt = rr.route(d, admit, rr.GAP); r0 = rr.route(d, admit_w3r, rr.GAP)
        Pr[key] = {'ext': rr.score_sets(d, rt), 'w3r': rr.score_sets(d, r0)}
        out['share'][f'{key[0]} | {key[1]}'] = {(rr.CHAIN[k] if k >= 0 else 'abstain'): float((rt == k).mean()) for k in range(-1, 5)}
        full = np.arange(d['n'])
        out['fam'][f'{key[0]} | {key[1]}'] = dict(Istar={k: rr.safe_istar(d['y'], v, full) for k, v in Pr[key].items()},
                                                coverage=float((rt >= 0).mean()), coverage_w3r=float((r0 >= 0).mean()))
    for c in mc.CONTROLS:
        d = D[(c, 'A')]; ix = np.where(half[c] == 1)[0]
        out['controls_check'][c] = {k: rr.safe_istar(d['y'], Pr[(c, 'A')][k], ix) for k in ('ext', 'w3r')}
    dr = {}
    for f in mc.OPTIONS:
        d = D[(f, 'B')]; full = np.arange(d['n'])
        for lab, Gr in (('parcel', dai.groups_parcel(d['df'], full)), ('block_10km', dai.groups_block(d['df'], full, xy))):
            Z = dai.draws(d['y'], Pr[(f, 'B')], Gr); dr.setdefault(lab, {})[f] = Z['ext'] - Z['w3r']
    est = {f: out['fam'][f'{f} | B']['Istar']['ext'] - out['fam'][f'{f} | B']['Istar']['w3r'] for f in mc.OPTIONS}
    out['holm'] = {lab: rr.holm(dr[lab], est) for lab in dr}
    out['calibrated'] = all(abs(out['controls_check'][c]['ext']) <= 0.02 for c in mc.CONTROLS)
    out['adds'] = {f: bool(out['calibrated'] and out['holm']['parcel'][f]['ci'][0] > 0) for f in mc.OPTIONS}
    out['new_tools_admitted'] = {m: sorted(r for r, v in admit[m].items() if v) for m in ('GA', 'SV')}
    return out


# ---------------------------------------------------------------- fresh samples
def fresh(router_out, ladder_read):
    fr = pd.read_parquet(os.path.join(od.D, 'parcels', 'w3_z2_fresh_samples.parquet'))
    SF = {(f, c): g[['parcref', 'region', 'y']].reset_index(drop=True) for (f, c), g in fr.groupby(['family', 'comp'])}
    keep = set(fr.parcref)
    dai.NDTI = os.path.join(od.D, 's2', 'gee_local_ndti_z2')            # as W3-Z2 Part A
    N, _ = dai.features(keep, True)
    G = {k: ga(y, keep) for k, y in SEAS.items()}; M = monthly(keep)
    sigf, PP = pickle.load(open(os.path.join(z3.LOGS, 'w3z2_cache', 'inputs.pkl'), 'rb'))
    region = fr.drop_duplicates('parcref').set_index('parcref').region
    WF = signals(sigf, ga_ood(G, region))
    fc = os.path.join(CACHE, 'fresh'); os.makedirs(fc, exist_ok=True)
    NPf = {key: new_preds(df, f'{key[0]}_{key[1]}'.replace(' ', '_'), G, N, M, fc) for key, df in SF.items()}
    out = {'dAI': {}, 'controls': {}, 'router': {}}
    # ΔAI for GA and SV on fresh samples (N from Part A's cached fresh predictions)
    pts = {}
    for key, df in SF.items():
        P = {'N': PP[key]['N'], **NPf[key][0]}; y = df.y.values
        ok = np.all([np.isfinite(v) for mp in P.values() for v in mp.values()], axis=0); idx = np.where(ok)[0]
        pts[key] = {n: dai.istar(y, P[n], idx) for n in P}
        if key[0] in FRESH_FAMS and key[1] == 'B':
            D = dai.draws(y, P, dai.groups_parcel(df, idx))
            out['dAI'][key[0]] = holm_rows([(e, D[f'N+{e}'] - D['N'], pts[key][f'N+{e}'] - pts[key]['N']) for e in ('GA', 'SV')])
    for e in ('GA', 'SV'):
        out['controls'][f'N+{e}'] = {c: pts[(c, 'A')][f'N+{e}'] for c in mc.CONTROLS}
    out['confirmed'] = {}
    for f in FRESH_FAMS:
        for e in ('GA', 'SV'):
            if ladder_read[f'{f} | {e}']['adds']:
                cal = all(abs(v) <= 0.02 for v in out['controls'][f'N+{e}'].values())
                out['confirmed'][f'{f} | {e}'] = bool(cal and out['dAI'][f][e]['ci_holm'][0] > 0)
    # router on fresh samples: admission from the original audit, applied unchanged
    FD = {key: rr.prepare(df, {**PP[key], 'GA': NPf[key][0]['GA'], 'SV': NPf[key][0]['SV']}, WF) for key, df in SF.items()}
    admit = router_out['admit']; admit_w3r = {m: (v if m in rr.CHAIN[:3] else {r: False for r in v}) for m, v in admit.items()}
    Pf, ist = {}, {}
    for key, d in FD.items():
        Pf[key] = {'ext': rr.score_sets(d, rr.route(d, admit, rr.GAP)), 'w3r': rr.score_sets(d, rr.route(d, admit_w3r, rr.GAP))}
        ist[f'{key[0]} | {key[1]}'] = {k: rr.safe_istar(d['y'], v, np.arange(d['n'])) for k, v in Pf[key].items()}
    out['router']['Istar'] = ist
    fcal = all(abs(ist[f'{c} | A']['ext']) <= 0.02 for c in mc.CONTROLS)
    dr = {f: (lambda Z: Z['ext'] - Z['w3r'])(dai.draws(FD[(f, 'B')]['y'], Pf[(f, 'B')], dai.groups_parcel(FD[(f, 'B')]['df'], np.arange(FD[(f, 'B')]['n']))))
          for f in FRESH_FAMS}
    out['router']['holm'] = rr.holm(dr, {f: ist[f'{f} | B']['ext'] - ist[f'{f} | B']['w3r'] for f in FRESH_FAMS})
    out['router']['calibrated'] = fcal
    out['router']['confirmed'] = {f: bool(fcal and out['router']['holm'][f]['ci'][0] > 0) for f in FRESH_FAMS if router_out['adds'][f]}
    return out


# ---------------------------------------------------------------- main
def main():
    os.makedirs(CACHE, exist_ok=True)
    S, _ = dai.samples()
    keep = set(pd.concat([d.parcref for d in S.values()]))
    N, _ = dai.features(keep, True)
    G = {k: ga(y, keep) for k, y in SEAS.items()}; M = monthly(keep)
    cover = dict(GA={k: int(v.notna().all(axis=1).sum()) for k, v in G.items()}, inputs={s: int(len(v)) for s, v in M.items()}, sample=len(keep))
    print('coverage', cover, flush=True)
    xy = pd.read_parquet(os.path.join(od.D, 'parcels', 'parcel_panel.parquet'), columns=['parcref', 'x', 'y']).drop_duplicates('parcref').set_index('parcref')
    NP = {key: new_preds(df, f'{key[0]}_{key[1]}'.replace(' ', '_'), G, N, M, CACHE) for key, df in S.items()}
    res, calib, passes, inv, read = ladder(S, NP, xy)
    svr, sv_train = sv_reading({k: v[1] for k, v in NP.items()}, calib, read)
    extend_router()
    ro = router(S, NP, G, xy)
    fr = fresh(ro, read)
    out = dict(coverage=cover, results={f'{k[0]} | {k[1]}': v for k, v in res.items()}, calibration=calib, calibration_pass=passes,
               invariance=inv, reading=read, sv_reading=svr, sv_train_auc_prepost=sv_train,
               sv_train_auc_all={f'{k[0]} | {k[1]}': v[1] for k, v in NP.items()}, router=ro, fresh=fr, labels_read=True)
    json.dump(out, open(os.path.join(RES, 'w3_l.json'), 'w'), indent=1,
              default=lambda v: float(v) if isinstance(v, (np.floating, np.integer)) else (bool(v) if isinstance(v, np.bool_) else str(v)))
    report(out)


def report(o):
    s = lambda v: f'{v:+.3f}'
    R, C, Pp = o['results'], o['calibration'], o['calibration_pass']
    L = ['# W3-L · Galileo (GA) and a task-trained model (SV) as L1 rungs for option detection', '',
         'Protocol: [w3_l_galileo_supervised_protocol.md](w3_l_galileo_supervised_protocol.md) (registered 18 December 2026; code registered 19 December '
         '2026 before any GA or SV statistic). Frame of the registered ΔAI run; Holm within each family over six embeddings.', '',
         f"Sample parcels {o['coverage']['sample']:,}; GA complete vectors: " + ', '.join(f'{k} {v:,}' for k, v in o['coverage']['GA'].items()) + '.', '',
         '## Calibration (controls against never-treated land, I*)', '', '| Product | Buffer strips | Management only | passes ±0.02 |', '|---|---|---|---|']
    for n in C:
        L.append(f"| {n} | {s(C[n]['Buffer strips (control)'])} | {s(C[n]['Management only (control)'])} | {'yes' if Pp[n] else 'no'} |")
    L += ['', f"**SV reading:** {o['sv_reading']}. Mean training-fold AUC (pre+post): " + '; '.join(f'{f} {v:.3f}' for f, v in o['sv_train_auc_prepost'].items()) + '.', '',
          '## I* alone and ΔAI by family (comparison B)', '',
          '| Family | I*(N) | I*(GA) [95%] | I*(SV) [95%] | ΔAI(GA) Holm interval | ΔAI(SV) Holm interval | Reading GA | Reading SV |', '|---|---|---|---|---|---|---|---|']
    for f in mc.OPTIONS:
        r = R[f'{f} | B']; ci = r['parcel']['Istar_ci']; d = r['parcel']['dAI']
        rd = lambda e: ('**adds to the indices**' if o['reading'][f'{f} | {e}']['adds'] else
                        ('adds nothing shown' if not o['reading'][f'{f} | {e}']['ci_above_zero'] else 'interval above zero, but fails calibration or invariance'))
        L.append(f"| {f} | {s(r['Istar']['N'])} | {s(r['Istar']['GA'])} [{s(ci['GA'][0])}, {s(ci['GA'][1])}] | {s(r['Istar']['SV'])} [{s(ci['SV'][0])}, {s(ci['SV'][1])}] | "
                 f"{s(d['GA']['est'])} ({s(d['GA']['ci_holm'][0])} to {s(d['GA']['ci_holm'][1])}) | {s(d['SV']['est'])} ({s(d['SV']['ci_holm'][0])} to {s(d['SV']['ci_holm'][1])}) | {rd('GA')} | {rd('SV')} |")
    ro = o['router']
    L += ['', '## Router extension (N → TESSERA → OlmoEarth v1.3 → GA → SV → abstain)', '',
          f"Controls on the check half: " + '; '.join(f"{c} {s(ro['controls_check'][c]['ext'])} (W3-R {s(ro['controls_check'][c]['w3r'])})" for c in mc.CONTROLS)
          + f" → {'calibrated' if ro['calibrated'] else 'not calibrated'}. Regions admitting GA: {', '.join(ro['new_tools_admitted']['GA']) or 'none'}; SV: {', '.join(ro['new_tools_admitted']['SV']) or 'none'}.", '',
          '| Family | coverage (W3-R → extended) | I* W3-R | I* extended | difference, Holm interval | 10 km Holm interval | adds |', '|---|---|---|---|---|---|---|']
    for f in mc.OPTIONS:
        b = ro['fam'][f'{f} | B']; h, hb = ro['holm']['parcel'][f], ro['holm']['block_10km'][f]
        L.append(f"| {f} | {b['coverage_w3r']:.3f} → {b['coverage']:.3f} | {s(b['Istar']['w3r'])} | {s(b['Istar']['ext'])} | {s(h['est'])} ({s(h['ci'][0])} to {s(h['ci'][1])}) | "
                 f"{s(hb['ci'][0])} to {s(hb['ci'][1])} | {'**yes**' if ro['adds'][f] else 'no'} |")
    fr = o['fresh']
    L += ['', '## Fresh samples (W3-Z2)', '',
          'N + GA controls: ' + ', '.join(s(v) for v in fr['controls']['N+GA'].values()) + '; N + SV controls: ' + ', '.join(s(v) for v in fr['controls']['N+SV'].values()) + '.',
          'Confirmations (only where the original samples show a gain): ' + (', '.join(f'{k}: {"confirmed" if v else "not confirmed"}' for k, v in {**fr['confirmed'], **fr['router']['confirmed']}.items()) or 'none needed') + '.']
    open(os.path.join(RES, 'w3_l.md'), 'w').write('\n'.join(L) + '\n')
    print('\n'.join(L))


if __name__ == '__main__':
    main()
