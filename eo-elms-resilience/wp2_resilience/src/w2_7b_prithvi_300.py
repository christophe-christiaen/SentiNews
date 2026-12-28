"""W2-7 amendment b: drought-legacy ladder and gate for Prithvi-EO-2.0 on the first 300 tiles
(w2_7b_prithvi_300_tile_amendment.md, registered 27 December 2026 before any Prithvi index).

Estimators are the registered W2-5 / W2-5b functions, imported unchanged; only the parcel subset and the embedding source
differ. AlphaEarth, L0 and the noise twins are recomputed on the same parcels.

Usage   .venv/bin/python wp2_resilience/src/w2_7b_prithvi_300.py [--synthetic {null,construction,stress}]
Synthetic: Prithvi embeddings replaced by simulated ones (no Prithvi file is opened); nothing is written.
"""
import json, os, sys
import numpy as np, pandas as pd, pyproj

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import parcel_resilience as pr
import w2_5_legacy_ladder as lad
import w2_5b_l1_validity as v

RES, B, T, N_TILES = lad.RES, lad.B, 6720, 300
EMB = os.path.join(pr.D, 'embeddings', 'prithvi')
SYN = sys.argv[sys.argv.index('--synthetic') + 1] if '--synthetic' in sys.argv else None
one = lambda c: np.ones(len(c))


def frame():
    p = lad.panel()
    xy = pd.read_parquet(os.path.join(RES, 'parcel_resilience.parquet'), columns=['parcref', 'x', 'y'])
    ux, uy = pyproj.Transformer.from_crs('EPSG:27700', 'EPSG:32630', always_xy=True).transform(xy.x.values, xy.y.values)
    xy['tx'], xy['ty'] = np.floor(ux / T).astype(int), np.floor(uy / T).astype(int)
    tiles = sorted(set(zip(xy.tx, xy.ty))); assert len(tiles) == 2879
    order = [tiles[i] for i in np.random.default_rng(7).permutation(2879)][:N_TILES]
    xy['tile'] = xy.tx.astype(str) + '_' + xy.ty.astype(str)
    names = [f'{a}_{b}' for a, b in order]
    xy = xy[xy.tile.isin(names)]
    p = p.merge(xy[['parcref', 'tile']], on='parcref').sort_values(['parcref', 'year']).reset_index(drop=True)
    assert p.parcref.nunique() == 40992 and p.cell_id_data.nunique() == 599, 'frame differs from the registered counts'
    if SYN:                                                            # code test only: 10,000 parcels
        p = p[p.parcref.isin(p.parcref.drop_duplicates().sample(10000, random_state=1))].reset_index(drop=True)
    return p, names


def prithvi(p, names):
    """[rows, 1024] float32 aligned to p, plus token id and the no-clear flag."""
    n = len(p)
    if SYN:
        rng = np.random.default_rng(1); X = rng.normal(size=(n, 1024)).astype('float32')
        yr = rng.normal(size=(9, 1024)).astype('float32') * 3
        if SYN in ('construction', 'stress'):
            X += yr[p.year.values - 2017]                              # season-wide shifts, no field-level stress
        if SYN == 'stress':
            X -= (np.nan_to_num(p.L0.values)[:, None] * rng.normal(size=1024)[None] * 3).astype('float32')
        tok = pd.factorize(p.parcref)[0] // 2
        return X, tok.astype(str), np.zeros(n, bool)
    parts = []
    for y in lad.YEARS:
        for t in names:
            parts.append(pd.read_parquet(os.path.join(EMB, 'a', str(y), t + '.parquet')).assign(year=y, tile=t))   # a missing file stops the run
    e = pd.concat(parts, ignore_index=True)
    assert not e.duplicated(['parcref', 'year']).any()
    cols = [c for c in e.columns if c[0] == 'p' and c[1:].isdigit()]; assert len(cols) == 1024
    ix = pd.MultiIndex.from_frame(e[['parcref', 'year']]).get_indexer(pd.MultiIndex.from_frame(p[['parcref', 'year']]))
    assert (ix >= 0).all(), 'parcel-seasons without an embedding'
    X = e[cols].to_numpy('float32')[ix]
    return X, (e.tile + ':' + e.token.astype(str)).values[ix], e.no_clear.values[ix]


