"""W3-Y step 0 (wp3_elms_effect/results/w3_y_betaearth_protocol.md, registered 2 January 2027 before any run):
does AlphaEarth itself give a false signal (I* outside +/-0.02) on the never-treated controls of the TerraMind sample?
AlphaEarth alone, registered boosting, I*, bootstrap (seed 29, 1,000 draws; 10 km blocks beside), all reused unchanged.
No agreement identifier and no name field is read.

Usage   python w3_y_step0.py
Output  wp3_elms_effect/results/w3_y_step0.json (aggregates only)
"""
import json, os
import numpy as np, pandas as pd
import option_detection as od
import w3_4_metric as m
import w3_4_model_comparison as mc
import w3_c_control_signal as wc

T = pd.read_parquet(os.path.join(od.D, 'parcels', 'w3_4_fm_sample.parquet'), columns=['family', 'comp', 'parcref', 'region', 'y'])
T = T[T.family.isin(mc.CONTROLS) & (T.comp == 'A')]
A = mc.features(set(T.parcref))['AlphaEarth']
xy = pd.read_parquet(os.path.join(od.D, 'parcels', 'parcel_panel.parquet'), columns=['parcref', 'x', 'y']).drop_duplicates('parcref').set_index('parcref')
out = {}
for c in mc.CONTROLS:
    df = T[T.family == c][['parcref', 'region', 'y']].reset_index(drop=True)
    X = {k: A[k].reindex(df.parcref).values for k in ('pre', 'y2020', 'post')}
    P = {'AlphaEarth': {'pre': m.loro_pred(df, X['pre']), 'pre+post': m.loro_pred(df, np.hstack([X['pre'], X['post']])),
                        'pre+2020': m.loro_pred(df, np.hstack([X['pre'], X['y2020']]))}}
    r = wc.assess(df, P, xy)
    out[c] = {'n': r['n'], 'missing': float(np.isnan(X['pre']).any(1).mean()), 'Istar': r['Istar']['AlphaEarth'],
              'ci95': r['parcel']['ci95']['AlphaEarth'], 'ci95_block': r['block_10km']['ci95']['AlphaEarth']}
    wc.log(c, out[c])
out['go_on'] = bool(any(abs(out[c]['Istar']) > 0.02 for c in mc.CONTROLS))
json.dump(out, open(os.path.join(mc.RES, 'w3_y_step0.json'), 'w'), indent=1); wc.log('go on to step 1:', out['go_on'])
