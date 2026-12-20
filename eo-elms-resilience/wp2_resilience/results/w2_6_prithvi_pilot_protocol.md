# W2-6 protocol: Prithvi-EO-2.0 pilot for the drought-legacy and harvest questions

**Status: registered 20 December 2026 by public commit (approved by the project lead), before anything was run or downloaded.** Only
catalogue metadata were read before drafting (public STAC catalogue and model-card listings, below); no imagery, no
weights, no labels. Feasibility pilot: it reads no label and no outcome, and decides nothing by itself.

## Why
Prithvi-EO-2.0 (NASA and IBM) was registered on 30 October as a secondary model (W3-4 addendum 3, reported, not
tested) and never run: it needs its own Harmonized Landsat Sentinel-2 (HLS) pipeline at 30 m, it must be run by us
(nothing precomputed), and 30 m is coarse for option detection. Since then two gaps have become clear that it may fill
better than the models we have:
- **Drought legacy (W2-5 ladder)** needs a consistent yearly record 2017–2025 for every parcel. TerraMind, Clay and
  THOR are extracted for four seasons on samples only, and TESSERA, Presto and OlmoEarth have missing years. Prithvi
  reads a harmonised Landsat + Sentinel-2 record, and does **not** take weather as input, so a stress measure built
  from it does not contain the weather it is compared against.
- **Harvest nowcast (WP1 Addendum F)** needs in-season inputs bounded by a cutoff date. Prithvi takes several dates
  as input (four frames by default), so the frames can stop at the cutoff.

This pilot answers only whether a full run is feasible and how much it would cost, before any registered comparison.

## What was checked before drafting (20 December 2026; metadata only)
- **Model:** `ibm-nasa-geospatial/Prithvi-EO-2.0-300M-TL`, licence Apache-2.0 (model card). Config: 6 bands
  (HLS B02, B03, B04, B05, B06, B07 = blue, green, red, narrow NIR, SWIR 1, SWIR 2; for HLS S30 the same bands are
  B02, B03, B04, B8A, B11, B12), 224 × 224 pixel input, 4 frames, 16 × 16 pixel patches, 1,024-d tokens, time and
  location encodings (the "TL" variant), training band means and standard deviations given. Weights file
  `Prithvi_EO_V2_300M_TL.pt`, **1.33 GB**.
- **Code:** the project's `.venv-fm` (TerraTorch 1.1.1, used for TerraMind) already registers the backbone
  `terratorch_prithvi_eo_v2_300_tl`; no new environment is needed.
- **HLS without a login:** Microsoft Planetary Computer serves HLS v2.0 as `hls2-s30` and `hls2-l30` **from 2020 only**
  (catalogue extents; an England search returns tiles with all needed bands and the `Fmask` cloud layer). NASA's full
  HLS archive (2013 onwards) needs an Earthdata login, which the assistant will not create; only the project lead can.
- **Pre-2020 without a login:** Planetary Computer serves Landsat Collection 2 Level-2 surface reflectance
  (`landsat-c2-l2`, 1982 onwards) and Sentinel-2 L2A (already used by the project). An **HLS-like** input can be built
  from these (same six bands, 30 m, the project's cloud masks), but without HLS's bandpass and view-angle
  harmonisation, so it differs from what Prithvi was trained on.

## Design
- **Parcels:** the 200 parcel points of the TerraMind and OlmoEarth pilots (square 10_2), as before; no labels read.
- **Seasons:** 2018 (HLS-like only), 2020 and 2025 (both HLS and HLS-like).
- **Frames:** four monthly cloud-masked median composites, April, May, June and July (the registered W3-4 season ends
  31 July; the 15 July nowcast cutoff would drop the July frame, tested in a timing variant only). HLS cloud mask:
  `Fmask` cloud, cloud shadow, adjacent cloud and snow bits; Landsat: `QA_PIXEL` equivalents; Sentinel-2 L2A: the
  project's scene-classification mask (classes 0, 3, 8, 9, 10). Float32 throughout.
- **Chip and field embedding:** 224 × 224 pixels at 30 m (6.7 km) centred on the parcel point; the field embedding is
  the token whose 16 × 16 patch contains the point (a **480 m × 480 m** cell, larger than most fields). This
  coarseness is a property of the model at 30 m and is reported, not fixed: the pilot measures how many pilot parcels
  share a token.
- **Coordinates:** time (year, day of year of each frame's middle) and location (parcel latitude, longitude), as the
  TL model expects; the model's own normalisation.
- **Route bridge:** for 2020 and 2025, the same parcels embedded from HLS and from HLS-like inputs.

## Measures (no labels, no outcomes)
1. Time per chip-season on the project CPU; imagery read per chip-season; non-finite values.
2. Field identity: same-field cosine between seasons against random-pair cosine (as the TerraMind, OlmoEarth and THOR
   pilots).
3. **Route agreement:** same-field cosine HLS vs HLS-like in 2020 and 2025, against the same-field cosine across seasons
   within HLS. If HLS-like is as close to HLS as a field is to itself in another year, HLS-like can stand in for the
   missing 2017–2019 HLS.
4. Token sharing: share of pilot parcels whose token holds another pilot parcel.
5. Cost projection for (a) the drought-legacy record, all W2-5 parcels × 2017–2025, embedding whole 6.7 km chips once and
   assigning each parcel its token (so cost scales with area, not parcels); (b) the Addendum F sample at the 15 July and
   31 August cutoffs.

## Gate after the pilot (project lead)
Go or no-go for: (a) a drought-legacy rung (W2-5 ladder) on route HLS + HLS-like, or HLS from NASA if the project lead
chooses to create an Earthdata login; (b) a Prithvi arm in Addendum F. Each would need its own registered entry with
its reading rules before any outcome is read. Option detection is not proposed (30 m, 480 m tokens).

## Downloads and compute (approval needed)
- **Weights:** `Prithvi_EO_V2_300M_TL.pt`, 1.33 GB, from Hugging Face `ibm-nasa-geospatial/Prithvi-EO-2.0-300M-TL`
  (Apache-2.0), checksum recorded.
- **Imagery:** read from Planetary Computer in streams, composites per chip kept only in memory; embeddings and
  per-chip quality figures kept (a few MB). Expected under 5 GB transient.
- **Time:** to be measured; at most about a day of laptop time for 200 parcels × 3 seasons × up to 2 routes. Run at
  `nice -n 10`, beside the 21 December extractions only if it does not slow them; otherwise after them.

## Output
`wp2_resilience/results/w2_6_prithvi_pilot.md` / `.json` (aggregates only; no per-parcel output published).

## Record
| Date | Entry | Kind |
|---|---|---|
| 2026-12-20 | Draft written for the project lead; metadata checks only; not registered; nothing run or downloaded | Draft |
| 2026-12-20 | **Approved by the project lead and registered**, unchanged from the draft; weights download and pilot run approved | Registration |
