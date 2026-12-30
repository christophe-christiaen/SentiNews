"""W3-Q for Galileo (GA) and the task-trained model (SV) (wp3_elms_effect/results/w3_q_new_models_battery_protocol.md,
registered 20 December 2026 before any statistic). Run code recorded in the protocol before it runs.

Part 2  W3-K on the registered W3-K samples: K = dAI(option) - dAI(clean buffer strips), comparison B, dAI(E) = I*(N+E) - I*(N).
        "Beyond the control": K's Holm interval above zero and K >= +0.01. Holm within option over the seven additions
        (the five of W3-K, GA, SV); over GA and SV alone beside. Secondary control: all buffer strips.
Part 3  (GA, SV, N+GA and N+SV all failed calibration in W3-L)
        T1 crop matching, CROME 2020 x 2025 within region, both controls, W3-C samples; readings as W3-C.
        T3 20 random-half fake labels within region on the W3-C never-treated pool; readings as W3-C.
Context (descriptive) control I* of TM, Presto and GA on the TM control sample.

Features, GA/SV fits, loro_pred, I*, bootstrap (seed 29, 1,000 draws; 10 km blocks beside) and Holm are the registered
functions, imported unchanged. Predictions already computed on the same samples by the registered runs are reused (N and the
five old products: W3-K, W3-C caches; GA/SV on the options: W3-L cache); samples are checked against the published figures.
No agreement identifier and no name field is read.

Usage   python w3_q_ga_sv.py [--parts 2,t1,ctx,t3] | --test  (code test: 600 rows per sample, labels shuffled within region, 20 draws, 16 columns per block)
Output  wp3_elms_effect/results/w3_q_ga_sv.md, .json (aggregates only)
"""
import argparse, json, os, pickle, tempfile
import numpy as np, pandas as pd
import option_detection as od
import w3_4_model_comparison as mc
import w3_x_delta_ai as dai
import w3_c_control_signal as wc
import w3_l_analysis as wl

RES, ROOT, log, holm = wc.RES, wc.ROOT, wc.log, wc.holm
LOGS = os.path.join(ROOT, 'logs')
BUF, MGT = 'Buffer strips (control)', 'Management only (control)'
CTRL = [BUF, MGT]
OLD = ['N+AlphaEarth', 'N+TESSERA', 'N+Presto', 'N+OE13', 'N+STACK']
NEW = ['N+GA', 'N+SV']
P5 = ['N', 'GA', 'N+GA', 'SV', 'N+SV']
CAL, KMIN, NA = 0.02, 0.01, 20
TEST = False


def cached(d, key):
    return pickle.load(open(os.path.join(LOGS, d, key + '.pkl'), 'rb'))


def scramble(df, *Ps):
    """Code test: 600 rows, labels shuffled within region; cached predictions cut to the same rows."""
    ix = np.sort(np.random.default_rng(5).choice(len(df), min(600, len(df)), replace=False))
    d = df.iloc[ix].reset_index(drop=True)
    d['y'] = d.groupby('region').y.transform(lambda v: np.random.default_rng(6).permutation(v.values))
    return d, [{n: {k: v[ix] for k, v in mp.items()} for n, mp in P.items()} for P in Ps]


def dai_draws(r, g, adds):
    D = r[g]['draws']
    return {n: D[n] - D['N'] for n in adds}


