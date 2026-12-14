"""W3-Z2 Part A (wp3_elms_effect/results/w3_z2_gate_confirmation_protocol.md, registered 14 December 2026): the learned gate,
frozen as in w3_z_step3.py (commit e169edc), on fresh fields. The per-sample block below is copied from w3_z_step3.main
without change; inputs are rebuilt for the fresh samples with the registered definitions (Step 1 signals, classifiers).
The rule hand-off is scored beside, descriptively.

Inputs  shared/data/parcels/w3_z2_fresh_samples.parquet; NDTI from shared/data/s2/gee_local_ndti_z2
Output  wp3_elms_effect/results/w3_z2_partA.md, .json (aggregates only); signals and predictions in logs/w3z2_cache (private)
"""
import json, os, pickle, sys
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import option_detection as od
import w3_4_model_comparison as mc
import w3_x_delta_ai as dai
import w3_z_step1 as s1
from w3_x_oe13 import oe13
from w3_z_step3 import calibrate, compose, CHAIN, SETS, GAP, OOD

dai.NDTI = os.path.join(od.D, 's2', 'gee_local_ndti_z2')
CACHE = os.path.join(ROOT, 'logs', 'w3z2_cache'); RES = os.path.join(ROOT, 'wp3_elms_effect', 'results')
FAMS = ['Cover crops', 'In-field flower and bird-food plots']
STEP3 = {'Cover crops': 0.0277, 'In-field flower and bird-food plots': 0.0142}   # Step 3 gate estimates (w3_z_step3.json)


def inputs(S, region):
    f = os.path.join(CACHE, 'inputs.pkl')
    if os.path.exists(f):
        return pickle.load(open(f, 'rb'))
    keep = set(region.index)
    E = mc.features(keep)
    N, _ = dai.features(keep, True)
    F = {'N': N, 'TESSERA': E['TESSERA'], 'OlmoEarth v1.3': {k: oe13(y, keep, 64) for k, y in (('pre', [2018, 2019]), ('y2020', [2020]), ('post', [2025]))}}
    rows = []
    for per, yrs in s1.PERIODS.items():
        t = pd.DataFrame(index=region.index)
        t = t.join(s1.counts(os.path.join('s2', 'gee_local'), 's2', 12, keep, yrs).add_prefix('s2_')).join(s1.counts(os.path.join('s1', 'gee_local'), 's1', 22, keep, yrs).add_prefix('s1_'))
        for m in CHAIN:
            t[f'ood_pct|{m}'] = s1.ood(F[m][per], region)
        t['period'] = per; rows.append(t.reset_index())
    sig = pd.concat(rows, ignore_index=True).rename(columns={'s2_n': 's2_clear'})
    P = {}
    for key, df in S.items():
        g = {m: (lambda k, m=m: F[m][k].reindex(df.parcref).values) for m in CHAIN}
        P[key] = {m: {s: mc.m.loro_pred(df, X) for s, X in (('pre', g[m]('pre')), ('pre+post', np.hstack([g[m]('pre'), g[m]('post')])),
                                                            ('pre+2020', np.hstack([g[m]('pre'), g[m]('y2020')])))} for m in CHAIN}
        print('predictions', key, flush=True)
    pickle.dump((sig, P), open(f, 'wb'))
    return sig, P


