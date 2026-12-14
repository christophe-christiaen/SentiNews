"""W3-Z2 Part B (wp3_elms_effect/results/w3_z2_gate_confirmation_protocol.md, registered 14 December 2026; details fixed in its
record before running): is the Step 3 gate's gain competence? Diagnostic, not confirmatory, on the original W3-Z samples.

1. Transferred gate: the Step 3 gate's model, fitted for each held-out region on the pooled OTHER families of the same
   comparison (options B: the other five option families' B samples; options A: the other five option families' A samples;
   controls A: the six option families' A samples), training regions only; applied to the family's held-out region.
2. Label-free gate: the Step 3 gate's model, but the target on training fields is the model whose calibrated pre+post score
   is furthest from 0.5 (most confident); outcomes are not used for the target (isotonic calibration still uses training labels,
   as registered for every arm).
3. Routing stability: for each option family, the share of its positive fields routed to the same model by the Step 3 gate
   fitted on the B sample and on the A sample (positives are the same fields in both).
Everything else as in w3_z_step3.py (frozen): pool, signals, calibration, fallback order, abstention, frame, seed 29.
C4 (descriptive): transferred and label-free gates keep at least half the Step 3 gate gain.

Output  wp3_elms_effect/results/w3_z2_partB.md, .json (aggregates only)
"""
import json, os, sys
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import option_detection as od
import w3_4_model_comparison as mc
import w3_x_delta_ai as dai
from w3_z_step3 import load, calibrate, compose, CHAIN, SETS, SIG

RES = os.path.join(ROOT, 'wp3_elms_effect', 'results')


def prep(df, P, W):
    y = df.y.values; reg = df.region.values; n = len(df)
    w = W.reindex(df.parcref)
    has = {m: np.all([np.isfinite(P[m][s]) for s in SETS], axis=0) for m in CHAIN}
    C = {m: {s: calibrate(np.where(has[m], P[m][s], np.nan), y, reg) for s in SETS} for m in CHAIN}
    prev = np.zeros(n)
    for r in np.unique(reg):
        prev[reg == r] = y[reg != r].mean()
    brier = np.stack([np.where(has[m], (C[m]['pre+post'] - y) ** 2, np.inf) for m in CHAIN])
    conf = np.stack([np.where(has[m], np.abs(C[m]['pre+post'] - 0.5), -np.inf) for m in CHAIN])
    return dict(y=y, reg=reg, n=n, X=w.values.astype(float), has=has, C=C, prev=prev, best=brier.argmin(0), conf_best=conf.argmax(0),
                ok=np.isfinite(brier).any(0), parcref=df.parcref.values)


def route(d, pick_fn):
    """pick_fn(region) -> predicted model index for the held-out region's fields; fallback as Step 3."""
    rg = np.full(d['n'], -1)
    for r in np.unique(d['reg']):
        te = d['reg'] == r
        pick = pick_fn(r, d['X'][te])
        for j, i in enumerate(np.where(te)[0]):
            order = [pick[j]] + [k for k in range(3) if k != pick[j]]
            rg[i] = next((k for k in order if d['has'][CHAIN[k]][i]), -1)
    return rg


def fitter(Xtr, ytr):
    med = np.nanmedian(Xtr, axis=0)
    fill = lambda A: np.where(np.isnan(A), med, A)
    sc = StandardScaler().fit(fill(Xtr))
    if len(np.unique(ytr)) < 2:
        return lambda A: np.full(len(A), ytr[0])
    lr = LogisticRegression(max_iter=2000).fit(sc.transform(fill(Xtr)), ytr)
    return lambda A: lr.predict(sc.transform(fill(A)))


def main():
    S, _ = dai.samples()
    sig = pd.read_parquet(SIG)
    W = sig.pivot_table(index='parcref', columns='period', values=['s2_gap', 's2_clear'] + [f'ood_pct|{m}' for m in CHAIN])
    D = {}
    for key, df in S.items():
        P, _ = load(key[0], key[1], df)
        D[key] = prep(df, P, W); print('prepared', key, flush=True)
    res, routes = {}, {}
    for (fam, comp), d in D.items():
        own = lambda r, A, d=d: fitter(d['X'][(d['reg'] != r) & d['ok']], d['best'][(d['reg'] != r) & d['ok']])(A)
        donors = [k for k in D if k[1] == comp and k[0] != fam and k[0] in mc.OPTIONS]

        def transfer(r, A, donors=donors):
            Xs = np.vstack([D[k]['X'][(D[k]['reg'] != r) & D[k]['ok']] for k in donors])
            ys = np.concatenate([D[k]['best'][(D[k]['reg'] != r) & D[k]['ok']] for k in donors])
            return fitter(Xs, ys)(A)
        free = lambda r, A, d=d: fitter(d['X'][(d['reg'] != r) & d['ok']], d['conf_best'][(d['reg'] != r) & d['ok']])(A)
        R = {'N': np.where(d['has']['N'], 0, -1), 'gate': route(d, own), 'transferred': route(d, transfer), 'label-free': route(d, free)}
        routes[(fam, comp)] = R['gate']
        Pall = {k: compose(v, d['C'], d['prev']) for k, v in R.items()}
        full = np.arange(d['n'])
        r_ = dict(n=d['n'], Istar={k: dai.istar(d['y'], v, full) for k, v in Pall.items()},
                  route_share={k: {CHAIN[i] if i >= 0 else 'abstain': float((v == i).mean()) for i in (0, 1, 2, -1)} for k, v in R.items() if k != 'N'})
        if comp == 'B':
            Dr = dai.draws(d['y'], Pall, dai.groups_parcel(S[(fam, comp)], full))
            r_['parcel'] = {k: (Dr[k] - Dr['N']).tolist() for k in ('gate', 'transferred', 'label-free')}
        res[(fam, comp)] = r_
        print(fam, comp, {k: round(v, 3) for k, v in r_['Istar'].items()}, flush=True)
    stab = {}
    for f in mc.OPTIONS:
        b, a = D[(f, 'B')], D[(f, 'A')]
        pb = pd.Series(routes[(f, 'B')][b['y'] == 1], index=b['parcref'][b['y'] == 1])
        pa = pd.Series(routes[(f, 'A')][a['y'] == 1], index=a['parcref'][a['y'] == 1])
        c = pb.index.intersection(pa.index)
        stab[f] = dict(fields=int(len(c)), same_route=float((pb.loc[c].values == pa.loc[c].values).mean()))
    finish(res, stab)


