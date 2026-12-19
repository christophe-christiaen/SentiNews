"""W3-C (wp3_elms_effect/results/w3_c_control_signal_protocol.md, registered 19 December 2026 before any statistic):
where does the negative-control signal of the AI products come from?

T1  crop-matched comparison (region x CROME crop 2020 x crop 2025; secondary + crop 2019; secondary: six families)
T2  event study by entry year, AlphaEarth / N (S2 indices + S1) / N + AlphaEarth, base 2017-2018, t = 2019-2025
T3  fake labels on never-treated land, 20 assignments (primary: random half within region; secondary: control crop mix)

Frame, products, I*, loro_pred, bootstrap (seed 29, 1,000 draws of parcels within held-out regions; 10 km blocks
beside) and Holm as the registered addendum-5 runs (w3_x_delta_ai.py, w3_x_oe13.py, w3_x_stack.py), reused unchanged.
No agreement identifier and no name field is read.

Usage   python w3_c_control_signal.py [--parts t1,t2,t3,t1s,t3s] [--cache logs/w3c_ctrl_cache]
Output  wp3_elms_effect/results/w3_c_control_signal.md, .json (aggregates only)
"""
import argparse, glob, json, os, pickle, time
import numpy as np, pandas as pd
from sklearn.metrics import roc_auc_score
import option_detection as od
import w3_4_metric as m
import w3_4_model_comparison as mc
import w3_x_delta_ai as dai
from w3_x_oe13 import oe13

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
RES = mc.RES
B = 1000
PRODS = ['N', 'N+AlphaEarth', 'N+TESSERA', 'N+Presto', 'N+OE13', 'STACK', 'N+STACK']
CTRL = mc.CONTROLS
NA = 20                                          # T3 assignments (seeds 1-20)
T2_PRODS = ['N', 'AlphaEarth', 'N+AlphaEarth']
T2_YEARS = list(range(2019, 2026))


def log(*a):
    print(time.strftime('%m-%d %H:%M:%S'), *a, flush=True)


# ---------- data ----------
def crops(years):
    return {y: pd.read_parquet(os.path.join(od.D, 'parcels', 'crome', f'parcel_crop_{y}.parquet'), columns=['parcref', 'lucode'])
            .drop_duplicates('parcref').set_index('parcref').lucode for y in years}


def ndti_parcels():
    out = None
    for y in (2018, 2019, 2020, 2025):
        p = set()
        for f in glob.glob(os.path.join(dai.NDTI, f'ndti_*_{y}.csv')):
            p |= set(pd.read_csv(f, usecols=['parcref']).parcref)
        out = p if out is None else out & p
    return out


def blocks(keep):
    """Feature blocks per period exactly as the registered runs (N with NDTI; STACK = AE + TESSERA + Presto + OE13 64)."""
    E = mc.features(keep)
    N, _ = dai.features(keep, True)
    O = {'pre': oe13([2018, 2019], keep, 64), 'y2020': oe13([2020], keep, 64), 'post': oe13([2025], keep, 64)}
    return {k: {'N': N[k], 'AlphaEarth': E['AlphaEarth'][k], 'TESSERA': E['TESSERA'][k], 'Presto': E['Presto'][k], 'OE13': O[k]}
            for k in ('pre', 'y2020', 'post')}


def matrix(F, name, k, ids):
    g = lambda b: F[k][b].reindex(ids).values
    if name == 'N':
        return g('N')
    if name.startswith('N+') and name != 'N+STACK':
        return np.hstack([g('N'), g(name[2:])])
    st = np.hstack([g('AlphaEarth'), g('TESSERA'), g('Presto'), g('OE13')])
    return st if name == 'STACK' else np.hstack([g('N'), st])


def preds(df, F, cache, key, prods=PRODS):
    f = os.path.join(cache, f'{key}.pkl')
    if os.path.exists(f):
        return pickle.load(open(f, 'rb'))
    P = {}
    for n in prods:
        X = {k: matrix(F, n, k, df.parcref) for k in ('pre', 'y2020', 'post')}
        sets = {'pre': X['pre'], 'pre+post': np.hstack([X['pre'], X['post']]), 'pre+2020': np.hstack([X['pre'], X['y2020']])}
        P[n] = {k: m.loro_pred(df, v) for k, v in sets.items()}
    pickle.dump(P, open(f, 'wb'))
    return P


