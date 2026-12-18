"""THOR pilot, step 1 (w3_4_thor_pass_protocol.md, Stage 0; feasibility only, no labels read): rebuild the registered
W3-4 season composites (w3_4_fm_extract.composite, unchanged) for the first blocks of the W3-4 run order already
extracted for 2018 and 2025, until at least 200 parcels, and save each parcel's 224 x 224 chips (S2 12 bands, S1 VV/VH
in dB, float32) for embedding by THOR in its own environment.

Usage   PYTHONPATH=third_party/clay .venv-fm/bin/python w3_4_thor_pilot_chips.py
Output  shared/data/embeddings/thor_pilot/chips/{season}_{bx}_{by}.npz   (not public; temporary)
"""
import os, sys, time
import numpy as np, pandas as pd, pyproj

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import w3_4_fm_extract as fm

ROOT = fm.ROOT
OUT = os.path.join(ROOT, 'shared', 'data', 'embeddings', 'thor_pilot', 'chips'); os.makedirs(OUT, exist_ok=True)
SEAS = [2018, 2025]
fm.SEASONS = {y: f'{y}-04-15/{y}-07-31' for y in SEAS}

S = pd.read_parquet(os.path.join(ROOT, 'shared', 'data', 'parcels', 'w3_4_fm_sample.parquet'), columns=['parcref', 'lon', 'lat'])
P = S.groupby('parcref').agg(lon=('lon', 'first'), lat=('lat', 'first')).reset_index()
to_utm = pyproj.Transformer.from_crs(4326, fm.CRS, always_xy=True); fm.TO_LL = pyproj.Transformer.from_crs(fm.CRS, 4326, always_xy=True)
x, y = to_utm.transform(P.lon.values, P.lat.values)
P['cx'], P['cy'] = np.round(x / fm.RES) * fm.RES, np.round(y / fm.RES) * fm.RES
P['bx'], P['by'] = (P.cx // fm.BLOCK).astype(int), (P.cy // fm.BLOCK).astype(int)
blocks = sorted(P.groupby(['bx', 'by']).size().index, key=lambda b: (-b[1], b[0]))       # the W3-4 run order
QA = os.path.join(ROOT, 'shared', 'data', 'embeddings', 'fm', 'qa')
pick, n = [], 0
for b in blocks:
    if all(os.path.exists(os.path.join(QA, f'{s}_{b[0]}_{b[1]}.parquet')) for s in SEAS):
        pick.append(b); n += int(((P.bx == b[0]) & (P.by == b[1])).sum())
        if n >= 200: break
print(f'{len(pick)} blocks, {n} parcels', flush=True)
for b in pick:
    blk = P[(P.bx == b[0]) & (P.by == b[1])]
    for s in SEAS:
        f = os.path.join(OUT, f'{s}_{b[0]}_{b[1]}.npz')
        if os.path.exists(f):
            continue
        t0 = time.time()
        gb, s2, s1, nclear, n2, n1, nd = fm.composite(blk, s)
        ox, oy = gb.affine.c, gb.affine.f
        C2, C1 = [], []
        for cx, cy in zip(blk.cx.values, blk.cy.values):
            c0 = int(round((cx - fm.HALF * fm.RES - ox) / fm.RES)); r0 = int(round((oy - (cy + fm.HALF * fm.RES)) / fm.RES))
            C2.append(s2[:, r0:r0 + fm.CHIP, c0:c0 + fm.CHIP].copy()); C1.append(s1[:, r0:r0 + fm.CHIP, c0:c0 + fm.CHIP].copy())
        np.savez(f, parcref=blk.parcref.values.astype(str), s2=np.stack(C2), s1=np.stack(C1))
        print(f'{s} {b}: {len(blk)} parcels, {n2} S2 / {n1} S1 items, {time.time() - t0:.0f} s', flush=True)
