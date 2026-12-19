# THOR imagery pass: a further chip-based foundation model for harvest and option detection

**Status: REGISTERED 18 December 2026, approved by the project lead (with the pilot and its downloads), before anything was installed, downloaded or run for THOR. Applies to
Addendum 3 ([w3_4_esa_models_protocol.md](w3_4_esa_models_protocol.md)) and WP1 Addendum F
([wp1_addendum_f_complementarity_draft.md](../../wp1_regional_signal/results/wp1_addendum_f_complementarity_draft.md));
it changes none of their rules.**

## Why
THOR (Forgaard et al., 2026, arXiv:2601.16011; Norwegian Computing Center with ESA Φ-lab funding) is a recent model
pretrained on Sentinel-1, Sentinel-2 and Sentinel-3 (OLCI and SLSTR) together, with resolution chosen at inference.
It is the best new candidate in the model review of 18 December (`docs/gfm_landscape_2026_12_18.md`, private): a
further rung for the ladder, and, if Sentinel-3 can be used, a tool with a niche no current tool has (near-daily
coarse looks in cloudy seasons).

## What was checked before drafting (18 December 2026; model card, code repositories, paper)
- **Weights:** `FM4CS/THOR-1.0-base` on Hugging Face, licence field Apache-2.0; core code MIT; TerraTorch extension
  `thor_terratorch_ext` (Apache-2.0), loaded with `BACKBONE_REGISTRY.build("thor_v1_base", ...)`.
- **Architecture:** FlexiViT; base = 12 layers, 768 dimensions (paper supplement, Table S.6, about 94M parameters;
  to be confirmed on the loaded model in the pilot).
- **Inputs:** Sentinel-2 L2A (13 bands named in the pretraining config), Sentinel-1 VV/VH (sigma-naught), Sentinel-3
  OLCI Oa01–Oa21 at 240 m and SLSTR S1–S9 at 480/960 m, both from **Level-1** products. The paper states the model can
  use any subset of bands (one patch projection per band); fine-tuning ablations used Sentinel-1 only, Sentinel-2 only,
  and both.
- **Time:** single-date. The model "does not explicitly model time"; benchmarks are single-date.
- **Not found in the public material:** band normalisation statistics, Sentinel-1 scale (dB or linear), behaviour with
  a missing modality at inference without fine-tuning. These are settled in the pilot or the run does not go ahead.
- **Environment:** the extension pins `terratorch==1.2.5` and a git branch of THOR (`fused_alibi`); the project's
  `.venv-fm` has TerraTorch 1.2.16 and PyTorch 2.2.2 (the last for this Intel Mac; THOR needs ≥ 2.2.2, so it fits).

## Correction to the model review
**Without Sentinel-3, THOR is another single-date Sentinel-1 + Sentinel-2 model, like TerraMind.** Its cloud-gap niche
depends entirely on Sentinel-3 Level-1, which Planetary Computer does not serve (it serves Sentinel-3 Level-2 only, to
be confirmed in the pilot); Level-1 comes from the Copernicus Data Space or EUMETSAT, which need an account. The project
lead decides on access; the assistant does not create accounts or sign in. Sentinel-3 is therefore a **second stage**,
not part of the main run.

## Stage 0: pilot (feasibility only; no labels or outcomes read)
On the 200 TerraMind pilot parcels, seasons 2018 and 2025:
1. A separate environment `.venv-thor` if the extension cannot be installed in `.venv-fm` without changing TerraTorch
   there (the running extraction must not be touched).
2. Load THOR-base; confirm 768 dimensions, the band names, the normalisation statistics (from the code) and the
   Sentinel-1 scale.
3. Embed the TerraMind pilot composites rebuilt with the registered code: 224 × 224 chips at 10 m (ground cover
   2,240 m, inside the pretraining range of 960–46,080 m), patch size 8 (28 × 28 tokens, within the 1,296-token budget),
   Sentinel-2 L2A + Sentinel-1; field embedding = mean of the 4 × 4 centre tokens (320 m, as TerraMind and Clay).
4. Report time per chip, non-finite values, and field identity across seasons (same-field against random-pair cosine).
5. **Sentinel-3 check (no download):** list which Sentinel-3 Level-1 OLCI/SLSTR collections are reachable without an
   account; none is fetched.

**Gate after the pilot (project lead):** go / no-go for Stage 1, the environment route (A or B below), and whether to
seek Sentinel-3 access.

