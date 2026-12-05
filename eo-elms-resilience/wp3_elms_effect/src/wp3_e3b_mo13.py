"""WP3 E3b secondary sample MO13: matching on the precomputed OlmoEarth v1.3 embeddings on the full E3 panel
(wp3_elms_effect/results/wp3_e3b_olmoearth_matching_protocol.md, records of 30 October and 5 December 2026; run plan
fixed before any MO13 statistic). Exploratory, no multiple-testing correction.

MA  section 7 matching + 10 AlphaEarth components (as E3); MO13  + 10 components of OE13 (64 dimensions, mean of
calendar years 2017-2019, fields with one or two years use those). Components fitted on the full sample. Fields without
any OE13 2017-2019 vector are dropped from both samples (like for like; count reported).
R1  MO13 largest standardised difference <= 0.1;  R2  |H1(MO13) - H1(MA)| <= 0.03 and same sign (read only if R1);
R3  cross-balance reported. Estimators: frozen-plan H1-H3 and within cohort, as E3b. MO (the 16 x 16 run) stays primary.

OlmoEarth v1.3 Embeddings by Ai2, OlmoEarth Artifact License (no military or extractive uses).
Output  wp3_elms_effect/results/wp3_e3b_mo13.md, .json (aggregates only)
"""
import json, os, sys
import numpy as np, pandas as pd
from sklearn.decomposition import PCA

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wp3_did as w
import wp3_within_cohort as wc
import wp3_e3b_matching as e3b
from wp3_e3_embeddings import pre_entry_embedding

OEDIR = os.path.join(w.D, 'embeddings', 'oe13_parcels')
AE, OE = e3b.AE, e3b.OE
COLS = [f'O{k:03d}' for k in range(64)]


def oe13_pre_entry(parcrefs):
    acc = cnt = None
    for y in (2017, 2018, 2019):
        d = pd.read_parquet(os.path.join(OEDIR, f'oe13_all_{y}.parquet'), columns=['parcref'] + COLS).drop_duplicates('parcref').set_index('parcref')
        v = d.reindex(parcrefs).values.astype('float64'); ok = ~np.isnan(v).any(axis=1)
        acc = np.where(ok[:, None], v, 0) if acc is None else acc + np.where(ok[:, None], v, 0)
        cnt = ok.astype(int) if cnt is None else cnt + ok
    return acc / np.maximum(cnt, 1)[:, None], cnt


def main():
    d = w.Data(); t = d.t
    oe, cnt = oe13_pre_entry(t.parcref.values)
    keep = cnt > 0; ix = np.flatnonzero(keep)
    counts = dict(panel=int(len(t)), with_oe13=int(keep.sum()), dropped=int((~keep).sum()),
                  dropped_agreement=int(((t.G.values > 0) & ~keep).sum()), years_per_field={int(k): int(v) for k, v in zip(*np.unique(cnt, return_counts=True))})
    print(json.dumps(counts), flush=True)
    ts = t.iloc[ix].reset_index(drop=True).copy(); oe = oe[keep]
    ae, _ = pre_entry_embedding(ts.parcref.values)
    ae = np.where(np.isnan(ae), np.nanmean(ae, axis=0), ae)
    pa, po = PCA(n_components=10, random_state=0).fit(ae), PCA(n_components=10, random_state=0).fit(oe)
    for k in range(10):
        ts[AE[k]] = pa.transform(ae)[:, k]; ts[OE[k]] = po.transform(oe)[:, k]
    counts['variance_10pcs'] = dict(AE=float(pa.explained_variance_ratio_.sum()), OE13=float(po.explained_variance_ratio_.sum()))
    S = {}
    for lab, cols in (('MA', AE), ('MO13', OE)):
        M, _, wt = e3b.match_weighted(ts, cols)
        S[lab] = dict(M=M, bal=e3b.balance(ts, M, wt, cols), treated=int(((ts.G > 0).values & M).sum()), control=int(((ts.G == 0).values & M).sum()))
        print(lab, S[lab]['bal'], S[lab]['treated'], S[lab]['control'], flush=True)
    full = lambda M: np.isin(np.arange(len(t)), ix[M])
    est = {}
    for lab in S:
        mask = full(S[lab]['M'])
        E1 = d.est('ndvi_july_z', pmask=mask); W = w.h1(E1)[:1] + w.h3(E1); th, V, G, _ = E1.run(W)
        E2 = d.est('ndvi_peak_z', pmask=mask); th2, V2, G2, _ = E2.run(w.h2(E2)[:1])
        r = {'H1': w.row('H1', th, V, 0, G), 'H2': w.row('H2', th2, V2, 0, G2), 'H3': w.row('H3', th, V, 1, G)}
        wcr = wc.run(d, mask, ['g'], 'within cohort MO13 ' + lab)
        for h in ('H1', 'H2', 'H3'):
            r[h + ' within cohort'] = wcr[h]['after entry']; r[h + ' within cohort, before entry'] = wcr[h]['before entry']
        est[lab] = r
        print(lab, {k: round(v['est'], 3) for k, v in r.items()}, flush=True)
    R = {}
    R['R1'] = dict(max_smd_MO13=S['MO13']['bal']['max_matched_set'], passes=S['MO13']['bal']['max_matched_set'] <= 0.1)
    h1a, h1o = est['MA']['H1']['est'], est['MO13']['H1']['est']
    R['R2'] = dict(H1_MA=h1a, H1_MO13=h1o, diff=h1o - h1a, passes=bool(abs(h1o - h1a) <= 0.03 and np.sign(h1o) == np.sign(h1a)), read=R['R1']['passes'])
    R['R3'] = dict(max_OE13_in_MA=S['MA']['bal']['max_OE'], max_AE_in_MO13=S['MO13']['bal']['max_AE'])
    out = dict(counts=counts, samples={k: {kk: vv for kk, vv in v.items() if kk != 'M'} for k, v in S.items()}, estimates=est, readings=R,
               full_sample_E3_H1=e3b.H1_FULL_E3, licence='OlmoEarth v1.3 Embeddings, Ai2; OlmoEarth Artifact License')
    json.dump(out, open(os.path.join(w.RES, 'wp3_e3b_mo13.json'), 'w'), indent=1, default=float)
    report(out)


