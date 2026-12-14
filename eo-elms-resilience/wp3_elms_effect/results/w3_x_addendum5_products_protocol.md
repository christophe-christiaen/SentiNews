# Addendum 5 (cross-protocol): precomputed OlmoEarth v1.3, a tillage index, what AI adds to the indices, per-pixel change for ponds, and a LiDAR hedge check

**Status: registered 30 October 2026 by public commit, before any feature named here was extracted for any parcel.** Applies to
the detection parts of W3-4 ([w3_4_metric_protocol.md](w3_4_metric_protocol.md),
[w3_4_model_comparison_protocol.md](w3_4_model_comparison_protocol.md)), the wet grassland addendum 4
([w3_4_wet_grassland_protocol.md](w3_4_wet_grassland_protocol.md)), linear features
([w3_1_linear_features_protocol.md](w3_1_linear_features_protocol.md)) and ponds
([w3_w_ponds_protocol.md](w3_w_ponds_protocol.md)). It changes none of their rules. It adds products, one test and one
validation layer. Exploratory; changes after registration go in the record at the end.

## Why
On 30 October 2026 the project lead reviewed suggestions from a general-purpose AI assistant on EO products for ELMs
options. Five survived checking against primary sources and the programme's own results; the rest were dropped
(MODIS for field-level detection, too coarse; SAVI and EVI, largely redundant with NDVI; Landsat for pond baselines,
a 0.05 ha pond is smaller than one 30 m pixel; and unsupported claims about label efficiency). The W3-4 land-management
results (18 and 29 October) were known when this addendum was written, so everything here applied to those families
is exploratory and does not revise their readings.

## 1. OlmoEarth v1.3 precomputed embeddings (product OE13)
- **Source:** Ai2, *OlmoEarth v1.3 Embeddings*, Source Cooperative (`olmoearth/olmoearth-v1-3-embeddings`), released
  22 October 2026. One vector per 10 m pixel per **calendar year**, 128 dimensions stored as int8 (the first 64 are a
  complete embedding on their own), from OlmoEarth-v1.3-Base on twelve 30-day mosaics each of Sentinel-1, Sentinel-2
  and Landsat 8/9. Read by ranged requests; no imagery and no GPU needed.
- **Licence:** OlmoEarth Artifact License. Free use, with two use restrictions (no military or extractive uses), a duty
  to cite Ai2, and a duty to pass the restrictions on with any derivative. Any shared output built on OE13 (including
  the bank report) states this.
- **Coverage, checked 30 October 2026** from the public provenance tables only
  ([`src/check_olmoearth13_coverage.py`](../src/check_olmoearth13_coverage.py); 20.48 km windows whose centre falls in
  an England box, 826 in a complete year):

  | Year | 2017 | 2018 | 2019 | 2020 | 2021–2025 |
  |---|---|---|---|---|---|
  | Windows written | 0 | 0 | 458 | 826 | 826 each |

  Ai2 states that 2017–2020 are being backfilled "in the coming weeks".
- **Years:** calendar years, as for AlphaEarth: pre-entry = mean of 2017–2019, I₀ = 2020, post = 2025.
- **Gate:** OE13 is extracted for an analysis only when the check above shows every England window written for all the
  years that analysis needs (2017–2020 and 2025 for detection). The check is rerun on the first working day of each
  month and its output is logged in the record. Until then OE13 is not used, not even in part.
- **Width:** 64 dimensions (primary, the same size as AlphaEarth); 128 as a sensitivity check.
- **Sampling:** exactly as AlphaEarth in each protocol: the parcel point (land management, wet grassland), edge band and
  interior (linear features), and whole field pooled by mean and 95th percentile (ponds).
- **Relation to addendum 3's OE:** addendum 3 runs OlmoEarth-v1-Base ourselves on farm-season mosaics. OE13 is a
  different model version, input set and year definition, so it is a separate product. The two are compared
  descriptively (correlation of their first principal components at the same parcels, 2025).