## Stage 1: Sentinel-1 + Sentinel-2 run
**Harvest (Addendum F) first, at almost no imagery cost.** The Addendum F extraction (`wp1_f_extract.py`, 28,800
field-seasons, 2018–2025, cutoffs 15 July and 31 August) has not started; it builds exactly the Sentinel-2 L2A +
Sentinel-1 composites THOR needs.
- **Route A (preferred):** THOR is added as a third encoder in that run, in the same process. Same composites, chips,
  field-embedding rule, float32. No extra download.
- **Route B (if THOR cannot share the environment):** the run writes, as a by-product, exact per-field copies of what
  THOR needs and THOR embeds them in its own environment. A 224 × 224 chip is too large to store for 28,800
  field-seasons (about 35 GB), so Route B stores only what the pilot shows is needed; if that still does not fit within
  the disk guard, it goes to the project Drive, or THOR waits for a separate pass.

**Option detection (Addendum 3 sample): a separate fetch pass,** because the TerraMind/Clay chips are not kept: about
5–6 days on the laptop for the W3-4 sample (4,852 block-seasons). The project lead decides after the harvest results
whether it is worth it.

## Analyses and readings (existing rules, no new rule)
- **Harvest (Addendum F):** THOR enters as further arms beside TerraMind and Clay: alone, with the indices, the cloud
  hand-off (L0 where the season is clear, THOR otherwise), and in the stack (A5, which is extended by THOR's PCA
  components). Addendum F's adopt rule, margin and dry-year rule apply unchanged; THOR is added to its Holm family.
- **Option detection (if the pass is run):** THOR as an L1 rung, N + THOR as L1+, and THOR appended to the router pool
  after the W3-L tools, under W3-L's readings.
- **Legacy:** not applicable (single seasons 2018–2025 would need annual composites for 2017–2025; not proposed).

## Stage 2 (optional): Sentinel-3
Only if the project lead obtains access. A separate record entry fixes the products (OLCI and SLSTR Level-1, as THOR's
pretraining), the compositing (clear-sky median over the same window) and the reading: THOR with Sentinel-3 against
THOR without it, in cloudy seasons (below-median clear Sentinel-2 looks) and overall. That is the test of the cloud-gap
niche.

