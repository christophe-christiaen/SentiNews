"""W2-7: replace corrupt Planetary Computer Landsat files with the same USGS Collection 2 Level-2 product from Google
Earth Engine (approved by the project lead on 23 December 2026, after a pixel check; recorded in the W2-7 record).

For every file in shared/data/embeddings/prithvi/corrupt_assets.txt (written by w2_7_prithvi_extract.py):
  1. Scene  LANDSAT/{LC08|LC09}/C02/{T1|T2}_L2/{sensor}_{pathrow}_{date}; the scene's grid (CRS, 30 m transform, shape)
            from Earth Engine must equal the Planetary Computer file's grid exactly.
  2. Check  three intact bands of the scene (the first two intact of SR_B2-SR_B7 and QA_PIXEL if intact) are downloaded from
            Earth Engine on the native grid (no resampling, 2,048-pixel chunks) and compared with the full Planetary
            Computer file, every pixel. Any difference: the scene is not replaced (it stays dropped).
  3. Fetch  the corrupt band, same way, written as a GeoTIFF with the Planetary Computer file's profile under
            shared/data/cache/usgs_gee/; read back and compared with what was downloaded.
  4. Record shared/data/embeddings/prithvi/replacements.json {original href: local path, bands checked, pixels}.
The extractor then reads the local file in place of the corrupt one; nothing else changes.

Usage   EE_PROJECT=<YOUR_GEE_PROJECT> .venv/bin/python wp2_resilience/src/w2_7_gee_replace.py
"""
import io, json, os, re, time
import numpy as np, requests, rasterio

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
EMB = os.path.join(ROOT, 'shared', 'data', 'embeddings', 'prithvi')
OUT = os.path.join(ROOT, 'shared', 'data', 'cache', 'usgs_gee')
BAD_F, REP_F = os.path.join(EMB, 'corrupt_assets.txt'), os.path.join(EMB, 'replacements.json')
BANDS = ['SR_B2', 'SR_B3', 'SR_B4', 'SR_B5', 'SR_B6', 'SR_B7', 'QA_PIXEL']
CH = 2048
_tok = {}


def log(*a):
    print(time.strftime('%Y-%m-%d %H:%M:%S'), *a, flush=True)


def sign(href):
    acct = re.match(r'https://([a-z0-9]+)\.blob\.core\.windows\.net/([a-z0-9-]+)/', href)
    k = acct.groups()
    if k not in _tok or _tok[k][1] < time.time() + 600:
        r = requests.get(f'https://planetarycomputer.microsoft.com/api/sas/v1/token/{k[0]}/{k[1]}', timeout=60).json()
        _tok[k] = (r['token'], time.time() + 1800)
    return href + '?' + _tok[k][0]


def epsg(c):
    import pyproj
    e = pyproj.CRS(c.to_wkt()).to_epsg(min_confidence=70)
    assert e, c
    return f'EPSG:{e}'


def parse(href):
    f = os.path.basename(href)
    m = re.match(r'(L[CO]0[89])_L2SP_(\d{6})_(\d{8})_\d{8}_02_(T[12])_(.+)\.TIF$', f)
    sensor, pr, date, tier, band = m.groups()
    return dict(file=f, sensor=sensor, pr=pr, date=date, tier=tier, band=band,
                ee_id=f'LANDSAT/{sensor}/C02/{tier}_L2/{sensor}_{pr}_{date}', stem=href[:-len(band) - 4])


def with_retry(f, tries=6):
    for k in range(tries):
        try:
            return f()
        except Exception as e:
            if k == tries - 1:
                raise
            log('  retry', type(e).__name__, str(e)[:100]); time.sleep(15 * (k + 1))


def ee_band(ee, img, band, crs, tr, shape):
    """Full band on the native grid, chunk by chunk, as the file's dtype."""
    H, W = shape; A = np.zeros(shape, 'uint16')
    for r0 in range(0, H, CH):
        for c0 in range(0, W, CH):
            h, w = min(CH, H - r0), min(CH, W - c0)
            t = [tr.a, 0, tr.c + c0 * tr.a, 0, tr.e, tr.f + r0 * tr.e]
            def get():
                u = img.select(band).getDownloadURL({'crs': crs, 'crs_transform': t, 'dimensions': f'{w}x{h}', 'format': 'GEO_TIFF'})
                b = requests.get(u, timeout=300); b.raise_for_status()
                with rasterio.MemoryFile(b.content) as mf, mf.open() as d:
                    assert (d.width, d.height) == (w, h) and d.transform.c == t[2] and d.transform.f == t[5], 'chunk grid'
                    return d.read(1)
            A[r0:r0 + h, c0:c0 + w] = with_retry(get)
    return A


