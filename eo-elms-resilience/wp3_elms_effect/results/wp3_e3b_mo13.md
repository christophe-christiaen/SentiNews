# WP3 E3b secondary sample MO13: matching on OlmoEarth v1.3 precomputed embeddings, full E3 panel (exploratory)

Protocol: [wp3_e3b_olmoearth_matching_protocol.md](wp3_e3b_olmoearth_matching_protocol.md), records of 30 October and 5 December 2026. OE13 = first 64 dimensions, mean of calendar years 2017–2019; 10 components each of OE13 and AlphaEarth, fitted on the full sample. MO (16 × 16 run, subsample) stays primary.

Panel fields 337,131; with an OE13 pre-entry vector 337,131; dropped 0 (0 agreement). Variance in 10 components: OE13 0.70, AlphaEarth 0.81.

## Balance (largest standardised difference after matching)

| Sample | agreement / never-treated fields | covariates | AlphaEarth comps | OE13 comps | above 0.1 |
|---|---|---|---|---|---|
| MA | 247,236 / 53,130 | 0.024 | 0.054 | 0.060 | 0 |
| MO13 | 247,040 / 53,256 | 0.040 | 0.101 | 0.049 | 1 |

## Estimates (SE clustered by ERA5 cell)

| Estimate | MA | MO13 |
|---|---|---|
| H1 | +0.087 (0.019) | +0.083 (0.018) |
| H2 | +0.024 (0.024) | +0.040 (0.024) |
| H3 | +0.072 (0.036) | +0.080 (0.035) |
| H1 within cohort | +0.081 (0.051) | +0.073 (0.051) |
| H1 within cohort, before entry | +0.024 (0.012) | +0.014 (0.012) |
| H2 within cohort | +0.006 (0.031) | +0.016 (0.032) |
| H2 within cohort, before entry | +0.058 (0.041) | +0.052 (0.041) |
| H3 within cohort | -0.027 (0.089) | -0.026 (0.088) |
| H3 within cohort, before entry | -0.023 (0.020) | -0.015 (0.020) |

## Readings fixed in advance

- **R1 · balance:** largest difference in MO13 0.049 → passes.
- **R2 · cushion vs embedding:** H1 MO13 +0.083 vs MA +0.087 (difference -0.003) → passes.
- **R3 · cross-balance (reported):** OE13 components in MA 0.060; AlphaEarth components in MO13 0.101 (against 0.1).
- Full-sample E3 H1 for reference: +0.087.

A pass shows the drought estimate does not hinge on the embedding; it is not evidence of a scheme effect, which the pre-entry placebo still rules out.

OlmoEarth v1.3 Embeddings by Ai2 (Source Cooperative), used under the OlmoEarth Artifact License (no military or extractive uses).