def report(o):
    c, S, E, R = o['counts'], o['samples'], o['estimates'], o['readings']
    L = ['# WP3 E3b secondary sample MO13: matching on OlmoEarth v1.3 precomputed embeddings, full E3 panel (exploratory)', '',
         'Protocol: [wp3_e3b_olmoearth_matching_protocol.md](wp3_e3b_olmoearth_matching_protocol.md), records of 30 October and 5 December 2026. '
         'OE13 = first 64 dimensions, mean of calendar years 2017–2019; 10 components each of OE13 and AlphaEarth, fitted on the full sample. MO (16 × 16 run, subsample) stays primary.', '',
         f"Panel fields {c['panel']:,}; with an OE13 pre-entry vector {c['with_oe13']:,}; dropped {c['dropped']:,} ({c['dropped_agreement']:,} agreement). "
         f"Variance in 10 components: OE13 {c['variance_10pcs']['OE13']:.2f}, AlphaEarth {c['variance_10pcs']['AE']:.2f}.", '',
         '## Balance (largest standardised difference after matching)', '',
         '| Sample | agreement / never-treated fields | covariates | AlphaEarth comps | OE13 comps | above 0.1 |', '|---|---|---|---|---|---|']
    for k, v in S.items():
        b = v['bal']; L.append(f"| {k} | {v['treated']:,} / {v['control']:,} | {b['max_covariates']:.3f} | {b['max_AE']:.3f} | {b['max_OE']:.3f} | {b['n_over_01']} |")
    L += ['', '## Estimates (SE clustered by ERA5 cell)', '', '| Estimate | MA | MO13 |', '|---|---|---|']
    for k in E['MA']:
        L.append(f"| {k} | " + ' | '.join(f"{E[m][k]['est']:+.3f} ({E[m][k]['se']:.3f})" for m in ('MA', 'MO13')) + ' |')
    L += ['', '## Readings fixed in advance', '',
          f"- **R1 · balance:** largest difference in MO13 {R['R1']['max_smd_MO13']:.3f} → {'passes' if R['R1']['passes'] else 'fails: R2 not read'}.",
          f"- **R2 · cushion vs embedding:** H1 MO13 {R['R2']['H1_MO13']:+.3f} vs MA {R['R2']['H1_MA']:+.3f} (difference {R['R2']['diff']:+.3f}) → {'passes' if R['R2']['passes'] else 'fails'}{'' if R['R2']['read'] else ' (not read: R1 failed)'}.",
          f"- **R3 · cross-balance (reported):** OE13 components in MA {R['R3']['max_OE13_in_MA']:.3f}; AlphaEarth components in MO13 {R['R3']['max_AE_in_MO13']:.3f} (against 0.1).",
          f"- Full-sample E3 H1 for reference: +{o['full_sample_E3_H1']:.3f}.", '',
          'A pass shows the drought estimate does not hinge on the embedding; it is not evidence of a scheme effect, which the pre-entry placebo still rules out.', '',
          'OlmoEarth v1.3 Embeddings by Ai2 (Source Cooperative), used under the OlmoEarth Artifact License (no military or extractive uses).']
    open(os.path.join(w.RES, 'wp3_e3b_mo13.md'), 'w').write('\n'.join(L) + '\n')
    print('\n'.join(L))


if __name__ == '__main__':
    main()
