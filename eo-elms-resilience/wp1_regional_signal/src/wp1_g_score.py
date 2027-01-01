"""WP1 Addendum G (wp1_regional_signal/results/wp1_addendum_g_inseason.md): an in-season AlphaEarth student in the harvest nowcast.
Functions and folds of wp1_f_score.py; 5 principal components of the region median, fitted on each fold's training years.

  A0   the registered index model of the case          plain  Sentinel-2 + weather, ridge (first run)
  A8   A0 + In-Season embedding (June output for mid-July, August output for the end of August)        -> H8, H9
  Reported, not read:  plain8  plain + In-Season;  prior  A0 + last year's AlphaEarth at the same sample points
Adopted: R2 at least 0.02 above BOTH A0 and plain, dry-year MAE not above either.
H8 robust: the R2 gain over the better index model stays above 0.02 with its best year left out.
H9: H8 and A8 at least 0.02 above last year's AlphaEarth (published Addendum D, D1).

Usage   python wp1_g_score.py [--synthetic]    Output  wp1_regional_signal/results/wp1_addendum_g.md, .json
"""
import json, os, sys
import numpy as np, pandas as pd
import wp1_f_score as f
from wp1_f_score import w, ac, ae, YEARS, MARGIN, CUTS, RES, D

SYN, ON = '--synthetic' in sys.argv, ['crop', 'region', 'year']
COLS = [f'I{j:02d}' for j in range(64)]


def emb(field):
    z = np.load(os.path.join(D, 'embeddings', 'wp1g_inseason.npz'))
    v = np.random.default_rng(3).normal(size=z[field].shape).astype('float32') if SYN else z[field]
    e = pd.DataFrame(v, columns=COLS, index=pd.MultiIndex.from_arrays([z['parcref'], z['year']], names=['parcref', 'year']))
    assert len(e) == 28800 and e.index.is_unique and np.isfinite(e.values).all()
    return e


def r2(r, drop=None):
    r = r if drop is None else r[r.year != drop]
    return w.scores(r)['r2']        # the registered definition, also with a year left out


def main():
    pub, d1 = (json.load(open(os.path.join(RES, f'wp1_addendum_{x}.json'))) for x in 'fd')
    y = w.yields(); s2 = w.panel(); s2 = s2[s2.year.isin(YEARS)]
    feats = w.region_features(s2, 'crop'); dd = ae.region_dd(s2, 'crop'); s1f = ac.s1_features(s2); J = {}
    prior = f.region_emb(s2, emb('prev'))[0]
    for cut, k, _ in CUTS:
        ins = f.region_emb(s2, emb('jun' if k == 9 else 'aug'))[0]
        for crop in w.CROPS:
            key = f'{crop} | {cut}'
            base = feats[feats.crop == crop].merge(y[y.crop == crop], on=ON).reset_index(drop=True)
            d0, c0, kind = f.a0_frames(crop, k, base, dd, s1f); cp = w.eo_cols(k) + w.WEATHER
            add = lambda d, e: d.merge(e, on=ON, how='left')
            R = {'A0': f.loyo(d0, c0, kind), 'plain': f.loyo(base, cp, 'ridge'), 'A8': f.loyo(add(d0, ins), c0, kind, COLS),
                 'plain8': f.loyo(add(base, ins), cp, 'ridge', COLS), 'prior': f.loyo(add(d0, prior), c0, kind, COLS)}
            r = {a: f.score(v) for a, v in R.items()}
            for a, v in r.items():
                v['r2_pooled_check'] = r2(R[a])
            assert abs(r['A0']['r2'] - pub[key]['arms']['A0']['r2']) < 1e-6, key
            bar = {a: bool(r['A8']['r2'] >= r[a]['r2'] + MARGIN and r['A8']['mae_dry'] <= r[a]['mae_dry']) for a in ('A0', 'plain')}
            b = max(('A0', 'plain'), key=lambda a: r[a]['r2'])
            gain = {v: r[b]['mse_by_year'][v] - r['A8']['mse_by_year'][v] for v in r[b]['mse_by_year']}
            top = max(gain, key=gain.get); tot = sum(gain.values()); loo = r2(R['A8'], top) - r2(R[b], top)
            D1 = d1[key]['D1 + previous-year embedding']['r2']; ad = all(bar.values())
            J[key] = {'A0 model': kind, 'arms': r, 'beats': bar, 'better index model': b, 'adopted': ad, 'robust': bool(ad and loo > MARGIN),
                      'H9': bool(ad and r['A8']['r2'] >= D1 + MARGIN), 'D1 r2': D1,
                      'concentration': {'years better': int(sum(v > 0 for v in gain.values())), 'best year': int(top),
                                        'its share of the gain': gain[top] / tot if tot > 0 else None, 'gain without it': loo}}
            w.log(key, 'finite', all(np.isfinite(v['r2']) for v in r.values()), 'r2 definition agrees', all(abs(v['r2'] - v['r2_pooled_check']) < 1e-9 for v in r.values()))
    if SYN:
        print('SYNTHETIC OK: A0 equals the published values; nothing written'); return
    json.dump(J, open(os.path.join(RES, 'wp1_addendum_g.json'), 'w'), indent=1, default=float)
    yes = lambda h: ', '.join(k.replace(' | ', ', ') for k, o in J.items() if o[h]) or 'no case'
    L = ['# WP1 Addendum G: an in-season AlphaEarth student in the harvest nowcast', '', 'Rules: [Addendum G](wp1_addendum_g_inseason.md). '
         'Leave-one-year-out 2018–2025, 64 region-years; R² of the yield anomaly, out of sample. Adopted: at least 0.02 above both index models, dry-year error not above either.', '',
         '| Crop, cutoff | A0 registered index model | Sentinel-2 + weather | **A8 = A0 + In-Season** | last year\'s AlphaEarth (D1) | dry MAE A0 / S2 + weather → A8 | adopted | not read: S2 + weather + In-Season | not read: A0 + last year\'s, same sample |',
         '|---|---|---|---|---|---|---|---|---|']
    for k, o in J.items():
        r = o['arms']; g = lambda a, m='r2': r[a][m]
        L.append(f"| {k.replace(' | ', ', ')} | {g('A0'):+.3f} | {g('plain'):+.3f} | **{g('A8'):+.3f}** | {o['D1 r2']:+.3f} | {g('A0', 'mae_dry'):.3f} / {g('plain', 'mae_dry'):.3f} → {g('A8', 'mae_dry'):.3f} | "
                 f"{'yes' if o['adopted'] else 'no'} | {g('plain8'):+.3f} | {g('prior'):+.3f} |")
    L += ['', f"**H8** (the in-season student helps): {yes('adopted')}; robust: {yes('robust')}. **H9** (timeliness is the reason): {yes('H9')}.", '',
          '| Crop, cutoff | better index model | years A8 is better (of 8) | best year | its share of the gain | R² difference without it |', '|---|---|---|---|---|---|']
    for k, o in J.items():
        c = o['concentration']; sh = c['its share of the gain']
        L.append(f"| {k.replace(' | ', ', ')} | {'S2 + weather' if o['better index model'] == 'plain' else 'A0'} | {c['years better']} | {c['best year']} | {'no overall gain' if sh is None else f'{100 * sh:.0f}%'} | {c['gain without it']:+.3f} |")
    open(os.path.join(RES, 'wp1_addendum_g.md'), 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))


if __name__ == '__main__':
    main()
