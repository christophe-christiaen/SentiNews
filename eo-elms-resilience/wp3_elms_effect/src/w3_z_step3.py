"""W3-Z agentic geo, Step 3 (wp3_elms_effect/results/w3_z_agentic_geo_protocol.md; design w3_z_step2_design_draft.md,
accepted and registered 14 December 2026, implementation details in the record of the same day): score the rule
hand-off (N -> TESSERA -> OlmoEarth v1.3 -> abstain) and the learned gate against N.

Output  wp3_elms_effect/results/w3_z_step3.md, .json (aggregates only)
"""
import json, os, pickle, sys
import numpy as np, pandas as pd
from sklearn.isotonic import IsotonicRegression
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import option_detection as od
import w3_4_model_comparison as mc
import w3_x_delta_ai as dai

LOGS = os.path.join(ROOT, 'logs'); RES = os.path.join(ROOT, 'wp3_elms_effect', 'results')
CACHE = os.path.join(LOGS, 'w3z_cache')
SETS = ['pre', 'pre+post', 'pre+2020']
CHAIN = ['N', 'TESSERA', 'OlmoEarth v1.3']
SIG = os.path.join(ROOT, 'shared', 'data', 'w3z', 'step1_signals.parquet')
GAP, OOD = 0.40, 0.99


def tessera_alone(df, key):
    f = os.path.join(CACHE, f'tessera_{key}.pkl')
    if os.path.exists(f):
        return pickle.load(open(f, 'rb'))
    keep = set(df.parcref)
    F = {k: mc.ext.load('TESSERA', y, keep) for k, y in (('pre', [2018, 2019]), ('y2020', [2020]), ('post', [2025]))}
    g = lambda k: F[k].reindex(df.parcref).values
    X = {'pre': g('pre'), 'pre+post': np.hstack([g('pre'), g('post')]), 'pre+2020': np.hstack([g('pre'), g('y2020')])}
    P = {k: mc.m.loro_pred(df, v) for k, v in X.items()}
    pickle.dump(P, open(f, 'wb'))
    return P


def load(fam, comp, df):
    k = fam.replace(' ', '_')
    d = pickle.load(open(os.path.join(LOGS, 'dai_cache_ndti', f'dai__{k}_{comp}.pkl'), 'rb'))
    o = pickle.load(open(os.path.join(LOGS, 'oe13_cache', f'oe13_{k}_{comp}.pkl'), 'rb'))
    st = pickle.load(open(os.path.join(LOGS, 'stack_cache', f'stack_{k}_{comp}.pkl'), 'rb'))
    registered = (fam in mc.CONTROLS) == (comp == 'A') or comp == 'B'
    if registered:
        b = pickle.load(open(os.path.join(LOGS, 'b9_cache', f'pred_{k}.pkl'), 'rb'))
        assert np.allclose(b['AlphaEarth']['pre+post'], o['AlphaEarth']['pre+post'], equal_nan=True)
        T = {s: b['TESSERA'][s] for s in SETS}
    else:
        T = tessera_alone(df, f'{k}_{comp}')
    return {'N': d['N'], 'TESSERA': T, 'OlmoEarth v1.3': o['OE13']}, st['STACK']


def calibrate(p, y, reg):
    out = np.full(len(p), np.nan)
    for r in np.unique(reg):
        tr = (reg != r) & np.isfinite(p); te = (reg == r) & np.isfinite(p)
        if te.any():
            out[te] = IsotonicRegression(out_of_bounds='clip', y_min=0, y_max=1).fit(p[tr], y[tr]).predict(p[te])
    return out


def compose(route, C, prev):
    return {s: np.where(route >= 0, np.stack([C[m][s] for m in CHAIN] + [prev])[np.maximum(route, 0), np.arange(len(prev))], prev) for s in SETS}


