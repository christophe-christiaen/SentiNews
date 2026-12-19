"""W3-L, GA extraction (wp3_elms_effect/results/w3_l_galileo_supervised_protocol.md, registered 18 December 2026; code
registered by the record entry of 19 December 2026): Galileo base embeddings for every parcel of the ΔAI samples and the
W3-Z2 fresh samples, seasons 2018, 2019, 2020, 2025.

Exactly as registered in Addendum 3 and its pilot: the pilot's input builder (shared/src/galileo_pilot.py, `inputs`,
imported unchanged): single-pixel monthly Presto inputs (Oct..Sep; Sentinel-1 VV/VH dB, Sentinel-2 10 bands, NDVI,
ERA5-Land temperature and precipitation, SRTM elevation and slope, lat/lon), Galileo's pretraining normalisation, missing
months masked per band group; base encoder from third_party/galileo/data/models/base, patch size 1, batch 256,
embedding = mean of unmasked tokens (Encoder.average_tokens), float32. No labels are read (parcel identifiers only).

Usage   .venv-presto/bin/python w3_l_galileo_extract.py [--limit-squares N] [--seasons 2018,2019,2020,2025]
Output  shared/data/embeddings/galileo/{season}/{square}.parquet (parcref + G000..G767; not public; resumable per file)
"""
import argparse, glob, os, sys, time
import numpy as np, pandas as pd, torch

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'shared', 'src'))
import galileo_pilot as gp                       # noqa: E402  (registered pilot code: stubs, normaliser, input builder)

INP = os.path.join(ROOT, 'shared', 'data', 'presto', 'inputs')
OUT = os.path.join(ROOT, 'shared', 'data', 'embeddings', 'galileo')
PARC = os.path.join(ROOT, 'shared', 'data', 'parcels')


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--seasons', default='2018,2019,2020,2025')
    ap.add_argument('--limit-squares', type=int, default=0); ap.add_argument('--out', default=OUT)
    a = ap.parse_args()
    torch.manual_seed(0); torch.set_num_threads(4); torch.set_default_dtype(torch.float32)
    keep = set(pd.read_parquet(os.path.join(PARC, 'w3_l_dai_parcels.parquet'), columns=['parcref']).parcref) | \
        set(pd.read_parquet(os.path.join(PARC, 'w3_z2_fresh_parcels.parquet'), columns=['parcref']).parcref)
    ll_all = pd.read_parquet(os.path.join(PARC, 'wp3_detection_parcels.parquet')).set_index('parcref')[['lat', 'lon']]
    ll_all = ll_all[~ll_all.index.duplicated()]
    enc = gp.sg.Encoder.load_from_folder(__import__('pathlib').Path(gp.G, 'data', 'models', 'base'), torch.device('cpu')).eval().float()
    print(time.strftime('%F %T'), f'{len(keep)} sample parcels; encoder loaded', flush=True)
    t_all, n_all = time.time(), 0
    for s in [int(x) for x in a.seasons.split(',')]:
        os.makedirs(os.path.join(a.out, str(s)), exist_ok=True)
        files = sorted(glob.glob(os.path.join(INP, f'i_*_{s}.parquet')))
        if a.limit_squares:
            files = files[:a.limit_squares]
        for f in files:
            sq = os.path.basename(f)[2:-len(f'_{s}.parquet')]
            o = os.path.join(a.out, str(s), f'{sq}.parquet')
            if os.path.exists(o):
                continue
            d = pd.read_parquet(f); d = d[d.parcref.isin(keep)].reset_index(drop=True)
            if len(d):
                ll = ll_all.reindex(d.parcref)
                assert ll.notna().all().all(), f'{sq} {s}: parcels without lat/lon'
                x = gp.inputs(d, ll.values.astype(np.float32))
                E = []
                with torch.no_grad():
                    for i in range(0, len(d), 256):
                        b = [t[i:i + 256] for t in x]
                        out = enc(*b[:8], b[8], patch_size=1)
                        E.append(gp.sg.Encoder.average_tokens(*out[:8]))
                e = torch.cat(E).numpy().astype('float32')
                assert e.shape[1] == 768 and np.isfinite(e).all(), f'{sq} {s}: bad embeddings'
            else:
                e = np.zeros((0, 768), 'float32')
            df = pd.DataFrame(e, columns=[f'G{k:03d}' for k in range(768)]); df.insert(0, 'parcref', d.parcref.values)
            df.to_parquet(o + '.tmp'); os.replace(o + '.tmp', o)
            n_all += len(d); el = time.time() - t_all
            print(time.strftime('%F %T'), s, sq, len(d), f'{el / max(n_all, 1) * 1000:.0f} ms/parcel overall', flush=True)
    print(time.strftime('%F %T'), 'DONE', n_all, 'parcel-seasons', f'{(time.time() - t_all) / 3600:.1f} h', flush=True)


if __name__ == '__main__':
    main()
