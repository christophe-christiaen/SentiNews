"""W2-7 shared Prithvi-EO-2.0 imagery pass (wp2_resilience/results/w2_7_prithvi_legacy_protocol.md, registered
21 December 2026) and the Addendum F Prithvi arm's frames (wp1_regional_signal/results/
wp1_addendum_f_prithvi_amendment_draft.md, registered the same day). Recorded in the W2-7 record before it runs.

Tiles   England in 6.72 km chips: 224 x 224 pixels at 30 m, EPSG:32630, grid aligned to multiples of 6,720 m; the 2,879
        tiles holding at least one of the 381,400 W2 parcels (wp2_resilience/results/parcel_resilience.parquet). Every
        Addendum F field (shared/data/parcels/wp1_f_sample.parquet) falls inside them. Tile order: a fixed random
        permutation (seed 7); "the first 50 tiles" are the first 50 of it.
Route   HLS-like for every season 2017-2025, exactly as the W2-6 pilot (its search, masks, scaling and band functions are
        imported unchanged from w2_6_prithvi_pilot.py): Sentinel-2 L2A (10 bands' 6 HLS bands averaged to 30 m, SCL 0,
        3, 8, 9, 10 removed, baseline >= 04.00 offset removed) + Landsat 8/9 C2 L2 (QA bits 0, 1, 3, 4, 5 removed),
        dates grouped by solar day, clear observations of both collections pooled per band.
Fetch   ONE read per tile-season: scenes 1 April-31 August. From those in-memory observations three frame sets are built,
        each frame an exact per-pixel nanmedian over the observations dated inside its window, float32:
          a  W2-7: calendar months April, May, June, July (as the pilot); every tile-season
          b  Addendum F, cutoff 15 July: 15 April-15 July (92 days) in four windows
          c  Addendum F, cutoff 31 August: 15 April-31 August (139 days) in four windows
        b and c only for tile-seasons holding Addendum F fields of that season. Window k covers day offsets
        [round(k N / 4), round((k + 1) N / 4)) from 15 April (Python round), as registered.
Cache   shared/data/cache/prithvi_hls/{season}/{tile}.npz, np.savez_compressed (lossless), frames float32 [6, 4, 224, 224]
        and per-band clear-observation counts uint16, per set. A tile-season with a cache file is never fetched again.
        Guard: when free disk falls below 60 GB caching stops (embedding continues); the tile is written to
        cache_stopped.txt and the log.
Model   Prithvi-EO-2.0-300M-TL as the pilot (local checkpoint, sha256 checked at download; config band means and SDs;
        non-finite -> 0 after standardising; float32). One forward pass per tile-season and set. Time coordinates:
        (year, day of year of the 15th) for a; (year, day of year of the window midpoint) for b and c. Location
        coordinates: the tile centre (one forward pass per tile, as the registered cost assumes; recorded as a choice).
Field   last-layer token of the 16-pixel patch holding the parcel point, mean over the 4 frames (1,024-d).
Output  shared/data/embeddings/prithvi/{a,b,c}/{season}/{tile}.parquet: parcref, token, no_clear (as the pilot: the point
        pixel is missing in some band of some frame), p0000-p1023. a: W2 parcels; b, c: the Addendum F fields of that season.
        Run information per tile-season in shared/data/embeddings/prithvi/run_info.jsonl (private).
Check   --check (with --tiles 50): for every b and c tile-season, each of its 4 frames is rebuilt from a separate fetch of
        that window alone and compared pixel for pixel (values and counts, NaN = NaN); any difference stops the run.
        Writes wp2_resilience/results/w2_7_check.md / .json (time, cache size, projection, equality).

Usage   (unset PROJ_LIB PROJ_DATA GDAL_DATA) .venv-fm/bin/python wp2_resilience/src/w2_7_prithvi_extract.py
            [--tiles 50] [--check] [--workers 2 --worker 0]
"""
import argparse, json, os, shutil, sys, time, warnings
import numpy as np, pandas as pd, pyproj, torch

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import w2_6_prithvi_pilot as pil                                   # registered pilot functions, unchanged

ROOT = pil.ROOT
CACHE = os.path.join(ROOT, 'shared', 'data', 'cache', 'prithvi_hls')
EMB = os.path.join(ROOT, 'shared', 'data', 'embeddings', 'prithvi')
RES = os.path.join(ROOT, 'wp2_resilience', 'results')
CRS, R, CHIP, PATCH, T = pil.CRS, pil.R, pil.CHIP, pil.PATCH, 6720
G = CHIP // PATCH                                                  # 14 tokens a side
SEASONS = list(range(2017, 2026))
MIN_FREE_GB = 60
BNG_UTM = pyproj.Transformer.from_crs('EPSG:27700', CRS, always_xy=True)
log = pil.log


