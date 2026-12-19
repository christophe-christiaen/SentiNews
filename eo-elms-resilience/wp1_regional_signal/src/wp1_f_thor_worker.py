"""WP1 Addendum F, THOR arm (wp3_elms_effect/results/w3_4_thor_pass_protocol.md, Stage 1, route B spool variant,
registered 19 December 2026): embeds the spool files written by `wp1_f_extract.py --thor-spool DIR` with the THOR pilot
settings, then deletes each spool file.

Settings (as the pilot, w3_4_thor_pilot_embed.py): THOR-1.0-base (thor_v1_base, S1GRD + S2L2A), ground cover 1,920 m
(the spool holds the central 192 x 192 px of each 224 px chip), patch 8, merge_method='mean', eager mode, float32;
S2 = DN / 10000 (composites already have the processing-baseline offset removed), S1 in dB, normalise_for_thor;
field embedding = mean of the 4 x 4 centre tokens of the 24 x 24 grid (320 m, as TerraMind and Clay).

Usage   .venv-thor/bin/python wp1_f_thor_worker.py --spool DIR [--out shared/data/embeddings/wp1f] [--idle-exit-min 0]
Output  {out}/{cutoff}/thor/{season}_{bx}_{by}.parquet (not public); resumable (a file whose output exists is only deleted)
"""
import argparse, glob, os, time, warnings
os.environ.setdefault('TORCHDYNAMO_DISABLE', '1')   # eager mode: torch.compile needs a conda toolchain here; same computation
import numpy as np, pandas as pd, torch

warnings.filterwarnings('ignore')
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
GC, PX = 1920, 192


def load():
    import thor_terratorch_ext  # noqa: F401
    from terratorch.registry import TERRATORCH_BACKBONE_REGISTRY as R
    from thor_terratorch_ext.datasets.utils import MODALITY_BAND_MAPPING, ThorModalities
    from thor_terratorch_ext.models.backbones.thor_vit import normalise_for_thor
    M = R.build('thor_v1_base', pretrained=True, modalities=['S1GRD', 'S2L2A'], ground_cover=GC,
                patch_sizes={'S1GRD': [8], 'S2L2A': [8]}, merge_method='mean').eval().float()
    return M, normalise_for_thor, MODALITY_BAND_MAPPING[ThorModalities.S1GRD], MODALITY_BAND_MAPPING[ThorModalities.S2L2A]


def embed_file(f, M, norm, K1, K2):
    z = np.load(f, allow_pickle=False)
    s2, s1, ids = z['s2'], z['s1'], z['parcref']
    assert s2.shape[1:] == (12, PX, PX) and s1.shape[1:] == (2, PX, PX), (s2.shape, s1.shape)
    E = []
    with torch.no_grad():
        for i in range(len(ids)):
            a2 = norm(s2[i] / 10000.0, K2).astype('float32'); a1 = norm(s1[i], K1).astype('float32')
            F = M({'S1GRD': torch.from_numpy(a1)[None], 'S2L2A': torch.from_numpy(a2)[None]})[-1][0]   # (768, 24, 24)
            g = F.shape[-1]; k = max(1, round(320 / (GC / g))); a = (g - k) // 2
            assert F.shape == (768, 24, 24) and k == 4, (tuple(F.shape), k)
            E.append(F[:, a:a + k, a:a + k].mean((1, 2)).numpy())
    df = pd.DataFrame(np.stack(E), index=pd.Index(ids, name='parcref'), columns=[f'H{k:03d}' for k in range(768)])
    assert np.isfinite(df.values).all(), f'non-finite THOR embedding in {f}'
    return df


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--spool', required=True)
    ap.add_argument('--out', default=os.path.join(ROOT, 'shared', 'data', 'embeddings', 'wp1f'))
    ap.add_argument('--idle-exit-min', type=float, default=0, help='exit after this many idle minutes (0 = never)')
    ap.add_argument('--keep', action='store_true', help='do not delete spool files (checks only)')
    a = ap.parse_args()
    torch.manual_seed(0); torch.set_num_threads(4); torch.set_default_dtype(torch.float32)
    M, norm, K1, K2 = load()
    print(time.strftime('%F %T'), 'THOR loaded', flush=True)
    idle0, n = time.time(), 0
    while True:
        fs = sorted(glob.glob(os.path.join(a.spool, '*.npz')), key=os.path.getmtime)
        if not fs:
            if a.idle_exit_min and time.time() - idle0 > a.idle_exit_min * 60:
                break
            time.sleep(30); continue
        for f in fs:
            cut, rest = os.path.basename(f).split('_', 1)
            od = os.path.join(a.out, cut, 'thor'); os.makedirs(od, exist_ok=True)
            o = os.path.join(od, rest.replace('.npz', '.parquet'))
            if not os.path.exists(o):
                t0 = time.time(); df = embed_file(f, M, norm, K1, K2)
                df.to_parquet(o + '.tmp.parquet'); os.replace(o + '.tmp.parquet', o)
                n += 1; print(time.strftime('%F %T'), cut, rest, len(df), f'{(time.time() - t0) / len(df):.1f} s/field', flush=True)
            if not a.keep:
                os.remove(f)
        if a.keep:                                                # check mode: one pass over the spool
            break
        idle0 = time.time()
    print(time.strftime('%F %T'), f'idle exit after {n} files', flush=True)


if __name__ == '__main__':
    main()
