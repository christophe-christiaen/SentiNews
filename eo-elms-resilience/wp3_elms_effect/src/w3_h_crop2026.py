"""W3-H 2026 season (wp3_elms_effect/results/w3_h_harvest_protocol.md, record of 14 December 2026): field crop labels
for 2026 from Sentinel-2, because CROME 2026 is not yet published.

Classes as WP1: wheat (AC66, AC32), winter barley (AC63), spring barley (AC01), other. Features: the 36 half-monthly
NDVI/NDRE/NDMI values (March-August, as the harvest index) plus the field's previous-year CROME code (categorical; the
20 most common codes, the rest pooled). HistGradientBoostingClassifier(max_iter=400, learning_rate=0.1, random_state=12),
trained on at most 1,500,000 parcel-seasons (seed 12).
Gate (fixed before training): trained on 2017-2024, tested on CROME 2025; a crop's 2026 labels are used only if its
precision and recall are both >= 0.90. The 2026 labels then come from the same model refitted on 2017-2025.
Labels are provisional until CROME 2026 is published; analyses using them are re-run then.

--attempt2 (second attempt, record of 14 December 2026, after the first failed the gate): adds the February-March
Sentinel-2 establishment counts of Addendum 6 Part F (clear dates, clear dates with NDVI > 0.3, water dates, and green
share = green / clear), extracted for the same fixed set of cereal-land parcels every year; these start in 2018, so
training is 2018-2024 (2018-2025 for the refit). Same classes, model, seed, sample cap and 0.90 gate.

Output  shared/data/parcels/crop_2026_classified[_attempt2].parquet (parcref, crop_2026_pred)   -- not public
        wp3_elms_effect/results/w3_h_crop2026[_attempt2].md, .json   (check figures only)
"""
import glob, json, os, sys
import numpy as np, pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import classification_report, confusion_matrix

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
D = os.path.join(ROOT, 'shared', 'data')
RES = os.path.join(ROOT, 'wp3_elms_effect', 'results')
CROPS = {'wheat': {'AC66', 'AC32'}, 'winter barley': {'AC63'}, 'spring barley': {'AC01'}}
X = [f'{i}_p{k:02d}' for k in range(1, 13) for i in ('ndvi', 'ndre', 'ndmi')]
GATE = 0.90
A2 = '--attempt2' in sys.argv
SUF = '_attempt2' if A2 else ''
EST = ['est_clear', 'est_green', 'est_water', 'est_green_share']


def frame():
    s2 = pd.read_parquet(os.path.join(D, 's2', 's2_parcel_year.parquet'), columns=['parcref', 'year'] + X)
    cr = pd.read_parquet(os.path.join(D, 'parcels', 'parcel_panel.parquet'), columns=['parcref'] + [f'crop_{y}' for y in range(2016, 2026)])
    cr = cr[cr.parcref.isin(s2.parcref.unique())].melt(id_vars='parcref', var_name='year', value_name='lucode')
    cr['year'] = cr.year.str[-4:].astype(int)
    prev = cr.assign(year=cr.year + 1).rename(columns={'lucode': 'prev'})
    d = s2.merge(cr, on=['parcref', 'year'], how='left').merge(prev, on=['parcref', 'year'], how='left')
    lab = pd.Series('other', index=d.index)
    for c, codes in CROPS.items():
        lab[d.lucode.isin(codes)] = c
    d['crop'] = lab.where(d.year <= 2025)
    top = d.loc[d.year <= 2024, 'prev'].value_counts().index[:20]
    if A2:
        parts = []
        for f in glob.glob(os.path.join(D, 's2', 'gee_local_estab', 's2e_*_*.csv')):
            e = pd.read_csv(f); e['year'] = int(f[-8:-4]); parts.append(e)
        e = pd.concat(parts).drop_duplicates(['parcref', 'year']).rename(columns={'clear': 'est_clear', 'high': 'est_green', 'water': 'est_water'})
        e['est_green_share'] = e.est_green / e.est_clear.where(e.est_clear > 0)
        d = d[d.year >= 2018].merge(e[['parcref', 'year'] + EST], on=['parcref', 'year'], how='left')
    d['prev_c'] = pd.Categorical(d.prev.where(d.prev.isin(top), 'other'), categories=list(top) + ['other']).codes
    return d


