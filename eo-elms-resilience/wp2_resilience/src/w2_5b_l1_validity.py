"""W2-5b: is the AlphaEarth stress index (L1) a stress measure? (protocol: w2_5b_l1_validity_protocol.md,
registered 16 December 2026 before any run).

Frame and L1 exactly as W2-5 (imported). Checks:
  V1  correlation of L1 with L0 after cell x season demeaning (also the raw projection before z-scoring); cell bootstrap
  V2  held-out-region shock response: mean L1 in shock minus non-shock seasons, 2021-2025 only; cell bootstrap; by region
  V3  placebo axes on the real embeddings: 20 random directions (seeds 100-119) and one axis fitted with shock labels
      permuted across cells within each season (seed 7); pooled T1, Anderson-Hsiao T1, artefact (point values)
  V4  shock axis fitted on 2021-2025 anomalies only (leave one region out); artefact with interval
  D   descriptive: share clipped at +-6, field normal-season SD of the projection, lag-1 within-field correlation of
      the projection, shock share by season
Intervals: 200 resamples of ERA5 cells (seed 52), as W2-5. Output: w2_5b_l1_validity.md, .json (aggregates only).
"""
import json, os, sys
import numpy as np, pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import parcel_resilience as pr
import w2_5_legacy_ladder as lad

RES, B, SYN = lad.RES, lad.B, lad.SYN
LATE = [2021, 2022, 2023, 2024, 2025]


def anomalies(p):
    e = lad.embeddings(p)
    cols = [c for c in e.columns if c.startswith('A')]
    d = p[['parcref', 'year', 'shock', 'region', 'cell_id_data']].merge(e, on=['parcref', 'year'], how='left')
    assert (d.parcref.values == p.parcref.values).all() and (d.year.values == p.year.values).all()
    X = d[cols].to_numpy('float64')
    nm = d.year.isin(lad.NORMAL).values
    mu = pd.DataFrame(np.where(nm[:, None], X, np.nan), columns=cols).groupby(d.parcref.values).transform('mean').to_numpy()
    A = X - mu
    del X, mu
    return d.drop(columns=cols), A, nm


def zscore(proj, d, nm):
    s = pd.Series(proj)
    sd = s.where(nm).groupby(d.parcref.values).transform('std').values
    m = s.where(nm).groupby(d.parcref.values).transform('mean').values
    return np.clip((proj - m) / sd, -6, 6)


def loro(A, d, shock, fit_rows):
    """Leave-one-region-out shock axis as registered; fit_rows restricts the rows used to fit it."""
    proj = np.full(len(d), np.nan)
    ok = np.isfinite(A).all(1)
    for r in d.region.dropna().unique():
        tr = ok & fit_rows & (d.region != r).values; te = ok & (d.region == r).values
        axis = A[tr & shock].mean(0) - A[tr & ~shock].mean(0)
        proj[te] = -(A[te] @ axis)
    return proj


def permuted_shock(d, seed=7):
    """Shock labels permuted across cells within each season (each season keeps its share of shocked cells)."""
    rng = np.random.default_rng(seed)
    c = d[['cell_id_data', 'year', 'shock']].drop_duplicates(['cell_id_data', 'year']).dropna(subset=['cell_id_data'])
    c = c.sort_values(['year', 'cell_id_data'])
    c['shock_perm'] = c.groupby('year').shock.transform(lambda v: rng.permutation(v.values))
    return d[['cell_id_data', 'year']].merge(c[['cell_id_data', 'year', 'shock_perm']], on=['cell_id_data', 'year'],
                                             how='left').shock_perm.fillna(False).astype(bool).values


def t1(p, col, cells, W):
    T, _, _ = lad.per_cell_sums(p, col)
    T = T.reindex(cells, fill_value=0.0)
    one = np.ones(len(cells))
    f = lambda w: (T.xy.values @ w) / (T.xx.values @ w)
    h = lambda w: (T.zy.values @ w) / (T.zx.values @ w)
    pt = dict(pooled=float(f(one)), anderson_hsiao=float(h(one)))
    pt['artefact'] = pt['pooled'] - pt['anderson_hsiao']
    return pt, (f(W) - h(W)) if W is not None else None


def ci(v):
    return [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))]


def demeaned_corr(p, a, b, cells, W):
    q = p[['cell_id_data', 'year']].assign(a=a, b=b).dropna()
    q['cy'] = q.cell_id_data.astype(str) + '_' + q.year.astype(str)
    w = pr.within(q, ['a', 'b'], 'cy')
    t = pd.DataFrame({'c': q.cell_id_data.values, 'ab': (w.a * w.b).values, 'aa': (w.a ** 2).values,
                      'bb': (w.b ** 2).values}).groupby('c').sum().reindex(cells, fill_value=0.0)
    r = lambda w: (t.ab.values @ w) / np.sqrt((t.aa.values @ w) * (t.bb.values @ w))
    return float(r(np.ones(len(cells)))), ci(r(W)), int(len(q))


