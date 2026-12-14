"""W3-Z agentic geo, Step 1 (wp3_elms_effect/results/w3_z_agentic_geo_protocol.md, record of 14 December 2026):
competence signals per field and model, from inputs only. No label, score or outcome is read.

Fields: union of the registered W3-4 samples (all families, both comparisons). Periods: pre (2018-2019), y2020, post (2025).
Signals
- s2_clear: clear Sentinel-2 observations over the 12 half-months March-August (sum of n_pXX), mean over the period's years;
  s2_gap: share of those half-months with no clear observation. (Field-level; shared by every model that uses Sentinel-2.)
- s1_n: Sentinel-1 scenes over the 22 half-months of the farm season; s1_gap: share of half-months with none.
- ood_pct (per model): the field's Mahalanobis distance on the model's first 10 principal components, fitted on fields of
  the other regions (leave-one-region-out, as the classifiers), as a percentile of those fields' own distances; ood = ood_pct > 0.99.
- Season fit (per model, declared constants): which part of the year the model's inputs see.
- Geometry: not available for RPA parcels in the project data, and every model in the current pool is point-based, so it
  carries no information yet; added with TerraMind/Clay chips.

Output  shared/data/w3z/step1_signals.parquet (parcref, period, signals per model)   -- not public
        wp3_elms_effect/results/w3_z_step1.md, .json   (distributions only)
"""
import glob, json, os, sys
import numpy as np, pandas as pd

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import option_detection as od
import w3_4_model_comparison as mc
import w3_x_delta_ai as dai
from w3_x_oe13 import oe13

RES = os.path.join(ROOT, 'wp3_elms_effect', 'results')
OUT = os.path.join(ROOT, 'shared', 'data', 'w3z')
PERIODS = {'pre': [2018, 2019], 'y2020': [2020], 'post': [2025]}
SEASON = {'N': 'Sentinel-2 March–August; Sentinel-1 whole farm season (October–September)',
          'AlphaEarth': 'calendar year (January–December), annual embedding',
          'TESSERA': 'calendar year, annual embedding from Sentinel-1 and -2 time series',
          'Presto': 'farm season October–September, monthly inputs (sees winter)',
          'OlmoEarth v1.3': 'calendar year, twelve 30-day mosaics of Sentinel-1, -2 and Landsat'}


def counts(folder, prefix, n_half, keep, years):
    cols = [f'n_p{k:02d}' for k in range(1, n_half + 1)]
    parts = []
    for y in years:
        for f in glob.glob(os.path.join(od.D, folder, f'{prefix}_*_{y}.csv')):
            d = pd.read_csv(f, usecols=['parcref'] + cols); parts.append(d[d.parcref.isin(keep)])
    d = pd.concat(parts)
    d['n'] = d[cols].fillna(0).sum(1); d['gap'] = (d[cols].fillna(0) == 0).mean(1)
    return d.groupby('parcref')[['n', 'gap']].mean()


def ood(F, region):
    """Leave-one-region-out Mahalanobis percentile on 10 PCs."""
    X = F.reindex(region.index)
    ok = X.notna().all(1).values
    out = pd.Series(np.nan, index=region.index)
    for r in region.unique():
        tr = (region != r).values & ok; te = (region == r).values & ok
        A = X.values[tr]; mu = A.mean(0); sd = A.std(0) + 1e-9
        Z = (A - mu) / sd
        _, s, Vt = np.linalg.svd(Z[np.random.default_rng(0).choice(len(Z), min(len(Z), 50_000), replace=False)], full_matrices=False)
        V = Vt[:10].T; lam = (s[:10] ** 2) / (min(len(Z), 50_000) - 1)
        d_tr = np.sqrt((((Z @ V) ** 2) / lam).sum(1))
        d_te = np.sqrt(((((X.values[te] - mu) / sd @ V) ** 2) / lam).sum(1))
        out[te] = np.searchsorted(np.sort(d_tr), d_te) / len(d_tr)
    return out