## Order and resources
- The pilot can run now on CPU without touching the running TerraMind/Clay extraction (200 parcels, about 1 hour of
  imagery fetch, at a time of the lead's choosing). Stage 1 harvest runs with the Addendum F extraction after
  TerraMind/Clay finish (about 21 December).
- Downloads: the weights (about 0.4 GB for base, to be confirmed) and the Python packages. **Needs the project lead's
  permission** before any download.

## Known before this draft
All published results; the TerraMind and Clay pilots and run settings; no THOR output of any kind.

## Record
| Date | Entry | Note |
|---|---|---|
| 2026-12-18 | Drafted at the project lead's request | For approval |
| 2026-12-18 | **Approved by the project lead and registered; Stage 0 pilot and its downloads (weights, packages) approved** | Registered |
| 2026-12-18 | **Pilot environment (no imagery, no labels).** Route decided by the install: THOR cannot share `.venv-fm`, so a separate `.venv-thor` (Python 3.11; PyTorch 2.2.2, the last for this Intel Mac; TerraTorch 1.2.5 as the extension pins; THOR from github.com/FM4CS/THOR at 7ded3ce, which includes the `fused_alibi` branch; extension at 00223bb). TerraTorch 1.2.5 declares NumPy ≥ 2.2, which PyTorch 2.2.2 cannot use; installed with NumPy 1.26.4 and matching pins for pandas, SciPy, scikit-learn, scikit-image, OpenCV, Shapely, xarray, kornia (0.7.4; 0.9 needs PyTorch ≥ 2.3) and pyarrow (17.0.0) (`logs/thor_overrides.txt`). THOR-base loads: 768 dimensions, 94.1M parameters, 224-pixel input at ground cover 2,240 m; S2L2A 12 bands in the order of the W3-4 composites (B01–B12 without B10); normalisation statistics found in the extension code (`THOR_NORMALIZATION_PARAMS`): Sentinel-2 as reflectance 0–1, **Sentinel-1 in dB** (VV mean −13.0), so the registered composites fit after DN / 10000 | Pilot |
| 2026-12-18 | **Deviation (pilot sample).** The 200 TerraMind pilot parcels were chosen on Colab and their list is not on the project machine. Substitute fixed before any embedding: the first blocks, in the W3-4 run order, already extracted for both 2018 and 2025, until at least 200 parcels (5 blocks, 222 parcels), composites rebuilt with the registered code (`src/w3_4_thor_pilot_chips.py`, `src/w3_4_thor_pilot_embed.py`). Benefit: THOR can be compared with TerraMind on identical composites. Feasibility only; no labels read | Deviation |

| 2026-12-18 | Pilot interrupted by a restart of the project laptop after 1 of 10 block-seasons of chips (2018, block 54/603: 56 parcels, 1,526 s, slowed by the concurrent extraction); resumed 13:43, finished chips kept | Operational |
| 2026-12-18 | **Pilot result (feasibility only; no labels read).** Two settings fixed during the pilot, before any comparison was computed: (i) **ground cover 1,920 m** (the central 192 × 192 pixels of each registered 224-pixel chip), because 2,240 m is not divisible by the patches of THOR's 60 m band group (B01, B09) and 1,920 m is one of THOR's pretraining ground covers; patch 8 gives a 24 × 24 token grid and the field embedding is the mean of the 4 × 4 centre tokens (320 m, as TerraMind and Clay); (ii) **eager mode** (TORCHDYNAMO_DISABLE=1): THOR calls torch.compile, which needs a conda toolchain absent here; same computation without compilation. Result on 222 parcels × 2018, 2025 (444 chips): 768 dimensions, 94.1M parameters, no non-finite values, **4.2 s per chip** (median, sharing the machine with the TerraMind/Clay run); field identity across seasons: same-field cosine median 0.925 against 0.901 for random pairs, 73% of same-field pairs above the random median (**TerraMind on the same parcels and composites: 0.937 against 0.891, 73%**). **Sentinel-3 check:** Planetary Computer serves Sentinel-3 Level-2 only (OLCI land/water, SLSTR LST/FRP/WST, Synergy, SRAL); none of THOR's Level-1 OLCI or SLSTR inputs is reachable without an account. Summary in `w3_4_thor_pilot_summary.json`; code `src/w3_4_thor_pilot_chips.py`, `src/w3_4_thor_pilot_embed.py` | Pilot |
| 2026-12-19 | **Gate decision (project lead): go for Stage 1, harvest first; no Sentinel-3 for now.** Route A is ruled out by the pilot (THOR needs its own environment), so **Route B, spool variant**, fixed before any code change: `wp1_f_extract.py` gains `--thor-spool DIR` (default off: the Addendum F run is unchanged without it). With it, for each block-season and cutoff, the extractor writes the central 192 × 192 pixels of each field's registered 224-pixel chip (Sentinel-2 12 bands and Sentinel-1 VV/VH, float32, exactly as passed to TerraMind) and the parcel references to one file in the spool, before the QA file that marks the task done; it waits while the spool holds more than `--spool-cap-gb` (default 4 GB). A worker in `.venv-thor` (`src/wp1_f_thor_worker.py`) embeds each spool file with the pilot settings (THOR-1.0-base, S1GRD + S2L2A, ground cover 1,920 m, patch 8, mean merge, eager mode, float32, S2 = DN / 10000, S1 in dB, `normalise_for_thor`; field embedding = mean of the 4 × 4 centre tokens), writes `wp1f/{cutoff}/thor/{season}_{bx}_{by}.parquet`, then deletes the spool file. Same composites as TerraMind and Clay, no extra download, exact. Check before the run: the worker, fed the pilot chips through the spool format, reproduces the pilot embeddings. Readings unchanged (Analyses and readings above) | Gate; route |
| 2026-12-19 | **Stage 1 code check passed (no labels read).** The pilot's 444 chips were passed through the extractor's own `spool()` function and the worker (`--keep` check mode): all 444 THOR embeddings are **bit-identical** to the pilot's (maximum absolute difference 0.0). The extraction option and worker are registered as checked; the THOR arm runs with the Addendum F extraction when that starts | Check |
| 2026-12-19 | **Start approved by the project lead for 21 December, together with the Addendum F extraction (no labels read; nothing scored).** Launcher `logs/wp1f_chain.sh` waits for the TerraMind/Clay runner to end and starts only if all 4,852 W3-4 block-seasons are done, then runs `logs/wp1f_chunked_run.sh`: `wp1_f_extract.py --thor-spool shared/data/thor_spool --spool-cap-gb 4` (3 workers, as registered) in fresh processes of 100 tasks each (as the W3-4 run, so memory is released between chunks; done tasks are skipped by the script), with the W3-4 hung-chunk rule (a chunk with no new task for 45 min is stopped and the next chunk retries it), a 10 GB free-disk stop and a two-chunks-without-progress stop. The THOR worker (`wp1_f_thor_worker.py --idle-exit-min 120`, `.venv-thor`) runs beside it and is restarted if it is found stopped. 7,938 block-season tasks (dry count, 19 December), 28,800 field-seasons. Runs in parallel with the W3-L Galileo extraction (separate chain, unchanged). Exact settings unchanged; float32 | Start |
