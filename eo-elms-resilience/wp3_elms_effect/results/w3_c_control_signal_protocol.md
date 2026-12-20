# W3-C protocol: where does the negative-control signal of the AI products come from?

**Status: registered 19 December 2026 by public commit (approved by the project lead), before any statistic. Only
the feasibility counts in "Known before this draft" were computed (identifiers, entry years, crop-map codes and which
parcels have each feature file; no feature value read, no model fitted). Exploratory.** Changes after registration go
in the record at the end.

## Why
The AI products fail calibration: against never-treated land, the negative controls (buffer strips; management-only
options, which leave nothing visible from space) score above the ±0.02 rule, while the plain indices pass
([w3_x_delta_ai.md](w3_x_delta_ai.md): N +0.008 / +0.015; N + AlphaEarth +0.017 / +0.023; N + TESSERA +0.024 / +0.035;
N + Presto +0.011 / +0.020; STACK and N + STACK also fail, [w3_x_stack.md](w3_x_stack.md)). Because of this, no AI
gain on a real option counts under the registered rules. What the controls pick up has not been tested. Four
explanations predict different things:

| | Explanation | Prediction | Status |
|---|---|---|---|
| A | Farm-wide change when the farm joins | The control signal disappears within agreements | **Already tested (W3-N): it does not disappear** (management only, within agreement: AlphaEarth +0.071, TESSERA +0.084). A cannot be the whole story |
| B | Option targeting by crop: control options sit on fields whose crops differ from never-treated land, and embeddings encode crop type strongly | The signal disappears when the comparison is matched on crop | **T1** |
| C | Change timed to scheme entry | The control score steps up at the entry year, not before | **T2** |
| D | Artefact of the embedding products (year-to-year differences in how they are made, interacting with land cover) | Never-treated land given fake labels also shows a signal | **T3** |

W3-M has already shown that land that joins differs in trajectory before entry ([w3_m_sid.md](w3_m_sid.md)); T2
measures when that difference appears in calendar and entry time.

**What it decides:** whether the AI products see the option, the crop choices of the land that joins (B), changes
timed to entry (C) or the products themselves (D). If B or D holds, the finding is general: foundation-model
embeddings detect who joins a scheme, or product drift, not the intervention. That would be a confound for any EO
policy evaluation using embeddings. A pre-registered negative control is what exposes it (Paper 1).

## Frame (fixed; as the ΔAI calibration unless stated)
- **Panel, families, controls:** `option_detection.py` (`load`, `FAMILIES`): cereal-land panel, no legacy CSS;
  controls = buffer strips and management-only land of agreements starting 2021–2024; **never-treated land** =
  `parcel_group == 'no agreement'`. No agreement identifier and no name field is read (T1–T3 compare controls with
  never-treated land only).
- **Pools (T1, T3):** NDTI was extracted only for the addendum-5 sample parcels, so the never-treated pool for T1 and
  T3 and the management-only pool for the T1 family secondary are the parcels with every registered feature
  (never-treated 18,397; management only 23,077). Control fields are the registered calibration samples (15,000 each,
  all with every feature).
- **Products:** N (Sentinel-2 NDVI/NDRE/NDMI, 12 periods + NDTI + Sentinel-1, as addendum 5), N + AlphaEarth,
  N + TESSERA, N + Presto, N + OE13, STACK, N + STACK, as registered (same files, same features). T2 uses only products
  with a yearly record (below).
- **Score:** I\* = [AUC(pre + post) − AUC(pre)] − [AUC(pre + 2020) − AUC(pre)], pre = 2018–2019, post = 2025.
  HistGradientBoosting via `loro_pred` (settings unchanged), leave one region out (eight regions).
- **Calibration rule (unchanged):** within ±0.02.
- **Intervals:** 1,000 paired bootstrap draws of parcels within held-out regions (seed 29); 10 km blocks beside.
  Holm across products within each test and control.