def part2(S, clean, anyc, new, xy):
    adds = OLD + NEW; R, out = {}, {'controls': {}, 'options': {}, 'K': {}}
    ref = None if TEST else json.load(open(os.path.join(RES, 'w3_k_gain_over_control.json')))
    for k, df in (('clean', clean), ('any_code', anyc)):
        Pk = cached('w3k_cache', f'ctl_{k}'); assert len(Pk['N']['pre']) == len(df)
        if TEST:
            df, (Pk,) = scramble(df, Pk)
        r = wc.assess(df, {**Pk, **new(df, f'ctl_{k}')}, xy, keep_draws=True); R[k] = r
        if ref:                                                    # the cached predictions belong to this sample
            assert abs(r['Istar']['N'] - ref['controls'][k]['Istar']['N']) < 1e-12, 'control sample differs from W3-K'
        out['controls'][k] = {'n_control': int(df.y.sum()), 'n': r['n'], 'Istar': r['Istar'],
                              'dAI': {g: holm(dai_draws(r, g, adds), adds) for g in ('parcel', 'block_10km')}}
        log('control', k, 'done')
    for f in mc.OPTIONS:
        df = S[(f, 'B')]; Pk = cached('w3k_cache', f'opt_{f}'.replace(' ', '_')); Pl = cached('w3l_cache', f'w3l_{f}_B'.replace(' ', '_'))[0]
        if TEST:
            df, (Pk, Pl) = scramble(df, Pk, Pl)
        r = wc.assess(df, {**Pk, **Pl}, xy, keep_draws=True)
        if ref:
            assert abs(r['Istar']['N'] - ref['options'][f]['Istar']['N']) < 1e-12, 'option sample differs from W3-K'
        out['options'][f] = {'n': r['n'], 'Istar': r['Istar'], 'dAI': {g: holm(dai_draws(r, g, adds), adds) for g in ('parcel', 'block_10km')}}
        for k in R:
            pt = {n: (r['Istar'][n] - r['Istar']['N']) - (R[k]['Istar'][n] - R[k]['Istar']['N']) for n in adds}
            o = {'point': pt}
            for g in ('parcel', 'block_10km'):
                a, b = dai_draws(r, g, adds), dai_draws(R[k], g, adds); D = {n: a[n] - b[n] for n in adds}
                o[g] = holm(D, adds); o[g + '_new_only'] = holm({n: D[n] for n in NEW}, NEW)
            o['beyond'] = {n: bool(o['parcel'][n]['ci_holm'][0] > 0 and pt[n] >= KMIN) for n in adds}
            out['K'][f'{f} | {k}'] = o
        log('option', f, 'done')
    out['sane'] = bool(abs(R['clean']['Istar']['N']) <= CAL)
    return out


def t1(S, never, cr, new, xy, calib):
    out = {}
    for c in CTRL:
        base = S[(c, 'A')]; df, kept = wc.strat_match(base[base.y == 1], never, cr, (2020, 2025))
        Pn = {'N': cached('w3c_ctrl_cache', f't1_primary_{c}'.replace(' ', '_'))['N']}; assert len(Pn['N']['pre']) == len(df)
        if TEST:
            df, (Pn,) = scramble(df, Pn)
        r = wc.assess(df, {**Pn, **new(df, f't1_{c}')}, xy); r['kept_share'] = kept; out[c] = r
        if not TEST:
            u = json.load(open(os.path.join(RES, 'w3_c_control_signal.json')))['T1'][f'primary | {c}']['Istar']['N']
            assert abs(r['Istar']['N'] - u) < 1e-12, 'T1 sample differs from W3-C'
        log('T1', c, 'done')
    rd = {}
    for n in P5[1:]:
        u, v = calib[n], {c: out[c]['Istar'][n] for c in CTRL}
        rd[n] = 'B supported' if all(abs(x) <= CAL for x in v.values()) else ('B partial' if all(u[c] - v[c] >= 0.01 for c in CTRL) else 'B not supported')
    return {'controls': out, 'unmatched': calib, 'reading': rd, 'sane': bool(all(abs(out[c]['Istar']['N']) <= CAL for c in CTRL))}


