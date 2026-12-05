"""OlmoEarth v1.3 precomputed embeddings per parcel point (addendum 5, product OE13;
wp3_elms_effect/results/w3_x_addendum5_products_protocol.md).

Source: Ai2, OlmoEarth v1.3 Embeddings, Source Cooperative (olmoearth/olmoearth-v1-3-embeddings), Zarr v3 store, public
and anonymous. OlmoEarth Artifact License: cite Ai2; no military or extractive uses; restrictions pass on to derivatives.

Value at the 10 m pixel containing the parcel point (the same point as AlphaEarth and the Sentinel-2 extraction), in the
UTM zone of the point's longitude (30 west of 0 degrees, 31 east), calendar years 2017-2020 and 2025, all 128 dimensions
(the first 64 are the primary embedding; 128 is the registered sensitivity check). Dequantised as the dataset README
states: v = (|q| / 127.5) ** 2 * sign(q), q = -128 -> NaN. Reads whole 256 x 256 inner chunks, each chunk once per
year, so every parcel in a chunk costs one read. No labels are read; the parcel list holds only parcref, x, y.

Usage  python oe13_parcels.py PARCELS.parquet OUT_DIR [--workers 24]
       PARCELS: parcref, x, y (British National Grid). Writes OUT_DIR/parts/<year>_<zone>_<row>_<col>.parquet as each
       chunk is read (resumable), then OUT_DIR/oe13_all_<year>.parquet (parcref, O000..O127 as float32).
"""
import argparse, glob, os, time
from concurrent.futures import ThreadPoolExecutor, as_completed
import numpy as np, pandas as pd, zarr
from obstore.store import S3Store
from pyproj import Transformer

YEARS = (2017, 2018, 2019, 2020, 2025)
CH = 256
COLS = [f'O{k:03d}' for k in range(128)]


def dequantise(q):
    v = np.where(q == -128, np.nan, q).astype('float32')
    return ((np.abs(v) / 127.5) ** 2 * np.sign(v)).astype('float32')


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('parcels'); ap.add_argument('out'); ap.add_argument('--workers', type=int, default=24)
    a = ap.parse_args()
    os.makedirs(os.path.join(a.out, 'parts'), exist_ok=True)
    try:
        zarr.config.set({'array.sharding_coalesce_max_gap_bytes': 0})
    except Exception:
        pass
    s3 = S3Store.from_url('s3://olmoearth/olmoearth-v1-3-embeddings/embeddings.zarr', endpoint='https://data.source.coop', skip_signature=True)
    root = zarr.open_group(zarr.storage.ObjectStore(s3, read_only=True), mode='r')
    P = pd.read_parquet(a.parcels, columns=['parcref', 'x', 'y']).drop_duplicates('parcref')
    lon, lat = Transformer.from_crs(27700, 4326, always_xy=True).transform(P.x.values, P.y.values)
    P['zone'] = np.where(lon < 0, 30, 31)
    Z = {}
    for zn in (30, 31):
        g = root[f'utm{zn}']; tr = g.attrs['spatial:transform']; crs = g.attrs['proj:code']
        times = list(g['time'][:])
        m = P.zone.values == zn
        X, Y = Transformer.from_crs(4326, crs, always_xy=True).transform(lon[m], lat[m])
        P.loc[m, 'col'] = np.floor((X - tr[2]) / tr[0]).astype(int); P.loc[m, 'row'] = np.floor((Y - tr[5]) / tr[4]).astype(int)
        Z[zn] = (g['embeddings'], times)
    P[['col', 'row']] = P[['col', 'row']].astype(int)
    P['cr'], P['cc'] = P.row // CH, P.col // CH
    groups = {k: v for k, v in P.groupby(['zone', 'cr', 'cc'])}
    print(len(P), 'parcels,', len(groups), 'chunks per year,', len(YEARS), 'years', flush=True)

    def job(year, key):
        f = os.path.join(a.out, 'parts', f'{year}_{key[0]}_{key[1]}_{key[2]}.parquet')
        if os.path.exists(f):
            return 0
        E, times = Z[key[0]]; t = times.index(year); sub = groups[key]
        r0, c0 = key[1] * CH, key[2] * CH
        q = np.asarray(E[t, :, r0:r0 + CH, c0:c0 + CH])
        v = dequantise(q[:, sub.row.values - r0, sub.col.values - c0].T)
        d = pd.DataFrame(v, columns=COLS); d.insert(0, 'parcref', sub.parcref.values)
        tmp = f + '.tmp'; d.to_parquet(tmp, index=False); os.replace(tmp, f)
        return len(sub)

    for year in YEARS:
        todo = list(groups)
        for attempt in (1, 2, 3):
            t0 = time.time(); fails = []
            with ThreadPoolExecutor(a.workers) as ex:
                futs = {ex.submit(job, year, k): k for k in todo}
                for n, fu in enumerate(as_completed(futs), 1):
                    try:
                        fu.result()
                    except Exception as e:
                        fails.append(futs[fu]); print(year, futs[fu], 'failed:', repr(e)[:150], flush=True)
                    if n % 1000 == 0 or n == len(futs):
                        el = time.time() - t0
                        print(f'{year} pass {attempt}: {n}/{len(futs)} chunks, {el / 60:.1f} min, about {el / n * (len(futs) - n) / 60:.0f} min left', flush=True)
            todo = fails
            if not todo:
                break
        assert not todo, f'{year}: {len(todo)} chunks still failing'
        parts = sorted(glob.glob(os.path.join(a.out, 'parts', f'{year}_*.parquet')))
        d = pd.concat([pd.read_parquet(p) for p in parts], ignore_index=True)
        d.to_parquet(os.path.join(a.out, f'oe13_all_{year}.parquet'), index=False)
        print(year, 'written:', len(d), 'parcels, all-NaN share', float(np.isnan(d[COLS].values).all(axis=1).mean()), flush=True)


if __name__ == '__main__':
    main()