- **Crop:** CROME `lucode` per parcel and year (`shared/data/parcels/crome/parcel_crop_{year}.parquet`).

## T1 — crop-matched comparison (explanation B)
- **Design:** for each control, the never-treated comparison is drawn **exactly matched on region × crop 2020 × crop
  2025** (primary). Per stratum, min(n control, n never-treated) fields without replacement (seed 2, as `sample`).
  Control fields in strata with no never-treated field are dropped; the share kept is reported. Control fields capped
  at 15,000 per control (seed 1, as `CAP`).
- **Secondary:** matching on region × crop 2019 × crop 2020 × crop 2025; and the six option families' I\* and ΔAI
  under the primary matching (how much of each AI gain survives).
- **Descriptive (no model):** crop composition in 2020 and 2025 of controls vs never-treated land (top crops, share
  changing crop).
- **Reading, per product that fails unmatched:**
  - **B supported:** both matched controls within ±0.02.
  - **B partial:** each matched control's I\* is at least 0.01 below its unmatched value, but at least one is outside ±0.02.
  - **B not supported:** otherwise.
  - **Sanity:** N must stay within ±0.02 under matching. If it does not, the matching itself is suspect and T1 is
    reported as uninformative.

## T2 — event study by entry year (explanation C)
- **Products:** AlphaEarth alone and N + AlphaEarth (yearly embeddings 2017–2025 on disk); N (Sentinel-2 indices
  yearly 2017–2025; Sentinel-1 and NDTI only where the registered years cover them, otherwise N = Sentinel-2 indices
  alone, stated in the report). TESSERA (2018–2020, 2025 only), Presto and OE13 are out of T2.
- **Design:** for each control, entry cohort c and year t ∈ 2019–2025, G(c, t) = AUC(base + t) − AUC(base), with
  base = 2017–2018 mean, control vs never-treated land (unmatched, as the calibration). Relative time k = t − c.
  G(k) = cohort-size-weighted mean over cohorts.
- **Measures:**
  - step J = mean G over k ≥ 0 minus mean G over k ∈ {−3, −2};
  - pre-trend slope over k ≤ −1;
  - calendar-time check: G(t) against t for each cohort separately. Under D, cohorts move together in calendar time;
    under C, each moves at its own entry year.
- **Controls as the registered calibration** (`w3_x_delta_ai.samples`): a field is in a control if it carries any
  code of that control. Cohorts: management only 2021: 6,481; 2022: 14,246; 2023: 17,568; 2024: 126,695; buffer
  strips 2021: 7,097; 2022: 16,362; 2023: 11,873; 2024: 11,773. Each cohort is sampled as `od.sample` (at most 15,000
  control fields, seed 1; never-treated fields drawn within region to the same number, seed 2). The applications
  precede the start, so k = −1 is reported separately and not counted in either J window.
- **Reading:**
  - **C supported:** J interval above zero and the pre-trend slope interval includes zero.
  - **Pre-existing trajectory (as W3-M):** the slope is above zero.
  - **Calendar drift:** cohorts' G(t) rise together (reported; tested formally in T3).

## T3 — fake labels on never-treated land (explanation D)
- **Design:** never-treated fields only. A random subset is labelled "pseudo-control" and compared with the rest under
  the identical I\* pipeline. 20 assignments (seeds 1–20).
  - **Primary:** a random half of the never-treated pool within each region is labelled pseudo-control (the pool,
    18,397 parcels, is too small to size it as the 15,000-field control sample).
  - **Secondary:** half the pool, drawn to reproduce each control's region × crop 2020 × crop 2025 composition
    (stratum counts capped at what the pool holds); one run per control.
  - **Interval:** draw b of the combined measure = mean over the 20 assignments of each assignment's draw b (parcel
    bootstrap, seed 29).
- **Measure:** pseudo-I\* per product: mean over the 20 assignments, interval from the spread of assignments combined
  with the parcel bootstrap of each.
