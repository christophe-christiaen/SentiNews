"""W3-Y step 1, the BetaEarth pilot (wp3_elms_effect/results/w3_y_betaearth_protocol.md; details fixed in the record of
2 January 2027 before the pilot was run): does the public imitation copy AlphaEarth, and its change, on our control fields?

Sample   whole 10.24 km blocks of the never-treated control sample in random order (seed 37) until 200 fields.
Imagery  Planetary Computer, calendar years 2018, 2019, 2020, 2025; per quarter one clear Sentinel-2 L2A date per field and the
         Sentinel-1 RTC pass nearest to it; Copernicus 30 m terrain. Single dates, never composites. Discarded after use.
Model    betaearth-segformer-film-robust (CC BY 4.0, Asterisk Labs), float32, 224 x 224 chips, weights loaded strictly.
         The package is imported from a local copy, not reproduced here. Values are read at the 10 m pixel holding the field
         point, as AlphaEarth's are. Annual value = mean of the unit vectors of the dates, rescaled to unit length.
No agreement identifier and no name field is read.

Usage   python w3_y_step1.py check                 (code check on one block outside the pilot)
        python w3_y_step1.py run [--workers 4]      (resumable)
        python w3_y_step1.py score
Output  shared/data/embeddings/betaearth/pilot/*.parquet (not public); wp3_elms_effect/results/w3_y_step1.json (aggregates)
"""
import argparse, glob, json, os, sys, threading, time, traceback
from concurrent.futures import ThreadPoolExecutor, as_completed
import numpy as np, pandas as pd, pyproj, torch

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.environ.get('BETAEARTH_SRC', os.path.join(ROOT, 'third_party_snapshots', 'betaearth_0.2.5', 'src')))
import w3_4_fm_extract as fx
from w3_4_fm_extract import log, fresh_sign, search, CRS, RES, CHIP, HALF, BLOCK, STAC

WEIGHTS = os.path.join(ROOT, 'shared', 'data', 'models', 'betaearth_segformer_film_robust', 'model.pt')
OUT = os.path.join(ROOT, 'shared', 'data', 'embeddings', 'betaearth', 'pilot')
PILOT = os.path.join(ROOT, 'shared', 'data', 'parcels', 'w3_y_pilot.parquet')
RES_JSON = os.path.join(ROOT, 'wp3_elms_effect', 'results', 'w3_y_step1.json')
CONTROLS = ['Buffer strips (control)', 'Management only (control)']
YEARS = [2018, 2019, 2020, 2025]
QUARTERS = [('01-01', '03-31'), ('04-01', '06-30'), ('07-01', '09-30'), ('10-01', '12-31')]
S2B = ['B02', 'B03', 'B04', 'B08', 'B05', 'B06', 'B07', 'B11', 'B12']      # the model's order
BAD = (0, 1, 3, 8, 9, 10)                                                  # scene classes the package rejects
MAXCLOUD, NCAND, NPICK, CLEAR, S1DAYS, S1TRY, DEMW = 70, 8, 2, 0.70, 12, 3, 1068
VARIANTS = ['all', 'optical', 'radar', 'all_offset_kept']
B = [f'B{k:02d}' for k in range(64)]
TO_UTM = pyproj.Transformer.from_crs(4326, CRS, always_xy=True); TO_LL = pyproj.Transformer.from_crs(CRS, 4326, always_xy=True)