# ---------- statistics ----------
def holm(D, names, alpha=0.05):
    """Two-sided bootstrap p for 'value = 0', Holm step-down; interval at the Holm level (as dai.assess)."""
    ps = [float(min(1.0, 2 * min((D[n] <= 0).mean(), (D[n] >= 0).mean()))) for n in names]
    order = np.argsort(ps); M = len(names); adj = np.empty(M); run = 0.0; out = {}
    for rank, i in enumerate(order):
        run = max(run, (M - rank) * ps[i]); adj[i] = min(1.0, run)
    for rank, i in enumerate(order):
        a = alpha / (M - rank); d = D[names[i]]
        out[names[i]] = dict(p=ps[i], p_holm=float(adj[i]), ci_holm=[float(np.quantile(d, a / 2)), float(np.quantile(d, 1 - a / 2))])
    return out


def assess(df, P, xy, keep_draws=False):
    y = df.y.values
    ok = np.all([np.isfinite(v) for mp in P.values() for v in mp.values()], axis=0); idx = np.where(ok)[0]
    point = {n: dai.istar(y, P[n], idx) for n in P}
    out = {'n': int(len(idx)), 'Istar': point}
    for lab, G in (('parcel', dai.groups_parcel(df, idx)), ('block_10km', dai.groups_block(df, idx, xy))):
        D = dai.draws(y, P, G)
        out[lab] = {'ci95': {n: [float(np.quantile(D[n], .025)), float(np.quantile(D[n], .975))] for n in P},
                    'holm': holm(D, list(P))}
        if keep_draws:
            out[lab]['draws'] = D
    return out


def strat_match(pos, pool, cr, years, seed=2):
    """Exact matching on region x crop(years): per stratum min(n pos, n pool) from each side, without replacement."""
    def key(d):
        d = d[['parcref', 'region']].copy()
        for y in years:
            d[f'c{y}'] = d.parcref.map(cr[y])
        return d.dropna()
    cols = ['region'] + [f'c{y}' for y in years]
    a, b = key(pos), key(pool)
    ga, gb = a.groupby(cols), b.groupby(cols)
    sb = dict(list(gb))
    P, Q = [], []
    for s, g in ga:
        h = sb.get(s)
        if h is None:
            continue
        n = min(len(g), len(h))
        P.append(g.sample(n, random_state=seed)); Q.append(h.sample(n, random_state=seed))
    P, Q = pd.concat(P), pd.concat(Q)
    df = pd.concat([P.assign(y=1), Q.assign(y=0)])[['parcref', 'region', 'y']].reset_index(drop=True)
    return df, len(P) / len(pos)


# ---------- T1 ----------
def t1(S, F, cr, pool_never, pool_mgmt, xy, cache, secondary):
    out = {}
    plan = [(c, (2020, 2025), 'primary') for c in CTRL]
    if secondary:
        plan += [(c, (2019, 2020, 2025), 'with_2019') for c in CTRL]
        plan += [(f, (2020, 2025), 'family') for f in mc.OPTIONS]
    for fam, years, lab in plan:
        base = S[(fam, 'A' if fam in CTRL else 'B')]
        pos = base[base.y == 1]
        pool = pool_never if fam in CTRL else pool_mgmt[~pool_mgmt.parcref.isin(pos.parcref)]
        df, kept = strat_match(pos, pool, cr, years)
        P = preds(df, F, cache, f't1_{lab}_{fam}'.replace(' ', '_'))
        r = assess(df, P, xy, keep_draws=(lab == 'family'))
        r['kept_share'] = kept
        if lab == 'family':                       # dAI = I*(N + E) - I*(N), Holm across the five additions
            for g in ('parcel', 'block_10km'):
                D = r[g].pop('draws')
                adds = [n for n in PRODS if n.startswith('N+')]
                r[g]['dAI'] = holm({n: D[n] - D['N'] for n in adds}, adds)
        out[f'{lab} | {fam}'] = r
        log('T1', lab, fam, 'kept', round(kept, 3), {n: round(v, 3) for n, v in r['Istar'].items()})
    return out


