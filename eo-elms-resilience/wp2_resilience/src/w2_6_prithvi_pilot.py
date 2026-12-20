"""W2-6 Prithvi-EO-2.0 pilot (wp2_resilience/results/w2_6_prithvi_pilot_protocol.md, registered 20 December 2026).
Feasibility only: no label and no outcome is read.

Parcels: the 200 points of the TerraMind/OlmoEarth pilots (docs/colab/olmoearth_pilot_parcels.csv), square 10_2.
Seasons: 2018 (HLS-like only), 2020 and 2025 (HLS and HLS-like).
Frames: monthly cloud-masked per-pixel medians, April, May, June, July; UTM 30N, 30 m grid; float32.
  HLS     : Planetary Computer hls2-s30 (B02 B03 B04 B8A B11 B12) + hls2-l30 (B02 B03 B04 B05 B06 B07); Fmask bits 1-4
            (cloud, adjacent cloud, cloud shadow, snow/ice) removed; fill -9999 removed; values are reflectance x 10000.
  HLS-like: sentinel-2-l2a (same S2 bands, 'average' to 30 m; SCL 0, 3, 8, 9, 10 removed, nearest; baseline >= 04.00
            offset of 1000 removed) + landsat-c2-l2 from Landsat 8/9 only, as HLS L30 (blue green red nir08 swir16
            swir22; QA_PIXEL bits 0, 1, 3, 4, 5 removed; DN * 0.275 - 2000 = reflectance x 10000).
Chip: 224 x 224 pixels (6.72 km); the parcel point lies in pixel (120, 120), inside patch (7, 7), near its centre.
Model: TerraTorch terratorch_prithvi_eo_v2_300_tl, local checkpoint (sha256 checked at download), num_frames 4,
  config band means/std, non-finite -> 0 after standardising; temporal coords (year, day of year of the 15th);
  location coords (parcel lat, lon). Field embedding = last-layer token of patch (7, 7), mean over the 4 frames (1,024-d).
Measures: as the protocol (time, non-finite, identity across seasons, HLS vs HLS-like agreement, token sharing, cost).

Usage   (unset PROJ_LIB PROJ_DATA GDAL_DATA) .venv-fm/bin/python wp2_resilience/src/w2_6_prithvi_pilot.py
Output  shared/data/embeddings/prithvi_pilot/*.parquet (private); wp2_resilience/results/w2_6_prithvi_pilot.md, .json
"""
import json, os, time, warnings
import numpy as np, pandas as pd, pyproj, torch

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
OUT = os.path.join(ROOT, 'shared', 'data', 'embeddings', 'prithvi_pilot')
RES_DIR = os.path.join(ROOT, 'wp2_resilience', 'results')
CKPT = os.path.join(ROOT, 'shared', 'weights', 'prithvi_eo2_300m_tl', 'Prithvi_EO_V2_300M_TL.pt')
CFG = json.load(open(os.path.join(ROOT, 'shared', 'weights', 'prithvi_eo2_300m_tl', 'config.json')))['pretrained_cfg']
STAC = 'https://planetarycomputer.microsoft.com/api/stac/v1'
CRS, R, CHIP, OFF, PATCH = 'EPSG:32630', 30, 224, 120, 16
MONTHS = [4, 5, 6, 7]
PLAN = {2018: ['hlslike'], 2020: ['hls', 'hlslike'], 2025: ['hls', 'hlslike']}
S2_B = ['B02', 'B03', 'B04', 'B8A', 'B11', 'B12']
L30_B = ['B02', 'B03', 'B04', 'B05', 'B06', 'B07']
LC2_B = ['blue', 'green', 'red', 'nir08', 'swir16', 'swir22']
TO_UTM = pyproj.Transformer.from_crs('EPSG:4326', CRS, always_xy=True)
TO_LL = pyproj.Transformer.from_crs(CRS, 'EPSG:4326', always_xy=True)
os.environ.update(GDAL_HTTP_MAX_RETRY='6', GDAL_HTTP_RETRY_DELAY='3', GDAL_HTTP_TIMEOUT='120', GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR')
torch.set_num_threads(4)


def log(*a):
    print(time.strftime('%Y-%m-%d %H:%M:%S'), *a, flush=True)


def sign(items):
    import planetary_computer as pc, planetary_computer.sas as sas
    for k, t in list(sas.TOKEN_CACHE.items()):
        if t.ttl() < 1200:
            del sas.TOKEN_CACHE[k]
    return [pc.sign(it) for it in items]


def search(coll, bbox, dt, query=None):
    import pystac_client
    cat = pystac_client.Client.open(STAC)
    for a in range(5):
        try:
            return list(cat.search(collections=[coll], bbox=bbox, datetime=dt, query=query).item_collection())
        except Exception:
            if a == 4: raise
            time.sleep(10 * (a + 1))


def month_dt(y, m):
    end = pd.Timestamp(y, m, 1) + pd.offsets.MonthEnd(0)
    return f'{y}-{m:02d}-01/{end.date().isoformat()}'


def masks(items, gb, mask_fn, mask_band):
    """Clear-observation mask [obs, H, W] of one collection (dates grouped by solar day)."""
    import odc.stac
    q = odc.stac.load(sign(items), bands=[mask_band], geobox=gb, groupby='solar_day', resampling='nearest', pool=4)
    times = q.time.values; ok = mask_fn(q[mask_band].values, times); del q
    return times, ok


def band_obs(items, band, gb, times, ok, scale_fn, resampling):
    import odc.stac
    ds = odc.stac.load(sign(items), bands=[band], geobox=gb, groupby='solar_day', resampling=resampling, pool=4)
    assert (ds.time.values == times).all(), 'dates differ between bands'
    v = ds[band].values.astype('float32'); del ds
    return np.where(ok, scale_fn(v, times), np.nan).astype('float32')


def fmask_ok(v, t):
    v = v.astype('int64')
    return (v != 255) & ((v >> 1) & 0b1111 == 0)


def scl_ok(v, t):
    return ~np.isin(v, [0, 3, 8, 9, 10])


def qa_ok(v, t):
    v = v.astype('int64')
    return (v & 0b111011) == 0                       # bits 0 fill, 1 dilated cloud, 3 cloud, 4 shadow, 5 snow


def frame(route, y, m, gb, bbox):
    """One monthly frame [6, H, W]: per band, clear observations of both collections pooled, per-pixel median."""
    dt = month_dt(y, m)
    if route == 'hls':
        s30 = search('hls2-s30', bbox, dt); l30 = search('hls2-l30', bbox, dt)
        meta = dict(s30=len(s30), l30=len(l30))
        hls = lambda v, t: np.where(v == -9999, np.nan, v)
        src = [(s30, S2_B, fmask_ok, 'Fmask', hls, 'nearest'), (l30, L30_B, fmask_ok, 'Fmask', hls, 'nearest')]
    else:
        s2 = search('sentinel-2-l2a', bbox, dt)
        lc = search('landsat-c2-l2', bbox, dt, query={'platform': {'in': ['landsat-8', 'landsat-9']}})
        meta = dict(s2=len(s2), landsat=len(lc))
        off = {}
        for it in s2:
            d = it.datetime.date().isoformat()
            off[d] = max(off.get(d, 0), 1000 if float(it.properties.get('s2:processing_baseline', '0')) >= 4 else 0)
        s2fn = lambda v, t: np.where(v > 0, np.clip(v - np.array([off[pd.Timestamp(x).date().isoformat()] for x in t], 'float32')[:, None, None], 0, None), np.nan)
        lcfn = lambda v, t: np.where(v > 0, v * 0.275 - 2000.0, np.nan)
        src = [(s2, S2_B, scl_ok, 'SCL', s2fn, 'average'), (lc, LC2_B, qa_ok, 'qa_pixel', lcfn, 'nearest')]
    src = [s for s in src if s[0]]
    M = [masks(it, gb, mf, mb) for it, _, mf, mb, _, _ in src]
    out = np.full((6,) + gb.shape, np.nan, 'float32')
    for k in range(6):
        a = np.concatenate([band_obs(it, bands[k], gb, t, ok, fn, rs) for (it, bands, _, _, fn, rs), (t, ok) in zip(src, M)], 0) if src else None
        if a is not None:
            with warnings.catch_warnings():
                warnings.simplefilter('ignore', RuntimeWarning); out[k] = np.nanmedian(a, axis=0)
        del a
    meta['obs_days'] = int(sum(len(t) for t, _ in M))
    return out, meta


def model():
    from terratorch.registry import BACKBONE_REGISTRY
    m = BACKBONE_REGISTRY.build('terratorch_prithvi_eo_v2_300_tl', pretrained=True, ckpt_path=CKPT, num_frames=4)
    return m.eval()


def main():
    from odc.geo.geobox import GeoBox
    os.makedirs(OUT, exist_ok=True)
    P = pd.read_csv(os.path.join(ROOT, 'docs', 'colab', 'olmoearth_pilot_parcels.csv'))
    ux, uy = TO_UTM.transform(P.lon.values, P.lat.values)
    P['col0'] = np.floor(ux / R) * R - OFF * R                     # chip left edge; point in pixel column 120
    P['row0'] = np.floor(uy / R) * R + (OFF + 1) * R               # chip top edge; point in pixel row 120
    x0, x1 = P.col0.min(), P.col0.max() + CHIP * R
    y0, y1 = P.row0.min() - CHIP * R, P.row0.max()
    gb = GeoBox.from_bbox((x0, y0, x1, y1), crs=CRS, resolution=R)
    lo, la = TO_LL.transform([x0, x1, x0, x1], [y0, y0, y1, y1]); bbox = [min(lo), min(la), max(lo), max(la)]
    ox, oy = gb.affine.c, gb.affine.f
    log('pilot area', gb.shape, 'pixels at 30 m;', len(P), 'parcels')
    mean, sd = np.array(CFG['mean'], 'float32'), np.array(CFG['std'], 'float32')
    M = model(); log('model loaded')
    info = {'frames': {}, 'embed_s_per_chip': [], 'nonfinite_embeddings': 0}
    for y, routes in PLAN.items():
        for route in routes:
            f = os.path.join(OUT, f'{route}_{y}.parquet')
            if os.path.exists(f):
                log('skip existing', route, y); continue
            t0 = time.time(); F = []
            for mth in MONTHS:
                a, meta = frame(route, y, mth, gb, bbox); F.append(a)
                info['frames'][f'{route}_{y}_{mth}'] = dict(meta, nan_share=float(np.isnan(a).any(0).mean()))
                log(route, y, mth, meta, 'no clear obs share', round(info['frames'][f'{route}_{y}_{mth}']['nan_share'], 3))
            F = np.stack(F, 1)                                      # [6, 4, H, W]
            fetch_s = time.time() - t0
            E, Q = [], []
            for i in range(0, len(P), 8):
                b = P.iloc[i:i + 8]; X = []
                for _, p in b.iterrows():
                    c0 = int(round((p.col0 - ox) / R)); r0 = int(round((oy - p.row0) / R))
                    ch = F[:, :, r0:r0 + CHIP, c0:c0 + CHIP]; assert ch.shape == (6, 4, CHIP, CHIP), ch.shape
                    Q.append(float(np.isnan(ch[:, :, OFF, OFF]).any()))
                    X.append(ch)
                X = (np.stack(X) - mean[None, :, None, None, None]) / sd[None, :, None, None, None]
                X[~np.isfinite(X)] = 0
                tc = torch.tensor([[[y, pd.Timestamp(y, mth, 15).dayofyear] for mth in MONTHS]] * len(b), dtype=torch.float32)
                lc = torch.tensor(b[['lat', 'lon']].values, dtype=torch.float32)
                t1 = time.time()
                with torch.no_grad():
                    z = M.forward_features(torch.from_numpy(np.ascontiguousarray(X, 'float32')), tc, lc)[-1]
                info['embed_s_per_chip'].append((time.time() - t1) / len(b))
                g = CHIP // PATCH; tok = 7 * g + 7
                e = torch.stack([z[:, 1 + t * g * g + tok] for t in range(4)], 1).mean(1).numpy()
                info['nonfinite_embeddings'] += int((~np.isfinite(e)).any(1).sum())
                E.append(e)
            E = np.concatenate(E)
            df = pd.DataFrame(E, columns=[f'p{k:04d}' for k in range(E.shape[1])]); df.insert(0, 'parcref', P.parcref.values)
            df['point_pixel_no_clear_any_frame'] = Q
            df.to_parquet(f)
            info.setdefault('fetch_s', {})[f'{route}_{y}'] = round(fetch_s, 1)
            log('done', route, y, 'fetch', round(fetch_s), 's; embed', round(float(np.mean(info['embed_s_per_chip'])), 2), 's per chip')
            json.dump(info, open(os.path.join(OUT, 'run_info.json'), 'w'), indent=1)
    summarise(P, gb, info)
    log('DONE')


def cos(a, b):
    a = a / np.linalg.norm(a, axis=1, keepdims=True); b = b / np.linalg.norm(b, axis=1, keepdims=True)
    return (a * b).sum(1)


def summarise(P, gb, info):
    info = json.load(open(os.path.join(OUT, 'run_info.json'))) if os.path.exists(os.path.join(OUT, 'run_info.json')) else info
    L = lambda r, y: pd.read_parquet(os.path.join(OUT, f'{r}_{y}.parquet')).set_index('parcref').loc[P.parcref].filter(like='p0').values
    rng = np.random.default_rng(0); perm = rng.permutation(len(P))
    while (perm == np.arange(len(P))).any():
        perm = rng.permutation(len(P))
    pair = lambda a, b: dict(same=float(np.median(cos(a, b))), random=float(np.median(cos(a, b[perm]))),
                             share_same_above_random_median=float((cos(a, b) > np.median(cos(a, b[perm]))).mean()))
    o = {'identity': {}, 'route_agreement': {}}
    o['identity']['hls 2020 vs 2025'] = pair(L('hls', 2020), L('hls', 2025))
    o['identity']['hlslike 2018 vs 2025'] = pair(L('hlslike', 2018), L('hlslike', 2025))
    o['identity']['hlslike 2020 vs 2025'] = pair(L('hlslike', 2020), L('hlslike', 2025))
    for y in (2020, 2025):
        o['route_agreement'][f'{y} hls vs hlslike'] = pair(L('hls', y), L('hlslike', y))
    ux, uy = TO_UTM.transform(P.lon.values, P.lat.values)
    cx = P.col0.values + (7 * PATCH) * R; cy = P.row0.values - (7 * PATCH) * R      # token cell of each parcel's chip
    share = [float(((ux >= cx[i]) & (ux < cx[i] + PATCH * R) & (uy <= cy[i]) & (uy > cy[i] - PATCH * R)).sum() > 1) for i in range(len(P))]
    o['token_sharing_share'] = float(np.mean(share))
    o['embed_s_per_chip_median'] = float(np.median(info['embed_s_per_chip']))
    o['nonfinite_embeddings'] = info['nonfinite_embeddings']
    o['fetch_s'] = info['fetch_s']; o['frames'] = info['frames']
    area_km2 = gb.shape[0] * gb.shape[1] * (R / 1000) ** 2
    o['pilot_area_km2'] = area_km2
    # cost projection: tiled 6.72 km chips; fetch cost per km2 per route-season measured here
    pan = pd.read_parquet(os.path.join(ROOT, 'shared', 'data', 'parcels', 'parcel_panel.parquet'), columns=['parcref', 'x', 'y'])
    w2 = pd.read_parquet(os.path.join(RES_DIR, 'parcel_resilience.parquet'), columns=['parcref']).drop_duplicates()
    pan = pan[pan.parcref.isin(w2.parcref)]
    side = CHIP * R
    n_leg = int(pd.MultiIndex.from_arrays([np.floor(pan.x / side), np.floor(pan.y / side)]).nunique())
    wf = pd.read_parquet(os.path.join(ROOT, 'shared', 'data', 'parcels', 'wp1_f_sample.parquet'), columns=['year', 'lon', 'lat'])
    fx, fy = TO_UTM.transform(wf.lon.values, wf.lat.values)
    n_f = int(pd.MultiIndex.from_arrays([wf.year.values, np.floor(fx / side), np.floor(fy / side)]).nunique())
    per_km2 = {k: v / area_km2 for k, v in o['fetch_s'].items()}
    f_hls = np.median([v for k, v in per_km2.items() if k.startswith('hls_')]); f_like = np.median([v for k, v in per_km2.items() if k.startswith('hlslike_')])
    chip_km2 = (side / 1000) ** 2; e = o['embed_s_per_chip_median']
    o['projection'] = {
        'legacy_chips_per_season': n_leg, 'legacy_seasons': 9,
        'legacy_hours_hlslike_all_years': round(n_leg * 9 * (chip_km2 * f_like + e) / 3600, 1),
        'legacy_hours_hls_2020_2025_plus_hlslike_2017_2019': round(n_leg * (6 * (chip_km2 * f_hls + e) + 3 * (chip_km2 * f_like + e)) / 3600, 1),
        'addendum_f_chip_seasons': n_f, 'addendum_f_hours_per_cutoff_hls_route': round(n_f * (chip_km2 * f_hls + e) / 3600, 1),
        'note': 'fetch scaled by area from the pilot (one region, one machine); sequential; excludes overlap savings and network variation'}
    json.dump(o, open(os.path.join(RES_DIR, 'w2_6_prithvi_pilot.json'), 'w'), indent=1)
    f3 = lambda v: f'{v:.3f}'
    T = ['# W2-6: Prithvi-EO-2.0 pilot (feasibility; no labels or outcomes read)', '',
         'Run of [w2_6_prithvi_pilot_protocol.md](w2_6_prithvi_pilot_protocol.md). 200 pilot parcels (square 10_2), monthly frames April–July, 30 m, 1,024-d field token (480 m cell), mean over frames.', '',
         '| Comparison | same-field cosine (median) | random-pair cosine (median) | share of fields above random median |', '|---|---|---|---|']
    for grp in ('identity', 'route_agreement'):
        for k, v in o[grp].items():
            T.append(f'| {k} | {f3(v["same"])} | {f3(v["random"])} | {f3(v["share_same_above_random_median"])} |')
    T += ['', f'- Embedding time: {o["embed_s_per_chip_median"]:.2f} s per chip-season (4 frames, CPU, 4 threads); non-finite embeddings: {o["nonfinite_embeddings"]}.',
          f'- Imagery time per route-season over the pilot area ({area_km2:,.0f} km²): ' + '; '.join(f'{k} {v/60:.0f} min' for k, v in o['fetch_s'].items()) + '.',
          f'- Share of pilot parcels whose 480 m token cell holds another pilot parcel: {o["token_sharing_share"]:.3f} (pilot points are sparse; real parcel density is far higher).',
          '- Share of pixels with no clear observation, per frame: ' + '; '.join(f'{k} {v["nan_share"]:.2f}' for k, v in o['frames'].items()) + '.', '',
          '## Cost projection (rough, sequential, this laptop)', '']
    for k, v in o['projection'].items():
        T.append(f'- {k}: {v}')
    open(os.path.join(RES_DIR, 'w2_6_prithvi_pilot.md'), 'w').write('\n'.join(T) + '\n')


if __name__ == '__main__':
    main()
