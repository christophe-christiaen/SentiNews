"""WP1 Addendum F: completeness check of the extraction before scoring (record row of 28 December 2026). Reads embeddings and
extraction information only; no yield, no arm.
PASS needs, for both cutoffs and for TerraMind and Clay: every one of the 28,800 sample field-seasons present exactly once,
every value finite, no all-zero or constant vector. Exit code 1 otherwise, and scoring does not start. THOR is counted beside.
Reported, not a rule: share of chips with no clear Sentinel-2 pixel (s2_fill = 1) by season and cutoff.
Usage   python wp1_f_qc.py [--partial]   (--partial: code test on 1 file in 25, writes nothing)
Output  wp1_regional_signal/results/wp1_f_qc.md
"""
import glob, os, re, sys
import numpy as np, pandas as pd, pyarrow.parquet as pq

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
D = os.path.join(ROOT, 'shared', 'data'); EMB = os.path.join(D, 'embeddings', 'wp1f'); PART = '--partial' in sys.argv
year = lambda f: int(re.match(r'(\d{4})_', os.path.basename(f)).group(1))


def main():
    S = pd.MultiIndex.from_frame(pd.read_parquet(os.path.join(D, 'parcels', 'wp1_f_sample.parquet'))[['parcref', 'year']])
    assert len(S) == 28800 and S.is_unique
    L, ok = ['# WP1 Addendum F: extraction check before scoring', '', '| Cutoff | Model | files | sample field-seasons present | twice | non-finite | constant |', '|---|---|---|---|---|---|---|'], True
    for t in ('jul15', 'aug31'):
        for m in ('tm', 'clay', 'thor'):
            n, bad, const, ids = 0, 0, 0, []
            F = sorted(glob.glob(os.path.join(EMB, t, m, '*.parquet')))[::25 if PART else 1]
            for f in F:
                x = pd.read_parquet(f); x = x.set_index('parcref') if 'parcref' in x.columns else x
                ids.append(pd.MultiIndex.from_arrays([x.index, [year(f)] * len(x)]))
                v = x.select_dtypes('number').values
                bad += int((~np.isfinite(v)).any(1).sum()); const += int((v.std(1) == 0).sum()) if len(v) else 0
            I = pd.MultiIndex.from_tuples([i for a in ids for i in a]) if ids else pd.MultiIndex.from_arrays([[], []])
            I = I[I.isin(S)]; have, dup = I.nunique(), len(I) - I.nunique()
            if m != 'thor':
                ok &= have == len(S) and dup == 0 and bad == 0 and const == 0
            L.append(f'| {t} | {m} | {len(F):,} | {have:,} of {len(S):,} | {dup} | {bad} | {const} |')
        q = pd.concat([pd.read_parquet(f).assign(year=year(f)) for f in sorted(glob.glob(os.path.join(EMB, t, 'qa', '*.parquet')))])
        L.append(''); L.append(f'{t}: chips with no clear Sentinel-2 pixel, by season: ' + ', '.join(f'{y} {v:.3f}' for y, v in (q.s2_fill >= 1).groupby(q.year).mean().items()) + '.'); L.append('')
        if t == 'jul15':
            L += L[2:4]
    L += [f'**{"PASS: scoring may start." if ok else "FAIL: scoring does not start."}** THOR is not part of the rule (its arm is scored separately).', '']
    print('\n'.join(L))
    if not PART:
        open(os.path.join(ROOT, 'wp1_regional_signal', 'results', 'wp1_f_qc.md'), 'w').write('\n'.join(L))
        sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
