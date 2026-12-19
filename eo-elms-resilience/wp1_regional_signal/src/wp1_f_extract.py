"""WP1 Addendum F (wp1_regional_signal/results/wp1_addendum_f_complementarity_draft.md, registered 14 December 2026):
cutoff-bounded TerraMind and Clay v1.5 field embeddings, both cutoffs from one download per block-season.

Same imagery rules, models, float32 and field embedding as the registered W3-4 run (wp3_elms_effect/src/w3_4_fm_extract.py,
whose search, signing, standardising and embedding functions are reused unchanged). The only difference is how the
imagery is fetched: for each 10 km block and season, the scenes of 15 April-31 August are read once, and each cutoff's
composite is the per-pixel median over the daily mosaics dated up to that cutoff (15 July, 31 August). Daily mosaics
(grouped by solar day) do not depend on scenes from other days, so each composite is identical to one fetched for its
own window (project lead's decision of 15 December 2026: an exact-result saving).

Sample   shared/data/parcels/wp1_f_sample.parquet (wp1_f_sample.py): 28,800 field-seasons, 2018-2025; Clay on all fields.
Usage    PYTHONPATH=third_party/clay python wp1_f_extract.py [--limit N] [--workers 3] [--seasons 2018,...]
Output   shared/data/embeddings/wp1f/{jul15,aug31}/{tm,clay,qa}/{season}_{bx}_{by}.parquet   (not public; resumable:
         a task is done when both cutoffs' QA files exist)
THOR     --thor-spool DIR (added 19 December 2026, w3_4_thor_pass_protocol.md Stage 1; default off = run unchanged): per
         block-season and cutoff, the central 192 x 192 px of each field's chip (S2 12 bands, S1 VV/VH, float32) and the
         parcel references go to DIR/{cutoff}_{season}_{bx}_{by}.npz for wp1_f_thor_worker.py (.venv-thor), written
         before the QA file; the run waits while DIR holds more than --spool-cap-gb.
"""
import argparse, os, sys, time, traceback, warnings
from concurrent.futures import ThreadPoolExecutor, as_completed
import numpy as np, pandas as pd, pyproj, torch, yaml

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'wp3_elms_effect', 'src'))
import w3_4_fm_extract as fm                                   # noqa: E402  (registered W3-4 code, reused)

OUTROOT = os.path.join(ROOT, 'shared', 'data', 'embeddings', 'wp1f')
SAMPLE = os.path.join(ROOT, 'shared', 'data', 'parcels', 'wp1_f_sample.parquet')
CUTOFFS = {'jul15': '07-15', 'aug31': '08-31'}                 # composites start 15 April
log = fm.log


def done(task):
    (bx, by), s = task
    return all(os.path.exists(os.path.join(OUTROOT, t, 'qa', f'{s}_{bx}_{by}.parquet')) for t in CUTOFFS)


def composites(blk, season):
    """One download (15 April-31 August); per cutoff: S2 12-band and S1 2-band medians over daily mosaics up to the cutoff."""
    import odc.stac, pystac_client
    from odc.geo.geobox import GeoBox
    H, R = fm.HALF, fm.RES
    x0, y0 = blk.cx.min() - H * R, blk.cy.min() - H * R
    x1, y1 = blk.cx.max() + H * R, blk.cy.max() + H * R
    gb = GeoBox.from_bbox((x0, y0, x1, y1), crs=fm.CRS, resolution=R)
    lo, la = fm.TO_LL.transform([x0, x1, x0, x1], [y0, y0, y1, y1]); bbox = [min(lo), min(la), max(lo), max(la)]
    cat = pystac_client.Client.open(fm.STAC)
    window = f'{season}-04-15/{season}-{max(CUTOFFS.values())}'
    i2 = fm.search(cat, 'sentinel-2-l2a', bbox, window); i1 = fm.search(cat, 'sentinel-1-rtc', bbox, window)
    off = {}
    for it in i2:
        d = it.datetime.date().isoformat()
        off[d] = max(off.get(d, 0), 1000 if float(it.properties.get('s2:processing_baseline', '0')) >= 4 else 0)
    scl = odc.stac.load(fm.fresh_sign(i2), bands=['SCL'], geobox=gb, groupby='solar_day', pool=4)
    times = scl.time.values
    days = np.array([pd.Timestamp(t).strftime('%m-%d') for t in times])
    o = np.array([off[pd.Timestamp(t).date().isoformat()] for t in times], 'float32')[:, None, None]
    clear = ~scl.SCL.isin([0, 3, 8, 9, 10]).values; del scl
    keep = {t: days <= c for t, c in CUTOFFS.items()}
    s2 = {t: np.empty((12,) + clear.shape[1:], 'float32') for t in CUTOFFS}
    for k, b in enumerate(fm.S2B):
        ds = odc.stac.load(fm.fresh_sign(i2), bands=[b], geobox=gb, groupby='solar_day', pool=4)
        assert (ds.time.values == times).all(), 'S2 dates differ between bands'
        v = ds[b].values; del ds
        a = np.where(clear & (v > 0), np.clip(v.astype('float32') - o, 0, None), np.nan); del v
        with warnings.catch_warnings():
            warnings.simplefilter('ignore', RuntimeWarning)
            for t in CUTOFFS:
                s2[t][k] = np.nanmedian(a[keep[t]], axis=0)
        del a
    nclear = {t: clear[keep[t]].sum(0) for t in CUTOFFS}; del clear
    s1 = {t: np.empty((2,) + nclear[t].shape, 'float32') for t in CUTOFFS}
    n1 = {}
    for k, b in enumerate(('vv', 'vh')):
        ds = odc.stac.load(fm.fresh_sign(i1), bands=[b], geobox=gb, groupby='solar_day', pool=4)
        d1 = np.array([pd.Timestamp(t).strftime('%m-%d') for t in ds.time.values])
        v = ds[b].values; del ds
        with warnings.catch_warnings():
            warnings.simplefilter('ignore', RuntimeWarning)
            db = 10 * np.log10(np.where(v > 0, v, np.nan)); del v
            for t, c in CUTOFFS.items():
                s1[t][k] = np.nanmedian(db[d1 <= c], axis=0)
                n1[t] = int(sum(1 for it in i1 if it.datetime.strftime('%m-%d') <= c))
        del db
    n2 = {t: int(sum(1 for it in i2 if it.datetime.strftime('%m-%d') <= c)) for t, c in CUTOFFS.items()}
    return gb, s2, s1, nclear, n2, n1, {t: int(keep[t].sum()) for t in CUTOFFS}


