# W2-5 protocol: the geostack ladder on the drought-legacy task

**Status: REGISTERED 15 December 2026, approved by the project lead, before any statistic is computed. No
embedding-based stress index has been built or looked at.**

## Why
The WP2 legacy test (does last season's stress carry into this season?) gave +0.20 with Sentinel-2 indices and a
four-season field normal. The within-field check, the closed form (W2-4) and the MODIS 16-season baseline showed this is
mostly an artefact of the short normal (about +0.13 with no carry-over at all) plus lasting differences between fields
(shuffled seasons +0.08); the true carry-over is at most about 0.05.

Paper 1 asks, task by task, whether each rung of the ladder (indices → one foundation model → stack → routing) adds
evidence or adds a shortcut. In option detection the shortcut was **who joins**. Here the analogous risk is **which field
it is**: an embedding that encodes soil, drainage and field identity strongly would make lasting field differences
look like legacy. This protocol tests whether a foundation-model stress index (i) reduces the short-baseline artefact,
(ii) leaves the substantive answer unchanged, and (iii) carries more or less persistent field identity than the indices.

## Frame (fixed; WP2 as run unless stated)
- **Fields:** the 381,400 WP2 cereal parcels; seasons **2017–2025** (T = 9; AlphaEarth has no 2026). The L0 result on
  2017–2026 is reported beside for continuity.
- **Normal:** each field's own 2017–2020 seasons (n = 4), as in WP2, for every rung.
- **Shocks, cells, errors:** ERA5-Land dry or heat shock for the field's cell, as registered; cell × season effects
  absorbed; errors clustered by ERA5 cell.

## The ladder (stress index S per parcel-season, z-scored against the field's own normal)
| Rung | Stress index |
|---|---|
| L0 | **Indices:** mean of July-NDVI and peak-NDVI z-scores (WP2 as run) |
| L1 | **AlphaEarth:** the season's 64-dimension embedding minus the field's 2017–2020 mean embedding, projected on a **shock axis**, then z-scored against the field's normal. The shock axis = mean anomaly in weather-shock seasons minus mean anomaly in non-shock seasons, fitted on the other regions (leave one region out). It uses weather, not NDVI, so L1 is not trained to copy L0 |
| L1+ | **Indices + AlphaEarth:** the mean of the L0 and L1 z-scores |
| L2 | **Stack:** *not run.* No other foundation model exists for 2021–2024 on these fields; extracting TESSERA for those seasons needs a download (permission first) and would be a separate entry |
| L3a | **Rule hand-off:** L0 where the season had at least 20 clear Sentinel-2 looks (`clear_looks`), L1 otherwise (20 = the 2017–2025 panel median; see the record) |

## Estimates per rung (same code path for every rung)
1. **Pooled T1** (S_t on S_t−1, cell × season effects): the published-style estimate.
2. **Anderson–Hsiao T1** (first differences, S_t−2 as instrument): the within-field estimate.
3. **Shuffled-season placebo** (seasons permuted within field): lasting field differences only.
4. **Artefact** = pooled − Anderson–Hsiao; 95% interval from 200 cell-cluster bootstrap resamples (seed 52).
5. **Field identity** (descriptive): share of S variance between fields (intraclass correlation over 2017–2025).
6. **Simulated no-carry-over value** for n = 4, T = 9 from the W2-4 closed form (+0.125 for z-scores), beside.

## Reading, fixed in advance
- **R1, AI reduces the artefact:** the L1 artefact is at most half the L0 artefact, and the bootstrap interval of
  (L0 artefact − L1 artefact) is above zero. Same rule for L1+ and L3a against L0.
  *Amended 16 December 2026 (before the real run):* R1 also requires the rung's artefact to be below that of its
  **noise twin**, the same rung built from random embeddings (seed 0), with the bootstrap interval of (twin − rung)
  above zero. Twins are reported for every AI rung.
- **R2, same substantive answer:** Anderson–Hsiao T1 within 0.05 of L0's for each rung (none should find a legacy
  that the indices and the MODIS long baseline rule out).