# ---------- T2 ----------
def t2(agr, never, cache, xy):
    keep = set(agr.parcref) | set(never.parcref)
    yrs = [2017, 2018] + T2_YEARS
    S2 = {y: m.s2_years([y], keep) for y in yrs}
    S1 = {y: dai.s1_seasons([y], keep) for y in yrs}
    AE = {y: od.emb_year([y], keep) for y in yrs}
    avg = lambda d: pd.concat([d[2017], d[2018]]).groupby(level=0).mean()
    base = {'S2': avg(S2), 'S1': avg(S1), 'AE': avg(AE)}
    def X(name, src, ids):
        n = np.hstack([src['S2'].reindex(ids).values, src['S1'].reindex(ids).values])
        a = src['AE'].reindex(ids).values
        return n if name == 'N' else a if name == 'AlphaEarth' else np.hstack([n, a])
    res, Gd = {}, {}
    for c in CTRL:
        cs = set(od.FAMILIES[c])
        ctl = agr[agr.codes.map(lambda z: len(z & cs) > 0)]          # control definition as the registered calibration
        for coh in sorted(ctl.entry_year.unique()):
            df = od.sample(ctl[ctl.entry_year == coh], never).reset_index(drop=True)
            f = os.path.join(cache, f't2_{c}_{coh}.pkl'.replace(' ', '_'))
            if os.path.exists(f):
                P = pickle.load(open(f, 'rb'))
            else:
                P = {}
                for n in T2_PRODS:
                    xb = X(n, base, df.parcref)
                    P[n] = {'base': m.loro_pred(df, xb)}
                    for t in T2_YEARS:
                        P[n][t] = m.loro_pred(df, np.hstack([xb, X(n, {'S2': S2[t], 'S1': S1[t], 'AE': AE[t]}, df.parcref)]))
                pickle.dump(P, open(f, 'wb'))
            y = df.y.values
            ok = np.all([np.isfinite(v) for mp in P.values() for v in mp.values()], axis=0); idx = np.where(ok)[0]
            def G(ix):
                return {n: {t: roc_auc_score(y[ix], P[n][t][ix]) - roc_auc_score(y[ix], P[n]['base'][ix]) for t in T2_YEARS} for n in T2_PRODS}
            groups = dai.groups_parcel(df, idx); rng = np.random.default_rng(29); draws = []
            for _ in range(B):
                ix = np.concatenate([np.concatenate([g[i] for i in rng.integers(0, len(g), len(g))]) for g in groups])
                draws.append(G(ix))
            n_pos = int(y[idx].sum())
            res[f'{c} | {coh}'] = {'n_control': n_pos, 'n': int(len(idx)), 'G': G(idx)}
            Gd[(c, coh)] = (n_pos, G(idx), draws)
            log('T2', c, coh, n_pos, {n: {t: round(v, 3) for t, v in res[f'{c} | {coh}']['G'][n].items()} for n in T2_PRODS})
    summ = {}
    for c in CTRL:
        cohorts = [(coh, *Gd[(cc, coh)]) for (cc, coh) in Gd if cc == c]
        def Gk(sel):                                   # sel(i) -> G dict of cohort i (point or draw)
            out = {}
            for n in T2_PRODS:
                acc = {}
                for i, (coh, w, _, _) in enumerate(cohorts):
                    for t, v in sel(i)[n].items():
                        acc.setdefault(t - coh, []).append((w, v))
                out[n] = {k: sum(w * v for w, v in L) / sum(w for w, _ in L) for k, L in acc.items()}
            return out
        def stats(g):
            r = {}
            for n in T2_PRODS:
                ks = g[n]; post = [v for k, v in ks.items() if k >= 0]; pre = [ks[k] for k in (-3, -2) if k in ks]
                kk = sorted(k for k in ks if k <= -1)
                r[n] = dict(J=float(np.mean(post) - np.mean(pre)) if post and pre else np.nan,
                            slope=float(np.polyfit(kk, [ks[k] for k in kk], 1)[0]) if len(kk) >= 2 else np.nan)
            return r
        pt = Gk(lambda i: cohorts[i][2]); st = stats(pt)
        dr = [stats(Gk(lambda i, b=b: cohorts[i][3][b])) for b in range(B)]
        DJ = {n: np.array([d[n]['J'] for d in dr]) for n in T2_PRODS}
        DS = {n: np.array([d[n]['slope'] for d in dr]) for n in T2_PRODS}
        summ[c] = {'G_k': {n: {int(k): float(v) for k, v in sorted(pt[n].items())} for n in T2_PRODS},
                   'J': {n: st[n]['J'] for n in T2_PRODS}, 'slope': {n: st[n]['slope'] for n in T2_PRODS},
                   'J_holm': holm(DJ, T2_PRODS), 'slope_holm': holm(DS, T2_PRODS)}
        for n in T2_PRODS:
            jh, sh = summ[c]['J_holm'][n]['ci_holm'], summ[c]['slope_holm'][n]['ci_holm']
            summ[c].setdefault('reading', {})[n] = dict(C_supported=bool(jh[0] > 0 and sh[0] <= 0 <= sh[1]),
                                                        pre_trajectory=bool(sh[0] > 0))
    return {'cohorts': res, 'summary': summ}


