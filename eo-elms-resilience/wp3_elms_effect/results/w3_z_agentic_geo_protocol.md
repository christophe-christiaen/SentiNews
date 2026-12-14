# W3-Z: agentic geo — EO models that hand fields to each other

**Status: registered 14 December 2026 by public commit (project lead's approval of the second draft), before Step 0 ran.**
Steps 1–3 run only if Step 0 says go, and the hand-off design (Step 2) is registered separately before it is scored.
Exploratory. Changes after registration go in the record at the end.

## Why
Every product so far detects the same five option families and falls into the same selection trap, and the
complementarity test (Addendum 5, result of 14 December) showed that pooling the embeddings' features fails calibration
by more than any single one. Pooling asks every model to speak about every field. A **hand-off** asks something
different: each model answers only for the fields where it is competent, and passes the rest on. That can only help where
models fail on *different* fields, and the programme has seen such cases:

| Failure | Who could pick it up |
|---|---|
| Few clear Sentinel-2 views (cloud) | radar-based models (TerraMind with Sentinel-1, Presto) |
| Winter actions (cover crops) | winter Presto, the only winter view to pass both checks |
| Edge options (margins, corners) | Clay on field-edge chips, LiDAR (later registrations) |
| An unprecedented season | nobody: flag and abstain |
| Selection into schemes | nobody: shared by every model, so hand-off cannot fix it |

**Question:** can EO models, handing fields to each other by rules fixed in advance, give calibrated detection on more
fields, or better detection, than the best single product?

## Step 0. Is there anything to hand off? (diagnostic, run first)
From the cached out-of-fold predictions of the registered runs (N = Sentinel-2 + NDTI + Sentinel-1, AlphaEarth, TESSERA,
Presto, OlmoEarth v1.3; TerraMind and Clay added when their run ends), per family in comparison B and for the two
controls against never-treated land:
- **Agreement:** Spearman correlation of the models' post-entry scores, field by field.
- **Shared misses:** among positives, the overlap (Jaccard) of each pair's bottom-quartile fields.
- **Headroom (upper bound, not a result):** I\* if each field took the score of whichever model ranked it best. This
  uses labels, so it is only a ceiling on what any hand-off could gain.

**Go/stop, fixed now:** Steps 1–3 are run only if, in at least two option families, the headroom over N is at least
0.02 **and** the median pairwise Jaccard of misses is below 0.5. Otherwise the reading is "the models miss the same
fields: little to hand off", and the study stops there.

## Step 1. Competence signals (no labels)
For each field, model and period, signals computed from inputs only:
- **Data:** clear Sentinel-2 observations and the share of unfilled pixels in the season (from the composites and the
  TerraMind/Clay run's quality files); Sentinel-1 availability.
- **Season fit:** whether the family's action happens outside the model's season window (e.g. winter cover for a
  summer composite).
- **Out of range:** distance of the field's features from the training fields (as WP1's addendum E flag), per model.
- **Geometry:** field width against the model's neighbourhood (point, 160 m, 320 m), for edge options.

## Step 2. The hand-off design
- **Drafted by a language model at design time only.** Given the registry of results files, the competence signals'
  definitions and this protocol (no field-level labels or scores), `claude-opus-5-5` (temperature 0, full precision,
  prompts and outputs logged) proposes, per family, an ordered hand-off: which model answers first, the competence
  threshold at which it passes a field on, who is next, and when to abstain.
- **The project lead reviews and edits it.** The draft, the edits and the final rules are published with the
  registration, before any hand-off is scored. At run time no language model is involved: the rules are plain code.
- **Comparison, a learned gate:** a logistic model on the competence signals, fitted within training regions only,
  choosing which model's score to use for each field. It is held to the same checks, because a gate can learn selection.
- **One scale:** each model's out-of-fold scores are calibrated to probabilities (isotonic, within training regions)
  before scores from different models are mixed. The routing of a field is fixed across the pre, 2020 and post periods,
  so I\* compares like with like.

## Step 3. Evaluation (frame of the registered ΔAI run)
Families, comparisons, seasons, leave-one-region-out, seed 29, 1,000 paired resamples within held-out regions, 10 km
blocks beside, Holm across the six families.
- **Coverage:** share of sample fields with an answer (not abstained).
- **I\*** on answered fields, and on all fields with abstentions counted as chance.
- **Calibration** (both controls within ±0.02) and **invariance** (|I\*(A) − I\*(B)| < 0.03) for the hand-off and
  for the gate.

## Readings (fixed in advance)
| | Reading | Rule |
|---|---|---|
| R1 | **Hand-off adds** for a family | I\*(hand-off) − I\*(N) Holm interval above zero, on all fields, and the hand-off passes calibration and invariance |
| R2 | **Hand-off extends coverage** | coverage higher than N's, I\* on answered fields not lower than N's by more than 0.01, and calibration passes |
| R3 | **Design beats learning** | R1 or R2 holds for the rule hand-off and not for the gate (reported both ways) |
| R4 | **Beats pooling** | reported against STACK, which already fails calibration |

N, not AlphaEarth, is the reference: it is the best product that passes calibration. Expectation stated now, not a rule:
hand-off extends coverage (cloudy fields, winter cover) more often than it raises I\*, and cannot fix selection.

## What the system may not do
- Change a registered threshold, seed, family or comparison; add a model that has not had its own registered run.
- Use labels or outcomes anywhere in Steps 1–2 (Step 0's headroom is labelled as a ceiling, not a result).
- Output per-parcel data, CUSTNAME, or ADAS beyond aggregates; reach the network beyond registered data sources.

## Later, optional: answering policy questions from the record
The first draft's question-answering agent (a language model routes a policy question to a registered analysis, applies
its checks, and abstains when none fits) can sit on top of this, with its own test set written by the project lead. It
is not part of this registration.

## Record
| Date | Entry | Type |
|---|---|---|
| 2026-12-14 | First draft (question-answering router) written for review | Draft |
| 2026-12-14 | Rewritten around model hand-offs at the project lead's request, after the complementarity test result; router moved to "later" | Draft |
| 2026-12-14 | **Approved by the project lead and registered; Step 0 clarified before it ran** ([`src/w3_z_step0.py`](../src/w3_z_step0.py)). (1) *Models and data:* N (dai_cache_ndti), AlphaEarth, TESSERA, Presto each alone (b9_cache, the block-bootstrap run), OlmoEarth v1.3 64-d (oe13_cache); cached out-of-fold predictions on the registered samples, rows aligned (AlphaEarth identical in all caches); fields missing in any model dropped. (2) *Scale:* percentile ranks within each model and feature set. (3) *Ceiling, made concrete:* one model per field, the same for the pre, pre+post and pre+2020 sets, chosen with labels (highest pre+post rank for positives, lowest for comparisons). (4) **Change from the draft, stated before running:** choosing with labels inflates I\* even where nothing can be detected, so the go rule uses *excess* headroom: headroom over N minus the mean headroom on the two negative controls. Go if excess headroom ≥ 0.02 in at least two option families and the median pairwise Jaccard of bottom-quarter misses among positives (option families) is below 0.5. Spearman correlations of pre+post ranks reported beside. Descriptive, no intervals. TerraMind and Clay join a repeat of Step 0 when their run ends | Approval; Step 0 registration |
| 2026-12-14 | **Step 0 result: GO by the fixed rule** ([w3_z_step0.md](w3_z_step0.md)). Excess headroom over the controls' null (+0.136) is ≥ 0.02 in 3 of 6 option families (cover crops +0.089, in-field plots +0.094, margins and corners +0.090) and the median pairwise Jaccard of misses is 0.36 (< 0.5): the models miss largely *different* fields (pairwise 0.34–0.39; Spearman of ranks 0.60–0.68). Herbal leys, no-till and grassland options show no excess (models agree more there, Spearman 0.67–0.81). **Caveat found after the result, reported and not used to change the rule:** the excess is largest where the models agree least (median Spearman 0.42–0.59), and margins and corners, which no product detects (best single I\* +0.009), shows +0.090; the ceiling's inflation grows with disagreement, and the controls (Spearman 0.60–0.64) understate it for low-agreement families. So Step 0 shows room in principle, not that a hand-off without labels will find it; Step 3's label-free test decides. Next: Step 1 signals and the Step 2 design, registered before any scoring | Result |
| 2026-12-14 | **Step 1 registered before it ran** ([`src/w3_z_step1.py`](../src/w3_z_step1.py); project lead: go ahead; design 3 confirmed: language-model draft at design time, reviewed and registered, plain rules at run time, learned gate beside). Signals for the union of the registered W3-4 sample fields, per period (pre 2018–2019, 2020, post 2025), inputs only: clear Sentinel-2 observations over the 12 March–August half-months and the share of half-months with none; Sentinel-1 scenes over the 22 farm-season half-months and the share with none; per model, a leave-one-region-out out-of-range percentile (Mahalanobis distance on the first 10 principal components of the model's features, against fields of the other regions; flagged above the 99th percentile); season fit declared per model. **Geometry is deferred:** the project holds no RPA field outlines or areas, and every model in the current pool is point-based, so it carries no information until TerraMind/Clay chips (and field-edge chips) join. Outputs: per-field signals kept private; distributions published | Registration |
| 2026-12-14 | **Step 1 result** ([w3_z_step1.md](w3_z_step1.md); per-field signals kept private). 114,327 fields. Sentinel-2: median clear observations March–August 19 (pre), 26 (2020), 33 (post); no field below 5; share of half-months with none 22.7%, 16.3%, 11.1%, so cloud gaps are the main data signal and shrink over time. Sentinel-1: every field has scenes in every half-month (the count totals observations across overlapping orbits; post is lower after Sentinel-1B's loss), so **Sentinel-1 gaps carry no information and are dropped from the design**. Out of range: about 1% per embedding model (as built), 0.1–0.6% for N; the models' out-of-range percentiles correlate only 0.10–0.51, so they are unsure about different fields, consistent with Step 0 | Result |
| 2026-12-14 | **Step 2 design accepted without edits and registered; Step 3 implementation fixed before scoring** ([w3_z_step2_design_draft.md](w3_z_step2_design_draft.md), [`src/w3_z_step3.py`](../src/w3_z_step3.py)). Details the protocol left open, fixed now: (1) *Predictions:* cached out-of-fold scores (N: dai_cache_ndti; TESSERA alone: b9_cache for the registered comparisons; OlmoEarth v1.3 64-d: oe13_cache). TESSERA alone was never run on comparison A for the option families, which invariance needs: it is fitted now with the identical leave-one-region-out classifier (HGB, 200 iterations, random_state 0) and cached in logs/w3z_cache. (2) *Calibration:* isotonic per model and feature set, fitted on the other regions' out-of-fold scores, applied to the held-out region. (3) *Missing scores:* a model with no score for a field in any feature set counts as not competent there (the field passes on), so N's missing fields can be answered by a fallback. (4) *Abstention as chance:* an abstained field takes the training regions' share of positives as its score, identical across feature sets. (5) *Reference:* N with the same isotonic calibration and the same treatment of missing fields, so the difference isolates routing; raw N reported beside. (6) *Learned gate:* multinomial logistic regression (standardised; s2_gap and s2_clear per period, out-of-range percentile of N, TESSERA and OlmoEarth per period; missing filled with training medians), fitted within training regions to predict which of the three has the smallest Brier score of its calibrated pre+post score; a predicted model without a score falls back in the order N, TESSERA, OlmoEarth. (7) *Inference:* 1,000 paired resamples within held-out regions, seed 29, parcels (10 km blocks beside); Holm across the six option families for R1, separately for the hand-off and the gate. Readings R1–R4 as registered; R4 compares against STACK from the registered complementarity run | Registration |
| 2026-12-14 | **Implementation bug in Step 3, found before reporting; fixed to match the registered design** ([w3_z_step3_run1_bug.md](w3_z_step3_run1_bug.md) kept). The first run handed about 96% of fields from N to TESSERA, against the design's expected 15%. Cause: Step 1 computes N's out-of-range percentile only where N's feature set is complete, so it is missing for 54% (pre), 94% (2020) and 88% (post) of fields (Step 1's report gave shares of fields beyond the 99th percentile but did not show this); the Step 3 code counted a missing percentile as out of range, which neither the design nor the registered record says, and the design's expected split (84.6% to N) was computed with missing as no trigger. Fix: a missing percentile is no trigger; the registered missing-score rule is unchanged. The learned gate does not use this rule and is unchanged. Limitation recorded: N's out-of-range trigger therefore acts only on fields with a complete N feature set; the cloud-gap trigger acts on all. Rerun result follows | Deviation |
| 2026-12-14 | **Step 3 result** ([w3_z_step3.md](w3_z_step3.md), after the fix above). Routing as designed: N 81–86%, TESSERA 13–17%, OlmoEarth 0.5–1.2%, abstain ≤ 0.05%. Coverage equals N's (N already scores every field), so **R2 cannot hold anywhere**. **Rule hand-off:** passes calibration (+0.010, +0.019) and invariance everywhere; **R1 holds for herbal leys only**, narrowly: +0.006 over N, Holm interval +0.0004 to +0.010 (p 0.048), and the 10 km block interval touches zero (−0.000 to +0.012); elsewhere +0.003 or less, nothing shown. **Learned gate:** passes calibration (+0.016, +0.019) and **R1 holds for cover crops (+0.028, +0.016 to +0.040), herbal leys (+0.021, +0.010 to +0.032; invariance 0.029 against 0.03) and in-field plots (+0.014, +0.004 to +0.025)**; block intervals agree. **R3 (design beats learning): no family.** R4: STACK, which fails calibration, has I\* close to the gate's in the same families. **Reading, stated as such:** this is the first product including AI embeddings to pass calibration and add over N, but the gate is the comparison arm, not the registered design, and its margins are thin (management-only control +0.019 against 0.02; herbal-leys invariance 0.029 against 0.03). It routes nearly every field to an embedding, and differently by family (to OlmoEarth on the controls and margins, to TESSERA on the options), choosing per sample with labels from the training regions; whether that is competence or a learned way round the control check is not settled here. It needs confirmation in its own registered run (for example with TerraMind and Clay in the pool, or a fresh sample) before it is used as a finding | Result |