def fields():
    S = pd.read_parquet(os.path.join(ROOT, 'shared', 'data', 'parcels', 'w3_4_fm_sample.parquet'), columns=['family', 'comp', 'parcref', 'lon', 'lat'])
    P = S[S.family.isin(CONTROLS) & (S.comp == 'A')].drop_duplicates('parcref').sort_values('parcref').reset_index(drop=True)
    x, y = TO_UTM.transform(P.lon.values, P.lat.values)
    P['cx'], P['cy'] = np.floor(x / RES) * RES, np.floor(y / RES) * RES     # lower-left corner of the pixel holding the point
    P['bx'], P['by'] = (P.cx // BLOCK).astype(int), (P.cy // BLOCK).astype(int)
    return P[['parcref', 'cx', 'cy', 'bx', 'by']]


def draw(P, n=200, seed=37):
    blocks = sorted(P.groupby(['bx', 'by']).size().index)
    order = np.random.default_rng(seed).permutation(len(blocks)); parts, k = [], 0
    for j, i in enumerate(order):
        g = P[(P.bx == blocks[i][0]) & (P.by == blocks[i][1])].iloc[:n - k]
        parts.append(g); k += len(g)
        if k >= n: break
    return pd.concat(parts, ignore_index=True), blocks[order[j + 1]]        # the pilot; the next block serves the code check


def load(items, bands, gb, resampling, **kw):
    import odc.stac
    for a in range(4):
        try:
            return odc.stac.load(fresh_sign(items), bands=bands, geobox=gb, groupby='solar_day', resampling=resampling, pool=4, **kw)
        except Exception:
            if a == 3: raise
            time.sleep(10 * (a + 1))


def grid(blk, pad):
    from odc.geo.geobox import GeoBox
    x0, y0 = blk.cx.min() - pad * RES, blk.cy.min() - pad * RES
    x1, y1 = blk.cx.max() + pad * RES, blk.cy.max() + pad * RES
    gb = GeoBox.from_bbox((x0, y0, x1, y1), crs=CRS, resolution=RES)
    lo, la = TO_LL.transform([x0, x1, x0, x1], [y0, y0, y1, y1])
    # top-left pixel of each field's window: the field pixel sits at (pad, pad)
    c = np.round((blk.cx.values - gb.affine.c) / RES).astype(int); r = np.round((gb.affine.f - blk.cy.values) / RES).astype(int) - 1
    return gb, [min(lo), min(la), max(lo), max(la)], r, c


DEM, DEML = {}, threading.Lock()


def terrain(cat, blk, key):
    """Terrain chips scaled 0-1 over a 10.68 km window centred on the field (the package's own test-cell size)."""
    with DEML:
        if key in DEM: return DEM[key]
    from betaearth.modeling_betaearth import normalise_dem
    h = DEMW // 2; gb, bbox, r, c = grid(blk, h + 1)
    its = list(cat.search(collections=['cop-dem-glo-30'], bbox=bbox).item_collection())
    v = load(its, ['data'], gb, 'bilinear', dtype='float32', nodata=np.nan).data.values
    d = np.where(np.isfinite(v).any(0), np.nanmax(np.where(np.isfinite(v), v, -np.inf), 0), 0).astype('float32')
    out = []
    for i, j in zip(r, c):
        w = d[i - h:i + h, j - h:j + h]; assert w.shape == (DEMW, DEMW), w.shape
        out.append(normalise_dem(w[None])[:, h - HALF:h + HALF, h - HALF:h + HALF])
    with DEML: DEM[key] = np.stack(out)
    return DEM[key]


def fetch(task):
    """One block-year: for every field and quarter, one clear optical chip and the nearest radar chip."""
    import pystac_client
    (bx, by), year = task; blk = P[(P.bx == bx) & (P.by == by)]; t0 = time.time()
    cat = pystac_client.Client.open(STAC); gb, bbox, r, c = grid(blk, HALF + 1)
    cut = lambda a, i: a[..., r[i] - HALF:r[i] + HALF, c[i] - HALF:c[i] + HALF]
    dem = terrain(cat, blk, (bx, by)); rows = []
    i2 = search(cat, 'sentinel-2-l2a', bbox, f'{year}-01-01/{year}-12-31'); i1 = search(cat, 'sentinel-1-rtc', bbox, f'{year}-01-01/{year}-12-31')
    day = lambda it: it.datetime.date().isoformat()
    passes = {}
    for it in i1:
        if 'vv' not in it.assets or 'vh' not in it.assets: continue            # single- or HH-polarised scenes cannot feed the model
        passes.setdefault((day(it), it.properties.get('sat:orbit_state')), []).append(it)
    for q, (a, b) in enumerate(QUARTERS):
        days = {}
        for it in i2:
            if f'{year}-{a}' <= day(it) <= f'{year}-{b}': days.setdefault(day(it), []).append(it)
        cc = {d: min(float(i.properties.get('eo:cloud_cover', 100)) for i in v) for d, v in days.items()}
        cand = sorted([d for d in days if cc[d] < MAXCLOUD], key=lambda d: (cc[d], d))[:NCAND]
        if not cand: continue
        share = np.full((len(cand), len(blk)), np.nan)
        scl = load([i for d in cand for i in days[d]], ['SCL'], gb, 'nearest').SCL
        sd = [pd.Timestamp(t).date().isoformat() for t in scl.time.values]; ok = ~np.isin(scl.values, BAD); del scl
        for k, d in enumerate(cand):
            if d not in sd: continue
            for f in range(len(blk)):
                w = cut(ok[sd.index(d)], f)
                if w[HALF - 2:HALF + 3, HALF - 2:HALF + 3].all() and w.mean() >= CLEAR: share[k, f] = w.mean()
        pick, left = [], np.isfinite(share).any(0)
        while left.any() and len(pick) < NPICK:                            # fewest dates that serve the most fields
            n = (np.isfinite(share) & left).sum(1); k = int(np.argmax(n)); pick.append(k); left &= ~np.isfinite(share[k])
        for k in pick:
            d = cand[k]
            mine = [f for f in range(len(blk)) if np.isfinite(share[k, f]) and k == pick[int(np.nanargmax(share[pick, f]))]]
            if not mine: continue
            ds = load(days[d], S2B, gb, 'bilinear'); s2 = np.stack([ds[x].values[0] for x in S2B]).astype('float32'); del ds
            off = max(1000 if float(i.properties.get('s2:processing_baseline', '0')) >= 4 else 0 for i in days[d])
            need = set(mine); gap = lambda p: abs((pd.Timestamp(p[0]) - pd.Timestamp(d)).days)
            for p in sorted([p for p in passes if gap(p) <= S1DAYS], key=lambda p: (gap(p), p[0], str(p[1])))[:S1TRY]:
                if not need: break
                ds = load(passes[p], ['vv', 'vh'], gb, 'bilinear', nodata=-32768); s1 = np.stack([ds[x].values[0] for x in ('vv', 'vh')]); del ds
                s1 = np.where(np.isfinite(s1) & (s1 > 0), s1, -32768).astype('float32')
                for f in sorted(need):
                    w = cut(s1, f)
                    if (w > 0).all(0).mean() >= 0.95 and (w[:, HALF, HALF] > 0).all():
                        need.discard(f)
                        rows.append(dict(f=f, q=q + 1, d=d, off=off, s2=cut(s2, f).copy(), s1=w.copy(), gap=gap(p), clear=share[k, f],
                                         doy=pd.Timestamp(d).dayofyear, doy1=pd.Timestamp(p[0]).dayofyear))
    return task, blk, dem, rows, time.time() - t0


def model():
    import segmentation_models_pytorch as smp
    import betaearth.modeling_betaearth as bm
    fpn = smp.FPN                                      # no ImageNet download: every weight comes from the released file
    bm.smp.FPN = lambda **k: fpn(**{**k, 'encoder_weights': None})
    e = bm.SegFormerEncoder(embed_dim=64, encoder_name='mit_b2', fusion_dim=256, time_embed_dim=128); bm.smp.FPN = fpn
    e.load_state_dict(torch.load(WEIGHTS, map_location='cpu', weights_only=True), strict=True)
    return bm, e.eval().float()


def pixel(enc, x):
    """Encoder output at the field pixel only; the fusion layers are 1 x 1, so nothing else is needed."""
    o = enc(torch.from_numpy(x)); assert o.shape[-2:] == (CHIP, CHIP), o.shape
    return o[:, :, HALF:HALF + 1, HALF:HALF + 1].clone()


@torch.no_grad()
def embed(bm, e, s2, off, s1, dem, doy, doy1, f, bs=4):
    """Unit vectors per chip for the input sets; encoder outputs are shared between them."""
    out = {v: [] for v in VARIANTS}; uf, first, inv = np.unique(f, return_index=True, return_inverse=True)
    TD = torch.cat([pixel(e.dem_encoder, dem[first[i:i + bs]].astype('float32')) for i in range(0, len(uf), bs)])     # terrain once per field
    for i in range(0, len(s2), bs):
        j = slice(i, i + bs); o = off[j][:, None, None, None].astype('float32')
        raw = s2[j]; adj = np.clip(raw - o, 0, None)
        FO = pixel(e.s2l2a_encoder, adj / 10000.0); FS = pixel(e.s1_encoder, np.stack([bm.normalise_s1(a) for a in s1[j]]).astype('float32'))
        FD = TD[torch.from_numpy(inv[j])]; Z = torch.zeros_like(FO)
        t, t1 = torch.from_numpy(doy[j]), torch.from_numpy(doy1[j])
        FR = pixel(e.s2l2a_encoder, raw / 10000.0) if o.any() else FO
        sets = dict(all=[Z, e.time_cond(FO, t), e.time_cond(FS, t), FD], optical=[Z, e.time_cond(FO, t), Z, Z], radar=[Z, Z, e.time_cond(FS, t1), Z],
                    all_offset_kept=[Z, e.time_cond(FR, t), e.time_cond(FS, t), FD])
        for v, fs in sets.items():
            p = e.fusion(torch.cat(fs, 1))[:, :, 0, 0]; out[v].append((p / p.norm(dim=1, keepdim=True)).numpy())
    return {v: np.concatenate(a) for v, a in out.items()}


def stack(blk, dem, rows):
    g = lambda k: np.array([r[k] for r in rows])
    return np.stack([r['s2'] for r in rows]), g('off'), np.stack([r['s1'] for r in rows]), dem[g('f')], g('doy'), g('doy1'), g('f')


def annual(blk, rows, E):
    f = np.array([r['f'] for r in rows]); parts = []
    for v, a in E.items():
        m = pd.DataFrame(a, columns=B).groupby(f).mean(); m = m.div(np.linalg.norm(m.values, axis=1), axis=0).astype('float32')
        m.insert(0, 'n_dates', pd.Series(f).value_counts().reindex(m.index).values); m.insert(0, 'variant', v); m.insert(0, 'parcref', blk.parcref.values[m.index])
        parts.append(m)
    return pd.concat(parts, ignore_index=True)


def run(workers):
    global P
    P, _ = draw(fields()); P.to_parquet(PILOT, index=False); os.makedirs(OUT, exist_ok=True)
    blocks = list(P.groupby(['bx', 'by'], sort=False).size().index); dst = lambda t: os.path.join(OUT, f'{t[1]}_{t[0][0]}_{t[0][1]}')
    tasks = [(b, y) for b in blocks for y in YEARS if not os.path.exists(dst((b, y)) + '.json')]
    log(f'{len(P)} fields, {len(blocks)} blocks; {len(tasks)} block-years to do')
    bm, e = model(); torch.set_num_threads(6); room = threading.Semaphore(workers + 2)

    def guarded(t):
        room.acquire()                                 # keeps waiting imagery within memory
        try: return fetch(t)
        except BaseException: room.release(); raise
    for attempt in (1, 2):
        fails, t0 = [], time.time()
        with ThreadPoolExecutor(workers) as ex:
            fut = {ex.submit(guarded, t): t for t in tasks}
            for n, fu in enumerate(as_completed(fut), 1):
                t = fut[fu]
                try:
                    _, blk, dem, rows, fs = fu.result()
                except Exception as x:
                    fails.append(t); log('FAILED', t, repr(x)[:200]); traceback.print_exc(); continue
                try:
                    t1 = time.time()
                    if rows: annual(blk, rows, embed(bm, e, *stack(blk, dem, rows))).to_parquet(dst(t) + '.parquet', index=False)
                    json.dump(dict(fields=len(blk), field_dates=len(rows), fetch_s=fs, embed_s=time.time() - t1, done=time.time(),
                                   gap=[r['gap'] for r in rows], q=[r['q'] for r in rows]), open(dst(t) + '.json', 'w'))
                finally:
                    del rows; fu._result = None; room.release()
                log(f'{n}/{len(tasks)} block-years, {(time.time() - t0) / 60:.0f} min')
        json.dump(dict(wall_s=time.time() - t0, tasks=len(tasks) - len(fails), workers=workers), open(os.path.join(OUT, f'timing_{int(t0)}.json'), 'w'))
        if not fails: break
        tasks = fails
    log('DONE' if not fails else f'FINISHED WITH {len(fails)} FAILED', len(tasks))
    if fails: sys.exit(1)


def alpha(keep):
    import option_detection as od
    return {y: od.emb_year([y], keep) for y in YEARS}


def score():
    Q = pd.read_parquet(PILOT); A = alpha(set(Q.parcref)); F = fields()
    D = pd.concat([pd.read_parquet(f).assign(year=int(os.path.basename(f)[:4])) for f in glob.glob(os.path.join(OUT, '*_*_*.parquet'))], ignore_index=True)
    out = {'fields': len(Q), 'blocks': int(Q.groupby(['bx', 'by']).ngroups), 'variants': {}}
    cor = lambda a, b: (((a - a.mean(1, keepdims=True)) * (b - b.mean(1, keepdims=True))).sum(1) / (a.std(1) * b.std(1) * a.shape[1]))
    for v in VARIANTS:
        E = {y: D[(D.variant == v) & (D.year == y)].set_index('parcref')[B] for y in YEARS}; r = {'similarity': {}, 'n': {}}
        for y in YEARS:
            a = A[y].reindex(E[y].index).values; s = (a * E[y].values).sum(1) / np.linalg.norm(a, axis=1)
            r['similarity'][y] = float(np.nanmedian(s)); r['n'][y] = int(np.isfinite(s).sum())
        ix = E[2018].index.intersection(E[2019].index).intersection(E[2025].index)
        ch = lambda G: G[2025].reindex(ix).values - (G[2018].reindex(ix).values + G[2019].reindex(ix).values) / 2
        da, db = ch(A), ch(E); c = cor(da, db); c0 = cor(da - da.mean(0), db - db.mean(0))
        r.update(change_n=len(ix), change_corr=float(np.median(c)), change_corr_iqr=[float(np.quantile(c, k)) for k in (.25, .75)],
                 change_corr_common_shift_removed=float(np.median(c0)))
        out['variants'][v] = r
    T = [json.load(open(f)) for f in glob.glob(os.path.join(OUT, 'timing_*.json'))]; W = sum(t['wall_s'] for t in T); K = sum(t['tasks'] for t in T)
    J = [json.load(open(f)) for f in glob.glob(os.path.join(OUT, '20*_*_*.json'))]
    fb = F.groupby(['bx', 'by']).ngroups
    hrs = max(W / K * fb * len(YEARS), W / len(Q) * len(F)) / 3600
    out['dates_per_field_year'] = sum(j['field_dates'] for j in J) / (len(Q) * len(YEARS))
    out['full_run_hours'] = hrs; a = out['variants']['all']
    out['gates'] = {'a_similarity': all(x >= 0.80 for x in a['similarity'].values()), 'b_change': a['change_corr'] >= 0.5, 'c_time': hrs < 72}
    out['go_on'] = all(out['gates'].values())
    json.dump(out, open(RES_JSON, 'w'), indent=1); print(json.dumps(out, indent=1))


def check(years):
    """One block outside the pilot: shortcut equals the package's own predict(); inputs look right; similarity catches input errors."""
    global P
    F = fields(); _, b = draw(F); P = F[(F.bx == b[0]) & (F.by == b[1])].iloc[:3]
    torch.set_num_threads(2); bm, e = model()
    for y in years:
        _, blk, dem, rows, fs = fetch((b, y)); s2, off, s1, dm, doy, doy1, f = stack(blk, dem, rows)
        t1 = time.time(); E = embed(bm, e, s2, off, s1, dm, doy, doy1, f)
        log(y, f'{len(blk)} fields, {len(rows)} field-dates, fetch {fs:.0f} s, embed {time.time() - t1:.0f} s')
        for r in rows: print('  ', r['f'], r['d'], 'offset', r['off'], 'radar gap', r['gap'], f"clear {r['clear']:.2f}", 'B04/B08 at field', r['s2'][2, HALF, HALF], r['s2'][3, HALF, HALF], 'VV', round(float(r['s1'][0, HALF, HALF]), 4))
        m = bm.BetaEarth(e, device='cpu'); x = np.clip(s2[0] - off[0], 0, None) / 10000
        for v, kw in (('all', dict(s2_l2a=x, s1=bm.normalise_s1(s1[0]), dem=dm[0], doy=int(doy[0]))), ('optical', dict(s2_l2a=x, doy=int(doy[0]))), ('radar', dict(s1=bm.normalise_s1(s1[0]), doy=int(doy1[0])))):
            print('  ', v, 'largest difference from predict():', float(np.abs(m.predict(normalise=False, **kw)[HALF, HALF] - E[v][0]).max()))
        a = alpha(set(blk.parcref))[y].reindex(blk.parcref).values
        for v, g in annual(blk, rows, E).groupby('variant'): print('  ', v, 'similarity', np.round((a[[list(blk.parcref).index(p) for p in g.parcref]] * g[B].values).sum(1), 3))


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('step', choices=['check', 'run', 'score']); ap.add_argument('--workers', type=int, default=4); ap.add_argument('--years', default='2019,2025'); a = ap.parse_args()
    {'check': lambda: check([int(y) for y in a.years.split(',')]), 'run': lambda: run(a.workers), 'score': score}[a.step]()
