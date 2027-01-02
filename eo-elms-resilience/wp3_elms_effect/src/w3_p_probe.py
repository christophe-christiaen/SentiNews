"""W3-P (wp3_elms_effect/results/w3_p_probe_sensitivity_protocol.md, registered 2 January 2027 before any run):
does the detection result depend on the scoring method? Logistic regression (L2) beside the registered boosting.

Samples   main   W3-K option samples (comparison B), W3-K clean buffer strips, the two never-treated controls (A)
          tm     the TerraMind sample (w3_q_tm_clay.py): same nine roles; clay: its nested subsample (reported, not read)
Probe     per held-out region r: medians, means, SDs from the training regions; missing -> median; C in 1e-6..1 chosen by
          mean AUC over training regions s left out one at a time (medians, means, SDs recomputed without r and s); refit
          without r at the chosen C. The fit without {r, s} serves both fold r (scored on s) and fold s (scored on r), so each
          pair is fitted once: same numbers, half the work. Ties: the smaller C. float64, lbfgs.
          A column with no value in the training regions, or no spread, is set to 0.
Reused    samples, I*, bootstrap (seed 29, 1,000 draws; 10 km blocks beside) and Holm from the registered code; boosting
          predictions from the registered runs, checked against the published I* to 1e-12.
No agreement identifier and no name field is read.

Usage     python w3_p_probe.py build | fit [--jobs 3] | score        (--test: 600 fields per sample, labels shuffled in region)
Output    wp3_elms_effect/results/w3_p_probe_sensitivity.md, .json (aggregates only); predictions in logs/w3p_cache (private)
"""
import os, sys
if 'fit' in sys.argv:
    for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS'):
        os.environ.setdefault(v, '2')
import argparse, json, pickle, time, warnings
import multiprocessing as mp
import numpy as np, pandas as pd
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
RES, LOGS = os.path.join(ROOT, 'wp3_elms_effect', 'results'), os.path.join(ROOT, 'logs')
BUF, MGT = 'Buffer strips (control)', 'Management only (control)'
CTRL = [BUF, MGT]
OPTIONS = ['Herbal leys', 'Cover crops', 'No-till', 'In-field flower and bird-food plots', 'Margins and corners', 'Grassland options']
E = {'main': ['AlphaEarth', 'TESSERA', 'Presto', 'OE13', 'GA'], 'tm': ['TM'], 'clay': ['Clay']}
NAME = {'AlphaEarth': 'AlphaEarth', 'TESSERA': 'TESSERA', 'Presto': 'Presto', 'OE13': 'OlmoEarth', 'GA': 'Galileo', 'TM': 'TerraMind', 'Clay': 'Clay'}
PERIODS = ('pre', 'y2020', 'post')
SETS = {'pre': ['pre'], 'pre+post': ['pre', 'post'], 'pre+2020': ['pre', 'y2020']}
CS = [10.0 ** k for k in range(-6, 1)]
KMIN, CAL, TOL, MAXIT = 0.01, 0.02, 1e-6, 20000
GAINS = [('Herbal leys', 'AlphaEarth'), ('Herbal leys', 'TESSERA'), ('Cover crops', 'AlphaEarth'), ('Cover crops', 'TESSERA'),
         ('In-field flower and bird-food plots', 'AlphaEarth'), ('In-field flower and bird-food plots', 'TESSERA'),
         ('No-till', 'TESSERA'), ('In-field flower and bird-food plots', 'OE13')]


def log(*a):
    print(time.strftime('%m-%d %H:%M:%S'), *a, flush=True)


def us(s):
    return s.replace(' ', '_')


def cached(d, key):
    return pickle.load(open(os.path.join(LOGS, d, us(key) + '.pkl'), 'rb'))


