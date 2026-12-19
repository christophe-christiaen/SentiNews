# W3-4 addendum 3: further geospatial foundation models in the detection comparison

**Status: registered 30 October 2026 by public commit, before any chip or tile was extracted for the comparison (only
the pilots below, which read no labels, were run).** Builds on [w3_4_metric_protocol.md](w3_4_metric_protocol.md) (metric, checks, reading rules) and
[w3_4_model_comparison_protocol.md](w3_4_model_comparison_protocol.md) (paired bootstrap, Holm). Changes after
registration go in the record at the end.

## Why
The project is funded by ESA. The model comparison so far (AlphaEarth, TESSERA, Presto against plain Sentinel-2 indices)
found the selection trap model-agnostic and AI adding at most 0.02–0.03 beyond selection. This addendum asks whether
the same holds for ESA's own foundation model and for the encoder family behind ESA Φ-lab's Major TOM embeddings.

## What was checked before drafting (30 October 2026)
- **Major TOM precomputed embeddings cannot be used.** They are computed on Major TOM Core, which the dataset card
  calls "a global monotemporal dataset": its metadata hold one product per grid cell (columns grid_cell, timestamp,
  centre_lat, centre_lon, …), with dates from 2016 to 2023. The design needs the same field in 2018–2019, 2020 and 2025,
  so no field has the required years, and there is nothing after 2023.
- **TerraMind-1.0** (IBM, ESA Φ-lab, Forschungszentrum Jülich), licence Apache-2.0 (model card); inputs include
  S2L2A (12 bands) and S1GRD (2 bands); examples use 224 × 224 pixel tiles; the backbone returns 16 × 16-pixel patch
  embeddings (196 × 768 for base).
- **Galileo** (Tseng et al., 2025): repository licence MIT for the code; the weights' licence is not stated on the
  repository page and must be confirmed before registration. Inputs are space-time, space, time and static arrays
  (`space_time_x: [B, H, W, T, bands]`), so it can take pixel time series like Presto; whether H = W = 1 is supported
  must be confirmed in a pilot before registration.
- **OlmoEarth-v1-Base** (Ai2): ViT-Base, 89M parameters, for Sentinel-1, Sentinel-2 and Landsat images or image time
  series; embeddings computed with Ai2's rslearn, which reads public Sentinel-1/2 and Landsat archives (AWS, Microsoft
  Planetary Computer) without credentials. Licence: **OlmoEarth Artifact License**, free use, modification and
  distribution with use restrictions (no military or defence uses; no extractive industries) that must be passed on with
  any distributed derivative. Research on farm schemes is permitted; released embeddings (e.g. in a benchmark) would
  carry those restrictions. Ranked first among 13 models in Ai2's own fine-tuning benchmark (18 tasks); that ranking
  is for fine-tuning, not frozen embeddings, and is the developer's comparison.
- **Secondary models, licences checked:** Prithvi-EO-2.0-300M-TL (NASA, IBM; Apache-2.0; Harmonized Landsat
  Sentinel-2, 30 m), Copernicus-FM ViT-Base (weights CC-BY-4.0; code Apache-2.0), Clay v1.5 (Apache-2.0).
