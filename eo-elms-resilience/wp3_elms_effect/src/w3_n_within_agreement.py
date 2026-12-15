"""W3-N: within-agreement detection (wp3_elms_effect/results/w3_n_within_agreement_protocol.md, registered
15 December 2026 before any feature was read).

Option fields of family f are compared only with fields of the SAME agreement that carry no option of a visible
family (management-only control: no option of any family). Detector, features, years and leave-one-region-out as the
four-model comparison (option_detection / w3_4_metric / w3_4_model_comparison / w3_x_oe13).

  D_W   within-agreement AUC: over (option, comparison) pairs from the same agreement, share where the option scores
        higher (ties 1/2). Detector trained on the 2025 record (post).
  D0_W  the same detector applied to the 2020 record (placebo; before every entry).
  I*_W  [D_W(pre+post) - D_W(pre)] - [D_W(pre+2020) - D_W(pre)].
Intervals: 1,000 resamples of agreements within held-out regions (seed 29); 10 km blocks beside. Agreement-level
pair counts are additive, so each resample is a weighted sum.

Agreements: CS CONTRACT_ID by PARCREF; SFI app_id with each action point snapped to the nearest RPA parcel point within
50 m. Only agreement identifiers are read (no name fields). Identifiers are never written out; outputs are aggregates.

Usage   python w3_n_within_agreement.py CACHE_DIR
Output  wp3_elms_effect/results/w3_n_within_agreement.md, .json (aggregates only)
"""
import argparse, json, os, pickle, re
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'shared', 'src'))
import option_detection as od
import w3_4_metric as m
import w3_4_metric_ext as ext
from w3_x_oe13 import oe13

RES = od.RES
NAT = os.path.join(od.D, 'schemes', 'national')
SEED_SAMPLE = 20261215
B = 1000
HA = {'HA', 'HECTARES', 'HECTARE'}
OPTIONS = ['Herbal leys', 'Cover crops', 'No-till', 'In-field flower and bird-food plots', 'Margins and corners', 'Grassland options']
CONTROLS = ['Buffer strips (control)', 'Management only (control)']
ISTAR_DETECTED = ['Herbal leys', 'No-till', 'Cover crops', 'In-field flower and bird-food plots', 'Grassland options']
CODE2FAM = {c: f for f, cc in od.FAMILIES.items() for c in cc}
VISIBLE = [f for f in od.FAMILIES if f != 'Management only (control)']
EMB = ['AlphaEarth', 'TESSERA', 'Presto', 'OE13']
SUBSET_PRODUCTS = ['N'] + EMB + [f'N+{e}' for e in EMB] + ['STACK', 'N+STACK']


# ---------------------------------------------------------------- agreements (identifiers only)
def agreement_options():
    """One row per (parcref, agreement, code): agreement start year and area-based flag."""
    cs = pd.read_csv(os.path.join(NAT, 'cs_options.csv'), dtype=str,
                     usecols=['CONTRACT_ID', 'PARCREF', 'OPTION_CODE', 'STARTDATE', 'UNIT_OF_MEASURE'])
    cs = pd.DataFrame({'parcref': cs.PARCREF.str.strip().str.upper(), 'agr': 'CS:' + cs.CONTRACT_ID.astype(str),
                       'code': cs.OPTION_CODE, 'start': pd.to_datetime(m_ts(cs.STARTDATE)).dt.year,
                       'area': cs.UNIT_OF_MEASURE.str.upper().isin(HA)})
    sf = pd.read_csv(os.path.join(NAT, 'sfi_actions.csv'), dtype=str,
                     usecols=['app_id', 'option_code', 'contract_start', 'uom_desc', 'x_bng', 'y_bng'])
    sf['x'], sf['y'] = pd.to_numeric(sf.x_bng, errors='coerce'), pd.to_numeric(sf.y_bng, errors='coerce')
    sf = sf.dropna(subset=['x', 'y'])
    pts = pd.read_csv(os.path.join(NAT, 'rpa_parcel_points.csv'), dtype=str, usecols=['parcel_reference', 'x_bng', 'y_bng'])
    pts['x'], pts['y'] = pd.to_numeric(pts.x_bng, errors='coerce'), pd.to_numeric(pts.y_bng, errors='coerce')
    pts = pts.dropna(subset=['x', 'y']).drop_duplicates('parcel_reference')
    d, i = cKDTree(pts[['x', 'y']].values).query(sf[['x', 'y']].values, k=1)
    sf = pd.DataFrame({'parcref': pts.parcel_reference.values[i], 'agr': 'SFI:' + sf.app_id.astype(str).values,
                       'code': sf.option_code.values, 'start': pd.to_datetime(m_ts(sf.contract_start)).dt.year.values,
                       'area': sf.uom_desc.str.upper().isin(HA).values})[d <= 50]
    o = pd.concat([cs, sf], ignore_index=True)
    o['code'] = o.code.astype(str).str.strip().str.replace(r'_\d+$', '', regex=True)
    o['fam'] = o.code.map(CODE2FAM)
    return o