def projections(X, p, nm, late, extra=False, bs=64):
    """The registered construction for several axes in one pass, by blocks of columns (float64; the anomaly, the
    leave-one-region-out axis and the projection are all sums over columns, so blocks change nothing).
    Returns raw projections: 'all' (axis from all seasons), 'late' (axis from 2021-2025) and, with extra, 'perm'
    (permuted shocks) and random directions 100-119."""
    f = pd.factorize(p.parcref)[0]; assert (np.diff(f) >= 0).all()    # rows sorted by parcel
    ok = np.isfinite(X).all(1); fit = np.flatnonzero(nm & ok); g = f[fit]
    st = np.flatnonzero(np.r_[True, g[1:] != g[:-1]]); cnt = np.diff(np.r_[st, len(g)])
    ok = ok & np.isin(f, g[st])                                       # needs a normal
    reg = pd.factorize(p.region)[0]; R = reg.max() + 1; has = ok & (reg >= 0)
    reg = np.where(reg < 0, R, reg); R += 1                           # no region: helps fit every axis, gets no index (as registered)
    sh = p.shock.values.astype(bool); specs = {'all': (sh, np.ones(len(p), bool)), 'late': (sh, late)}
    if extra:
        specs['perm'] = (v.permuted_shock(p), np.ones(len(p), bool))
    ind = {}
    for k, (s, rows) in specs.items():                                # row weights of shocked and other rows, by region
        for c, m in (('s', ok & rows & s), ('n', ok & rows & ~s)):
            M = np.zeros((R, len(p))); M[reg[m], np.flatnonzero(m)] = 1.0; ind[k, c] = (M, M.sum(1))
    V = np.stack([np.random.default_rng(s).normal(size=X.shape[1]) for s in range(100, 120)], 1) if extra else None
    P = {k: np.zeros(len(p)) for k in specs}; Q = np.zeros((len(p), 20)) if extra else None
    for c0 in range(0, X.shape[1], bs):
        x = X[:, c0:c0 + bs].astype('float64'); mu = np.full((f[-1] + 1, x.shape[1]), np.nan)
        mu[g[st]] = np.add.reduceat(x[fit], st, axis=0) / cnt[:, None]
        A = np.where(ok[:, None], x - mu[f], 0.0)
        for k in specs:
            (Ms, ns), (Mn, nn) = ind[k, 's'], ind[k, 'n']; a, b = Ms @ A, Mn @ A
            ax = (a.sum(0) - a) / (ns.sum() - ns)[:, None] - (b.sum(0) - b) / (nn.sum() - nn)[:, None]   # leave the region out
            P[k] -= np.einsum('ij,ij->i', A, ax[reg])
        if extra:
            Q -= A @ V[c0:c0 + bs]
    out = {k: np.where(has, z, np.nan) for k, z in P.items()}
    if extra:
        out['random'] = [np.where(ok, Q[:, j], np.nan) for j in range(20)]
    return out


def ci(x):
    return [float(np.percentile(x, 2.5)), float(np.percentile(x, 97.5))]


def stats(p, S, cells, W, shuffle=True):
    q = p[['parcref', 'year', 'cell_id_data']].assign(S=S)
    M, _, _ = lad.per_cell_sums(q, 'S'); M = M.reindex(cells, fill_value=0.0)
    f = lambda M, w: (M.xy.values @ w) / (M.xx.values @ w); h = lambda w: (M.zy.values @ w) / (M.zx.values @ w)
    o = one(cells); r = dict(pooled=float(f(M, o)), ah=float(h(o)), coverage=float(np.isfinite(S).mean()), identity=lad.icc(q, 'S'))
    r['artefact'] = r['pooled'] - r['ah']; d = dict(pooled=f(M, W), ah=h(W)); d['artefact'] = d['pooled'] - d['ah']
    if shuffle:
        Ms, _, _ = lad.per_cell_sums(q, 'S', np.random.default_rng(20261012)); Ms = Ms.reindex(cells, fill_value=0.0)
        r['shuffled'] = float(f(Ms, o)); d['shuffled'] = f(Ms, W)
    r['ci'] = {k: ci(x) for k, x in d.items()}
    return r, d