- **Family:** AI, precomputed. The model sees a neighbourhood of pixels, so OE13 is not a pure single-pixel product.

## 2. A tillage index from Sentinel-2 (product S2T)
- **Index:** NDTI = (B11 − B12) / (B11 + B12), the two Sentinel-2 shortwave-infrared bands at 20 m. Crop residue absorbs
  near 2100 nm, so NDTI separates residue from bare soil, which the greenness and moisture indices do not target.
- **Features:** half-monthly NDTI March–August (as the existing indices) and monthly October–February (stubble and
  winter cover), with the same cloud masking. **S2T** = the existing Sentinel-2 indices plus NDTI.
- **Families:** no-till and cover crops (primary); all other land-management families reported. Frame, comparisons and
  I* rules as in W3-4.
- **Reading:** S2T is reported beside S2. A gain counts only through the W3-4 paired comparison (Holm over the families
  tested here). The published S2 readings stand whatever S2T shows.
- **Stated limit:** published studies of NDTI are mostly outside the UK and report saturation at high residue cover.
  Citations are verified before any is included.

## 3. What AI adds to the indices (ΔAI)
The W3-4 comparison set one product against another. Policy needs a sharper question: **given the open, no-AI
indices, does an embedding add anything?**
- **No-AI set N:** all no-AI products of the protocol, concatenated: S2T and Sentinel-1 for land management; S2W and
  Sentinel-1 for wet grassland; S2, S2 texture and Sentinel-1 (each in the version being tested) for linear features;
  the water counts for ponds. Using all of them avoids choosing a "best" no-AI product after seeing results.
- **ΔAI(E) = I*(N + E) − I*(N)** for each embedding E (AlphaEarth, TESSERA, Presto, Galileo; OE13 and addendum 3's
  models when available), same parcels, folds and model as the protocol.
- **Test:** paired bootstrap over the protocol's bootstrap units; Holm over embeddings within each family.
- **Reading:** E **adds to the indices** for a family if ΔAI's Holm-adjusted 95% interval lies above zero and N + E
  itself passes the protocol's calibration and invariance checks. Otherwise "adds nothing shown". ΔAI is reported in
  I* units next to I*(N), so the size of the gain is plain.

## 4. Per-pixel change for ponds (W3-W)
A new pond is a sudden local change in a few pixels. A pooled post-entry embedding may miss it even at the 95th
percentile (it needs water in about 1 pixel in 20).
- **Feature:** for every pixel in the field polygon, the cosine distance between its embedding in year t and its mean
  embedding over the pre-entry years. The field's change features are the 95th percentile and the maximum of these
  distances, and the number of pixels above a threshold.
- **Threshold, fixed before extraction:** the 99th percentile of the 2019-versus-2017–2018 per-pixel distances in
  comparison-A fields of the same ITL1 region (all before any entry).
- **Use in I*:** post = change features for 2025; I₀ = the same for 2020; pre = the pooled pre-entry embedding, as in
  W3-W. Products: AlphaEarth, TESSERA (pre-entry 2018–2019, since 2017 is missing), OE13 once its gate opens.
- **Reading:** as W3-W; the key test (best AI against the best water count) is repeated with the change features.

## 5. LiDAR check on hedges (W3-1, descriptive)
New hedges are expected to be invisible at 10 m. Airborne LiDAR at 1 m can show woody structure.
- **Source:** the Environment Agency National LIDAR Programme: 1 m first-return surface and terrain models in 5 km
  Ordnance Survey tiles, Open Government Licence. Its index catalogue (updated 12 September 2025) was checked on
  30 October 2026: 6,574 tile surveys over 5,700 tiles, last flight dates 2016–2022 (2022: 532 tiles).
