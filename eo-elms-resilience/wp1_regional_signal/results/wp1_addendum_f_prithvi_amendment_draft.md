# Addendum F amendment: a Prithvi-EO-2.0 arm (A6) and reading H6

**Status: REGISTERED 21 December 2026, approved by the project lead unchanged; added as a record row of
[wp1_addendum_f_complementarity_draft.md](wp1_addendum_f_complementarity_draft.md) before any arm is scored. No arm has
been scored on real embeddings; the TerraMind/Clay Addendum F extraction has not started.**

## Why
Addendum F tests whether in-season AI models, fed only imagery up to the cutoff, improve the regional harvest nowcast.
Its arms use TerraMind and Clay (10 m, single composite per cutoff). Prithvi-EO-2.0 takes **several dates** as input, so it
can see the season's shape up to the cutoff rather than one composite, and the W2-6 pilot showed it runs without a login.
The project lead passed the W2-6 gate for this arm on 20 December.

## The arm
| Arm | Features |
|---|---|
| **A6** | A0 + Prithvi: 5 principal components fitted on training years, aggregated to region exactly as A1 and A2 in `src/wp1_f_score.py` |

- **Sample:** the registered Addendum F sample (28,800 field-seasons, 2018–2025, 150 per crop × region × season, seed 41),
  unchanged.
- **Imagery:** from the shared W2-7 pass (same tiles, one download per tile-season, cached). HLS-like route for every
  season, as W2-7. Frames for each cutoff: the window 15 April–cutoff split into **four equal consecutive windows**
  (15 July: 92 days; 31 August: 139 days; boundaries at day offsets round(k × N / 4)), each a per-pixel median of clear
  observations dated inside it. Nothing after the cutoff is used.
- **Field embedding:** as W2-6/W2-7: token of the patch holding the field point, mean over the 4 frames, time
  coordinates at window midpoints, float32.
- **Check before scoring:** on the first 50 tiles, each cutoff's frames from the shared pass are compared pixel by pixel
  with a separate fetch of that cutoff's own window; any difference stops the run (as the Addendum F one-download rule).

## Reading (added to the readings table)
| | Reading | Rule |
|---|---|---|
| **H6** | **A multi-date in-season model helps** | A6 adopted for a crop and cutoff by the registered adopt rule: R² at least 0.02 above A0 on the same seasons and dry-year MAE not higher |

## Unchanged
A0–A5, the adopt rule, H1–H5, the 0.40 cloud threshold, seasons, crops, cutoffs and levels are not changed. A6 is not
added to the A5 stack, and Prithvi is not used in the A3 hand-off (it reads optical bands only, so it cannot replace
Sentinel-2 under cloud).

## Stated, not rules
- Prithvi's 30 m pixels and 480 m tokens are coarse for single fields, but the arm is read at regional level, where the
  features are aggregated anyway.
- With 64 region-years, gains under 0.02 are likely, as Addendum F already expects for A1–A5.
- Cost: about 48 hours of embedding on top of the shared W2-7 pass (two cutoffs × 13,224 tile-seasons × 6.6 s).

## Record
| Date | Entry | Type |
|---|---|---|
| 2026-12-21 | Draft written after the W2-6 gate; nothing run, scored or downloaded | Draft |
| 2026-12-21 | **Approved by the project lead and registered**, unchanged; record row added to Addendum F | Registration |
| 2026-12-23 | Frame code for A6 recorded in the W2-7 record (`wp2_resilience/src/w2_7_prithvi_extract.py`, sets b and c); window boundaries 23/23/23/23 days (15 July) and 35/35/34/35 days (31 August); location coordinates at the tile centre (deviation from "as W2-6/W2-7" wording, logged there). Nothing fetched | Code |
| 2026-12-31 | **Arm A6 withdrawn by the project lead before scoring**; reason and status in the Addendum F record. H6 is not answered | Withdrawn |
