"""W3-Q for TerraMind (TM) and Clay (wp3_elms_effect/results/w3_q_new_models_battery_protocol.md, registered
20 December 2026 before any statistic). Run code recorded in the protocol before it runs.

Part 0  registered W3-4 addendum-3 readings on the TM sample: I* per family (B for options, A for the two controls)
        and calibration (both controls within +/-0.02 against never-treated land), for E alone and for N + E.
Part 1  dAI(E) = I*(N + E) - I*(N), comparison B, Holm interval; "adds" if the interval is above zero and N + E passes
        calibration (Addendum 5 section 3; invariance needs comparison A for the options, which the TM sample lacks).
Part 2  W3-K inside the sample: clean buffer-strip positives (no option-family code) against management-only fields
        drawn within region from the sample's comparison-B references (od.sample, seed 2);
        K = dAI(option) - dAI(control); "beyond the control" if K's Holm interval > 0 and K >= +0.01.
Part 3  W3-C T1 (crop matching on CROME 2020 x 2025 within region) and T3 (20 random-half fake labels on the sample's
        never-treated fields), run only for a model that fails calibration (alone or as N + E); T1 read only if it keeps
        at least half of each control.
Context (descriptive): control I* of the chip model against Presto on parcels common to both.

TM: 3,000-positive sample, primary. Clay: nested 1,000-positive subsample (clay == True rows), secondary, reported
not read; N + TM re-scored on the same subsample beside it. Embeddings: field embeddings of the W3-4 FM run
(TM 768-d, Clay 1,024-d), pre = mean of 2018 and 2019, I0 = 2020, post = 2025, no reduction.
N, loro_pred, I*, bootstrap (seed 29, 1,000 draws within held-out regions; 10 km blocks beside) and Holm reused
unchanged from the registered runs. No agreement identifier and no name field is read.

Usage   python w3_q_tm_clay.py [--cache logs/w3q_tm_cache]
Output  wp3_elms_effect/results/w3_q_tm_clay.md, .json (aggregates only)
"""
import argparse, glob, json, os, pickle
import numpy as np, pandas as pd
import option_detection as od
import w3_4_metric as m
import w3_4_metric_ext as ext
import w3_4_model_comparison as mc
import w3_x_delta_ai as dai
import w3_c_control_signal as wc

RES, ROOT, log, holm = wc.RES, wc.ROOT, wc.log, wc.holm
FM = os.path.join(od.D, 'embeddings', 'fm')
BUF, MGT = 'Buffer strips (control)', 'Management only (control)'
CTRL = [BUF, MGT]
KMIN, CAL = 0.01, 0.02
NA = 20
PERIODS = (('pre', (2018, 2019)), ('y2020', (2020,)), ('post', (2025,)))


def fm_emb(model, keep):
    out = {}
    for k, yrs in PERIODS:
        parts = []
        for y in yrs:
            for f in glob.glob(os.path.join(FM, model, f'{y}_*.parquet')):
                d = pd.read_parquet(f); parts.append(d[d.index.isin(keep)])
        out[k] = pd.concat(parts).groupby(level=0).mean()
    return out


def matrix(F, name, k, ids):
    g = lambda b: F[k][b].reindex(ids).values
    return np.hstack([g(b) for b in name.split('+')])


def preds(df, F, prods, cache, key):
    f = os.path.join(cache, f'{key}.pkl'.replace(' ', '_'))
    if os.path.exists(f):
        return pickle.load(open(f, 'rb'))
    P = {}
    for n in prods:
        X = {k: matrix(F, n, k, df.parcref) for k, _ in PERIODS}
        sets = {'pre': X['pre'], 'pre+post': np.hstack([X['pre'], X['post']]), 'pre+2020': np.hstack([X['pre'], X['y2020']])}
        P[n] = {k: m.loro_pred(df, v) for k, v in sets.items()}
    pickle.dump(P, open(f, 'wb'))
    return P


def adds_of(prods):
    return [n for n in prods if n.startswith('N+')]


def dai_draws(r, g, adds):
    D = r[g]['draws']
    return {n: D[n] - D['N'] for n in adds}


def strip(r):
    for g in ('parcel', 'block_10km'):
        r[g].pop('draws', None)
    return r