- **Feasibility, checked before any download:** of 33,592 new-hedge parcels (BN11, BN7, entry 2021–2024), 33,509 lie
  in a surveyed tile. Only 370 were surveyed more than a year after their agreement started, and whips that young are
  usually under 1 m. **The before-and-after design below therefore cannot be run on this programme**; it is kept only
  for a later national survey. Nothing is downloaded for it.
- A hedgerow map from UKCEH is used only if its licence allows.
- **Measure:** in the 20 m edge band of W3-1, the share of band length with surface-minus-terrain height above 1 m.
- **Design (descriptive):** for new-hedge fields (BN11, BN7) and their comparison fields, compare that share where the
  tile was surveyed after the planting year with where it was surveyed before. This gives an upper bound on what any
  satellite product could see, as the pond eye check does. No causal or detection reading.

## Expectations stated now, not used in the rules
- OE13 behaves like AlphaEarth: the same five land-management families.
- NDTI raises no-till I* modestly.
- ΔAI is near zero for herbal leys and no-till, and largest for cover crops.
- Change features beat pooled embeddings for ponds of 0.05 ha or more.
- LiDAR shows new hedges in a minority of fields surveyed after planting.

## Compute and data
- **OE13:** ranged reads of 64 int8 values per pixel for the sampled pixels, from the parcel points and polygons already
  in use. Small, no GPU.
- **NDTI:** two more bands from the Sentinel-2 extraction already planned (shared tiles).
- **ΔAI:** model refits only.
- **Change features:** from per-pixel embeddings already extracted for W3-W.
- **LiDAR:** tiles over new-hedge and comparison fields only, after approval.

Per-parcel data stay out of the public repository.

## Output
`wp3_elms_effect/results/w3_x_addendum5.md`, `.json` (aggregates only); coverage-check outputs in the record below.

## Decisions before registration (settled 30 October 2026: recommendations adopted)
1. **Registration:** register this draft as written, or change any part first. **Decided:** registered as written, with the LiDAR feasibility result below.
2. **E3b and OE13:** E3b's pre-entry window needs 2017–2019, which OE13 lacks for England today. Options:
   - (a) E3b unchanged (16 × 16 run with the bridge check);
   - (b) also add a matched sample on OE13 over the **full** E3 sample (no subsample, no GPU) once 2017–2019 are
     complete, as a secondary check, with a record entry in E3b before it is built.

   Recommended: (b), because it removes E3b's main limit, the 20,000-field subsample. **Decided:** (b); a matching
   record entry is made in E3b.
3. **OE13 waiting limit:** if 2017–2019 are still incomplete by 31 March 2027, either keep waiting or drop OE13 from the
   detection analyses (it would then be reported as not run). Recommended: keep waiting, with the monthly check.
   **Decided:** keep waiting; the check runs monthly as a scheduled task.
4. **LiDAR:** whether to verify the Environment Agency source now (metadata only), with any download still to be
   approved separately. **Decided:** verify, and download to the project Google Drive (about 10 GB approved).
   Verification showed the design cannot run (section 5), so no download was made; how LiDAR might still be used is
   left to the project lead.