- **Reading:**
  - **D supported for a product:** primary pseudo-I\* above +0.02 with interval above zero. The I\* construction
    itself is then biased for that product.
  - **Crop-linked drift:** only the secondary version exceeds +0.02.
  - **D not supported:** both within ±0.02.

## Overall reading (fixed now)
- B supported, D not: the embeddings pick up the crop choices of land that joins (selection on crop), not the option.
- C supported: entry-timed field change that is not the option.
- D supported: a product artefact. Embedding-based before/after designs need a never-treated pseudo-control.
- More than one can hold; each is reported per product. None supported: the source stays open, stated as such.

## Data and compute
No downloads; all inputs are on disk and already registered. Estimated a few CPU hours per test (T3 is the largest:
20 × 7 products). It can run before the 21 December extractions or beside them at lower priority (`nice`).
Outputs: `wp3_elms_effect/results/w3_c_control_signal.md` / `.json` (aggregates only).

## Known before this draft (feasibility counts, 19 December 2026)
- Never-treated 89,646; management-only 70,573; buffer strips 47,105 parcels (panel as `load`).
- Entry cohorts:
  - management only: 2023: 3,781; 2024: 66,792;
  - buffer strips: 2021: 7,097; 2022: 16,362; 2023: 11,873; 2024: 11,773.
- Crop records: 99.9% of controls have a crop code for 2020 and 2025.
- Pools with every registered feature (NDTI limits them): never-treated 18,397; management only 23,077. Exact
  region × crop 2020 × crop 2025 matching of the registered 15,000-field control samples within the never-treated
  pool keeps 85.9% (buffer strips) and 88.5% (management only); with 2019 added, 67.5% and 70.8%.
- (The management-only counts above, 70,573 and its cohorts, are for land carrying only management codes; the
  registered control is any field carrying a management code, 164,990, cohorts as in T2.)
- Exact region × crop 2020 × crop 2025 stratum present among never-treated land: 99.5% (both controls). With 2019
  added: 94.6% (management only), 94.3% (buffer strips).
- Share changing crop 2020 → 2025: never-treated 0.838, management only 0.833, buffer strips 0.842. The rate of crop
  change is the same; whether the crop *mix* differs is what T1 tests.
- Sentinel-2 parcel-year indices exist for 2017–2026; AlphaEarth parcel embeddings for 2017–2025; TESSERA for 2018–2020
  and 2025.

## Record
| Date | Entry | Kind |
|---|---|---|
| 2026-12-19 | Draft written for the project lead; not registered; nothing run | Draft |
| 2026-12-19 | **Approved by the project lead and registered before any statistic.** Before registration, three details were fixed from feasibility counts only (no feature value read): the pools are restricted to parcels with every registered feature (NDTI); T3 pseudo-controls are half of each region's pool; T2 controls follow the registered calibration definition (any code of the control), which gives entry cohorts 2021–2024 for both controls. Code: `src/w3_c_control_signal.py` (reuses the registered sampling, features, `loro_pred`, I\*, bootstrap and Holm functions unchanged). Run order T1, T2, T3, then the secondaries; at low priority beside the running extraction | Registration |
| 2026-12-20 | **Run complete** (main tests 01:58, secondaries 16:22; `logs/w3_c_control_signal.log`). No deviation from the registered design; the secondaries ran straight after the main tests as the run script was written, ahead of the 21 December extractions. Readings as registered: B supported for N + Presto only; C not supported for any product (step present, pre-trend slope just above zero: pre-existing trajectory); D not supported (primary and crop-mix pseudo-I\* all within ±0.02). Results: [w3_c_control_signal.md](w3_c_control_signal.md). Note for readers: the family secondary under crop matching changes the estimand (matching on crop 2025 removes crop-change options such as herbal leys, I\*(N) +0.170 → +0.043), so its ΔAI values are not comparable with the registered unmatched ΔAI; follow-up test drafted as W3-K | Result |
