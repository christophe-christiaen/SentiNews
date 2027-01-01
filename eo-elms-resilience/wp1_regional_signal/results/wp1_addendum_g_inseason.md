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
| 2027-01-01 | **Check 1 passed:** the released weights (loaded in weights-only mode, PyTorch 2.2.2) reproduce the authors' demonstration window to four decimals in all 12 months (0.9041 in January to 0.9357 in December) | Check |
| 2027-01-01 | **Imagery choices fixed before the export, no yield read.** Earth Engine replaces the authors' Planetary Computer source. Their recipe is kept: scenes under 80% cloud, no pixel cloud mask, monthly median, bilinear 10 m, UTM grid. Their 2024 training files carry the +1000 reflectance offset, which Earth Engine removes, so **+1000 is added back in every season**. One tile per satellite pass is used. Rebuilding their demonstration window this way gives a mean absolute difference of 0 (August) to 21 units (February to July), 176 in January (reflectance × 10,000); counting overlapping tiles separately, or keeping all cloud levels, matches worse. Previous-year AlphaEarth is read at the parcel point. Code `shared/src/gee_s2_monthly_patches.py` | Implementation |
| 2027-01-01 | **Inputs and embeddings complete, no yield read.** 28,800 of 28,800 field-seasons present and finite, no failed block. Field-months with no scene: 0 in 2019 to 2021; at most 0.3% in 2018 (April), 3.2% in 2022 (February, May), 2.1% in 2023 (April, July), 4.6% in 2024 (February, April), 2.4% in 2025 (February). Output equals the authors' own inference function at the centre pixel, and the June output does not depend on later months (both to 1e-5). **The student transfers to English fields:** mean cosine with the true same-year AlphaEarth is 0.957 to 0.964 in June and 0.959 to 0.969 in August, against 0.902 to 0.916 for last year's vector; the June output is closer than last year's in 82 to 90% of fields | Check |
| 2027-01-01 | **Scoring choices fixed before any yield is read.** A8 adds the embedding to the registered A0 of each case; "plain Sentinel-2 + weather" is the ridge model of the first run. H9 uses Addendum D's published D1. Reported beside, not read: plain + In-Season; and A0 + last year's AlphaEarth taken from the same sample and points (the student's own prior), to separate the in-season part from the prior. A0 must equal the published Addendum F value to 1e-6 or the run stops. Code `wp1_regional_signal/src/wp1_g_score.py` | Implementation |
| 2027-01-01 | **Scored: adopted in none of six cases. H8 no, H9 no** ([results](wp1_addendum_g.md)). A8 is below the better index model in all six, by 0.03 to 0.15 in R², and still below it with its best year left out. Dry-year error falls in one case only (wheat, mid-July: 0.294 to 0.270), without a gain in R². Reading: the student supplies a close stand-in for the same-year AlphaEarth vector by June (cosine 0.96), and the harvest model still does not improve, so lateness does not explain AlphaEarth's failure in this task. This agrees with Addendum D, where the season's own AlphaEarth, added after the season, did not help either. Limits: 64 region-years, region medians, five components, one student that reads Sentinel-2 only; it says nothing about single farms. Before the real run, the R² of the leave-best-year-out check was changed to the registered definition (the synthetic test had used random embeddings only) | Result |
