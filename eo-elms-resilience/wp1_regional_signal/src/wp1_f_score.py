"""WP1 Addendum F (wp1_regional_signal/results/wp1_addendum_f_complementarity_draft.md, registered 14 December 2026):
in-season TerraMind and Clay embeddings, alone and handed off, in the regional harvest nowcast.

Per crop (wheat, winter barley, spring barley) and cutoff (mid-July, k <= 9; end of August, k <= 12), leave-one-year-out
over 2018-2025, R2 of the yield anomaly and dry-year MAE (as Addendum D):
  A0  the model in use (wheat: first run; winter barley: first run + Sentinel-1 at mid-July, first run at end of August;
      spring barley: addendum B at mid-July, E1 + E2 at end of August)
  A1  A0 + TerraMind, 5 principal components of the region median over the sample's crop fields (PCA fitted per fold)
  A2  A0 + Clay, likewise
  A5  stack: A0 + TerraMind and Clay together, each column standardised on training years, 5 principal components
      (same budget as A1/A2); registered 15 December 2026 before any run
  A3  rule hand-off: fields with no clear Sentinel-2 observation in >= 40% of half-months from 1 March to the cutoff are
      cloudy; region Sentinel-2 index features come from clear fields only; TerraMind's 5 components are the region
      median over the cloudy sample fields (0, the training mean, where a region-season has none)
  A4  learned gate: not run at regional level (registered)
Adoption: R2 at least 0.02 above A0 and dry-year MAE not higher. Readings H1-H3 as registered (H4 needs farm data).

Usage   python wp1_f_score.py               # real run: embeddings from shared/data/embeddings/wp1f/{jul15,aug31}/{tm,clay}
        python wp1_f_score.py --synthetic   # code test on random embeddings: reports only the A0 check, writes nothing
Output  wp1_regional_signal/results/wp1_addendum_f.md, wp1_addendum_f.json
"""
import glob, json, os, re, sys
import numpy as np, pandas as pd
from sklearn.decomposition import PCA
import wp1_nowcast as w
import wp1_addendum_b as ab
import wp1_addendum_c as ac
import wp1_addendum_d as ad
import wp1_addendum_e as ae

RES, D = w.RES, w.D
YEARS = list(range(2018, 2026))
DRY = ad.DRY
NPC, GAP, MARGIN = 5, 0.40, 0.02
CUTS = [('mid-July', 9, 'jul15'), ('end of August', 12, 'aug31')]
SYN = '--synthetic' in sys.argv
EMB = os.path.join(D, 'embeddings', 'wp1f')
SAMPLE = os.path.join(D, 'parcels', 'wp1_f_sample.parquet')


# ---------------------------------------------------------------- inputs
def embeddings(tag, model):
    """Field embeddings of the sample for one cutoff: DataFrame indexed by (parcref, year)."""
    S = pd.read_parquet(SAMPLE)
    dim, pre = (768, 'T') if model == 'tm' else (1024, 'C')
    cols = [f'{pre}{k:0{3 if pre == "T" else 4}d}' for k in range(dim)]
    if SYN:
        rng = np.random.default_rng(0 if model == 'tm' else 1)
        return pd.DataFrame(rng.normal(size=(len(S), dim)).astype('float32'), columns=cols,
                            index=pd.MultiIndex.from_frame(S[['parcref', 'year']]))
    parts = []
    for f in sorted(glob.glob(os.path.join(EMB, tag, model, '*.parquet'))):
        x = pd.read_parquet(f); x['year'] = int(re.match(r'(\d{4})_', os.path.basename(f)).group(1))
        parts.append(x.reset_index())
    e = pd.concat(parts, ignore_index=True).merge(S[['parcref', 'year']], on=['parcref', 'year'])   # sample season only
    return e.set_index(['parcref', 'year'])[cols]


def cloudy(k):
    """Field-season cloud flag at cutoff k: no clear Sentinel-2 observation in >= 40% of half-months 1..k."""
    n = pd.read_parquet(os.path.join(D, 's2', 's2_parcel_year.parquet'), columns=['parcref', 'year'] + [f'n_p{i:02d}' for i in range(1, k + 1)])
    gap = (n[[f'n_p{i:02d}' for i in range(1, k + 1)]].fillna(0) <= 0).mean(axis=1)
    return pd.Series((gap >= GAP).values, index=pd.MultiIndex.from_frame(n[['parcref', 'year']])), \
        pd.Series(gap.values, index=pd.MultiIndex.from_frame(n[['parcref', 'year']]))


def region_emb(s2, emb, mask=None):
    """Region median of field embeddings over the sample's crop fields (optionally only fields where mask is True)."""
    S = pd.read_parquet(SAMPLE)[['parcref', 'year', 'crop', 'region']]
    x = S.join(emb, on=['parcref', 'year'])
    if mask is not None:
        x = x[mask.reindex(pd.MultiIndex.from_frame(x[['parcref', 'year']])).fillna(False).values]
    cols = list(emb.columns)
    return x.dropna(subset=[cols[0]]).groupby(['crop', 'region', 'year'])[cols].median().reset_index(), cols