def main():
    S, _ = dai.samples()
    region = pd.concat([d[['parcref', 'region']] for d in S.values()]).drop_duplicates('parcref').set_index('parcref').region
    keep = set(region.index)
    E = mc.features(keep)
    N, _ = dai.features(keep, True)
    F = {'N': N, 'AlphaEarth': E['AlphaEarth'], 'TESSERA': E['TESSERA'], 'Presto': E['Presto'],
         'OlmoEarth v1.3': {k: oe13(y, keep, 64) for k, y in (('pre', [2018, 2019]), ('y2020', [2020]), ('post', [2025]))}}
    rows = []
    for per, yrs in PERIODS.items():
        s2 = counts(os.path.join('s2', 'gee_local'), 's2', 12, keep, yrs).add_prefix('s2_')
        s1 = counts(os.path.join('s1', 'gee_local'), 's1', 22, keep, yrs).add_prefix('s1_')
        t = pd.DataFrame(index=region.index).join(s2).join(s1)
        for m in F:
            t[f'ood_pct|{m}'] = ood(F[m][per], region)
        t['period'] = per
        rows.append(t.reset_index())
        print(per, 'done', flush=True)
    d = pd.concat(rows, ignore_index=True).rename(columns={'s2_n': 's2_clear', 's1_n': 's1_n'})
    os.makedirs(OUT, exist_ok=True)
    d.to_parquet(os.path.join(OUT, 'step1_signals.parquet'), index=False)
    summ = {}
    for per, g in d.groupby('period', sort=False):
        summ[per] = {'fields': int(len(g)),
                     's2_clear': {q: float(g.s2_clear.quantile(q)) for q in (0.05, 0.25, 0.5, 0.75)},
                     's2_gap_mean': float(g.s2_gap.mean()), 's2_clear_below_5_share': float((g.s2_clear < 5).mean()),
                     's1_n_median': float(g.s1_n.median()), 's1_gap_mean': float(g.s1_gap.mean()),
                     'missing_s2': float(g.s2_clear.isna().mean()), 'missing_s1': float(g.s1_n.isna().mean()),
                     'ood_share': {m: float((g[f'ood_pct|{m}'] > 0.99).mean()) for m in F},
                     'ood_missing': {m: float(g[f'ood_pct|{m}'].isna().mean()) for m in F}}
    post = d[d.period == 'post']
    oc = post[[f'ood_pct|{m}' for m in F]].rank(pct=True).corr(method='spearman')
    oc.index = oc.columns = list(F)
    json.dump(dict(summary=summ, season=SEASON, ood_rank_corr_post=oc.round(3).to_dict()), open(os.path.join(RES, 'w3_z_step1.json'), 'w'), indent=1)
    L = ['# W3-Z agentic geo, Step 1: competence signals (inputs only)', '',
         'Registered in [w3_z_agentic_geo_protocol.md](w3_z_agentic_geo_protocol.md) (record of 14 December 2026) before it ran. '
         f'{len(region):,} fields (union of the registered W3-4 samples); no label, score or outcome read.', '',
         '## Data signals', '', '| Period | S2 clear obs (5%/25%/50%/75%) | share < 5 clear | S2 half-months with none | S1 scenes (median) | S1 half-months with none | no S2 / no S1 data |',
         '|---|---|---|---|---|---|---|']
    for per, v in summ.items():
        q = v['s2_clear']
        L.append(f"| {per} | {q[0.05]:.0f} / {q[0.25]:.0f} / {q[0.5]:.0f} / {q[0.75]:.0f} | {v['s2_clear_below_5_share']:.1%} | {v['s2_gap_mean']:.1%} | {v['s1_n_median']:.0f} | {v['s1_gap_mean']:.1%} | {v['missing_s2']:.1%} / {v['missing_s1']:.1%} |")
    L += ['', '## Out of range (share of fields beyond the 99th percentile of other regions)', '', '| Period | ' + ' | '.join(F) + ' |', '|---|' + '---|' * len(F)]
    for per, v in summ.items():
        L.append(f'| {per} | ' + ' | '.join(f"{v['ood_share'][m]:.1%}" for m in F) + ' |')
    L += ['', 'Rank correlation of the models\' out-of-range percentiles, post period (low = models are unsure about different fields):', '', oc.round(2).to_markdown(), '',
          '## Season fit (declared)', '', '| Model | inputs see |', '|---|---|'] + [f'| {m} | {s} |' for m, s in SEASON.items()]
    L += ['', 'Geometry: no field outlines in the project data and all current models are point-based; added with TerraMind/Clay. '
          'Includes OlmoEarth v1.3 Embeddings by Ai2 (Source Cooperative), used under the OlmoEarth Artifact License (no military or extractive uses).']
    open(os.path.join(RES, 'w3_z_step1.md'), 'w').write('\n'.join(L) + '\n')
    print('\n'.join(L))


if __name__ == '__main__':
    main()