def main():
    os.makedirs(CACHE, exist_ok=True)
    d = pd.read_parquet(os.path.join(od.D, 'parcels', 'w3_z2_fresh_samples.parquet'))
    S = {(f, c): g[['parcref', 'region', 'y']].reset_index(drop=True) for (f, c), g in d.groupby(['family', 'comp'])}
    region = d.drop_duplicates('parcref').set_index('parcref').region
    sig, PP = inputs(S, region)
    W = sig.pivot_table(index='parcref', columns='period', values=['s2_gap', 's2_clear'] + [f'ood_pct|{m}' for m in CHAIN])
    xy = pd.read_parquet(os.path.join(od.D, 'parcels', 'parcel_panel.parquet'), columns=['parcref', 'x', 'y']).drop_duplicates('parcref').set_index('parcref')
    res = {}
    for (fam, comp), df in S.items():
        P = PP[(fam, comp)]
        # ---- copied from w3_z_step3.main (frozen) ----
        y = df.y.values; reg = df.region.values; n = len(df)
        w = W.reindex(df.parcref)
        has = {m: np.all([np.isfinite(P[m][s]) for s in SETS], axis=0) for m in CHAIN}
        C = {m: {s: calibrate(np.where(has[m], P[m][s], np.nan), y, reg) for s in SETS} for m in CHAIN}
        prev = np.zeros(n)
        for r in np.unique(reg):
            prev[reg == r] = y[reg != r].mean()
        ood = lambda m: (w[f'ood_pct|{m}'] > OOD).any(axis=1).values
        trig = {'N': (w['s2_gap'] >= GAP).any(axis=1).values | ood('N') | ~has['N'],
                'TESSERA': ood('TESSERA') | ~has['TESSERA'], 'OlmoEarth v1.3': ood('OlmoEarth v1.3') | ~has['OlmoEarth v1.3']}
        rh = np.where(~trig['N'], 0, np.where(~trig['TESSERA'], 1, np.where(~trig['OlmoEarth v1.3'], 2, -1)))
        rn = np.where(has['N'], 0, -1)
        Xg = w.values.astype(float)
        brier = np.stack([np.where(has[m], (C[m]['pre+post'] - y) ** 2, np.inf) for m in CHAIN])
        best = brier.argmin(0)
        rg = np.full(n, -1)
        for r in np.unique(reg):
            tr = (reg != r) & np.isfinite(brier).any(0); te = reg == r
            med = np.nanmedian(Xg[tr], axis=0)
            fill = lambda A: np.where(np.isnan(A), med, A)
            sc = StandardScaler().fit(fill(Xg[tr]))
            if len(np.unique(best[tr])) < 2:
                pick = np.full(te.sum(), best[tr][0])
            else:
                lr = LogisticRegression(max_iter=2000).fit(sc.transform(fill(Xg[tr])), best[tr])
                pick = lr.predict(sc.transform(fill(Xg[te])))
            for j, i in enumerate(np.where(te)[0]):
                order = [pick[j]] + [k for k in range(3) if k != pick[j]]
                rg[i] = next((k for k in order if has[CHAIN[k]][i]), -1)
        Pall = {'N': compose(rn, C, prev), 'hand-off': compose(rh, C, prev), 'gate': compose(rg, C, prev)}
        full = np.arange(n)
        point = {k: dai.istar(y, v, full) for k, v in Pall.items()}
        # ---- end of copied block ----
        r = dict(n=n, Istar=point, route_share={'gate': {CHAIN[k] if k >= 0 else 'abstain': float((rg == k).mean()) for k in (0, 1, 2, -1)},
                                                'hand-off': {CHAIN[k] if k >= 0 else 'abstain': float((rh == k).mean()) for k in (0, 1, 2, -1)}})
        if comp == 'B':
            for lab, G in (('parcel', dai.groups_parcel(df, full)), ('block_10km', dai.groups_block(df, full, xy))):
                D = dai.draws(y, Pall, G)
                r[lab] = {k: (D[k] - D['N']).tolist() for k in ('hand-off', 'gate')}
        res[(fam, comp)] = r
        print(fam, comp, {k: round(v, 3) for k, v in point.items()}, flush=True)
    finish(res)


def holm(res, k, lab):
    d = {f: np.array(res[(f, 'B')][lab][k]) for f in FAMS}
    ps = {f: float(min(1.0, 2 * min((d[f] <= 0).mean(), (d[f] >= 0).mean()))) for f in FAMS}
    out = {}; run = 0.0
    for rank, f in enumerate(sorted(FAMS, key=lambda f: ps[f])):
        run = max(run, (len(FAMS) - rank) * ps[f]); a = 0.05 / (len(FAMS) - rank)
        out[f] = dict(est=res[(f, 'B')]['Istar'][k] - res[(f, 'B')]['Istar']['N'], p=ps[f], p_holm=min(1.0, run),
                      ci=[float(np.quantile(d[f], a / 2)), float(np.quantile(d[f], 1 - a / 2))], level=1 - a)
    return out


