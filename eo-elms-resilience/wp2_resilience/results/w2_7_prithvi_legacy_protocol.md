# W2-7 protocol: Prithvi-EO-2.0 on the drought-legacy ladder, with one shared imagery pass and cache

**Status: REGISTERED 21 December 2026, approved by the project lead (HLS-like route for all seasons), before any
imagery for it is fetched. Nothing run or downloaded. No Prithvi
stress index has been built, and no Prithvi embedding of the W2 parcels exists beyond the 200 W2-6 pilot parcels.**

## Why
W2-5 placed one foundation model (AlphaEarth) on the drought-legacy ladder; L2 (stack) was not run because no second
model had a full 2017–2025 series on these fields. W2-5b then found AlphaEarth's L1 carries real stress information
(V1, V2) but that its near-zero artefact needs a shock axis fitted inside the normal (V4 fails: +0.106 with an axis from
2021–2025). The W2-6 pilot showed Prithvi-EO-2.0 can give a consistent 2017–2025 series without a login: a field is
recognisable across years (same-field cosine 0.95–0.96 vs 0.885–0.890 for random pairs) and the HLS-like inputs we build
for pre-2020 years match real HLS (0.990 and 0.993). The project lead passed the W2-6 gate for this rung on 20 December.

Prithvi is a second, independent foundation model for this task: different data (30 m HLS-like, not AlphaEarth's
multi-sensor annual summary), a seasonal window rather than the whole year, and no weather input. That makes it a test
of whether W2-5's "helps" is about AlphaEarth or about the construction, and it makes the stack rung (L2) possible.

## Imagery: one pass serves this protocol and the Addendum F Prithvi arm
- **Tiles:** England tiled in 6.72 km chips (224 × 224 pixels at 30 m, EPSG:32630, grid aligned to multiples of
  6,720 m). **2,879 tiles** hold at least one of the 381,400 W2 parcels. Every one of the 13,224 Addendum F tile-seasons
  (2018–2025) falls inside these tiles, so one pass covers both.
- **Route:** HLS-like for all seasons 2017–2025 (Landsat 8/9 surface reflectance + Sentinel-2 L2A, built exactly as the
  W2-6 code: masks, scaling, Sentinel-2 bands averaged to 30 m, per-band pooling of clear observations, per-pixel median).
  One route for every season keeps the 2017–2020 normal free of a route change. *Option for the project lead:* real HLS
  for 2020–2025 is about 37 hours faster; the pilot says the two agree (0.99), but the normal would then mix routes.
- **One download per tile-season:** scenes from 1 April to 31 August are read once; from the same in-memory daily
  observations three frame sets are built, each an exact per-pixel median over only the dates in its windows:
  (a) this protocol: calendar months April, May, June, July (as the pilot); (b) Addendum F, cutoff 15 July: 15 April–15
  July in four equal consecutive windows; (c) Addendum F, cutoff 31 August: 15 April–31 August in four equal windows.
  (b) and (c) only for tile-seasons holding Addendum F sample fields. No frame uses an observation outside its window.
- **Cache:** every frame written to `shared/data/cache/prithvi_hls/{season}/{tile}.npz` as float32 with lossless
  compression (no rounding, no float16), with its observation counts. Embeddings are always computed from frames, and a
  rerun or a later model reads the cache instead of fetching again. Uncompressed size would be about 125 GB for (a) and
  127 GB for (b)+(c); the compressed size is measured on the first 50 tiles and recorded before the full run. **Guard:**
  if free disk falls below 60 GB, caching stops (embedding continues) and the record says from which tile. After both
  analyses are done, the project lead decides whether the cache moves to the Drive or is deleted.
- **Model and embedding (as W2-6):** Prithvi-EO-2.0-300M-TL weights already verified (sha256 3629cedf…6956ddb);
  standardised with the model's band means and SDs, missing pixels set to 0 after standardising; time coordinates at the
  15th of each month (window midpoints for (b) and (c)); location at the parcel point. **Parcel embedding** = last-layer
  token of the 16-pixel patch holding the parcel point, mean over the 4 frames (1,024 dimensions). float32 throughout.
- **Cost (from the pilot, sequential, this laptop):** fetch about 19 s per tile-season (HLS-like, widened to five
  months) plus 6.6 s per embedding → about 186 hours for 25,911 tile-seasons, plus about 48 hours for the Addendum F frame
  sets. About **10 days sequential**; two workers once the running extractions finish should bring it nearer 5–6 days.
  Measured on the first 50 tiles and recorded before the full run.

