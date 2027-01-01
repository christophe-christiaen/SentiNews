"""WP1 Addendum G: monthly Sentinel-2 L2A patches (and the previous year's AlphaEarth vector) for the harvest sample.

Per field-season: medians of months January..August, 12 bands in the order of BANDS, 15 x 15 pixels at 10 m on the field's
UTM grid, centre pixel = the pixel holding the parcel point; scenes with cloud cover < 80%; no pixel cloud mask; one tile
per datatake; 20 m and 60 m bands bilinear. Values are surface reflectance x 10000 PLUS 1000, for every season: the
student was trained on 2024 files that carry the +1000 offset of processing baseline 04.00 and later. 0 = no scene.
AlphaEarth: GOOGLE/SATELLITE_EMBEDDING/V1/ANNUAL of year - 1 at the same point (64 values).

Interactive requests, one per field-season, resumable in blocks of 200:
  shared/data/s2/monthly_patches/p_<year>_<block>.npz  (parcref, s2 uint16 [n, 8, 12, 15, 15], scenes [n, 8], aef [n, 64])
Usage: python gee_s2_monthly_patches.py --project <YOUR_GEE_PROJECT> [--workers 8] [--limit-blocks 1]
"""
import argparse, io, os, time
from concurrent.futures import ThreadPoolExecutor, as_completed
import numpy as np, pandas as pd, ee, pyproj

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data')
OUT = os.path.join(D, 's2', 'monthly_patches')
BANDS = ['B2', 'B3', 'B4', 'B8', 'B5', 'B6', 'B7', 'B8A', 'B11', 'B12', 'B1', 'B9']
MONTHS, SIZE, BLOCK, OFFSET = range(1, 9), 15, 200, 1000


def grid(lon, lat, size):
    """UTM grid of size x size 10 m pixels whose centre pixel holds the point."""
    epsg = 32600 + int((lon + 180) // 6) + 1
    x, y = pyproj.Transformer.from_crs(4326, epsg, always_xy=True).transform(lon, lat)
    h = size // 2
    return {'dimensions': {'width': size, 'height': size}, 'crsCode': f'EPSG:{epsg}',
            'affineTransform': {'scaleX': 10, 'shearX': 0, 'translateX': (np.floor(x / 10) - h) * 10.,
                                'shearY': 0, 'scaleY': -10, 'translateY': (np.floor(y / 10) + 1 + h) * 10.}}


def stack(lon, lat, year, months=MONTHS):
    """One image: bands m<month>_<band>, uint16, 0 where no scene."""
    pt = ee.Geometry.Point([lon, lat])
    col = ee.ImageCollection('COPERNICUS/S2_SR_HARMONIZED').filterBounds(pt).filter(ee.Filter.lt('CLOUDY_PIXEL_PERCENTAGE', 80))
    empty = ee.Image.constant([0] * len(BANDS)).rename(BANDS).toFloat()
    out = []
    for m in months:
        a = ee.Date.fromYMD(year, m, 1)
        c = ee.ImageCollection(col.filterDate(a, a.advance(1, 'month')).distinct('DATATAKE_IDENTIFIER'))
        c = c.map(lambda i: i.select(BANDS).updateMask(i.select('B4').gt(0)).resample('bilinear').add(OFFSET).toFloat())
        med = ee.ImageCollection(c.merge(ee.ImageCollection([empty.updateMask(0)]))).median().unmask(0)
        out.append(med.round().toUint16().rename([f'm{m:02d}_{b}' for b in BANDS]))
    return ee.Image.cat(out), col


def pixels(img, g, tries=8):
    for k in range(tries):
        try:
            return np.load(io.BytesIO(ee.data.computePixels({'expression': img, 'fileFormat': 'NPY', 'grid': g})))
        except Exception as e:
            msg = str(e); busy = any(s in msg.lower() for s in ('too many', 'concurren', 'quota', '429'))
            time.sleep(min(20 * (k + 1), 120) if busy else 4 * (k + 1))
    raise RuntimeError(f'failed after {tries} tries: {msg[:120]}')


def patches(lon, lat, year, months=MONTHS, size=SIZE):
    img, _ = stack(lon, lat, year, months)
    a = pixels(img, grid(lon, lat, size))
    return np.stack([np.stack([a[f'm{m:02d}_{b}'] for b in BANDS]) for m in months]).astype('uint16')


def aef(sub, year):
    """Previous-year AlphaEarth vectors at the points of sub (one request)."""
    fc = ee.FeatureCollection([ee.Feature(ee.Geometry.Point([r.lon, r.lat]), {'i': int(i)}) for i, r in enumerate(sub.itertuples())])
    img = ee.ImageCollection('GOOGLE/SATELLITE_EMBEDDING/V1/ANNUAL').filterDate(f'{year - 1}-01-01', f'{year}-01-01').filterBounds(fc).mosaic()
    for k in range(8):
        try:
            f = img.reduceRegions(fc, ee.Reducer.first(), 10).getInfo()['features']; break
        except Exception:
            if k == 7: raise
            time.sleep(10 * (k + 1))
    out = np.full((len(sub), 64), np.nan, 'float32')
    for p in (x['properties'] for x in f):
        out[p['i']] = [p.get(f'A{j:02d}', np.nan) for j in range(64)]
    return out


def block(sub, year, b, pool):
    dst = os.path.join(OUT, f'p_{year}_{b:02d}.npz')
    if os.path.exists(dst): return 'exists', 0
    e = aef(sub, year)
    X = np.stack(list(pool.map(lambda r: patches(r.lon, r.lat, year), list(sub.itertuples()))))
    np.savez_compressed(dst[:-4] + '.tmp.npz', parcref=np.array(sub.parcref.tolist(), dtype='U'), s2=X, aef=e)
    os.replace(dst[:-4] + '.tmp.npz', dst)
    return 'done', len(sub)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--project', default=os.environ.get('EE_PROJECT')); ap.add_argument('--workers', type=int, default=8)
    ap.add_argument('--blocks', type=int, default=2, help='blocks in flight at once'); ap.add_argument('--limit-blocks', type=int)
    a = ap.parse_args()
    ee.Initialize(project=a.project, opt_url='https://earthengine-highvolume.googleapis.com')
    os.makedirs(OUT, exist_ok=True)
    S = pd.read_parquet(os.path.join(D, 'parcels', 'wp1_f_sample.parquet')).sort_values(['year', 'parcref'])
    jobs = [(g.iloc[i:i + BLOCK], y, i // BLOCK) for y, g in S.groupby('year') for i in range(0, len(g), BLOCK)]
    jobs.sort(key=lambda j: (j[2], j[1]))
    jobs = [j for j in jobs if not os.path.exists(os.path.join(OUT, f'p_{j[1]}_{j[2]:02d}.npz'))][:a.limit_blocks]
    print(f'{len(jobs)} blocks to fetch', flush=True); t0 = time.time()
    with ThreadPoolExecutor(a.workers) as pool, ThreadPoolExecutor(a.blocks) as outer:
        fut = {outer.submit(block, *j, pool): j for j in jobs}
        for n, f in enumerate(as_completed(fut), 1):
            _, y, b = fut[f]
            try: print(f'{n}/{len(jobs)} {y}_{b:02d} {f.result()} {(time.time() - t0) / 60:.1f} min', flush=True)
            except Exception as e: print(f'{n}/{len(jobs)} {y}_{b:02d} FAILED {str(e)[:150]}', flush=True)


if __name__ == '__main__':
    main()