def main():
    import ee
    ee.Initialize(project=os.environ['EE_PROJECT'])
    os.makedirs(OUT, exist_ok=True)
    rep = json.load(open(REP_F)) if os.path.exists(REP_F) else {}
    bad = [l.strip() for l in open(BAD_F) if l.strip()]
    scenes = {}
    for h in bad:
        p = parse(h); scenes.setdefault(p['stem'], []).append(p)
    log(len(bad), 'corrupt files in', len(scenes), 'scenes')
    env = rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR', GDAL_HTTP_MAX_RETRY='6', GDAL_HTTP_RETRY_DELAY='5')
    with env:
        for stem, ps in scenes.items():
            todo = [p for p in ps if stem + p['band'] + '.TIF' not in rep]
            if not todo:
                continue
            img = ee.Image(ps[0]['ee_id']); corrupt_b = {p['band'] for p in ps}
            sr = [b for b in BANDS[:-1] if b not in corrupt_b][:2]
            intact = sr + ([] if 'QA_PIXEL' in corrupt_b else ['QA_PIXEL'])
            profs = {}
            ref = None; checked = []
            for b in intact:
                def pcread():
                    with rasterio.open(sign(stem + b + '.TIF')) as d:
                        return d.read(1), d.profile, d.transform, epsg(d.crs), (d.height, d.width)
                try:
                    a_pc, prof, tr, crs, shape = with_retry(pcread)
                except Exception as e:
                    log('  intact band unreadable on PC, skipped for the check:', b, str(e)[:80]); continue
                g = ee.Image(ps[0]['ee_id']).select(b).projection().getInfo()
                assert g['crs'] == crs and g['transform'] == [tr.a, 0, tr.c, 0, tr.e, tr.f], ('grid differs', g, crs, tr)
                a_ee = ee_band(ee, img, b, crs, tr, shape)
                same = bool(np.array_equal(a_pc, a_ee)); n = int(a_pc.size)
                checked.append(dict(band=b, pixels=n, identical=same, differing=int((a_pc != a_ee).sum())))
                log(' ', os.path.basename(stem), b, 'identical' if same else f'DIFFERS ({checked[-1]["differing"]} pixels)')
                ref = (tr, crs, shape); profs[b] = prof
                if not same:
                    break
            ok = len(checked) >= 2 and all(c['identical'] for c in checked)
            if not ok:
                log('NOT REPLACED (check failed or too few intact bands):', os.path.basename(stem)); continue
            tr, crs, shape = ref
            srp = next(profs[b] for b in profs if b.startswith('SR_'))
            assert srp['nodata'] == 0 and srp['dtype'] == 'uint16', srp
            for p in todo:
                a = ee_band(ee, img, p['band'], crs, tr, shape)
                path = os.path.join(OUT, p['file'])
                pr = dict(srp); pr.update(nodata=1 if p['band'] == 'QA_PIXEL' else 0, driver='GTiff', compress='deflate', tiled=True, blockxsize=512, blockysize=512)
                pr.pop('photometric', None)
                with rasterio.open(path + '.tmp.tif', 'w', **pr) as d:
                    d.write(a, 1)
                with rasterio.open(path + '.tmp.tif') as d:
                    assert np.array_equal(d.read(1), a) and d.transform == tr and epsg(d.crs) == crs
                os.replace(path + '.tmp.tif', path)
                rep[stem + p['band'] + '.TIF'] = dict(path=os.path.relpath(path, ROOT), ee_id=p['ee_id'], checked=checked)
                json.dump(rep, open(REP_F, 'w'), indent=1)
                log('REPLACED', p['file'])
    log('DONE', len(rep), 'files replaced')


if __name__ == '__main__':
    main()
