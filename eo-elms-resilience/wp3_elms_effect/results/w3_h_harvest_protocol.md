# W3-H protocol: economic resilience. Do ELMs fields hold their harvest better in bad seasons?

**Status: registered 30 October 2026 by public commit, before any field-level
harvest index is computed.** Builds on the WP3 decisions record ([preregistration.md](preregistration.md): H1 contrast,
section 7 matching, frozen-plan estimator, shocks), the W3-4 detection results ([w3_4_metric.md](w3_4_metric.md)) and
the WP1 nowcast ([protocol.md](../../wp1_regional_signal/results/protocol.md), model "Sentinel-2 + weather", Defra
regional yields). Changes after registration go in the record at the end.

## Why
The programme asks whether Earth observation can help policy on the **physical** and **economic** resilience of UK
agriculture. WP3's H1 measures physical resilience: does agreement land's July greenness drop less in drought? The
economic counterpart is the harvest: **do ELMs fields hold their yield better in bad seasons than comparable non-ELMs
fields?** No open field-level yields exist in England. This protocol builds a field-level harvest index from EO and
weather, checks it against Defra's regional harvest before use, and only then compares ELMs and non-ELMs fields.

## Data
- **Harvest (ruler):** Defra *Cereal and oilseed production in the UK* (`data/raw/cops.ods`), regional yields (t/ha)
  for the 8 English Defra regions. Wheat, winter barley and spring barley; harvest years 2017–2025, plus 2026 once the
  final figures are published (10 December 2026).
- **Fields:** the Sentinel-2 cereal-land panel (381,400 parcels; half-monthly NDVI, NDRE, NDMI, March–August). Crop per
  field and season from CROME. ERA5-Land weather of the parcel's cell, as in WP1.
- **Scheme status and families:** as in W3-4 (agreement snapshot, entry 2021–2024, never-treated comparison).

## Step 1: the field harvest index (crop by crop)
- The WP1 model in use (ridge, "Sentinel-2 + weather", end-of-August cutoff) is fitted on region × season medians, as
  in WP1. It is then **applied to each field's own indices and its cell's weather**, giving a predicted yield anomaly
  (t/ha) per field and season. Fields are used only in seasons when CROME shows the crop in question.
- Leave-one-year-out: a field's index for season t comes from the model fitted without season t.

## Step 2: validation against Defra, fixed in advance (gate)
- **Aggregation:** for each region and season, the median of the field index over the crop's fields, compared with
  Defra's regional yield anomaly (leave-one-year-out, 2017–2025).
- **Gate:** the index is used for a crop only if the aggregated index reaches R² ≥ 0.40 against Defra's anomalies, and
  its mean absolute error in dry-spring seasons (2018, 2020, 2022, 2025) is no worse than 1.5 times that in other seasons.
  A crop that fails is reported, and Step 3 is not run for it.