## Frame (W2-5 as registered, unchanged)
381,400 cereal parcels; seasons 2017–2025; field normal 2017–2020 (n = 4); ERA5-Land dry or heat shock; cell × season
effects; errors and bootstrap clustered by ERA5 cell (B = 200, seed 52); shuffled-season placebo seed as W2-5; the W2-5
code path (`per_cell_sums`, `icc`) for every estimate.

## The rungs (stress index per parcel-season; lower = more stressed)
| Rung | Stress index |
|---|---|
| L0 | Indices, as W2-5 (known; reported beside) |
| L1 AlphaEarth | As W2-5 (known; reported beside) |
| **L1-P Prithvi** | W2-5's L1 construction applied unchanged to the Prithvi parcel embedding: season embedding minus the field's 2017–2020 mean, projected on the shock axis fitted on the other regions, z-scored against the field's normal, clipped ±6 |
| **L1+P** | Mean of the L0 and L1-P z-scores |
| **L2 Stack** | Mean of the L1 (AlphaEarth) and L1-P z-scores: the first stack rung on this task. Equal weights, fixed now; a joint axis over concatenated embeddings is not used because Prithvi's 1,024 dimensions would swamp AlphaEarth's 64 |
| Noise twins | Each new rung rebuilt from random 1,024-dimension embeddings (seed 0), as the W2-5 amendment requires |

L3a (rule hand-off) is not re-run: its gain was shown to be mostly mechanical (W2-5 amendment).

## Estimates and readings (W2-5 and W2-5b, fixed in advance, unchanged)
- **Per rung:** pooled T1, Anderson–Hsiao T1, shuffled-season placebo, artefact (pooled − Anderson–Hsiao) with the
  cell-bootstrap interval, field-identity share, the closed-form no-carry-over value (+0.125) beside.
- **R1, R2, R3 and the rung verdict** (*helps* / *shortcut* / *no gain*) exactly as W2-5, including the noise-twin
  condition.
- **Validity, W2-5b checks V1–V4 on L1-P**, same thresholds: V1 demeaned correlation with L0 ≥ 0.10 with the interval
  above zero; V2 held-out shock − non-shock negative with the interval below zero and negative in two-thirds of regions
  with ≥ 1,000 parcels (seasons 2021–2025); V3 artefact below all 21 placebo axes (20 random directions, seeds 100–119;
  one permuted-shock axis, seed 7) and at least 0.05 below their median; V4 axis fitted on 2021–2025 only, artefact within
  0.05 of L1-P's and below half of L0's. **Verdict for the Paper 1 ladder** as W2-5b (*stress measure, helps stands* /
  *artefact-free but not stress-specific* / *different construct*). L1+P and L2 inherit L1-P's validity verdict; L2 also
  inherits AlphaEarth's W2-5b caveat.

## Secondary, stated now (reported, not rules)
- **S1 Shared tokens.** A Prithvi token covers 480 m × 480 m. Over the 381,400 parcels, **72% share their token with at
  least one other parcel** (median 2 parcels per token; 213,140 tokens), so neighbouring parcels often get the same
  embedding. L1-P's R1–R3 are recomputed on one parcel per token (random, seed 53).
- **S2 Axis outside the normal.** Because W2-5b's V4 showed the axis-inside-the-normal construction drives AlphaEarth's
  result, L1-P's R1–R3 are also reported with the 2021–2025 axis (the V4 construction), beside AlphaEarth's V4 value.
- **S3 Season window.** L1-P covers April–July, L1 AlphaEarth the calendar year, L0 July and the peak. Not equal; stated.
- **S4 Imagery quality.** Per season: share of parcel points with no clear observation in a frame; observation days per
  frame. 2017 has Landsat 8 and Sentinel-2A only (Sentinel-2B from July 2017).

## Expected and stated, not used in the rules
- The W2-4 closed form says the artefact depends on n and T, not on the signal, for a field-normal z-score. AlphaEarth's
  near-zero artefact was traced to the axis being fitted inside the normal (W2-5b V4). If the same holds for Prithvi, L1-P
  will look like AlphaEarth under the registered construction and lose most of the gain under S2: that would say the
  "helps" belongs to the construction, not the model.
- Shocks are almost season-wide (W2-5b caution: 2018 0.96, 2020 0.82, 2022 0.94, 2025 0.99), so the shock axis is close
  to a contrast between years for any model.

## Limits
- 30 m pixels and 480 m tokens: coarser than the fields; S1 measures what that does.
- HLS-like is not NASA's harmonised HLS (no BRDF or bandpass adjustment); the pilot agreement is on one region.
- One season window (April–July); no weather input by design.