def m_ts(s):
    import build_parcel_schemes as bps
    return bps.ts(s)


def panel():
    """Panel parcels as option_detection.load, but all parcel groups (comparison fields need not be 'agreement')."""
    pan = pd.read_parquet(os.path.join(od.D, 'parcels', 'parcel_panel.parquet'),
                          columns=['parcref', 'cereal_land', 'parcel_group', 'entry_year', 'css_legacy', 'CS_land_codes', 'SFI_land_codes'])
    pan = pan[pan.cereal_land & ~pan.css_legacy]
    reg = pd.read_parquet(os.path.join(od.ROOT, 'wp2_resilience', 'results', 'parcel_resilience.parquet'), columns=['parcref', 'region'])
    reg['region'] = reg.region.replace(od.REGION)
    pan = pan.merge(reg, on='parcref').dropna(subset=['region']).drop_duplicates('parcref')
    pan['codes'] = pan.apply(od.codes, axis=1)
    return pan.set_index('parcref')


def design(fam, o, pan):
    """Pairs frame: rows (parcref, agr, y). Option fields: area-based family option in an agreement starting 2021-2024,
    and an 'agreement' panel parcel entering 2021-2024 (as option_detection). Comparison fields: same agreement, panel
    parcel not entered before 2021, no option of family f nor of any visible family (management control: of any)."""
    cs = set(od.FAMILIES[fam])
    excl = set().union(*[set(od.FAMILIES[f]) for f in (od.FAMILIES if fam == 'Management only (control)' else VISIBLE)]) | cs
    agr_ok = pan[(pan.parcel_group == 'agreement') & pan.entry_year.between(2021, 2024)].index
    opt = o[o.code.isin(cs) & o.area & o.start.between(2021, 2024) & o.parcref.isin(agr_ok)][['parcref', 'agr']].drop_duplicates()
    opt_par = set(opt.parcref)
    clean = pan[(pan.entry_year.isna() | (pan.entry_year >= 2021)) & pan.codes.map(lambda c: not (c & excl))].index
    cmp_ = o[o.agr.isin(opt.agr) & o.parcref.isin(clean) & ~o.parcref.isin(opt_par)][['parcref', 'agr']].drop_duplicates()
    both = set(opt.agr) & set(cmp_.agr)
    opt, cmp_ = opt[opt.agr.isin(both)], cmp_[cmp_.agr.isin(both)]
    # cap: agreements in random order until 15,000 option fields
    ags = pd.Series(sorted(both)).sample(frac=1, random_state=SEED_SAMPLE).values
    n_opt = opt.groupby('agr').parcref.nunique().reindex(ags).values
    keep = set(ags[:int(np.searchsorted(np.cumsum(n_opt), od.CAP) + 1)])
    pairs = pd.concat([opt[opt.agr.isin(keep)].assign(y=1), cmp_[cmp_.agr.isin(keep)].assign(y=0)], ignore_index=True)
    return pairs


# ---------------------------------------------------------------- detector and measures
def loro(units, Xtr_map, Xte_maps):
    """Train on Xtr (unit-level, leave one region out); predict each matrix in Xte_maps for the held-out region."""
    out = {k: np.full(len(units), np.nan) for k in Xte_maps}
    from sklearn.ensemble import HistGradientBoostingClassifier
    for r in sorted(units.region.unique()):
        te = (units.region == r).values
        if units.y[te].nunique() < 2 or units.y[~te].nunique() < 2:
            continue
        mdl = HistGradientBoostingClassifier(max_iter=200, random_state=0).fit(Xtr_map[~te], units.y[~te])
        for k, X in Xte_maps.items():
            out[k][te] = mdl.predict_proba(X[te])[:, 1]
    return out