def battery(tag, S, F, prods, xy, cache, codes, opt_codes, cr):
    """S: rows (family, comp, parcref, region, y) of one sample. Returns Parts 0-3 for the models in prods."""
    adds = adds_of(prods)
    single = [n for n in prods if n != 'N' and '+' not in n]
    out = {'families': {}, 'calibration': {}, 'part1': {}, 'part2': {}, 'part3': {}}
    R = {}
    for (fam, comp), df in S.groupby(['family', 'comp']):
        df = df[['parcref', 'region', 'y']].reset_index(drop=True)
        r = wc.assess(df, preds(df, F, prods, cache, f'{tag}_{fam}_{comp}'), xy, keep_draws=True); R[fam] = r
        out['families'][f'{fam} | {comp}'] = {'n': r['n'], 'Istar': r['Istar'], 'ci95': r['parcel']['ci95']}
        log(tag, fam, comp, {n: round(v, 3) for n, v in r['Istar'].items()})
    cal = {n: {c: R[c]['Istar'][n] for c in CTRL} for n in prods}
    out['calibration'] = {n: dict(values=cal[n], passes=all(abs(v) <= CAL for v in cal[n].values())) for n in prods}
    for f in mc.OPTIONS:
        h = {g: holm(dai_draws(R[f], g, adds), adds) for g in ('parcel', 'block_10km')}
        out['part1'][f] = {n: dict(dAI=R[f]['Istar'][n] - R[f]['Istar']['N'], ci_holm=h['parcel'][n]['ci_holm'],
                                   ci_holm_block=h['block_10km'][n]['ci_holm'],
                                   adds=bool(h['parcel'][n]['ci_holm'][0] > 0 and out['calibration'][n]['passes'])) for n in adds}
    # Part 2: within-sample clean buffer strips vs management-only references of the sample's comparison B
    pos = S[(S.family == BUF) & (S.y == 1)][['parcref', 'region']].drop_duplicates('parcref')
    clean = pos[pos.parcref.map(lambda p: not (codes.get(p, set()) & opt_codes))]
    pool = S[(S.comp == 'B') & (S.y == 0)][['parcref', 'region']].drop_duplicates('parcref')
    ctl = od.sample(clean, pool).reset_index(drop=True)
    rc = wc.assess(ctl, preds(ctl, F, prods, cache, f'{tag}_ctl_clean'), xy, keep_draws=True)
    out['part2']['control'] = {'n_clean': int(ctl.y.sum()), 'n': rc['n'], 'Istar': rc['Istar'],
                               'sane': bool(abs(rc['Istar']['N']) <= CAL),
                               'dAI': {g: holm(dai_draws(rc, g, adds), adds) for g in ('parcel', 'block_10km')}}
    log(tag, 'control clean', int(ctl.y.sum()), {n: round(v, 3) for n, v in rc['Istar'].items()})
    for f in mc.OPTIONS:
        K = {g: holm({n: dai_draws(R[f], g, adds)[n] - dai_draws(rc, g, adds)[n] for n in adds}, adds) for g in ('parcel', 'block_10km')}
        pt = {n: (R[f]['Istar'][n] - R[f]['Istar']['N']) - (rc['Istar'][n] - rc['Istar']['N']) for n in adds}
        out['part2'][f] = {n: dict(K=pt[n], ci_holm=K['parcel'][n]['ci_holm'], ci_holm_block=K['block_10km'][n]['ci_holm'],
                                   beyond=bool(K['parcel'][n]['ci_holm'][0] > 0 and pt[n] >= KMIN)) for n in adds}
    # Part 3: only for a model failing calibration alone or as N + E
    never = S[(S.comp == 'A') & (S.y == 0)][['parcref', 'region']].drop_duplicates('parcref').reset_index(drop=True)
    for e in single:
        if out['calibration'][e]['passes'] and out['calibration'][f'N+{e}']['passes']:
            out['part3'][e] = 'not run: passes calibration'; continue
        pr = ['N', e, f'N+{e}']; t1 = {}
        for c in CTRL:
            p = S[(S.family == c) & (S.y == 1)][['parcref', 'region']]
            df, kept = wc.strat_match(p, never, cr, (2020, 2025))
            r = strip(wc.assess(df, preds(df, F, pr, cache, f'{tag}_t1_{c}'), xy))
            t1[c] = {'kept_share': kept, 'read': bool(kept >= 0.5), 'n': r['n'], 'Istar': r['Istar'], 'holm': r['parcel']['holm']}
            log(tag, 'T1', e, c, 'kept', round(kept, 3), {n: round(v, 3) for n, v in r['Istar'].items()})
        pts, allD = [], []
        for s in range(1, NA + 1):
            rng = np.random.default_rng(s); y = np.zeros(len(never), int)
            for _, g in never.groupby('region').groups.items():
                g = np.array(list(g)); y[rng.choice(g, len(g) // 2, replace=False)] = 1
            df = never.assign(y=y)
            P = preds(df, F, pr, cache, f'{tag}_t3_{e}_{s}')
            ok = np.all([np.isfinite(v) for mp in P.values() for v in mp.values()], axis=0); idx = np.where(ok)[0]
            pts.append({n: dai.istar(y, P[n], idx) for n in pr}); allD.append(dai.draws(y, P, dai.groups_parcel(df, idx)))
        mean = {n: float(np.mean([p[n] for p in pts])) for n in pr}
        L = min(len(d[pr[0]]) for d in allD)
        h = holm({n: np.mean([d[n][:L] for d in allD], axis=0) for n in pr}, pr)
        t3 = {'n_pool': len(never), 'mean_pseudo_Istar': mean, 'holm': h,
              'reading': {n: ('D supported' if mean[n] > CAL and h[n]['ci_holm'][0] > 0 else
                              'within +/-0.02' if abs(mean[n]) <= CAL else 'outside +/-0.02, interval includes zero') for n in pr}}
        log(tag, 'T3', e, {n: round(v, 3) for n, v in mean.items()})
        out['part3'][e] = {'T1': t1, 'T3': t3}
    return out


def context(S, F, xy, cache, keep):
    """Descriptive: control I* of TM against Presto on control-sample parcels with both."""
    P3 = {k: ext.load('Presto', list(y), keep) for k, y in PERIODS}
    F2 = {k: dict(F[k], Presto=P3[k]) for k, _ in PERIODS}
    out = {}
    for c in CTRL:
        df = S[S.family == c][['parcref', 'region', 'y']]
        df = df[df.parcref.isin(P3['pre'].index) & df.parcref.isin(P3['post'].index) & df.parcref.isin(P3['y2020'].index)].reset_index(drop=True)
        P = preds(df, F2, ['TM', 'Presto', 'N+TM', 'N+Presto'], cache, f'ctx_{c}')
        ok = np.all([np.isfinite(v) for mp in P.values() for v in mp.values()], axis=0); idx = np.where(ok)[0]
        out[c] = {'n': int(len(idx)), 'Istar': {n: dai.istar(df.y.values, P[n], idx) for n in P}}
        log('context', c, {n: round(v, 3) for n, v in out[c]['Istar'].items()})
    return out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--cache', default=os.path.join(ROOT, 'logs', 'w3q_tm_cache')); a = ap.parse_args()
    os.makedirs(a.cache, exist_ok=True)
    S = pd.read_parquet(os.path.join(od.D, 'parcels', 'w3_4_fm_sample.parquet'), columns=['family', 'comp', 'parcref', 'region', 'y', 'clay'])
    agr, _, _ = od.load()
    codes = agr.set_index('parcref').codes.to_dict()
    opt_codes = set().union(*[set(od.FAMILIES[f]) for f in mc.OPTIONS])
    keep = set(S.parcref)
    N, _ = dai.features(keep, True)
    TM, CL = fm_emb('tm', keep), fm_emb('clay', set(S.parcref[S.clay]))
    F = {k: {'N': N[k], 'TM': TM[k], 'Clay': CL[k]} for k, _ in PERIODS}
    log('features', {k: (F[k]['N'].shape, F[k]['TM'].shape, F[k]['Clay'].shape) for k, _ in PERIODS})
    xy = pd.read_parquet(os.path.join(od.D, 'parcels', 'parcel_panel.parquet'), columns=['parcref', 'x', 'y']).drop_duplicates('parcref').set_index('parcref')
    cr = wc.crops((2020, 2025))
    jf = os.path.join(RES, 'w3_q_tm_clay.json'); out = {}
    out['TM'] = battery('tm', S, F, ['N', 'TM', 'N+TM'], xy, a.cache, codes, opt_codes, cr)
    json.dump(out, open(jf, 'w'), indent=1, default=float)
    out['Clay'] = battery('clay', S[S.clay], F, ['N', 'Clay', 'N+Clay', 'TM', 'N+TM'], xy, a.cache, codes, opt_codes, cr)
    json.dump(out, open(jf, 'w'), indent=1, default=float)
    out['context'] = context(S, F, xy, a.cache, keep)
    json.dump(out, open(jf, 'w'), indent=1, default=float)
    report(out); log('DONE')


def report(o):
    f3 = lambda v: f'{v:+.3f}'
    ci = lambda c: f'{c[0]:+.3f} to {c[1]:+.3f}'
    L = ['# W3-Q for TerraMind and Clay: the control-signal battery', '',
         'Run of [w3_q_new_models_battery_protocol.md](w3_q_new_models_battery_protocol.md) (registered 20 December 2026; run code '
         'recorded before running). TM: 3,000-positive sample (primary). Clay: 1,000-positive subsample, reported, not read. '
         'Parcel Holm intervals; 10 km block intervals in the JSON.', '']
    for mdl, r in (('TerraMind (primary)', o['TM']), ('Clay (secondary, not read)', o.get('Clay'))):
        if not r:
            continue
        prods = list(r['calibration'])
        adds = adds_of(prods)
        L += [f'## {mdl}', '', '### Part 0 · I* and calibration (controls against never-treated land, limit ±0.02)', '',
              '| Family | Comparison | ' + ' | '.join(prods) + ' |', '|---|---|' + '---|' * len(prods)]
        for k, v in r['families'].items():
            L.append(f'| {k} | ' + ' | '.join(f3(v['Istar'][n]) for n in prods) + ' |')
        L += ['', 'Calibration: ' + '; '.join(f'{n} **{"passes" if c["passes"] else "fails"}**' for n, c in r['calibration'].items()) + '.', '',
              '### Part 1 · ΔAI over the indices (comparison B)', '', '| Option | ' + ' | '.join(f'{n} ΔAI (Holm interval)' for n in adds) + ' |', '|---|' + '---|' * len(adds)]
        for f, v in r['part1'].items():
            L.append(f'| {f} | ' + ' | '.join(f'{"**" if v[n]["adds"] else ""}{f3(v[n]["dAI"])}{"**" if v[n]["adds"] else ""} ({ci(v[n]["ci_holm"])})' for n in adds) + ' |')
        c = r['part2']['control']
        L += ['', f'### Part 2 · W3-K inside the sample (clean buffer strips: {c["n_clean"]:,}; sanity I*(N) {f3(c["Istar"]["N"])}: '
              f'{"passes" if c["sane"] else "fails, uninformative"})', '',
              'Within-sample control ΔAI: ' + '; '.join(f'{n} {f3(c["Istar"][n] - c["Istar"]["N"])} ({ci(c["dAI"]["parcel"][n]["ci_holm"])})' for n in adds) + '.', '',
              '| Option | ' + ' | '.join(f'{n} K (Holm interval)' for n in adds) + ' |', '|---|' + '---|' * len(adds)]
        for f in mc.OPTIONS:
            v = r['part2'][f]
            L.append(f'| {f} | ' + ' | '.join(f'{"**" if v[n]["beyond"] else ""}{f3(v[n]["K"])}{"**" if v[n]["beyond"] else ""} ({ci(v[n]["ci_holm"])})' for n in adds) + ' |')
        L += ['', '### Part 3 · Where the control signal comes from (only if calibration fails)', '']
        for e, v in r['part3'].items():
            if isinstance(v, str):
                L.append(f'- {e}: {v}'); continue
            for cc, t in v['T1'].items():
                L.append(f'- {e} T1 {cc}: kept {t["kept_share"]:.2f} ({"read" if t["read"] else "not read, under half kept"}); crop-matched I* ' +
                         ', '.join(f'{n} {f3(x)}' for n, x in t['Istar'].items()))
            L.append(f'- {e} T3 (fake labels, {v["T3"]["n_pool"]:,} never-treated fields): ' +
                     ', '.join(f'{n} {f3(x)} ({v["T3"]["reading"][n]})' for n, x in v['T3']['mean_pseudo_Istar'].items()))
        L.append('')
    if 'context' in o:
        L += ['## Context test (descriptive): chip model against point model on the same control parcels', '',
              '| Control | n | TM | Presto | N+TM | N+Presto |', '|---|---|---|---|---|---|']
        for cc, v in o['context'].items():
            L.append(f'| {cc} | {v["n"]:,} | ' + ' | '.join(f3(v['Istar'][n]) for n in ('TM', 'Presto', 'N+TM', 'N+Presto')) + ' |')
    open(os.path.join(RES, 'w3_q_tm_clay.md'), 'w').write('\n'.join(L) + '\n')


if __name__ == '__main__':
    main()
