"""W3-R: a self-auditing router (protocol: wp3_elms_effect/results/w3_r_router_protocol.md, approved and registered
16 December 2026 before any router statistic).

Tools N -> TESSERA -> OlmoEarth v1.3, cached leave-one-region-out scores of W3-Z Step 3 (original samples) and W3-Z2
Part A (fresh samples), isotonic-calibrated within training regions exactly as Step 3. No model is refitted.
Eligibility as Step 3. Audit: control fields (buffer strips, management only, comparison A) split once into halves by
10 km block (seed 31); a tool is admitted in a region if |I*| <= tau for both controls on the audit half (tau = 0.02).
Each field goes to the first eligible, admitted tool, else abstains (training-region base rate).
Readings as the protocol. Output: wp3_elms_effect/results/w3_r_router.md, .json (aggregates only)
"""
import json, os, pickle, sys
import numpy as np, pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import option_detection as od
import w3_4_model_comparison as mc
import w3_x_delta_ai as dai
from w3_z_step3 import load, calibrate, compose, CHAIN, SETS, GAP, OOD, SIG, RES, LOGS

TAU = 0.02; TAUS = [0.01, 0.02, 0.03]; GAPS = [0.33, 0.40, 0.50]
FRESH_FAMS = ['Cover crops', 'In-field flower and bird-food plots']


def prepare(df, P, W):
    """Calibrated scores, eligibility, base-rate fallback for one sample (Step 3 code, unchanged)."""
    y = df.y.values; reg = df.region.values; n = len(df)
    w = W.reindex(df.parcref)
    has = {m: np.all([np.isfinite(P[m][s]) for s in SETS], axis=0) for m in CHAIN}
    C = {m: {s: calibrate(np.where(has[m], P[m][s], np.nan), y, reg) for s in SETS} for m in CHAIN}
    prev = np.zeros(n)
    for r in np.unique(reg):
        prev[reg == r] = y[reg != r].mean()
    ood = lambda m: (w[f'ood_pct|{m}'] > OOD).any(axis=1).values
    gapmax = w['s2_gap'].max(axis=1).values
    return dict(df=df, y=y, reg=reg, n=n, has=has, C=C, prev=prev, gapmax=gapmax,
                ood={m: ood(m) for m in CHAIN})


def eligible(d, gap):
    g = np.nan_to_num(d['gapmax'], nan=0.0) >= gap
    return {'N': ~(g | d['ood']['N'] | ~d['has']['N']),
            'TESSERA': ~(d['ood']['TESSERA'] | ~d['has']['TESSERA']),
            'OlmoEarth v1.3': ~(d['ood']['OlmoEarth v1.3'] | ~d['has']['OlmoEarth v1.3'])}