def finish(res):
    ks = ['N', 'hand-off', 'gate']
    calib = {k: {c: res[(c, 'A')]['Istar'][k] for c in mc.CONTROLS} for k in ks}
    cpass = {k: all(abs(v) <= 0.02 for v in calib[k].values()) for k in ks}
    H = {k: {lab: holm(res, k, lab) for lab in ('parcel', 'block_10km')} for k in ('gate', 'hand-off')}
    read = {}
    for f in FAMS:
        b, a = res[(f, 'B')], res[(f, 'A')]
        inv = {k: abs(a['Istar'][k] - b['Istar'][k]) for k in ks}
        h = H['gate']['parcel'][f]; lo, hi = h['ci']
        above = lo > 0
        c1 = above and cpass['gate'] and inv['gate'] < 0.03
        c2 = above and not cpass['gate']
        c3 = cpass['gate'] and (not (lo <= STEP3[f] <= hi) or hi <= 0)
        inconclusive = (not above) and lo <= STEP3[f] <= hi
        read[f] = dict(C1_confirmed=bool(c1), C2_round_the_check=bool(c2), C3_not_reproduced=bool(c3), inconclusive=bool(inconclusive),
                       invariance=inv, ci=[lo, hi], est=h['est'])
    slim = {f'{f} | {c}': {k: v for k, v in r.items() if k not in ('parcel', 'block_10km')} for (f, c), r in res.items()}
    json.dump(dict(results=slim, calibration=calib, calibration_pass=cpass, holm=H, reading=read), open(os.path.join(RES, 'w3_z2_partA.json'), 'w'), indent=1, default=float)
    s = lambda v: f'{v:+.3f}'; yn = lambda v: 'yes' if v else 'no'
    L = ['# W3-Z2 Part A: the learned gate on fresh fields', '',
         'Registered in [w3_z2_gate_confirmation_protocol.md](w3_z2_gate_confirmation_protocol.md) before any fresh input was extracted. '
         'Gate frozen as in W3-Z Step 3 (commit e169edc); fresh samples in [w3_z2_sample.md](w3_z2_sample.md). Holm across the two testable families.', '',
         '## Calibration on fresh controls (I*; within ±0.02)', '', '| | Buffer strips | Management only | passes |', '|---|---|---|---|']
    for k in ks:
        L.append(f"| {k} | {s(calib[k]['Buffer strips (control)'])} | {s(calib[k]['Management only (control)'])} | {yn(cpass[k])} |")
    L += ['', '## Gate against N (comparison B)', '', '| Family | I* N | I* gate | gate − N (Holm interval) | 10 km blocks | Step 3 estimate | invariance gate | C1 confirmed | C2 round the check | C3 not reproduced | inconclusive |', '|---|---|---|---|---|---|---|---|---|---|---|']
    for f in FAMS:
        b = res[(f, 'B')]; rd = read[f]; hb = H['gate']['block_10km'][f]
        L.append(f"| {f} | {s(b['Istar']['N'])} | {s(b['Istar']['gate'])} | {s(rd['est'])} ({s(rd['ci'][0])} to {s(rd['ci'][1])}) | {s(hb['ci'][0])} to {s(hb['ci'][1])} | {s(STEP3[f])} | "
                 f"{rd['invariance']['gate']:.3f} | {yn(rd['C1_confirmed'])} | {yn(rd['C2_round_the_check'])} | {yn(rd['C3_not_reproduced'])} | {yn(rd['inconclusive'])} |")
    L += ['', 'Rule hand-off beside (descriptive): ' + '; '.join(f"{f}: {s(H['hand-off']['parcel'][f]['est'])} ({s(H['hand-off']['parcel'][f]['ci'][0])} to {s(H['hand-off']['parcel'][f]['ci'][1])})" for f in FAMS)
          + f"; calibration {s(calib['hand-off']['Buffer strips (control)'])}, {s(calib['hand-off']['Management only (control)'])}.", '',
          '## Gate routing (share of fields)', '', '| Sample | N | TESSERA | OlmoEarth | abstain |', '|---|---|---|---|---|']
    for (f, c), r in res.items():
        q = r['route_share']['gate']
        L.append(f"| {f} ({c}) | {q['N']:.3f} | {q['TESSERA']:.3f} | {q['OlmoEarth v1.3']:.3f} | {q['abstain']:.3f} |")
    L += ['', 'C1: calibration on fresh controls, Holm interval above zero, invariance < 0.03. C2: interval above zero but calibration fails. '
          'C3: calibration passes and the interval excludes the Step 3 estimate or lies at or below zero. Inconclusive: interval not above zero but contains the Step 3 estimate. '
          'Includes OlmoEarth v1.3 Embeddings by Ai2 (Source Cooperative), used under the OlmoEarth Artifact License (no military or extractive uses).']
    open(os.path.join(RES, 'w3_z2_partA.md'), 'w').write('\n'.join(L) + '\n')
    print('\n'.join(L))


if __name__ == '__main__':
    main()
