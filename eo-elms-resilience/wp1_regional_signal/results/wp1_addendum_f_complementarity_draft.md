# WP1 Addendum F: do in-season AI models, alone or handed off, improve the harvest nowcast?

**Status: registered 14 December 2026 by public commit (approved by the project lead without edits, after the CYCleSS
revision), before any cutoff-bounded imagery was extracted or any arm run.**
Companion to the gate confirmation draft ([w3_z2_gate_confirmation_protocol.md](../../wp3_elms_effect/results/w3_z2_gate_confirmation_protocol.md)):
the same complementarity question, asked of the harvest job.

## Why
Addendum D found that annual AlphaEarth embeddings lower harvest skill: they describe what land is, which changes little
between years, and they cover the whole calendar year, so they cannot be used in a mid-July nowcast. TerraMind and Clay are
image models run on imagery we choose, so they can be fed **only imagery up to the nowcast cutoff**. That makes them the
first AI models that can fairly join the harvest nowcast, and the first place to test a hand-off on this job: when cloud
blinds Sentinel-2 in June, a model that reads radar (TerraMind takes Sentinel-1) can take over.

## What is compared (per crop: wheat, winter barley, spring barley; per cutoff: mid-July, end of August)
| Arm | Features |
|---|---|
| A0 | The adopted model: Sentinel-2 indices + weather (as currently registered, including Addendum E) |
| A1 | A0 + TerraMind (Sentinel-2 and -1, cutoff-bounded composite), 5 principal components fitted on training years |
| A2 | A0 + Clay (Sentinel-2, cutoff-bounded), 5 principal components |
| A3 | **Rule hand-off:** for crop fields with no clear Sentinel-2 view in ≥ 40% of half-months from 1 March to the cutoff (the W3-Z threshold, unchanged), TerraMind's components replace their Sentinel-2 indices before aggregation; other fields keep Sentinel-2 |
| A5 | **Stack (added 15 December 2026, before any real run):** A0 + TerraMind and Clay together; each embedding column standardised on the training years, then 5 principal components fitted on training years (the same 5-component budget as A1 and A2, so a gain cannot come from more features) |
| A4 | **Learned gate:** only at levels with at least 300 training units (see Levels); not at regional level |

## Imagery (new extraction; after the running TerraMind/Clay job ends)
The running job covers only the W3-4 sample fields, one 15 April–31 July composite, so it cannot serve a mid-July nowcast.
New: for each season 2018–2025 and each cutoff, composites from 15 April to the cutoff date (Sentinel-2 L2A with the same
cloud mask, Sentinel-1 RTC), on a fixed random sample of each season's CROME crop fields: 150 per crop per region per
season (seed 41). Same code, models, float32 and centre-token field embedding as the registered TerraMind/Clay run.
About 29,000 chips per cutoff (150 × 3 crops × 8 regions × 8 seasons). Model time alone is about 20 h per cutoff for Clay (2.5 s per chip); imagery compositing dominated the running job, so the total is not yet estimated and will be measured on a test block before registration. Heavy imagery stays on the Drive.

## Levels (where the yields come from)
1. **Regional (confirmatory):** Defra/Scottish official regional yields, as now: 64 region-years. Small: every extra
   feature risks noise, so A4 is not run here.
2. **10 km grid: checked and not usable here.** CYCleSS (Corcoran et al., *Scientific Data* 13, 491, 2026; data on
   Figshare, doi 10.6084/m9.figshare.27225807, released under CC0; article CC BY 4.0) holds precision yields from the UKCEH
   ASSIST project for **2015–2017 only** (201, 292 and 443 one-km arable squares; mostly winter wheat, then oilseed rape and
   spring barley; southern England), with each field located only to its 10 km grid square. None of its seasons falls in
   2018–2025, Sentinel-2 L2A is sparse before 2017, and a 10 km location cannot be matched to fields or chips. **Lead kept:**
   the paper directs researchers wanting the underlying data to the UKCEH authors, a possible route to field-level yields.
