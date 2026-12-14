"""U3: score the blind 2026 wheat nowcast for Scotland and Northern Ireland (wp1_regional_signal/results/u3_protocol.md,
scoring rules in the record of 14 December 2026, fixed before any official regional or NI 2026 figure was opened).

Committed nowcast: wp1_regional_signal/results/u3_nowcast_2026.csv (public 18 October 2026, e99e529).
Targets: gov.scot regional estimates 1991-2026, Table 8 (new ITL2, 2025 on), wheat 2026; Defra UK cereal and oilseed
dataset of 10 December 2026, Regional_wheat sheet, Northern Ireland yield 2026. Both Open Government Licence v3.0.
Per region and cutoff: error = nowcast - official, inside the 80% interval. Per cutoff: mean error, RMSE, coverage,
RMSE of the committed naive baseline ('mean_years'), skill = 1 - RMSE/RMSE(baseline).

Output  wp1_regional_signal/results/u3_score_2026.md, .csv, .json
"""
import json, os
import numpy as np, pandas as pd

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
RES = os.path.join(ROOT, 'wp1_regional_signal', 'results')


def scotland_2026():
    f = os.path.join(ROOT, 'data', 'raw', 'scotland_harvest_2026', 'regional_1991_2026.xlsx')
    raw = pd.read_excel(f, sheet_name='Table 8', header=None)
    h = raw.index[raw[0].astype(str).str.strip() == 'Crop'][0]
    t = raw.iloc[h + 1:].copy(); t.columns = [str(c).strip().split('.')[0] for c in raw.iloc[h]]
    t = t[t.Crop.astype(str).str.strip().str.lower() == 'wheat']
    return {str(r).strip(): float(pd.to_numeric(v, errors='coerce')) for r, v in zip(t.Region, t['2026'])}


def ni_2026():
    f = os.path.join(ROOT, 'data', 'raw', 'defra_cops_2026', 'UK-cops-webseries-20261210.ods')
    v = pd.read_excel(f, engine='odf', sheet_name='Regional_wheat', header=None)
    yrow = v.index[v[0].astype(str).str.contains('Yield', case=False)][0]
    cols = [j for j, x in v.iloc[2].items() if str(x).strip() in ('2026', '2026.0') or str(x).strip().startswith('2026 (')]   # header reads '2026 (4)' (footnote)
    assert len(cols) == 1, 'no single 2026 column'
    r = v.index[(v[0].astype(str).str.strip() == 'Northern Ireland') & (v.index > yrow)][0]
    return float(pd.to_numeric(v.iloc[r, cols[0]], errors='coerce'))


def main():
    nc = pd.read_csv(os.path.join(RES, 'u3_nowcast_2026.csv'))
    off = scotland_2026(); off['Northern Ireland'] = ni_2026()
    nc['official'] = nc.region.map(off)
    assert nc.official.notna().all(), nc[nc.official.isna()]
    nc['error'] = (nc.nowcast_t_ha - nc.official).round(3)
    nc['inside_80'] = (nc.official >= nc.lo80) & (nc.official <= nc.hi80)
    nc['baseline_error'] = (nc.mean_years - nc.official).round(3)
    summ = {}
    for c, g in nc.groupby('cutoff', sort=False):
        r = float(np.sqrt((g.error ** 2).mean())); rb = float(np.sqrt((g.baseline_error ** 2).mean()))
        summ[c] = dict(mean_error=float(g.error.mean()), rmse=r, coverage=int(g.inside_80.sum()), n=int(len(g)), rmse_baseline=rb, skill=1 - r / rb)
    nc.to_csv(os.path.join(RES, 'u3_score_2026.csv'), index=False)
    json.dump(dict(official=off, summary=summ), open(os.path.join(RES, 'u3_score_2026.json'), 'w'), indent=1)
    s = lambda v: f'{v:+.2f}'
    L = ['# U3: blind 2026 wheat nowcast for Scotland and Northern Ireland, scored', '',
         'Nowcast committed publicly 18 October 2026 (e99e529), before any official 2026 Scottish or NI yield was looked at; '
         'scoring rules fixed 14 December 2026 before the regional and NI figures were opened ([u3_protocol.md](u3_protocol.md)). '
         'Targets: Scottish Government final estimates 2026 (regional table, 10 December 2026) and Defra *Cereal and oilseed production in the UK 2026* '
         '(10 December 2026), both Open Government Licence v3.0. Design D1 (England model transferred), Sentinel-2 + weather ridge.', '',
         '| Cutoff | Region | Nowcast | 80% interval | Official | Error | Inside | Baseline (past mean) error |', '|---|---|---|---|---|---|---|---|']
    for _, r in nc.iterrows():
        L.append(f"| {r.cutoff} | {r.region} | {r.nowcast_t_ha:.2f} | {r.lo80:.2f}–{r.hi80:.2f} | {r.official:.2f} | {s(r.error)} | {'yes' if r.inside_80 else 'no'} | {s(r.baseline_error)} |")
    L += ['', '| Cutoff | mean error | RMSE | coverage of 80% intervals | baseline RMSE | skill vs baseline |', '|---|---|---|---|---|---|']
    for c, v in summ.items():
        L.append(f"| {c} | {s(v['mean_error'])} | {v['rmse']:.2f} | {v['coverage']} of {v['n']} | {v['rmse_baseline']:.2f} | {v['skill']:+.2f} |")
    L += ['', 'Five targets per cutoff: descriptive, no test. Skill > 0 means the nowcast beat each region\'s past mean.']
    open(os.path.join(RES, 'u3_score_2026.md'), 'w').write('\n'.join(L) + '\n')
    print('\n'.join(L))


if __name__ == '__main__':
    main()
