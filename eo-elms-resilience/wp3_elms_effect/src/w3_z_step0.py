"""W3-Z agentic geo, Step 0 (wp3_elms_effect/results/w3_z_agentic_geo_protocol.md, registered 14 December 2026):
is there anything for EO models to hand off? Descriptive diagnostic on cached out-of-fold predictions; no model is refitted.

Models: N (Sentinel-2 + NDTI + Sentinel-1; logs/dai_cache_ndti), AlphaEarth, TESSERA, Presto (logs/b9_cache, each alone),
OlmoEarth v1.3 64-d (logs/oe13_cache). Rows are the registered W3-4 samples (options vs management-only land, B;
controls vs never-treated land, A), aligned across caches (checked: AlphaEarth identical in all). Fields with a missing
prediction in any model are dropped.
- Scores are turned into percentile ranks within each model and feature set (pre, pre+post, pre+2020).
- Agreement: Spearman correlation of pre+post ranks for each model pair.
- Shared misses: among positives, the bottom quarter of each model's pre+post ranks; Jaccard overlap for each pair.
- Ceiling (uses labels): each field takes one model, the same for all three feature sets: for positives the one ranking
  it highest on pre+post, for comparisons the lowest. Headroom = I*(ceiling) - I*(N). Because picking with labels inflates
  any score, the same headroom on the two negative controls (no detectable action) is the null; excess headroom =
  headroom - mean headroom of the two controls.
- Go/stop (fixed): go if excess headroom >= 0.02 in at least two option families AND the median pairwise Jaccard of
  misses (option families) is below 0.5.

Output  wp3_elms_effect/results/w3_z_step0.md, .json
"""
import itertools, json, os, pickle, sys
import numpy as np, pandas as pd
from scipy.stats import spearmanr

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import w3_x_delta_ai as dai

LOGS = os.path.join(ROOT, 'logs')
RES = os.path.join(ROOT, 'wp3_elms_effect', 'results')
MODELS = ['N', 'AlphaEarth', 'TESSERA', 'Presto', 'OlmoEarth v1.3']
SETS = ['pre', 'pre+post', 'pre+2020']
CONTROLS = ['Buffer strips (control)', 'Management only (control)']


def load(fam, comp):
    k = fam.replace(' ', '_')
    b = pickle.load(open(os.path.join(LOGS, 'b9_cache', f'pred_{k}.pkl'), 'rb'))
    o = pickle.load(open(os.path.join(LOGS, 'oe13_cache', f'oe13_{k}_{comp}.pkl'), 'rb'))
    d = pickle.load(open(os.path.join(LOGS, 'dai_cache_ndti', f'dai__{k}_{comp}.pkl'), 'rb'))
    assert np.allclose(b['AlphaEarth']['pre+post'], o['AlphaEarth']['pre+post'], equal_nan=True), f'caches not aligned: {fam}'
    return {'N': d['N'], 'AlphaEarth': b['AlphaEarth'], 'TESSERA': b['TESSERA'], 'Presto': b['Presto'], 'OlmoEarth v1.3': o['OE13']}


def rank(v):
    return pd.Series(v).rank(pct=True).values


