# W2-5b protocol: is the AlphaEarth stress index (L1) a stress measure?

**Status: REGISTERED 17 December 2026, approved by the project lead, before any real-data statistic is computed. The
only W2-5 statistics known are those in the W2-5 result row (published, c4ab376).**

## Why
By the rules fixed in advance, W2-5 read **helps** for all three AI rungs on the drought-legacy task. The headline is
L1 (AlphaEarth): short-normal artefact +0.004 against +0.176 for the indices (L0) and +0.125 for its noise twin. But
L1 behaves unlike both: its **pooled** T1 is already about zero (−0.003), when the W2-4 closed form gives +0.125 for
*any* field-normal z-score with n = 4 and no carry-over, and its shuffled-season placebo is negative (−0.028; L0
+0.058, pure noise about +0.060). The W2-5 rules test whether the artefact falls, not whether L1 measures crop stress.
An index that measures something other than stress, or whose construction cancels the artefact mechanically, would also
pass. This entry decides which, before the W2-5 result is used in the Paper 1 ladder.

## Frame (W2-5 as registered, unchanged)
381,400 cereal parcels; seasons 2017–2025; field normal 2017–2020 (n = 4); ERA5-Land dry or heat shock; cell × season
effects; cell-cluster bootstrap (B = 200, seed 52); the W2-5 code path (`per_cell_sums`, `icc`) for every estimate.
L1 as registered (leave-one-region-out shock axis, field-normal z-score, clipped ±6).

## Checks
| Check | What is computed | Question |
|---|---|---|
| **V1 Agreement with the indices** | Correlation of L1 with L0 after removing cell × season means (both demeaned the same way), pooled over parcel-seasons; cell-bootstrap interval. Also on the raw anomalies, before z-scoring | Does L1 move with NDVI stress *within* a place and season? |
| **V2 Held-out shock response** | Mean L1 in shock seasons minus non-shock seasons, region by region with the axis fitted on the other regions (as registered), **seasons 2021–2025 only** (outside the normal); cell-bootstrap interval | Does the axis transfer to regions and seasons it was not fitted on? |
| **V3 Placebo axes on real embeddings** | L1 rebuilt with the same steps but (a) 20 random directions (seeds 100–119) and (b) one axis fitted with shock labels permuted across cells within each season (seed 7). Pooled T1, Anderson–Hsiao T1 and artefact for each (point values; no bootstrap) | Is the near-zero artefact a property of the shock axis, or of AlphaEarth's time structure whatever the direction? |
| **V4 Normal contamination** | L1 rebuilt with the shock axis fitted on 2021–2025 anomalies only (no normal season used to fit it); artefact with interval | Does the result depend on the normal containing the seasons that define the axis? |
| **D Descriptive (no rule)** | Share of L1 values clipped at ±6 (L0 and noise twin beside); distribution of each field's normal-season SD of the projection; lag-1 within-field correlation of the raw projection; share of parcel-seasons in shock by year 2017–2025 | Mechanical explanations: tiny normal SD and clipping; persistent embedding drift; which normal seasons are shocks |

## Reading, fixed in advance
- **V1 passes:** demeaned correlation of L1 with L0 at least **0.10**, interval above zero.
- **V2 passes:** the held-out shock-minus-non-shock difference is **negative** (more stressed in shock seasons), interval
  below zero, and negative in at least two-thirds of the regions with 1,000 or more parcels (London is likely thin;
  every region is reported).
- **V3 passes:** L1's artefact is below **all 21** placebo-axis artefacts *and* at least 0.05 below their median.
  *Fails* if the placebo median is within 0.05 of L1's artefact (any direction in AlphaEarth gives the same near-zero
  artefact, so the shock axis is not what removes it).
- **V4 passes:** the 2021–2025-axis artefact is within 0.05 of L1's and below half of L0's.

**Verdict for the Paper 1 ladder (W2-5 L1 row; L1+ and L3a inherit it):**
- **Stress measure, helps stands:** V1, V2 and V3 pass. (V4 then says whether the construction is robust; if V4 fails,
  the row stands with a stated dependence on the normal.)
