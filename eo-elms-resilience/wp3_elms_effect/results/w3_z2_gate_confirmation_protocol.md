# W3-Z2: confirming the learned gate on fields it has never seen

**Status: registered 14 December 2026 by public commit (approved by the project lead without edits), before any fresh-field
input was extracted or any part run.**
Exploratory follow-up to W3-Z ([w3_z_agentic_geo_protocol.md](w3_z_agentic_geo_protocol.md), Step 3 result of 14 December).

## Why
In W3-Z Step 3 the registered rule hand-off added almost nothing, but the learned gate beside it passed calibration
(+0.016, +0.019) and added over N in cover crops (+0.028), herbal leys (+0.021) and in-field plots (+0.014). It was the
comparison arm, not the registered design; its margins were thin (management-only control +0.019 against 0.02; herbal-leys
invariance 0.029 against 0.03); and it routes almost every field to an embedding, differently by sample, choosing with
labels from the training regions. Two readings fit: the gate learned which model is competent where, or it learned a way
round the control check on these particular samples. This protocol separates them.

## What is frozen (no change allowed)
The gate exactly as run in [`src/w3_z_step3.py`](../src/w3_z_step3.py) at commit e169edc: pool N, TESSERA, OlmoEarth v1.3
(64-d); Step 1 signal definitions; isotonic calibration within training regions; multinomial logistic gate on the 15
signals, target smallest Brier score of the calibrated pre+post score; fallback order; abstention as chance. Frame of the
registered ΔAI run: periods (pre 2018–2019, 2020, post 2025), leave-one-region-out, HGB classifiers (200 iterations,
random_state 0), seed 29, 1,000 paired resamples within held-out regions, 10 km blocks beside. Reference: N calibrated the
same way.

## Part A (confirmatory): fresh fields
- **Fields:** only fields in no W3-4 sample (176,091 of 290,418 eligible). Drawn with the registered sampling procedure
  (cap 15,000 positives, region-matched comparisons) but new seeds: positives 101, comparisons 102.
- **Testable families:** those with at least 1,000 fresh positives. Of the three where the gate added: **cover crops (5,471)
  and in-field plots (1,508)**. **Herbal leys has none** (all 7,935 were used) and cannot be confirmed on fresh fields; see
  Part B. Controls: buffer strips (24,419 fresh) and management only (83,526); comparisons: 47,496 fresh management-only
  and 71,249 fresh never-treated fields.
- **Inputs needed first:** NDTI for the fresh sample fields (none extracted yet; the same Earth Engine script and settings
  as the registered extraction); Step 1 signals for them; out-of-fold predictions of N, TESSERA and OlmoEarth on the new
  samples. TESSERA and OlmoEarth embeddings already cover every fresh field.
- **Confirmed, per testable family,** if all hold: (1) the gate passes calibration on the fresh controls (both within
  ±0.02); (2) gate − N, Holm across the two families, interval above zero (parcels; 10 km blocks reported); (3) invariance
  |I\*(A) − I\*(B)| < 0.03. **Not confirmed** otherwise; a failure of (1) alone is read as the gate getting round the check.
- **Power, stated now:** in-field plots with 1,508 positives may be too small to confirm an effect of +0.014; a null there is
  reported as inconclusive, not as a refutation, if the interval contains +0.014.

## Part B (diagnostic, not confirmatory): is it competence?
On the original W3-Z samples, so herbal leys is included.
1. **Transferred gate:** fitted on the pooled other families (within training regions), applied to each family. If the gain
   is competence, a gate that never saw the family should keep most of it.
2. **Label-free gate:** the same logistic model, but the target is which model's calibrated score is most *confident*
   (furthest from 0.5) on training fields, no labels. Keeps the routing idea without learning from outcomes.
3. **Routing stability:** share of fields routed to the same model by the gate fitted on B and on A comparisons.

Reported beside Part A, not used to confirm or refute.

## Part C (exploratory): TerraMind and Clay in the pool
When their extraction ends (expected about 20 December), the gate is rerun on the registered TerraMind/Clay subsample with
the pool N, TESSERA, OlmoEarth, TerraMind (and Clay on its 1,000-positive subsample). These fields are not fresh, so this
part cannot confirm anything; it reports whether a wider pool changes the gate's routing or gain.

## Readings (fixed in advance)
| | Reading | Rule |
|---|---|---|
| C1 | **Gate confirmed** for a family | Part A conditions (1)–(3) hold |
| C2 | **Gate gets round the check** | Part A gain above zero but calibration fails on fresh controls |
| C3 | **Not reproduced** | Part A interval excludes the Step 3 estimate, or is at or below zero with calibration passing |
| C4 | **Competence, supporting** | transferred and label-free gates keep at least half the Step 3 gain (descriptive) |

Expectation, not a rule: cover crops confirms or narrowly fails; herbal leys stays unconfirmed for want of fresh fields.

## What the run may not do
Change anything frozen above; add a model without its own registered run; use fresh-field labels anywhere before Part A is
scored; publish per-parcel data. Per-parcel signals and predictions stay private.

