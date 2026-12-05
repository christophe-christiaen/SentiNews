"""Addendum 5, OE13 for land management (wp3_elms_effect/results/w3_x_addendum5_products_protocol.md, plan in the
record of 5 December 2026, fixed before any OE13 statistic).

(a) I*(OE13) in the four-model frame, calibration and invariance; paired OE13 - AlphaEarth and OE13 - Sentinel-2 in
    comparison B for the six option families, Holm over the 12.
(b) dAI(OE13) = I*(N + OE13) - I*(N), N = Sentinel-2 + NDTI + Sentinel-1, reusing the registered run's cached
    predictions for N, AlphaEarth, TESSERA, Presto; Holm over the four embeddings within each family.
(c) 64 dimensions primary, 128 sensitivity.
(d) descriptive: OE13 calendar 2019 vs addendum 3's OlmoEarth farm season 2019/20 on the E3b subsample (first PCs).

OlmoEarth v1.3 Embeddings by Ai2 (Source Cooperative), OlmoEarth Artifact License: no military or extractive uses.

Usage   python w3_x_oe13.py DAI_CACHE OE13_CACHE [--e3b-emb EMB_DIR]
        DAI_CACHE = logs/dai_cache_ndti (registered ΔAI run), OE13_CACHE = new folder for this run's predictions,
        EMB_DIR = the project Drive's e3b_emb (passed in, not hard-coded).
Output  wp3_elms_effect/results/w3_x_oe13.md, .json (aggregates only)
"""
import argparse, glob, json, os, pickle
import numpy as np, pandas as pd
from sklearn.decomposition import PCA
import option_detection as od
import w3_4_metric as m
import w3_4_model_comparison as mc
import w3_x_delta_ai as dai

RES = mc.RES
OE = os.path.join(od.D, 'embeddings', 'oe13_parcels')
EMB4 = ['AlphaEarth', 'TESSERA', 'Presto', 'OE13']
WID = {'OE13': 64, 'OE13-128': 128}


def oe13(years, keep, width):
    cols = [f'O{k:03d}' for k in range(width)]
    d = pd.concat([pd.read_parquet(os.path.join(OE, f'oe13_all_{y}.parquet'), columns=['parcref'] + cols) for y in years])
    return d[d.parcref.isin(keep)].groupby('parcref')[cols].mean()


def preds(df, F, N, cache, key):
    f = os.path.join(cache, f'oe13_{key}.pkl')
    if os.path.exists(f):
        return pickle.load(open(f, 'rb'))
    P = {}
    for name, src in (('AlphaEarth', F['AlphaEarth']), ('Sentinel-2', F['Sentinel-2']), ('OE13', F['OE13']), ('OE13-128', F['OE13-128']),
                      ('N+OE13', None), ('N+OE13-128', None)):
        def g(k):
            if src is not None:
                return src[k].reindex(df.parcref).values
            return np.hstack([N[k].reindex(df.parcref).values, F[name[2:]][k].reindex(df.parcref).values])
        sets = {'pre': g('pre'), 'pre+post': np.hstack([g('pre'), g('post')]), 'pre+2020': np.hstack([g('pre'), g('y2020')])}
        P[name] = {k: m.loro_pred(df, X) for k, X in sets.items()}
        print('  ', key, name, flush=True)
    pickle.dump(P, open(f, 'wb'))
    return P


