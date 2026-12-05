# Addendum 5 · OlmoEarth v1.3 precomputed embeddings (OE13) for land management

Plan fixed in the record of [w3_x_addendum5_products_protocol.md](w3_x_addendum5_products_protocol.md) on 5 December 2026, before any OE13 statistic. Frame of the four-model comparison and the registered ΔAI run: pre = mean 2018–2019, I₀ 2020, post 2025, leave-one-region-out, 1,000 paired resamples of parcels within held-out regions (seed 29), 10 km blocks beside. OE13 = first 64 dimensions; 128 as sensitivity.

Sample parcels 114,327; with a complete OE13 vector (64-d): pre 114,327, 2020 114,327, 2025 114,327.

## (a) I* by family (comparison B for options, never-treated for controls)

| Family | AlphaEarth | Sentinel-2 | OE13 (64) | OE13 95% interval | 10 km interval | OE13 (128) |
|---|---|---|---|---|---|---|
| Herbal leys | +0.186 | +0.171 | +0.181 | +0.172 to +0.189 | +0.169 to +0.193 | +0.195 |
| Cover crops | +0.072 | +0.054 | +0.059 | +0.053 to +0.066 | +0.051 to +0.068 | +0.069 |
| No-till | +0.098 | +0.091 | +0.080 | +0.073 to +0.088 | +0.068 to +0.093 | +0.083 |
| In-field flower and bird-food plots | +0.085 | +0.076 | +0.088 | +0.081 to +0.095 | +0.079 to +0.098 | +0.093 |
| Margins and corners | +0.005 | +0.012 | +0.006 | +0.001 to +0.011 | -0.000 to +0.012 | +0.011 |
| Grassland options | +0.077 | +0.069 | +0.067 | +0.057 to +0.077 | +0.056 to +0.079 | +0.073 |
| Buffer strips (control) | +0.019 | -0.001 | +0.018 | +0.014 to +0.021 | +0.013 to +0.022 | +0.021 |
| Management only (control) | +0.015 | +0.005 | +0.015 | +0.011 to +0.019 | +0.010 to +0.020 | +0.023 |

**Calibration** (controls within ±0.02): AlphaEarth +0.019, +0.015 → passes; Sentinel-2 -0.001, +0.005 → passes; OE13 +0.018, +0.015 → passes; OE13-128 +0.021, +0.023 → fails.

**Invariance** |I*(A) − I*(B)|, OE13 (64): Herbal leys 0.030; Cover crops 0.022; No-till 0.023; In-field flower and bird-food plots 0.011; Margins and corners 0.018; Grassland options 0.021.

### OE13 (64) against AlphaEarth and Sentinel-2, comparison B (Holm over 12)

| Family | vs | difference | p (Holm) | Holm interval | 10 km p (Holm) |
|---|---|---|---|---|---|
| Herbal leys | AlphaEarth | -0.005 | 1.000 | -0.015 to +0.005 | 1.000 |
| Herbal leys | Sentinel-2 | +0.010 | 0.180 | -0.002 to +0.022 | 0.612 |
| Cover crops | AlphaEarth | -0.013 | 0.060 | -0.025 to -0.000 | 0.120 |
| Cover crops | Sentinel-2 | +0.006 | 1.000 | -0.008 to +0.017 | 1.000 |
| No-till | AlphaEarth | -0.018 | 0.000 | -0.030 to -0.003 | 0.024 |
| No-till | Sentinel-2 | -0.011 | 0.400 | -0.024 to +0.004 | 1.000 |
| In-field flower and bird-food plots | AlphaEarth | +0.003 | 1.000 | -0.007 to +0.013 | 1.000 |
| In-field flower and bird-food plots | Sentinel-2 | +0.012 | 0.044 | +0.001 to +0.023 | 0.088 |
| Margins and corners | AlphaEarth | +0.000 | 1.000 | -0.007 to +0.008 | 1.000 |
| Margins and corners | Sentinel-2 | -0.006 | 1.000 | -0.017 to +0.006 | 1.000 |
| Grassland options | AlphaEarth | -0.010 | 0.532 | -0.026 to +0.005 | 0.880 |
| Grassland options | Sentinel-2 | -0.002 | 1.000 | -0.017 to +0.012 | 1.000 |

## (b) ΔAI(OE13): what OE13 adds to the no-AI products N (Sentinel-2 + NDTI + Sentinel-1)

N + OE13 controls: +0.024, +0.027 → fails calibration (N alone +0.008, +0.015). 128-d: +0.025, +0.028 → fails.

| Family | I*(N) | ΔAI(OE13) | Holm interval (4 embeddings) | 10 km Holm interval | invariance | Reading | 128-d ΔAI |
|---|---|---|---|---|---|---|---|
| Herbal leys | +0.170 | +0.007 | -0.002 to +0.015 | -0.003 to +0.017 | 0.025 | adds nothing shown | +0.020 |
| Cover crops | +0.056 | +0.006 | -0.003 to +0.014 | -0.004 to +0.015 | 0.010 | adds nothing shown | +0.012 |
| No-till | +0.094 | +0.002 | -0.005 to +0.008 | -0.009 to +0.012 | 0.026 | adds nothing shown | -0.005 |
| In-field flower and bird-food plots | +0.078 | +0.020 | +0.012 to +0.028 | +0.012 to +0.029 | 0.010 | interval above zero, but fails calibration | +0.016 |
| Margins and corners | +0.008 | -0.001 | -0.009 to +0.007 | -0.009 to +0.008 | 0.019 | adds nothing shown | -0.002 |
| Grassland options | +0.069 | -0.004 | -0.016 to +0.007 | -0.016 to +0.011 | 0.014 | adds nothing shown | +0.002 |

Published ΔAI readings for AlphaEarth, TESSERA and Presto stand. With OE13 as a fourth embedding in the Holm family, no interval of theirs changes side of zero.

## (d) Descriptive: OE13 against addendum 3's own OlmoEarth run

E3b subsample, 60,000 fields, OE13 calendar 2019 against OlmoEarth-v1-Base farm season 2019/20 (16 × 16, patch 4). Largest |correlation| with addendum 3's first component 0.46; with OE13's first component 0.46. Different model version, inputs and year definition; descriptive only.

OlmoEarth v1.3 Embeddings by Ai2 (Source Cooperative), used under the OlmoEarth Artifact License (no military or extractive uses).
