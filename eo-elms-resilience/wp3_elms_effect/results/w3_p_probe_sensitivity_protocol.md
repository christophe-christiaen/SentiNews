# W3-P protocol: does the detection result depend on the scoring method?

**Status: REGISTERED, 2 January 2027, before any run.** No result of a linear model on any scheme label has been seen.

## Why
All our detection results use one scoring method ("probe"): gradient boosting with fixed settings. Lehmann et al. (arXiv 2611.33990)
show across 100 models that the probe alone can reorder models and that an untuned one costs accuracy. So two of our claims need a check:
1. "TerraMind, Clay, Presto and Galileo add nothing beyond the control": perhaps boosting reads their embeddings badly.
2. "AlphaEarth, TESSERA and OlmoEarth add a little, and fail the never-treated control": perhaps boosting creates either one.

**The registered boosting results stay primary whatever this shows.**

## What changes, and what does not
| | Registered | W3-P |
|---|---|---|
| Probe | gradient boosting, 200 rounds, fixed | **logistic regression, L2 penalty** |
| Tuning | none | penalty C from 10⁻⁶ to 1 (seven values, one per factor of ten), chosen for each feature set by mean AUC, leaving out one **training** region at a time; the scored region is never used |
| Scaling | none needed | each column centred and scaled on training regions |
| Missing values | handled inside the model | filled with the training median |
| Fields, comparisons, years, I\*, held-out regions, bootstrap (seed 29, 1,000 draws), 10 km blocks, Holm | as registered | **identical** |

**Models.** Claim 1: TerraMind (its 3,000-positive sample), Presto, Galileo; Clay reported, not read (small sample, as registered).
Claim 2: AlphaEarth, TESSERA, OlmoEarth. Left out: own-label (its embedding already comes from a network trained on these labels)
and the stack (built from the others).

## The trap this design must avoid
11 to 22% of the Sentinel-2 index values are missing because of cloud. Boosting uses gaps as they are; a linear model needs them filled, and it
cannot bend. So the **linear index baseline may be weaker**, and an AI product could "gain" only by making up for that. A gain
therefore has to clear two bars:

- **Same-method bar:** ΔL = I\*(indices + AI, linear) − I\*(indices, linear)
- **Best-index bar:** ΔF = I\*(indices + AI, linear) − I\*(indices, registered boosting), same fields, paired draws

**Gain beyond the control:** K = ΔL(option) − ΔL(clean buffer strips), as W3-K.

## Questions and rules
Holm correction across the AI products tested on the same sample, within each option, separately for each quantity.

| | Question | Rule |
|---|---|---|
| P1 | Did boosting hide a gain from TerraMind, Presto or Galileo? | **Hidden gain** for an option only if ΔL and ΔF both have intervals above 0, **and** K ≥ +0.01 with its interval above 0 |
| P2 | Do AlphaEarth, TESSERA and OlmoEarth still fail the never-treated controls? | **Persists** if indices + AI (linear) is outside ±0.02 on buffer strips or management-only; **depends on the probe** if inside on both |
| P3 | Do the eight published gains beyond the control hold? (herbal leys, cover crops and flower plots: AlphaEarth, TESSERA; no-till: TESSERA; flower plots: OlmoEarth) | **Robust:** K ≥ +0.01 and ΔF, both intervals above 0. **Same-method only:** K passes, ΔF does not. **Not robust:** K fails |
| P4 | Does the order of products change? | Kendall's τ between probes, products ranked by I\* within each option. Descriptive |

**Sanity rule.** Linear indices must score within ±0.02 on the clean buffer strips, in the main sample and in TerraMind's. If not, K
is not read for that sample, so P1 and P3 cannot be answered there.

## What each outcome does to Paper 1 (fixed now)
| Outcome | Text |
|---|---|
| P1: no hidden gain | "These models add nothing under either of two probes" |
| P1: a hidden gain | The null is withdrawn for that model and option, and both results are shown |
| P2 persists | The control failure is a property of the product and the comparison, not of boosting |
| P2 depends on the probe | The "trap" claim is limited to boosting for that product |
| P3 | "AI helps" is kept only for options with at least one **robust** gain. The others are described as probe-dependent |

Expectation, not used in the rules: no hidden gain; the control failures persist; some of the eight small gains do not clear the
best-index bar.

## Checks before any result is read
1. Boosting I\* recomputed from the saved predictions equals the published values (to 10⁻¹²), which proves the fields are the same.
2. A code test on 600 fields with labels shuffled within region runs end to end.
3. Every fit converges. How often the chosen penalty sits at either end of its range is reported.
4. Share of filled values reported by product and year.

## Limits stated now
Two probes are not all probes; nearest-neighbour scoring is not tested. Embeddings stay as extracted (field averages; class tokens were not
saved). One penalty is shared by indices and embedding, which may hold back the smaller block. A linear model cannot use which values are
missing; boosting can. This covers detection only, not harvest (already linear for four of six cases) or drought.

## Data and cost
No download and no new embedding: saved features and predictions only. Six options and three control samples per field sample.
Timing on random numbers of the same size: 0.1 to 1.2 seconds per fit, about 400 fits per feature set. Galileo on the large sample was
not timed and will be the slowest (I expect 3 to 5 seconds per fit). Estimate: **10 to 15 hours** on the laptop, two or three jobs in
parallel. Aggregates only are published; agreement identifiers and names are not read.

## Record
| Date | Entry | Kind |
|---|---|---|
| 2027-01-02 | Draft written for the project lead. Seen beforehand: all registered boosting results; the share of missing index values; fit times on random numbers. Two timing attempts on real features with shuffled labels were stopped before any model was fitted | Draft |
| 2027-01-02 | Approved by the project lead and registered as a dated commit in the project repository, before any code touched a label. Rules unchanged from the draft | Registration |
| 2027-01-02 | **Run code recorded before the run:** `w3_p_probe.py`. Check 1 passed (boosting I* equals the published values on all 27 samples, difference 0). Check 2 passed (600 fields per sample, labels shuffled within region: 270 jobs, every fit converged, scoring ran). Details not in the protocol: each pair of left-out regions is fitted once and serves both folds (checked against plain nested tuning: same penalties, same predictions); lbfgs, tolerance 1e-6, float64; ties take the smaller C; P4 ranks the indices and the five products of the main sample. Holm: five products in the main sample, one in each of the other two. Share of filled values over all 97 index columns is 4 to 9%; the 11 to 22% above is for the Sentinel-2 indices alone. No result on real labels has been seen | Run code |