def holm_rows(tests):
    """tests: list of (key, draws of difference, point). Holm-adjusted p and interval at the Holm level."""
    ps = [float(min(1.0, 2 * min((d <= 0).mean(), (d >= 0).mean()))) for _, d, _ in tests]
    k = len(ps); order = np.argsort(ps); adj = np.empty(k); run = 0.0
    for r, i in enumerate(order):
        run = max(run, (k - r) * ps[i]); adj[i] = min(1.0, run)
    out = {}
    for r, i in enumerate(order):
        key, d, pt = tests[i]; a = 0.05 / (k - r)
        out[key] = dict(est=pt, p=ps[i], p_holm=float(adj[i]), ci_holm=[float(np.quantile(d, a / 2)), float(np.quantile(d, 1 - a / 2))], level=1 - a)
    return out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('dai_cache'); ap.add_argument('cache'); ap.add_argument('--e3b-emb')
    a = ap.parse_args(); os.makedirs(a.cache, exist_ok=True)
    S, _ = dai.samples()
    keep = set(pd.concat([d.parcref for d in S.values()]))
    E = mc.features(keep)
    N, _ = dai.features(keep, True)
    F = {'AlphaEarth': E['AlphaEarth'], 'Sentinel-2': E['Sentinel-2']}
    for n, wd in WID.items():
        F[n] = {'pre': oe13([2018, 2019], keep, wd), 'y2020': oe13([2020], keep, wd), 'post': oe13([2025], keep, wd)}
    cover = {n: {k: int(v.notna().all(axis=1).sum()) for k, v in F[n].items()} for n in WID}
    print('OE13 parcels with values', cover, 'of', len(keep), flush=True)
    xy = pd.read_parquet(os.path.join(od.D, 'parcels', 'parcel_panel.parquet'), columns=['parcref', 'x', 'y']).drop_duplicates('parcref').set_index('parcref')

    res = {}
    for (fam, comp), df in S.items():
        key = f'{fam}_{comp}'.replace(' ', '_')
        Pd = pickle.load(open(os.path.join(a.dai_cache, f'dai__{key}.pkl'), 'rb'))     # N, N+AlphaEarth, N+TESSERA, N+Presto
        Po = preds(df, F, N, a.cache, key)
        P = {'N': Pd['N'], **{f'N+{e}': Pd[e] for e in dai.EMB}, **Po}
        y = df.y.values
        ok = np.all([np.isfinite(v) for mp in P.values() for v in mp.values()], axis=0); idx = np.where(ok)[0]
        point = {n: dai.istar(y, P[n], idx) for n in P}
        r = {'n': int(len(idx)), 'Istar': point}
        for lab, G in (('parcel', dai.groups_parcel(df, idx)), ('block_10km', dai.groups_block(df, idx, xy))):
            D = dai.draws(y, P, G)
            r[lab] = {'draws': D, 'Istar_ci': {n: [float(np.quantile(D[n], .025)), float(np.quantile(D[n], .975))] for n in P}}
        res[(fam, comp)] = r
        print(fam, comp, {n: round(v, 3) for n, v in point.items()}, flush=True)

    # (a) OE13 vs AlphaEarth and Sentinel-2, comparison B, Holm over 12 (per width)
    pairs = {}
    for wname in WID:
        for lab in ('parcel', 'block_10km'):
            tests = []
            for f in mc.OPTIONS:
                r = res[(f, 'B')]; D = r[lab]['draws']
                for ref in ('AlphaEarth', 'Sentinel-2'):
                    tests.append((f'{f} | {ref}', D[wname] - D[ref], r['Istar'][wname] - r['Istar'][ref]))
            pairs[f'{wname} | {lab}'] = holm_rows(tests)
    calib = {n: {c: res[(c, 'A')]['Istar'][n] for c in mc.CONTROLS} for n in ['AlphaEarth', 'Sentinel-2', 'OE13', 'OE13-128', 'N', 'N+OE13', 'N+OE13-128']}
    passes = {n: all(abs(v) <= 0.02 for v in calib[n].values()) for n in calib}
    inv = {f: {n: abs(res[(f, 'A')]['Istar'][n] - res[(f, 'B')]['Istar'][n]) for n in calib} for f in mc.OPTIONS}

    # (b) dAI(OE13), Holm over four embeddings within each family
    delta = {}
    for wname in WID:
        for f in mc.OPTIONS:
            r = res[(f, 'B')]
            for lab in ('parcel', 'block_10km'):
                D = r[lab]['draws']
                tests = [(e, D[f'N+{e}'] - D['N'], r['Istar'][f'N+{e}'] - r['Istar']['N']) for e in dai.EMB]
                tests.append(('OE13', D[f'N+{wname}'] - D['N'], r['Istar'][f'N+{wname}'] - r['Istar']['N']))
                delta[(wname, f, lab)] = holm_rows(tests)
    read = {}
    for wname in WID:
        for f in mc.OPTIONS:
            d = delta[(wname, f, 'parcel')]['OE13']
            above = d['ci_holm'][0] > 0
            read[f'{wname} | {f}'] = dict(ci_above_zero=bool(above), calibrated=passes[f'N+{wname}'], invariance=inv[f][f'N+{wname}'],
                                          adds=bool(above and passes[f'N+{wname}'] and inv[f][f'N+{wname}'] < 0.03))
    # do the published three change with a fourth embedding in the Holm family? (their reading also needs calibration, which none passes)
    pub = json.load(open(os.path.join(RES, 'w3_x_delta_ai.json')))
    holm_change = {}
    for f in mc.OPTIONS:
        for e in dai.EMB:
            was = pub['results'][f'{f} | B']['parcel']['dAI'][e]['ci_holm'][0] > 0
            now = delta[('OE13', f, 'parcel')][e]['ci_holm'][0] > 0
            if was != now:
                holm_change[f'{f} | {e}'] = dict(interval_above_zero_published=bool(was), with_four=bool(now))

    # (d) descriptive comparison with addendum 3's own OlmoEarth run
    desc = None
    if a.e3b_emb:
        fs = sorted(glob.glob(os.path.join(a.e3b_emb, 's2020_b*.parquet')))
        o3 = pd.concat([pd.read_parquet(x) for x in fs]); o3 = o3[~o3.index.duplicated()].dropna()
        o13 = pd.read_parquet(os.path.join(OE, 'oe13_all_2019.parquet'), columns=['parcref'] + [f'O{k:03d}' for k in range(64)]).set_index('parcref').dropna()
        common = o3.index.intersection(o13.index)
        p3 = PCA(3, random_state=0).fit_transform(o3.loc[common].values.astype('float64'))
        p13 = PCA(3, random_state=0).fit_transform(o13.loc[common].values.astype('float64'))
        cc = np.corrcoef(np.hstack([p3, p13]).T)[:3, 3:]
        desc = dict(fields=int(len(common)), abs_corr_pc_matrix=np.abs(cc).round(3).tolist(),
                    best_abs_corr_for_OE_pc1=float(np.abs(cc[0]).max()), best_abs_corr_for_OE13_pc1=float(np.abs(cc[:, 0]).max()))
        print('descriptive', desc, flush=True)

    strip = {f'{k[0]} | {k[1]}': {kk: vv for kk, vv in v.items() if kk not in ('parcel', 'block_10km')} |
             {lab: {'Istar_ci': v[lab]['Istar_ci']} for lab in ('parcel', 'block_10km')} for k, v in res.items()}
    out = dict(coverage=cover, sample_parcels=len(keep), results=strip, calibration=calib, calibration_pass=passes, invariance=inv,
               pairs=pairs, delta={f'{k[0]} | {k[1]} | {k[2]}': v for k, v in delta.items()}, reading=read,
               holm_change_for_published=holm_change, descriptive_vs_addendum3=desc,
               licence='OlmoEarth v1.3 Embeddings, Ai2; OlmoEarth Artifact License (no military or extractive uses)')
    json.dump(out, open(os.path.join(RES, 'w3_x_oe13.json'), 'w'), indent=1, default=float)
    report(out)


