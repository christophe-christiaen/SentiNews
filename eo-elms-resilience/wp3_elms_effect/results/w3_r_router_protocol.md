# W3-R protocol: a self-auditing router (test 2 of the proposed design)

**Status: APPROVED and REGISTERED 16 December 2026, before any router statistic is computed. Exploratory.** Changes
after registration go in the record at the end.

## Why
W3-Z built two routers over the same tools: a rule hand-off on input weakness (no gain over N) and a learned gate
(gain in three families on the original samples, not confirmed on fresh fields; Part B: the gain survives without the
family's own labels, but the gate's pass is a per-sample model choice). Both share one weakness: **neither checks
whether a tool is trustworthy where it is used.** Every embedding fails the negative-control rule overall, yet the
routers send fields to them.

The proposed design (Paper 1) makes the router **audit its tools before using them**:
- a tool may answer a field only where it passes the negative-control check **in that place**;
- the check uses only declared control options (buffer strips, management-only actions) against never-treated land,
  which a paying agency knows in any area; it never uses the labels of the family being verified;
- where no trustworthy tool can see the field, the router **abstains** and says so.

**What it decides:** whether auditing turns the gate's unconfirmed gain into a calibrated, confirmed one, or shows that
in this frame the honest router is "N, or abstain".

## Frame (fixed; W3-Z Step 3 unless stated)
- **Samples, families, comparisons:** the W3-Z samples (`dai.samples()`), six option families against comparison B,
  the two negative controls against comparison A. Fresh W3-Z2 samples (seeds 101, 102: cover crops, in-field plots,
  both controls) for confirmation.
- **Tools and scores:** N (Sentinel-2 + NDTI + Sentinel-1), TESSERA, OlmoEarth v1.3; the cached leave-one-region-out
  scores of Step 3 and Part A (pre, pre + post, pre + 2020), isotonic-calibrated within training regions exactly as in
  Step 3. **No model is refitted.**
- **Eligibility (inputs only), as Step 3:** N is ineligible for a field if Sentinel-2 has no clear view in ≥ 40% of
  March–August half-months in any period or the field is out of range for N; TESSERA and OlmoEarth are ineligible if
  the field is out of range for them; any tool is ineligible where its score is missing.
- **Measure:** I\* on the composed scores; an abstained field gets the training-region base rate (chance), as in Step 3.
  Answered-field I\* and coverage beside.

## The audit
- **Audit unit:** region (eight). Smaller units leave too few control fields.
- **Audit set and check set:** the control fields of each region are split once into two halves by 10 km block
  (seed 31). The **audit half** decides admission; the **check half** is kept for the router's own calibration test,
  so the router is never judged on the fields that admitted its tools.
- **Audit statistic:** for tool t in region r, I\*_t,r of each control (buffer strips, management only) against never-
  treated land on the audit half, from the tool's calibrated out-of-fold scores.
