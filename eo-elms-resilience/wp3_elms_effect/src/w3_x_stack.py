"""Addendum 5, complementarity test (wp3_elms_effect/results/w3_x_addendum5_products_protocol.md, record of
14 December 2026, fixed before any statistic): does assembling the AI embeddings add what no single one does?

STACK = AlphaEarth + TESSERA + Presto + OE13 (64) concatenated. Frame of the registered ΔAI run.
(i) I*(N + STACK) - I*(N); (ii) I*(N + STACK) - I*(N + AlphaEarth); (iii) I*(STACK) - I*(AlphaEarth). Comparison B, six
option families, Holm across the six for each test. Calibration and invariance for STACK and N + STACK.

Usage   python w3_x_stack.py DAI_CACHE OE13_CACHE STACK_CACHE
        DAI_CACHE = logs/dai_cache_ndti, OE13_CACHE = logs/oe13_cache (AlphaEarth alone), STACK_CACHE = new folder.
Output  wp3_elms_effect/results/w3_x_stack.md, .json (aggregates only)
"""
import argparse, json, os, pickle
import numpy as np, pandas as pd
import option_detection as od
import w3_4_metric as m
import w3_4_model_comparison as mc
import w3_x_delta_ai as dai
from w3_x_oe13 import oe13, holm_rows

RES = mc.RES
TESTS = {'i': ('N+STACK', 'N'), 'ii': ('N+STACK', 'N+AlphaEarth'), 'iii': ('STACK', 'AlphaEarth')}


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('dai_cache'); ap.add_argument('oe13_cache'); ap.add_argument('cache')
    a = ap.parse_args(); os.makedirs(a.cache, exist_ok=True)
    S, _ = dai.samples()
    keep = set(pd.concat([d.parcref for d in S.values()]))
    E = mc.features(keep)
    N, _ = dai.features(keep, True)
    O = {'pre': oe13([2018, 2019], keep, 64), 'y2020': oe13([2020], keep, 64), 'post': oe13([2025], keep, 64)}
    ST = {k: pd.concat([E['AlphaEarth'][k], E['TESSERA'][k], E['Presto'][k], O[k]], axis=1) for k in ('pre', 'y2020', 'post')}
    print('STACK widths', {k: v.shape for k, v in ST.items()}, flush=True)
    xy = pd.read_parquet(os.path.join(od.D, 'parcels', 'parcel_panel.parquet'), columns=['parcref', 'x', 'y']).drop_duplicates('parcref').set_index('parcref')

    res = {}
    for (fam, comp), df in S.items():
        key = f'{fam}_{comp}'.replace(' ', '_')
        Pd = pickle.load(open(os.path.join(a.dai_cache, f'dai__{key}.pkl'), 'rb'))
        Po = pickle.load(open(os.path.join(a.oe13_cache, f'oe13_{key}.pkl'), 'rb'))
        f = os.path.join(a.cache, f'stack_{key}.pkl')
        if os.path.exists(f):
            Ps = pickle.load(open(f, 'rb'))
        else:
            Ps = {}
            for name in ('STACK', 'N+STACK'):
                def g(k):
                    X = ST[k].reindex(df.parcref).values
                    return X if name == 'STACK' else np.hstack([N[k].reindex(df.parcref).values, X])
                sets = {'pre': g('pre'), 'pre+post': np.hstack([g('pre'), g('post')]), 'pre+2020': np.hstack([g('pre'), g('y2020')])}
                Ps[name] = {k: m.loro_pred(df, X) for k, X in sets.items()}
            pickle.dump(Ps, open(f, 'wb'))
        P = {'N': Pd['N'], 'N+AlphaEarth': Pd['AlphaEarth'], 'AlphaEarth': Po['AlphaEarth'], **Ps}
        y = df.y.values
        ok = np.all([np.isfinite(v) for mp in P.values() for v in mp.values()], axis=0); idx = np.where(ok)[0]
        point = {n: dai.istar(y, P[n], idx) for n in P}
        r = {'n': int(len(idx)), 'Istar': point}
        for lab, G in (('parcel', dai.groups_parcel(df, idx)), ('block_10km', dai.groups_block(df, idx, xy))):
            D = dai.draws(y, P, G)
            r[lab] = {'draws': D, 'Istar_ci': {n: [float(np.quantile(D[n], .025)), float(np.quantile(D[n], .975))] for n in P}}
        res[(fam, comp)] = r
        print(fam, comp, {n: round(v, 3) for n, v in point.items()}, flush=True)

    names = ['N', 'AlphaEarth', 'N+AlphaEarth', 'STACK', 'N+STACK']
    calib = {n: {c: res[(c, 'A')]['Istar'][n] for c in mc.CONTROLS} for n in names}
    passes = {n: all(abs(v) <= 0.02 for v in calib[n].values()) for n in names}
    inv = {f: {n: abs(res[(f, 'A')]['Istar'][n] - res[(f, 'B')]['Istar'][n]) for n in names} for f in mc.OPTIONS}
    tests = {}
    for t, (hi, lo) in TESTS.items():
        for lab in ('parcel', 'block_10km'):
            tests[f'{t} | {lab}'] = holm_rows([(f, res[(f, 'B')][lab]['draws'][hi] - res[(f, 'B')][lab]['draws'][lo],
                                                res[(f, 'B')]['Istar'][hi] - res[(f, 'B')]['Istar'][lo]) for f in mc.OPTIONS])
    read = {}
    for f in mc.OPTIONS:
        i_up = tests['i | parcel'][f]['ci_holm'][0] > 0; iii_up = tests['iii | parcel'][f]['ci_holm'][0] > 0
        read[f] = dict(assembling_adds_to_indices=bool(i_up and passes['N+STACK'] and inv[f]['N+STACK'] < 0.03), i_interval_above_zero=bool(i_up),
                       complementary=bool(iii_up and passes['STACK']), iii_interval_above_zero=bool(iii_up))
    strip = {f'{k[0]} | {k[1]}': {'n': v['n'], 'Istar': v['Istar'], **{lab: {'Istar_ci': v[lab]['Istar_ci']} for lab in ('parcel', 'block_10km')}} for k, v in res.items()}
    out = dict(results=strip, calibration=calib, calibration_pass=passes, invariance=inv, tests=tests, reading=read,
               licence='includes OlmoEarth v1.3 Embeddings, Ai2; OlmoEarth Artifact License')
    json.dump(out, open(os.path.join(RES, 'w3_x_stack.json'), 'w'), indent=1, default=float)
    report(out)