## Record
| Date | Change | Reason |
|---|---|---|
| 2026-10-30 | Draft written, before any feature named here was extracted. OE13 coverage check (provenance tables only): England windows written 2017 0/826, 2018 0, 2019 458, 2020–2025 826 each | Project lead: adopt the five useful suggestions from a review of EO products |
| 2026-10-30 | Decisions settled (above). LiDAR feasibility checked from the index catalogue before any download: 370 of 33,592 new-hedge parcels surveyed more than a year after entry, so section 5 is not run and nothing is downloaded. Registered by public commit | Project lead's decisions |
| 2026-10-30 | Section 5 replaced by a different use, before any download: LiDAR measures the woody edge that existed before entry, used as a covariate in W3-1 (see W3-1's record for the measure and its uses) | Project lead's decision |
| 2026-11-19 | **ΔAI for land management (section 3), run plan fixed before any ΔAI statistic or NDTI value was computed.** Frame: the four-model comparison (families, samples, pre-entry 2018–2019, I₀ 2020, post 2025, leave-one-region-out, seed 29, 1,000 resamples). Each option family is also fitted against comparison A, for the invariance check. **N** = Sentinel-2 indices + NDTI (S2T) + Sentinel-1 (VV and VH, 22 half-months October–August, the S1 panel's farm seasons, mean of seasons 2018–2019 / season 2020 / season 2025). **Embeddings:** AlphaEarth, TESSERA, Presto. Galileo was never extracted and OE13's gate is still closed, so neither is run. **Holm-adjusted interval:** the 95% interval at level 0.05/(m − rank + 1) for the embedding's rank among the three p values. **Calibration** for N and each N + E: both controls within ±0.02 against comparison A. **Invariance:** \|I\*(A) − I\*(B)\| < 0.03 for that family. **Bootstrap:** parcels within held-out regions, as registered; 10 km blocks (#9) reported beside, not used in the reading. **Order:** NDTI isn't extracted yet. It is extracted now by Earth Engine for the sample parcels only (`shared/src/gee_s2_ndti.py`; half-monthly March–August and monthly October–February, same cloud mask; years 2018, 2019, 2020, 2025). While that runs, an **interim** ΔAI with N = Sentinel-2 + Sentinel-1 (no NDTI) is computed and labelled interim. **The registered reading is the run with NDTI.** If the two differ, both are reported and the registered one stands | Project lead: run the ΔAI addendum while E3b runs |
| 2026-11-19 | NDTI extraction complete before any registered ΔAI statistic: 312 square-years, 114,327 sample parcels, no failed requests; share of half-month and winter-month cells with a value 0.79 (2018), 0.80 (2019), 0.83 (2020), 0.88 (2025); every parcel has at least one value in each year. The Earth Engine project ran in restricted mode (noncommercial quota exceeded), which slowed but did not change the extraction | Run plan above |
| 2026-11-19 | **Interim ΔAI run (no NDTI), labelled interim** ([w3_x_delta_ai_interim.md](w3_x_delta_ai_interim.md)). No embedding **adds to the indices** by the registered rule. AlphaEarth and TESSERA raise I\* on herbal leys, cover crops and in-field plots by +0.008 to +0.029 (Holm-adjusted intervals above zero, also with 10 km blocks), but adding either one makes the combined set **fail calibration**: controls +0.018/+0.022 (AlphaEarth) and +0.025/+0.035 (TESSERA) against ±0.02. Presto passes calibration but adds nothing shown in any family. The no-AI set alone passes calibration (+0.005, +0.016) and invariance (≤ 0.026). One borderline case: in-field plots with AlphaEarth has a Holm-adjusted interval of +0.000 to +0.016 with Holm p 0.052; it fails calibration either way. The registered run with NDTI follows | Run plan above |
| 2026-11-19 | Correction to the interim row above: "also with 10 km blocks" holds for AlphaEarth on herbal leys and cover crops and for TESSERA on herbal leys, cover crops and in-field plots, but not for AlphaEarth on in-field plots, whose 10 km interval is −0.001 to +0.018 (the borderline case noted). The reading is unchanged | Wording |
| 2026-11-19 | **Registered ΔAI run (with NDTI)** ([w3_x_delta_ai.md](w3_x_delta_ai.md)). **No embedding adds to the indices by the registered rule; the interim reading stands.** N (Sentinel-2 + NDTI + Sentinel-1) passes calibration (+0.008, +0.015) and invariance (≤ 0.022 in every family). AlphaEarth and TESSERA raise I\* on herbal leys (+0.018, +0.016), cover crops (+0.023, +0.034) and in-field plots (+0.012, +0.019), and TESSERA also on no-till (+0.013), with Holm-adjusted intervals above zero and 10 km block intervals above zero in every one of these cases; but N + AlphaEarth (+0.017, +0.023) and N + TESSERA (+0.024, +0.035) fail calibration. Presto adds nothing shown in any family, and N + Presto now also fails calibration, narrowly: management-only control +0.0201 against the ±0.02 limit (in the interim without NDTI it was +0.017). Margins and corners and grassland options: nothing from any embedding. Differences from the interim: AlphaEarth on in-field plots is no longer borderline (Holm p < 0.001); TESSERA on no-till is now above zero; Presto fails calibration by 0.0001. None changes the reading | Run plan above |
| 2026-12-05 | **OE13 gate open; extraction rules and script fixed before any OE13 value is read for the sample** ([`shared/src/oe13_parcels.py`](../../shared/src/oe13_parcels.py)). Coverage check run 5 December (provenance tables only): England windows written 826 of 826 in every year 2017–2025 (Ai2 states global coverage was complete on 7 November 2026). Deviation: the monthly check was not run on 1 November or 1 December; nothing was extracted in between, so no rule is affected. Extraction: value at the 10 m pixel containing the parcel point (as AlphaEarth), UTM zone 30 or 31 by the point's longitude, calendar years 2017–2020 and 2025, all 128 dimensions stored (64 primary, 128 sensitivity as registered), dequantised as the dataset README states, no-data to missing. Parcels: the E3 panel's 337,131 fields, which include all 114,327 parcels of the detection and ΔAI samples; the list holds parcref and coordinates only. Checked on 40 random fields before launch: values identical to the README's own single-pixel read, no missing values. OE13 then enters the option-group analyses as registered in sections 1 and 3 (pre-entry 2017–2019 for OE13 as for AlphaEarth's calendar years where the analysis frame allows; in the four-model frame and ΔAI, the frame's own years, pre 2018–2019, I₀ 2020, post 2025). Licence statement carried into any output | Gate opened; project lead's request |
| 2026-12-05 | **OE13 analysis plan for land management, fixed before any OE13 statistic** (script `wp3_elms_effect/src/w3_x_oe13.py`, published before it is run). Frame of the four-model comparison and the registered ΔAI run unchanged: same samples, families, comparisons, years (pre = mean 2018–2019 as for AlphaEarth in this frame, I₀ 2020, post 2025), leave-one-region-out gradient boosting, seed 29, 1,000 paired resamples of parcels within held-out regions, 10 km blocks beside. (a) **I\*(OE13)** for every family and both comparisons, with calibration (both controls within ±0.02 against never-treated land) and invariance (|I\*(A) − I\*(B)| < 0.03); paired differences OE13 − AlphaEarth and OE13 − Sentinel-2 in comparison B for the six option families, Holm over these 12. (b) **ΔAI(OE13)** = I\*(N + OE13) − I\*(N), N = Sentinel-2 + NDTI + Sentinel-1 as in the registered run, whose cached predictions for N, AlphaEarth, TESSERA and Presto are reused unchanged; Holm over the four embeddings within each family; reading rule unchanged (adds only if the Holm interval is above zero and N + OE13 passes calibration and invariance). The published ΔAI readings for the other three stand; whether a fourth embedding in the Holm family would change any of them is reported. (c) **Width:** 64 dimensions primary; (a) and (b) repeated with 128 as the sensitivity check. (d) The descriptive comparison with addendum 3's own OlmoEarth run is made on the E3b subsample (OE13 calendar 2019 against farm season 2019/20, first principal components), because addendum 3's 2025 embeddings exist only for the 200 pilot fields. Output `w3_x_oe13.md`, `.json` (aggregates only) | Before any OE13 statistic |
| 2026-12-05 | **OE13 land-management result** ([w3_x_oe13.md](w3_x_oe13.md)). All 114,327 sample parcels have OE13 in every year; AlphaEarth and Sentinel-2 reproduce their published I\*. (a) OE13 (64-d) detects the same five families as the other products (I\* +0.059 to +0.181, margins and corners +0.006) and passes calibration (controls +0.018, +0.015), like AlphaEarth; the 128-d version fails it (+0.021, +0.023). Against AlphaEarth it is lower on no-till (−0.018, Holm p < 0.001; 10 km 0.024) and otherwise not different; against Sentinel-2 it is higher only on in-field plots (+0.012, Holm p 0.044; 10 km 0.088). (b) **OE13 adds nothing to the no-AI products by the registered rule**: N + OE13 fails calibration (+0.024, +0.027); its one interval above zero (in-field plots, +0.020) therefore does not count; the other five families show nothing. Published ΔAI readings unchanged, also with four embeddings in the Holm family. (d) Descriptive: OE13 2019 and addendum 3's own OlmoEarth 2019/20 share structure only partly (largest first-component correlation 0.46). Expectation stated in October (OE13 behaves like AlphaEarth: the same five families) holds. Linear features, wet grassland and ponds (section 1 sampling by edge band and polygon) are not run on 5 December | OE13 result |
| 2026-12-14 | **Complementarity test (stacked embeddings), registered before any statistic** (script `wp3_elms_effect/src/w3_x_stack.py`, published before it is run; project lead's request). Question: are the AI embeddings complementary, so that assembling them adds what no single one does? Frame of the registered ΔAI run unchanged (samples, families, comparisons, pre 2018–2019, I₀ 2020, post 2025, leave-one-region-out gradient boosting, seed 29, 1,000 paired resamples of parcels within held-out regions, 10 km blocks beside). **STACK** = AlphaEarth (64) + TESSERA + Presto + OE13 (64) concatenated; cached predictions for N, N + AlphaEarth and AlphaEarth alone are reused unchanged. Tests in comparison B for the six option families, each family Holm-corrected across the six: (i) **ΔAI(STACK)** = I\*(N + STACK) − I\*(N); (ii) I\*(N + STACK) − I\*(N + AlphaEarth); (iii) I\*(STACK) − I\*(AlphaEarth), AI only. AlphaEarth is the reference because it is the programme's primary embedding, fixed now. Calibration (both controls within ±0.02 against never-treated land) and invariance (|I\*(A) − I\*(B)| < 0.03) for STACK and N + STACK. **Readings:** assembling **adds to the indices** for a family if (i)'s Holm interval lies above zero and N + STACK passes calibration and invariance; the AI models are **complementary** for a family if (iii)'s Holm interval lies above zero and STACK passes calibration. Otherwise "nothing shown". **Expectation stated now, not a rule:** STACK, like each single embedding, raises I\* a little and fails calibration, so assembling adds nothing by the rule. Output `w3_x_stack.md`, `.json` (aggregates only) | Project lead's request |
| 2026-12-14 | **Complementarity test result** ([w3_x_stack.md](w3_x_stack.md); run 10:12–13:54). By the fixed readings, **nothing shown in all six families**: assembling does not add to the indices, and the AI models are not complementary. Calibration decides it: STACK alone (+0.021, +0.028) and N + STACK (+0.021, +0.031) both fail the ±0.02 rule, as do N + AlphaEarth (+0.017, +0.023); N alone passes (+0.008, +0.015). Before calibration, the stack raises I\* where single embeddings did: (i) N + STACK − N above zero for herbal leys (+0.013), cover crops (+0.031) and in-field plots (+0.023), also with 10 km blocks; (iii) STACK − AlphaEarth above zero for cover crops (+0.017) and in-field plots (+0.018); (ii) N + STACK − (N + AlphaEarth) above zero only for in-field plots (+0.011, interval from +0.001; 10 km from +0.000). Invariance of N + STACK holds in every family (0.011–0.026). As stated in advance, the extra signal comes with more selection on the negative controls, so it cannot be read as detection. The stacked feature sets are cached in `logs/stack_cache` | Result |
