# W3-L protocol: two more L1 rungs for option detection, Galileo and a task-trained model

**Status: REGISTERED 18 December 2026, approved by the project lead. No Galileo embedding has been extracted beyond the
October pilot (feasibility only, no labels read), and no task-trained model has been built or fitted. The code is
registered by a record entry before the run.**

## Why
Every L1 rung in the Paper 1 ladder so far is a **frozen** geospatial foundation model (AlphaEarth, TESSERA, Presto,
OlmoEarth v1.3; TerraMind and Clay in extraction). Two questions follow that the ladder cannot yet answer:
1. **Breadth:** does a further, recent multi-sensor model behave the same? Galileo was registered as a primary model in
   Addendum 3 ([w3_4_esa_models_protocol.md](w3_4_esa_models_protocol.md), 30 October 2026) and piloted, but never
   extracted. Its weights and inputs are already on the project machine, so it is the cheapest addition.
2. **Is the selection shortcut specific to frozen embeddings?** A reviewer will ask whether a model **trained on the
   task's own labels** escapes it. The prior, stated below and not used in any rule, is that it learns selection at
   least as strongly, since the labels are participation labels. This needs testing, not assuming.

## Products
| Code | Rung | What it is |
|---|---|---|
| **GA** | L1 (frozen GFM) | **Galileo base**, exactly as registered in Addendum 3: single-pixel monthly inputs (the Presto inputs already on disk: 10 Sentinel-2 bands, Sentinel-1 VV/VH, ERA5 2 m temperature and precipitation, 12 months per season, at the parcel point, plus elevation and slope as static inputs, as in the pilot), patch size 1, 768-dimension embedding mean-pooled over tokens, weights from the local repository (`third_party/galileo/data/models/base`, MIT licence on the model card, checked 30 October 2026). float32 throughout |
| **SV** | L1 (task-trained) | **A small temporal network trained on the option labels**, on the same monthly point inputs as GA and Presto (so the only difference from the frozen rungs is that it is trained on the task) |
| N+GA, N+SV | L1+ | ΔAI as registered in Addendum 5 section 3 |

**SV, fixed before any fit:**
- **Input per season:** 12 months × the 14 Presto input channels (10 Sentinel-2 bands, VV, VH, ERA5 temperature and precipitation; no static inputs), standardised by the training fold's channel mean and
  SD; missing values set to 0 after standardisation, with one missing-indicator channel per input channel.
- **Encoder (shared across seasons):** Conv1d(28 → 64, kernel 3) → ReLU → Conv1d(64 → 64, kernel 3) → ReLU → global
  mean over months → 64 values.
- **Period sets as for the embeddings:** *pre* = mean of the 2018 and 2019 encodings; *pre+post* = [pre, 2025];
  *pre+2020* = [pre, 2020]. Head = one linear layer to a logit.
- **Training:** one network per family × comparison × period set × leave-one-region-out fold; Adam, learning rate 1e-3,
  weight decay 1e-4, batch 256, **30 epochs fixed** (no early stopping, so nothing is tuned on held-out regions),
  class-weighted loss, seed 41; float32 (no reduced precision). Out-of-fold scores then go through the same isotonic
  calibration and I\* code as every other product.
- No architecture or hyperparameter search. If SV does not train (training-fold AUC below 0.55 in the *pre+post* set
  for every family), this is reported as such and SV is not read.

## Frame (the registered ΔAI / W3-Z frame, unchanged)
Comparison B for the six option families, A for the two negative controls (buffer strips, management only); the
samples of `w3_x_delta_ai.samples()`; pre-entry 2018–2019, placebo year 2020, post 2025; leave-one-region-out folds;
I\* = [AUC(pre+post) − AUC(pre)] − [AUC(pre+2020) − AUC(pre)]; 10 km block bootstrap; Holm across families.
Fresh-sample confirmation on the W3-Z2 fresh samples for any gain.

## Analyses
1. **Ladder rows:** I\*, controls, invariance (|I\*(A) − I\*(B)|) for GA, SV, N+GA, N+SV, beside the published rows.
2. **Router pool extension (W3-R rules unchanged):** the W3-R self-auditing router rerun with the chain
   N → TESSERA → OlmoEarth v1.3 → **GA → SV** → abstain (new tools appended, so the published routing is unchanged
   wherever an earlier tool is admitted). Same audit/check split (10 km blocks, seed 31), τ = 0.02, gap 0.40.
3. **Within-agreement (descriptive, no rule):** D_W and D0_W for GA and SV on the W3-N parcels that fall in the
   extracted samples, as W3-N (no extraction beyond the ΔAI and fresh samples).

## Reading, fixed in advance
- **Calibrated:** both controls within ±0.02 (check half for the router).
- **Same trap:** a control above +0.02 → "encodes who joins", as for the frozen models.
- **Adds to the indices:** ΔAI Holm interval above zero *and* N + E calibrated (Addendum 5 rule).
- **Router extension adds:** router(extended) − router(W3-R) Holm interval above zero in a family, with calibration
  kept; confirmed only on the fresh samples.
- **Paper 1 reading for SV:** *trained model also in the trap* (a control above +0.02), *trained model escapes* (both
  controls within ±0.02 and at least one family detected), or *not read* (did not train).

## Expected and stated, not used in the rules
- GA: like the other frozen models, controls above +0.02 (selection) with detection similar to Presto, since it sees
  the same single-pixel inputs.
- SV: controls further above +0.02 than any frozen model, because it is optimised to separate joiners from
  non-joiners. If so, this is the clearest evidence in the paper that the shortcut belongs to the **labels and the
  design**, not to foundation models as such.