def report(o):
    s = lambda v: f'{v:+.3f}'
    R, C, Pp, T = o['results'], o['calibration'], o['calibration_pass'], o['tests']
    L = ['# Addendum 5 · Complementarity test: do the AI embeddings add more together than alone?', '',
         'Registered in the record of [w3_x_addendum5_products_protocol.md](w3_x_addendum5_products_protocol.md) on 14 December 2026, before any statistic. '
         'STACK = AlphaEarth + TESSERA + Presto + OlmoEarth v1.3 (64-d) concatenated; N = Sentinel-2 + NDTI + Sentinel-1. Frame of the registered ΔAI run; '
         'comparison B; Holm across the six option families for each test; 10 km block intervals beside.', '',
         '## Calibration (controls against never-treated land, I*)', '', '| Product | Buffer strips | Management only | passes ±0.02 |', '|---|---|---|---|']
    for n in C:
        L.append(f"| {n} | {s(C[n]['Buffer strips (control)'])} | {s(C[n]['Management only (control)'])} | {'yes' if Pp[n] else 'no'} |")
    L += ['', '## I* by option family (comparison B)', '', '| Family | N | AlphaEarth | N + AlphaEarth | STACK | N + STACK |', '|---|---|---|---|---|---|']
    for f in mc.OPTIONS:
        r = R[f + ' | B']['Istar']
        L.append(f"| {f} | {s(r['N'])} | {s(r['AlphaEarth'])} | {s(r['N+AlphaEarth'])} | {s(r['STACK'])} | {s(r['N+STACK'])} |")
    lab = {'i': '(i) N + STACK − N', 'ii': '(ii) N + STACK − (N + AlphaEarth)', 'iii': '(iii) STACK − AlphaEarth (AI only)'}
    for t in ('i', 'ii', 'iii'):
        L += ['', f'## {lab[t]}', '', '| Family | difference | Holm interval | p (Holm) | 10 km Holm interval |', '|---|---|---|---|---|']
        for f in mc.OPTIONS:
            p, b = T[f'{t} | parcel'][f], T[f'{t} | block_10km'][f]
            L.append(f"| {f} | {s(p['est'])} | {s(p['ci_holm'][0])} to {s(p['ci_holm'][1])} | {p['p_holm']:.3f} | {s(b['ci_holm'][0])} to {s(b['ci_holm'][1])} |")
    L += ['', '## Readings fixed in advance', '', '| Family | interval (i) above zero | assembling adds to the indices | interval (iii) above zero | AI models complementary | invariance N + STACK |', '|---|---|---|---|---|---|']
    for f in mc.OPTIONS:
        rd = o['reading'][f]; yn = lambda b: 'yes' if b else 'no'
        L.append(f"| {f} | {yn(rd['i_interval_above_zero'])} | **{yn(rd['assembling_adds_to_indices'])}** | {yn(rd['iii_interval_above_zero'])} | **{yn(rd['complementary'])}** | {o['invariance'][f]['N+STACK']:.3f} |")
    L += ['', 'Includes OlmoEarth v1.3 Embeddings by Ai2 (Source Cooperative), used under the OlmoEarth Artifact License (no military or extractive uses).']
    open(os.path.join(RES, 'w3_x_stack.md'), 'w').write('\n'.join(L) + '\n')
    print('\n'.join(L))


if __name__ == '__main__':
    main()