# ---------------------------------------------------------------- A0 per crop and cutoff, as datasets + fitter
def a0_frames(crop, k, base, dd, s1f):
    """Returns (df with yield, feature columns, kind) for the model in use."""
    ycol = base[['region', 'year', 'yield_t_ha']]
    if crop == 'spring barley' and k == 9:
        mf = ab.monthly(base, k).merge(ycol, on=['region', 'year']); return mf, ab.eo_monthly(mf) + ab.WX, 'B'
    if crop == 'spring barley' and k == 12:
        mf = ae.e_features(base, k, dd).merge(ycol, on=['region', 'year']); return mf, ab.eo_monthly(mf) + ae.WX, 'E'
    if crop == 'winter barley' and k == 9:
        b = base.merge(s1f, on=['crop', 'region', 'year'], how='left')
        return b, w.eo_cols(k) + w.WEATHER + [f'cr_m{m:02d}' for m in ac.S1_MONTHS[k]], 'ridge'
    return base, w.eo_cols(k) + w.WEATHER, 'ridge'


def fold_predict(tr, te, cols, kind):
    if kind == 'ridge':
        a, b = w.anomalies(tr, te, cols)
        ytr = (tr.yield_t_ha - tr.groupby('region').yield_t_ha.transform('mean')).values
        sc, m, _ = w.fit_ridge(a.values, ytr, tr.year.values)
        return m.predict(sc.transform(b.values))
    if kind == 'B':
        return ab.fit_predict(tr, te, cols)[0]
    m = ae.fit(tr.reset_index(drop=True), cols)
    return ae.predict(m, te.reset_index(drop=True))[0]


def loyo(df, cols, kind, emb_cols=None, standardise=False):
    rows = []
    for yv in YEARS:
        tr, te = df[(df.year != yv) & df.year.isin(YEARS)].copy(), df[df.year == yv].copy()
        if te.empty:
            continue
        c = list(cols)
        if emb_cols:
            ok = tr[emb_cols[0]].notna()
            mu = tr.loc[ok, emb_cols].mean().values if standardise else 0.0           # A5: each column to unit scale on
            sd = tr.loc[ok, emb_cols].std().replace(0, 1).values if standardise else 1.0  # training years, so neither model dominates
            pca = PCA(n_components=NPC, random_state=0).fit((tr.loc[ok, emb_cols].values - mu) / sd)
            for d in (tr, te):
                z = np.full((len(d), NPC), np.nan); m = d[emb_cols[0]].notna().values
                if m.any():
                    z[m] = pca.transform((d.loc[m, emb_cols].values - mu) / sd)
                for j in range(NPC):
                    d[f'pc{j}'] = z[:, j]
            c += [f'pc{j}' for j in range(NPC)]
        p = fold_predict(tr.reset_index(drop=True), te.reset_index(drop=True), c, kind)
        obs = te.yield_t_ha.values - tr.groupby('region').yield_t_ha.mean().reindex(te.region).values
        rows.append(pd.DataFrame({'region': te.region.values, 'year': yv, 'obs': obs, 'pred': p}))
    return pd.concat(rows, ignore_index=True)


def score(r):
    s = ad.score(r)
    s['mse_by_year'] = {int(y): float(((g.obs - g.pred) ** 2).mean()) for y, g in r.groupby('year')}
    return s