- **Artefact-free but not stress-specific:** V3 fails. The reduction belongs to AlphaEarth's time structure, not to a
  stress signal; the L1 row becomes **no gain** in the matrix, with the reason.
- **Different construct:** V3 passes but V1 or V2 fails. L1 is weather-linked but does not track NDVI stress (or does
  not transfer); the row reads **not comparable** and is not counted as evidence that AI helps.

The W2-5 result row is not changed; this entry adds the reading used in Paper 1.

## Expected and stated, not used in the rules
- The candidate explanations recorded with W2-5 were (i) the 2017–2020 normal contains the shock seasons that define
  the axis, and (ii) low field-level variance after cell × season effects. A third, from the pooled T1 of about zero, is
  mechanical: if the projection's normal-season SD is small for many fields, z-scores are large and clipped, which
  breaks the closed form's assumptions. D measures this; it is not a rule.
- The closed form predicts +0.125 for a field-normal z-score of a series with no carry-over and stable variance. A
  pooled T1 near zero therefore needs either negative true carry-over (Anderson–Hsiao −0.007 says no) or a departure
  from those assumptions. V3 separates a departure common to all AlphaEarth directions from one specific to the axis.

## Limits
- V1 uses NDVI-based L0 as the reference, which is itself noisy and window-specific (July and peak, not the whole year).
  No parcel-level yield exists to validate against.
- 20 random directions sample a 64-dimension space thinly; the rule asks only whether the placebo median is near L1.
- The permuted-shock axis keeps each season's share of shocked cells; it removes the link between weather and place only.

## Known before this draft
All W2-5 results in its result row, the W2-5 synthetic check, and the code. No V1–V4 or D statistic, no correlation of
L1 with L0, and no placebo-axis index has been computed or looked at.

## Record
| Date | Entry | Note |
|---|---|---|
| 2026-12-16 | Drafted after the W2-5 result, as the validity check proposed with its caution | For approval |
| 2026-12-17 | **Approved by the project lead and registered** with the code (`wp2_resilience/src/w2_5b_l1_validity.py`, commit 409e14a). Synthetic code check run before registration (random embeddings, so no real L1 was read): V1 corr −0.000, V2 +0.000, every random-direction artefact about +0.123 (closed form +0.125), V4 +0.125; verdict as expected for noise. V2 counts 8 regions (London below 1,000 parcels, reported). Commit 409e14a carried the draft status line by a command error; the status and this row follow in the next commit, before the run | Registered |
| 2026-12-17 | **Result.** By the rules fixed in advance: V1 passes (demeaned corr(L1, L0) +0.167, +0.162 to +0.171), V2 passes (held-out shock − non-shock −1.68, negative in 8 of 8 regions), V3 passes (L1 artefact +0.004 below all 21 placebo axes; random-direction median +0.183), **V4 fails** (axis fitted on 2021–2025 only: artefact +0.106, +0.101 to +0.112). Verdict: **stress measure, helps stands, with a stated dependence on the normal.** **Cautions recorded with the result, not changes to it:** (i) shocks are almost entirely season-wide (share of parcel-seasons in shock: 2018 0.96, 2020 0.82, 2022 0.94, 2025 0.99; 2017, 2021, 2024 ≤ 0.03), so the shock axis is close to a contrast between years; V2 then tests a national year signature as much as regional transfer, and the permuted-shock placebo (permutation within season) barely changes the labels, which is why its artefact (+0.013) is near L1's. This should have been seen before the draft; the shock-by-season shares were not looked at. (ii) V4 shows the near-zero artefact needs the axis to be fitted on seasons inside the normal (2018 and 2020 are shocks, 2017 and 2019 are not); with an axis from outside the normal the artefact is +0.106, between L0 (+0.176) and the noise twin (+0.125). The lag-1 within-field correlation of the projection is −0.22. Reading for Paper 1: L1 carries real stress information (V1), but the removal of the short-normal artefact is a property of the construction, not of better stress measurement | Result |

