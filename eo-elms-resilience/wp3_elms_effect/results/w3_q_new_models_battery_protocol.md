# W3-Q protocol: the control-signal battery for the new models (TerraMind, Clay, THOR, Galileo, task-trained)

**Status: registered 20 December 2026 by public commit (approved by the project lead), before any statistic.** Only the feasibility counts in
"Known before this draft" were computed (identifiers, agreement codes, sample membership and which parcels have each
feature file; no feature value read, no model fitted, no TerraMind, Clay, THOR, Galileo or task-trained embedding read).
Exploratory. Changes after registration go in the record at the end.

## Why
Since the new models were registered, two tests were added for the products we already had: W3-C (where the
control signal comes from: crop, entry timing, or the method) and W3-K (whether an option's AI gain exceeds the AI gain
on a control inside the same comparison). Without them, the new models would be read by a weaker standard than the old
ones. This amendment applies the same battery to every new model, with the same samples, settings and rules, and states
for each of the three policy questions what the registered runs already cover and what they cannot.

The new models differ from the old in one way that matters: TerraMind, Clay and THOR read image chips around the field
(320 m neighbourhood), while Presto and, as we run it, Galileo read one point. Spatial context was our untested
explanation for why AlphaEarth and TESSERA leak who joins a scheme and Presto does not. The battery tests that
explanation directly.

## What is already registered (unchanged by this amendment)
| Model | Registered in | Covers |
|---|---|---|
| TerraMind (TM) | W3-4 addendum 3 ([w3_4_esa_models_protocol.md](w3_4_esa_models_protocol.md)); run plan of 14 December | I\*, both controls against never-treated land (±0.02), invariance, paired tests against the other families; 3,000 positives per family |
| Clay v1.5 | same, secondary (reported, not tested) | same readings on the nested 1,000-positive subsample |
| TM, Clay | W3-Z2 Part C | router pool |
| TM, Clay, THOR | WP1 Addendum F; THOR pass ([w3_4_thor_pass_protocol.md](w3_4_thor_pass_protocol.md)) | in-season harvest nowcast, including the stack arm A5 |
| THOR | THOR pass, option-detection fetch | **not yet decided** (the project lead decides after the harvest results) |
| Galileo (GA), task-trained (SV) | W3-L ([w3_l_galileo_supervised_protocol.md](w3_l_galileo_supervised_protocol.md)) | ladder rows (I\*, controls, invariance), ΔAI for N + GA and N + SV, router, within-agreement (descriptive) |

## What this amendment adds
### Part 1 · ΔAI for the chip models (question 1, detection)
- **N + TM** on the TM sample and **N + Clay** on the Clay subsample, ΔAI(E) = I\*(N + E) − I\*(N), comparison B, with N
  re-scored on the same parcels (every TM/Clay sample parcel has every registered N feature, NDTI included). Features
  for E as registered (768-d TM, 1,024-d Clay field embeddings), no reduction.
- **THOR and N + THOR:** only if the THOR option-detection pass is run; then on its sample, identically.
- Bootstrap, Holm and reading as Addendum 5 section 3 (E adds if its Holm interval is above zero; not counted if E
  fails calibration). TM within the Holm family; Clay outside it (secondary, as registered).

### Part 2 · W3-K for every new model (question 1)
Design, measure and reading exactly as [w3_k_gain_over_control_protocol.md](w3_k_gain_over_control_protocol.md):
K(family, E) = ΔAI(family, E) − ΔAI(clean buffer strips, E), comparison B; "AI gain beyond the control" if K's Holm
interval is above zero and K ≥ +0.01; sanity rule on I\*(N) for the control.
- **GA, SV:** on the registered W3-K samples (the same 10,113 clean buffer strips and the registered comparison-B
  option samples), so they sit in the W3-K tables beside the old products.
- **TM:** inside the TM sample: its clean buffer-strip positives against management-only fields drawn within region
  from the TM sample's comparison-B references (`od.sample`, seed 2).
- **Clay:** the same inside the Clay subsample; reported, not read (secondary; 674 clean buffer strips).
- **THOR:** as TM, only if its detection pass is run.

### Part 3 · W3-C T1 and T3 for any new product that fails calibration (question 1)
Design and reading as [w3_c_control_signal_protocol.md](w3_c_control_signal_protocol.md), run only for products that
fail the ±0.02 rule in their registered run:
- **T1 (crop matching, explanation B)** and **T3 (fake labels, explanation D)** for GA and SV on the W3-C pools
  restricted to parcels with GA/SV features; for TM on its own sample (controls against its never-treated
  comparisons; T3 on those never-treated fields); Clay reported, not read.
