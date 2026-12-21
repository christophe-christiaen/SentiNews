"""W3-K (wp3_elms_effect/results/w3_k_gain_over_control_protocol.md, registered 20 December 2026 before any statistic):
does the AI gain on an option exceed the AI gain on a control inside the same comparison (comparison B)?

Option samples: the registered comparison-B samples (w3_x_delta_ai.samples, key (family, 'B')), unchanged.
Within-B control: clean buffer strips (registered calibration sample, no option-family code) against management-only
land with every registered feature, drawn within region as od.sample. Secondary: all buffer strips of the sample.
K(family, E) = dAI(family, E) - dAI(control, E), dAI(E) = I*(N + E) - I*(N). Products, features, I*, loro_pred,
bootstrap (seed 29, 1,000 draws within held-out regions; 10 km blocks beside) and Holm as W3-C, reused unchanged.
No agreement identifier and no name field is read.

Usage   python w3_k_gain_over_control.py [--cache logs/w3k_cache]
Output  wp3_elms_effect/results/w3_k_gain_over_control.md, .json (aggregates only)
"""
import argparse, json, os
import numpy as np, pandas as pd
import option_detection as od
import w3_4_model_comparison as mc
import w3_x_delta_ai as dai
import w3_c_control_signal as wc

RES, ROOT, log, holm = wc.RES, wc.ROOT, wc.log, wc.holm
PRODS = wc.PRODS
ADDS = ['N+AlphaEarth', 'N+TESSERA', 'N+Presto', 'N+OE13', 'N+STACK']
BUF = 'Buffer strips (control)'
KMIN = 0.01


def run(df, F, xy, cache, key):
    P = wc.preds(df, F, cache, key)
    return wc.assess(df, P, xy, keep_draws=True)


def dai_draws(r, g):
    D = r[g]['draws']
    return {n: D[n] - D['N'] for n in ADDS}


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--cache', default=os.path.join(ROOT, 'logs', 'w3k_cache')); a = ap.parse_args()
    os.makedirs(a.cache, exist_ok=True)
    S, _ = dai.samples()
    agr, never, mgmt = od.load()
    nd = wc.ndti_parcels()
    pool_mgmt = mgmt[mgmt.parcref.isin(nd)][['parcref', 'region']]
    fam = {k: set(v) for k, v in od.FAMILIES.items()}
    opt_codes = set().union(*[fam[f] for f in mc.OPTIONS])
    codes = agr.set_index('parcref').codes
    buf = S[(BUF, 'A')]; buf = buf[buf.y == 1][['parcref', 'region']]
    clean = buf[buf.parcref.map(lambda p: not (codes[p] & opt_codes))]
    ctl = {'clean': od.sample(clean, pool_mgmt).reset_index(drop=True),
           'any_code': od.sample(buf, pool_mgmt).reset_index(drop=True)}
    log('control samples', {k: (int(v.y.sum()), int((v.y == 0).sum())) for k, v in ctl.items()})
    xy = pd.read_parquet(os.path.join(od.D, 'parcels', 'parcel_panel.parquet'), columns=['parcref', 'x', 'y']).drop_duplicates('parcref').set_index('parcref')
    keep = set(pd.concat([S[(f, 'B')].parcref for f in mc.OPTIONS] + [v.parcref for v in ctl.values()]))
    F = wc.blocks(keep); log('features loaded')

    out = {'controls': {}, 'options': {}, 'K': {}}
    R = {}
    for k, df in ctl.items():
        r = run(df, F, xy, a.cache, f'ctl_{k}'); R[k] = r
        out['controls'][k] = {'n_control': int(df.y.sum()), 'n': r['n'], 'Istar': r['Istar'],
                              'dAI': {g: holm(dai_draws(r, g), ADDS) for g in ('parcel', 'block_10km')}}
        log('control', k, {n: round(v, 3) for n, v in r['Istar'].items()})
    for f in mc.OPTIONS:
        df = S[(f, 'B')]
        r = run(df, F, xy, a.cache, f'opt_{f}'.replace(' ', '_'))
        ref = set(df.parcref[df.y == 0])
        out['options'][f] = {'n': r['n'], 'Istar': r['Istar'],
                             'dAI': {g: holm(dai_draws(r, g), ADDS) for g in ('parcel', 'block_10km')},
                             'reference_overlap': {k: float(len(ref & set(c.parcref[c.y == 0])) / max(1, len(ref))) for k, c in ctl.items()}}
        for k in ctl:
            out['K'][f'{f} | {k}'] = {g: holm({n: dai_draws(r, g)[n] - dai_draws(R[k], g)[n] for n in ADDS}, ADDS) for g in ('parcel', 'block_10km')}
            out['K'][f'{f} | {k}']['point'] = {n: (r['Istar'][n] - r['Istar']['N']) - (R[k]['Istar'][n] - R[k]['Istar']['N']) for n in ADDS}
        log('option', f, {n: round(v, 3) for n, v in r['Istar'].items()})
        json.dump(out, open(os.path.join(RES, 'w3_k_gain_over_control.json'), 'w'), indent=1, default=float)
    report(out)
    log('DONE')