# ---------------------------------------------------------------- build: samples, features, boosting predictions
def build(C, test):
    import option_detection as od, w3_4_model_comparison as mc, w3_x_delta_ai as dai, w3_c_control_signal as wc, w3_l_analysis as wl, w3_q_tm_clay as tq
    assert set(OPTIONS) == set(mc.OPTIONS)
    S, _ = dai.samples(); agr, never, mgmt = od.load(); nd = wc.ndti_parcels()
    pm = mgmt[mgmt.parcref.isin(nd)][['parcref', 'region']]
    opt = set().union(*[set(od.FAMILIES[f]) for f in mc.OPTIONS]); codes = agr.set_index('parcref').codes.to_dict()
    b = S[(BUF, 'A')]; b = b[b.y == 1][['parcref', 'region']]
    D, B = {}, {}
    D['main', 'ctl_clean'] = od.sample(b[b.parcref.map(lambda p: not (codes[p] & opt))], pm).reset_index(drop=True)
    B['main', 'ctl_clean'] = {**cached('w3k_cache', 'ctl_clean'), 'N+GA': cached('w3q_gasv_cache', 'w3l_ctl_clean')[0]['N+GA']}
    for f in OPTIONS:
        D['main', f] = S[(f, 'B')]; B['main', f] = {**cached('w3k_cache', f'opt_{f}'), 'N+GA': cached('w3l_cache', f'w3l_{f}_B')[0]['N+GA']}
    for c in CTRL:
        D['main', c] = S[(c, 'A')]; B['main', c] = {'N': cached('dai_cache_ndti', f'dai__{c}_A')['N']}
    T = pd.read_parquet(os.path.join(od.D, 'parcels', 'w3_4_fm_sample.parquet'), columns=['family', 'comp', 'parcref', 'region', 'y', 'clay'])
    for tag, s in (('tm', T), ('clay', T[T.clay])):
        pos = s[(s.family == BUF) & (s.y == 1)][['parcref', 'region']].drop_duplicates('parcref')
        pool = s[(s.comp == 'B') & (s.y == 0)][['parcref', 'region']].drop_duplicates('parcref')
        D[tag, 'ctl_clean'] = od.sample(pos[pos.parcref.map(lambda p: not (codes.get(p, set()) & opt))], pool).reset_index(drop=True)
        B[tag, 'ctl_clean'] = cached('w3q_tm_cache', f'{tag}_ctl_clean')
        for (f, comp), df in s.groupby(['family', 'comp']):
            D[tag, f] = df[['parcref', 'region', 'y']].reset_index(drop=True); B[tag, f] = cached('w3q_tm_cache', f'{tag}_{f}_{comp}')
    xy = pd.read_parquet(os.path.join(od.D, 'parcels', 'parcel_panel.parquet'), columns=['parcref', 'x', 'y']).drop_duplicates('parcref').set_index('parcref')
    log('samples', {k: len(v) for k, v in D.items()})
    # check 1: the cached boosting predictions, on these fields, give the published I*
    K = json.load(open(os.path.join(RES, 'w3_k_gain_over_control.json'))); X5 = json.load(open(os.path.join(RES, 'w3_x_delta_ai.json')))['results']
    Q = json.load(open(os.path.join(RES, 'w3_q_tm_clay.json'))); G2 = json.load(open(os.path.join(RES, 'w3_q_ga_sv.json')))['part2']
    worst = 0.0
    for (tag, r), df in D.items():
        P = B[tag, r]; assert all(len(v) == len(df) for p in P.values() for v in p.values()), (tag, r)
        idx = np.where(np.all([np.isfinite(v) for p in P.values() for v in p.values()], axis=0))[0]; got = {n: dai.istar(df.y.values, P[n], idx) for n in P}
        if tag == 'main':
            ref = {'N': X5[f'{r} | A']['Istar']['N']} if r in CTRL else (K['controls']['clean'] if r == 'ctl_clean' else K['options'][r])['Istar']
            if r not in CTRL:
                ref = {**ref, 'N+GA': (G2['controls']['clean'] if r == 'ctl_clean' else G2['options'][r])['Istar']['N+GA']}
        else:
            q = Q['TM' if tag == 'tm' else 'Clay']
            ref = q['part2']['control']['Istar'] if r == 'ctl_clean' else q['families'][f"{r} | {'A' if r in CTRL else 'B'}"]['Istar']
        for n in ref:
            worst = max(worst, abs(got[n] - ref[n])); assert abs(got[n] - ref[n]) < 1e-12, ('differs from published', tag, r, n)
    log(f'check 1 passed: boosting I* equals the published values (largest difference {worst:.1e})')
    keep = set(pd.concat([v.parcref for (t, _), v in D.items() if t == 'main'])); keepT = set(T.parcref)
    F = wc.blocks(keep); ga = {k: wl.ga(v, keep) for k, v in wl.SEAS.items()}; log('main features loaded')
    N, _ = dai.features(keepT, True); TM, CL = tq.fm_emb('tm', keepT), tq.fm_emb('clay', set(T.parcref[T.clay])); log('TM features loaded')
    src = {**{('main', e, k): (ga[k] if e == 'GA' else F[k][e]) for e in ['N'] + E['main'] for k in PERIODS},
           **{(t, 'N', k): N[k] for t in ('tm', 'clay') for k in PERIODS}, **{('tm', 'TM', k): TM[k] for k in PERIODS}, **{('clay', 'Clay', k): CL[k] for k in PERIODS}}
    fill = {}
    for (tag, e, k), d in src.items():
        ids = pd.Index(sorted(keep if tag == 'main' else keepT if tag == 'tm' else set(T.parcref[T.clay])))
        A = d.reindex(ids).values.astype('float64'); fill[f'{tag} | {e} | {k}'] = float(np.isnan(A).mean())
        np.save(os.path.join(C, f'X_{tag}_{e}_{k}.npy'), A)
        pickle.dump(ids, open(os.path.join(C, f'ids_{tag}.pkl'), 'wb'))
    pickle.dump((D, B, xy, fill), open(os.path.join(C, 'samples.pkl'), 'wb')); log('build done')