# ---------------------------------------------------------------- main
def main():
    y = w.yields(); s2 = w.panel()
    s2 = s2[s2.year.isin(YEARS)]
    feats = w.region_features(s2, 'crop'); dd = ae.region_dd(s2, 'crop'); s1f = ac.s1_features(s2)
    out, check = {}, {}
    for cut, k, tag in CUTS:
        tm, clay = embeddings(tag, 'tm'), embeddings(tag, 'clay')
        cl, gap = cloudy(k)
        s2c = s2.join(cl.rename('cloudy'), on=['parcref', 'year'])
        clear_feats = w.region_features(s2c[s2c.cloudy == False], 'crop')          # noqa: E712 (NaN -> not clear)
        rt, tcols = region_emb(s2, tm); rc, ccols = region_emb(s2, clay); rh, _ = region_emb(s2, tm, cl)
        season_gap = s2.join(gap.rename('gap'), on=['parcref', 'year'])
        season_gap = season_gap[season_gap.crop.isin(w.CROPS)].groupby('year').gap.mean()
        cloudiest = [int(v) for v in season_gap.sort_values(ascending=False).index[:3]]
        for crop in w.CROPS:
            key = f'{crop} | {cut}'
            yc = y[y.crop == crop]
            base = feats[feats.crop == crop].merge(yc, on=['crop', 'region', 'year']).reset_index(drop=True)
            df0, cols, kind = a0_frames(crop, k, base, dd, s1f)
            r = {'A0': score(loyo(df0, cols, kind))}
            r['A1'] = score(loyo(df0.merge(rt, on=['crop', 'region', 'year'], how='left'), cols, kind, tcols))
            r['A2'] = score(loyo(df0.merge(rc, on=['crop', 'region', 'year'], how='left'), cols, kind, ccols))
            rs = rt.merge(rc, on=['crop', 'region', 'year'], how='inner')                # A5 stack: both models, same 5-PC budget
            r['A5'] = score(loyo(df0.merge(rs, on=['crop', 'region', 'year'], how='left'), cols, kind, tcols + ccols, standardise=True))
            eo = [c for c in feats.columns if c.split('_')[0] in w.IDX]
            hb = base.drop(columns=eo).merge(clear_feats[clear_feats.crop == crop][['crop', 'region', 'year'] + eo],
                                             on=['crop', 'region', 'year'], how='left')
            df3, cols3, _ = a0_frames(crop, k, hb, dd, s1f)
            r['A3'] = score(loyo(df3.merge(rh, on=['crop', 'region', 'year'], how='left'), cols3, kind, tcols))
            adopt = {a: bool(r[a]['r2'] >= r['A0']['r2'] + MARGIN and r[a]['mae_dry'] <= r['A0']['mae_dry']) for a in ('A1', 'A2', 'A3', 'A5')}
            best1 = max(('A1', 'A2'), key=lambda a: r[a]['r2'])
            g0, g3 = r['A0']['mse_by_year'], r['A3']['mse_by_year']
            gain = {yv: g0[yv] - g3[yv] for yv in g0}
            out[key] = {'A0 model': kind, 'arms': r, 'adopt': adopt,
                        'H1': adopt['A1'] or adopt['A2'], 'H2': bool(adopt['A3'] and r['A3']['r2'] >= r['A1']['r2']),
                        'H5': bool(adopt['A5'] and r['A5']['r2'] >= r[best1]['r2'] + MARGIN and r['A5']['mae_dry'] <= r[best1]['mae_dry']),
                        'best single': best1,
                        'H3': {'cloudiest_seasons': cloudiest,
                               'A3_mse_gain_cloudiest': float(np.mean([gain[v] for v in cloudiest if v in gain])),
                               'A3_mse_gain_rest': float(np.mean([gain[v] for v in gain if v not in cloudiest]))},
                        'cloudy_share_of_sample_fields': float(rh.shape[0] / max(rt.shape[0], 1))}
            check[key] = {'A0 r2': round(r['A0']['r2'], 4), 'all arms finite': all(np.isfinite(r[a]['r2']) for a in r)}
            w.log(key, 'A0 R2 %.3f' % r['A0']['r2'], '(synthetic: arms not reported)' if SYN else
                  {a: round(r[a]['r2'], 3) for a in r}, '' if SYN else adopt)
    if SYN:
        dref = json.load(open(os.path.join(RES, 'wp1_addendum_d.json')))
        for key, c in check.items():
            ref = dref.get(key, {}).get('first run (2018–2025)', {}).get('r2')
            c['Addendum D first run 2018-2025'] = None if ref is None else round(ref, 4)
        print(json.dumps(check, indent=1)); return
    json.dump(out, open(os.path.join(RES, 'wp1_addendum_f.json'), 'w'), indent=1, default=float)
    L = ['# WP1 Addendum F: in-season TerraMind and Clay in the regional harvest nowcast', '',
         'Registered 14 December 2026 ([wp1_addendum_f_complementarity_draft.md](wp1_addendum_f_complementarity_draft.md)). '
         'Leave-one-year-out over 2018–2025; R² of the yield anomaly out of sample; dry-year MAE (2018, 2020, 2022, 2025).', '',
         '| Crop, cutoff | A0 model | A0 | A1 TerraMind | A2 Clay | A3 hand-off | A5 stack | dry MAE A0 → A1 / A2 / A3 / A5 | adopted |',
         '|---|---|---|---|---|---|---|---|---|']
    for key, o in out.items():
        r = o['arms']; ad_ = ', '.join(a for a, v in o['adopt'].items() if v) or 'none'
        L.append(f"| {key} | {o['A0 model']} | {r['A0']['r2']:+.2f} | {r['A1']['r2']:+.2f} | {r['A2']['r2']:+.2f} | {r['A3']['r2']:+.2f} | {r['A5']['r2']:+.2f} | "
                 f"{r['A0']['mae_dry']:.2f} → {r['A1']['mae_dry']:.2f} / {r['A2']['mae_dry']:.2f} / {r['A3']['mae_dry']:.2f} / {r['A5']['mae_dry']:.2f} | {ad_} |")
    L += ['', f"**H1** (an in-season AI model helps): {'yes' if any(o['H1'] for o in out.values()) else 'no'}. "
              f"**H2** (hand-off helps): {'yes' if any(o['H2'] for o in out.values()) else 'no'}. "
              f"**H5** (stacking helps beyond the best single model): {'yes' if any(o['H5'] for o in out.values()) else 'no'}. "
              '**H3** (cloud is the mechanism, descriptive): see the JSON. **H4** needs farm-level data.', '']
    open(os.path.join(RES, 'wp1_addendum_f.md'), 'w').write('\n'.join(L))
    print('\n'.join(L))


if __name__ == '__main__':
    main()