def report(o):
    f3 = lambda v: f'{v:+.3f}'
    ci = lambda c: f'{c[0]:+.3f} to {c[1]:+.3f}'
    c = o['controls']['clean']
    L = ['# W3-K: does the AI gain on an option exceed the AI gain on a control in the same comparison?', '',
         'Run of [w3_k_gain_over_control_protocol.md](w3_k_gain_over_control_protocol.md) (registered 20 December 2026 before any statistic). '
         'Comparison B (management-only scheme land). Within-B control: clean buffer strips. K = ΔAI(option) − ΔAI(control). '
         'Holm across the five additions; 10 km block intervals in the JSON.', '',
         '## Within-B control', '', '| Control | fields | I*(N) | ' + ' | '.join(f'ΔAI {n[2:]} (Holm interval)' for n in ADDS) + ' |',
         '|---|---|---|' + '---|' * len(ADDS)]
    for k, r in o['controls'].items():
        L.append(f'| {k} | {r["n_control"]:,} | {f3(r["Istar"]["N"])} | ' +
                 ' | '.join(f'{f3(r["Istar"][n] - r["Istar"]["N"])} ({ci(r["dAI"]["parcel"][n]["ci_holm"])})' for n in ADDS) + ' |')
    sane = abs(c['Istar']['N']) <= 0.02
    L += ['', f'- Sanity (I*(N) on the clean control within ±0.02): **{"passes" if sane else "fails: W3-K uninformative"}** ({f3(c["Istar"]["N"])}).']
    for n in ADDS:
        lo, hi = c['dAI']['parcel'][n]['ci_holm']
        L.append(f'- {n[2:]}: within-B control ' + ('**passes** (interval includes zero)' if lo <= 0 <= hi else '**fails** (interval excludes zero)'))
    L += ['', '## K by option (primary: clean control)', '',
          '| Option | I*(N) | ' + ' | '.join(f'{n[2:]}: ΔAI → K (Holm interval)' for n in ADDS) + ' |', '|---|---|' + '---|' * len(ADDS)]
    rd = []
    for f, r in o['options'].items():
        K = o['K'][f'{f} | clean']
        cells = []
        for n in ADDS:
            lo, hi = K['parcel'][n]['ci_holm']; kp = K['point'][n]
            beyond = lo > 0 and kp >= KMIN
            cells.append(f'{f3(r["Istar"][n] - r["Istar"]["N"])} → {"**" if beyond else ""}{f3(kp)}{"**" if beyond else ""} ({ci([lo, hi])})')
            if beyond:
                rd.append(f'{f}: {n[2:]} (K {f3(kp)})')
        L.append(f'| {f} | {f3(r["Istar"]["N"])} | ' + ' | '.join(cells) + ' |')
    L += ['', '**AI gain beyond the control (K interval above zero and K ≥ +0.01):** ' + ('; '.join(rd) if rd else 'none') + '.', '',
          '## Secondary: control = all buffer strips (any code)', '', '| Option | ' + ' | '.join(f'K {n[2:]} (Holm interval)' for n in ADDS) + ' |', '|---|' + '---|' * len(ADDS)]
    for f in o['options']:
        K = o['K'][f'{f} | any_code']
        L.append(f'| {f} | ' + ' | '.join(f'{f3(K["point"][n])} ({ci(K["parcel"][n]["ci_holm"])})' for n in ADDS) + ' |')
    L += ['', 'Shared management-only reference fields (share of the option sample\'s reference also in the clean control sample): ' +
          '; '.join(f'{f} {r["reference_overlap"]["clean"]:.2f}' for f, r in o['options'].items()) + '.']
    open(os.path.join(RES, 'w3_k_gain_over_control.md'), 'w').write('\n'.join(L) + '\n')


if __name__ == '__main__':
    main()
