# W3-N protocol: within-agreement detection (selection held fixed by design)

**Status: registered 15 December 2026 by public commit (approved by the project lead without edits), before any
feature value was read or any model fitted; only the feasibility counts in "Known before this draft" were computed.
Exploratory.** Changes after registration go in the record at the end.

## Why
Every detector so far fails calibration against never-treated land: negative controls and the 2020 placebo sit
0.11–0.29 above 0.5. W3-M showed that this cannot be repaired inside the representation:
- within-field change (SID-Δ), residualising on the pre-entry record (SID-R) and adversarial training (SID-A) all fail,
  on all four products ([w3_m_sid.md](w3_m_sid.md));
- so land that joins differs not only in level but in trajectory before entry.

Stacking makes it worse ([w3_x_stack.md](w3_x_stack.md)): STACK and N + STACK fail the ±0.02 rule.

**The idea:** remove selection by the comparison, not by the features. Within one agreement the farmer has already
joined, so farm-level selection (who joins, what farm, what trajectory) is the same on both sides. Option fields are
compared only with **other fields of the same agreement** that carry no option of a visible family. What remains is
field-level selection (which field the farmer picks), and the placebo year tests it.

**What it decides:** if the indices (N) are calibrated within agreements, the design works and AI's added value
(ΔAI) can be measured without selection; this is the first component of the proposed self-auditing design (Paper 1).
If even N fails, field choice itself is visible from space and the design is dropped.

## Frame (fixed; as the four-model comparison and W3-M unless stated)
- **Option families and codes:** as `option_detection.py` (`FAMILIES`): herbal leys, cover crops, no-till, in-field
  flower and bird-food plots, margins and corners, grassland options; negative controls buffer strips and management
  only.
- **Agreements:** Countryside Stewardship `CONTRACT_ID` joined by `PARCREF` (`cs_options.csv`); SFI `app_id`, each
  action point snapped to the nearest RPA parcel point within 50 m (as `build_parcel_schemes.py`). **Only agreement
  identifiers are read; no name field is read.** Identifiers are never published; outputs are aggregates.
- **Option fields (family f):** parcels of the panel carrying an area-based option of family f in an agreement starting
  2021–2024 (so 2025 is under the option and 2018–2020 are before it).
- **Comparison fields (same agreement):** parcels of the same agreement that carry no option of family f **and** no
  option of any visible family (all families except management only). For the management-only control, comparison
  fields carry no option of any family.
- **Agreements used:** those with at least one option field and one comparison field.
- **Years:** pre-entry record = mean of 2018–2019; placebo = 2020 (before every entry); post = 2025.
- **Evaluation:** leave one region out (eight regions), held-out scores pooled.
- **Sampling:** at most 15,000 option fields per family (as `CAP`), drawn by agreement (seed 20261215), all their
  agreement's comparison fields kept.

## Products
- **Primary, full sample: N** = Sentinel-2 indices (`s2_parcel_year.parquet`), available for every panel parcel.
- **Secondary, embedded subset:** fields with all of AlphaEarth, TESSERA, Presto and OlmoEarth v1.3 in the existing
  detection extracts (no new extraction). On this subset: N, each embedding alone, N + each embedding, STACK and
  N + STACK, all as registered in addendum 5.

## Detector and measures
- **Detector:** gradient-boosted trees as STD (settings unchanged), trained on option against same-agreement comparison
  fields in the training regions.
- **Within-agreement AUC (D_W):** over all (option, comparison) pairs **from the same agreement** in the held-out
  region, the share where the option field scores higher (ties count one half). Pairs from different agreements never
  enter, so farm-level differences cannot score.
- **Placebo D0_W:** the same detector with the 2020 record in the post role.
- **I\*_W:** [D_W(pre + post) − D_W(pre)] − [D_W(pre + 2020) − D_W(pre)], for comparison with I\*.
- **ΔAI_W (secondary):** D_W(N + embedding) − D_W(N), and STACK against the best single, on the embedded subset.
- **Intervals:** 1,000 resamples of **agreements** within held-out regions (seed 29); 10 km blocks reported beside.
  Holm across the six families for each test.

## Reading, fixed in advance (as W3-M, with within-agreement measures)
- **Detects (family):** D_W − 0.5 has a 95% interval lower end above 0.02.
- **Calibrated (product):** both negative controls have D_W within 0.5 ± 0.02, and every family's placebo D0_W is
  within 0.5 ± 0.02.
- **Label per product:**
  - **Design works:** calibrated, and at least 4 of the 5 families that I\* detects (herbal leys, no-till, cover crops,
    in-field plots, grassland options) are detected.
  - **Partial:** calibrated with fewer than 4 detected; or not calibrated but both controls' distance from 0.5 at most
    half of STD's against never-treated land (W3-M). The parts that hold are stated.
  - **Fails:** anything else.