def shrink(C, T):
    """Code test: 600 fields per sample, labels shuffled within region, boosting predictions cut to the same rows."""
    D, B, xy, fill = pickle.load(open(os.path.join(C, 'samples.pkl'), 'rb'))
    for k, df in D.items():
        ix = np.sort(np.random.default_rng(5).choice(len(df), min(600, len(df)), replace=False)); d = df.iloc[ix].reset_index(drop=True)
        d['y'] = d.groupby('region').y.transform(lambda v: np.random.default_rng(6).permutation(v.values)); D[k] = d
        B[k] = {n: {s: v[ix] for s, v in p.items()} for n, p in B[k].items()}
    pickle.dump((D, B, xy, fill), open(os.path.join(T, 'samples.pkl'), 'wb'))


# ---------------------------------------------------------------- fit
def scaled(X, tr):
    with warnings.catch_warnings():
        warnings.simplefilter('ignore', RuntimeWarning); med = np.nanmedian(X[tr], axis=0)
    med = np.where(np.isfinite(med), med, 0.0); Z = np.where(np.isnan(X), med, X)
    mu, sd = Z[tr].mean(0), Z[tr].std(0); flat = sd < 1e-12
    Z -= mu; Z /= np.where(flat, 1.0, sd); Z[:, flat] = 0.0
    return Z


def fit1(Z, y, tr, c):
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter('always', ConvergenceWarning)
        m = LogisticRegression(C=c, tol=TOL, max_iter=MAXIT, solver='lbfgs').fit(Z[tr], y[tr])
    return m, not any(issubclass(i.category, ConvergenceWarning) for i in w)


