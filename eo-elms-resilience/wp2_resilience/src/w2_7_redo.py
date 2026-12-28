"""W2-7: after w2_7_gee_replace.py, delete the outputs of tile-seasons whose search box meets the footprint of a newly
replaced scene, so w2_7_prithvi_extract.py redoes them with the replacement (rule in the W2-7 record, 24 December 2026).
Handled replacements are kept in shared/data/embeddings/prithvi/redone.json. Prints 'REDO n' (n tile-seasons deleted).

Usage   .venv-fm/bin/python wp2_resilience/src/w2_7_redo.py [--dry]
"""
import json, os, re, sys
import pystac_client
from shapely.geometry import box, shape

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import w2_7_prithvi_extract as x

DONE_F, RUN_F = os.path.join(x.EMB, 'redone.json'), os.path.join(x.EMB, 'run_info.jsonl')


def main():
    dry = '--dry' in sys.argv
    rep = json.load(open(os.path.join(x.EMB, 'replacements.json')))
    done = json.load(open(DONE_F)) if os.path.exists(DONE_F) else []
    new = [h for h in rep if h not in done]
    lines = [l for l in open(RUN_F) if l.strip()]; runs = [json.loads(l) for l in lines]
    scenes = {}
    for h in new:
        a, pr, d, tier = re.match(r'(L[CO]0[89]_L2SP)_(\d{6})_(\d{8})_\d{8}_(02_T[12])_', os.path.basename(h)).groups()
        scenes[f'{a}_{pr}_{d}_{tier}'] = int(d[:4])
    hit = set()
    if scenes:
        col = pystac_client.Client.open('https://planetarycomputer.microsoft.com/api/stac/v1').get_collection('landsat-c2-l2')
        for i, y in scenes.items():
            it = col.get_item(i); assert it is not None, i
            g = shape(it.geometry)
            for r in runs:
                if r['season'] == y and g.intersects(box(*x.geobox(*map(int, r['tile'].split('_')))[1])):
                    hit.add((y, r['tile']))
    x.log('new replaced files', len(new), 'scenes', sorted(scenes), 'tile-seasons', sorted(hit))
    if not dry:
        for y, t in hit:
            for p in [os.path.join(x.CACHE, str(y), t + '.npz')] + [os.path.join(x.EMB, s, str(y), t + '.parquet') for s in 'abc']:
                if os.path.exists(p):
                    os.remove(p)
        with open(RUN_F + '.tmp', 'w') as f:
            f.writelines(l for l, r in zip(lines, runs) if (r['season'], r['tile']) not in hit)
        os.replace(RUN_F + '.tmp', RUN_F)
        json.dump(sorted(set(done) | set(new)), open(DONE_F, 'w'), indent=1)
    print('REDO', len(hit))


if __name__ == '__main__':
    main()
