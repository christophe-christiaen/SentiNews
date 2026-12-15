"""WP1 Addendum F, check before the full extraction (record of 15 December 2026): on one test block-season, the 15 July
composite built from the one-download script must equal, pixel by pixel, a composite fetched for 15 April-15 July alone
with the registered W3-4 code. Any difference stops the run. Also times the block (the registered test-block estimate).

Usage   PYTHONPATH=third_party/clay python wp1_f_check.py [--season 2018]
Output  wp1_regional_signal/results/wp1_f_check.md
"""
import argparse, os, time
import numpy as np, pandas as pd
import wp1_f_extract as fx

fm = fx.fm


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--season', type=int, default=2018); a = ap.parse_args()
    S = fx.blocks(pd.read_parquet(fx.SAMPLE)); S = S[S.year == a.season]
    b = sorted(S.groupby(['bx', 'by']).size().index, key=lambda b: (-b[1], b[0]))[0]
    blk = S[(S.bx == b[0]) & (S.by == b[1])]
    t0 = time.time(); _, s2, s1, nclear, n2, n1, nd = fx.composites(blk, a.season); t_once = time.time() - t0
    fm.SEASONS = {a.season: f'{a.season}-04-15/{a.season}-07-15'}
    t0 = time.time(); _, s2r, s1r, ncr, n2r, n1r, ndr = fm.composite(blk, a.season); t_ref = time.time() - t0
    eq = lambda x, y: bool(x.shape == y.shape and np.array_equal(x, y, equal_nan=True))
    res = {'S2': eq(s2['jul15'], s2r), 'S1': eq(s1['jul15'], s1r), 'clear count': eq(nclear['jul15'], ncr),
           'S2 scenes': n2['jul15'] == n2r, 'S1 scenes': n1['jul15'] == n1r, 'S2 days': nd['jul15'] == ndr}
    ok = all(res.values())
    L = ['# WP1 Addendum F: one-download check', '',
         f'Block {b}, season {a.season}, {len(blk)} sample fields. 15 July composite from the one-download script against a '
         'composite fetched for 15 April–15 July alone with the registered W3-4 code.', '',
         '| Item | Identical |', '|---|---|'] + [f'| {k} | {"yes" if v else "**no**"} |' for k, v in res.items()] + [
         '', f'**{"PASS: the full run may start." if ok else "FAIL: the run does not start; the difference is recorded."}**', '',
         f'Time: one download for both cutoffs {t_once / 60:.1f} min; the 15 July window alone {t_ref / 60:.1f} min '
         f'(S2 scenes to 31 August {n2["aug31"]}, to 15 July {n2["jul15"]}).', '']
    open(os.path.join(fm.ROOT, 'wp1_regional_signal', 'results', 'wp1_f_check.md'), 'w').write('\n'.join(L))
    print('\n'.join(L))


if __name__ == '__main__':
    main()