def probe(X, y, reg):
    """Leave-one-region-out predictions of the tuned linear model. Returns predictions, chosen C per region, non-converged fits."""
    R = [r for r in sorted(np.unique(reg)) if len(np.unique(y[reg == r])) == 2 and len(np.unique(y[reg != r])) == 2]   # as loro_pred
    auc = {r: np.full((len(R), len(CS)), np.nan) for r in R}; bad = 0
    for i, r in enumerate(R):
        for j in range(i + 1, len(R)):
            s = R[j]; tr = (reg != r) & (reg != s); Z = scaled(X, tr); a, b = reg == r, reg == s
            for c, cv in enumerate(CS):
                m, ok = fit1(Z, y, tr, cv); bad += not ok
                auc[r][j, c] = roc_auc_score(y[b], m.decision_function(Z[b])); auc[s][i, c] = roc_auc_score(y[a], m.decision_function(Z[a]))
    pred, ch = np.full(len(y), np.nan), {}
    for r in R:
        ch[r] = CS[int(np.argmax(np.nanmean(auc[r], axis=0)))]; tr = reg != r; Z = scaled(X, tr)
        m, ok = fit1(Z, y, tr, ch[r]); bad += not ok; pred[reg == r] = m.predict_proba(Z[reg == r])[:, 1]
    return pred, ch, bad


def job(a):
    C, W, tag, r, e, s = a
    f = os.path.join(W, 'pred_' + us(f'{tag}_{r}_{e}_{s}') + '.pkl')
    if os.path.exists(f):
        return 0.0
    t = time.time(); D = pickle.load(open(os.path.join(W, 'samples.pkl'), 'rb'))[0]; df = D[tag, r]
    ix = pickle.load(open(os.path.join(C, f'ids_{tag}.pkl'), 'rb')).get_indexer(df.parcref); assert (ix >= 0).all()
    X = np.hstack([np.load(os.path.join(C, f'X_{tag}_{b}_{p}.npy'), mmap_mode='r')[ix] for p in SETS[s] for b in (['N'] if e == 'N' else ['N', e])])
    out = probe(X, df.y.values, df.region.values)
    pickle.dump(out, open(f + '.tmp', 'wb')); os.replace(f + '.tmp', f)
    log('fitted', tag, r, e, s, f'{X.shape[0]:,} x {X.shape[1]:,}', f'{time.time() - t:.0f}s', 'not converged', out[2])      # no score is printed
    return time.time() - t


def jobs_list(D):
    L = [(t, r, e, s) for (t, r) in D for e in ['N'] + E[t] for s in SETS]
    return sorted(L, key=lambda j: ({'tm': 0, 'clay': 2}.get(j[0], 1), j[2] == 'GA', j[1]))


def fit(C, W, n):
    D = pickle.load(open(os.path.join(W, 'samples.pkl'), 'rb'))[0]; L = jobs_list(D); log('jobs', len(L))
    with mp.get_context('spawn').Pool(n) as p:
        for _ in p.imap_unordered(job, [(C, W, *j) for j in L], chunksize=1):
            pass
    log('fit done')