def fit(tr, seed=12):
    rng = np.random.default_rng(seed)
    tr = tr.iloc[rng.choice(len(tr), min(1_500_000, len(tr)), replace=False)]
    cols = X + (EST if A2 else []) + ['prev_c']
    return HistGradientBoostingClassifier(max_iter=400, learning_rate=0.1, random_state=seed,
                                          categorical_features=[len(cols) - 1]).fit(tr[cols], tr.crop), cols


def main():
    d = frame()
    m, cols = fit(d[d.year <= 2024])
    te = d[d.year == 2025]
    p = m.predict(te[cols])
    rep = classification_report(te.crop, p, output_dict=True, zero_division=0)
    labels = list(CROPS) + ['other']
    check = {c: {k: round(rep[c][k], 3) for k in ('precision', 'recall', 'support')} for c in labels}
    check['accuracy'] = round(rep['accuracy'], 3)
    passes = {c: bool(rep[c]['precision'] >= GATE and rep[c]['recall'] >= GATE) for c in CROPS}
    cm = pd.DataFrame(confusion_matrix(te.crop, p, labels=labels), index=labels, columns=labels)
    out = dict(check_2025=check, gate=GATE, passes=passes, confusion_2025=cm.to_dict())
    if any(passes.values()):
        m2, _ = fit(d[d.year <= 2025])   # same columns as the gated model
        now = d[d.year == 2026]
        pr = pd.Series(m2.predict(now[cols]), index=now.parcref.values)
        keep = pr.where(pr.isin([c for c, ok in passes.items() if ok]) | (pr == 'other'), 'not used (gate failed)')
        pd.DataFrame({'parcref': keep.index, 'crop_2026_pred': keep.values}).to_parquet(os.path.join(D, 'parcels', f'crop_2026_classified{SUF}.parquet'), index=False)
        out['counts_2026'] = keep.value_counts().to_dict()
        out['counts_2025_crome'] = te.crop.value_counts().to_dict()
    json.dump(out, open(os.path.join(RES, f'w3_h_crop2026{SUF}.json'), 'w'), indent=1)
    L = ['# W3-H 2026: crop labels from Sentinel-2 (CROME 2026 not yet published)' + (' — second attempt, with February–March establishment' if A2 else ''), '',
         'Registered in [w3_h_harvest_protocol.md](w3_h_harvest_protocol.md) (record of 14 December 2026) before training. ' +
         ('Second attempt after the first failed the gate ([w3_h_crop2026.md](w3_h_crop2026.md)); adds February–March clear, green and water date counts; trained 2018–2024. ' if A2 else '') + 'Gradient boosting on March–August NDVI/NDRE/NDMI plus the previous-year CROME crop; ' + ('' if A2 else 'trained 2017–2024, ') + 'tested on CROME 2025; '
         f'a crop is used for 2026 only if precision and recall are both ≥ {GATE:.2f}. Labels are provisional until CROME 2026.', '',
         '| Crop | precision 2025 | recall 2025 | fields 2025 | gate |', '|---|---|---|---|---|']
    for c in labels:
        L.append(f"| {c} | {check[c]['precision']:.3f} | {check[c]['recall']:.3f} | {int(check[c]['support']):,} | " + (('passes' if passes[c] else 'fails') if c in passes else '—') + ' |')
    L += ['', f"Overall accuracy 2025: {check['accuracy']:.3f}.", '', '## Confusion on 2025 (rows CROME, columns predicted)', '', cm.to_markdown()]
    if 'counts_2026' in out:
        L += ['', '## 2026 labels (model refitted on 2017–2025)', '', '| Label | fields 2026 | CROME fields 2025 |', '|---|---|---|']
        for k, v in out['counts_2026'].items():
            L.append(f"| {k} | {v:,} | {out['counts_2025_crome'].get(k, 0):,} |")
    open(os.path.join(RES, f'w3_h_crop2026{SUF}.md'), 'w').write('\n'.join(L) + '\n')
    print('\n'.join(L))


if __name__ == '__main__':
    main()