# ---------- T3 ----------
def t3(pool, F, cr, S, xy, cache, secondary):
    out = {}
    plan = [('primary', None)] + ([(f'mix {c}', c) for c in CTRL] if secondary else [])
    pool = pool.reset_index(drop=True)
    for lab, c in plan:
        if c is not None:
            ref = S[(c, 'A')]; ref = ref[ref.y == 1][['parcref', 'region']].copy()
            for y in (2020, 2025):
                ref[f'c{y}'] = ref.parcref.map(cr[y])
            share = ref.dropna().groupby(['region', 'c2020', 'c2025']).size() / len(ref.dropna())
            pk = pool.assign(c2020=pool.parcref.map(cr[2020]), c2025=pool.parcref.map(cr[2025]))
        allD, pts = [], []
        for s in range(1, NA + 1):
            rng = np.random.default_rng(s)
            if c is None:                               # random half within region
                y = np.zeros(len(pool), int)
                for r, g in pool.groupby('region').groups.items():
                    g = np.array(list(g)); y[rng.choice(g, len(g) // 2, replace=False)] = 1
            else:                                       # half the pool, drawn to the control's region x crop mix
                y = np.zeros(len(pool), int); n = len(pool) // 2
                for (r, a, b), sh in share.items():
                    g = pk.index[(pk.region == r) & (pk.c2020 == a) & (pk.c2025 == b)].values
                    k = min(len(g), int(round(sh * n)))
                    if k:
                        y[rng.choice(g, k, replace=False)] = 1
            df = pool[['parcref', 'region']].assign(y=y)
            P = preds(df, F, cache, f't3_{lab}_{s}'.replace(' ', '_'))
            yy = df.y.values
            ok = np.all([np.isfinite(v) for mp in P.values() for v in mp.values()], axis=0); idx = np.where(ok)[0]
            pts.append({n: dai.istar(yy, P[n], idx) for n in P})
            allD.append(dai.draws(yy, P, dai.groups_parcel(df, idx)))
            log('T3', lab, s, int(yy.sum()), {n: round(v, 3) for n, v in pts[-1].items()})
        mean = {n: float(np.mean([p[n] for p in pts])) for n in PRODS}
        L = min(len(d[PRODS[0]]) for d in allD)
        D = {n: np.mean([d[n][:L] for d in allD], axis=0) for n in PRODS}
        h = holm(D, PRODS)
        out[lab] = {'mean_pseudo_Istar': mean, 'per_assignment': pts, 'holm': h,
                    'reading': {n: ('D supported' if mean[n] > 0.02 and h[n]['ci_holm'][0] > 0 else
                                    'within +/-0.02' if abs(mean[n]) <= 0.02 else 'outside +/-0.02, interval includes zero')
                                for n in PRODS}}
    return out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--parts', default='t1,t2,t3,t1s,t3s')
    ap.add_argument('--cache', default=os.path.join(ROOT, 'logs', 'w3c_ctrl_cache')); a = ap.parse_args()
    parts = set(a.parts.split(',')); os.makedirs(a.cache, exist_ok=True)
    jf = os.path.join(RES, 'w3_c_control_signal.json')
    out = json.load(open(jf)) if os.path.exists(jf) else {}
    S, _ = dai.samples()
    agr, never, mgmt = od.load()
    nd = ndti_parcels()
    pool_never = never[never.parcref.isin(nd)][['parcref', 'region']]
    pool_mgmt = mgmt[mgmt.parcref.isin(nd)][['parcref', 'region']]
    xy = pd.read_parquet(os.path.join(od.D, 'parcels', 'parcel_panel.parquet'), columns=['parcref', 'x', 'y']).drop_duplicates('parcref').set_index('parcref')
    cr = crops((2019, 2020, 2025))
    log('pools: never with NDTI', len(pool_never), 'management-only with NDTI', len(pool_mgmt))
    if parts & {'t1', 't1s', 't3', 't3s'}:
        keep = set(pd.concat([d.parcref for d in S.values()])) | set(pool_never.parcref) | set(pool_mgmt.parcref)
        F = blocks(keep); log('features loaded')
    def save():
        json.dump(out, open(jf, 'w'), indent=1, default=float); report(out)
    if 't1' in parts or 't1s' in parts:
        out['T1'] = t1(S, F, cr, pool_never, pool_mgmt, xy, a.cache, 't1s' in parts); save()
    if 't2' in parts:
        out['T2'] = t2(agr, never, a.cache, xy); save()
    if 't3' in parts or 't3s' in parts:
        out['T3'] = t3(pool_never, F, cr, S, xy, a.cache, 't3s' in parts); save()
    out['unmatched_calibration'] = unmatched(); save()
    log('DONE')


def unmatched():
    d = json.load(open(os.path.join(RES, 'w3_x_delta_ai.json')))['calibration']
    o = json.load(open(os.path.join(RES, 'w3_x_oe13.json')))['calibration']
    s = json.load(open(os.path.join(RES, 'w3_x_stack.json')))['calibration']
    return {'N': d['N'], 'N+AlphaEarth': d['AlphaEarth'], 'N+TESSERA': d['TESSERA'], 'N+Presto': d['Presto'],
            'N+OE13': o['N+OE13'], 'STACK': s['STACK'], 'N+STACK': s['N+STACK']}


def report(o):
    f3 = lambda v: f'{v:+.3f}'
    ci = lambda c: f'{c[0]:+.3f} to {c[1]:+.3f}'
    U = unmatched()
    L = ['# W3-C: where does the negative-control signal of the AI products come from?', '',
         'Run of [w3_c_control_signal_protocol.md](w3_c_control_signal_protocol.md) (registered 19 December 2026 before any '
         'statistic). I* against never-treated land; calibration rule ±0.02. Holm across products within each test and control. '
         'Pools restricted to parcels with every registered feature (NDTI included), as recorded before the run.', '']
    if 'T1' in o:
        L += ['## T1: crop-matched comparison (explanation B)', '',
              '| Control | matching | kept | ' + ' | '.join(PRODS) + ' |', '|---|---|---|' + '---|' * len(PRODS)]
        for c in CTRL:
            L.append(f'| {c} | unmatched (registered) | 1.000 | ' + ' | '.join(f3(U[n][c]) for n in PRODS) + ' |')
            for lab in ('primary', 'with_2019'):
                r = o['T1'].get(f'{lab} | {c}')
                if r:
                    L.append(f'| {c} | {lab} | {r["kept_share"]:.3f} | ' + ' | '.join(f'{f3(r["Istar"][n])} ({ci(r["parcel"]["holm"][n]["ci_holm"])})' for n in PRODS) + ' |')
        L += ['', '**Reading (primary matching), per product failing unmatched:**', '']
        for n in PRODS:
            u = U[n]; r = {c: o['T1'][f'primary | {c}']['Istar'][n] for c in CTRL}
            if n == 'N':
                L.append(f'- N (sanity): matched {f3(r[CTRL[0]])} / {f3(r[CTRL[1]])}: ' + ('within ±0.02' if all(abs(v) <= 0.02 for v in r.values()) else '**outside ±0.02: T1 uninformative**'))
                continue
            if all(abs(v) <= 0.02 for v in u.values()):
                continue
            if all(abs(v) <= 0.02 for v in r.values()):
                rd = 'B supported'
            elif all(u[c] - r[c] >= 0.01 for c in CTRL):
                rd = 'B partial'
            else:
                rd = 'B not supported'
            L.append(f'- {n}: unmatched {f3(u[CTRL[0]])} / {f3(u[CTRL[1]])}, matched {f3(r[CTRL[0]])} / {f3(r[CTRL[1]])}: **{rd}**')
        fam = [k for k in o['T1'] if k.startswith('family')]
        if fam:
            adds = [n for n in PRODS if n.startswith('N+')]
            L += ['', '### Secondary: option families under crop matching (comparison B pool)', '',
                  '| Family | kept | I*(N) | ' + ' | '.join(f'ΔAI {n[2:]} (Holm interval)' for n in adds) + ' |', '|---|---|---|' + '---|' * len(adds)]
            for k in fam:
                r = o['T1'][k]
                L.append(f'| {k.split(" | ")[1]} | {r["kept_share"]:.3f} | {f3(r["Istar"]["N"])} | ' +
                         ' | '.join(f'{f3(r["Istar"][n] - r["Istar"]["N"])} ({ci(r["parcel"]["dAI"][n]["ci_holm"])})' for n in adds) + ' |')
    if 'T2' in o:
        L += ['', '## T2: event study by entry year (explanation C)', '']
        for c, s in o['T2']['summary'].items():
            ks = sorted({int(k) for n in s['G_k'] for k in s['G_k'][n]})
            L += [f'**{c}**', '', '| Product | ' + ' | '.join(f'k={k}' for k in ks) + ' | J (Holm) | pre-slope (Holm) | reading |',
                  '|---|' + '---|' * (len(ks) + 3)]
            for n in T2_PRODS:
                g = s['G_k'][n]; rd = s['reading'][n]
                txt = 'C supported' if rd['C_supported'] else ('pre-existing trajectory' if rd['pre_trajectory'] else 'neither')
                L.append(f'| {n} | ' + ' | '.join(f3(g[str(k)] if str(k) in g else g.get(k, np.nan)) for k in ks) +
                         f' | {f3(s["J"][n])} ({ci(s["J_holm"][n]["ci_holm"])}) | {f3(s["slope"][n])} ({ci(s["slope_holm"][n]["ci_holm"])}) | {txt} |')
            L.append('')
        L += ['Calendar-time check (G by cohort and year, AlphaEarth):', '', '| Control, cohort | ' + ' | '.join(map(str, T2_YEARS)) + ' |', '|---|' + '---|' * len(T2_YEARS)]
        for k, r in o['T2']['cohorts'].items():
            g = r['G']['AlphaEarth']
            L.append(f'| {k} | ' + ' | '.join(f3(g[str(t)] if str(t) in g else g[t]) for t in T2_YEARS) + ' |')
    if 'T3' in o:
        L += ['', '## T3: fake labels on never-treated land (explanation D)', '',
              '| Assignment | ' + ' | '.join(PRODS) + ' |', '|---|' + '---|' * len(PRODS)]
        for lab, r in o['T3'].items():
            L.append(f'| {lab} | ' + ' | '.join(f'{f3(r["mean_pseudo_Istar"][n])} ({ci(r["holm"][n]["ci_holm"])})' for n in PRODS) + ' |')
        for lab, r in o['T3'].items():
            L.append(f'\n{lab}: ' + '; '.join(f'{n} {v}' for n, v in r['reading'].items()))
    open(os.path.join(RES, 'w3_c_control_signal.md'), 'w').write('\n'.join(L) + '\n')


if __name__ == '__main__':
    main()
