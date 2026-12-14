# W3-Z agentic geo, Step 2: hand-off design — DRAFT for the project lead's review

**Status: accepted as drafted by the project lead, 14 December 2026, with all four decisions as in the draft (threshold
0.40; TESSERA then OlmoEarth; common rule for cover crops; margins and corners kept in). Registered by public commit
before Step 3 scored it.** Drafted in session by Claude (claude-opus-5-5), as agreed with the project lead in place of a
logged API call; no edits.

## Design record: what the draft was written from
- Protocol: [w3_z_agentic_geo_protocol.md](w3_z_agentic_geo_protocol.md), including its record to date.
- Published results (aggregates only): [w3_z_step0.md](w3_z_step0.md), [w3_z_step1.md](w3_z_step1.md),
  [w3_x_delta_ai.md](w3_x_delta_ai.md), [w3_x_stack.md](w3_x_stack.md).
- Trigger sizes: shares of sample fields that each candidate trigger would hand off, computed from Step 1 input signals
  only (table below). No field-level label, score or outcome was read in drafting.
- **Caution, stated up front:** the choice of fallback model draws on published per-family results computed on the same
  samples that Step 3 will score. That is in-sample information at family level. The controls and the learned-gate
  comparison guard against it; an alternative chosen on mechanism alone is given for the lead to pick instead (decision 2).

## Principles
1. **The calibrated product answers first.** N (Sentinel-2 + NDTI + Sentinel-1) is the only product that passes
   calibration on both controls (+0.008, +0.015). Every embedding added to N fails it. So N keeps every field it is
   competent on, and embeddings answer only where N is not.
2. **Hand off on input weakness, never on the score.** A field moves on because its inputs are thin or unusual for a
   model, not because that model's score is low or uncertain (that would route on the outcome).
3. **One route per field across periods.** A trigger in any of the three periods (pre 2018–2019, 2020, post 2025)
   routes the field for all three, so I\* compares like with like.
4. **Short chains.** Three models at most. Every extra model is another fork in the analysis.
5. **Same rule for every family** unless a mechanism says otherwise (decision 3).

## The draft rule (all six families and both controls)

| Step | Model | Answers the field unless… | Then |
|---|---|---|---|
| 1 | **N** | Sentinel-2 has no clear view in ≥ 40% of March–August half-months (s2_gap ≥ 0.40) in any period, **or** the field is out of range for N (ood_pct > 0.99) in any period | pass to 2 |
| 2 | **TESSERA** (Sentinel-1 and -2 time series, whole year) | the field is out of range for TESSERA in any period | pass to 3 |
| 3 | **OlmoEarth v1.3** (Sentinel-1, -2 and Landsat, twelve monthly mosaics) | the field is out of range for OlmoEarth in any period | **abstain** |

Scores from different models are put on one scale by isotonic calibration, fitted within training regions (as registered).

### Expected routing (inputs only, all 114,327 sample fields)

| Route | Share of fields |
|---|---|
| N answers | 84.6% |
| Handed to TESSERA | 14.7% |
| Handed to OlmoEarth | 0.7% |
| Abstain | 0.01% |

Trigger sizes considered (any period): s2_gap ≥ 0.33: 27.2%; ≥ 0.40: 14.4%; ≥ 0.50: 5.6%. Fewer than 10 clear
observations: 10.3%. N out of range: 0.9%. The 0.40 cut hands off about one field in seven: enough for the hand-off to
matter, few enough that N's calibration should carry the whole.

## Why these choices
- **Cloud gaps are the only data signal with spread.** Sentinel-1 reaches every field in every half-month, so it is not a
  trigger. Sentinel-2 gaps are common before entry (median 21% of half-months) and rarer after (8%).
- **TESSERA second:** it reads Sentinel-1 through the year, so it still sees a cloudy field. It is also the strongest
  single model in five of six families in Step 0 and adds most to N in ΔAI. That second reason is the in-sample one.
- **OlmoEarth third:** its out-of-range percentiles correlate only 0.23 with TESSERA's, so it is least likely to be lost
  on the same fields, and it adds Landsat.
- **AlphaEarth and Presto left out:** AlphaEarth's out-of-range pattern overlaps OlmoEarth's (0.51), and Presto added
  nothing in any family. Shorter chain, fewer forks.

## Comparison: the learned gate (as registered)
Logistic regression on the same signals (s2_gap and s2_clear per period, ood_pct per model per period), fitted within
training regions only, predicting which of N, TESSERA and OlmoEarth gave the best-calibrated score on training fields;
applied to the held-out region. Same checks as the hand-off. Draft detail: "best-calibrated" = smallest Brier score of
the isotonic-calibrated pre+post score.

## Decisions for the project lead
1. **Threshold:** s2_gap ≥ 0.40 (14.7% handed off). Alternatives: 0.33 (27%) or 0.50 (6%).
2. **Fallback order:** TESSERA → OlmoEarth (draft; partly in-sample), or on mechanism only, OlmoEarth → TESSERA
   (broadest inputs first).
3. **Cover crops:** the crop grows in autumn and winter, and N's Sentinel-2 sees March–August only. Mechanism argues
   for a season trigger: all cover-crop fields go to a whole-year model first. But that routes the whole family away from
   the one calibrated product, so I\* would be mostly the embedding's, which failed calibration added to N. The draft keeps
   the common rule. Your call.
4. **Margins and corners:** no product detects them (best single +0.009), and Step 0 warned its headroom is inflated.
   The draft keeps the family in, with the reading expected to be null. Alternative: report it as descriptive only.

## What the readings will mean (fixed already)
R1: the hand-off adds over N where its I\* beats N's with calibration and invariance passing. R2: coverage, with a 0.01
tolerance. A hand-off that passes calibration where pooling failed would be the main result; one that fails it like
pooling did means the embedding share brings the selection problem with it, however small.
