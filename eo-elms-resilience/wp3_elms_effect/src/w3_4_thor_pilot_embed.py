"""THOR pilot, step 2 (w3_4_thor_pass_protocol.md, Stage 0; feasibility only, no labels read): embed the pilot chips with
THOR-1.0-base (thor_terratorch_ext, S1GRD + S2L2A, central 192 x 192 px = ground cover 1,920 m, patch size 8, merge_method='mean', float32),
field embedding = mean of the 4 x 4 centre tokens of the 28 x 28 grid (320 m, as TerraMind and Clay). Inputs scaled as
THOR's pretraining: S2 reflectance = DN / 10000 (composites already have the processing-baseline offset removed),
S1 in dB; normalised with THOR's own statistics (normalise_for_thor; non-finite -> band mean, i.e. 0 after scaling).

Reports: dimension, non-finite values, seconds per chip, same-field cosine 2018 vs 2025 against random pairs, and the
same for TerraMind on the same parcels (from the W3-4 run) for comparison.
Usage   .venv-thor/bin/python w3_4_thor_pilot_embed.py
Output  shared/data/embeddings/thor_pilot/thor_{season}.parquet (not public); wp3_elms_effect/results/w3_4_thor_pilot_summary.json
"""
import glob, json, os, time, warnings
os.environ.setdefault("TORCHDYNAMO_DISABLE", "1")   # eager mode: torch.compile needs a conda toolchain here; same computation
import numpy as np, pandas as pd, torch

warnings.filterwarnings('ignore')
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
D = os.path.join(ROOT, 'shared', 'data', 'embeddings', 'thor_pilot')
import thor_terratorch_ext  # noqa: F401
from terratorch.registry import TERRATORCH_BACKBONE_REGISTRY as R
from thor_terratorch_ext.datasets.utils import MODALITY_BAND_MAPPING, ThorModalities
from thor_terratorch_ext.models.backbones.thor_vit import normalise_for_thor

GC, C0 = 1920, 16          # central 192 x 192 px of each 224 px chip (1,920 m, a THOR pretraining ground cover; 2,240 m is not divisible by the 60 m bands' patches)
torch.manual_seed(0); torch.set_num_threads(4); torch.set_default_dtype(torch.float32)
M = R.build('thor_v1_base', pretrained=True, modalities=['S1GRD', 'S2L2A'], ground_cover=GC,
            patch_sizes={'S1GRD': [8], 'S2L2A': [8]}, merge_method='mean').eval().float()
K1, K2 = MODALITY_BAND_MAPPING[ThorModalities.S1GRD], MODALITY_BAND_MAPPING[ThorModalities.S2L2A]
print('S1 keys', [str(k) for k in K1], '| S2 keys', [str(k) for k in K2], flush=True)

out, secs, nonfinite = {}, [], 0
for s in (2018, 2025):
    rows = []
    for f in sorted(glob.glob(os.path.join(D, 'chips', f'{s}_*.npz'))):
        z = np.load(f, allow_pickle=True)   # own file from w3_4_thor_pilot_chips.py (parcref saved as object)
        for i, pid in enumerate(z['parcref']):
            a2 = normalise_for_thor(z['s2'][i][:, C0:C0 + 192, C0:C0 + 192] / 10000.0, K2).astype('float32')
            a1 = normalise_for_thor(z['s1'][i][:, C0:C0 + 192, C0:C0 + 192], K1).astype('float32')
            t0 = time.time()
            with torch.no_grad():
                F = M({'S1GRD': torch.from_numpy(a1)[None], 'S2L2A': torch.from_numpy(a2)[None]})[-1][0]   # (768, g, g)
            secs.append(time.time() - t0)
            g = F.shape[-1]; k = max(1, round(320 / (GC / g))); a = (g - k) // 2   # centre 320 m, as TerraMind and Clay
            e = F[:, a:a + k, a:a + k].mean((1, 2)).numpy()
            if not secs[:-1]: print('token grid', tuple(F.shape), 'centre tokens', k, flush=True)
            nonfinite += int((~np.isfinite(e)).sum())
            rows.append(pd.Series(e, index=[f'H{k:03d}' for k in range(len(e))], name=pid))
    out[s] = pd.DataFrame(rows); out[s].index.name = 'parcref'
    out[s].reset_index().to_parquet(os.path.join(D, f'thor_{s}.parquet'))
    print(s, out[s].shape, flush=True)


def cos_stats(A, B, seed=0):
    ids = A.index.intersection(B.index)
    a, b = A.loc[ids].values, B.loc[ids].values
    a = a / np.linalg.norm(a, axis=1, keepdims=True); b = b / np.linalg.norm(b, axis=1, keepdims=True)
    same = (a * b).sum(1)
    perm = np.random.default_rng(seed).permutation(len(ids))
    rnd = (a * b[perm]).sum(1)
    return dict(n=int(len(ids)), cos_same_median=float(np.median(same)), cos_random_median=float(np.median(rnd)),
                share_same_above_random_median=float((same > np.median(rnd)).mean()))


summ = dict(model='THOR-1.0-base (thor_v1_base, S1GRD + S2L2A, ground cover 1920 m (central crop), patch 8, merge mean)',
            dim=int(out[2018].shape[1]), params_m=round(sum(p.numel() for p in M.parameters()) / 1e6, 1),
            torch=torch.__version__, nonfinite=nonfinite, s_per_chip_median=round(float(np.median(secs)), 2),
            chips=len(secs), thor=cos_stats(out[2018], out[2025]), labels_read=False)
tm = {}
for s in (2018, 2025):
    fs = [os.path.join(ROOT, 'shared', 'data', 'embeddings', 'fm', 'tm', os.path.basename(f).replace('.npz', '.parquet'))
          for f in sorted(glob.glob(os.path.join(D, 'chips', f'{s}_*.npz')))]
    tm[s] = pd.concat([pd.read_parquet(f) for f in fs if os.path.exists(f)])
    if 'parcref' in tm[s].columns: tm[s] = tm[s].set_index('parcref')
summ['terramind_same_parcels'] = cos_stats(tm[2018], tm[2025])
json.dump(summ, open(os.path.join(ROOT, 'wp3_elms_effect', 'results', 'w3_4_thor_pilot_summary.json'), 'w'), indent=1)
print(json.dumps(summ, indent=1))