def holm(res, k):
    fams = mc.OPTIONS
    d = {f: np.array(res[(f, 'B')]['parcel'][k]) for f in fams}
    ps = {f: float(min(1.0, 2 * min((d[f] <= 0).mean(), (d[f] >= 0).mean()))) for f in fams}
    out = {}; run = 0.0
    for rank, f in enumerate(sorted(fams, key=lambda f: ps[f])):
        run = max(run, (len(fams) - rank) * ps[f]); a = 0.05 / (len(fams) - rank)
        out[f] = dict(est=res[(f, 'B')]['Istar'][k] - res[(f, 'B')]['Istar']['N'], p_holm=min(1.0, run),
                      ci=[float(np.quantile(d[f], a / 2)), float(np.quantile(d[f], 1 - a / 2))])
    return out


def finish(res, stab):
    ks = ['N', 'gate', 'transferred', 'label-free']
    calib = {k: {c: res[(c, 'A')]['Istar'][k] for c in mc.CONTROLS} for k in ks}
    cpass = {k: all(abs(v) <= 0.02 for v in calib[k].values()) for k in ks}
    H = {k: holm(res, k) for k in ('gate', 'transferred', 'label-free')}
    inv = {f: {k: abs(res[(f, 'A')]['Istar'][k] - res[(f, 'B')]['Istar'][k]) for k in ks} for f in mc.OPTIONS}
    c4 = {f: {k: bool(H['gate'][f]['est'] > 0 and H[k][f]['est'] >= 0.5 * H['gate'][f]['est']) for k in ('transferred', 'label-free')} for f in mc.OPTIONS}
    slim = {f'{f} | {c}': {k: v for k, v in r.items() if k != 'parcel'} for (f, c), r in res.items()}
    json.dump(dict(results=slim, calibration=calib, calibration_pass=cpass, holm=H, invariance=inv, stability=stab, C4=c4),
              open(os.path.join(RES, 'w3_z2_partB.json'), 'w'), indent=1, default=float)
    s = lambda v: f'{v:+.3f}'; yn = lambda v: 'yes' if v else 'no'
    L = ['# W3-Z2 Part B: is the gate\'s gain competence? (diagnostic)', '',
         'Registered in [w3_z2_gate_confirmation_protocol.md](w3_z2_gate_confirmation_protocol.md); details fixed in its record before running. '
         'Original W3-Z samples; everything as in W3-Z Step 3 except how the gate is trained. Not confirmatory.', '',
         '## Calibration (controls against never-treated land, I*; within ±0.02)', '', '| | Buffer strips | Management only | passes |', '|---|---|---|---|']
    for k in ks:
        L.append(f"| {k} | {s(calib[k]['Buffer strips (control)'])} | {s(calib[k]['Management only (control)'])} | {yn(cpass[k])} |")
    L += ['', '## Gain over N, comparison B (Holm across six families, parcels)', '',
          '| Family | Step 3 gate | transferred gate | label-free gate | C4 transferred / label-free | invariance gate / transferred / label-free | gate routing stable (B vs A) |', '|---|---|---|---|---|---|---|']
    for f in mc.OPTIONS:
        cell = lambda k: f"{s(H[k][f]['est'])} ({s(H[k][f]['ci'][0])} to {s(H[k][f]['ci'][1])})"
        L.append(f"| {f} | {cell('gate')} | {cell('transferred')} | {cell('label-free')} | {yn(c4[f]['transferred'])} / {yn(c4[f]['label-free'])} | "
                 f"{inv[f]['gate']:.3f} / {inv[f]['transferred']:.3f} / {inv[f]['label-free']:.3f} | {stab[f]['same_route']:.0%} of {stab[f]['fields']:,} |")
    L += ['', '## Routing (share of fields; options B, controls A)', '', '| Sample | gate N / TESSERA / OlmoEarth | transferred | label-free |', '|---|---|---|---|']
    for (f, c), r in res.items():
        if (f in mc.CONTROLS) != (c == 'A'):
            continue
        q = lambda k: ' / '.join(f"{r['route_share'][k][m]:.2f}" for m in CHAIN)
        L.append(f"| {f} ({c}) | {q('gate')} | {q('transferred')} | {q('label-free')} |")
    L += ['', 'C4 (descriptive): a gate variant keeps at least half of the Step 3 gate gain (only where that gain is positive). '
          'Includes OlmoEarth v1.3 Embeddings by Ai2 (Source Cooperative), used under the OlmoEarth Artifact License (no military or extractive uses).']
    open(os.path.join(RES, 'w3_z2_partB.md'), 'w').write('\n'.join(L) + '\n')
    print('\n'.join(L))


if __name__ == '__main__':
    main()