def main():
    S, _ = dai.samples()
    out = {}
    for (fam, comp), df in S.items():
        if (fam in CONTROLS) != (comp == 'A'):
            continue
        P = load(fam, comp)
        y = df.y.values
        ok = np.all([np.isfinite(P[m][s]) for m in MODELS for s in SETS], axis=0); idx = np.where(ok)[0]
        R = {m: {s: rank(P[m][s][idx]) for s in SETS} for m in MODELS}
        yy = y[idx]; full = np.arange(len(idx))
        ist = {m: dai.istar(yy, R[m], full) for m in MODELS}
        rho = {f'{a} | {b}': float(spearmanr(R[a]['pre+post'], R[b]['pre+post'])[0]) for a, b in itertools.combinations(MODELS, 2)}
        pos = np.where(yy == 1)[0]
        miss = {m: set(pos[R[m]['pre+post'][pos] <= np.quantile(R[m]['pre+post'][pos], 0.25)]) for m in MODELS}
        jac = {f'{a} | {b}': len(miss[a] & miss[b]) / len(miss[a] | miss[b]) for a, b in itertools.combinations(MODELS, 2)}
        M = np.stack([R[m]['pre+post'] for m in MODELS])
        pick = np.where(yy == 1, M.argmax(0), M.argmin(0))
        ceil = {s: np.stack([R[m][s] for m in MODELS])[pick, full] for s in SETS}
        ic = dai.istar(yy, ceil, full)
        out[fam] = dict(comp=comp, n=int(len(idx)), dropped=int(len(df) - len(idx)), Istar=ist, Istar_ceiling=ic, headroom=ic - ist['N'],
                        spearman=rho, jaccard_misses=jac, picked_share={m: float((pick == i).mean()) for i, m in enumerate(MODELS)})
        print(fam, comp, 'n', len(idx), 'ceiling', round(ic, 3), 'N', round(ist['N'], 3), 'median J', round(float(np.median(list(jac.values()))), 3), flush=True)
    null = float(np.mean([out[c]['headroom'] for c in CONTROLS]))
    opts = [f for f in out if f not in CONTROLS]
    for f in out:
        out[f]['excess_headroom'] = out[f]['headroom'] - null
    medJ = float(np.median([v for f in opts for v in out[f]['jaccard_misses'].values()]))
    n_head = sum(out[f]['excess_headroom'] >= 0.02 for f in opts)
    go = bool(n_head >= 2 and medJ < 0.5)
    summ = dict(null_headroom=null, median_jaccard_options=medJ, families_with_excess_headroom=n_head, go=go)
    json.dump(dict(families=out, summary=summ), open(os.path.join(RES, 'w3_z_step0.json'), 'w'), indent=1)
    s = lambda v: f'{v:+.3f}'
    L = ['# W3-Z agentic geo, Step 0: is there anything to hand off?', '',
         'Registered in [w3_z_agentic_geo_protocol.md](w3_z_agentic_geo_protocol.md) on 14 December 2026, before it ran. Cached out-of-fold '
         'predictions of the registered runs; no model refitted. Options against management-only land (B), controls against never-treated land (A). '
         'Ranks within each model; the ceiling picks one model per field **using labels**, so it is an upper bound, and its inflation is measured on the two controls.', '',
         '| Family | comp. | fields | I* N | I* best single | ceiling I* | headroom over N | excess over controls | median Jaccard of misses | median Spearman |',
         '|---|---|---|---|---|---|---|---|---|---|']
    for f, r in out.items():
        best = max((m for m in MODELS), key=lambda m: r['Istar'][m])
        L.append(f"| {f} | {r['comp']} | {r['n']:,} | {s(r['Istar']['N'])} | {s(r['Istar'][best])} ({best}) | {s(r['Istar_ceiling'])} | {s(r['headroom'])} | "
                 f"{s(r['excess_headroom'])} | {np.median(list(r['jaccard_misses'].values())):.2f} | {np.median(list(r['spearman'].values())):.2f} |")
    L += ['', f"Null headroom (mean of the two controls): {s(null)}. Option families with excess headroom ≥ 0.02: {n_head} of {len(opts)}. "
          f"Median pairwise Jaccard of misses over option families: {medJ:.2f}.", '',
          f"**Go/stop (fixed in advance): {'GO — Steps 1–3 may be designed' if go else 'STOP — the models miss largely the same fields: little to hand off'}.**", '',
          '## Pairwise overlap of misses (Jaccard, option families pooled: median)', '', '| Pair | median Jaccard | median Spearman |', '|---|---|---|']
    for pair in out[opts[0]]['jaccard_misses']:
        L.append(f"| {pair} | {np.median([out[f]['jaccard_misses'][pair] for f in opts]):.2f} | {np.median([out[f]['spearman'][pair] for f in opts]):.2f} |")
    L += ['', 'Descriptive; no intervals. Includes OlmoEarth v1.3 Embeddings by Ai2 (Source Cooperative), used under the OlmoEarth Artifact License (no military or extractive uses).']
    open(os.path.join(RES, 'w3_z_step0.md'), 'w').write('\n'.join(L) + '\n')
    print('\n'.join(L))


if __name__ == '__main__':
    main()
