# W3-K protocol: does the AI gain on an option exceed the AI gain on a control within the same comparison?

**Status: registered 20 December 2026 by public commit (approved by the project lead), before any statistic.** Only the feasibility counts in
"Known before this draft" were computed (identifiers, agreement codes, regions and which parcels have each feature
file; no feature value read, no model fitted). Exploratory.

## Why
Every AI product except the indices fails the ±0.02 calibration rule against never-treated land
([w3_x_delta_ai.md](w3_x_delta_ai.md), [w3_x_stack.md](w3_x_stack.md)), so under the registered rules no AI gain on
a real option counts. W3-C ([w3_c_control_signal.md](w3_c_control_signal.md)) showed the control signal is not a
pipeline artefact (D not supported), not crop except for Presto (B), and grows mainly after entry with a small
pre-existing trend (C not supported as registered).

The calibration rule compares scheme land with **never-treated** land. The option gains, however, are measured in
**comparison B**: option land against **management-only scheme land**, where the signal common to all land that
joins should already cancel. Calibration therefore asks a different question from the one ΔAI answers. The right
control for ΔAI is a control **inside comparison B**: land carrying an option invisible at the parcel point (buffer
strips) against the same management-only reference. If the AI products add as much on that control as on an option,
the option gain is the joining signal; if they add clearly more on the option, the excess is a candidate real gain.

**Correction this test also settles.** After W3-C, the option-family ΔAI under crop matching (herbal leys +0.07 to
+0.09) was compared informally with the AI excess on the controls (about +0.005 to +0.015) and read as "five to ten
times larger". That comparison is not valid: matching on crop 2025 removes most of what makes crop-change options
visible (herbal leys I\*(N) falls from +0.170 to +0.043, 62% of fields kept), so it changes the estimand; and the two
numbers use different references (management-only land vs never-treated land). On the registered unmatched
comparison B, the herbal-ley gain from AlphaEarth is +0.018, about twice the control excess, not five to ten times.

## Frame (fixed; as the registered ΔAI runs unless stated)
- **Panel, families, products, score:** as [w3_x_delta_ai.md](w3_x_delta_ai.md) and
  [w3_c_control_signal_protocol.md](w3_c_control_signal_protocol.md): cereal-land panel, no legacy CSS; six option
  families (`option_detection.FAMILIES`); products N, N + AlphaEarth, N + TESSERA, N + Presto, N + OE13, STACK,
  N + STACK; I\* = [AUC(pre + post) − AUC(pre)] − [AUC(pre + 2020) − AUC(pre)], pre = 2018–2019, post = 2025;
  HistGradientBoosting via `loro_pred` (settings unchanged), leave one region out.
- **Option samples:** the registered comparison-B samples (`w3_x_delta_ai.samples`, key `(family, 'B')`), unchanged.
  No crop matching.
- **Within-B control (new):** buffer-strip fields from the registered buffer-strips calibration sample that carry
  **no code of any of the six option families** ("clean" buffer strips), against management-only land drawn within
  region as `od.sample` (seed 2) from the management-only parcels with every registered feature. Clean is primary
  because a buffer-strip field that also carries, say, a cover-crop code would carry that option's signal into the
  control.
- **ΔAI(E) = I\*(N + E) − I\*(N)** for each addition E (AlphaEarth, TESSERA, Presto, OE13, STACK).
- **Excess K(family, E) = ΔAI(family, E) − ΔAI(control, E).**
- **Intervals:** 1,000 parcel bootstrap draws within held-out regions (seed 29) for each sample; K's draws are the
  difference of the two samples' draws. The option and control samples are different parcels but can share
  management-only reference fields, so the independent-draw interval is approximate; the overlap is reported. 10 km
  block intervals beside. Holm across the five additions within each family.

## Reading (fixed now)
- **Sanity:** I\*(N) on the within-B control within ±0.02 (buffer strips are not visible at the parcel point). If not,
  the control is unusable and W3-K is reported as uninformative.
- **Within-B control passes for E:** ΔAI(control, E) Holm interval includes zero. The calibration failure for E is
  then a scheme-vs-never-treated difference that comparison B already removes; stated per product.
- **AI gain beyond the control** for (family, E): K Holm interval above zero **and** K ≥ +0.01 (half the
  calibration bound, so that a tiny but precise excess does not count).
- **AI adds nothing beyond the control:** K interval includes zero.
- Gains are claimed only where the reading is "beyond the control"; the registered ΔAI readings are not replaced, and
  both are reported side by side.

## Secondary
- Control = all buffer-strip fields of the registered calibration sample (any code), against the same reference.
- 10 km block intervals.
- Point values of the crop-matched family ΔAI from W3-C beside, labelled as a different estimand.

## Data and compute
No downloads; all inputs on disk and registered. Six option samples plus one control sample, seven products each:
estimated 3–6 CPU hours. Run at `nice -n 10`; it can run beside the 21 December extractions or after them.
Output: `wp3_elms_effect/results/w3_k_gain_over_control.md` / `.json` (aggregates only).

## Known before this draft (feasibility counts, 20 December 2026)
- Buffer-strip fields (agreements starting 2021–2024): 47,105; clean (no option-family code): 31,809; none of them
  are in the management-only pool.
- Registered buffer-strips calibration sample: 15,000; clean: 10,113, all with every registered feature.
- Management-only parcels with every registered feature: 23,077. In every region the pool is larger than the clean
  control count (e.g. East of England 5,481 vs 3,057; North West 731 vs 115).
- Registered comparison-B option samples: herbal leys 7,935 + 7,935; cover crops 15,000 + 15,000; grassland options
  3,331 + 3,331 (others as registered).

## Record
| Date | Entry | Kind |
|---|---|---|
| 2026-12-20 | Draft written for the project lead; not registered; nothing run | Draft |
| 2026-12-20 | **Approved by the project lead and registered before any statistic**, unchanged from the draft. Run at `nice -n 10` beside the TerraMind/Clay extraction (`logs/w3k_run.sh`) | Registration |
| 2026-12-21 | **Result** (run 19:05–01:56): sanity passes (I\*(N) clean control −0.001); within-B control passes for all five additions. Gain beyond the control (parcel Holm interval > 0 and K ≥ +0.01) in 11 of 30 cells: herbal leys AlphaEarth +0.024, TESSERA +0.019, STACK +0.016; cover crops AlphaEarth +0.029, TESSERA +0.036, STACK +0.034; no-till TESSERA +0.016; in-field plots AlphaEarth +0.018, TESSERA +0.022, OE13 +0.016, STACK +0.026. Presto: none. Margins and corners, grassland options: none. Two of the 11 (herbal leys STACK, lower bound +0.00001; no-till TESSERA) cross zero on the secondary 10 km block interval; reported as fragile. See [w3_k_gain_over_control.md](w3_k_gain_over_control.md) | Result |
