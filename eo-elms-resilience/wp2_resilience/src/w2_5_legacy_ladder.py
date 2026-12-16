"""W2-5: the geostack ladder on the drought-legacy task (protocol: w2_5_legacy_ladder_protocol.md, registered
15 December 2026 before any run).

Stress index per parcel-season, z-scored against the field's own 2017-2020 seasons, seasons 2017-2025:
  L0   mean of July-NDVI and peak-NDVI z-scores (WP2 as run)
  L1   AlphaEarth: season embedding minus the field's 2017-2020 mean embedding, projected on a weather-shock axis
       (mean anomaly in ERA5 shock seasons minus non-shock seasons, fitted on the other regions), sign set so that
       lower = more stressed, z-scored against the field's normal (sample SD), clipped to +-6 as L0
  L1+  mean of the L0 and L1 z-scores
  L3a  L0 where the season had >= 20 clear Sentinel-2 looks, L1 otherwise
Per rung: pooled T1 (cell x season effects), Anderson-Hsiao T1 (S_t-2 instrument), shuffled-season placebo
(seasons permuted within field, seed 20261012 as WP2), artefact = pooled - Anderson-Hsiao, field-identity share.
Intervals: 200 resamples of ERA5 cells (seed 52). Every estimator is a ratio of sums within cells (cell x season
demeaning nests in cells), so a resample is a weighted sum of per-cell totals: exact, no refitting.
Noise twins (amendment 16 December 2026, after the synthetic check showed that switching indices between seasons lowers
the artefact even with random embeddings): each AI rung is rebuilt from random embeddings (seed 0); R1 also needs the
real rung's artefact below its twin's (95% interval of the difference above zero).
Output: wp2_resilience/results/w2_5_legacy_ladder.md, .json (aggregates only)
"""
import glob, json, os, sys
import numpy as np, pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import parcel_resilience as pr
import within_field_check as wf

RES = os.path.join(pr.ROOT, 'wp2_resilience', 'results')
YEARS, NORMAL = list(range(2017, 2026)), [2017, 2018, 2019, 2020]
LOOKS, B = 20, 200
SYN = '--synthetic' in sys.argv
RUNGS = ['L0', 'L1', 'L1+', 'L3a']
BETA_N4_T9 = 0.125   # W2-4 closed form, estimated SD, n = 4, T = 9


def panel():
    p = pd.read_parquet(os.path.join(pr.D, 's2', 's2_parcel_year.parquet'),
                        columns=['parcref', 'year', 'ndvi_july_z', 'ndvi_peak_z', 'cell_id_data', 'dry_shock', 'heat_shock', 'clear_looks'])
    p = p[p.year.isin(YEARS)].copy()
    p['L0'] = p[['ndvi_july_z', 'ndvi_peak_z']].mean(axis=1).clip(-6, 6)
    p['shock'] = p.dry_shock.fillna(False).astype(bool) | p.heat_shock.fillna(False).astype(bool)
    reg = pd.read_parquet(os.path.join(RES, 'parcel_resilience.parquet'), columns=['parcref', 'region'])
    return p.merge(reg, on='parcref', how='left').sort_values(['parcref', 'year']).reset_index(drop=True)


def embeddings(p, noise=False):
    cols = [f'A{k:02d}' for k in range(64)]
    if SYN or noise:
        rng = np.random.default_rng(0)
        E = rng.normal(size=(len(p), 64)).astype('float32')
        return pd.DataFrame(E, columns=cols).assign(parcref=p.parcref.values, year=p.year.values)
    parts = []
    for y in YEARS:
        for f in sorted(glob.glob(os.path.join(pr.D, 'embeddings', 'parcels', f'aef_*_{y}.parquet'))):
            parts.append(pd.read_parquet(f, columns=['parcref'] + cols).assign(year=y))
    return pd.concat(parts, ignore_index=True)


def l1_index(p, noise=False):
    e = embeddings(p, noise)
    cols = [c for c in e.columns if c.startswith('A')]
    d = p[['parcref', 'year', 'shock', 'region']].merge(e, on=['parcref', 'year'], how='left')
    X = d[cols].to_numpy('float64')
    nm = d.year.isin(NORMAL).values
    mu = pd.DataFrame(np.where(nm[:, None], X, np.nan), columns=cols).groupby(d.parcref.values).transform('mean').to_numpy()
    A = X - mu                                                      # anomaly against the field's own normal
    proj = np.full(len(d), np.nan)
    ok = np.isfinite(A).all(1)
    for r in d.region.dropna().unique():
        tr = ok & (d.region != r).values; te = ok & (d.region == r).values
        axis = A[tr & d.shock.values].mean(0) - A[tr & ~d.shock.values].mean(0)
        proj[te] = -(A[te] @ axis)                                  # lower = more stressed, as L0
    s = pd.Series(proj)
    sd = s.where(nm).groupby(d.parcref.values).transform('std').values
    m = s.where(nm).groupby(d.parcref.values).transform('mean').values
    return np.clip((proj - m) / sd, -6, 6), d