- **Admission:** t is admitted in r if both |I\*_t,r| ≤ τ, with **τ = 0.02** (the programme's calibration tolerance).
- **Routing:** each field goes to the first tool in the order **N → TESSERA → OlmoEarth** that is eligible for it and
  admitted in its region; if none, abstain. Same rule for every family; one route per field across the three periods.

## What is compared (original samples, comparison B)
- **N** alone (reference), the Step 3 **hand-off** and **gate** (known, beside), and the **router**.
- Router − N in I\*, paired bootstrap as Step 3 (parcels, and 10 km blocks beside), Holm across six families.

## Reading, fixed in advance
- **Router calibrated:** both controls' router I\* on the **check half** within ±0.02 (comparison A).
- **R-adds (original samples):** router calibrated, Holm interval of router − N above zero in the family, and
  invariance |I\*(A) − I\*(B)| < 0.03 for the router.
- **R-confirmed (fresh samples):** admission decisions from the original samples' audit half, applied unchanged to the
  fresh fields; router calibrated on the fresh controls; Holm interval of router − N above zero (Holm across the two
  fresh families). Confirmation is read only for families that are R-adds on the original samples.
- **Router reduces to N:** if every region admits N and no other tool (or the other tools answer < 1% of fields), the
  result is reported as "the audited router is N"; no gain is claimed.
- **Descriptive, not used in any rule:** coverage and answered-field I\* for τ ∈ {0.01, 0.02, 0.03} and the gap
  threshold ∈ {0.33, 0.40, 0.50} (a coverage–reliability table); admission table by tool and region.

## Expected and stated, not used in the rules
- TESSERA and OlmoEarth fail calibration overall (controls +0.02 to +0.03), so they will be admitted in few regions; the
  router will be close to N, with a small hand-off share. The prior that it beats N in this frame is low.
- Its value may lie in calibration and abstention rather than in a gain in I\*: a router that never answers with a tool
  that fails the local check, and says where it cannot see, is what a paying agency can use.
- If W3-N shows that comparisons within agreements remove selection, the router would be re-run in that frame under a
  separate entry; this protocol does not depend on W3-N.

## Limits
- Region-level audits on a few thousand control fields are noisy; a tool can pass or fail by chance in a region.
  The split audit/check halves and the fresh-sample confirmation guard against reading noise as a result.
- Controls are other options, not the verified family: a tool that is calibrated on controls may still pick up
  selection specific to one family.
- Same samples as Step 3 for the original-sample reading; only the fresh samples are new.
- Labels are declared, not verified; parcels are sampled at a point.

## Known before this draft
- All W3-Z results (Steps 0–3; W3-Z2 Parts A and B), ΔAI, OE13, STACK and W3-M are published and known, including the
  overall control I\* of each tool (N passes; TESSERA and OlmoEarth fail). No region-level control I\* has been computed
  or seen.
- W3-N is running. While checking that it had started, two progress lines were seen (full sample, N only):
  cover crops D_W 0.564, D0_W 0.516; no-till D_W 0.588, D0_W 0.500. Nothing else from W3-N has been read. This protocol
  does not use W3-N.

## Record
| Date | Entry | Note |
|---|---|---|
| 2026-12-15 | Drafted as test 2 of the proposed self-auditing design, while W3-N runs | For approval |
| 2026-12-16 | **Approved by the project lead and registered before any router statistic.** Since the draft, the full W3-N result has been read and published (no product calibrated within agreements; field-level selection remains); as planned for a *partial* W3-N, the router stays in the W3-Z frame, unchanged. Implementation: `src/w3_r_router.py`, reusing Step 3's `load`, `calibrate` and `compose` and Part A's cached fresh-sample inputs; the 10 km audit/check split assigns each block once for both control samples (seed 31); an audit cell with no option or no comparison field in a region counts as not admitted; the descriptive grid re-runs admission and routing for each τ and gap; Holm over six families (original) and two (fresh), parcel bootstrap as Step 3 (seed 29), 10 km blocks beside | Registered |
| 2026-12-16 | **Result.** The router is **calibrated** on the held-out check half (buffer strips −0.001, management only +0.006; N alone +0.009, +0.014) and on the fresh controls (+0.006, +0.008), but **R-adds fails in all six families**: router − N is below zero everywhere (−0.007 to −0.029; fresh −0.014, −0.028), because about a third of fields abstain and count as chance. Admission at τ = 0.02: **TESSERA admitted in no region**; OlmoEarth in East Midlands and Yorkshire and the Humber; **N itself fails the local audit in East of England, North East and North West**. The router does not reduce to N (TESSERA/OlmoEarth answer 3.8% of fields). Descriptive: answered-field I* stays at N's full-sample level (e.g. herbal leys +0.170 vs +0.172, in-field plots +0.077 vs +0.079) at 59–67% coverage, and the coverage–reliability grid keeps both controls within ±0.01 at every τ and gap. As stated in advance, the router's value here is calibration with explicit abstention, not added detection | Result |