- **R3, AI carries more field identity:** L1 shuffled-season placebo above L0's with the bootstrap interval of the
  difference above zero. A *yes* here is the legacy-task analogue of the option-detection shortcut (embeddings see
  which field it is, as they saw who joins).
- **Rung verdict (for the Paper 1 matrix):** *helps* = R1 and R2 and not R3; *shortcut* = R3, or R1 failing with a
  larger pooled T1 than L0; *no gain* = otherwise.

## Expected and stated, not used in the rules
- The closed form says the artefact depends on n and T, not on the signal, for a field-normal z-score; so the prior is
  that **no representation removes it** (R1 fails for all rungs) and that design (a long normal or within-field
  estimators), not AI, is the fix. This is the result the legacy task would contribute to Paper 1.
- AlphaEarth embeddings summarise the whole year, not July and the peak, so L1 measures a different season window; its
  T1 is not expected to equal L0's.

## Limits
- One foundation model with a full annual series; L2 is not run.
- The shock axis is linear and national (per fold); a non-linear stress model could behave differently.
- Parcels sampled at the centre point (15 m); 2017 has thin Sentinel-2 coverage.

## Known before this draft
- All WP2 results (T1–T3, within-field check, W2-4, MODIS long baseline, Landsat W2-1) are published and known.
- AlphaEarth parcel embeddings for 2017–2025 exist locally (all 381,400 parcels); none has been used for stress, and no
  AlphaEarth-based legacy statistic has been computed. The only AlphaEarth facts known are from WP1 (harvest) and WP3
  (option detection).

## Record
| Date | Entry | Note |
|---|---|---|
| 2026-12-15 | Drafted as the legacy-task row of the Paper 1 ladder | For approval |
| 2026-12-15 | **Approved by the project lead and registered.** Before registration the L3a threshold was fixed from the data as the rule states: the median of `clear_looks` over all parcel-seasons 2017–2025 is **20** (quartiles 13 and 34; 3,432,600 parcel-seasons). The draft's placeholder of 6 was a guess and is replaced; only the distribution of `clear_looks` was read, no stress or legacy statistic | Registered |
| 2026-12-16 | **Amendment approved by the project lead before the real run: noise twins added to R1.** The synthetic check (random embeddings, code test only) reproduced the closed form exactly (noise-L1 artefact +0.125; Anderson–Hsiao −0.022, as the WP2 simulation with no carry-over) but showed that **L3a built from random embeddings passes R1** (artefact +0.084 against L0's +0.176): switching a field between two indices across seasons breaks the shared error of its normal whatever the second index contains. R1 now also requires the rung's artefact to be below its noise twin's (same rung from random embeddings, seed 0; interval of the difference above zero). Also seen in the synthetic run: L0 on 2017–2025 (pooled +0.156, Anderson–Hsiao −0.020, shuffled +0.058, consistent with the published 2017–2026 values) and the shuffled placebo of a pure-noise index (+0.060), so the shuffled placebo is mostly short-normal artefact; R3 is unchanged | Amendment |
| 2026-12-16 | **Result.** By the rules fixed in advance all three AI rungs read **helps** (R1 including the noise twin, R2, not R3). L1 AlphaEarth: pooled T1 −0.003, Anderson–Hsiao −0.007, artefact +0.004 (L0 +0.176; its noise twin +0.125), shuffled placebo −0.028, field identity 0.09. L1+: artefact +0.084 (twin +0.148). L3a: +0.065 (twin +0.084; twin − rung +0.015 to +0.025). **Caution recorded with the result, not a change to it:** the rules do not test that L1 measures crop stress. An index with almost no short-normal artefact and a *negative* shuffled placebo behaves unlike both the indices and noise; candidate explanations (the 2017–2020 normal contains the two shock seasons that define the shock axis, so the normal's mean and spread are dominated by the axis itself; low field-level variance once cell × season effects are removed) are untested. A validity check (L1 against L0 within cell × season, and the same projection with a placebo axis) is proposed as a separate entry before this result is used in Paper 1 | Result |