- **T2 (entry timing) is out:** it needs a yearly record 2017–2025, and the new models are extracted only for the
  registered seasons (2018, 2019, 2020, 2025).
- The TM sample's never-treated pool is small (4,981 fields), so crop matching will keep fewer fields than in W3-C;
  the share kept is reported, and T1 for TM is read only if it keeps at least half of each control.

### Part 4 · Overall reading per new model (fixed now)
| Outcome | Reading |
|---|---|
| Passes calibration, and K beyond the control for some family | **AI helps detect that option** (first such result in the project) |
| Passes calibration, no K beyond the control | Calibrated but adds nothing beyond the indices |
| Fails calibration; T1 explains it (B supported) | Leaks crop choice, as Presto |
| Fails calibration; neither B nor D | Leaks who joins, as AlphaEarth and TESSERA |
| D supported | Product artefact for that model |

**Context test (descriptive, no rule):** the control failure of the chip models (TM, Clay, THOR) against the point
models (Presto, GA), on parcels common to both. If chip models leak more, spatial context is the likely mechanism.

## Questions 2 and 3: what the new models can and cannot answer
- **Question 2, productivity (harvest nowcast):** covered by Addendum F (TM, Clay, THOR in-season, mid-July and end of
  August). Galileo on inputs cut at the nowcast date would need its own entry (not proposed here).
- **Question 2, the effect of actions on harvest (matching on land description):** OlmoEarth already served as a
  matching covariate (E3b). Using the new models the same way needs pre-entry embeddings for the 60,000-field E3b
  subsample, which no current extraction produces. **Not proposed here**; a separate entry with its cost if wanted.
- **Question 3, drought legacy (W2-5 ladder):** needs a yearly record 2017–2025 for 381,400 parcels. TM, Clay and THOR
  are extracted for four seasons on samples only, so **not feasible** (as the THOR protocol already states). Galileo
  would need monthly inputs 2017–2025 for every parcel; **not proposed here**.

## Expectation stated now, not used in the rules
TM and Clay fail calibration like AlphaEarth (context); GA behaves like Presto; SV fails calibration (trained on the
labels, it learns who joins). No new model shows a K beyond the control.

## Data and compute
No downloads beyond the registered extractions. Runs only after each extraction finishes: GA and SV after the W3-L
extraction; TM and Clay after their extraction (expected 21 December); THOR only if its detection pass runs. Estimated
CPU time: Part 1 about 2 h; Part 2 about 3–5 h; Part 3 about 4–8 h, at `nice -n 10`.
Outputs: `wp3_elms_effect/results/w3_q_new_models_battery.md` / `.json` (aggregates only).

## Known before this draft (feasibility counts, 20 December 2026)
- TM sample: 48,000 rows, 37,995 parcels (3,000 positives per family; comparison B for the six families, A for the two
  controls); every parcel has every registered N feature (NDTI included).
- Inside the TM sample: 3,000 buffer-strip positives, 2,008 clean; 10,105 management-only comparison fields; 4,981
  never-treated fields.
- Clay subsample: 1,000 buffer-strip positives, 674 clean; 4,783 management-only comparison fields; 1,884 never-treated
  fields.
- GA/SV parcels (W3-L): 114,327.