3. **Farm level (later):** Farm Business Survey microdata, once the Special Licence application is granted (no field link).
4. **Field level (later):** combine yield maps or YEN, only with a data agreement.

## Frame and rule (as Addendum D)
Leave-one-year-out over 2018–2025; R² of the yield anomaly out of sample; dry-spring-year mean absolute error beside.
**An arm is adopted** for a crop and cutoff if its R² is at least 0.02 above A0 on the same seasons and its dry-year MAE is
not higher. 2026 is not used to choose (it is already known); the 2027 harvest is the confirmatory nowcast.

## Readings (fixed in advance)
| | Reading | Rule |
|---|---|---|
| H1 | **An in-season AI model helps** | A1 or A2 adopted for a crop and cutoff |
| H2 | **Hand-off helps** | A3 adopted, and A3's R² ≥ A1's (the gain comes from routing, not just more features) |
| H3 | **Cloud is the mechanism** | A3's gain is larger in the three cloudiest seasons (by mean Sentinel-2 gap at cutoff) than in the rest (descriptive) |
| H4 | **Same answer at finer level** | the sign of H1–H2 holds at farm level (Farm Business Survey), once access is granted |
| H5 | **Stacking helps beyond the best single model** | A5 adopted, and A5's R² at least 0.02 above the better of A1 and A2 with dry-year MAE not higher than it (added 15 December 2026, before any real run) |

Expectation, not a rule: at regional level, with 64 units, gains under 0.02 are likely, as with AlphaEarth; finer levels
(farm, field) are where complementarity has a fair chance, and need data access first.

## Not allowed
Using imagery after the cutoff; changing the 0.40 threshold or the adopt rule; choosing seasons, crops or cutoffs after
seeing results; publishing per-field or per-cell yields.

