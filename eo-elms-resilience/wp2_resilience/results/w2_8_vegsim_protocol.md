# W2-8 protocol: a weather-conditioned forecaster on the drought-legacy task

**Status: REGISTERED 1 January 2027, approved by the project lead unchanged, before any download, export or statistic.**

## Why
W2-5, W2-5b and W2-7b: indices give a false carry-over (artefact) of about +0.17 because each field's "normal" is only four
seasons. AlphaEarth lowers it, but mostly when its axis is fitted inside that normal; Prithvi does not lower it. A forecaster
offers a different route: expected vegetation comes from **weather and the field's own spring state**, so **no four-season
field normal is needed**. The question is whether that removes the artefact, and whether the AI or the design deserves credit.

## Model
VegSim (Iele et al., SIGSPATIAL 2026, arXiv 2606.21961; code and weights MIT, `arco-group/vegsim`): 1.3 M parameters, trained on
GreenEarthNet (Europe). Input: clear-sky NDVI history (5 observations), daily weather (wind, humidity, radiation, rain,
pressure, temperature mean/min/max), coordinates, climate class. Output: NDVI quantiles for each following day.

## Stage 0: can it be run as published? (no outcome read)
1. Download the repository (about 14 MB, including the 15.6 MB checkpoint before compression). The checkpoint is opened with
   weights-only loading.
2. **Known risk:** the input scaler and the climate-class coding were produced with the training cache, which the repository
   does not list. If they are not inside the checkpoint or configuration, **stop**: no guessed scaling. Options then go to the project lead
   (ask the authors; or rebuild from GreenEarthNet, a large download).
3. The repository's own smoke test passes on this laptop.

## Stage 1: is it skilful on single English fields?
The model was trained on averages over 2.56 km squares, not fields. Sample: 2,000 parcels from the W2-7b frame (seed 61),
seasons 2021–2025 (after its training years). History: last five clear observations to 31 May; target: clear observations
1 June–31 July, actual weather. **Pass:** mean absolute error below both (a) persistence of the last observation and (b) the
mean of other regions' fields for that date and season; 95% intervals over ERA5 cells above zero for both gains.
Fail: stop, report.

## Stage 2: the drought gate (same 300 tiles, 40,992 parcels, 599 cells and estimators as W2-7b)
- **Index F:** mean over 1–31 July of observed NDVI minus the forecast made from the 31 May state under **normal weather**
  (the cell's day-of-year mean, 1991–2020). Negative = worse than expected in a normal summer. No field normal enters.
- **Plain twin:** the same definition with the forecast from a ridge regression on the same inputs, leave one region out. It
  separates the design (no field normal) from the AI.

| | Condition | Pass |
|---|---|---|
| G1 | D = artefact(F) − 0.5 × artefact(L0) | interval wholly below 0, on 2017–2025 **and** on 2021–2025 alone |
| G2 | artefact(plain twin) − artefact(F) | interval wholly above 0 |
| G3 | Measures stress: W2-5b V1 and V2 | both |
| G4 | W2-5 R2 and not R3 | both |

| Outcome | Reading |
|---|---|
| G1–G4 pass | the AI forecaster helps on drought |
| G1, G3, G4 pass, G2 fails | **the design helps, not the AI**: a plain regression does as well |
| G1 fails | no help; drought evidence still rests on AlphaEarth |
| G3 or G4 fails | not a valid stress measure; artefact not interpreted |

## Limits stated now
The spring state already holds any legacy visible by May, so F measures summer stress given that state: a narrower question
than W2-5's. ERA5-Land replaces the model's training weather (E-OBS), a shift Stage 1 tests only in part. 2017–2020 overlap
the model's training years, hence the 2021–2025 condition.

## Data needed
Earth Engine: clear Sentinel-2 NDVI (B8A, B04) per date, March–July 2017–2025, 40,992 parcels; daily ERA5-Land for 599 cells,
2017–2025, and their 1991–2020 day-of-year means. Size measured on a small export first. Code snapshot kept in
`third_party_snapshots/`; only our own code is published.

## Next in line
GreenEarthNet's Contextformer (weights 2.45 GB, MIT, needs image cubes) is considered only if VegSim passes G1.

## Record
| Date | Entry | Type |
|---|---|---|
| 2027-01-01 | **Approved by the project lead and registered**, with the download and the Earth Engine exports it names. Nothing downloaded, exported or computed yet | Registration |
| 2027-01-01 | **Stage 0: STOPPED at step 2.** Repository downloaded (commit 4f0a1a332ece471a534c009d77a3ee71ac37fac1, 14.2 MB, SHA-256 931c82cd…e42a) and the checkpoint opened with weights-only loading. The model was trained on min-max scaled inputs (`apply_scaling: true`), but the scaler file is not in the repository, the checkpoint or the configuration, nor is the table that codes climate classes. Without them the released weights cannot be run as published. As registered: no guessed scaling, no Stage 1 or 2, **no Earth Engine export for VegSim**. The smoke test (step 3) was not run. Options go to the project lead | Stop |
| 2027-01-01 | **Correction to the row above; the stop stands.** The repository does code climate classes: it hashes the label text into 128 slots. What is missing is the list of labels exactly as spelled in training (`dataSummary_completed.csv`), not a coding table. The scaler file is still missing and is enough on its own to stop Stage 0 | Correction |
