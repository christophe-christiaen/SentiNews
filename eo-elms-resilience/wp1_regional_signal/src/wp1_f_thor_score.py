"""WP1 Addendum F, THOR arms (rules: wp3_elms_effect/results/w3_4_thor_pass_protocol.md, "Analyses and readings", and the
Addendum F record row of 31 December 2026, written before this ran). Functions, folds and adopt rule from wp1_f_score.py.

  A7   A0 + THOR, 5 principal components fitted on training years (as A1/A2)                         -> reading H7
  A3T  cloud hand-off with THOR in place of TerraMind (as A3)                                        -> reading H7b
  A5T  stack: A0 + TerraMind + Clay + THOR, columns standardised, 5 components (as A5, same budget)  -> reading H7c
  T    THOR alone: 5 components + the weather features of A0, no satellite index                     -> reported, not read
A0 and A1 are recomputed and must equal the published Addendum F values to 1e-6 (solver rounding, see the record), or the run stops.

Usage   python wp1_f_thor_score.py [--synthetic]     (--synthetic: random embeddings, prints only finiteness and A0 check)
Output  wp1_regional_signal/results/wp1_addendum_f_thor.md, .json
"""
import glob, json, os, re, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np, pandas as pd
import wp1_f_score as f
from wp1_f_score import w, ab, ac, ae, YEARS, MARGIN, CUTS, RES, EMB, SAMPLE, SYN


TOL = 1e-6
CACHE = os.path.join(RES, '..', '..', 'logs')        # region medians only, one file per cutoff (not published)


def regions(tag, s2, cl):
    p = os.path.join(CACHE, f'wp1f_regions_{tag}.pkl')
    if not SYN and os.path.exists(p):
        return pd.read_pickle(p)
    eT = thor(tag); o = [f.region_emb(s2, eT), f.region_emb(s2, eT, cl), f.region_emb(s2, f.embeddings(tag, 'tm')), f.region_emb(s2, f.embeddings(tag, 'clay'))]
    if not SYN:
        pd.to_pickle(o, p)
    return o


def thor(tag):
    S = pd.read_parquet(SAMPLE); cols = [f'H{k:03d}' for k in range(768)]
    if SYN:
        return pd.DataFrame(np.random.default_rng(2).normal(size=(len(S), 768)).astype('float32'), columns=cols,
                            index=pd.MultiIndex.from_frame(S[['parcref', 'year']]))
    def rd(p):
        x = pd.read_parquet(p); x['year'] = int(re.match(r'(\d{4})_', os.path.basename(p)).group(1)); return x.reset_index()
    with ThreadPoolExecutor(3) as ex:
        P = list(ex.map(rd, sorted(glob.glob(os.path.join(EMB, tag, 'thor', '*.parquet')))))
    e = pd.concat(P, ignore_index=True).merge(S[['parcref', 'year']], on=['parcref', 'year']).set_index(['parcref', 'year'])[cols]
    assert len(e) == len(S) and e.index.is_unique and np.isfinite(e.values).all()
    return e


