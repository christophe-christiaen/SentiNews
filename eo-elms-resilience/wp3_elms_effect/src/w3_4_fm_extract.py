"""W3-4 ESA-linked models addendum (wp3_elms_effect/results/w3_4_esa_models_protocol.md, record of 14 December 2026):
TerraMind-1.0-base (TM) and Clay v1.5 field embeddings on the project laptop, from season composites built per 10 km block.

Imagery (registered rules, as in the TerraMind pilot): season 15 April-31 July of 2018, 2019, 2020, 2025; Sentinel-2 L2A
from Planetary Computer, scene-classification classes 0, 3, 8, 9, 10 removed, processing-baseline >= 04.00 offset of 1000
removed, per-pixel median of clear daily mosaics; Sentinel-1 RTC VV/VH in dB, per-pixel median. UTM 30N, 10 m grid.
Composites are built once per 10.24 km block (only blocks holding sample parcels), over the bounding box of that block's
224 x 224 chips, so each chip is cut from one composite; chips are embedded at once and then discarded (embeddings only).
Planetary Computer tokens are dropped from the cache when less than 20 minutes remain (the speed test's failure).

TM: S2L2A (12 bands) + S1GRD, TerraTorch pretraining mean/std, non-finite -> 0, merge_method='mean', last layer
[196 x 768]; field embedding = mean of the 2 x 2 centre tokens (320 m).
Clay v1.5 (large, encoder only, mask ratio 0, no shuffle; only parcels with clay=True): 10 S2 bands in Clay's order,
Clay metadata mean/std, non-finite -> 0, time = 7 June of the season at 11:00 UTC, lat/lon of the parcel, gsd 10;
field embedding = mean of the 4 x 4 centre patch tokens of the 28 x 28 grid (320 m, as TM). float32 throughout.

Usage   PYTHONPATH=third_party/clay python w3_4_fm_extract.py [--limit N] [--workers 3]
Output  shared/data/embeddings/fm/{tm,clay,qa}/{season}_{bx}_{by}.parquet   (not public; resumable)
        logs/w3_4_fm_extract.log
"""
import argparse, math, os, threading, time, traceback, warnings
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
import numpy as np, pandas as pd, pyproj, torch, yaml

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
OUT = os.path.join(ROOT, 'shared', 'data', 'embeddings', 'fm')
CLAY_DIR = os.path.join(ROOT, 'third_party', 'clay')
SEASONS = {2018: '2018-04-15/2018-07-31', 2019: '2019-04-15/2019-07-31', 2020: '2020-04-15/2020-07-31', 2025: '2025-04-15/2025-07-31'}
CRS, RES, CHIP, BLOCK = 'EPSG:32630', 10, 224, 10240
HALF = CHIP // 2
S2B = ['B01', 'B02', 'B03', 'B04', 'B05', 'B06', 'B07', 'B08', 'B8A', 'B09', 'B11', 'B12']   # TerraMind S2L2A order
CLAY_B = ['B02', 'B03', 'B04', 'B05', 'B06', 'B07', 'B08', 'B8A', 'B11', 'B12']            # Clay sentinel-2-l2a band_order
STAC = 'https://planetarycomputer.microsoft.com/api/stac/v1'
os.environ.update(GDAL_HTTP_MAX_RETRY='6', GDAL_HTTP_RETRY_DELAY='3', GDAL_HTTP_TIMEOUT='120', GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR')
LOCK = threading.Lock()


def log(*a):
    with LOCK:
        print(time.strftime('%Y-%m-%d %H:%M:%S'), *a, flush=True)


def fresh_sign(items):
    import planetary_computer as pc, planetary_computer.sas as sas
    with LOCK:
        for k, t in list(sas.TOKEN_CACHE.items()):
            if t.ttl() < 1200:
                del sas.TOKEN_CACHE[k]
        return [pc.sign(it) for it in items]


def search(cat, coll, bbox, dt):
    for a in range(5):
        try:
            return list(cat.search(collections=[coll], bbox=bbox, datetime=dt).item_collection())
        except Exception:
            if a == 4: raise
            time.sleep(10 * (a + 1))


def composite(blk, season):
    """Season composites (S2 12 bands, S1 2 bands) over the bounding box of the block's chips."""
    import odc.stac, pystac_client
    from odc.geo.geobox import GeoBox
    x0, y0 = blk.cx.min() - HALF * RES, blk.cy.min() - HALF * RES
    x1, y1 = blk.cx.max() + HALF * RES, blk.cy.max() + HALF * RES
    gb = GeoBox.from_bbox((x0, y0, x1, y1), crs=CRS, resolution=RES)
    lo, la = TO_LL.transform([x0, x1, x0, x1], [y0, y0, y1, y1]); bbox = [min(lo), min(la), max(lo), max(la)]
    cat = pystac_client.Client.open(STAC)
    i2 = search(cat, 'sentinel-2-l2a', bbox, SEASONS[season]); i1 = search(cat, 'sentinel-1-rtc', bbox, SEASONS[season])
    off = {}
    for it in i2:
        d = it.datetime.date().isoformat()
        off[d] = max(off.get(d, 0), 1000 if float(it.properties.get('s2:processing_baseline', '0')) >= 4 else 0)
    scl = odc.stac.load(fresh_sign(i2), bands=['SCL'], geobox=gb, groupby='solar_day', pool=4)
    times = scl.time.values
    o = np.array([off[pd.Timestamp(t).date().isoformat()] for t in times], 'float32')[:, None, None]
    clear = ~scl.SCL.isin([0, 3, 8, 9, 10]).values; del scl
    s2 = np.empty((12,) + clear.shape[1:], 'float32')
    for k, b in enumerate(S2B):
        ds = odc.stac.load(fresh_sign(i2), bands=[b], geobox=gb, groupby='solar_day', pool=4)
        assert (ds.time.values == times).all(), 'S2 dates differ between bands'
        v = ds[b].values; del ds
        a = np.where(clear & (v > 0), np.clip(v.astype('float32') - o, 0, None), np.nan); del v
        with warnings.catch_warnings():
            warnings.simplefilter('ignore', RuntimeWarning); s2[k] = np.nanmedian(a, axis=0)
        del a
    nclear = clear.sum(0); del clear
    s1 = np.empty((2,) + nclear.shape, 'float32')
    for k, b in enumerate(('vv', 'vh')):
        ds = odc.stac.load(fresh_sign(i1), bands=[b], geobox=gb, groupby='solar_day', pool=4)
        v = ds[b].values; del ds
        with warnings.catch_warnings():
            warnings.simplefilter('ignore', RuntimeWarning)
            s1[k] = np.nanmedian(10 * np.log10(np.where(v > 0, v, np.nan)), axis=0)
        del v
    return gb, s2, s1, nclear, len(i2), len(i1), len(times)


def chips(task):
    (bx, by), season = task
    blk = P[(P.bx == bx) & (P.by == by)]
    t0 = time.time()
    gb, s2, s1, nclear, n2, n1, nd = composite(blk, season)
    ox, oy = gb.affine.c, gb.affine.f                     # top-left corner
    C2, C1, Q = [], [], []
    for cx, cy in zip(blk.cx.values, blk.cy.values):
        c0 = int(round((cx - HALF * RES - ox) / RES)); r0 = int(round((oy - (cy + HALF * RES)) / RES))
        a2 = s2[:, r0:r0 + CHIP, c0:c0 + CHIP]; a1 = s1[:, r0:r0 + CHIP, c0:c0 + CHIP]
        assert a2.shape == (12, CHIP, CHIP) and a1.shape == (2, CHIP, CHIP), (a2.shape, a1.shape)
        C2.append(a2.copy()); C1.append(a1.copy())
        Q.append((float(np.median(nclear[r0:r0 + CHIP, c0:c0 + CHIP])), float(np.mean(~np.isfinite(a2))), float(np.mean(~np.isfinite(a1)))))
    return task, blk, np.stack(C2), np.stack(C1), Q, dict(n2=n2, n1=n1, days=nd, fetch_s=round(time.time() - t0, 1), px=s2.shape[1] * s2.shape[2])


def std(x, mean, sd):
    z = (x - mean[None, :, None, None]) / sd[None, :, None, None]; z[~np.isfinite(z)] = 0
    return torch.from_numpy(np.ascontiguousarray(z, dtype='float32'))


def embed(task, blk, C2, C1, Q, info):
    (bx, by), season = task
    with torch.no_grad():
        E = []
        for b0 in range(0, len(blk), 16):
            out = TM({'S2L2A': std(C2[b0:b0 + 16], *TMN['S2L2A']), 'S1GRD': std(C1[b0:b0 + 16], *TMN['S1GRD'])})[-1]
            assert out.shape[1:] == (196, 768), out.shape
            E.append(out.reshape(-1, 14, 14, 768)[:, 6:8, 6:8].mean((1, 2)).numpy())
        tm = pd.DataFrame(np.concatenate(E), index=blk.parcref.values, columns=[f'T{k:03d}' for k in range(768)])
        cm = blk.clay.values
        clay = None
        if cm.any():
            idx = np.where(cm)[0]; E = []
            d = datetime(season, 6, 7, 11); w = d.isocalendar().week * 2 * math.pi / 52; h = d.hour * 2 * math.pi / 24
            for b0 in range(0, len(idx), 8):
                j = idx[b0:b0 + 8]; n = len(j)
                lat = np.radians(blk.lat.values[j]); lon = np.radians(blk.lon.values[j])
                dc = {'pixels': std(C2[j][:, CLAY_IDX], CLM, CLS),
                      'time': torch.tensor([[math.sin(w), math.cos(w), math.sin(h), math.cos(h)]] * n, dtype=torch.float32),
                      'latlon': torch.tensor(np.stack([np.sin(lat), np.cos(lat), np.sin(lon), np.cos(lon)], 1), dtype=torch.float32),
                      'gsd': torch.tensor(10.0), 'waves': WAVES}
                o = CLAY(dc)[0]
                assert o.shape[1:] == (1 + 784, 1024), o.shape
                E.append(o[:, 1:].reshape(n, 28, 28, 1024)[:, 12:16, 12:16].mean((1, 2)).numpy())
            clay = pd.DataFrame(np.concatenate(E), index=blk.parcref.values[idx], columns=[f'C{k:04d}' for k in range(1024)])
    for name, df in (('tm', tm), ('clay', clay)):
        if df is not None:
            assert np.isfinite(df.values).all(), f'non-finite {name} embedding'
            df.index.name = 'parcref'; df.to_parquet(os.path.join(OUT, name, f'{season}_{bx}_{by}.parquet'))
    q = pd.DataFrame(Q, index=blk.parcref.values, columns=['s2_clear_median', 's2_fill', 's1_fill']).assign(**info); q.index.name = 'parcref'
    q.to_parquet(os.path.join(OUT, 'qa', f'{season}_{bx}_{by}.parquet'))     # written last: marks the task done


def main():
    global P, TO_LL, TM, TMN, CLAY, CLM, CLS, CLAY_IDX, WAVES, OUT, SEASONS
    ap = argparse.ArgumentParser(); ap.add_argument('--limit', type=int, default=0); ap.add_argument('--workers', type=int, default=3)
    # Options added 15 December 2026 for WP1 Addendum F (cutoff-bounded composites); defaults reproduce the W3-4 run exactly.
    ap.add_argument('--sample', default=os.path.join(ROOT, 'shared', 'data', 'parcels', 'w3_4_fm_sample.parquet'))
    ap.add_argument('--out', default=OUT)
    ap.add_argument('--seasons', default=','.join(map(str, SEASONS)), help='comma-separated season years')
    ap.add_argument('--end', default='07-31', help='composite end date MM-DD (start stays 15 April)')
    a = ap.parse_args()
    OUT = a.out
    SEASONS = {int(y): f'{int(y)}-04-15/{int(y)}-{a.end}' for y in a.seasons.split(',')}
    for d in ('tm', 'clay', 'qa'): os.makedirs(os.path.join(OUT, d), exist_ok=True)
    torch.manual_seed(0); torch.set_num_threads(4); torch.set_default_dtype(torch.float32)
    S = pd.read_parquet(a.sample)
    if 'year' in S.columns:                      # per-season sample (WP1 Addendum F): one season per call
        assert len(SEASONS) == 1, 'a per-season sample needs exactly one --seasons value'
        S = S[S.year.isin(SEASONS)]
    P = S.groupby('parcref').agg(lon=('lon', 'first'), lat=('lat', 'first'), clay=('clay', 'any')).reset_index()
    to_utm = pyproj.Transformer.from_crs(4326, CRS, always_xy=True); TO_LL = pyproj.Transformer.from_crs(CRS, 4326, always_xy=True)
    x, y = to_utm.transform(P.lon.values, P.lat.values)
    P['cx'], P['cy'] = np.round(x / RES) * RES, np.round(y / RES) * RES
    P['bx'], P['by'] = (P.cx // BLOCK).astype(int), (P.cy // BLOCK).astype(int)
    blocks = sorted(P.groupby(['bx', 'by']).size().index, key=lambda b: (-b[1], b[0]))
    tasks = [(b, s) for b in blocks for s in SEASONS if not os.path.exists(os.path.join(OUT, 'qa', f'{s}_{b[0]}_{b[1]}.parquet'))]
    if a.limit: tasks = tasks[:a.limit]
    log(f'{len(P)} parcels ({int(P.clay.sum())} Clay), {len(blocks)} blocks x {len(SEASONS)} seasons; {len(tasks)} tasks to do')

    from terratorch.registry import BACKBONE_REGISTRY
    from terratorch.models.backbones.terramind.model import terramind_register as TR
    TMN = {k: (np.array(TR.v1_pretraining_mean[f'untok_{m}@224'], 'float32'), np.array(TR.v1_pretraining_std[f'untok_{m}@224'], 'float32'))
           for k, m in (('S2L2A', 'sen2l2a'), ('S1GRD', 'sen1grd'))}
    assert np.allclose(TMN['S2L2A'][0][[0, 11]], [1390.458, 1857.648]) and np.allclose(TMN['S1GRD'][1], [5.195, 5.890]), 'TerraMind constants changed'
    TM = BACKBONE_REGISTRY.build('terramind_v1_base', modalities=['S2L2A', 'S1GRD'], pretrained=True, merge_method='mean').eval().float()
    from huggingface_hub import hf_hub_download
    from claymodel.module import ClayMAEModule
    md = yaml.safe_load(open(os.path.join(CLAY_DIR, 'configs', 'metadata.yaml')))['sentinel-2-l2a']
    names = dict(zip(CLAY_B, md['band_order']))
    CLAY_IDX = [S2B.index(b) for b in CLAY_B]
    CLM = np.array([md['bands']['mean'][names[b]] for b in CLAY_B], 'float32'); CLS = np.array([md['bands']['std'][names[b]] for b in CLAY_B], 'float32')
    WAVES = torch.tensor([md['bands']['wavelength'][names[b]] for b in CLAY_B], dtype=torch.float32)
    m = ClayMAEModule.load_from_checkpoint(hf_hub_download('made-with-clay/Clay', 'v1.5/clay-v1.5.ckpt'), model_size='large',
                                           metadata_path=os.path.join(CLAY_DIR, 'configs', 'metadata.yaml'), dolls=[16, 32, 64, 128, 256, 768, 1024],
                                           doll_weights=[1] * 7, mask_ratio=0.0, shuffle=False, map_location='cpu')
    CLAY = m.model.encoder.eval().float(); del m
    log('models loaded (float32)')

    t0, done = time.time(), 0
    for attempt in (1, 2):
        fails = []
        with ThreadPoolExecutor(max_workers=a.workers) as ex:
            futs = {ex.submit(chips, t): t for t in tasks}
            for fu in as_completed(futs):
                t = futs[fu]
                try:
                    embed(*fu.result()); done += 1
                except Exception as e:
                    fails.append(t); log('FAILED', t, repr(e)[:300]); traceback.print_exc()
                if done and (done % 10 == 0 or done == len(tasks)):
                    el = time.time() - t0
                    log(f'pass {attempt}: {done}/{len(tasks)} tasks, {el / 3600:.1f} h, about {el / done * (len(tasks) - done) / 3600:.0f} h left')
        if not fails: break
        log(f'retrying {len(fails)} failed tasks'); tasks = fails
    log('DONE' if not fails else f'FINISHED WITH {len(fails)} FAILED TASKS', f'{done} tasks in {(time.time() - t0) / 3600:.1f} h')


if __name__ == '__main__':
    main()
