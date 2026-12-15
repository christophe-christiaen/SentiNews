"""WP1 Addendum F (wp1_regional_signal/results/wp1_addendum_f_complementarity_draft.md, registered 14 December 2026):
the fixed field sample for the cutoff-bounded TerraMind and Clay extraction.

150 crop fields per crop x region x season 2018-2025 (seed 41; all fields where fewer exist). Crop and region as in the
WP1 panel (wp1_nowcast.panel). Only membership is used: no yields, no imagery.

Output  shared/data/parcels/wp1_f_sample.parquet   (parcref, year, crop, region, lon, lat, clay=True; not public)
        wp1_regional_signal/results/wp1_f_sample.md
"""
import os
import numpy as np, pandas as pd, pyproj
import wp1_nowcast as w

N, SEED, SEASONS = 150, 41, list(range(2018, 2026))
OUT = os.path.join(w.D, 'parcels', 'wp1_f_sample.parquet')


def main():
    s2 = w.panel()
    s2 = s2[s2.crop.isin(w.CROPS) & s2.year.isin(SEASONS) & s2.region.notna()][['parcref', 'year', 'crop', 'region']]
    s2 = s2.drop_duplicates(['parcref', 'year']).sort_values(['year', 'crop', 'region', 'parcref']).reset_index(drop=True)
    rng = np.random.default_rng(SEED)
    parts = []
    for key, g in s2.groupby(['year', 'crop', 'region'], sort=True):
        parts.append(g.iloc[np.sort(rng.choice(len(g), min(N, len(g)), replace=False))])
    s = pd.concat(parts, ignore_index=True)
    xy = pd.read_parquet(os.path.join(w.D, 'parcels', 'parcel_panel.parquet'), columns=['parcref', 'x', 'y']).drop_duplicates('parcref')
    s = s.merge(xy, on='parcref', how='left')
    assert s.x.notna().all(), 'sample field without centroid'
    s['lon'], s['lat'] = pyproj.Transformer.from_crs(27700, 4326, always_xy=True).transform(s.x.values, s.y.values)
    s = s.drop(columns=['x', 'y']).assign(clay=True)
    s.to_parquet(OUT, index=False)
    n = s.groupby(['crop', 'year']).size().unstack(0)
    short = s.groupby(['year', 'crop', 'region']).size(); short = short[short < N]
    L = ['# WP1 Addendum F: field sample', '',
         f'Drawn {pd.Timestamp.now():%d %B %Y} by `src/wp1_f_sample.py` (seed {SEED}), {N} fields per crop × region × season, '
         'before any imagery was fetched. Only membership was used.', '',
         f'**{len(s):,} field-seasons**, {s.parcref.nunique():,} distinct fields, {s.region.nunique()} regions, seasons '
         f'{SEASONS[0]}–{SEASONS[-1]}.', '', '| Season | ' + ' | '.join(n.columns) + ' |', '|---' * (len(n.columns) + 1) + '|']
    L += [f'| {y} | ' + ' | '.join(f'{v:,}' for v in r.values) + ' |' for y, r in n.iterrows()]
    L += ['', f'Cells with fewer than {N} fields (all taken): {len(short)}' + ('' if short.empty else ' — ' +
          '; '.join(f'{c}, {r}, {y}: {v}' for (y, c, r), v in short.items())), '']
    open(os.path.join(w.RES, 'wp1_f_sample.md'), 'w').write('\n'.join(L))
    print('\n'.join(L))


if __name__ == '__main__':
    main()