def main():
    pub = json.load(open(os.path.join(RES, 'wp1_addendum_f.json')))
    y = w.yields(); s2 = w.panel(); s2 = s2[s2.year.isin(YEARS)]
    feats = w.region_features(s2, 'crop'); dd = ae.region_dd(s2, 'crop'); s1f = ac.s1_features(s2)
    J, on = {}, ['crop', 'region', 'year']
    for cut, k, tag in CUTS:
        if '--load' in sys.argv and tag not in sys.argv:
            continue
        cl, _ = f.cloudy(k)
        s2c = s2.join(cl.rename('cloudy'), on=['parcref', 'year'])
        clear = w.region_features(s2c[s2c.cloudy == False], 'crop')        # noqa: E712
        (rT, tc), (rH, _), (rm, mc), (rc, cc) = regions(tag, s2, cl)
        if '--load' in sys.argv:
            continue
        rs = rm.merge(rc, on=on).merge(rT, on=on)
        for crop in w.CROPS:
            key = f'{crop} | {cut}'; P = pub[key]['arms']
            base = feats[feats.crop == crop].merge(y[y.crop == crop], on=on).reset_index(drop=True)
            d0, cols, kind = f.a0_frames(crop, k, base, dd, s1f)
            wx = {'ridge': w.WEATHER, 'B': ab.WX, 'E': ae.WX}[kind]
            add = lambda d, e: d.merge(e, on=on, how='left')
            r = {'A0': f.score(f.loyo(d0, cols, kind)), 'A1': f.score(f.loyo(add(d0, rm), cols, kind, mc))}
            if not SYN:
                for a in ('A0', 'A1'):
                    assert abs(r[a]['r2'] - P[a]['r2']) < TOL and abs(r[a]['mae_dry'] - P[a]['mae_dry']) < TOL, (key, a)
            else:
                assert abs(r['A0']['r2'] - P['A0']['r2']) < TOL, key
            r['A7'] = f.score(f.loyo(add(d0, rT), cols, kind, tc))
            r['A5T'] = f.score(f.loyo(add(d0, rs), cols, kind, mc + cc + tc, standardise=True))
            r['T'] = f.score(f.loyo(add(d0, rT), wx, kind, tc))
            eo = [c for c in feats.columns if c.split('_')[0] in w.IDX]
            hb = base.drop(columns=eo).merge(clear[clear.crop == crop][on + eo], on=on, how='left')
            d3, c3, _ = f.a0_frames(crop, k, hb, dd, s1f)
            r['A3T'] = f.score(f.loyo(add(d3, rH), c3, kind, tc))
            z = r['A0']; ad = {a: bool(r[a]['r2'] >= z['r2'] + MARGIN and r[a]['mae_dry'] <= z['mae_dry']) for a in ('A7', 'A3T', 'A5T')}
            sg = {'A1': r['A1'], 'A2': P['A2'], 'A7': r['A7']}; b = max(sg, key=lambda a: sg[a]['r2'])
            conc = {}
            for a in ('A7', 'A3T', 'A5T'):
                g = {v: z['mse_by_year'][v] - r[a]['mse_by_year'][v] for v in z['mse_by_year']}; t = sum(g.values()); top = max(g, key=g.get)
                conc[a] = {'years better': sum(v > 0 for v in g.values()), 'largest year': top, 'its share of the gain': g[top] / t if t > 0 else None,
                           'error change without it': -(t - g[top]) / (sum(z['mse_by_year'].values()) - z['mse_by_year'][top])}
            J[key] = {'A0 model': kind, 'arms': r, 'adopt': ad, 'H7': ad['A7'], 'H7b': bool(ad['A3T'] and r['A3T']['r2'] >= r['A7']['r2']),
                      'best single': b, 'H7c': bool(ad['A5T'] and r['A5T']['r2'] >= sg[b]['r2'] + MARGIN and r['A5T']['mae_dry'] <= sg[b]['mae_dry']),
                      'concentration': conc}
            print(pd.Timestamp.now().strftime('%m-%d %H:%M:%S'), key, 'finite', all(np.isfinite(v['r2']) for v in r.values()), flush=True)
    if '--load' in sys.argv:
        return
    if SYN:
        print('SYNTHETIC OK: A0 equals the published values; nothing written'); return
    json.dump(J, open(os.path.join(RES, 'wp1_addendum_f_thor.json'), 'w'), indent=1, default=float)
    yes = lambda h: ', '.join(k for k, o in J.items() if o[h]) or 'no case'
    L = ['# WP1 Addendum F: the THOR arms', '', 'Rules: [THOR protocol](../../wp3_elms_effect/results/w3_4_thor_pass_protocol.md) and the '
         '[Addendum F record](wp1_addendum_f_complementarity_draft.md), row of 31 December 2026. Leave-one-year-out 2018–2025, 64 region-years; '
         'R² of the yield anomaly; dry-year MAE beside. Adopted: R² at least 0.02 above A0 and dry-year MAE not higher.', '',
         '| Crop, cutoff | A0 | A7 + THOR | A3T hand-off | A5T stack of three | THOR + weather, no indices (not read) | dry MAE A0 → A7 / A3T / A5T | adopted |', '|---|---|---|---|---|---|---|---|']
    for key, o in J.items():
        r = o['arms']; g = lambda a, m='r2': r[a][m]
        L.append(f"| {key.replace(' | ', ', ')} | {g('A0'):+.2f} | {g('A7'):+.2f} | {g('A3T'):+.2f} | {g('A5T'):+.2f} | {g('T'):+.2f} | {g('A0', 'mae_dry'):.2f} → "
                 f"{g('A7', 'mae_dry'):.2f} / {g('A3T', 'mae_dry'):.2f} / {g('A5T', 'mae_dry'):.2f} | {', '.join(a for a, v in o['adopt'].items() if v) or 'none'} |")
    L += ['', f"**H7** (THOR helps): {yes('H7')}. **H7b** (hand-off to THOR helps): {yes('H7b')}. **H7c** (the stack of three beats the best single model): {yes('H7c')}.", '']
    for key, o in J.items():
        for a, v in o['adopt'].items():
            if v:
                c = o['concentration'][a]
                L.append(f"- {key.replace(' | ', ', ')}, {a}: better in {c['years better']} of 8 years; {c['largest year']} gives {100 * c['its share of the gain']:.0f}% of the gain; "
                         f"squared error without that year {100 * c['error change without it']:+.1f}%.")
    open(os.path.join(RES, 'wp1_addendum_f_thor.md'), 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))


if __name__ == '__main__':
    main()