def per_cell_sums(p, col, rng_shuffle=None):
    """Per-cell totals for pooled T1 (Sxy, Sxx) and Anderson-Hsiao T1 (Szy, Szx), after cell x season demeaning."""
    q = p[['parcref', 'year', 'cell_id_data', col]].rename(columns={col: 'S'}).copy()
    if rng_shuffle is not None:
        q['S'] = q.groupby('parcref').S.transform(lambda v: rng_shuffle.permutation(v.values))
    g = q.groupby('parcref').S
    q['S_l1'], q['S_l2'] = g.shift(1), g.shift(2)
    q['cy'] = q.cell_id_data.astype(str) + '_' + q.year.astype(str)
    a = q.dropna(subset=['S', 'S_l1', 'cell_id_data'])
    w = pr.within(a, ['S', 'S_l1'], 'cy')
    t = pd.DataFrame({'c': a.cell_id_data.values, 'xy': (w.S * w.S_l1).values, 'xx': (w.S_l1 ** 2).values}).groupby('c').sum()
    b = q.assign(dS=q.S - q.S_l1, dS_l1=q.S_l1 - q.S_l2).dropna(subset=['dS', 'dS_l1', 'S_l2', 'cell_id_data'])
    w = pr.within(b, ['dS', 'dS_l1', 'S_l2'], 'cy')
    u = pd.DataFrame({'c': b.cell_id_data.values, 'zy': (w.S_l2 * w.dS).values, 'zx': (w.S_l2 * w.dS_l1).values}).groupby('c').sum()
    return t.join(u, how='outer').fillna(0.0), len(a), len(b)


def icc(p, col):
    s = p[['parcref', col]].dropna()
    return float(s.groupby('parcref')[col].transform('mean').var() / s[col].var())