## Record
| Date | Entry | Kind |
|---|---|---|
| 2026-12-20 | Draft written for the project lead; not registered; nothing run | Draft |
| 2026-12-20 | **Approved by the project lead and registered before any statistic**, unchanged from the draft. Each part runs once its model's extraction has finished; the run code is recorded here before it runs | Registration |
| 2026-12-21 | **Run code for TerraMind and Clay recorded before it runs** ([`src/w3_q_tm_clay.py`](../src/w3_q_tm_clay.py)); no TM or Clay statistic computed. Coverage (features only, no model fitted): all 37,995 TM-sample parcels and all 14,546 Clay-subsample parcels have embeddings for 2018, 2019, 2020 and 2025, none non-finite. Choices fixed now: (i) Part 0 reports the registered W3-4 addendum-3 readings (I\* per family, both controls against never-treated land) for E alone and for N + E; (ii) Part 1 "adds" = parcel Holm interval above zero and N + E passes calibration (Addendum 5 section 3; invariance is not available because the TM sample has only comparison B for the options); (iii) Part 3 runs for a model that fails calibration alone or as N + E, with T1 on crops 2020 × 2025 against the sample's never-treated fields, read only if at least half of each control is kept, and T3 as 20 random-half assignments within region on the same never-treated fields; (iv) the Clay run adds TM and N + TM re-scored on the Clay subsample beside Clay (reported, not read); (v) context test: TM vs Presto, alone and with N, on control-sample parcels that have Presto. Run at `nice -n 10` beside the Addendum F, THOR and Galileo extractions | Run code |
| 2026-12-23 | **Result, TerraMind and Clay** ([`w3_q_tm_clay.md`](w3_q_tm_clay.md); run 21 Dec 09:44 to 23 Dec 14:07, code as recorded). **TerraMind (primary): calibrated, adds nothing.** Part 0: N, TM and N+TM pass calibration (controls +0.004 to +0.018). Part 1: no option where N+TM adds; ΔAI significantly negative for cover crops (−0.040), no-till (−0.027) and herbal leys (−0.015), intervals spanning 0 for the other three. Part 2: clean-buffer-strip sanity passes (I*(N) −0.005; within-sample control ΔAI +0.024, parcel Holm interval −0.001 to +0.048; the 10 km block interval only just excludes 0, lower end +0.0001, noted); no option beyond the control, K significantly below 0 for five of six. Part 3 not run (calibrated). **Clay (secondary, not read, 1,000-positive subsample):** Clay and N+Clay calibrated; N+Clay adds for no option (point estimates positive only for cover crops +0.011 and in-field plots +0.021, intervals span 0); Part 2 uninformative (clean-control sanity I*(N) −0.047 fails on 674 fields). On this subsample N (−0.031) and TM (+0.021) fall just outside ±0.02; Part 3 for TM: crop-matched T1 keeps 72–75% and brings TM to −0.004 / −0.001; T3 fake labels within ±0.02 for N, TM, N+TM. **Context test (descriptive):** on management-only controls Presto +0.041, TM +0.007 (N+Presto +0.019, N+TM +0.013); on buffer strips both within ±0.01. **Deviation (presentation only):** the Part 0 tables were written with a missing "Comparison" header cell; header fixed in the code and the md after the run, no number changed. | Result |
| 2026-12-28 | **Run code for Galileo (GA) and the task-trained model (SV) recorded before it runs; start approved by the project lead** ([`src/w3_q_ga_sv.py`](../src/w3_q_ga_sv.py)). Coverage: every parcel of the W3-K, W3-C (T1, T3) and context samples has GA embeddings and monthly inputs for all four seasons. Choices fixed now: (i) Part 2 on the registered W3-K samples; predictions already computed on the same samples are reused (W3-K and W3-C caches for N and the old products, W3-L cache for GA/SV on the options), the run stops if I*(N) differs from the published W3-K or W3-C value by more than 1e-12; (ii) Holm within option over seven additions (the five of W3-K, GA, SV), GA and SV alone beside in the JSON; only GA and SV are read; (iii) Part 3 T1 and T3 for GA, SV, N+GA and N+SV, all of which failed calibration in W3-L; readings as W3-C; (iv) context test adds GA beside TM and Presto on the TM control sample. Code test on 600 rows with labels shuffled within region, 16 columns and 20 draws: runs end to end, no real statistic seen. Runs after the Addendum F extraction ends, because the laptop's memory cannot hold all three jobs | Run code |
| 2026-12-30 | **Result, Galileo and the task-trained model** ([`w3_q_ga_sv.md`](w3_q_ga_sv.md); run 30 Dec 11:25 to 19:15, code as recorded; the equality checks on I*(N) passed). **Part 2:** the clean-buffer-strip sanity rule passes (I*(N) −0.001; control ΔAI +0.001 and +0.003). **No option shows a gain beyond the control for either model.** Galileo: K between −0.009 and +0.009, all intervals include 0. Task-trained: K +0.017 (−0.001 to +0.036) cover crops, +0.015 (−0.002 to +0.034) herbal leys, +0.014 (−0.003 to +0.031) in-field plots; at or above the +0.01 margin but the Holm intervals include 0, so **not shown rather than ruled out**; the 10 km block intervals also include 0. Against the secondary control (all buffer strips) three intervals exclude 0 (task-trained cover crops and in-field plots, Galileo no-till); secondary, not read. **Part 3:** T1 does not support crop choice (B) for any of the four products; T3 is within ±0.02 for all (−0.004 to +0.000), so the method and the product are not biased on fake labels (D not supported). **Part 4 reading, both models: leaks who joins, as AlphaEarth and TESSERA.** **Context test (descriptive):** on the same 6,000 + 6,000 controls TerraMind alone scores +0.012 / +0.007, Presto −0.003 / +0.041, Galileo +0.008 / +0.017; the chip model does not leak more than the point models, so spatial context is not supported as the mechanism (one chip model only). **Against the expectation:** "no K beyond the control" held; "Galileo behaves like Presto" did not (its excess is not crop). W3-Q is complete except THOR, which has no detection pass | Result |
