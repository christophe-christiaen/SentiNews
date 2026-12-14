"""W3-Z2 Part A (wp3_elms_effect/results/w3_z2_gate_confirmation_protocol.md, registered 14 December 2026): draw the fresh
samples. Only fields in no W3-4 sample; registered sampling procedure (cap 15,000 positives, region-matched comparisons)
with new seeds: positives 101, comparisons 102. Families: cover crops and in-field plots (B and A) and the two controls (A).

Output  shared/data/parcels/w3_z2_fresh_samples.parquet (family, comp, parcref, region, y)   -- not public
        shared/data/parcels/w3_z2_fresh_parcels.parquet (parcref, x, y) for the NDTI extraction -- not public
        wp3_elms_effect/results/w3_z2_sample.md (counts only)
"""
import os, sys
import pandas as pd

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import option_detection as od
import w3_4_model_comparison as mc
import w3_x_delta_ai as dai

FAMS = ['Cover crops', 'In-field flower and bird-food plots', 'Buffer strips (control)', 'Management only (control)']


def sample(pos, comp):
    pos = pos.sample(min(len(pos), od.CAP), random_state=101)
    parts = []
    for r, g in pos.groupby('region'):
        c = comp[comp.region == r]
        if len(c):
            parts.append(c.sample(min(len(g), len(c)), random_state=102))
    return pd.concat([pos.assign(y=1), pd.concat(parts).assign(y=0)])[['parcref', 'region', 'y']]


def main():
    S, _ = dai.samples()
    used = set(pd.concat([d.parcref for d in S.values()]))
    agr, never, mgmt = od.load()
    agr, never, mgmt = (d[~d.parcref.isin(used)] for d in (agr, never, mgmt))
    out = []
    for fam in FAMS:
        cs = set(od.FAMILIES[fam])
        pos = agr[agr.codes.map(lambda c: len(c & cs) > 0)]
        comps = {'A': never} if fam in mc.CONTROLS else {'B': mgmt[~mgmt.parcref.isin(pos.parcref)], 'A': never}
        for k, comp in comps.items():
            out.append(sample(pos, comp).assign(family=fam, comp=k))
    d = pd.concat(out, ignore_index=True)
    assert not d.parcref.isin(used).any()
    P = os.path.join(od.D, 'parcels')
    d.to_parquet(os.path.join(P, 'w3_z2_fresh_samples.parquet'), index=False)
    xy = pd.read_parquet(os.path.join(P, 'parcel_panel.parquet'), columns=['parcref', 'x', 'y']).drop_duplicates('parcref')
    pp = xy[xy.parcref.isin(set(d.parcref))]
    pp.to_parquet(os.path.join(P, 'w3_z2_fresh_parcels.parquet'), index=False)
    g = d.groupby(['family', 'comp']).agg(positives=('y', 'sum'), comparisons=('y', lambda v: int((v == 0).sum())), regions=('region', 'nunique')).reset_index()
    L = ['# W3-Z2 Part A: fresh samples', '',
         'Drawn as registered in [w3_z2_gate_confirmation_protocol.md](w3_z2_gate_confirmation_protocol.md): fields in no W3-4 sample only; '
         'cap 15,000 positives; region-matched comparisons; seeds 101 (positives) and 102 (comparisons). No outcome or score read.', '',
         g.to_markdown(index=False), '', f'Unique fields: {d.parcref.nunique():,}; with coordinates for the NDTI extraction: {len(pp):,}.']
    open(os.path.join(ROOT, 'wp3_elms_effect', 'results', 'w3_z2_sample.md'), 'w').write('\n'.join(L) + '\n')
    print('\n'.join(L))


if __name__ == '__main__':
    main()