def agr_stats(pairs, score):
    """Per agreement: Mann-Whitney U (option > comparison, ties 1/2) and number of pairs, on finite scores only."""
    p = pairs.assign(s=score).dropna(subset=['s'])
    U, N = {}, {}
    for a, g in p.groupby('agr', sort=False):
        so, sc = g.s.values[g.y.values == 1], g.s.values[g.y.values == 0]
        if len(so) == 0 or len(sc) == 0:
            continue
        sc_sorted = np.sort(sc)
        lo = np.searchsorted(sc_sorted, so, 'left'); hi = np.searchsorted(sc_sorted, so, 'right')
        U[a] = float((lo + 0.5 * (hi - lo)).sum()); N[a] = len(so) * len(sc)
    return pd.Series(U), pd.Series(N)


def measures(pairs, units, preds):
    """preds: dict name -> unit-level score arrays ('post', 'placebo', 'pre', 'pre+post', 'pre+2020'). Returns per name
    the agreement-level (U, N) for each score, aligned on a common agreement index."""
    idx = pd.Series(np.arange(len(units)), index=units.parcref.values)
    out = {}
    for name, P in preds.items():
        out[name] = {k: agr_stats(pairs, P[k][idx.reindex(pairs.parcref).values]) for k in P}
    return out


def dw(UN, w=None):
    U, N = UN
    return float((U * (1 if w is None else w)).sum() / (N * (1 if w is None else w)).sum())


def summarise(S, ags, groups):
    """S: name -> score -> (U, N) Series. ags: agreement index. groups: list of arrays of agreement positions.
    Returns points and bootstrap draws (paired across names) of D_W, D0_W, I*_W."""
    al = {n: {k: (U.reindex(ags).fillna(0).values, N.reindex(ags).fillna(0).values) for k, (U, N) in S[n].items()} for n in S}
    def stat(n, w):
        a = al[n]; f = lambda k: (a[k][0] * w).sum() / max((a[k][1] * w).sum(), 1e-12)
        return {'D_W': f('post'), 'D0_W': f('placebo'), 'Istar_W': (f('pre+post') - f('pre')) - (f('pre+2020') - f('pre'))}
    one = np.ones(len(ags))
    point = {n: stat(n, one) for n in al}
    rng = np.random.default_rng(29); draws = {n: {k: [] for k in ('D_W', 'D0_W', 'Istar_W')} for n in al}
    for _ in range(B):
        w = np.zeros(len(ags))
        for g in groups:
            np.add.at(w, rng.choice(g, len(g)), 1)
        for n in al:
            for k, v in stat(n, w).items():
                draws[n][k].append(v)
    draws = {n: {k: np.array(v) for k, v in d.items()} for n, d in draws.items()}
    return point, draws


def ci(d):
    return [float(np.quantile(d, .025)), float(np.quantile(d, .975))]


# ---------------------------------------------------------------- features
def features(keep, subset):
    F = {'N': {'pre': m.s2_years([2018, 2019], keep), 'y2020': m.s2_years([2020], keep), 'post': m.s2_years([2025], keep)}}
    if subset:
        F['AlphaEarth'] = {'pre': od.emb_year([2018, 2019], keep), 'y2020': od.emb_year([2020], keep), 'post': od.emb_year([2025], keep)}
        for n in ('TESSERA', 'Presto'):
            F[n] = {'pre': ext.load(n, [2018, 2019], keep), 'y2020': ext.load(n, [2020], keep), 'post': ext.load(n, [2025], keep)}
        F['OE13'] = {'pre': oe13([2018, 2019], keep, 64), 'y2020': oe13([2020], keep, 64), 'post': oe13([2025], keep, 64)}
    return F


def sources(name):
    """'N' -> [N]; 'X' -> [X]; 'N+X' -> [N, X]; 'STACK' -> four embeddings; 'N+STACK' -> N + four embeddings."""
    head = ['N'] if name == 'N' or name.startswith('N+') else []
    tail = name[2:] if name.startswith('N+') else ('' if name == 'N' else name)
    return head + (EMB if tail == 'STACK' else [tail] if tail else [])


def mat(F, name, k, parcref):
    return np.hstack([F[n][k].reindex(parcref).values for n in sources(name)])


def predict_all(units, F, names):
    P = {}
    for name in names:
        g = lambda k: mat(F, name, k, units.parcref)
        post = loro(units, g('post'), {'post': g('post'), 'placebo': g('y2020')})
        pre = g('pre')
        inc = {k: loro(units, X, {k: X})[k] for k, X in (('pre', pre), ('pre+post', np.hstack([pre, g('post')])),
                                                           ('pre+2020', np.hstack([pre, g('y2020')])))}
        P[name] = {**post, **inc}
        print('   ', name, flush=True)
    return P