def v2(p, S, cells, W):
    late = p.year.isin(v.LATE).values
    q = p.loc[late, ['cell_id_data', 'region', 'shock', 'parcref']].assign(L=S[late]).dropna(subset=['L', 'cell_id_data'])
    s = q.shock.astype(bool)
    t = pd.DataFrame(dict(c=q.cell_id_data, ys=q.L * s, ns=s * 1.0, yn=q.L * ~s, nn=(~s) * 1.0)).groupby('c').sum().reindex(cells, fill_value=0.0)
    d = lambda w: (t.ys.values @ w) / (t.ns.values @ w) - (t.yn.values @ w) / (t.nn.values @ w)
    reg = {g: dict(parcels=int(p.loc[p.region == g, 'parcref'].nunique()), diff=float(x.L[s[x.index]].mean() - x.L[~s[x.index]].mean()))
           for g, x in q.groupby('region')}
    big = [r['diff'] for r in reg.values() if r['parcels'] >= 1000 and np.isfinite(r['diff'])]; neg = sum(b < 0 for b in big)
    e, c = float(d(one(cells))), ci(d(W))
    return dict(diff=e, ci=c, negative=neg, counted=len(big), passes=bool(e < 0 and c[1] < 0 and neg >= 2 * len(big) / 3), by_region=reg)


def v1(p, S, cells, W):
    r, c, _ = v.demeaned_corr(p, S, p.L0.values, cells, W)
    return dict(corr=r, ci=c, passes=bool(r >= 0.10 and c[0] > 0))