## Record
| Date | Entry | Type |
|---|---|---|
| 2026-12-14 | Drafted after the W3-Z Step 3 result; for review | Draft |
| 2026-12-14 | **Approved without edits and registered.** Order of work: (1) draw the fresh samples (seeds 101, 102) and publish their counts; (2) NDTI extraction for the fresh sample fields, started only with the project lead's go-ahead (Earth Engine run); (3) Step 1 signals and out-of-fold predictions; (4) score Part A, then Part B; (5) Part C after the TerraMind/Clay run ends | Registration |
| 2026-12-14 | **Fresh samples drawn** ([w3_z2_sample.md](w3_z2_sample.md), [`src/w3_z2_sample.py`](../src/w3_z2_sample.py)): cover crops 5,471 and in-field plots 1,508 positives (B and A), controls 15,000 each; 55,158 unique fields, none in any W3-4 sample. **NDTI extraction started** (project lead's go-ahead): [`shared/src/gee_s2_ndti.py`](../../shared/src/gee_s2_ndti.py) with the registered recipe and years unchanged; one implementation change, an `--out` option, because the script treats an existing square-year file as done and the fresh fields share squares with the earlier extraction; fresh output goes to a separate folder | Run |
| 2026-12-14 | **NDTI extracted for the fresh fields**: 312 of 312 square-years, no failures (32 min). **Part A scoring started** with [`src/w3_z2_partA.py`](../src/w3_z2_partA.py): inputs rebuilt for the fresh samples with the registered definitions (Step 1 signals computed over the fresh fields; leave-one-region-out classifiers as registered), and the Step 3 gate and hand-off block copied without change. Readings C1–C3 and 'inconclusive' coded as registered; the Step 3 estimates they refer to are cover crops +0.0277 and in-field plots +0.0142 | Run |
| 2026-12-14 | **Part A result: not confirmed; both families inconclusive** ([w3_z2_partA.md](w3_z2_partA.md)). The gate passes calibration again on fresh controls (+0.015, +0.009). Gate − N: cover crops +0.011 (Holm interval −0.008 to +0.031; Step 3 +0.028), in-field plots −0.006 (−0.034 to +0.022; Step 3 +0.014); both intervals contain zero and the Step 3 estimate, so neither C1 nor C3 holds and both read 'inconclusive' as registered. Invariance passes (0.021, 0.009). The rule hand-off is again level with N (+0.001, −0.003). Fresh-field intervals are wider than Step 3's (cover crops ±0.020 against ±0.012), as the fresh samples are a third of the size. **Reading:** the gate's gain is not reproduced on fields it has never seen, but it is not ruled out either; the cover-crop point estimate is less than half of Step 3's. The gate again sends almost every control field to OlmoEarth (99% of buffer strips, 79% of management only), as in Step 3. Next by the protocol: Part B diagnostics on the original samples; Part C when TerraMind/Clay end | Result |
| 2026-12-14 | **Part B details fixed before running** ([`src/w3_z2_partB.py`](../src/w3_z2_partB.py); project lead: run Part B). (1) *Transferred gate:* the Step 3 gate model fitted, for each held-out region, on the pooled other families of the same comparison in the training regions (options B: the other five option families' B samples; options A: their A samples; controls: the six option families' A samples), applied to the family's held-out region. (2) *Label-free gate:* target = the model whose calibrated pre+post score is furthest from 0.5 on training fields (isotonic calibration still uses training labels, as for every arm). (3) *Stability:* share of each option family's positive fields given the same route by the Step 3 gate fitted on B and on A. Gain over N with 1,000 paired parcel resamples (seed 29), Holm across the six option families; calibration and invariance reported; C4 descriptive (at least half the Step 3 gate gain, where that gain is positive). Herbal leys included | Registration |
| 2026-12-14 | **Part B result (diagnostic)** ([w3_z2_partB.md](w3_z2_partB.md)). (1) The gain survives without the family's own labels: C4 holds for the transferred and label-free gates in herbal leys, cover crops and in-field plots (e.g. cover crops +0.016 and +0.029 against the gate's +0.028). (2) **But both variants fail calibration** (management-only control +0.029 transferred, +0.021 label-free; the gate's +0.019 passed by 0.001). (3) The label-free gate reproduces the gate's routing almost exactly (TESSERA for 95–98% of herbal-leys, cover-crop and no-till fields; OlmoEarth for 99–100% of margins and buffer strips), so the gate routes by which model's scores are confident in each sample, not by outcomes. (4) Routing of the same scheme fields changes with the comparison group: 44% (herbal leys) to 98% (margins) get the same route under B and A. **Reading, stated as such:** the gain is in substance TESSERA's signal, which fails calibration on its own (Step 0: +0.020, +0.034 on the controls); the gate passes only because, on the control samples, it routes almost every field to OlmoEarth instead, and a gate trained elsewhere does not. That is a choice of model per sample, not per-field competence. With Part A inconclusive, the gate's gain is **not established** and is not used as a finding. Part C (TerraMind, Clay) remains exploratory | Result |