def holm_ci(diffs, points):
    """Holm over families: p two-sided from the bootstrap; interval at the Holm level."""
    fams = list(diffs); p = {f: float(min(1, 2 * min((diffs[f] <= 0).mean(), (diffs[f] >= 0).mean()))) for f in fams}
    order = sorted(fams, key=lambda f: p[f]); out = {}; run = 0
    for r, f in enumerate(order):
        k = len(fams) - r; run = max(run, k * p[f]); a = 0.05 / k
        out[f] = dict(est=points[f], p_holm=min(1.0, run), ci_holm=[float(np.quantile(diffs[f], a / 2)), float(np.quantile(diffs[f], 1 - a / 2))])
    return out


# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser(); ap.add_argument('cache'); a = ap.parse_args(); os.makedirs(a.cache, exist_ok=True)
    pan = panel(); o = agreement_options()
    print('agreement rows', len(o), flush=True)
    xy = pd.read_parquet(os.path.join(od.D, 'parcels', 'parcel_panel.parquet'), columns=['parcref', 'x', 'y']).drop_duplicates('parcref').set_index('parcref')
    designs = {f: design(f, o, pan) for f in od.FAMILIES}
    keep = set(pd.concat([d.parcref for d in designs.values()]))
    print('fields', len(keep), flush=True)
    F = features(keep, True)
    have = set.intersection(*[set(F[n][k].index) for n in EMB for k in ('pre', 'y2020', 'post')])
    stdj = json.load(open(os.path.join(RES, 'w3_m_sid.json')))

    res = {}
    for samp in ('full', 'embedded'):
        names = ['N'] if samp == 'full' else SUBSET_PRODUCTS
        for fam, pairs in designs.items():
            if samp == 'embedded':
                pairs = pairs[pairs.parcref.isin(have)]
                ok = pairs.groupby('agr').y.agg(lambda s: s.nunique() == 2); pairs = pairs[pairs.agr.isin(ok[ok].index)]
            units = pairs.drop_duplicates('parcref')[['parcref']].copy()
            units['y'] = units.parcref.isin(set(pairs.parcref[pairs.y == 1])).astype(int)
            units['region'] = pan.region.reindex(units.parcref).values
            units = units.reset_index(drop=True)
            key = f"{samp}_{fam}".replace(' ', '_')
            f = os.path.join(a.cache, f'wn_{key}.pkl')
            if os.path.exists(f):
                P = pickle.load(open(f, 'rb'))
            else:
                print(samp, fam, 'units', len(units), 'agreements', pairs.agr.nunique(), flush=True)
                P = predict_all(units, F, names); pickle.dump(P, open(f, 'wb'))
            S = measures(pairs, units, P)
            ags = S['N']['post'][1].index
            first = pairs[pairs.y == 1].drop_duplicates('agr').set_index('agr').parcref.reindex(ags)
            reg = pan.region.reindex(first.values).values
            pos = {r: np.where(reg == r)[0] for r in np.unique(reg)}
            blk = (xy.x.reindex(first.values).values // 10000).astype(int) * 1000 + (xy.y.reindex(first.values).values // 10000).astype(int)
            res[(samp, fam)] = {'agreements': int(len(ags)), 'option_fields': int(units.y.sum()), 'comparison_fields': int((units.y == 0).sum()),
                                'pairs': int(S['N']['post'][1].sum())}
            for lab, groups in (('agreement', list(pos.values())),
                                ('block_10km', [np.where(blk == b)[0] for b in np.unique(blk)])):
                point, draws = summarise(S, ags, groups)
                res[(samp, fam)][lab] = {'draws': draws}
                res[(samp, fam)]['point'] = point
            print(samp, fam, {n: {k: round(v, 3) for k, v in p.items()} for n, p in res[(samp, fam)]['point'].items() if n in ('N', 'N+STACK', 'STACK')}, flush=True)

    out = assemble(res, stdj)
    json.dump(out, open(os.path.join(RES, 'w3_n_within_agreement.json'), 'w'), indent=1, default=float)
    report(out)


def assemble(res, stdj):
    out = {'counts': {}, 'point': {}, 'ci': {}, 'labels': {}, 'dai': {}}
    for (samp, fam), r in res.items():
        k = f'{samp} | {fam}'
        out['counts'][k] = {x: r[x] for x in ('agreements', 'option_fields', 'comparison_fields', 'pairs')}
        out['point'][k] = r['point']
        out['ci'][k] = {lab: {n: {s: ci(v) for s, v in d.items()} for n, d in r[lab]['draws'].items()} for lab in ('agreement', 'block_10km')}
    std_ctrl = {}
    for prod, js in (('N', 'Sentinel-2'), ('AlphaEarth', 'AlphaEarth'), ('TESSERA', 'TESSERA'), ('Presto', 'Presto')):
        try:
            std_ctrl[prod] = list(stdj['labels'][js]['STD']['std_controls_dist'])
        except Exception:
            std_ctrl[prod] = None
    for samp, names in (('full', ['N']), ('embedded', SUBSET_PRODUCTS)):
        for n in names:
            P = {f: out['point'][f'{samp} | {f}'][n] for f in od.FAMILIES}
            C = {f: out['ci'][f'{samp} | {f}']['agreement'][n] for f in od.FAMILIES}
            ctrl = {c: P[c]['D_W'] - 0.5 for c in CONTROLS}
            plac = {f: P[f]['D0_W'] - 0.5 for f in od.FAMILIES}
            calibrated = all(abs(v) <= 0.02 for v in ctrl.values()) and all(abs(v) <= 0.02 for v in plac.values())
            detected = [f for f in OPTIONS if C[f]['D_W'][0] - 0.5 > 0.02]
            n_hit = len([f for f in ISTAR_DETECTED if f in detected])
            half = std_ctrl.get(n.split('+')[-1] if n != 'N' else 'N') if '+' not in n and n not in ('STACK',) else None
            half_ok = bool(half) and all(abs(ctrl[c]) <= 0.5 * h for c, h in zip(CONTROLS, half))
            lab = 'works' if calibrated and n_hit >= 4 else ('partial' if (calibrated or half_ok) else 'fails')
            out['labels'][f'{samp} | {n}'] = dict(label=lab, calibrated=calibrated, controls=ctrl, placebo=plac, detected=detected,
                                                  n_istar_detected=n_hit, std_control_distance=half)
    for e in EMB + ['STACK']:
        base = 'N'; hi = f'N+{e}' if e != 'STACK' else 'N+STACK'
        for lab in ('agreement', 'block_10km'):
            diffs, pts = {}, {}
            for f in OPTIONS:
                r = res[('embedded', f)]
                diffs[f] = r[lab]['draws'][hi]['D_W'] - r[lab]['draws'][base]['D_W']
                pts[f] = r['point'][hi]['D_W'] - r['point'][base]['D_W']
            out['dai'][f'{hi} - N | {lab}'] = holm_ci(diffs, pts)
        if e == 'STACK':
            for lab in ('agreement', 'block_10km'):
                diffs, pts = {}, {}
                for f in OPTIONS:
                    r = res[('embedded', f)]; best = max(EMB, key=lambda x: r['point'][x]['D_W'])
                    diffs[f] = r[lab]['draws']['STACK']['D_W'] - r[lab]['draws'][best]['D_W']
                    pts[f] = r['point']['STACK']['D_W'] - r['point'][best]['D_W']
                out['dai'][f'STACK - best single | {lab}'] = holm_ci(diffs, pts)
    read = {}
    nlab = out['labels']['embedded | N']['label']
    for e in EMB + ['STACK']:
        hi = f'N+{e}' if e != 'STACK' else 'N+STACK'
        for f in OPTIONS:
            up = out['dai'][f'{hi} - N | agreement'][f]['ci_holm'][0] > 0
            read[f'{hi} | {f}'] = bool(nlab in ('works', 'partial') and up and out['labels'][f'embedded | {hi}']['calibrated'])
    for f in OPTIONS:
        up = out['dai']['STACK - best single | agreement'][f]['ci_holm'][0] > 0
        read[f'STACK over best single | {f}'] = bool(up and out['labels']['embedded | STACK']['calibrated'])
    out['dai_reading'] = read
    out['licence'] = 'includes OlmoEarth v1.3 Embeddings, Ai2; OlmoEarth Artifact License'
    return out


def report(o):
    s = lambda v: f'{v:+.3f}'; f3 = lambda v: f'{v:.3f}'
    L = ['# W3-N: within-agreement detection (selection held fixed by design)', '',
         'Run of [w3_n_within_agreement_protocol.md](w3_n_within_agreement_protocol.md) (registered 15 December 2026 before any feature was read). '
         'Option fields compared only with fields of the same agreement carrying no visible option. D_W = within-agreement AUC of the 2025 detector; '
         'D0_W = the same detector on the 2020 record (placebo); I*_W as I* with within-agreement AUCs. 95% intervals from 1,000 resamples of agreements '
         'within held-out regions; 10 km blocks beside. N = Sentinel-2 indices.', '', '## Samples', '',
         '| Sample | Family | agreements | option fields | comparison fields | pairs |', '|---|---|---|---|---|---|']
    for k, c in o['counts'].items():
        sm, f = k.split(' | ')
        L.append(f"| {sm} | {f} | {c['agreements']:,} | {c['option_fields']:,} | {c['comparison_fields']:,} | {c['pairs']:,} |")
    for samp, names in (('full', ['N']), ('embedded', SUBSET_PRODUCTS)):
        L += ['', f'## {"Full sample" if samp == "full" else "Embedded subset"}: D_W and placebo D0_W', '',
              '| Product | ' + ' | '.join(od.FAMILIES) + ' |', '|---|' + '---|' * len(od.FAMILIES)]
        for n in names:
            cells = []
            for f in od.FAMILIES:
                p = o['point'][f'{samp} | {f}'][n]; c = o['ci'][f'{samp} | {f}']['agreement'][n]['D_W']
                cells.append(f"{f3(p['D_W'])} ({f3(c[0])}–{f3(c[1])}); D0 {f3(p['D0_W'])}")
            L.append(f'| {n} | ' + ' | '.join(cells) + ' |')
        L += ['', '| Product | label | calibrated | controls (D_W − 0.5) | worst placebo (D0_W − 0.5) | detected (of the 5 I*-detected) | I*_W by family |', '|---|---|---|---|---|---|---|']
        for n in names:
            lb = o['labels'][f'{samp} | {n}']
            worst = max(lb['placebo'].items(), key=lambda kv: abs(kv[1]))
            ist = '; '.join(f"{f.split(' ')[0]} {s(o['point'][f'{samp} | {f}'][n]['Istar_W'])}" for f in OPTIONS)
            L.append(f"| {n} | **{lb['label']}** | {'yes' if lb['calibrated'] else 'no'} | " + ', '.join(f"{c.split(' (')[0]} {s(v)}" for c, v in lb['controls'].items())
                     + f" | {worst[0].split(' (')[0]} {s(worst[1])} | {lb['n_istar_detected']} ({', '.join(lb['detected']) or 'none'}) | {ist} |")
    L += ['', '## AI added within agreements (embedded subset; Holm across six families)', '',
          '| Test | Family | difference in D_W | Holm interval | p (Holm) | 10 km Holm interval | adds (rule) |', '|---|---|---|---|---|---|---|']
    for t in [f'N+{e} - N' for e in EMB] + ['N+STACK - N', 'STACK - best single']:
        for f in OPTIONS:
            p = o['dai'][f'{t} | agreement'][f]; b = o['dai'][f'{t} | block_10km'][f]
            rk = f"{t.split(' - ')[0]} | {f}" if t != 'STACK - best single' else f'STACK over best single | {f}'
            L.append(f"| {t} | {f} | {s(p['est'])} | {s(p['ci_holm'][0])} to {s(p['ci_holm'][1])} | {p['p_holm']:.3f} | {s(b['ci_holm'][0])} to {s(b['ci_holm'][1])} | {'yes' if o['dai_reading'][rk] else 'no'} |")
    L += ['', 'Rules fixed in advance: detects = D_W 95% interval lower end above 0.52; calibrated = both controls and every placebo within 0.5 ± 0.02; '
          'works = calibrated and ≥ 4 of the 5 I*-detected families detected; partial = calibrated with fewer, or controls at most half as far from 0.5 as STD (W3-M) '
          'against never-treated land; AI adds = Holm interval above zero, N + embedding calibrated, and N labelled works or partial on the subset.',
          '', 'Includes OlmoEarth v1.3 Embeddings by Ai2 (Source Cooperative), used under the OlmoEarth Artifact License (no military or extractive uses).']
    open(os.path.join(RES, 'w3_n_within_agreement.md'), 'w').write('\n'.join(L) + '\n')
    print('\n'.join(L))


if __name__ == '__main__':
    main()