def report(o):
    s = lambda v: f'{v:+.3f}'
    R, C, Pp = o['results'], o['calibration'], o['calibration_pass']
    L = ['# Addendum 5 · OlmoEarth v1.3 precomputed embeddings (OE13) for land management', '',
         'Plan fixed in the record of [w3_x_addendum5_products_protocol.md](w3_x_addendum5_products_protocol.md) on 5 December 2026, before any OE13 statistic. '
         'Frame of the four-model comparison and the registered ΔAI run: pre = mean 2018–2019, I₀ 2020, post 2025, leave-one-region-out, '
         '1,000 paired resamples of parcels within held-out regions (seed 29), 10 km blocks beside. OE13 = first 64 dimensions; 128 as sensitivity.', '',
         f"Sample parcels {o['sample_parcels']:,}; with a complete OE13 vector (64-d): pre {o['coverage']['OE13']['pre']:,}, 2020 {o['coverage']['OE13']['y2020']:,}, 2025 {o['coverage']['OE13']['post']:,}.", '',
         '## (a) I* by family (comparison B for options, never-treated for controls)', '',
         '| Family | AlphaEarth | Sentinel-2 | OE13 (64) | OE13 95% interval | 10 km interval | OE13 (128) |', '|---|---|---|---|---|---|---|']
    for f in mc.OPTIONS + mc.CONTROLS:
        r = R[f"{f} | {'A' if f in mc.CONTROLS else 'B'}"]
        L.append(f"| {f} | {s(r['Istar']['AlphaEarth'])} | {s(r['Istar']['Sentinel-2'])} | {s(r['Istar']['OE13'])} | "
                 f"{s(r['parcel']['Istar_ci']['OE13'][0])} to {s(r['parcel']['Istar_ci']['OE13'][1])} | "
                 f"{s(r['block_10km']['Istar_ci']['OE13'][0])} to {s(r['block_10km']['Istar_ci']['OE13'][1])} | {s(r['Istar']['OE13-128'])} |")
    L += ['', '**Calibration** (controls within ±0.02): ' + '; '.join(f"{n} {s(C[n]['Buffer strips (control)'])}, {s(C[n]['Management only (control)'])} → {'passes' if Pp[n] else 'fails'}"
                                                         for n in ['AlphaEarth', 'Sentinel-2', 'OE13', 'OE13-128']) + '.', '',
          '**Invariance** |I*(A) − I*(B)|, OE13 (64): ' + '; '.join(f"{f} {o['invariance'][f]['OE13']:.3f}" for f in mc.OPTIONS) + '.', '',
          '### OE13 (64) against AlphaEarth and Sentinel-2, comparison B (Holm over 12)', '',
          '| Family | vs | difference | p (Holm) | Holm interval | 10 km p (Holm) |', '|---|---|---|---|---|---|']
    for f in mc.OPTIONS:
        for ref in ('AlphaEarth', 'Sentinel-2'):
            k = f'{f} | {ref}'; p, b = o['pairs']['OE13 | parcel'][k], o['pairs']['OE13 | block_10km'][k]
            L.append(f"| {f} | {ref} | {s(p['est'])} | {p['p_holm']:.3f} | {s(p['ci_holm'][0])} to {s(p['ci_holm'][1])} | {b['p_holm']:.3f} |")
    L += ['', '## (b) ΔAI(OE13): what OE13 adds to the no-AI products N (Sentinel-2 + NDTI + Sentinel-1)', '',
          f"N + OE13 controls: {s(C['N+OE13']['Buffer strips (control)'])}, {s(C['N+OE13']['Management only (control)'])} → {'passes' if Pp['N+OE13'] else 'fails'} calibration "
          f"(N alone {s(C['N']['Buffer strips (control)'])}, {s(C['N']['Management only (control)'])}). 128-d: {s(C['N+OE13-128']['Buffer strips (control)'])}, "
          f"{s(C['N+OE13-128']['Management only (control)'])} → {'passes' if Pp['N+OE13-128'] else 'fails'}.", '',
          '| Family | I*(N) | ΔAI(OE13) | Holm interval (4 embeddings) | 10 km Holm interval | invariance | Reading | 128-d ΔAI |', '|---|---|---|---|---|---|---|---|']
    for f in mc.OPTIONS:
        d, db, d128 = o['delta'][f'OE13 | {f} | parcel']['OE13'], o['delta'][f'OE13 | {f} | block_10km']['OE13'], o['delta'][f'OE13-128 | {f} | parcel']['OE13']
        rd = o['reading'][f'OE13 | {f}']
        v = '**adds to the indices**' if rd['adds'] else ('adds nothing shown' if not rd['ci_above_zero'] else
            'interval above zero, but ' + ('fails calibration' if not rd['calibrated'] else 'fails invariance'))
        L.append(f"| {f} | {s(R[f + ' | B']['Istar']['N'])} | {s(d['est'])} | {s(d['ci_holm'][0])} to {s(d['ci_holm'][1])} | "
                 f"{s(db['ci_holm'][0])} to {s(db['ci_holm'][1])} | {rd['invariance']:.3f} | {v} | {s(d128['est'])} |")
    hc = o['holm_change_for_published']
    L += ['', 'Published ΔAI readings for AlphaEarth, TESSERA and Presto stand. With OE13 as a fourth embedding in the Holm family, '
          + ('no interval of theirs changes side of zero.' if not hc else 'these intervals change side of zero: ' + '; '.join(hc) + ' (none of these products passes calibration, so no reading changes).')]
    if o['descriptive_vs_addendum3']:
        dd = o['descriptive_vs_addendum3']
        L += ['', '## (d) Descriptive: OE13 against addendum 3\'s own OlmoEarth run', '',
              f"E3b subsample, {dd['fields']:,} fields, OE13 calendar 2019 against OlmoEarth-v1-Base farm season 2019/20 (16 × 16, patch 4). "
              f"Largest |correlation| with addendum 3's first component {dd['best_abs_corr_for_OE_pc1']:.2f}; with OE13's first component {dd['best_abs_corr_for_OE13_pc1']:.2f}. "
              'Different model version, inputs and year definition; descriptive only.']
    L += ['', 'OlmoEarth v1.3 Embeddings by Ai2 (Source Cooperative), used under the OlmoEarth Artifact License (no military or extractive uses).']
    open(os.path.join(RES, 'w3_x_oe13.md'), 'w').write('\n'.join(L) + '\n')
    print('\n'.join(L))


if __name__ == '__main__':
    main()