## Record
| Date | Entry | Type |
|---|---|---|
| 2026-12-14 | Drafted with the gate confirmation; for review | Draft |
| 2026-12-14 | CYCleSS checked (paper and Figshare record, nothing downloaded): 2015–2017 only, 10 km locations, CC0 data; dropped as a level; UKCEH contact kept as a lead | Draft revision |
| 2026-12-14 | **Approved without edits and registered.** Order of work: after the running TerraMind/Clay job ends, time one test block, record the estimate, then extract and score. Levels in use now: regional only; farm level when the Farm Business Survey licence is granted | Registration |
| 2026-12-15 | **Preparation while the TerraMind/Clay run is paused (no imagery fetched; no arm scored on real embeddings).** (1) Draw the registered sample now: 150 crop fields per crop × region × season 2018–2025 (seed 41; fewer where fewer exist), crop and region as in the WP1 panel, lon/lat from the parcel centroids; only membership is used. (2) Extraction: the registered TerraMind/Clay script gains `--sample`, `--out`, `--seasons` and `--end` options (defaults unchanged, so the running W3-4 job is unaffected); one call per season and cutoff with windows 15 April–15 July and 15 April–31 August; Clay on all sample fields. (3) Scoring code for A0–A3 at regional level (A4 is not run at regional level), with A0 = the model in use per crop and cutoff (wheat: first run; winter barley: first run + Sentinel-1 at mid-July, first run at end of August; spring barley: addendum B at mid-July, E1 + E2 at end of August), on 2018–2025. (4) **Interpretation of A3 for approval before any real run:** a field is cloudy if Sentinel-2 had no clear observation in at least 40% of the half-months from 1 March to the cutoff; region Sentinel-2 features use only clear fields; TerraMind's 5 components (PCA fitted on training years) are the region median over the cloudy sample fields, 0 (the training mean) where a region-season has none. (5) Test on synthetic random embeddings only: checks that the code runs end to end and that A0 reproduces the registered first-run 2018–2025 values of Addendum D where they coincide; arm results on synthetic data are not reported | Preparation |
| 2026-12-15 | **Preparation done (no imagery; no arm scored on real embeddings).** Sample drawn ([wp1_f_sample.md](wp1_f_sample.md)): 28,800 field-seasons, 27,420 fields, 150 in every crop × region × season. Extraction options added to `w3_4_fm_extract.py` (defaults checked to reproduce the W3-4 seasons exactly). Scoring code [`src/wp1_f_score.py`](../src/wp1_f_score.py) run on synthetic embeddings: all arms finite; A0 equals Addendum D's first run 2018–2025 exactly where A0 is the first run (wheat 0.690 and 0.614, winter barley end of August 0.648). **Note:** on 2018–2025, the model in use for winter barley at mid-July (first run + Sentinel-1) scores R² 0.480 against the first run's 0.600; A0 stays the model in use as registered. **Size:** the sample's fields are scattered (3.6 per 10 km block), so each cutoff needs 7,938 block-season composites (15,876 for both), against 4,852 in the W3-4 run; at the W3-4 pace this is roughly 300–400 hours of laptop time, to be measured on a test block as registered. An exact-result saving is possible (fetch 15 April–31 August once per block-season and take both cutoffs' medians from it); this is for the project lead | Preparation result |
| 2026-12-15 | **Project lead's decision: download once per block-season (exact-result saving; no change to what is computed).** New script [`src/wp1_f_extract.py`](../src/wp1_f_extract.py) reuses the registered W3-4 search, signing, standardising and embedding code unchanged; per 10 km block and season it reads the 15 April–31 August scenes once and builds each cutoff's composite as the per-pixel median over the daily mosaics dated up to that cutoff (15 July, 31 August). Daily mosaics are grouped by solar day and do not depend on other days' scenes, so each composite equals one fetched for its own window. Tasks fall from 15,876 to 7,938 (dry run: 28,800 field-seasons, 7,938 block-seasons); the extraction runs in bounded batches, so finished chips are released at once (the W3-4 memory issue). **Check before the full run:** on the registered test block, the 15 July composite from the one-download script is compared pixel by pixel with a composite fetched for 15 April–15 July alone (the `--end 07-15` option of the W3-4 script); any difference stops the run. The W3-4 script options added earlier today are kept for this check | Project lead's decision |
| 2026-12-15 | **Project lead approved the A3 interpretation in item (4) of the preparation row, unchanged, before any real run.** A field is cloudy if Sentinel-2 had no clear observation in at least 40% of the half-months from 1 March to the cutoff; region Sentinel-2 features use only clear fields; TerraMind's 5 components (PCA fitted on training years) are the region median over the cloudy sample fields, 0 where a region-season has none. Implemented as in `src/wp1_f_score.py`; no code change | Interpretation approved |
| 2026-12-15 | **Stack arm A5 and reading H5 added by the project lead's decision, before any real run** (no TerraMind or Clay embedding of the Addendum F sample exists yet; extraction is paused). Why: to place the harvest task on the same ladder as option detection (indices, single model, stack, routing), where the stack added detection but failed calibration (W3-X STACK). A5 = A0 + both embeddings, columns standardised on training years, 5 principal components (same budget as A1/A2); adopt rule as for the other arms; H5 as in the readings table. Code: `loyo(..., standardise=True)` and the A5 line in `src/wp1_f_score.py`; A0–A3 unchanged. Synthetic check: all arms finite, A0 reproduces Addendum D first-run 2018–2025 R² where they coincide; synthetic arm values not read | Amendment (arm added) |
| 2026-12-19 | **Extraction start approved by the project lead for 21 December, with the THOR arm** (w3_4_thor_pass_protocol.md, Stage 1, start row of 19 December): `wp1_f_extract.py --thor-spool` in chunks of 100 tasks after the W3-4 TerraMind/Clay run completes; 7,938 block-season tasks; no arm is scored until the extraction and its checks are done and the lead approves scoring |
| 2026-12-21 | **Prithvi-EO-2.0 arm A6 and reading H6 added by the project lead's decision, before any arm is scored** ([amendment](wp1_addendum_f_prithvi_amendment_draft.md)). A6 = A0 + Prithvi, 5 principal components fitted on training years, aggregated as A1/A2; frames = 15 April–cutoff in four equal windows from the shared W2-7 HLS-like pass (one download per tile-season, cached; pixel check against separate fetches on the first 50 tiles). H6: A6 adopted by the registered rule. A0–A5, H1–H5 and all other rules unchanged; A6 not added to A5 or A3 | Amendment (arm added) |
| 2026-12-21 | **Deviation (order):** the automatic chain started `wp1_f_extract.py` at 07:22 when the TerraMind/Clay run ended, before the registered one-download check had been run. The check (`wp1_f_check.py`, season 2018) was started at 07:24 alongside the first 100-task chunk. Nothing is scored. If the check finds any difference, the extraction is stopped and every chip written before then is discarded | Deviation |
| 2026-12-21 | **One-download check PASSED** ([wp1_f_check.md](wp1_f_check.md)): block (54, 603), 2018, 13 fields; S2, S1, clear count, scene counts and S2 days identical between the one-download 15 July composite and a separate 15 April–15 July fetch. Chips written before the check are kept. Pace in the first 15 minutes beside the Galileo extraction: about 14 block-seasons (both cutoffs) per 15 min, about 140 h for all 7,938 if it holds | Check result |
| 2026-12-28 | **Scoring approved by the project lead once the extraction finishes and its check passes; no arm scored yet.** New `src/wp1_f_qc.py`, rule fixed now: for both cutoffs and both scored models, all 28,800 sample field-seasons present exactly once, every value finite, no constant vector; otherwise scoring does not start. It reads no yield. Scoring code `src/wp1_f_score.py` as registered (A0–A3, A5). The Prithvi arm A6 and the THOR arm are not part of this run and stay unscored | Approval, code |
| 2026-12-30 | **Extraction complete and check PASSED** ([wp1_f_qc.md](wp1_f_qc.md)): 7,938 of 7,938 block-seasons; all 28,800 sample field-seasons present once for TerraMind, Clay and THOR at both cutoffs; no non-finite or constant vector. Scoring then started automatically as approved on 28 December | Check result |
| 2026-12-30 | **Result (A0–A3, A5; [wp1_addendum_f.md](wp1_addendum_f.md)): adopted in 1 of 6 crop-cutoff cases.** Winter barley, mid-July: R² +0.48 → A1 +0.53, A2 +0.55, A5 +0.54, dry-year MAE 0.18 → 0.16 / 0.12 / 0.15. Every other case: no arm adopted, and every arm's R² is below A0's. **H1 yes by the registered rule (one case); H2 no; H5 no.** H3 (descriptive): in five of six cases the hand-off lowers accuracy in the cloudiest seasons (2021, 2023, 2024) as well; the exception is spring barley, end of August. The loss is smaller in the cloudiest seasons than in the rest in five of six cases, but there is no hand-off gain for cloud to explain. **Limits of the H1 case:** the rule uses point estimates, with no interval and no correction over 6 cases × 4 arms; A0 is weakest there (+0.48), and at the end of August A0 alone reaches +0.65 and no arm is adopted. **Descriptive check made after seeing the result, not a registered test:** 2019 alone supplies 97% (A1), 86% (A2) and 95% (A5) of the fall in squared error; without 2019 the fall is 0.6%, 3.4% and 1.1%. The case is therefore reported as adopted by the rule but not as established; the 2027 harvest is the registered confirmation. Naming note: the JSON field `cloudy_share_of_sample_fields` is the share of region-season cells with at least one cloudy sample field, not a share of fields; no arm uses it. THOR and Prithvi (A6) remain unscored | Result |
