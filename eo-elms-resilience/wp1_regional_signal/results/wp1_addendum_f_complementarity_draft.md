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