# ---------------------------------------------------------------- score
def score(W, test):
    import w3_x_delta_ai as dai, w3_c_control_signal as wc
    from scipy.stats import kendalltau
    if test:
        dai.B = 20
    D, B, xy, fill = pickle.load(open(os.path.join(W, 'samples.pkl'), 'rb')); R, edge, tot, bad = {}, {'low': 0, 'high': 0}, 0, 0
    for (t, r), df in D.items():
        P = {}
        for e in ['N'] + E[t]:
            n = 'N' if e == 'N' else f'N+{e}'; P[n] = {}
            for s in SETS:
                pr, ch, b = pickle.load(open(os.path.join(W, 'pred_' + us(f'{t}_{r}_{e}_{s}') + '.pkl'), 'rb')); P[n][s] = pr; bad += b
                for v in ch.values():
                    tot += 1; edge['low'] += v == CS[0]; edge['high'] += v == CS[-1]
        R[t, r] = wc.assess(df, {**P, 'N_boost': B[t, r]['N']}, xy, keep_draws=True); log('scored', t, r)
    out = {'fill_share': fill, 'penalty_at_edge': {**edge, 'fits': tot}, 'not_converged': int(bad), 'samples': {}, 'P1_P3': {}, 'sane': {}, 'P2': {}, 'P4': {}}
    G = ('parcel', 'block_10km')
    for (t, r), v in R.items():
        out['samples'][f'{t} | {r}'] = {'n': v['n'], 'Istar': v['Istar'], 'Istar_boost': {n: dai.istar(D[t, r].y.values, p, np.arange(len(D[t, r]))) for n, p in B[t, r].items()},
                                        'ci95': v['parcel']['ci95']}
    for t in E:
        ad = [f'N+{e}' for e in E[t]]; c = R[t, 'ctl_clean']; out['sane'][t] = bool(abs(c['Istar']['N']) <= CAL)
        for f in OPTIONS:
            v = R[t, f]; I, J = v['Istar'], c['Istar']; row = {}
            q = {'dL': lambda g: {n: v[g]['draws'][n] - v[g]['draws']['N'] for n in ad}, 'dF': lambda g: {n: v[g]['draws'][n] - v[g]['draws']['N_boost'] for n in ad},
                 'K': lambda g: {n: (v[g]['draws'][n] - v[g]['draws']['N']) - (c[g]['draws'][n] - c[g]['draws']['N']) for n in ad}}
            pt = {'dL': {n: I[n] - I['N'] for n in ad}, 'dF': {n: I[n] - I['N_boost'] for n in ad}, 'K': {n: (I[n] - I['N']) - (J[n] - J['N']) for n in ad}}
            H = {k: {g: wc.holm(fn(g), ad) for g in G} for k, fn in q.items()}
            for n in ad:
                x = {k: {'est': pt[k][n], 'ci_holm': H[k]['parcel'][n]['ci_holm'], 'ci_holm_block': H[k]['block_10km'][n]['ci_holm']} for k in H}
                up = {k: x[k]['ci_holm'][0] > 0 for k in x}; x['K_pass'] = bool(up['K'] and pt['K'][n] >= KMIN); x['dF_pass'] = bool(up['dF'])
                x['hidden_gain'] = bool(up['dL'] and up['dF'] and x['K_pass']); row[n[2:]] = x
            out['P1_P3'][f'{t} | {f}'] = row
    for e in ('AlphaEarth', 'TESSERA', 'OE13'):
        v = {c: R['main', c]['Istar'][f'N+{e}'] for c in CTRL}; out['P2'][e] = {**v, 'reading': 'depends on the probe' if all(abs(x) <= CAL for x in v.values()) else 'persists'}
    out['P3'] = {f'{f} | {e}': ('not read' if not out['sane']['main'] else 'not robust' if not (x := out['P1_P3'][f'main | {f}'][e])['K_pass'] else 'robust' if x['dF_pass'] else 'same-method only') for f, e in GAINS}
    out['P1'] = {e: {f: (out['P1_P3'][f'{t} | {f}'][e]['hidden_gain'] if out['sane'][t] else 'not read') for f in OPTIONS} for t, e in (('tm', 'TM'), ('main', 'Presto'), ('main', 'GA'))}
    pr = ['N'] + [f'N+{e}' for e in E['main']]
    for f in OPTIONS:
        s = out['samples'][f'main | {f}']; out['P4'][f] = float(kendalltau([s['Istar'][n] for n in pr], [s['Istar_boost'][n] for n in pr])[0])
    dst = W if test else RES
    json.dump(out, open(os.path.join(dst, 'w3_p_probe_sensitivity.json'), 'w'), indent=1, default=float); report(out, dst); log('score done')