## Known before this draft
All W2-5 and W2-5b results; the W2-6 pilot results (feasibility only, 200 parcels, no labels or outcomes); the tile and
token counts above (computed from parcel coordinates only). No Prithvi stress index, legacy statistic or validity check
has been computed.

## Output
`wp2_resilience/results/w2_7_prithvi_legacy.md` / `.json` (aggregates only). Embeddings under
`shared/data/embeddings/prithvi/` (not published). Code `wp2_resilience/src/w2_7_prithvi_extract.py` (shared pass, also
writes the Addendum F frame sets) and `wp2_resilience/src/w2_7_prithvi_legacy.py` (analysis, reusing the W2-5 and W2-5b
functions), both recorded before the run.

## Order of work
After the running TerraMind/Clay extraction ends, and beside the W3-L and Addendum F chains only if a timed test block
shows it does not slow them. First 50 tiles: time, cache size and a pixel-for-pixel check that each Addendum F frame set
equals a separate fetch of its own window (any difference stops the run). Then the full pass; the analysis runs only
after the pass and its checks are complete.

## Record
| Date | Entry | Kind |
|---|---|---|
| 2026-12-21 | Draft written for the project lead after the W2-6 gate; tile and token counts from parcel coordinates only; nothing run or downloaded | Draft |
| 2026-12-21 | **Approved by the project lead and registered**, unchanged from the draft; route HLS-like for all seasons 2017–2025; the shared pass starts after the TerraMind/Clay extraction ends, under the order of work above. The Addendum F Prithvi arm (A6, H6) registered the same day | Registration |
| 2026-12-23 | **Extraction code recorded before it runs** ([`src/w2_7_prithvi_extract.py`](../src/w2_7_prithvi_extract.py)); nothing fetched, no embedding computed. Checks without imagery: the 6,720 m grid gives the registered 2,879 tiles, 213,140 tokens and 13,224 Addendum F tile-seasons; window boundaries (b: four windows of 23 days; c: 35, 35, 34, 35 days) and the window-median code tested on synthetic values. Choices fixed now: (i) the pilot's search, mask, scaling and band functions are imported unchanged; (ii) a single STAC search and load per collection for 1 April–31 August, frames as nanmedians over the observations whose solar-day date lies in the window; per-band clear counts stored; (iii) tile order a fixed random permutation (seed 7), the 50-tile check is its first 50 tiles, all nine seasons; (iv) **location coordinates are the tile centre, not the parcel point**: the registered cost (one forward pass per tile-season) requires one location per chip; the pilot used per-parcel chips. The protocol text said "location at the parcel point"; this is a deviation from that wording, made before any embedding, for the project lead to confirm; (v) the point-pixel flag as the pilot (missing in any band of any frame); (vi) the check compares the b and c frames with separate per-window fetches (values and counts, NaN = NaN) and stops at the first difference; set a is not separately re-fetched (as registered) | Code |
| 2026-12-23 | **Tile-centre location confirmed by the project lead** (choice iv of the code row); 50-tile check started | Approval |
| 2026-12-23 | **Check run restarted after a transient read error** (14:51, an unreadable Landsat file at the sixth tile-season; no check difference: the three Addendum F tile-seasons compared until then, 24 windows, were identical). Code change before the restart: the whole read of a tile-season is retried up to five times (fresh search and signing, 30–150 s waits) after a read error, which leaves values unchanged; check records are written as they are made. The five tile-seasons done before the error were deleted and are redone so the check report covers every comparison | Deviation |
| 2026-12-23 | **Corrupt source file; rule added before any further imagery is read.** The restarted check stopped at the sixth tile-season (2022) after five retries: on Planetary Computer the red band of Landsat 8 scene LC08_L2SP_202024_20220428 (path 202, row 24, 28 April 2022) is a 12 KB HTML page, not a GeoTIFF; its other bands are valid. Rule: when a read fails and a fresh signed read of that file does not begin with a TIFF header, the file is recorded in `corrupt_assets.txt` and every scene with a recorded file is dropped whole (all bands) from every fetch, the check's separate fetches included, so the comparison stays like for like. A file that reads as a TIFF is never dropped (transient errors are retried only). The number of dropped scenes is reported with the check and the full pass. Check records so far: 24 windows, all identical; the five completed tile-seasons are kept | Deviation |
| 2026-12-23 | **Corrupt-file rule widened** (before any further imagery is read). The check stopped at tile-season 24 on a Landsat 9 file (LC09_L2SP_201023_20220515, band 3) with a valid TIFF header but unreadable internal tiles. Rule now: with the connection working (first bytes readable), a file is recorded as corrupt if it is not a GeoTIFF **or** a full read of its band on a fresh signed URL fails; a valid file of the same scene was tested and not flagged. Recorded so far: 6 files, all Landsat 8/9, all 2022. Check records so far: 120 windows, all identical; 23 tile-seasons kept | Deviation |
| 2026-12-23 | **Retry count fixed** (code only; no value affected). At tile-season 51 (2022) several corrupt files in a row used up the five attempts, each recorded corrupt file counting as one. Recorded corrupt files no longer count; only transient read errors do (five). Recorded so far: 10 files, all Landsat 8/9 2022; check records 280 windows, all identical; 50 tile-seasons kept | Deviation |
| 2026-12-23 | **Source deviation approved by the project lead: corrupt Landsat files replaced from Google Earth Engine after a pixel check.** USGS's own copy needs a login (LandsatLook redirects to USGS sign-in; the AWS copy is requester-pays), so the same USGS Collection 2 Level-2 product is taken from Earth Engine (`LANDSAT/LC0{8,9}/C02/T{1,2}_L2`). Code recorded before it runs ([`src/w2_7_gee_replace.py`](../src/w2_7_gee_replace.py)): the scene's Earth Engine grid must equal the Planetary Computer file's grid; three intact bands of the scene (two SR bands and QA_PIXEL when intact) are compared over the full scene, every pixel, on the native grid without resampling; only if all are identical is the corrupt band downloaded the same way and written with the original profile (SR nodata 0, QA_PIXEL nodata 1), then read back and compared. The extractor then reads that local file in place of the corrupt one. Scenes that fail the check stay dropped. 2022 tile-seasons already processed with dropped scenes are redone once replacements exist | Deviation |
| 2026-12-23 | **Replacement result.** 11 corrupt files in 11 scenes (all 2022). **7 Landsat 8 files replaced**: for each scene three intact bands matched Planetary Computer pixel for pixel over the full scene (21 band comparisons, all identical; grids identical). **4 Landsat 9 scenes not replaced and kept dropped**: every compared band differs over nearly the whole scene (about 40 million pixels) because Earth Engine holds USGS's April 2023 reprocessing of Landsat 9 (LPGS 16.2.0; product ids processed 2023-04-15/16) while Planetary Computer holds the original 2022 processing; the two are not interchangeable. The check run was stopped, the 2022 tile-seasons it had processed (and their check records) were deleted, and it resumes with the replacements in place | Result |
| 2026-12-24 | **Run log and deviation (log only; no stress index or outcome read).** The 50-tile check finished (450 tile-seasons; report `results/w2_7_check.md`: all 1,984 Addendum F windows identical, no non-finite embeddings, 15 corrupt files). Four files were newly recorded during the run; the approved Earth Engine rule replaced three (LC08 200024 2022-06-17 SR_B6, 201025 2022-05-07 QA_PIXEL, 200023 2022-06-01 SR_B7; every checked band identical) and not the fifth Landsat 9 scene (LC09 204023 2022-04-02), which stays dropped. The 2022 tile-seasons whose search box meets a replaced scene's footprint (6: 112_847, 115_863, 118_845, 118_869, 120_859, 91_835) have their cache, embeddings, run records and check records deleted and are redone by the same code, so the check rests on the final set of files | Deviation |
| 2026-12-24 | **Result of the 50-tile check (feasibility only).** After the six 2022 tile-seasons were redone: 450 tile-seasons; median fetch 145.9 s and embedding 10.6 s per tile-season; projected 1,342 h for one worker over all 25,911 tile-seasons; projected cache 195 GB; all 1,984 Addendum F windows identical to separate fetches; 0 non-finite embeddings. The report's line "15 corrupt source files (scene dropped whole)" counts every file recorded: 10 Landsat 8 files are read from the checked Earth Engine copy, and the 5 Landsat 9 scenes (2022 reprocessing differs) are dropped. No new corrupt file was recorded in the redo | Result |
| 2026-12-27 | **Amendment b registered** ([w2_7b_prithvi_300_tile_amendment.md](w2_7b_prithvi_300_tile_amendment.md)), approved by the project lead: the first 300 tiles of the permutation are run first and a gate on the strict construction (axis from 2021–2025) decides whether the full pass is worth running. No Prithvi index computed. Timing: the 1,342 h projection above included the check's repeated downloads and overstates the full pass | Amendment |