def main():
    p = panel()
    p['L1'], _ = l1_index(p)
    p['L1+'] = p[['L0', 'L1']].mean(axis=1, skipna=False)
    p['L3a'] = np.where(p.clear_looks >= LOOKS, p.L0, p.L1)
    # noise twins (amendment of 16 December 2026): the same rungs built from random embeddings (seed 0)
    p['L1~'], _ = l1_index(p, noise=True)
    p['L1+~'] = p[['L0', 'L1~']].mean(axis=1, skipna=False)
    p['L3a~'] = np.where(p.clear_looks >= LOOKS, p.L0, p['L1~'])
    cells = np.sort(p.cell_id_data.dropna().unique())
    W = np.random.default_rng(52).multinomial(len(cells), np.full(len(cells), 1 / len(cells)), size=B).T  # cells x B
    est, draws, info = {}, {}, {}
    for r in RUNGS + [f'{x}~' for x in RUNGS[1:]]:
        T, n_pool, n_ah = per_cell_sums(p, r)
        Ts, _, _ = per_cell_sums(p, r, np.random.default_rng(20261012))
        T, Ts = T.reindex(cells, fill_value=0.0), Ts.reindex(cells, fill_value=0.0)
        f = lambda M, w: (M.xy.values @ w) / (M.xx.values @ w)
        h = lambda M, w: (M.zy.values @ w) / (M.zx.values @ w)
        one = np.ones(len(cells))
        est[r] = dict(pooled=float(f(T, one)), anderson_hsiao=float(h(T, one)), shuffled=float(f(Ts, one)),
                      artefact=float(f(T, one) - h(T, one)), field_identity=icc(p, r), n_pooled=int(n_pool), n_ah=int(n_ah),
                      coverage=float(p[r].notna().mean()))
        draws[r] = dict(pooled=f(T, W), ah=h(T, W), shuffled=f(Ts, W))
        draws[r]['artefact'] = draws[r]['pooled'] - draws[r]['ah']
        ci = lambda v: [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))]
        info[r] = {k: ci(v) for k, v in draws[r].items()}
        print(r, {k: round(v, 3) if isinstance(v, float) else v for k, v in est[r].items()}, flush=True)
    read = {}
    for r in RUNGS[1:]:
        d_art = draws['L0']['artefact'] - draws[r]['artefact']
        d_sh = draws[r]['shuffled'] - draws['L0']['shuffled']
        d_tw = draws[f'{r}~']['artefact'] - draws[r]['artefact']
        R1 = bool(est[r]['artefact'] <= 0.5 * est['L0']['artefact'] and np.percentile(d_art, 2.5) > 0 and np.percentile(d_tw, 2.5) > 0)
        R2 = bool(abs(est[r]['anderson_hsiao'] - est['L0']['anderson_hsiao']) <= 0.05)
        R3 = bool(np.percentile(d_sh, 2.5) > 0)
        verdict = 'helps' if (R1 and R2 and not R3) else ('shortcut' if (R3 or (not R1 and est[r]['pooled'] > est['L0']['pooled'])) else 'no gain')
        read[r] = dict(R1=R1, R2=R2, R3=R3, verdict=verdict,
                       below_noise_twin_ci=[float(np.percentile(d_tw, 2.5)), float(np.percentile(d_tw, 97.5))],
                       twin=est[f'{r}~'],
                       artefact_reduction_ci=[float(np.percentile(d_art, 2.5)), float(np.percentile(d_art, 97.5))],
                       shuffled_excess_ci=[float(np.percentile(d_sh, 2.5)), float(np.percentile(d_sh, 97.5))])
    if SYN:
        print(json.dumps(read, indent=1)); return
    json.dump(dict(estimates=est, intervals=info, readings=read, closed_form_no_carryover=BETA_N4_T9), open(os.path.join(RES, 'w2_5_legacy_ladder.json'), 'w'), indent=1)
    names = {'L0': 'L0 indices', 'L1': 'L1 AlphaEarth', 'L1+': 'L1+ indices + AlphaEarth', 'L3a': 'L3a cloud hand-off'}
    fm = lambda r, k, c: f"{est[r][k]:+.3f} ({info[r][c][0]:+.3f} to {info[r][c][1]:+.3f})"
    L = ['# W2-5: the geostack ladder on the drought-legacy task', '',
         'Run of [w2_5_legacy_ladder_protocol.md](w2_5_legacy_ladder_protocol.md) (registered 15 December 2026 before any run). '
         '381,400 cereal parcels, seasons 2017–2025, field normal 2017–2020. T1 = S_t on S_t−1 with cell × season effects; '
         '95% intervals from 200 resamples of ERA5 cells. Closed-form value with no carry-over (n = 4, T = 9): '
         f'+{BETA_N4_T9:.3f}.', '',
         '| Rung | coverage | pooled T1 | Anderson–Hsiao T1 | artefact (pooled − AH) | shuffled placebo | field identity |',
         '|---|---|---|---|---|---|---|']
    names.update({f'{x}~': names[x] + ', noise twin' for x in RUNGS[1:]})
    for r in RUNGS + [f'{x}~' for x in RUNGS[1:]]:
        L.append(f"| {names[r]} | {est[r]['coverage']:.3f} | {fm(r, 'pooled', 'pooled')} | {fm(r, 'anderson_hsiao', 'ah')} | "
                 f"{fm(r, 'artefact', 'artefact')} | {fm(r, 'shuffled', 'shuffled')} | {est[r]['field_identity']:.2f} |")
    L += ['', '## Readings (rules fixed in advance)', '',
          '| Rung | R1 reduces artefact (L0 − rung, 95%) | below noise twin (twin − rung, 95%) | R2 same within-field answer | R3 more field identity (rung − L0 placebo, 95%) | verdict |',
          '|---|---|---|---|---|---|']
    for r in RUNGS[1:]:
        o = read[r]; a, s, t = o['artefact_reduction_ci'], o['shuffled_excess_ci'], o['below_noise_twin_ci']
        L.append(f"| {names[r]} | {'yes' if o['R1'] else 'no'} ({a[0]:+.3f} to {a[1]:+.3f}) | {t[0]:+.3f} to {t[1]:+.3f} | {'yes' if o['R2'] else 'no'} | "
                 f"{'yes' if o['R3'] else 'no'} ({s[0]:+.3f} to {s[1]:+.3f}) | **{o['verdict']}** |")
    L += ['', 'R1: rung artefact at most half of L0\'s, the interval of the reduction above zero, and (amendment of 16 December) the interval of (noise twin − rung) above zero. R2: Anderson–Hsiao within '
          '0.05 of L0\'s. R3: shuffled-season placebo above L0\'s (interval above zero). Verdict: helps = R1 and R2 and not R3; '
          'shortcut = R3, or R1 failing with a larger pooled T1 than L0; no gain otherwise.', '']
    open(os.path.join(RES, 'w2_5_legacy_ladder.md'), 'w').write('\n'.join(L))
    print('\n'.join(L))


if __name__ == '__main__':
    main()