def report(o, dst):
    f3 = lambda v: f'{v:+.3f}'; ci = lambda c: f'{c[0]:+.3f} to {c[1]:+.3f}'
    L = ['# W3-P: does the detection result depend on the scoring method?', '',
         'Run of [w3_p_probe_sensitivity_protocol.md](w3_p_probe_sensitivity_protocol.md) (registered 2 January 2027 before any run). Tuned logistic regression beside the registered boosting. '
         'ΔL: gain over the linear indices. ΔF: gain over the registered boosting indices. K: ΔL minus ΔL on clean buffer strips. Holm intervals over fields; 10 km block intervals in the JSON. '
         'The registered boosting results stay primary.', '', '## Sanity: linear indices on the clean buffer strips (limit ±0.02)', '']
    for t, n in (('main', 'main sample'), ('tm', 'TerraMind sample'), ('clay', 'Clay subsample (not read)')):
        s = o['samples'][f'{t} | ctl_clean']['Istar']; L.append(f'- {n}: linear {f3(s["N"])}, boosting {f3(s["N_boost"])}: **{"passes" if o["sane"][t] else "fails, K not read"}**')
    L += ['', '## P1 · Did boosting hide a gain?', ''] + [f'- {NAME[e]}: ' + ('not read' if 'not read' in v.values() else 'hidden gain for ' + ', '.join(f for f in v if v[f]) if any(v.values()) else '**no hidden gain**') for e, v in o['P1'].items()]
    L += ['', '## P2 · Never-treated controls, indices + AI, linear (limit ±0.02)', '', '| Product | Buffer strips | Management only | Reading |', '|---|---|---|---|']
    for e, v in o['P2'].items():
        L.append(f'| {NAME[e]} | {f3(v[BUF])} | {f3(v[MGT])} | {v["reading"]} |')
    s = [o['samples'][f'main | {c}']['Istar']['N'] for c in CTRL]; L += ['', f'Linear indices alone: {f3(s[0])} and {f3(s[1])}.', '', '## P3 · The eight published gains', '']
    L += [f'- {k.split(" | ")[0]}, {NAME[k.split(" | ")[1]]}: **{v}**' for k, v in o['P3'].items()]
    for t, n in (('main', 'Main sample'), ('tm', 'TerraMind sample'), ('clay', 'Clay subsample (reported, not read)')):
        L += ['', f'## {n}: I* and gains by option', '', '| Option | Indices, boosting | Indices, linear | Product | ΔL | ΔF | K |', '|---|---|---|---|---|---|---|']
        for f in OPTIONS:
            i = o['samples'][f'{t} | {f}']['Istar']
            for e, x in o['P1_P3'][f'{t} | {f}'].items():
                L.append(f'| {f} | {f3(i["N_boost"])} | {f3(i["N"])} | {NAME[e]} | ' + ' | '.join(f'{f3(x[k]["est"])} ({ci(x[k]["ci_holm"])})' for k in ('dL', 'dF', 'K')) + ' |')
    L += ['', "## P4 · Order of products, boosting against linear (Kendall's τ, descriptive)", ''] + [f'- {f}: {v:+.2f}' for f, v in o['P4'].items()]
    g = o['penalty_at_edge']; L += ['', '## Checks', '', f'- Fits that did not converge: {o["not_converged"]}.', f'- Chosen penalty at the lowest C in {g["low"]} and the highest in {g["high"]} of {g["fits"]} folds.', '',
                                    '| Share of values filled | pre | 2020 | 2025 |', '|---|---|---|---|']
    for k in dict.fromkeys(k.rsplit(' | ', 1)[0] for k in o['fill_share']):
        t, e = k.split(' | '); L.append(f'| {"indices" if e == "N" else NAME[e]} ({t}) | ' + ' | '.join(f'{o["fill_share"][f"{k} | {p}"]:.3f}' for p in PERIODS) + ' |')
    open(os.path.join(dst, 'w3_p_probe_sensitivity.md'), 'w').write('\n'.join(L) + '\n')


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('step', choices=['build', 'fit', 'score']); ap.add_argument('--jobs', type=int, default=3); ap.add_argument('--test', action='store_true'); a = ap.parse_args()
    C = os.path.join(LOGS, 'w3p_cache'); W = os.path.join(C, 'test') if a.test else C; os.makedirs(W, exist_ok=True)
    if a.step == 'build':
        shrink(C, W) if a.test else build(C, False)
    elif a.step == 'fit':
        fit(C, W, a.jobs)
    else:
        score(W, a.test)