def chips(task):
    (bx, by), season = task
    blk = fm.P[(fm.P.bx == bx) & (fm.P.by == by) & (fm.P.year == season)]     # this season's sample fields only
    t0 = time.time()
    gb, s2, s1, nclear, n2, n1, nd = composites(blk, season)
    ox, oy, C, H = gb.affine.c, gb.affine.f, fm.CHIP, fm.HALF
    out = {}
    for t in CUTOFFS:
        C2, C1, Q = [], [], []
        for cx, cy in zip(blk.cx.values, blk.cy.values):
            c0 = int(round((cx - H * fm.RES - ox) / fm.RES)); r0 = int(round((oy - (cy + H * fm.RES)) / fm.RES))
            a2 = s2[t][:, r0:r0 + C, c0:c0 + C]; a1 = s1[t][:, r0:r0 + C, c0:c0 + C]
            assert a2.shape == (12, C, C) and a1.shape == (2, C, C), (a2.shape, a1.shape)
            C2.append(a2.copy()); C1.append(a1.copy())
            Q.append((float(np.median(nclear[t][r0:r0 + C, c0:c0 + C])), float(np.mean(~np.isfinite(a2))), float(np.mean(~np.isfinite(a1)))))
        out[t] = (np.stack(C2), np.stack(C1), Q, dict(n2=n2[t], n1=n1[t], days=nd[t], fetch_s=round(time.time() - t0, 1), px=s2[t].shape[1] * s2[t].shape[2]))
    return task, blk, out


THOR_C0, THOR_PX = 16, 192                                     # central 1,920 m of the 224 px chip (THOR pilot settings)


def spool_size(d):
    return sum(os.path.getsize(os.path.join(d, f)) for f in os.listdir(d) if f.endswith('.npz'))


def spool(d, cap, task, blk, out):
    """Exact copies of what THOR needs, one file per cutoff; atomic (tmp + rename), so the worker never sees part of a file."""
    (bx, by), s = task
    while spool_size(d) > cap:                                    # bounded: wait for the THOR worker
        time.sleep(30)
    a, b = THOR_C0, THOR_C0 + THOR_PX
    for t in CUTOFFS:
        C2, C1 = out[t][0], out[t][1]
        f = os.path.join(d, f'{t}_{s}_{bx}_{by}.npz')
        with open(f + '.tmp', 'wb') as fh:
            np.savez(fh, s2=np.ascontiguousarray(C2[:, :, a:b, a:b]), s1=np.ascontiguousarray(C1[:, :, a:b, a:b]),
                     parcref=np.asarray(blk.parcref.values).astype(str))
        os.replace(f + '.tmp', f)


