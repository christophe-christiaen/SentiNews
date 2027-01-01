# WP1 Addendum G: an in-season AlphaEarth student in the harvest nowcast

**Status: REGISTERED 1 January 2027, approved by the project lead unchanged, before any download, export or statistic.** Written knowing every Addendum D and F result.

## Why
AlphaEarth arrives after the year ends, so Addendum D could use only last year's. The In-Season student (anonymous ICLR 2027
submission) predicts this year's AlphaEarth vector from the months seen so far. It tests whether *lateness* was the problem.

## Arm
**A8 = index model + In-Season embedding** (64 numbers), 5 principal components per training fold, region medians, functions and
folds of `wp1_f_score.py`. Inputs: monthly Sentinel-2 L2A medians (12 bands, 15 × 15 pixels) for complete months only, January to
June (mid-July cutoff) or August (end of August), plus the previous year's AlphaEarth patch centre. Same 28,800 field-seasons.

## Rule (stricter than Addendum F, because of its winter barley case)
Adopted for a crop and cutoff only if A8 is at least 0.02 in R² above **both** index models (the registered A0 and plain
Sentinel-2 + weather) with dry-year error not above either. The largest single-year share of any gain is reported.
| | Reading | Rule |
|---|---|---|
| H8 | The in-season student helps | A8 adopted in any case; **"robust"** only if the gain stays above 0.02 with its best year left out |
| H9 | Timeliness is the reason | H8, and A8 at least 0.02 above last year's AlphaEarth (Addendum D, D1) in that case |

Expectation: no adoption. With 64 region-years, a fifth in-season model is unlikely to change the answer; a null closes the
"AlphaEarth is only late" explanation at regional level.

## Checks before scoring
The authors' demonstration window reproduces their stored output; all 28,800 field-seasons present and finite; monthly gaps
enter as zeros, as in their code, with the share reported by season.

## Data, licence, cost
Weights (3.8 MB) are already in the private snapshot. **No licence is stated:** private evaluation only, none of its code
published, cited as an anonymous submission. Earth Engine export of about 1.2 GB before compression; model time is small.

## Record
| Date | Entry | Type |
|---|---|---|
| 2027-01-01 | **Approved by the project lead and registered**, with the download and the Earth Engine exports it names. Nothing downloaded, exported or computed yet | Registration |