def main():
    p = lad.panel()
    d, A, nm = anomalies(p)
    shock = d.shock.values.astype(bool)
    allrows = np.ones(len(d), bool)
    late = d.year.isin(LATE).values
    proj = loro(A, d, shock, allrows)
    p['L1'] = zscore(proj, d, nm)
    p['L1~'], _ = lad.l1_index(p, noise=True)
    cells = np.sort(p.cell_id_data.dropna().unique())
    W = np.random.default_rng(52).multinomial(len(cells), np.full(len(cells), 1 / len(cells)), size=B).T
    out = {}

    # V1
    r, rci, n = demeaned_corr(p, p.L1.values, p.L0.values, cells, W)
    rr, rrci, _ = demeaned_corr(p, proj, p.L0.values, cells, W)
    out['V1'] = dict(corr=r, ci=rci, n=n, corr_raw_projection=rr, ci_raw=rrci, passes=bool(r >= 0.10 and rci[0] > 0))
    print('V1', out['V1'], flush=True)

    # V2 (held-out regions by construction; seasons 2021-2025)
    q = p[['cell_id_data', 'region', 'L1']].assign(s=shock).loc[late].dropna(subset=['L1', 'cell_id_data'])
    t = q.assign(ys=q.L1 * q.s, ns=q.s.astype(float), yn=q.L1 * (~q.s), nn=(~q.s).astype(float)).groupby('cell_id_data')[
        ['ys', 'ns', 'yn', 'nn']].sum().reindex(cells, fill_value=0.0)
    dfn = lambda w: (t.ys.values @ w) / (t.ns.values @ w) - (t.yn.values @ w) / (t.nn.values @ w)
    diff, dci = float(dfn(np.ones(len(cells)))), ci(dfn(W))
    reg = {}
    for g, x in q.groupby('region'):
        reg[g] = dict(diff=float(x.L1[x.s].mean() - x.L1[~x.s].mean()) if x.s.any() and (~x.s).any() else None,
                      parcels=int(p.loc[p.region == g, 'parcref'].nunique()), shock_seasons=int(x.s.sum()))
    big = [v for v in reg.values() if v['parcels'] >= 1000 and v['diff'] is not None]
    neg = sum(v['diff'] < 0 for v in big)
    out['V2'] = dict(diff=diff, ci=dci, by_region=reg, negative_regions=neg, regions_counted=len(big),
                     passes=bool(diff < 0 and dci[1] < 0 and neg >= 2 * len(big) / 3))
    print('V2', {k: v for k, v in out['V2'].items() if k != 'by_region'}, flush=True)

    # registered L1 and noise twin, with intervals
    L1pt, L1dr = t1(p, 'L1', cells, W)
    TWpt, _ = t1(p, 'L1~', cells, None)
    L0pt, _ = t1(p, 'L0', cells, None)

    # V3 placebo axes on the real embeddings
    ok = np.isfinite(A).all(1)
    plac = []
    for s in range(100, 120):
        v = np.random.default_rng(s).normal(size=A.shape[1])
        pr_ = np.where(ok, -(np.nan_to_num(A) @ v), np.nan)
        p['_pl'] = zscore(pr_, d, nm)
        pt, _ = t1(p, '_pl', cells, None); pt['axis'] = f'random seed {s}'; plac.append(pt)
        print('V3', pt, flush=True)
    p['_pl'] = zscore(loro(A, d, permuted_shock(d), allrows), d, nm)
    pt, _ = t1(p, '_pl', cells, None); pt['axis'] = 'permuted shock, seed 7'; plac.append(pt)
    print('V3', pt, flush=True)
    arts = np.array([x['artefact'] for x in plac])
    med = float(np.median(arts))
    out['V3'] = dict(placebo=plac, placebo_median=med, placebo_min=float(arts.min()), placebo_max=float(arts.max()),
                     L1_artefact=L1pt['artefact'],
                     passes=bool(L1pt['artefact'] < arts.min() and L1pt['artefact'] <= med - 0.05),
                     fails_explicitly=bool(abs(med - L1pt['artefact']) <= 0.05))

    # V4 axis fitted on 2021-2025 only
    p['_v4'] = zscore(loro(A, d, shock, late), d, nm)
    V4pt, V4dr = t1(p, '_v4', cells, W)
    out['V4'] = dict(**V4pt, ci=ci(V4dr), L1_artefact=L1pt['artefact'], L1_ci=ci(L1dr), L0_artefact=L0pt['artefact'],
                     passes=bool(abs(V4pt['artefact'] - L1pt['artefact']) <= 0.05 and V4pt['artefact'] <= 0.5 * L0pt['artefact']))
    print('V4', out['V4'], flush=True)

    # D descriptive
    clip = {c: float((p[c].abs() >= 6).mean()) for c in ['L0', 'L1', 'L1~']}
    nsd = pd.Series(proj).where(nm).groupby(d.parcref.values).std()
    allsd = float(np.nanstd(proj))
    lag = pd.Series(proj).groupby(d.parcref.values).shift(1).values
    m = np.isfinite(proj) & np.isfinite(lag)
    shock_by_year = p.assign(s=shock).groupby('year').s.mean().round(3).to_dict()
    out['D'] = dict(clipped_share=clip, normal_sd_quantiles={str(k): float(v) for k, v in nsd.quantile([.1, .25, .5, .75, .9]).items()},
                    projection_sd_all=allsd, lag1_corr_projection=float(np.corrcoef(proj[m], lag[m])[0, 1]),
                    shock_share_by_season={int(k): float(v) for k, v in shock_by_year.items()})
    out['reference'] = dict(L0=L0pt, L1=dict(**L1pt, ci=ci(L1dr)), L1_noise_twin=TWpt)
    print('D', out['D'], flush=True)

    V1, V2, V3 = out['V1']['passes'], out['V2']['passes'], out['V3']['passes']
    out['verdict'] = ('stress measure, helps stands' if (V1 and V2 and V3) else
                      'artefact-free but not stress-specific (no gain)' if not V3 else 'different construct (not comparable)')
    print('VERDICT', out['verdict'], flush=True)
    if SYN:
        return
    json.dump(out, open(os.path.join(RES, 'w2_5b_l1_validity.json'), 'w'), indent=1)
    yn = lambda b: 'yes' if b else 'no'
    f3 = lambda x: f'{x:+.3f}'
    L = ['# W2-5b: is the AlphaEarth stress index (L1) a stress measure?', '',
         'Run of [w2_5b_l1_validity_protocol.md](w2_5b_l1_validity_protocol.md) (registered 16 December 2026 before any run). '
         'Frame and L1 as W2-5; 95% intervals from 200 resamples of ERA5 cells.', '',
         '| Check | Estimate | 95% interval | Passes |', '|---|---|---|---|',
         f"| V1 corr(L1, L0), cell × season demeaned | {f3(out['V1']['corr'])} | {f3(rci[0])} to {f3(rci[1])} | {yn(V1)} |",
         f"| V1 (raw projection, before z-scoring) | {f3(rr)} | {f3(rrci[0])} to {f3(rrci[1])} | — |",
         f"| V2 held-out shock − non-shock L1, 2021–2025 | {f3(diff)} | {f3(dci[0])} to {f3(dci[1])} | {yn(V2)} (negative in {neg} of {len(big)} regions) |",
         f"| V3 L1 artefact against 21 placebo axes | L1 {f3(L1pt['artefact'])}; placebo median {f3(med)} (range {f3(arts.min())} to {f3(arts.max())}) | — | {yn(V3)} |",
         f"| V4 artefact, axis fitted on 2021–2025 | {f3(V4pt['artefact'])} (L1 {f3(L1pt['artefact'])}, L0 {f3(L0pt['artefact'])}) | {f3(out['V4']['ci'][0])} to {f3(out['V4']['ci'][1])} | {yn(out['V4']['passes'])} |",
         '', f"**Verdict for the Paper 1 ladder: {out['verdict']}.**", '',
         '## Placebo axes (V3)', '', '| Axis | pooled T1 | Anderson–Hsiao T1 | artefact |', '|---|---|---|---|']
    L += [f"| {x['axis']} | {f3(x['pooled'])} | {f3(x['anderson_hsiao'])} | {f3(x['artefact'])} |" for x in plac]
    L += ['', '## V2 by region (2021–2025)', '', '| Region | parcels | shock parcel-seasons | shock − non-shock L1 |', '|---|---|---|---|']
    L += [f"| {g} | {v['parcels']:,} | {v['shock_seasons']:,} | {f3(v['diff']) if v['diff'] is not None else '—'} |" for g, v in sorted(reg.items())]
    Dd = out['D']
    L += ['', '## Descriptive (no rule)', '',
          f"- Share clipped at ±6: L0 {clip['L0']:.3f}, L1 {clip['L1']:.3f}, L1 noise twin {clip['L1~']:.3f}.",
          f"- Field normal-season SD of the projection (10/25/50/75/90th percentiles): "
          + ', '.join(f'{v:.3g}' for v in Dd['normal_sd_quantiles'].values()) + f"; SD over all parcel-seasons {allsd:.3g}.",
          f"- Lag-1 within-field correlation of the projection: {Dd['lag1_corr_projection']:+.3f}.",
          '- Share of parcel-seasons in shock: ' + ', '.join(f'{k} {v:.2f}' for k, v in Dd['shock_share_by_season'].items()) + '.',
          f"- Reference (W2-5 code path): L0 artefact {f3(L0pt['artefact'])}; L1 {f3(L1pt['artefact'])}; L1 noise twin {f3(TWpt['artefact'])}.", '']
    open(os.path.join(RES, 'w2_5b_l1_validity.md'), 'w').write('\n'.join(L))
    print('\n'.join(L))


if __name__ == '__main__':
    main()
