# W2-7 amendment b: a 300-tile gate before the full Prithvi pass

**Status: REGISTERED 27 December 2026, approved by the project lead ("yes please and proceed"). Written after the 50-tile
feasibility check and before any Prithvi stress index, legacy statistic or validity check has been computed.** Amends the
order of work of [w2_7_prithvi_legacy_protocol.md](w2_7_prithvi_legacy_protocol.md); its rungs, estimators and secondary
reports are unchanged except where stated here.

## Why
W2-5b showed that AlphaEarth's near-zero artefact needs a shock axis fitted inside the field normal: with the axis from
2021–2025 only, its artefact is +0.106. W2-7 already expects Prithvi to behave the same way. A full pass over 2,879 tiles
costs weeks of laptop time or a paid machine, so a random subset decides first whether it is worth it.

## Sample
The first **300 tiles** of the registered random permutation (seed 7), all nine seasons: 2,700 tile-seasons, of which 450
exist from the feasibility check. **40,992 W2 parcels in 599 ERA5 cells** (all nine regions of the W2 frame). L0, AlphaEarth
and every noise twin are recomputed on exactly these parcels, axes included (leave one region out). Imagery, model and
embedding exactly as W2-7 (frame sets b and c are also written for Addendum F tile-seasons, so nothing is fetched twice if
the full pass follows). Intervals: 200 resamples of the 599 cells, seed 52.

## Constructions
- **Registered (L1-P):** W2-5's construction, axis from all seasons 2017–2025 of the other regions.
- **Strict (L1-Ps), the basis of the gate:** the same, axis fitted on 2021–2025 anomalies of the other regions only (the
  W2-5b V4 construction), so no season of the normal helps to choose the axis.
- **Strict noise twin:** the strict construction on random 1,024-dimension embeddings (seed 0).