def main():
    S, _ = dai.samples()
    sig = pd.read_parquet(SIG)
    W = sig.pivot_table(index='parcref', columns='period', values=['s2_gap', 's2_clear'] + [f'ood_pct|{m}' for m in CHAIN])
    xy = pd.read_parquet(os.path.join(od.D, 'parcels', 'parcel_panel.parquet'), columns=['parcref', 'x', 'y']).drop_duplicates('parcref').set_index('parcref')
    os.makedirs(CACHE, exist_ok=True)
    res = {}
    for (fam, comp), df in S.items():
        P, ST = load(fam, comp, df)
        y = df.y.values; reg = df.region.values; n = len(df)
        w = W.reindex(df.parcref)
        has = {m: np.all([np.isfinite(P[m][s]) for s in SETS], axis=0) for m in CHAIN}
        C = {m: {s: calibrate(np.where(has[m], P[m][s], np.nan), y, reg) for s in SETS} for m in CHAIN}
        prev = np.zeros(n)
        for r in np.unique(reg):
            prev[reg == r] = y[reg != r].mean()
        ood = lambda m: (w[f'ood_pct|{m}'] > OOD).any(axis=1).values  # missing percentile = no trigger, as in the registered design's expected split
        trig = {'N': (w['s2_gap'] >= GAP).any(axis=1).values | ood('N') | ~has['N'],
                'TESSERA': ood('TESSERA') | ~has['TESSERA'], 'OlmoEarth v1.3': ood('OlmoEarth v1.3') | ~has['OlmoEarth v1.3']}
        rh = np.where(~trig['N'], 0, np.where(~trig['TESSERA'], 1, np.where(~trig['OlmoEarth v1.3'], 2, -1)))
        rn = np.where(has['N'], 0, -1)
        # learned gate
        Xg = w.values.astype(float)
        brier = np.stack([np.where(has[m], (C[m]['pre+post'] - y) ** 2, np.inf) for m in CHAIN])
        best = brier.argmin(0)
        rg = np.full(n, -1)
        for r in np.unique(reg):
            tr = (reg != r) & np.isfinite(brier).any(0); te = reg == r
            med = np.nanmedian(Xg[tr], axis=0)
            fill = lambda A: np.where(np.isnan(A), med, A)
            sc = StandardScaler().fit(fill(Xg[tr]))
            if len(np.unique(best[tr])) < 2:
                pick = np.full(te.sum(), best[tr][0])
            else:
                lr = LogisticRegression(max_iter=2000).fit(sc.transform(fill(Xg[tr])), best[tr])
                pick = lr.predict(sc.transform(fill(Xg[te])))
            for j, i in enumerate(np.where(te)[0]):
                order = [pick[j]] + [k for k in range(3) if k != pick[j]]
                rg[i] = next((k for k in order if has[CHAIN[k]][i]), -1)
        Pall = {'N': compose(rn, C, prev), 'hand-off': compose(rh, C, prev), 'gate': compose(rg, C, prev)}
        full = np.arange(n)
        point = {k: dai.istar(y, v, full) for k, v in Pall.items()}
        ans = {'N': rn >= 0, 'hand-off': rh >= 0, 'gate': rg >= 0}
        point_ans = {k: dai.istar(y, Pall[k], np.where(ans[k])[0]) for k in Pall}
        nr = np.where(has['N'])[0]; raw_n = dai.istar(y, {s: P['N'][s] for s in SETS}, nr)
        sok = np.where(np.all([np.isfinite(ST[s]) for s in SETS], axis=0))[0]; stack = dai.istar(y, ST, sok)
        r = dict(n=n, coverage={k: float(v.mean()) for k, v in ans.items()}, Istar=point, Istar_answered=point_ans,
                 Istar_N_raw=raw_n, Istar_STACK=stack,
                 route_share={'hand-off': {CHAIN[k] if k >= 0 else 'abstain': float((rh == k).mean()) for k in (0, 1, 2, -1)},
                              'gate': {CHAIN[k] if k >= 0 else 'abstain': float((rg == k).mean()) for k in (0, 1, 2, -1)}})
        if comp == 'B':
            for lab, G in (('parcel', dai.groups_parcel(df, full)), ('block_10km', dai.groups_block(df, full, xy))):
                D = dai.draws(y, Pall, G)
                r[lab] = {k: (D[k] - D['N']).tolist() for k in ('hand-off', 'gate')}
        res[(fam, comp)] = r
        print(fam, comp, 'cov', {k: round(v, 3) for k, v in r['coverage'].items()}, 'I*', {k: round(v, 3) for k, v in point.items()}, flush=True)
    finish(res)


def holm(fams, res, k, lab):
    d = {f: np.array(res[(f, 'B')][lab][k]) for f in fams}
    ps = {f: float(min(1.0, 2 * min((d[f] <= 0).mean(), (d[f] >= 0).mean()))) for f in fams}
    order = sorted(fams, key=lambda f: ps[f]); out = {}; run = 0.0
    for rank, f in enumerate(order):
        run = max(run, (len(fams) - rank) * ps[f]); a = 0.05 / (len(fams) - rank)
        out[f] = dict(est=res[(f, 'B')]['Istar'][k] - res[(f, 'B')]['Istar']['N'], p=ps[f], p_holm=min(1.0, run),
                      ci=[float(np.quantile(d[f], a / 2)), float(np.quantile(d[f], 1 - a / 2))], level=1 - a)
    return out