- **SSL4EO-S12** (the self-supervised encoder family used for Major TOM's Sentinel-2 embedding expansion): code
  Apache-2.0, dataset and weights CC-BY-4.0 (repository); Sentinel-2 checkpoints take **L1C** (13 bands); ViT-S/16
  checkpoints exist for MoCo-v3, DINO, MAE and data2vec.

- **DINOv3, satellite version** (Siméoni et al., 2025, arXiv:2508.10104; checked 30 October 2026 on the Hugging Face
  model card `facebook/dinov3-vitl16-pretrain-sat493m` and the GitHub repository): ViT-L/16, about 300M parameters,
  1,024-d embeddings, 16-pixel patches, distilled from a 7B satellite model; trained on SAT-493M, 493 million 512 × 512
  Maxar **RGB** images at **0.6 m**. Satellite normalisation mean (0.430, 0.411, 0.296), std (0.213, 0.156, 0.143).
  Licence: the **DINOv3 License** (Meta), a custom use-restricted agreement covering code and weights: royalty-free use,
  reproduction, modification and distribution, a copy of the agreement with any redistributed materials, acknowledgement
  in publications, no uses under ITAR or prohibited by trade controls (military, nuclear, espionage), California law.
  Weights are **gated**: the project lead must request access and accept the agreement (not done by the assistant).
  Fit for this study: colour only and trained at 0.6 m, about 17 times finer than Sentinel-2's 10 m, so on our chips a
  16-pixel patch covers 160 m instead of about 10 m; a scale mismatch to be stated with any result.

## Models (four new primary feature families, four secondary)
- **TM: TerraMind-1.0-base**, inputs S2L2A (12 bands) + S1GRD (VV, VH), modality embeddings averaged (the default
  `merge_method='mean'`).
- **SS: SSL4EO-S12 ViT-S/16, DINO checkpoint**, input Sentinel-2 L2A (12 bands, B10 filled; see Open decision 6).
- **GA: Galileo** (base model), run on the **same monthly point inputs as Presto** (Sentinel-1 VV/VH, Sentinel-2 bands,
  weather and terrain, farm seasons October–September), so no image chips are needed; pooled over all tokens as in its
  released embedding code. Single-pixel input (patch size 1) confirmed in the Galileo pilot (Open decision 5).
- **OE: OlmoEarth-v1-Base**, monthly Sentinel-1, Sentinel-2 and Landsat mosaics over the farm season (October–September),
  as in Ai2's embedding tutorial, materialised with rslearn. **Window (Open decision 4): 64 × 64 pixels at 10 m, centred
  on the parcel point, patch size 8**; the field embedding is the mean of the 2 × 2 patch tokens at the window centre
  (a 160 m × 160 m neighbourhood, half the 320 m used for TM and SS, because a 64-pixel window with 4-pixel patches does
  not fit in the memory of the pilot GPU). The difference in neighbourhood is stated with every OE result.
- **Secondary (reported, not tested):** Prithvi-EO-2.0 (6 HLS bands, 30 m, three dates per year), Copernicus-FM
  (Sentinel-2 L2A with its spectral metadata), Clay v1.5 (Sentinel-2) and DINOv3 satellite ViT-L/16 (Sentinel-2 true
  colour, scaled as for SAT-493M; trained at 0.6 m, so the scale mismatch is reported with its result), each with the same composites, chip, field
  embedding and metric; their I* and checks are reported beside the primary models, outside the Holm family.
- **Field embedding (TM, SS):** the chip is centred on the RPA parcel point; the field embedding is the mean of the 2 × 2
  patch tokens at the chip centre (a 320 m × 320 m neighbourhood), the image-model analogue of the point sampling used
  for every other family. No fine-tuning.

## Imagery (fixed before extraction)
- **Season composite per year:** median of clear observations 15 April–31 July (Sentinel-2: clouds, shadows and cirrus removed
  with the L2A scene classification layer, classes 3, 8, 9 and 10; Cloud Score+ is an Earth Engine product and is not used;
  L2A for every model; Sentinel-1 IW GRD VV/VH, dB, all orbits). Years 2018, 2019 (pre), 2020 (I₀), 2025 (post).
- **Chip size:** 224 × 224 pixels at 10 m (the size the models were trained on).
- **Source:** public archives as shared tiles in the project lead's Drive (Open decision 1).

## Sample (image chips are costly, so a fixed subsample)
- From each family's W3-4 comparison sample (same seeds), draw at most **3,000 positives** (seed 30) and their
  region-matched comparison parcels, for comparison B and, for the two negative controls, comparison A. Expected size:
  about 40,000 unique parcels × 4 years.
- **All feature families are re-scored on this same subsample** (AlphaEarth, TESSERA, Presto, Sentinel-2 indices, TM,
  SS, GA, OE and the secondary models), so every comparison is on identical parcels and years. GA, which needs no chips, is also run on the full
  W3-4 sample and reported there beside the earlier four.

## Metric, checks and tests (unchanged rules)
- I* as in W3-4 (pre = mean of 2018–2019; I₀ = 2020; post = 2025); calibration (both negative controls within ±0.02
  against never-treated land); selection invariance (|I*(A) − I*(B)| < 0.03); detectability (95% interval above 0.02).
- **Tests (primary models only):** for each of the six option families, each new primary model (TM, SS, GA, OE) against
  each of the four existing families and the new models against each other (22 pairs × 6 = 132 tests), paired bootstrap
  of I* differences (1,000 resamples within held-out regions), Holm over the 132.

## Reading, fixed in advance
- **Same trap:** TM, SS, GA or OE falls into the selection trap if, against never-treated land, both negative controls reach
  AUC ≥ 0.60 (they cannot be seen, so any such score is selection). Calibration of I* is reported separately with the
  existing ±0.02 rule.
- **Same answer:** each new model gives the same answer if its detectable families equal the five found so far.
- **Better than the no-AI baseline:** each new model beats the plain indices for a family if the difference is positive with
  Holm-adjusted p < 0.05, and the lead is not established if the model fails calibration.
- **Expectation stated now, not used in the rules:** neither ESA-linked model changes the conclusion; TerraMind, which
  sees radar and optical together, may do best on no-till.

## Decisions before registration (all settled)
1. **Imagery source: decided (30 October 2026), public archives as shared tiles in the project lead's Drive.**
   Sentinel-2 L2A and L1C (for SS), Sentinel-1 GRD and Harmonized Landsat Sentinel-2 (for Prithvi) are read from public
   archives without credentials (Microsoft Planetary Computer, or the AWS open-data buckets where Planetary Computer
   lacks a product). For each 50 km square and year, the season composite (Imagery, above) is computed once per sensor
   as a tile, stored in a dedicated folder in the project lead's Google Drive (`EO-ELMs_foundation_models/tiles/`), and
   every model's chips are cut from those tiles, so all models see identical pixels. Only embeddings are kept on the
   project machine. Earth Engine is not used for this addendum: the project went over its noncommercial quota on
   30 October 2026. Per-field downloads are not used: the OlmoEarth pilot showed them too slow (over two hours for 200
   fields and two seasons). Monthly mosaics for OlmoEarth are built from the same archives into the same folder.
2. **Sample size: decided (30 October 2026), 3,000 positives per family.** 3,000 positives per family keeps the extraction near 40,000 parcels × 4 years of 224 × 224 chips
   (about 110 GB of raw imagery, processed in streams, embeddings only kept); a smaller sample widens the intervals.
3. **Checkpoint for SS: decided (30 October 2026), the DINO ViT-S/16 checkpoint.**
4. **OlmoEarth window: decided (30 October 2026), 64 × 64 pixels with patch size 8** (OE, above). In the pilot both
   64 × 64 (patch 8) and 16 × 16 (patch 4) windows embedded all 200 parcels in both seasons; the larger window
   separated fields more (random-pair cosine 0.914 against 0.938, same-field 0.973 for both) at about 7 times the
   embedding time. Monthly mosaics as in the pilot (Ai2's tutorial settings). **Compute
   environment (pilot, 30 October):** OlmoEarth needs PyTorch ≥ 2.9 (it imports `torch.distributed.fsdp.fully_shard` and
   `torch.distributed.tensor`); the project machine is an Intel Mac, for which PyTorch stops at 2.2.2, so OlmoEarth (and
   probably TerraMind through TerraTorch) must run on Linux (e.g. Google Colab with the project Drive, or a cloud VM).
6. **Sentinel-2 input for SS: decided (30 October 2026), L2A with the gap stated.** SSL4EO-S12 checkpoints were trained
   on L1C (13 bands, top of atmosphere), which is not available from the public archives without credentials. SS is run
   on the same L2A tiles as the other models, using the 12 L2A bands and filling the missing cirrus band B10 with its
   SSL4EO-S12 training mean, with the checkpoint's own normalisation. The input mismatch (surface reflectance instead of
   top of atmosphere; B10 filled) is stated with every SS result, and a weak SS result is not read as evidence against
   the model.
5. **Galileo: decided by its pilot (30 October 2026), single-pixel input.** Weight licence (now confirmed: MIT on the model card) and single-pixel support, confirmed in a pilot on one 50 km square before registration
   (no outcome is looked at in the pilot).

## Output
`wp3_elms_effect/results/w3_4_esa_models.md`, `.json` (aggregates only).

## Record
| Date | Change | Reason |
|---|---|---|
| 2026-10-30 | Draft written; Major TOM precomputed embeddings excluded (one image per grid cell, 2016–2023) | Project lead's request to include ESA models |
| 2026-10-30 | Galileo added to the draft | Project lead's request |
| 2026-10-30 | OlmoEarth-v1-Base added as primary; Prithvi-EO-2.0, Copernicus-FM and Clay v1.5 as secondary (reported, not tested); licences checked on the model cards | Project lead's request after Ai2's benchmark chart |
| 2026-10-30 | OlmoEarth pilot stopped before any weights or imagery were downloaded: the encoder cannot be built on the project machine's PyTorch 2.2.2 | Compute environment |
| 2026-10-30 | Galileo pilot (square 10_2, seasons 2018 and 2025, 2,806 parcels, no labels read; `shared/src/galileo_pilot.py`): base encoder runs on single-pixel monthly inputs (patch size 1), 768-d embeddings, no non-finite values, 136 ms per parcel on the project CPU; same-field cosine across seasons median 0.989 against 0.983 for random pairs (mean-pooled tokens are highly similar, as usual; classifiers standardise features). Single-pixel input adopted for GA | Pilot |
| 2026-10-30 | OlmoEarth pilot prepared as a Colab notebook in the project lead's Drive (`EO-ELMs_foundation_models/olmoearth_pilot.ipynb`, 200 parcel points from square 10_2, seasons 2018 and 2025, Sentinel-1/2 from Planetary Computer, 64 × 64 and 16 × 16 pixel windows) | Compute environment |
| 2026-10-30 | Project lead's decision: models trained only on web photos (e.g. DINOv2, CLIP, SigLIP) are excluded; DINOv3's satellite-trained version is to be added as a satellite image model (colour only). Its checkpoint, input bands and licence are to be verified on the model card before registration, and its role (primary or secondary) decided then | Project lead's decision on the model families |
| 2026-10-30 | DINOv3 satellite model card and licence checked (above). Proposed: secondary (reported, not tested), because it sees colour only and was trained at 0.6 m; access to be requested by the project lead | Check before registration |
| 2026-10-30 | DINOv3 satellite version added as secondary (reported, not tested) | Project lead's decision |
| 2026-10-30 | Open decisions 2 and 3 settled: 3,000 positives per family; SSL4EO-S12 DINO ViT-S/16 checkpoint | Project lead's decisions |
| 2026-10-30 | Open decision 1 settled: public archives as shared tiles in the project lead's Drive; Earth Engine not used (quota) | Project lead's decision |
| 2026-10-30 | Consequences of decision 1: the L2A cloud mask changes from Cloud Score+ (Earth Engine only) to the scene classification layer; a new open decision 6 on the L1C source for SSL4EO-S12 | Follows from the imagery source |
| 2026-10-30 | Open decision 6 settled: SS runs on L2A (B10 filled with its training mean), the gap stated with every SS result | Project lead's decision |
| 2026-10-30 | OlmoEarth pilot run on Colab (T4 GPU, PyTorch 2.9.1; no labels read). Windows 15 min; imagery search 5.5 min; monthly Sentinel-1/2 mosaics from Planetary Computer for 800 windows took 2 h 43 min (12 s per window, 1.1 GB). 16 × 16 pixel windows, patch 4: 200 of 200 parcels in both seasons, 768-d, no non-finite values, 129 s for 400 windows; same-field cosine across seasons median 0.973 against 0.938 for random pairs. 64 × 64 windows, patch 4: out of GPU memory at batch 8 (54 GiB requested) and at batch 1 (6.75 GiB); rerun with patch 8 under way. Per-window downloads are too slow for the full run, which supports shared tiles (decision 1) | Pilot |
| 2026-10-30 | OlmoEarth pilot, 64 × 64 windows rerun with patch 8 and batch 1 (cell added to the notebook): 200 of 200 parcels in both seasons, 768-d, no non-finite values, 889 s for 400 windows (about 7 times the 16 × 16 run); same-field cosine across seasons median 0.973 against 0.914 for random pairs (16 × 16, patch 4: 0.973 against 0.938). Both window sizes work on a T4; open decision 4 (window) goes to the project lead | Pilot |
| 2026-10-30 | Open decision 4 settled: OlmoEarth 64 × 64 windows, patch size 8, field embedding = mean of the 2 × 2 centre patch tokens (160 m); all decisions settled; addendum registered by public commit | Project lead's decision |
| 2026-11-20 | TerraMind pilot prepared as a Colab notebook in the project lead's Drive (`EO-ELMs_foundation_models/terramind_pilot.ipynb`), not yet run; no labels read. Same 200 parcel points and seasons (2018, 2025) as the OlmoEarth pilot; registered TM settings (TerraMind-1.0-base via TerraTorch `terramind_v1_base`, S2L2A 12 bands + Sentinel-1 VV/VH in dB, `merge_method='mean'`, median composite 15 April–31 July with scene-classification classes 3, 8, 9, 10 removed, 224 × 224 chips, mean of the 2 × 2 centre tokens); composites built once per square as tiles in `tiles/` (decision 1); inputs standardised with TerraTorch's own pretraining means and standard deviations (the encoder does not standardise; values checked in the TerraTorch source); float32 throughout. Implementation choices stated now: Sentinel-1 from Planetary Computer `sentinel-1-rtc` (gamma0, terrain-corrected) whereas TerraMind's S1GRD pretraining data are sigma0 GRD, a gap to be stated with any TM result; the +1,000 offset of Sentinel-2 processing baseline 04.00 onward removed; pixels with no clear observation set to the pretraining mean and counted. Measures: imagery time and size, time per chip, shape, non-finite share, filled-pixel share, same-field against random cosine, projected cost of the registered extraction. To run after the E3b extraction frees the GPU | Project lead's request; compute environment |
| 2026-11-21 | TerraMind pilot, first run stopped and notebook changed before rerunning; no labels read. The first run (started about 11:52 on a Colab T4) was disconnected by Colab for inactivity while still building the 2018 whole-square composites; nothing was written and no embeddings were made. Change: composites are now built per parcel chip (224 × 224 at 10 m on the same UTM 30N grid, chip centre snapped to the 10 m grid) instead of once per square as tiles, a departure from decision 1 for this pilot; per-pixel values are the same as cutting from a tile (same scenes, masking, offset removal and per-pixel median). Each chip is saved to `tiles/terramind_chips/` as soon as it is built and a rerun skips saved chips; 8 chips are built in parallel with progress printed; Planetary Computer items are re-signed per chip; failed chips are retried once. Model, normalisation, chip size, centre tokens and float32 unchanged. The projected cost is now reported per chip. Checked locally on one 2018 chip before upload: 35 s, shapes 12 × 224 × 224 and 2 × 224 × 224, no missing values | Colab runtime timeout; resumable extraction |
| 2026-11-21 | TerraMind pilot, second run stopped and resumed; no labels read. All 200 chips for 2018 were built and saved (16:42–17:29, about 47 min with 8 in parallel); Colab then disconnected the runtime for inactivity before any 2025 chip was saved. One 2025 chip checked locally (49 s, values in range), so 2025 is not failing as such. Change before resuming: a 120 s HTTP read timeout so a stalled read fails and is retried rather than hanging; nothing else changed and per-pixel values are unaffected. The run resumes from the saved chips (2018 is not rebuilt); the page is clicked periodically to avoid the inactivity timeout | Colab runtime timeout |
| 2026-11-22 | TerraMind pilot, third stop diagnosed and fixed; no labels read. The resumed run (from 23:37) saved 68 chips for 2025 and then failed at 00:20; resumed at about 00:55, it reached 140 and failed again at 01:36. Each stop came about 45 minutes after the chip cell started (as did the end of the 2018 run on 21 Nov), which matched Planetary Computer access-token expiry: the catalogue was opened with `sign_inplace`, so items were signed at search time, and the per-chip `planetary_computer.sign` leaves already-signed links unchanged, so every chip reused the start-of-cell token. Fix: the catalogue is opened unsigned and each chip signs its items when it is built (checked locally). Only how links are signed changed; the imagery, masking and composite are as before. The run resumes from the 200 + 140 saved chips | Planetary Computer token expiry |
| 2026-11-22 | TerraMind pilot result (feasibility only; no labels or outcomes read). Finished 02:44 on a Colab T4 after the token fix; all 400 chips (200 parcels × 2018, 2025) built and embedded. The final summary cell failed with a TypeError, so the summary was computed locally from the saved embedding and chip files with the same definitions (`w3_4_terramind_pilot_summary.json`). Inputs: 2018 128 S2 / 164 S1 items, 2025 197 / 89 (offset removed on 55 S2 days); per chip on average 52 (2018) and 78 (2025) S2 scenes, median 26 and 21 clear observations, effectively no pixel without a clear observation (share 1.2e-6 and 0), no non-finite embeddings; 768 dimensions. Same-field cosine across seasons median 0.960 (IQR 0.939–0.973) against 0.900 (0.877–0.917) for random pairs; 90% of fields above the random median, so the embedding keeps field identity across seven years. Cost: model 20–24 ms per chip, about 1 GPU-hour for the registered 160,000 chips; imagery 100 s (2018) and 275 s (2025) per chip, about 1,040 hours with 8 chips in parallel for 160,000 chips, so imagery access, not the model, sets the cost of the registered extraction. 2025 chip times may be inflated by the failing periods before the fix. Decision on the full extraction is for the project lead | Pilot result |
| 2026-11-28 | TerraMind imagery-speed test registered before running; no labels or outcomes read. Project lead's decision: test faster imagery access before deciding on the full extraction. Method (decision 1 as registered): the season composite is built once for the pilot tile (the 200 pilot parcels' bounding box plus chip padding, UTM 30N, 10 m) in 1,024 × 1,024-pixel blocks, each block saved as soon as it is built (resumable), items signed per block; same collections, dates, masking (classes 0, 3, 8, 9, 10), offset removal, per-pixel median and dB conversion as the pilot (per band, to limit memory, which does not change values). Season 2025 (the slower season in the pilot). Run on the project laptop, not Colab; for a like-for-like comparison the pilot's per-chip method is timed in the same session on the first 16 pilot parcels (8 in parallel, as in the pilot). Measures: tile wall time, time per block, scenes per block, MB read; per-chip time; agreement of the 16 chips cut from the tile with the per-chip composites (share of identical pixels, maximum absolute difference; expected identical); projected machine-hours for the registered extraction with tiles (82 squares with parcels × 4 years, each counted as a full 2,500 km² square, an upper bound) against per-chip. The test tile is a throwaway artefact and is deleted after the check; only the summary is kept (`w3_4_terramind_fetch_test.json`). Decision on the full extraction stays with the project lead | Project lead's decision; imagery cost |
| 2026-11-28 | TerraMind imagery-speed test result (no labels or outcomes read; `w3_4_terramind_fetch_test.json`). Season 2025, project laptop. Per-chip method, 16 chips, 8 in parallel: 6.6 min, 24.8 s wall per chip (Colab pilot about 34 s). Tile method, 51.8 × 51.9 km (2,689 km²) in 36 blocks, 3 in parallel: 60.9 min, on average 104 S2 scenes and 283 s per block. Chips cut from the tile against per-chip composites: Sentinel-2 identical in every pixel of all 16 chips; Sentinel-1 identical in 9 chips, the other 7 differ on 0.2–1.3% of pixels (scattered, median 0.2 dB, maximum 5.5 dB), likely because S1 is resampled to the 10 m grid and the nearest-neighbour pick depends on the read window (not tested). Projection for the registered extraction on this machine: tiles 310 hours (82 squares × 4 years, each counted as a full square, an upper bound; 0.94 h per square-year) against 1,102 hours per chip, 3.6 times faster; tile cost scales with area, not with the number of parcels. Deviations: 3 of 36 blocks failed at 13:34 when the cached Planetary Computer token expired mid-read and succeeded on retry (their wasted reads are in the tile time; a full run must refresh the token before expiry); the size measure is decoded array size (88.5 GB per tile-season), not bytes transferred. Test tile and chips deleted as registered. Decision on the full extraction is for the project lead | Speed-test result |
| 2026-12-05 | **Project lead's decision: no full TerraMind extraction.** TM is reported from its pilot only (feasibility, field identity across seasons, cost) and is not entered in the comparison; the speed test stands as the record of what a full run would cost. No labels were read for TM at any point | Project lead's decision; time |
| 2026-12-14 | **Project lead's decision: full TerraMind extraction after all, with Clay v1.5, on the project laptop** (reverses the decision of 5 December). Compute options were put to the project lead (laptop all England, laptop cut area, cloud VM, Clay on edges only); chosen: laptop, cut area. The complementarity test (Addendum 5) was already running and its first family results had been seen, so for that question TM and Clay are exploratory additions; for their own detection readings the rules above apply unchanged. No labels read for TM or Clay | Project lead's decision |
| 2026-12-14 | **Environment test before registration of the run (random inputs only; no imagery, no labels).** Separate environment `.venv-fm`: Python 3.11, PyTorch 2.2.2 (last for this Intel Mac), TerraTorch 1.2.16; Clay v1.5 code from github.com/Clay-foundation/model at commit f14e698 (the PyPI wheel `claymodel` 1.5.0 installs loose top-level modules such as `model.py` and `utils.py` into site-packages and pins torch 2.4.0, so it was removed); weights from Hugging Face (`ibm-esa-geospatial/TerraMind-1.0-base`, `made-with-clay/Clay` v1.5/clay-v1.5.ckpt). float32 throughout. CPU time per 224 px chip, batch of 8, with another job running: TM 0.4 s (87.7M parameters), Clay v1.5 large encoder 2.5 s (311.4M). Outputs finite | Environment test |
| 2026-12-14 | **Run plan, fixed before any imagery is fetched** ([`src/w3_4_fm_sample.py`](../src/w3_4_fm_sample.py), [`src/w3_4_fm_extract.py`](../src/w3_4_fm_extract.py)). (1) **Sample** drawn by the registered rule (same W3-4 samples and seeds; at most 3,000 positives per family, seed 30, region-matched comparisons; B for the six families, A for the two controls): 48,000 family rows, 37,995 unique parcels ([w3_4_fm_sample_summary.json](w3_4_fm_sample_summary.json)). Only membership was used. (2) **Clay subsample (deviation, time):** Clay is run on a nested subsample of at most 1,000 positives per family (seed 31) and region-matched comparisons drawn from the 3,000-sample's comparisons: 14,546 parcels. Clay stays secondary (reported, not tested); its intervals are wider and are compared with the other families re-scored on the same 1,000-subsample. (3) **Imagery (deviation from Open decision 1):** no tiles in the Drive and no Colab. The season composite (rules unchanged, as in the pilot: S2 L2A with SCL classes 0, 3, 8, 9, 10 removed and the baseline-04.00 offset removed; Sentinel-1 RTC VV/VH in dB, as in the pilot) is built per 10.24 km block of UTM 30N, only for the 1,214 blocks that hold sample parcels, over the bounding box of the block's chips; each chip is cut from one composite, embedded at once, and discarded; only embeddings and per-chip quality figures are kept. The speed test found Sentinel-2 identical whatever the read window and Sentinel-1 different on 0.2–1.3% of pixels; this is stated with the results. (4) **Token fix:** cached Planetary Computer tokens with under 20 minutes left are dropped before every read. (5) **Clay field embedding:** patch size 8 gives a 28 × 28 token grid, so the field embedding is the mean of the 4 × 4 centre tokens (320 m, the same neighbourhood as TM's 2 × 2 of 16-pixel patches); time = 7 June of the season, 11:00 UTC; lat/lon of the parcel; Clay's own band means and standard deviations; non-finite pixels set to 0 after standardising, as for TM. (6) **Expected time:** about 130–170 hours of imagery fetching with 3 parallel reads (block estimate 127 h, plus padding to whole chips), embedding alongside. (7) The first four block-seasons are a check; any fix is recorded before the full run continues. Other registered models (SS, GA, OE as chips, Prithvi, Copernicus-FM, DINOv3) are not part of this run | Run registration |
| 2026-12-14 | **Four-task check passed; full run started** (no labels read). One block (56 parcels, 23 in the Clay subsample) × 4 seasons, 11:24–11:37: 41–66 Sentinel-2 days and 88–119 Sentinel-1 scenes per season, fetch 277–308 s per block-season with 3 in parallel, no unfilled Sentinel-2 or Sentinel-1 pixels in any chip, median 14–17 clear observations per pixel, all TM (768) and Clay (1,024) embeddings finite. TM same-field cosine 2018 vs 2025 median 0.931 against 0.893 for random pairs (pilot 0.96 vs 0.90). Throughput implies about 135 hours for the 4,852 block-seasons. Notes: the block count with chip centres snapped to the 10 m grid is 1,213 (1,214 before snapping); Clay's training-time teacher (DINOv2 ViT-L, timm) is downloaded and built when the checkpoint loads but is not used. No fix was needed | Check and start |
| 2026-12-15 | **Run paused by the disk guard and restarted in chunks (deviation, operational; no labels read).** At 03:43 the guard stopped the run at 630 of 4,848 tasks (641 block-season files on disk) because free disk had fallen from 31 GB to 9 GB; the output folder did not grow, and about 40 GB came back once the process ended, so the loss was the process's own memory spilling to disk. Likely cause: all tasks are submitted to the thread pool at once and every finished task's chips stay referenced until the pass ends. Fix without changing any computation: the same script, settings and float32 models are re-run in fresh processes of 100 tasks each (`--limit 100`; finished tasks are skipped by their QA file), with the disk guard checked before each chunk (`logs/fm_chunked_run.sh`). Models reload per chunk (about a minute); no change to sample, composites or embeddings | Deviation; disk |
| 2026-12-15 | **Restart notes (operational; no labels read).** Two restarts failed at import before any imagery was read (shell profile pointed PROJ/GDAL at Anaconda; Clay code path not set): the runner now clears those variables and sets `PYTHONPATH=third_party/clay` as in the script's usage line. One chunk then hung on network reads (no task from 03:54 to 05:20, Planetary Computer answering intermittently) and was killed; a watchdog (`logs/fm_watchdog.sh`) now kills any chunk with no finished task for 45 minutes, and the runner starts a fresh one. One task failed when its imagery token expired mid-read during the slow period and is retried. None of this changes what is computed | Deviation; operations |
| 2026-12-15 | **Script options added for WP1 Addendum F (no change to this run).** `w3_4_fm_extract.py` gains `--sample`, `--out`, `--seasons` and `--end`; their defaults reproduce this run's sample, output folder and 15 April–31 July seasons exactly (checked), so resumed chunks compute the same thing | Code note |
| 2026-12-18 | **Run interrupted by a restart of the project laptop (operational; no labels read).** The chunk started 11:24 stopped at 2,630 block-season files; runner and watchdog restarted 13:42 unchanged; finished tasks are skipped and unfinished ones redone by the resumable script | Operational |
| 2026-12-19 | **Correction to the environment record of 14 December (no effect on outputs found).** `.venv-fm` has **TerraTorch 1.1.1** installed (package metadata), not 1.2.16 as recorded. The run's load-time checks hold under the installed version (same weights `terramind_v1_base`, pretraining constants asserted at load, output shape asserted at every batch), and the pilot and run used the same environment throughout, so the record is corrected, not the run | Correction |