def blocks(df, xy):
    p = df.parcref.values
    return pd.Series(df.region.values).astype(str).values + '|' + (xy.loc[p, 'x'].values // 10_000).astype(int).astype(str) + '_' + (xy.loc[p, 'y'].values // 10_000).astype(int).astype(str)


def safe_istar(y, P, ix):
    if len(ix) == 0 or y[ix].min() == y[ix].max():
        return np.nan
    return dai.istar(y, P, ix)


def audit(D, half, tau):
    """admit[m][region] from the audit half of both control samples."""
    regions = sorted(set(np.concatenate([D[(c, 'A')]['reg'] for c in mc.CONTROLS])))
    stat, admit = {}, {}
    for m in CHAIN:
        stat[m], admit[m] = {}, {}
        for r in regions:
            v = {}
            for c in mc.CONTROLS:
                d = D[(c, 'A')]
                ix = np.where((half[c] == 0) & (d['reg'] == r) & d['has'][m])[0]
                v[c] = safe_istar(d['y'], d['C'][m], ix)
            stat[m][r] = v
            admit[m][r] = bool(all(np.isfinite(x) and abs(x) <= tau for x in v.values()))
    return stat, admit


def route(d, admit, gap):
    el = eligible(d, gap); rt = np.full(d['n'], -1)
    for k in range(len(CHAIN) - 1, -1, -1):
        m = CHAIN[k]
        ok = el[m] & np.array([admit[m].get(r, False) for r in d['reg']])
        rt = np.where(ok, k, rt)
    return rt


def score_sets(d, rt):
    return compose(rt, d['C'], d['prev'])


def holm(ds, est):
    fams = list(ds); ps = {f: float(min(1.0, 2 * min((ds[f] <= 0).mean(), (ds[f] >= 0).mean()))) for f in fams}
    order = sorted(fams, key=lambda f: ps[f]); out = {}; run = 0.0
    for rank, f in enumerate(order):
        run = max(run, (len(fams) - rank) * ps[f]); a = 0.05 / (len(fams) - rank)
        out[f] = dict(est=est[f], p=ps[f], p_holm=min(1.0, run), ci=[float(np.quantile(ds[f], a / 2)), float(np.quantile(ds[f], 1 - a / 2))])
    return out


def main():
    xy = pd.read_parquet(os.path.join(od.D, 'parcels', 'parcel_panel.parquet'), columns=['parcref', 'x', 'y']).drop_duplicates('parcref').set_index('parcref')
    # ---------------- original samples
    S, _ = dai.samples()
    sig = pd.read_parquet(SIG)
    W = sig.pivot_table(index='parcref', columns='period', values=['s2_gap', 's2_clear'] + [f'ood_pct|{m}' for m in CHAIN])
    D = {}
    for key, df in S.items():
        P, _ = load(key[0], key[1], df)
        D[key] = prepare(df, P, W); print('prepared', key, flush=True)
    # audit / check halves by 10 km block (seed 31), one assignment for all control samples
    bk = {c: blocks(D[(c, 'A')]['df'], xy) for c in mc.CONTROLS}
    ub = np.unique(np.concatenate(list(bk.values())))
    side = dict(zip(ub, np.random.default_rng(31).integers(0, 2, len(ub))))
    half = {c: np.array([side[b] for b in bk[c]]) for c in mc.CONTROLS}

    def run(tau, gap, boot=False):
        stat, admit = audit(D, half, tau)
        out = {'admit': admit, 'audit_stat': stat, 'fam': {}, 'controls_check': {}, 'share': {}}
        Pr = {}
        for key, d in D.items():
            rt = route(d, admit, gap); rn = np.where(d['has']['N'], 0, -1)
            Pr[key] = {'router': score_sets(d, rt), 'N': score_sets(d, rn)}
            out['share'][f'{key[0]} | {key[1]}'] = {(CHAIN[k] if k >= 0 else 'abstain'): float((rt == k).mean()) for k in (0, 1, 2, -1)}
            full = np.arange(d['n'])
            ans = np.where(rt >= 0)[0]
            out['fam'][f'{key[0]} | {key[1]}'] = dict(Istar={k: safe_istar(d['y'], v, full) for k, v in Pr[key].items()},
                                                    coverage=float((rt >= 0).mean()), Istar_answered=safe_istar(d['y'], Pr[key]['router'], ans))
        for c in mc.CONTROLS:
            d = D[(c, 'A')]; ix = np.where(half[c] == 1)[0]
            out['controls_check'][c] = {k: safe_istar(d['y'], Pr[(c, 'A')][k], ix) for k in ('router', 'N')}
        if boot:
            dr = {}
            for f in mc.OPTIONS:
                d = D[(f, 'B')]; full = np.arange(d['n'])
                for lab, G in (('parcel', dai.groups_parcel(d['df'], full)), ('block_10km', dai.groups_block(d['df'], full, xy))):
                    Z = dai.draws(d['y'], Pr[(f, 'B')], G)
                    dr.setdefault(lab, {})[f] = Z['router'] - Z['N']
            est = {f: out['fam'][f'{f} | B']['Istar']['router'] - out['fam'][f'{f} | B']['Istar']['N'] for f in mc.OPTIONS}
            out['holm'] = {lab: holm(dr[lab], est) for lab in dr}
        return out

    main_run = run(TAU, GAP, boot=True)
    calibrated = all(abs(main_run['controls_check'][c]['router']) <= 0.02 for c in mc.CONTROLS)
    read = {}
    for f in mc.OPTIONS:
        b, a = main_run['fam'][f'{f} | B'], main_run['fam'][f'{f} | A']
        inv = abs(a['Istar']['router'] - b['Istar']['router'])
        read[f] = dict(R_adds=bool(calibrated and main_run['holm']['parcel'][f]['ci'][0] > 0 and inv < 0.03), invariance=float(inv))
    other = np.mean([main_run['share'][f'{f} | B']['TESSERA'] + main_run['share'][f'{f} | B']['OlmoEarth v1.3'] for f in mc.OPTIONS])
    only_n = all(main_run['admit']['N'].values()) and not any(v for m in CHAIN[1:] for v in main_run['admit'][m].values())
    reduces_to_N = bool(only_n or other < 0.01)
    grid = {}
    for t in TAUS:
        for g in GAPS:
            if (t, g) == (TAU, GAP):
                o = main_run
            else:
                o = run(t, g)
            grid[f'tau={t} gap={g}'] = dict(controls_check={c: o['controls_check'][c]['router'] for c in mc.CONTROLS},
                                            coverage={f: o['fam'][f'{f} | B']['coverage'] for f in mc.OPTIONS},
                                            Istar_answered={f: o['fam'][f'{f} | B']['Istar_answered'] for f in mc.OPTIONS})
            print('grid', t, g, flush=True)
    # ---------------- fresh samples: admission from the original audit, applied unchanged
    fr = pd.read_parquet(os.path.join(od.D, 'parcels', 'w3_z2_fresh_samples.parquet'))
    SF = {(f, c): g[['parcref', 'region', 'y']].reset_index(drop=True) for (f, c), g in fr.groupby(['family', 'comp'])}
    sigf, PP = pickle.load(open(os.path.join(LOGS, 'w3z2_cache', 'inputs.pkl'), 'rb'))
    WF = sigf.pivot_table(index='parcref', columns='period', values=['s2_gap', 's2_clear'] + [f'ood_pct|{m}' for m in CHAIN])
    fresh = {'fam': {}, 'controls': {}}
    FD = {key: prepare(df, PP[key], WF) for key, df in SF.items()}
    Pf = {}
    for key, d in FD.items():
        rt = route(d, main_run['admit'], GAP); rn = np.where(d['has']['N'], 0, -1)
        Pf[key] = {'router': score_sets(d, rt), 'N': score_sets(d, rn)}
        fresh['fam'][f'{key[0]} | {key[1]}'] = dict(Istar={k: safe_istar(d['y'], v, np.arange(d['n'])) for k, v in Pf[key].items()},
                                                  coverage=float((rt >= 0).mean()))
    for c in mc.CONTROLS:
        fresh['controls'][c] = fresh['fam'][f'{c} | A']['Istar']['router']
    fcal = all(abs(v) <= 0.02 for v in fresh['controls'].values())
    dr = {}
    for f in FRESH_FAMS:
        d = FD[(f, 'B')]; Z = dai.draws(d['y'], Pf[(f, 'B')], dai.groups_parcel(d['df'], np.arange(d['n'])))
        dr[f] = Z['router'] - Z['N']
    fest = {f: fresh['fam'][f'{f} | B']['Istar']['router'] - fresh['fam'][f'{f} | B']['Istar']['N'] for f in FRESH_FAMS}
    fresh['holm'] = holm(dr, fest)
    for f in FRESH_FAMS:
        read[f]['R_confirmed'] = bool(read[f]['R_adds'] and fcal and fresh['holm'][f]['ci'][0] > 0) if read[f]['R_adds'] else None
    res = dict(main=main_run, calibrated=calibrated, reduces_to_N=reduces_to_N, other_tool_share=float(other),
               reading=read, grid=grid, fresh=fresh, fresh_calibrated=fcal)
    json.dump(res, open(os.path.join(RES, 'w3_r_router.json'), 'w'), indent=1, default=lambda v: float(v) if isinstance(v, (np.floating, np.integer)) else str(v))
    report(res)


def report(res):
    m = res['main']; s = lambda v: 'n/a' if v is None or not np.isfinite(v) else f'{v:+.3f}'
    yn = lambda v: 'n/a' if v is None else ('yes' if v else 'no')
    L = ['# W3-R: a self-auditing router', '',
         'Run of [w3_r_router_protocol.md](w3_r_router_protocol.md) (approved and registered 16 December 2026 before any router statistic). '
         'Tools N → TESSERA → OlmoEarth v1.3 (cached, calibrated leave-one-region-out scores; no refitting). A tool is admitted in a region if both negative '
         'controls are within ±0.02 (I*) on the audit half of the control fields; fields with no eligible, admitted tool abstain (chance).', '',
         '## Admission (audit half, τ = 0.02)', '', '| Tool | ' + ' | '.join(sorted(m['admit']['N'])) + ' |', '|---|' + '---|' * len(m['admit']['N'])]
    for t in CHAIN:
        L.append(f'| {t} | ' + ' | '.join('**in**' if m['admit'][t][r] else 'out' for r in sorted(m['admit'][t])) + ' |')
    L += ['', 'Audit statistics (buffer strips / management only) per tool and region are in the JSON.', '',
          '## Calibration on the check half (controls against never-treated land, I*)', '', '| | Buffer strips | Management only | within ±0.02 |', '|---|---|---|---|']
    for k in ('router', 'N'):
        v = [m['controls_check'][c][k] for c in mc.CONTROLS]
        L.append(f"| {k} | {s(v[0])} | {s(v[1])} | {yn(all(abs(x) <= 0.02 for x in v))} |")
    L += ['', '## Option families (comparison B, original samples)', '',
          '| Family | coverage | share N / TESSERA / OlmoEarth / abstain | I* N | I* router | router − N (Holm interval) | 10 km Holm | invariance | R-adds | R-confirmed (fresh) |',
          '|---|---|---|---|---|---|---|---|---|---|']
    for f in mc.OPTIONS:
        b = m['fam'][f'{f} | B']; sh = m['share'][f'{f} | B']; h = m['holm']['parcel'][f]; hb = m['holm']['block_10km'][f]; r = res['reading'][f]
        L.append(f"| {f} | {b['coverage']:.3f} | {' / '.join(f'{sh[k]:.3f}' for k in CHAIN + ['abstain'])} | {s(b['Istar']['N'])} | {s(b['Istar']['router'])} | "
                 f"{s(h['est'])} ({s(h['ci'][0])} to {s(h['ci'][1])}) | {s(hb['ci'][0])} to {s(hb['ci'][1])} | {r['invariance']:.3f} | {yn(r['R_adds'])} | {yn(r.get('R_confirmed'))} |")
    L += ['', f"Router reduces to N: **{yn(res['reduces_to_N'])}** (mean share of fields answered by TESSERA or OlmoEarth: {res['other_tool_share']:.3f}).", '',
          '## Fresh samples (W3-Z2; admission from the original audit, unchanged)', '',
          f"Controls (router I*): " + ', '.join(f"{c} {s(v)}" for c, v in res['fresh']['controls'].items()) + f" — calibrated: {yn(res['fresh_calibrated'])}.", '',
          '| Family | coverage | I* N | I* router | router − N (Holm interval) |', '|---|---|---|---|---|']
    for f in FRESH_FAMS:
        b = res['fresh']['fam'][f'{f} | B']; h = res['fresh']['holm'][f]
        L.append(f"| {f} | {b['coverage']:.3f} | {s(b['Istar']['N'])} | {s(b['Istar']['router'])} | {s(h['est'])} ({s(h['ci'][0])} to {s(h['ci'][1])}) |")
    L += ['', '## Coverage and reliability (descriptive; not used in any rule)', '',
          '| τ, gap | controls (check half) | coverage by family | answered-field I* by family |', '|---|---|---|---|']
    for k, g in res['grid'].items():
        L.append(f"| {k} | {' / '.join(s(v) for v in g['controls_check'].values())} | {' / '.join(f'{v:.2f}' for v in g['coverage'].values())} | {' / '.join(s(v) for v in g['Istar_answered'].values())} |")
    L += ['', 'Family order in the last two columns: ' + ', '.join(mc.OPTIONS) + '.', '',
          'Rules fixed in advance: router calibrated = both controls within ±0.02 on the check half; R-adds = calibrated, Holm interval of router − N above zero, '
          'invariance |I*(A) − I*(B)| < 0.03; R-confirmed = R-adds, calibrated on fresh controls, Holm interval above zero on fresh fields (two families). '
          'Includes OlmoEarth v1.3 Embeddings by Ai2 (Source Cooperative), used under the OlmoEarth Artifact License (no military or extractive uses).']
    open(os.path.join(RES, 'w3_r_router.md'), 'w').write('\n'.join(L) + '\n')
    print('\n'.join(L))


if __name__ == '__main__':
    main()