def finish(res):
    fams = mc.OPTIONS; ks = ['N', 'hand-off', 'gate']
    calib = {k: {c: res[(c, 'A')]['Istar'][k] for c in mc.CONTROLS} for k in ks}
    cpass = {k: all(abs(v) <= 0.02 for v in calib[k].values()) for k in ks}
    H = {k: {lab: holm(fams, res, k, lab) for lab in ('parcel', 'block_10km')} for k in ('hand-off', 'gate')}
    read = {}
    for f in fams:
        b, a = res[(f, 'B')], res[(f, 'A')]
        inv = {k: abs(a['Istar'][k] - b['Istar'][k]) for k in ks}
        read[f] = {}
        for k in ('hand-off', 'gate'):
            r1 = H[k]['parcel'][f]['ci'][0] > 0 and cpass[k] and inv[k] < 0.03
            r2 = b['coverage'][k] > b['coverage']['N'] and b['Istar_answered'][k] >= b['Istar_answered']['N'] - 0.01 and cpass[k]
            read[f][k] = dict(R1=bool(r1), R2=bool(r2), invariance=inv[k])
        read[f]['R3'] = bool((read[f]['hand-off']['R1'] or read[f]['hand-off']['R2']) and not (read[f]['gate']['R1'] or read[f]['gate']['R2']))
        read[f]['N_invariance'] = inv['N']
    slim = {f'{f} | {c}': {k: v for k, v in r.items() if k not in ('parcel', 'block_10km')} for (f, c), r in res.items()}
    json.dump(dict(results=slim, calibration=calib, calibration_pass=cpass, holm=H, reading=read), open(os.path.join(RES, 'w3_z_step3.json'), 'w'), indent=1, default=float)
    s = lambda v: f'{v:+.3f}'
    L = ['# W3-Z agentic geo, Step 3: does the hand-off beat N?', '',
         'Registered design ([w3_z_step2_design_draft.md](w3_z_step2_design_draft.md)) and implementation (record of 14 December 2026 in '
         '[w3_z_agentic_geo_protocol.md](w3_z_agentic_geo_protocol.md)), both fixed before scoring. Hand-off: N, then TESSERA, then OlmoEarth v1.3, '
         'then abstain; learned gate beside. All scores isotonic-calibrated within training regions; N is calibrated the same way. Abstained fields count as chance.', '',
         '## Calibration (controls against never-treated land, I*; must be within ±0.02)', '', '| | Buffer strips | Management only | passes |', '|---|---|---|---|']
    for k in ks:
        L.append(f"| {k} | {s(calib[k]['Buffer strips (control)'])} | {s(calib[k]['Management only (control)'])} | {'yes' if cpass[k] else 'no'} |")
    L += ['', '## Option families (comparison B)', '',
          '| Family | coverage N / hand-off / gate | I* N | I* hand-off | Δ hand-off (Holm interval) | I* gate | Δ gate (Holm interval) | invariance N / hand-off / gate | I* STACK | R1 / R2 hand-off | R1 / R2 gate | R3 |',
          '|---|---|---|---|---|---|---|---|---|---|---|---|']
    yn = lambda v: 'yes' if v else 'no'
    for f in fams:
        b = res[(f, 'B')]; c = b['coverage']; hh = H['hand-off']['parcel'][f]; hg = H['gate']['parcel'][f]; rd = read[f]
        L.append(f"| {f} | {c['N']:.3f} / {c['hand-off']:.3f} / {c['gate']:.3f} | {s(b['Istar']['N'])} | {s(b['Istar']['hand-off'])} | {s(hh['est'])} ({s(hh['ci'][0])} to {s(hh['ci'][1])}) | "
                 f"{s(b['Istar']['gate'])} | {s(hg['est'])} ({s(hg['ci'][0])} to {s(hg['ci'][1])}) | {rd['N_invariance']:.3f} / {rd['hand-off']['invariance']:.3f} / {rd['gate']['invariance']:.3f} | "
                 f"{s(b['Istar_STACK'])} | {yn(rd['hand-off']['R1'])} / {yn(rd['hand-off']['R2'])} | {yn(rd['gate']['R1'])} / {yn(rd['gate']['R2'])} | {yn(rd['R3'])} |")
    L += ['', '10 km block intervals (Holm): ' + '; '.join(f"{f}: hand-off {s(H['hand-off']['block_10km'][f]['ci'][0])} to {s(H['hand-off']['block_10km'][f]['ci'][1])}, gate {s(H['gate']['block_10km'][f]['ci'][0])} to {s(H['gate']['block_10km'][f]['ci'][1])}" for f in fams) + '.',
          '', '## Routing (share of fields, comparison B; controls A)', '', '| Family | hand-off: N / TESSERA / OlmoEarth / abstain | gate: N / TESSERA / OlmoEarth / abstain | I* raw N (answered) |', '|---|---|---|---|']
    for (f, c), r in res.items():
        if (f in mc.CONTROLS) != (c == 'A'):
            continue
        q = lambda d: ' / '.join(f"{d[k]:.3f}" for k in CHAIN + ['abstain'])
        L.append(f"| {f} ({c}) | {q(r['route_share']['hand-off'])} | {q(r['route_share']['gate'])} | {s(r['Istar_N_raw'])} |")
    L += ['', 'R1: Holm interval above zero, calibration and invariance pass. R2: coverage above N, answered-field I* not more than 0.01 below N, calibration passes. '
          'R3: the rule passes R1 or R2 and the gate does not. R4: STACK column (STACK already fails calibration). '
          'Includes OlmoEarth v1.3 Embeddings by Ai2 (Source Cooperative), used under the OlmoEarth Artifact License (no military or extractive uses).']
    open(os.path.join(RES, 'w3_z_step3.md'), 'w').write('\n'.join(L) + '\n')
    print('\n'.join(L))


if __name__ == '__main__':
    main()