## Gate (all on L1-Ps; artefact = pooled T1 − Anderson–Hsiao T1)
| | Condition | Pass | Fail |
|---|---|---|---|
| **G1** | At most half of L0's artefact: D = artefact(L1-Ps) − 0.5 × artefact(L0) | 95% interval of D wholly below 0 | wholly above 0 |
| **G2** | Better than noise built the same way: artefact(strict twin) − artefact(L1-Ps) | interval wholly above 0 | otherwise |
| **G3** | Measures stress: W2-5b V1 (correlation with L0 ≥ 0.10, interval above 0) and V2 (held-out shock − non-shock below 0, interval below 0, negative in two-thirds of regions with ≥ 1,000 parcels) | both | otherwise |
| **G4** | Same within-field answer and no extra field identity: W2-5 R2 (Anderson–Hsiao within 0.05 of L0's) and not R3 | both | otherwise |

- **PASS** (G1–G4 all pass): the full pass is recommended; the project lead decides where it runs.
- **FAIL** (any of G1–G4 fails): no full pass for the drought task. The 300-tile result is reported as W2-7's result, at
  its reduced sample and precision.
- **INCONCLUSIVE** (G1's interval contains 0 and G2–G4 pass): reported as such; no full pass without a new decision.

A gate decides spending. It is not the W2-7 verdict (*helps* / *shortcut* / *no gain*), which is also reported for the
registered construction on this sample. **If the full pass follows, the 2,579 tiles not seen here are also reported alone**
as the untouched confirmation.

## Also reported, not in the gate
Every W2-7 rung (L1-P, L1+P, L2) with its twin and R1–R3; V1–V4 on L1-P; S1 (one parcel per token, seed 53) for L1-P and
L1-Ps; S2 is the strict construction itself; S4 imagery quality; AlphaEarth under both constructions beside Prithvi, and
the paired difference artefact(L1-Ps) − artefact(AlphaEarth strict) with its interval. If the two agree within the interval,
the reading is that the W2-5 gain belongs to the construction rather than to one model.

## Source files
Corrupt Planetary Computer files: rule unchanged (drop the scene; replace from Earth Engine only after the full-scene pixel
check). After the pass, the replacement script runs, tile-seasons whose box meets a newly replaced scene's footprint are
deleted and redone, and this repeats until no new file is recorded. The analysis starts only then.

## Consequence for harvest (Addendum F, arm A6)
A6 needs all of its 13,224 tile-seasons and is not run on this subset: 300 tiles hold too few harvest sample fields. If the
gate fails, whether to run A6 alone is a separate decision of the project lead; A6 stays registered and unscored.

## Known before this was written
All W2-5, W2-5b, W2-6 and 50-tile check results. Computed on the 300-tile frame today, from known models only, to check the
sample is large enough: L0 artefact +0.174 (+0.162 to +0.188); AlphaEarth registered +0.022 (+0.007 to +0.037); AlphaEarth
strict +0.104 (+0.088 to +0.119), against +0.176, +0.004 and +0.106 on all 381,400 parcels. AlphaEarth's own D is −0.001 to
+0.033, so AlphaEarth would not pass G1. The half-width for one artefact is about 0.015: a Prithvi strict artefact near
+0.087 would be inconclusive.

**Timing correction.** The 1,342 h projection of the 50-tile check included the check's repeated downloads. Tile-seasons
without them took 78 s to fetch and 6 s to embed on average (202 tile-seasons, machine shared with other runs).

## Order
Extraction (one worker, beside the Addendum F extraction) → replacements and redo → analysis code recorded in this file's
record, tested on synthetic embeddings → analysis. Output `w2_7b_prithvi_300.md` / `.json` (aggregates only).

## Record
| Date | Entry | Kind |
|---|---|---|
| 2026-12-27 | Drafted, approved by the project lead and registered; known-model figures above computed; no Prithvi index computed | Registration |
| 2026-12-27 | **Code before the run.** Extraction: `w2_7_prithvi_extract.py --tiles 300`, unchanged since the check. New `src/w2_7_redo.py` (deletes tile-seasons touched by a newly replaced scene; tested: returns the same six tile-seasons as the 24 December redo). Extractor restarted automatically after a stop; finished tile-seasons are kept. Extraction started | Code |
| 2026-12-27 | **Analysis code recorded before any Prithvi index** ([`src/w2_7b_prithvi_300.py`](../src/w2_7b_prithvi_300.py)). W2-5/W2-5b estimators imported unchanged; the axis and projection are computed by blocks of columns to fit in memory (float64), checked equal to the registered functions on 9,000 parcels of AlphaEarth to 1e-15 or better (a first version left the parcels without a region label out of the axis fit; fixed before use). Synthetic tests on 10,000 parcels, no Prithvi file read: random embeddings → FAIL; season-wide shifts without field-level stress → FAIL (V1); planted field-level stress → PASS. Choices: twins of L2 and L1+P are the means of the parts' twins; S1 keeps the full sample's axes; the analysis stops if any of the 2,700 files or any parcel-season is missing | Code |
| 2026-12-28 | Amendment, analysis code and redo script published before the extraction finished and before any Prithvi index was computed (approved by the project lead) | Publication |
| 2026-12-30 | **Extraction complete:** 2,700 of 2,700 tile-seasons, no non-finite embedding, no new corrupt file (15 recorded: 10 read from the checked Earth Engine copies, 5 Landsat 9 scenes dropped), so no redo was needed | Run log |
| 2026-12-30 | **Result: gate FAIL** ([`w2_7b_prithvi_300.md`](w2_7b_prithvi_300.md); code as recorded; the known-model figures reproduce those above). G1 fails: strict artefact +0.170 (+0.145 to +0.196), half of L0's exceeded by +0.083 (+0.059 to +0.107). G2 fails: worse than its strict noise twin (+0.124), twin − Prithvi −0.046 (−0.075 to −0.019). G3 passes: V1 +0.146, V2 −0.868, negative in 7 of 7 regions. G4 passes. **By the registered rule there is no full pass for the drought task**; this is W2-7's result at the 300-tile sample. Registered construction: L1-P +0.144 (*no gain*; V3 and V4 fail), L1+P *no gain*, L2 stack +0.045 (*helps* by the rule, but its point estimate is above AlphaEarth alone, +0.022). **Reading against the expectation:** the W2-7 text expected Prithvi to look like AlphaEarth under the registered construction; it does not, and under the strict one it is worse (+0.066, +0.038 to +0.094). So the construction alone does not produce the W2-5 gain; the gain needs AlphaEarth and the axis fitted inside the normal. **Limit (S4):** 25% of parcels lack a clear value in some 2017 frame (18% in 2023), which adds noise to Prithvi's four-year normal; its effect was not tested | Result |