# ---------------------------------------------------------------- parcels and tiles
def place(df, ux, uy):
    tx = np.floor(ux / T).astype(int); ty = np.floor(uy / T).astype(int)
    col = np.floor((ux - tx * T) / R).astype(int); row = np.floor(((ty + 1) * T - uy) / R).astype(int)
    assert ((col >= 0) & (col < CHIP) & (row >= 0) & (row < CHIP)).all()
    return df.assign(tx=tx, ty=ty, col=col, row=row, token=(row // PATCH) * G + col // PATCH)


def parcels():
    w = pd.read_parquet(os.path.join(RES, 'parcel_resilience.parquet'), columns=['parcref', 'x', 'y'])
    w = place(w[['parcref']], *BNG_UTM.transform(w.x.values, w.y.values))
    f = pd.read_parquet(os.path.join(ROOT, 'shared', 'data', 'parcels', 'wp1_f_sample.parquet'), columns=['parcref', 'year', 'lon', 'lat'])
    f = place(f[['parcref', 'year']], *pil.TO_UTM.transform(f.lon.values, f.lat.values))
    tiles = sorted(set(zip(w.tx, w.ty)))
    assert len(tiles) == 2879 and not set(zip(f.tx, f.ty)) - set(tiles), 'tile set differs from the registered count'
    order = [tiles[i] for i in np.random.default_rng(7).permutation(len(tiles))]
    return w, f, order


# ---------------------------------------------------------------- windows
def windows(y):
    a = [(pd.Timestamp(y, m, 1), pd.Timestamp(y, m, 1) + pd.offsets.MonthEnd(0)) for m in pil.MONTHS]
    out = {'a': a}
    for s, end in (('b', pd.Timestamp(y, 7, 15)), ('c', pd.Timestamp(y, 8, 31))):
        d0 = pd.Timestamp(y, 4, 15); n = (end - d0).days + 1
        b = [round(k * n / 4) for k in range(5)]
        out[s] = [(d0 + pd.Timedelta(days=b[k]), d0 + pd.Timedelta(days=b[k + 1] - 1)) for k in range(4)]
    assert all(len(v) == 4 for v in out.values())
    return out


def tcoords(y, s, W):
    if s == 'a':
        return [[y, pd.Timestamp(y, m, 15).dayofyear] for m in pil.MONTHS]
    return [[y, w0.dayofyear + ((w1 - w0).days) / 2] for w0, w1 in W]


# ---------------------------------------------------------------- imagery
def geobox(tx, ty):
    from odc.geo.geobox import GeoBox
    gb = GeoBox.from_bbox((tx * T, ty * T, (tx + 1) * T, (ty + 1) * T), crs=CRS, resolution=R)
    assert gb.shape == (CHIP, CHIP)
    lo, la = pil.TO_LL.transform([tx * T, (tx + 1) * T] * 2, [ty * T] * 2 + [(ty + 1) * T] * 2)
    return gb, [min(lo), min(la), max(lo), max(la)]


def observations(y, d0, d1, gb, bbox, tries=5):
    """Retries the whole read (fresh search and signing) after a transient read error; values unaffected."""
    k = 0                                                          # transient failures only; corrupt files do not count
    while True:
        try:
            return _observations(y, d0, d1, gb, bbox)
        except Exception as e:
            if corrupt(e):
                continue                                           # scene dropped, read again at once
            k += 1
            if k == tries:
                raise
            log('read error, retry', k, type(e).__name__, str(e)[:120]); time.sleep(30 * k)


BAD_F = os.path.join(EMB, 'corrupt_assets.txt')


def bad():
    return set(open(BAD_F).read().split()) if os.path.exists(BAD_F) else set()


def corrupt(e):
    """A file is recorded as corrupt when the connection works (its first bytes can be read) and either (1) it does not
    begin with a TIFF header, or (2) a full read of its first band on a fresh signed URL fails. Every scene with a
    recorded file is then dropped whole, in every fetch, the check's included."""
    import re, requests, rasterio, planetary_computer as pc
    txt, x = '', e
    while x is not None and len(txt) < 20000:
        txt += ' ' + str(x); x = x.__cause__ or x.__context__
    m = re.search(r'https://[^?\'"\s]+\.(?:TIF|tif)', txt)
    if not m:
        return False
    href = m.group(0)
    try:
        r = requests.get(pc.sign(href), headers={'Range': 'bytes=0-3'}, timeout=60)
    except Exception:
        return False
    if r.status_code not in (200, 206):
        return False
    why = None
    if r.content[:4] not in (b'II*\x00', b'MM\x00*'):
        why = 'not a GeoTIFF'
    else:
        try:
            with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR'), rasterio.open(pc.sign(href)) as d:
                d.read(1)
        except Exception as e2:
            why = 'full read fails: ' + str(e2)[:80]
    if why:
        open(BAD_F, 'a').write(href + '\n'); log('CORRUPT FILE recorded (' + why + '), scene dropped:', href); return True
    return False


def drop_bad(items):
    """Scenes with a recorded corrupt file: if every such file has a verified Earth Engine replacement
    (w2_7_gee_replace.py), the local copy is read in its place; otherwise the scene is dropped whole."""
    B = bad()
    rf = os.path.join(EMB, 'replacements.json')
    rep = json.load(open(rf)) if os.path.exists(rf) else {}
    out = []
    for it in items:
        hit = [k for k, a in it.assets.items() if a.href.split('?')[0] in B]
        if not hit:
            out.append(it); continue
        if all(it.assets[k].href.split('?')[0] in rep for k in hit):
            it = it.clone()
            for k in hit:
                it.assets[k].href = 'file://' + os.path.join(ROOT, rep[it.assets[k].href.split('?')[0]]['path'])
            out.append(it)
    return out


def _observations(y, d0, d1, gb, bbox):
    """Clear observations dated d0..d1 (inclusive): dates [n] and values [6, n, H, W], both collections pooled,
    built with the pilot's functions exactly as pil.frame does for one month."""
    dt = f'{d0.date().isoformat()}/{d1.date().isoformat()}'
    s2 = drop_bad(pil.search('sentinel-2-l2a', bbox, dt))
    lc = drop_bad(pil.search('landsat-c2-l2', bbox, dt, query={'platform': {'in': ['landsat-8', 'landsat-9']}}))
    off = {}
    for it in s2:
        d = it.datetime.date().isoformat()
        off[d] = max(off.get(d, 0), 1000 if float(it.properties.get('s2:processing_baseline', '0')) >= 4 else 0)
    s2fn = lambda v, t: np.where(v > 0, np.clip(v - np.array([off[pd.Timestamp(x).date().isoformat()] for x in t], 'float32')[:, None, None], 0, None), np.nan)
    lcfn = lambda v, t: np.where(v > 0, v * 0.275 - 2000.0, np.nan)
    src = [s for s in [(s2, pil.S2_B, pil.scl_ok, 'SCL', s2fn, 'average'), (lc, pil.LC2_B, pil.qa_ok, 'qa_pixel', lcfn, 'nearest')] if s[0]]
    M = [pil.masks(it, gb, mf, mb) for it, _, mf, mb, _, _ in src]
    dates = np.concatenate([t for t, _ in M]).astype('datetime64[D]') if src else np.array([], 'datetime64[D]')
    V = np.full((6, len(dates)) + gb.shape, np.nan, 'float32')
    for k in range(6):
        if src:
            V[k] = np.concatenate([pil.band_obs(it, bands[k], gb, t, ok, fn, rs) for (it, bands, _, _, fn, rs), (t, ok) in zip(src, M)], 0)
    return dates, V, dict(s2=len(s2), landsat=len(lc), obs_days=int(len(dates)))


def frames(dates, V, W):
    """[6, 4, H, W] float32 per-pixel nanmedians and [6, 4, H, W] uint16 clear counts over each window's dates."""
    F = np.full((6, 4) + V.shape[2:], np.nan, 'float32'); C = np.zeros((6, 4) + V.shape[2:], 'uint16')
    for j, (w0, w1) in enumerate(W):
        sel = (dates >= np.datetime64(w0.date())) & (dates <= np.datetime64(w1.date()))
        if sel.any():
            v = V[:, sel]
            with warnings.catch_warnings():
                warnings.simplefilter('ignore', RuntimeWarning); F[:, j] = np.nanmedian(v, axis=1)
            C[:, j] = np.isfinite(v).sum(1)
    return F, C


# ---------------------------------------------------------------- model
def embed(M, F, y, s, W, tx, ty, mean, sd):
    X = (F[None] - mean[None, :, None, None, None]) / sd[None, :, None, None, None]
    X[~np.isfinite(X)] = 0
    lon, lat = pil.TO_LL.transform((tx + 0.5) * T, (ty + 0.5) * T)
    tc = torch.tensor([tcoords(y, s, W)], dtype=torch.float32); lc = torch.tensor([[lat, lon]], dtype=torch.float32)
    with torch.no_grad():
        z = M.forward_features(torch.from_numpy(np.ascontiguousarray(X, 'float32')), tc, lc)[-1]
    Z = z[0, 1:].reshape(4, G * G, -1).mean(0).numpy()          # [196, 1024]: token mean over the 4 frames
    return Z


def write_emb(path, P, Z, F):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    E = Z[P.token.values]
    df = pd.DataFrame(E, columns=[f'p{k:04d}' for k in range(E.shape[1])])
    df.insert(0, 'no_clear', np.isnan(F[:, :, P.row.values, P.col.values]).any((0, 1)))
    df.insert(0, 'token', P.token.values); df.insert(0, 'parcref', P.parcref.values)
    tmp = path + '.tmp'; df.to_parquet(tmp); os.replace(tmp, path)
    return int((~np.isfinite(E)).any(1).sum())


# ---------------------------------------------------------------- run
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--tiles', type=int, default=None); ap.add_argument('--check', action='store_true')
    ap.add_argument('--workers', type=int, default=1); ap.add_argument('--worker', type=int, default=0)
    a = ap.parse_args()
    w, f, order = parcels()
    order = order[:a.tiles] if a.tiles else order
    tasks = [(y, t) for t in order for y in SEASONS][a.worker::a.workers]
    log('tiles', len(order), 'tile-seasons for this worker', len(tasks), 'check' if a.check else '')
    wg = {k: g for k, g in w.groupby(['tx', 'ty'])}; fg = {k: g for k, g in f.groupby(['tx', 'ty', 'year'])}
    mean, sd = np.array(pil.CFG['mean'], 'float32'), np.array(pil.CFG['std'], 'float32')
    M = pil.model(); log('model loaded')
    os.makedirs(EMB, exist_ok=True)
    caching = shutil.disk_usage(ROOT).free / 1e9 >= MIN_FREE_GB
    checks = []
    for i, (y, (tx, ty)) in enumerate(tasks):
        tile = f'{tx}_{ty}'; W = windows(y); af = fg.get((tx, ty, y))
        sets = ['a'] + (['b', 'c'] if af is not None else [])
        outs = {s: os.path.join(EMB, s, str(y), f'{tile}.parquet') for s in sets}
        if all(os.path.exists(p) for p in outs.values()):
            continue
        cf = os.path.join(CACHE, str(y), f'{tile}.npz'); info = dict(season=y, tile=tile, sets=sets)
        t0 = time.time()
        if os.path.exists(cf):
            z = np.load(cf); FR = {s: (z[s], z[s + '_n']) for s in sets}; info['from_cache'] = True
        else:
            gb, bbox = geobox(tx, ty)
            dates, V, meta = observations(y, pd.Timestamp(y, 4, 1), pd.Timestamp(y, 8, 31), gb, bbox); info.update(meta)
            FR = {s: frames(dates, V, W[s]) for s in sets}; del V
            if a.check and af is not None:
                for s in ('b', 'c'):
                    for j, (w0, w1) in enumerate(W[s]):
                        d2, V2, _ = observations(y, w0, w1, gb, bbox)
                        F2, C2 = frames(d2, V2, [(w0, w1)]); del V2
                        same = bool(np.array_equal(F2[:, 0], FR[s][0][:, j], equal_nan=True) and np.array_equal(C2[:, 0], FR[s][1][:, j]))
                        checks.append(dict(season=y, tile=tile, set=s, window=j, same=same))
                        open(os.path.join(EMB, 'check.jsonl'), 'a').write(json.dumps(checks[-1]) + '\n')
                        if not same:
                            log('CHECK FAILED', y, tile, s, j); json.dump(checks, open(os.path.join(RES, 'w2_7_check_failed.json'), 'w'), indent=1)
                            sys.exit(2)
            if caching and shutil.disk_usage(ROOT).free / 1e9 < MIN_FREE_GB:
                caching = False; log('CACHE STOPPED: free disk below', MIN_FREE_GB, 'GB at', y, tile)
                open(os.path.join(EMB, 'cache_stopped.txt'), 'a').write(f'{y} {tile}\n')
            if caching:
                os.makedirs(os.path.dirname(cf), exist_ok=True)
                tmp = cf[:-4] + '.tmp.npz'
                np.savez_compressed(tmp, **{k: v for s in sets for k, v in ((s, FR[s][0]), (s + '_n', FR[s][1]))})
                os.replace(tmp, cf); info['cache_bytes'] = os.path.getsize(cf)
        info['fetch_s'] = round(time.time() - t0, 1)
        info['nonfinite'] = 0; info['embed_s'] = {}
        for s in sets:
            P = wg[(tx, ty)] if s == 'a' else af
            t1 = time.time(); Z = embed(M, FR[s][0], y, s, W[s], tx, ty, mean, sd)
            info['embed_s'][s] = round(time.time() - t1, 2)
            info['nonfinite'] += write_emb(outs[s], P, Z, FR[s][0])
            info[f'no_clear_point_{s}'] = np.isnan(FR[s][0][:, :, P.row.values, P.col.values]).any(0).mean(1).round(4).tolist()
            info[f'obs_per_frame_{s}'] = [float(np.median(FR[s][1][:, j].max(0))) for j in range(4)]
        info['n_w2'] = int(len(wg[(tx, ty)])); info['n_af'] = 0 if af is None else int(len(af))
        open(os.path.join(EMB, 'run_info.jsonl'), 'a').write(json.dumps(info) + '\n')
        log(i + 1, '/', len(tasks), y, tile, 'fetch', info['fetch_s'], 's embed', info['embed_s'], 'cache MB',
            round(info.get('cache_bytes', 0) / 1e6, 1))
    if a.check:
        report(order, [json.loads(l) for l in open(os.path.join(EMB, 'check.jsonl'))])
    log('DONE')


def report(order, checks):
    R_ = [json.loads(l) for l in open(os.path.join(EMB, 'run_info.jsonl'))]
    tiles = {f'{tx}_{ty}' for tx, ty in order}; R_ = [r for r in R_ if r['tile'] in tiles and not r.get('from_cache')]
    fetch = float(np.median([r['fetch_s'] for r in R_])); emb = float(np.median([sum(r['embed_s'].values()) for r in R_]))
    ca = [r['cache_bytes'] for r in R_ if 'cache_bytes' in r and r['sets'] == ['a']]
    cabc = [r['cache_bytes'] for r in R_ if 'cache_bytes' in r and r['sets'] != ['a']]
    n_af = 13224; n_all = 2879 * len(SEASONS)
    proj_gb = (np.mean(ca) * (n_all - n_af) + np.mean(cabc) * n_af) / 1e9 if ca and cabc else None
    proj_h = (np.mean([r['fetch_s'] for r in R_]) * n_all + np.mean([sum(r['embed_s'].values()) for r in R_]) * n_all) / 3600
    o = dict(tile_seasons=len(R_), median_fetch_s=fetch, median_embed_s=emb, projected_cache_gb=proj_gb,
             projected_hours_one_worker=proj_h, checks=len(checks), all_same=all(c['same'] for c in checks),
             nonfinite=int(sum(r['nonfinite'] for r in R_)))
    json.dump(o, open(os.path.join(RES, 'w2_7_check.json'), 'w'), indent=1)
    L = ['# W2-7 50-tile check', '', 'Run of the order of work in [w2_7_prithvi_legacy_protocol.md](w2_7_prithvi_legacy_protocol.md); '
         'feasibility only, no stress index or outcome read.', '',
         f'- Tile-seasons processed: {len(R_)}', f'- Median fetch {fetch:.1f} s, median embedding {emb:.1f} s per tile-season',
         f'- Projected one-worker time for all {n_all:,} tile-seasons: {proj_h:.0f} h',
         f'- Projected compressed cache: {proj_gb:.0f} GB' if proj_gb else '- Projected cache: not measurable',
         f'- One-download check: {len(checks)} Addendum F windows compared with separate fetches; '
         + ('**all identical**' if o['all_same'] else '**DIFFERENCE FOUND, run stopped**'),
         f'- Non-finite embeddings: {o["nonfinite"]}', f'- Corrupt source files (scene dropped whole): {len(bad())}']
    open(os.path.join(RES, 'w2_7_check.md'), 'w').write('\n'.join(L) + '\n')


if __name__ == '__main__':
    main()