def t3(never, new, xy):
    pool = never.reset_index(drop=True); pts, allD = [], []
    for s in range(1, (2 if TEST else NA) + 1):
        rng = np.random.default_rng(s); y = np.zeros(len(pool), int)
        for _, g in pool.groupby('region').groups.items():
            g = np.array(list(g)); y[rng.choice(g, len(g) // 2, replace=False)] = 1
        df = pool[['parcref', 'region']].assign(y=y)
        Pn = {'N': cached('w3c_ctrl_cache', f't3_primary_{s}')['N']}; assert len(Pn['N']['pre']) == len(df)
        if TEST:
            df, (Pn,) = scramble(df, Pn)
        P = {**Pn, **new(df, f't3_{s}')}; yy = df.y.values
        ok = np.all([np.isfinite(v) for mp in P.values() for v in mp.values()], axis=0); idx = np.where(ok)[0]
        pts.append({n: dai.istar(yy, P[n], idx) for n in P5}); allD.append(dai.draws(yy, P, dai.groups_parcel(df, idx)))
        log('T3', s, 'done')
    if not TEST:
        w = json.load(open(os.path.join(RES, 'w3_c_control_signal.json')))['T3']['primary']['per_assignment']
        assert all(abs(p['N'] - q['N']) < 1e-12 for p, q in zip(pts, w)), 'T3 labels differ from W3-C'
    mean = {n: float(np.mean([p[n] for p in pts])) for n in P5}; L = min(len(d['N']) for d in allD)
    h = holm({n: np.mean([d[n][:L] for d in allD], axis=0) for n in P5}, P5)
    return {'n_pool': len(pool), 'mean_pseudo_Istar': mean, 'per_assignment': pts, 'holm': h,
            'reading': {n: ('D supported' if mean[n] > CAL and h[n]['ci_holm'][0] > 0 else 'within +/-0.02' if abs(mean[n]) <= CAL
                            else 'outside +/-0.02, interval includes zero') for n in P5}}


def context(T, G, N, cache):
    out = {}
    for c in CTRL:
        df = T[T.family == c][['parcref', 'region', 'y']].reset_index(drop=True)
        P = cached('w3q_tm_cache', f'ctx_{c}'.replace(' ', '_')); assert len(P['TM']['pre']) == len(df)
        if TEST:
            df, (P,) = scramble(df, P)
        f = os.path.join(cache, f'ctx_{c}.pkl'.replace(' ', '_'))
        if os.path.exists(f):
            Q = pickle.load(open(f, 'rb'))
        else:
            Q = {'GA': {}, 'N+GA': {}}
            for sn in wl.SETS:
                Xg = np.hstack([G[p].reindex(df.parcref).values for p in wl.SETS[sn]])
                Q['GA'][sn] = mc.m.loro_pred(df, Xg); Q['N+GA'][sn] = mc.m.loro_pred(df, np.hstack([wl.nset(N, df, sn), Xg]))
            pickle.dump(Q, open(f, 'wb'))
        P = {**P, **Q}; ok = np.all([np.isfinite(v) for mp in P.values() for v in mp.values()], axis=0); idx = np.where(ok)[0]
        out[c] = {'n': int(len(idx)), 'Istar': {n: dai.istar(df.y.values, P[n], idx) for n in P}}
    log('context done')
    return out


def main():
    global TEST
    ap = argparse.ArgumentParser(); ap.add_argument('--parts', default='2,t1,ctx,t3'); ap.add_argument('--test', action='store_true')
    a = ap.parse_args(); TEST = a.test; parts = a.parts.split(',')
    if TEST:
        dai.B = 20                                                 # code test only; the run uses the registered 1,000
    cache = tempfile.mkdtemp() if TEST else os.path.join(LOGS, 'w3q_gasv_cache'); os.makedirs(cache, exist_ok=True)
    S, _ = dai.samples(); agr, never, mgmt = od.load(); nd = wc.ndti_parcels()
    never = never[never.parcref.isin(nd)][['parcref', 'region']]; pm = mgmt[mgmt.parcref.isin(nd)][['parcref', 'region']]
    opt = set().union(*[set(od.FAMILIES[f]) for f in mc.OPTIONS]); codes = agr.set_index('parcref').codes
    b = S[(BUF, 'A')]; b = b[b.y == 1][['parcref', 'region']]
    clean = od.sample(b[b.parcref.map(lambda p: not (codes[p] & opt))], pm).reset_index(drop=True); anyc = od.sample(b, pm).reset_index(drop=True)
    T = pd.read_parquet(os.path.join(od.D, 'parcels', 'w3_4_fm_sample.parquet'), columns=['family', 'parcref', 'region', 'y']); T = T[T.family.isin(CTRL)]
    keep = set(clean.parcref) | set(anyc.parcref) | set(never.parcref) | set(T.parcref) | set(pd.concat([S[(c, 'A')].parcref for c in CTRL]))
    ff = os.path.join(LOGS, 'w3q_gasv_cache', 'features.pkl')         # inputs for these parcels, loaded once
    if os.path.exists(ff):
        kf, G, N, M = pickle.load(open(ff, 'rb')); assert kf == keep, 'feature file is for other parcels'
    else:
        G = {k: wl.ga(v, keep) for k, v in wl.SEAS.items()}; N, _ = dai.features(keep, True); M = wl.monthly(keep)
        os.makedirs(os.path.dirname(ff), exist_ok=True); pickle.dump((keep, G, N, M), open(ff + '.tmp', 'wb'), protocol=5); os.replace(ff + '.tmp', ff)
    assert all(keep <= set(g.index) and np.isfinite(g.values).all() for g in G.values()), 'GA coverage'
    if TEST:
        G = {k: g.iloc[:, :16] for k, g in G.items()}; N = {k: n.iloc[:, :16] for k, n in N.items()}
    xy = pd.read_parquet(os.path.join(od.D, 'parcels', 'parcel_panel.parquet'), columns=['parcref', 'x', 'y']).drop_duplicates('parcref').set_index('parcref')
    log('features loaded', len(keep))
    new = lambda df, key: wl.new_preds(df[['parcref', 'region', 'y']], key.replace(' ', '_'), G, N, M, cache)[0]
    calib = {n: json.load(open(os.path.join(RES, 'w3_l.json')))['calibration'][n] for n in P5}
    jf = os.path.join(RES, 'w3_q_ga_sv.json'); out = json.load(open(jf)) if os.path.exists(jf) and not TEST else {}
    def save():
        if not TEST:
            json.dump(out, open(jf, 'w'), indent=1, default=float)
        report(out)
    for p in parts:
        if p == '2':
            out['part2'] = part2(S, clean, anyc, new, xy)
        elif p == 't1':
            out['T1'] = t1(S, never, wc.crops((2020, 2025)), new, xy, calib)
        elif p == 'ctx':
            out['context'] = context(T, G, N, cache)
        elif p == 't3':
            out['T3'] = t3(never, new, xy)
        save()
    log('DONE')


def report(o):
    f3 = lambda v: f'{v:+.3f}'
    ci = lambda c: f'{c[0]:+.3f} to {c[1]:+.3f}'
    nm = {'GA': 'Galileo', 'SV': 'task-trained', 'N+GA': 'N + Galileo', 'N+SV': 'N + task-trained', 'N': 'N'}
    L = ['# W3-Q for Galileo and the task-trained model: the control-signal battery', '',
         'Run of [w3_q_new_models_battery_protocol.md](w3_q_new_models_battery_protocol.md) (registered 20 December 2026; run code recorded before running). '
         'Both models, alone and with N, fail the never-treated calibration in [W3-L](w3_l.md). Parcel Holm intervals; 10 km block intervals in the JSON.', '']
    if 'part2' in o:
        r = o['part2']; c = r['controls']['clean']
        L += ['## Part 2 · Does the gain exceed the gain on a control in the same comparison?', '',
              f'Clean buffer strips: {c["n_control"]:,}; sanity I*(N) {f3(c["Istar"]["N"])}: {"passes" if r["sane"] else "**fails, uninformative**"}. Control ΔAI: '
              + '; '.join(f'{nm[n]} {f3(c["Istar"][n] - c["Istar"]["N"])} ({ci(c["dAI"]["parcel"][n]["ci_holm"])})' for n in NEW) + '. Holm over seven additions.', '',
              '| Option | N + Galileo: ΔAI → K (Holm interval) | 10 km blocks | N + task-trained: ΔAI → K (Holm interval) | 10 km blocks |', '|---|---|---|---|---|']
        for f in mc.OPTIONS:
            k = r['K'][f'{f} | clean']; q = r['options'][f]['Istar']; cells = []
            for n in NEW:
                b = '**' if k['beyond'][n] else ''
                cells += [f'{f3(q[n] - q["N"])} → {b}{f3(k["point"][n])}{b} ({ci(k["parcel"][n]["ci_holm"])})', ci(k['block_10km'][n]['ci_holm'])]
            L.append(f'| {f} | ' + ' | '.join(cells) + ' |')
        bey = [f'{f}: {nm[n]}' for f in mc.OPTIONS for n in NEW if r['K'][f'{f} | clean']['beyond'][n]]
        L += ['', '**Gain beyond the control (K interval above zero and K ≥ +0.01):** ' + ('; '.join(bey) or 'none') + '. Neither product passes the never-treated calibration, so none is read as "AI helps detect that option" (Part 4).', '',
              '| Option (secondary: all buffer strips) | K N + Galileo | K N + task-trained |', '|---|---|---|']
        for f in mc.OPTIONS:
            k = r['K'][f'{f} | any_code']; L.append(f'| {f} | ' + ' | '.join(f'{f3(k["point"][n])} ({ci(k["parcel"][n]["ci_holm"])})' for n in NEW) + ' |')
        L.append('')
    if 'T1' in o:
        r = o['T1']; L += ['## Part 3 · T1: is it crop?', '', '| Control | kept | ' + ' | '.join(f'{nm[n]}: unmatched → matched' for n in P5) + ' |', '|---|---|' + '---|' * 5]
        for c in CTRL:
            v = r['controls'][c]; L.append(f'| {c} | {v["kept_share"]:.3f} | ' + ' | '.join(f'{f3(r["unmatched"][n][c])} → {f3(v["Istar"][n])}' for n in P5) + ' |')
        L += ['', f'N sanity: {"within ±0.02" if r["sane"] else "**outside ±0.02: uninformative**"}. ' + '; '.join(f'{nm[n]}: **{v}**' for n, v in r['reading'].items()) + '.', '']
    if 'T3' in o:
        r = o['T3']; L += ['## Part 3 · T3: fake labels on never-treated land', '', '| Product | mean I* over 20 assignments (Holm interval) | reading |', '|---|---|---|']
        L += [f'| {nm[n]} | {f3(r["mean_pseudo_Istar"][n])} ({ci(r["holm"][n]["ci_holm"])}) | {r["reading"][n]} |' for n in P5] + ['']
    if 'context' in o:
        L += ['## Context test (descriptive): chip model against point models, same control parcels', '', '| Control | n | TM | Presto | Galileo | N+TM | N+Presto | N+GA |', '|---|---|---|---|---|---|---|---|']
        for c, v in o['context'].items():
            L.append(f'| {c} | {v["n"]:,} | ' + ' | '.join(f3(v['Istar'][n]) for n in ('TM', 'Presto', 'GA', 'N+TM', 'N+Presto', 'N+GA')) + ' |')
    p = os.path.join(tempfile.gettempdir(), 'w3q_test.md') if TEST else os.path.join(RES, 'w3_q_ga_sv.md')
    open(p, 'w').write('\n'.join(L) + '\n')
    if TEST:
        print('\n'.join(L))


if __name__ == '__main__':
    main()