def main():
    p, names = frame()
    cells = np.sort(p.cell_id_data.dropna().unique())
    W = np.random.default_rng(52).multinomial(len(cells), np.full(len(cells), 1 / len(cells)), size=B).T
    nm, late, allr = p.year.isin(lad.NORMAL).values, p.year.isin(v.LATE).values, np.ones(len(p), bool)
    shock = p.shock.values.astype(bool)
    z_ = lambda q: v.zscore(q, p, nm)
    mean2 = lambda a, b: (a + b) / 2
    S = {'L0': p.L0.values}
    _, AE, _ = v.anomalies(p); S['AE'], S['AEs'] = z_(v.loro(AE, p, shock, allr)), z_(v.loro(AE, p, shock, late)); del AE
    S['AE~'], _ = lad.l1_index(p, noise=True)
    N = projections(np.random.default_rng(0).normal(size=(len(p), 1024)).astype('float32'), p, nm, late)
    S['P~'], S['Ps~'] = z_(N['all']), z_(N['late'])
    X, tok, nc = prithvi(p, names); A = projections(X, p, nm, late, extra=True); del X
    S['P'], S['Ps'] = z_(A['all']), z_(A['late'])
    S['L0+P'], S['L0+P~'] = mean2(S['L0'], S['P']), mean2(S['L0'], S['P~'])
    S['Stack'], S['Stack~'] = mean2(S['AE'], S['P']), mean2(S['AE~'], S['P~'])
    E, D = {}, {}
    for k in S:
        E[k], D[k] = stats(p, S[k], cells, W)
        print(k, {a: round(b, 3) for a, b in E[k].items() if a != 'ci'}, 'artefact', np.round(E[k]['ci']['artefact'], 3), flush=True)

    def r123(k, twin):
        a, s, t = D['L0']['artefact'] - D[k]['artefact'], D[k]['shuffled'] - D['L0']['shuffled'], D[twin]['artefact'] - D[k]['artefact']
        R1 = bool(E[k]['artefact'] <= 0.5 * E['L0']['artefact'] and ci(a)[0] > 0 and ci(t)[0] > 0)
        R2 = bool(abs(E[k]['ah'] - E['L0']['ah']) <= 0.05); R3 = bool(ci(s)[0] > 0)
        vd = 'helps' if (R1 and R2 and not R3) else ('shortcut' if (R3 or (not R1 and E[k]['pooled'] > E['L0']['pooled'])) else 'no gain')
        return dict(R1=R1, R2=R2, R3=R3, verdict=vd, reduction_ci=ci(a), below_twin_ci=ci(t), placebo_excess_ci=ci(s))
    read = {k: r123(k, t) for k, t in [('P', 'P~'), ('Ps', 'Ps~'), ('L0+P', 'L0+P~'), ('Stack', 'Stack~'), ('AE', 'AE~')]}

    # validity
    val = {k: dict(V1=v1(p, S[k], cells, W), V2=v2(p, S[k], cells, W)) for k in ('P', 'Ps')}
    plac = [stats(p, z_(q), cells, W, False)[0]['artefact'] for q in A['random'] + [A['perm']]]
    med = float(np.median(plac)); aP, aS, a0 = E['P']['artefact'], E['Ps']['artefact'], E['L0']['artefact']
    val['P']['V3'] = dict(placebo=plac, median=med, passes=bool(aP < min(plac) and aP <= med - 0.05))
    val['P']['V4'] = dict(artefact=aS, passes=bool(abs(aS - aP) <= 0.05 and aS <= 0.5 * a0))

    # gate
    d1 = D['Ps']['artefact'] - 0.5 * D['L0']['artefact']; c1 = ci(d1); c2 = ci(D['Ps~']['artefact'] - D['Ps']['artefact'])
    G1 = 'pass' if c1[1] < 0 else ('fail' if c1[0] > 0 else 'inconclusive')
    G = dict(G1=G1, G2='pass' if c2[0] > 0 else 'fail', G3='pass' if val['Ps']['V1']['passes'] and val['Ps']['V2']['passes'] else 'fail',
             G4='pass' if read['Ps']['R2'] and not read['Ps']['R3'] else 'fail')
    gate = 'FAIL' if 'fail' in G.values() else ('INCONCLUSIVE' if G1 == 'inconclusive' else 'PASS')
    dae = D['Ps']['artefact'] - D['AEs']['artefact']
    vs = dict(est=aS - E['AEs']['artefact'], ci=ci(dae))

    # S1: one parcel per token
    one_p = p.assign(tok=tok).drop_duplicates('parcref')[['parcref', 'tok']].sample(frac=1, random_state=53).drop_duplicates('tok').parcref
    m = p.parcref.isin(one_p).values; q = p[m].reset_index(drop=True); s1 = dict(parcels=int(len(one_p)))
    for k in ('L0', 'P', 'Ps'):
        s1[k] = {a: b for a, b in stats(q, S[k][m], cells, W)[0].items()}
    s4 = pd.Series(nc).groupby(p.year.values).mean().round(4).to_dict()
    out = dict(n=dict(parcels=int(p.parcref.nunique()), cells=len(cells), tiles=N_TILES), estimates=E, readings=read, validity=val,
               gate=dict(result=gate, conditions=G, D=dict(est=aS - 0.5 * a0, ci=c1), twin_minus=dict(est=E['Ps~']['artefact'] - aS, ci=c2)),
               prithvi_minus_alphaearth_strict=vs, S1=s1, S4_no_clear_share={int(k): float(x) for k, x in s4.items()})
    print('GATE', gate, G, 'D', np.round(c1, 3), 'twin', np.round(c2, 3), 'V', {k: (round(x['V1']['corr'], 3), round(x['V2']['diff'], 3)) for k, x in val.items()}, 'P-AE strict', vs, flush=True)
    if SYN:
        return
    json.dump(out, open(os.path.join(RES, 'w2_7b_prithvi_300.json'), 'w'), indent=1)
    nam = {'L0': 'L0 indices', 'AE': 'L1 AlphaEarth', 'AEs': 'L1 AlphaEarth, strict', 'P': 'L1-P Prithvi', 'Ps': '**L1-Ps Prithvi, strict**', 'L0+P': 'L1+P indices + Prithvi',
           'Stack': 'L2 stack (AlphaEarth + Prithvi)', 'AE~': 'AlphaEarth, noise twin', 'P~': 'Prithvi, noise twin', 'Ps~': 'Prithvi strict, noise twin',
           'L0+P~': 'indices + Prithvi, noise twin', 'Stack~': 'stack, noise twin'}
    g = lambda x: f'{x:+.3f}'; gi = lambda c: f'{c[0]:+.3f} to {c[1]:+.3f}'
    L = ['# W2-7b: Prithvi on the drought-legacy ladder, 300-tile gate', '',
         'Run of [w2_7b_prithvi_300_tile_amendment.md](w2_7b_prithvi_300_tile_amendment.md) (registered 27 December 2026). '
         f"{out['n']['parcels']:,} parcels, {len(cells)} ERA5 cells, 2017–2025; 95% intervals from 200 resamples of cells.", '',
         f'**Gate: {gate}**', '', '| Condition | Estimate (95%) | Result |', '|---|---|---|',
         f"| G1 strict artefact − half of L0's | {g(aS - 0.5 * a0)} ({gi(c1)}) | {G['G1']} |",
         f"| G2 strict noise twin − strict artefact | {g(E['Ps~']['artefact'] - aS)} ({gi(c2)}) | {G['G2']} |",
         f"| G3 V1 correlation with L0 | {g(val['Ps']['V1']['corr'])} ({gi(val['Ps']['V1']['ci'])}) | {G['G3']} (V1 and V2) |",
         f"| G3 V2 shock − non-shock | {g(val['Ps']['V2']['diff'])} ({gi(val['Ps']['V2']['ci'])}), negative in {val['Ps']['V2']['negative']} of {val['Ps']['V2']['counted']} regions | |",
         f"| G4 R2 and not R3 | R2 {read['Ps']['R2']}, R3 {read['Ps']['R3']} | {G['G4']} |", '',
         f"Prithvi − AlphaEarth, strict artefact: {g(vs['est'])} ({gi(vs['ci'])}).", '', '## Rungs', '',
         '| Index | pooled T1 | Anderson–Hsiao T1 | artefact | shuffled placebo | field identity |', '|---|---|---|---|---|---|']
    L += [f"| {nam[k]} | {g(E[k]['pooled'])} | {g(E[k]['ah'])} | {g(E[k]['artefact'])} ({gi(E[k]['ci']['artefact'])}) | {g(E[k]['shuffled'])} | {E[k]['identity']:.2f} |" for k in nam]
    L += ['', '| Rung (registered rules, this sample) | R1 | R2 | R3 | verdict |', '|---|---|---|---|---|']
    L += [f"| {nam[k]} | {r['R1']} | {r['R2']} | {r['R3']} | {r['verdict']} |" for k, r in read.items()]
    P = val['P']
    L += ['', '## Validity of L1-P (registered construction)', '',
          f"- V1 {g(P['V1']['corr'])} ({gi(P['V1']['ci'])}): {P['V1']['passes']}. V2 {g(P['V2']['diff'])} ({gi(P['V2']['ci'])}): {P['V2']['passes']}. "
          f"V3 artefact {g(aP)} against placebo median {g(med)} (range {g(min(plac))} to {g(max(plac))}): {P['V3']['passes']}. V4 {g(aS)}: {P['V4']['passes']}.",
          '', '## Secondary', '', f"- S1, one parcel per token ({s1['parcels']:,} parcels): artefact L0 {g(s1['L0']['artefact'])}, L1-P {g(s1['P']['artefact'])}, L1-Ps {g(s1['Ps']['artefact'])} ({gi(s1['Ps']['ci']['artefact'])}).",
          '- S4, share of parcels with a missing value in some frame, by season: ' + ', '.join(f'{k} {x:.3f}' for k, x in out['S4_no_clear_share'].items()) + '.', '']
    open(os.path.join(RES, 'w2_7b_prithvi_300.md'), 'w').write('\n'.join(L)); print('\n'.join(L))


if __name__ == '__main__':
    main()