def load_models():
    """As in the registered W3-4 run (same weights, constants check and float32), into the fm module's globals."""
    from terratorch.registry import BACKBONE_REGISTRY
    from terratorch.models.backbones.terramind.model import terramind_register as TR
    fm.TMN = {k: (np.array(TR.v1_pretraining_mean[f'untok_{m}@224'], 'float32'), np.array(TR.v1_pretraining_std[f'untok_{m}@224'], 'float32'))
              for k, m in (('S2L2A', 'sen2l2a'), ('S1GRD', 'sen1grd'))}
    assert np.allclose(fm.TMN['S2L2A'][0][[0, 11]], [1390.458, 1857.648]) and np.allclose(fm.TMN['S1GRD'][1], [5.195, 5.890]), 'TerraMind constants changed'
    fm.TM = BACKBONE_REGISTRY.build('terramind_v1_base', modalities=['S2L2A', 'S1GRD'], pretrained=True, merge_method='mean').eval().float()
    from huggingface_hub import hf_hub_download
    from claymodel.module import ClayMAEModule
    md = yaml.safe_load(open(os.path.join(fm.CLAY_DIR, 'configs', 'metadata.yaml')))['sentinel-2-l2a']
    names = dict(zip(fm.CLAY_B, md['band_order']))
    fm.CLAY_IDX = [fm.S2B.index(b) for b in fm.CLAY_B]
    fm.CLM = np.array([md['bands']['mean'][names[b]] for b in fm.CLAY_B], 'float32'); fm.CLS = np.array([md['bands']['std'][names[b]] for b in fm.CLAY_B], 'float32')
    fm.WAVES = torch.tensor([md['bands']['wavelength'][names[b]] for b in fm.CLAY_B], dtype=torch.float32)
    m = ClayMAEModule.load_from_checkpoint(hf_hub_download('made-with-clay/Clay', 'v1.5/clay-v1.5.ckpt'), model_size='large',
                                           metadata_path=os.path.join(fm.CLAY_DIR, 'configs', 'metadata.yaml'), dolls=[16, 32, 64, 128, 256, 768, 1024],
                                           doll_weights=[1] * 7, mask_ratio=0.0, shuffle=False, map_location='cpu')
    fm.CLAY = m.model.encoder.eval().float(); del m
    log('models loaded (float32)')


def blocks(S):
    to_utm = pyproj.Transformer.from_crs(4326, fm.CRS, always_xy=True); fm.TO_LL = pyproj.Transformer.from_crs(fm.CRS, 4326, always_xy=True)
    x, y = to_utm.transform(S.lon.values, S.lat.values)
    S = S.assign(cx=np.round(x / fm.RES) * fm.RES, cy=np.round(y / fm.RES) * fm.RES)
    return S.assign(bx=(S.cx // fm.BLOCK).astype(int), by=(S.cy // fm.BLOCK).astype(int))


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--limit', type=int, default=0); ap.add_argument('--workers', type=int, default=3)
    ap.add_argument('--seasons', default=','.join(map(str, range(2018, 2026))))
    ap.add_argument('--dry', action='store_true', help='build and count tasks only (no models, no imagery)')
    ap.add_argument('--thor-spool', default='', help='spool directory for the THOR worker (default off)')
    ap.add_argument('--spool-cap-gb', type=float, default=4.0)
    a = ap.parse_args()
    for t in CUTOFFS:
        for d in ('tm', 'clay', 'qa'): os.makedirs(os.path.join(OUTROOT, t, d), exist_ok=True)
    torch.manual_seed(0); torch.set_num_threads(4); torch.set_default_dtype(torch.float32)
    seasons = [int(s) for s in a.seasons.split(',')]
    S = blocks(pd.read_parquet(SAMPLE)); S = S[S.year.isin(seasons)]
    tasks = []
    for s in seasons:                                           # each season's own sample fields; north to south as W3-4
        bl = sorted(S[S.year == s].groupby(['bx', 'by']).size().index, key=lambda b: (-b[1], b[0]))
        tasks += [(b, s) for b in bl if not done((b, s))]
    if a.limit: tasks = tasks[:a.limit]
    log(f'{len(S)} field-seasons, {len(tasks)} block-season tasks to do (both cutoffs from one download each)')
    if a.dry:
        return
    fm.P = S
    load_models()
    t0, n, fails = time.time(), 0, []
    with ThreadPoolExecutor(max_workers=a.workers) as ex:
        it = iter(tasks); live = {}
        for _ in range(a.workers):                                # bounded queue: finished chips are released at once
            t = next(it, None)
            if t: live[ex.submit(chips, t)] = t
        while live:
            fu = next(as_completed(live)); t = live.pop(fu)
            try:
                task, blk0, out = fu.result()
                if a.thor_spool:                                  # before the QA files that mark the task done
                    os.makedirs(a.thor_spool, exist_ok=True); spool(a.thor_spool, a.spool_cap_gb * 1e9, task, blk0, out)
                for tag in CUTOFFS:                               # embedding runs in this thread only
                    fm.OUT = os.path.join(OUTROOT, tag)
                    fm.embed(task, blk0, *out[tag])
                n += 1
            except Exception as e:
                fails.append(t); log('FAILED', t, repr(e)[:300]); traceback.print_exc()
            nt = next(it, None)
            if nt: live[ex.submit(chips, nt)] = nt
            if n and n % 10 == 0:
                el = time.time() - t0; log(f'{n}/{len(tasks)} tasks, {el / 3600:.1f} h, about {el / n * (len(tasks) - n) / 3600:.0f} h left')
    log('DONE' if not fails else f'FINISHED WITH {len(fails)} FAILED TASKS (rerun to retry)', f'{n} tasks in {(time.time() - t0) / 3600:.1f} h')


if __name__ == '__main__':
    main()
