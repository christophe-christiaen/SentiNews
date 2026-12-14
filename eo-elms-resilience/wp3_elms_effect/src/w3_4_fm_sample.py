"""W3-4 ESA-linked models addendum (wp3_elms_effect/results/w3_4_esa_models_protocol.md): the fixed chip subsample.

Registered rule (Sample): from each family's W3-4 comparison sample (same seeds), at most 3,000 positives (seed 30) and
their region-matched comparison parcels; comparison B for the six option families, comparison A for the two negative
controls. Record of 14 December 2026 adds the Clay v1.5 subsample, nested: at most 1,000 positives per family (seed 31)
drawn from the 3,000, with region-matched comparisons drawn from that sample's comparisons (seed 31).
Only sample membership is used here (positive or comparison); no outcome, feature or score is read.

Output  shared/data/parcels/w3_4_fm_sample.parquet  (family, comp, parcref, region, y, clay, lon, lat)  -- not public
        wp3_elms_effect/results/w3_4_fm_sample_summary.json  (counts only)
"""
import json, os
import pandas as pd
import option_detection as od
import w3_4_model_comparison as mc

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))


def draw(s, k, seed):
    pos = s[s.y == 1]; comp = s[s.y == 0]
    pos = pos.sample(min(len(pos), k), random_state=seed)
    parts = [comp[comp.region == r].sample(min(len(g), (comp.region == r).sum()), random_state=seed)
             for r, g in pos.groupby('region') if (comp.region == r).any()]
    return pd.concat([pos] + parts)


def main():
    agr, never, mgmt = od.load()
    out = []
    for fam, cs in od.FAMILIES.items():
        cs = set(cs)
        pos = agr[agr.codes.map(lambda c: len(c & cs) > 0)]
        k = 'A' if fam in mc.CONTROLS else 'B'
        comp = never if k == 'A' else mgmt[~mgmt.parcref.isin(pos.parcref)]
        s = od.sample(pos, comp).reset_index(drop=True)          # the W3-4 comparison sample, same seeds
        s3 = draw(s, 3000, 30)
        s1 = draw(s3, 1000, 31)
        s3 = s3.assign(family=fam, comp=k, clay=s3.parcref.isin(s1.parcref) & s3.index.isin(s1.index))
        out.append(s3)
    d = pd.concat(out, ignore_index=True)
    xy = pd.read_parquet(os.path.join(ROOT, 'shared', 'data', 'parcels', 'wp3_detection_parcels.parquet'), columns=['parcref', 'lon', 'lat']).drop_duplicates('parcref')
    d = d.merge(xy, on='parcref', how='left')
    assert d.lon.notna().all(), f'{d.lon.isna().sum()} parcels without coordinates'
    d[['family', 'comp', 'parcref', 'region', 'y', 'clay', 'lon', 'lat']].to_parquet(os.path.join(ROOT, 'shared', 'data', 'parcels', 'w3_4_fm_sample.parquet'), index=False)
    summ = dict(rows=len(d), unique_parcels=int(d.parcref.nunique()), unique_parcels_clay=int(d[d.clay].parcref.nunique()),
                by_family={f: dict(comp=g.comp.iat[0], positives=int(g.y.sum()), comparisons=int((g.y == 0).sum()), clay_positives=int(g[g.clay].y.sum()), clay_comparisons=int((g.clay & (g.y == 0)).sum()))
                           for f, g in d.groupby('family', sort=False)})
    json.dump(summ, open(os.path.join(ROOT, 'wp3_elms_effect', 'results', 'w3_4_fm_sample_summary.json'), 'w'), indent=1)
    print(json.dumps(summ, indent=1))


if __name__ == '__main__':
    main()