- **Stated limit:** Defra's regional figures cannot show whether the index ranks fields correctly within a region. The
  field-level reading assumes it does. Farm or field yields (Farm Business Survey; partners' yield-monitor data) would
  test this and are noted as future validation.

## Step 3: ELMs against non-ELMs harvest (economic H1)
- **Contrast:** WP3's H1 design with the harvest index as the outcome. The effect of agreement land on the harvest
  anomaly in shock seasons minus non-shock seasons, against matched never-treated fields (section 7 matching with the
  E3 AlphaEarth components). Strata are ERA5 cell × season; SE clustered by ERA5 cell; seasons 2017–2025 (2026 added
  after 10 December); frozen-plan estimator; before-entry placebo 2017–2020.
- **Families:** the land-management families detected in W3-4 that leave the field in a cereal crop:
  - cover crops, which precede a spring crop;
  - no-till.

  Plus management-only agreement land. Herbal leys and grassland options take the field out of cereals by design and
  are reported only as the share of their fields leaving cereals.
- **Farm-level reading (secondary):** for agreement holders whose fields can be grouped into a holding (as in the
  existing farm grouping, `shared/data/farms`), the area-weighted harvest index of the holding's cereal fields. This
  is so that options taking land out of crops are not counted as harvest losses on the farm.
- **Regional context (descriptive, no causal reading):** Defra's regional yield anomaly in shock seasons against the
  region's share of cereal land in agreements (8 regions × 9 seasons).

## Reading, fixed in advance
- A family **holds its harvest better** if the shock-minus-non-shock contrast is positive with a 95% interval above
  zero, and the before-entry placebo's interval includes zero.
- It **holds worse** if the interval lies below zero. Otherwise "not shown".
- Results in t/ha are also stated in £/ha at Defra's average farm-gate price for the season, for the policy reading.
- **Expectation stated now, not used in the rules:** the physical cushion (H1 +0.08 SD of July NDVI) translates into a
  small, borderline harvest difference, about 0.1 t/ha for wheat in drought seasons.

## Links to the option-group drafts
The same Step 3 is run, as a "harvest part", in the drafts for linear features
([w3_1_linear_features_protocol.md](w3_1_linear_features_protocol.md); field interior) and ponds
([w3_w_ponds_protocol.md](w3_w_ponds_protocol.md); descriptive). It is not run for wet grassland, which has no cereal
harvest; see [w3_4_wet_grassland_protocol.md](w3_4_wet_grassland_protocol.md).

## Output
`wp3_elms_effect/results/w3_h_harvest.md`, `.json` (aggregates only).

## Decisions before registration (settled 30 October 2026: defaults adopted)
1. **Gate threshold:** R² ≥ 0.40, as drafted. WP1's region-level model reached 0.60 for wheat at end of August. **Decided:** R² ≥ 0.40.
2. **Farm-level reading:** whether the existing farm grouping is usable for this (to be checked), or whether this part
   waits for the Farm Business Survey. **Decided:** The farm grouping is checked before Step 3; if it cannot group fields into holdings, the farm-level reading is reported as not run.
3. **Farm Business Survey:** whether to apply for secure access through the UK Data Service. This is for the project
   lead to submit. **Decided:** No application for now; the field-level design stands without it.

## Record
| Date | Change | Reason |
|---|---|---|
| 2026-10-30 | Draft written, before any field harvest index was computed | Project lead's definition of economic resilience (the harvest) |
| 2026-10-30 | Open decisions settled with the defaults (above); protocol registered by public commit | Project lead's decision |
| 2026-11-04 | **Steps 1 and 2 clarified, before any field harvest index was computed.** (1) *Model:* the WP1 first-run ridge "Sentinel-2 + weather" at end of August for all three crops, as named in Step 1, not the later addenda. (2) *Field index:* the fold's model applied to the field's indices and its cell's weather, each minus the region's training-year mean as in WP1; a missing half-month or weather value is set to that mean; no clipping and no minimum number of clear half-months, as in the first run. Missing shares are reported. (3) *Gate R²:* WP1's out-of-sample R², pooled over the 72 region-seasons per crop, with Defra's anomaly taken from the region's training-year mean. (4) *Gate MAE:* absolute error pooled over region-seasons, dry-spring seasons against the other five seasons. (5) Step 3 is not run until the gate result has been reported to the project lead. | Make the gate computable without choices after results; resilience now comes before monitoring work |
| 2026-11-04 | Steps 1 and 2 run ([w3_h_harvest.md](w3_h_harvest.md)). All three crops pass: wheat R² 0.55, dry-spring error ratio 1.19; winter barley 0.57, 0.95; spring barley 0.43, 0.98. Step 3 not run yet | Gate result reported to the project lead before Step 3 |
| 2026-11-04 | **Step 3 clarified, before any contrast was computed.** (1) *Decides:* index of the three crops pooled, per family (all agreement land, management-only, cover crops, no-till), E3 matched sample, strata ERA5 cell × season as stated above, main dry-or-heat shock, seasons 2017–2025, comparisons needing an index in both seasons compared. (2) *Controls:* the frozen-plan estimator's own never-treated and not-yet-treated fields, for comparability with every other WP3 result; never-treated controls only is reported beside it. (3) *Placebo:* entry two seasons early on 2017–2020, as in Part F. *Holds worse* follows the rule above, with no placebo condition. (4) *Family members:* as in Part F (any code of the family); fields with only management-only codes are reported as a check. (5) *Reported only:* within cohort and its before-entry version, strata with CROME crop, each crop separately (same crop in both seasons), and July NDVI on the same rows. (6) *Leaving cereals:* herbal leys and grassland options, fields in cereals the season before entry, share with a non-cereal season from entry to 2025, against never-treated fields over the same seasons. (7) *Regional context:* Spearman correlation over region-seasons 2021–2025, shock if at least half the region's fields are in shock cells. (8) *Farm grouping checked:* it links agreements to companies by nearest location, covers only fields under an option and holds no fields for non-agreement farms, so it cannot group fields into holdings; the farm-level reading is reported as not run, as decided above. (9) *£/ha:* no Defra price series is held locally, so £/ha is left unstated until one is obtained. | Make Step 3 computable without choices after results |
| 2026-11-04 | Step 3 run ([w3_h_harvest.md](w3_h_harvest.md)). The fixed rule reads **holds better** for all agreement land (+0.039 t/ha, +0.014 to +0.063; placebo −0.081, −0.162 to +0.001) and management-only land (+0.041, +0.012 to +0.071; placebo −0.095, −0.191 to +0.001); **not shown** for cover crops and no-till. Reading kept as fixed, with its fragility reported: both placebo intervals include zero by 0.001, and never-treated controls only (+0.013, −0.018 to +0.044), within cohort and each crop separately all include zero. Index, not measured yield. Farm-level reading not run; £/ha not stated | Step 3 result |
| 2026-11-04 | **Project lead's decisions after seeing Step 3.** (1) Frozen-plan controls stay decisive, with never-treated controls only shown beside them; the two passes are described as formal passes that are not robust. (2) £/ha added with *Agriculture in the UK* (Tables 7.2b and 7.3b, published 9 July 2026): because the contrast spans several crops and seasons, each t/ha figure is multiplied by the mean UK feed wheat price for 2021–2025, with the range across all four price series in those seasons shown. This rule was set after the t/ha results were seen; it does not affect the reading. Prices are national and cover revenue only | Stated in the record |
| 2026-11-05 | Wet-winter contrast with this index fixed in Addendum 6 Part F's record before it ran ([w3_z_addendum6_hazards_protocol.md](w3_z_addendum6_hazards_protocol.md)); Step 3's readings above are unchanged | Project lead: run the wet-winter harvest contrast |
| 2026-11-05 | **Reading limit found after the wet-winter contrast ran.** After entry, most fields' dry-or-heat seasons are 2022 and 2025 and their wet seasons are 2021 and 2024, so Step 3's +0.039 and the wet-winter −0.040 ([w3_z_partf_harvest.md](w3_z_partf_harvest.md)) largely compare the same seasons with the sign reversed. The fixed Step 3 reading stands as registered; this limit is reported beside it | Check made after results, weather only |
| 2026-11-05 | **Decision 3 reversed: apply for the Farm Business Survey.** The project lead submits. **Checked first:** the UK Data Service offers it under Special Licence, and grid references (Section A) are removed from the microdata, so it can't be linked to fields and can't test whether the index ranks fields within a region, the limit named in Step 2. It can test farm-level yields and income by region, season and farm type, and relate scheme payments to income in bad seasons. Field-level validation still needs yield-monitor or YEN data | Project lead's decision |
| 2026-12-14 | **2026 season: crop labels from Sentinel-2, registered before any classifier was trained** (project lead's decision; [`src/w3_h_crop2026.py`](../src/w3_h_crop2026.py)). CROME stops at 2025 in the project's data and no 2026 edition could be found (searched 14 December), so W3-H, W3-T and Part F cannot select 2026 crop fields. WP1's 2026 classifier was checked first from its published 2025 figures and is too weak for field-level use (winter barley precision 0.75, recall 0.60; spring barley 0.45, 0.75). New classifier: classes wheat (AC66, AC32), winter barley (AC63), spring barley (AC01), other; features the 36 half-monthly NDVI/NDRE/NDMI values (March–August) plus the previous-year CROME code (20 most common, rest pooled); gradient boosting (400 iterations, learning rate 0.1, seed 12, at most 1.5 million parcel-seasons). **Gate:** trained 2017–2024 and tested on CROME 2025; a crop's 2026 labels are used only if its 2025 precision and recall are both ≥ 0.90. A crop that fails is reported and left out of the 2026 season (so 2026 may enter for wheat only); the 2026 labels come from the same model refitted on 2017–2025. Labels are provisional: every 2026 analysis that uses them is re-run when CROME 2026 is published, and both versions are reported. The 2026 harvest analyses themselves (W3-H Steps 2–3 with 2017–2026, W3-T, Part F) are registered separately after the gate result | Project lead's decision; registration |
| 2026-12-14 | **2026 crop classifier: gate failed for all three crops** ([w3_h_crop2026.md](w3_h_crop2026.md)). 2025 test (precision, recall): wheat 0.918, 0.870; winter barley 0.768, 0.602; spring barley 0.455, 0.757; overall accuracy 0.826. None reaches 0.90 on both, so by the registered rule no 2026 labels are produced and the 2026 season does not enter W3-H, W3-T or Part F; it waits for CROME 2026. The previous-year crop added little over WP1's classifier (wheat recall 0.856 → 0.870, winter barley precision 0.748 → 0.768). The largest confusion is winter barley read as spring barley (10,724 of 43,659), which a March–August profile cannot separate well, and other crops read as spring barley (13,133). Any further attempt (for example with autumn and winter imagery) needs its own registration, keeps the 0.90 gate, and is reported as a second attempt | Result |
| 2026-12-14 | **Second attempt at 2026 crop labels, registered before training, after the first failed the gate** (project lead's decision; `w3_h_crop2026.py --attempt2`). Reason, stated from the first attempt's confusion table: winter barley was read as spring barley, which a March–August profile cannot separate, whereas autumn sowing shows as green cover in February–March. Change: add Addendum 6 Part F's February–March Sentinel-2 counts per field (clear dates, clear dates with NDVI > 0.3, water dates, and their ratio green/clear). Leakage checked first: they were extracted for the same fixed 381,400 cereal-land parcels in every year (`cereal_land`), not for the year's CROME cereals. They begin in 2018, so training is 2018–2024 and the refit 2018–2025. Classes, model, seed, sample cap, test year (CROME 2025) and the **0.90 gate unchanged**. This is the last attempt registered: if a crop fails again, its 2026 season waits for CROME 2026. Both attempts are reported. Expectation stated now, not a rule: winter barley improves most; wheat may pass; spring barley likely still fails (confusion with other spring crops) | Project lead's decision; registration |
| 2026-12-14 | **Second attempt: gate failed again for all three crops** ([w3_h_crop2026_attempt2.md](w3_h_crop2026_attempt2.md)). 2025 test (precision, recall), attempt 1 → 2: wheat 0.918, 0.870 → 0.921, 0.872; winter barley 0.768, 0.602 → 0.767, 0.603; spring barley 0.455, 0.757 → 0.455, 0.775; accuracy 0.826 → 0.828. The February–March counts were present for every field (green share for 98.1%) and differ by crop on average (green share in 2025: wheat 0.84, winter barley 0.73, other 0.68, spring barley 0.39), but add almost nothing beyond the March–August profile. As registered, this was the last attempt: **the 2026 season waits for CROME 2026** in W3-H, W3-T and Part F; no 2026 labels were written. Implementation note: the first run of attempt 2 trained and wrote its JSON, then stopped on a string error in the report code; after the fix the rerun gave an identical JSON (checked byte for byte) and wrote the report | Result |