- **ΔAI_W (secondary, only for products labelled "works" or "partial"):** AI adds within agreements if the Holm
  interval of ΔAI_W is above zero **and** N + embedding is itself calibrated. STACK adds if its interval against the
  best single embedding is above zero and it is calibrated.
- **Consequence:** "works" for N → the within-agreement comparison becomes the frame of Paper 1's detection task and
  of the router (test 2). "Fails" for N → reported as tried, and the design is revised before any further test.

## Expected and stated, not used in the rules
- Controls closer to 0.5 than against never-treated land, because farm-level selection cancels.
- Some field-level selection remains: flower plots and margins are often put on the poorest or most awkward fields,
  so the placebo may stay above 0.5 for those families.
- Embeddings, which describe what land is, may still separate the chosen field from the rest of the farm.

## Limits
- Field choice within the farm is not removed; the placebo detects it only where it shows before entry.
- SFI actions are located by points snapped within 50 m; whole-farm actions may sit on a parcel that is not where the
  action is applied. Countryside Stewardship links by parcel reference are exact.
- Spillover: practice on an option field may change neighbouring fields of the same farm, which biases D_W towards 0.5
  (conservative).
- The embedded subset is smaller and covers fewer agreements, so ΔAI_W intervals will be wide, especially for no-till
  and the management-only control.
- Labels are declared, not verified; parcels are sampled at a point. One programme, one country.

## Known before this draft (feasibility counts, labels and availability only)
Agreements with at least one option field and one comparison field (panel parcels; CS by parcel reference, SFI
snapped within 50 m); the right-hand columns restrict to fields in the existing embedding extracts:

| Family | agreements | option fields | comparison fields | agreements, embedded | option, embedded | comparison, embedded |
|---|---|---|---|---|---|---|
| Herbal leys | 11,860 | 93,122 | 171,294 | 1,581 | 4,117 | 6,328 |
| Cover crops | 5,630 | 35,119 | 102,606 | 2,585 | 12,071 | 13,844 |
| No-till | 823 | 8,818 | 9,421 | 262 | 2,529 | 1,195 |
| In-field flower and bird-food plots | 6,672 | 27,859 | 109,816 | 2,806 | 10,214 | 13,806 |
| Margins and corners | 10,558 | 59,822 | 143,509 | 3,071 | 10,717 | 14,086 |
| Grassland options | 29,453 | 207,918 | 332,702 | 897 | 1,595 | 4,203 |
| Buffer strips (control) | 6,652 | 49,768 | 72,569 | 1,313 | 5,815 | 4,208 |
| Management only (control) | 10,528 | 199,921 | 73,219 | 448 | 2,718 | 1,222 |

These counts are before the entry-year (2021–2024) filter and the cap. All earlier detection, I\*, ΔAI, W3-M and
STACK results are known (published).

## Record
| Date | Entry | Note |
|---|---|---|
| 2026-12-15 | Drafted after the W3-M and STACK failures, as test 1 of the proposed self-auditing design; feasibility counts computed (no feature read) | For approval |
| 2026-12-15 | **Approved without edits and registered.** Script `wp3_elms_effect/src/w3_n_within_agreement.py` is published before it is run | Registration |
| 2026-12-15 | **Run interrupted and restarted (no change to method).** The run started 18:43 was killed at about 19:40 when the working session ended, after the full-sample N results for all eight families and the embedded-subset results for herbal leys, cover crops and no-till had been cached. Restarted 19:42, detached; the cached families are reused unchanged and the rest computed with the same code and seeds, so the result is identical to an uninterrupted run. No result was read before the restart beyond the two progress lines already disclosed in the W3-R draft | Deviation (operational) |
| 2026-12-15 | **Result (run finished 21:17; read 22:10).** By the rules fixed in advance: **no product is calibrated** within agreements, so none *works* and no AI-added test passes. Labels: full-sample N *fails* (controls +0.037 buffer strips, +0.119 management only); on the embedded subset N, AlphaEarth and TESSERA are *partial* by the half-distance rule (controls about half as far from 0.5 as the between-farm STD), Presto, OE13, the N + embedding sets, STACK and N + STACK *fail*. The grassland placebo is far from 0.5 for every product (D0_W 0.61–0.69): fields that later took grassland options already differed from other fields of the same agreement in 2020, so **selection of fields within the farm** remains after farm-level selection is held fixed. Within-agreement N + embedding gains are positive in most families (N + STACK +0.028 to +0.078) but cannot be read as added detection because no set is calibrated; STACK does not beat the best single embedding in any family. Note: full-sample and embedded-subset N disagree on the management-only control (+0.119 vs +0.007; 905 vs 366 agreements); reported, not resolved. Decision point in the Paper 1 outline: *partial*, so both frames are reported and the router (W3-R) stays in the W3-Z frame as drafted | Result |