## Not in this entry
- **Harvest (Addendum F) and legacy (W2-5):** the monthly point inputs exist only for 2018–2020 and 2025–2026; the
  legacy ladder needs 2017–2025 and the harvest nowcast needs inputs cut at 15 July. A separate entry if wanted. SV is
  not applicable to harvest (64 region-years of labels).

## Compute and order
- GA: about 136 ms per parcel-season on the project CPU (pilot), for the sample parcels × 4 seasons (2018, 2019, 2020,
  2025). Counted at registration (parcel identifiers only, no labels read): **114,327** parcels in the ΔAI samples, all
  with monthly inputs, and **55,158** in the W3-Z2 fresh samples (overlap and input coverage checked by the code
  before extraction); at most about 678,000 parcel-seasons, about 26 CPU hours. SV: CPU training, small.
- **Starts after the TerraMind/Clay extraction finishes (about 21 December)** unless the project lead decides to run
  in parallel and accept a slower finish for both.

## Known before this draft
All W3-Z, W3-Z2, W3-N, W3-R and ΔAI results; the Galileo pilot (feasibility, timing, same-field cosine; no labels).
No GA or SV statistic of any kind.

## Record
| Date | Entry | Note |
|---|---|---|
| 2026-12-18 | Drafted at the project lead's request (add Galileo and a supervised model) | For approval |
| 2026-12-18 | **Approved by the project lead and registered.** Sample sizes counted (identifiers only). To start after the TerraMind/Clay extraction | Registered |
| 2026-12-19 | **Code registered before any GA or SV statistic; start approved by the project lead for 21 December.** (1) `src/w3_l_galileo_extract.py` (`.venv-presto`): the registered pilot's input builder (`shared/src/galileo_pilot.py`) imported unchanged; ΔAI sample parcels (`shared/data/parcels/w3_l_dai_parcels.parquet`, written by `w3_x_delta_ai.py --parcels`: 114,327) plus the fresh parcels (55,158), no overlap, 169,485 in all; seasons 2018, 2019, 2020, 2025; resumable per square. Tested on one square (1,685 parcels, 768 dimensions, finite; 330 ms per parcel with the machine fully loaded). (2) `src/w3_l_analysis.py` (main `.venv`), analyses 1–2 and the fresh confirmation. Choices the protocol left open, fixed now: **(a)** ΔAI Holm within each family over the **six** embeddings (AlphaEarth, TESSERA, Presto and OE13 from the cached registered runs; GA; SV), as OE13 extended the family; **(b)** **N + SV** = the fold's SV encodings for the set's seasons appended to N, the frame's classifier (HistGradientBoosting, as `loro_pred`) fitted on the training regions; **(c)** SV standardisation over the training parcels, months and the set's seasons; a season without inputs counts as all missing; **(d)** SV "detects a family" = its parcel 95% interval for I* above zero (for the reading *trained model escapes*); **(e)** router eligibility: GA ineligible where its score is missing or out of range (Step 1's leave-one-region-out Mahalanobis percentile on GA, any period, same threshold); SV uses GA's out-of-range flag (same inputs); **(f)** fresh samples: GA, SV, N + GA, N + SV fitted within the fresh samples as Part A did; ΔAI Holm over GA and SV there. Implementation note: this `.venv`'s PyTorch 2.2.2 has no bridge to its NumPy 2.4, so arrays pass through raw float32 buffers (round trip checked exact); float32 throughout. Synthetic check: SV and N + SV find a signal planted in 2025 only (AUC 1.0 pre+post, 0.50–0.52 otherwise); about 5 s per network per 2,000 training parcels. **Analysis 3 (W3-N within-agreement, descriptive) is not in this code**; it gets its own record entry before it runs. **Start:** a chain script (`logs/w3l_chain.sh`) waits for the TerraMind/Clay runner to end, starts the GA extraction only if all 4,852 block-seasons are done, then runs the analysis | Code registered |
| 2026-12-23 | **Run log (no statistic read).** Extraction finished 22 Dec 20:52 (677,940 parcel-seasons, 37.5 h); `w3_l_analysis.py` started automatically after it (pid 39346, code as registered). **Deviation (log only):** at 14:09 on 23 Dec a second copy was started by mistake and stopped within a minute (no output written); its launch truncated `logs/w3_l_analysis.log`, so the first run's progress lines before 14:09 are lost. The run itself, its prediction cache (`logs/w3l_cache`, 14 sample fits by then) and its outputs are unaffected | Deviation |
| 2026-12-23 | **Result** (`results/w3_l.md`, `.json`; finished 23:57, code as registered; the log of the original run was truncated at 14:09 by the stopped duplicate, see the row above, the outputs are unaffected). **Calibration:** GA (+0.014, +0.021) and SV (+0.017, +0.031) fail ±0.02, as do N+GA and N+SV; N passes. **SV reading:** the task-trained model is also in the trap (it detects every family but fails calibration). **ΔAI (comparison B):** no family gains a calibrated addition from GA or SV; SV's intervals above zero for herbal leys, cover crops and in-field plots, and GA's for no-till, all come with failed calibration. **Router extension (N → TESSERA → OE13 → GA → SV → abstain):** calibrated on the check half (controls −0.000, +0.007); coverage rises for every family; I* gain with Holm and 10 km intervals above zero for herbal leys (+0.022), no-till (+0.010) and cover crops (+0.006); not for in-field plots, margins or grassland. **Fresh samples (W3-Z2, cover crops and in-field plots only):** N+GA controls +0.007/+0.018, N+SV −0.001/+0.024; ΔAI GA and SV not distinguishable from zero; the router's cover-crop gain is **not confirmed** (+0.003, interval −0.003 to +0.009). Herbal leys and no-till have no fresh sample, so their router gains stand unconfirmed | Result |
