# Addendum 5 · Complementarity test: do the AI embeddings add more together than alone?

Registered in the record of [w3_x_addendum5_products_protocol.md](w3_x_addendum5_products_protocol.md) on 14 December 2026, before any statistic. STACK = AlphaEarth + TESSERA + Presto + OlmoEarth v1.3 (64-d) concatenated; N = Sentinel-2 + NDTI + Sentinel-1. Frame of the registered ΔAI run; comparison B; Holm across the six option families for each test; 10 km block intervals beside.

## Calibration (controls against never-treated land, I*)

| Product | Buffer strips | Management only | passes ±0.02 |
|---|---|---|---|
| N | +0.008 | +0.015 | yes |
| AlphaEarth | +0.019 | +0.015 | yes |
| N+AlphaEarth | +0.017 | +0.023 | no |
| STACK | +0.021 | +0.028 | no |
| N+STACK | +0.021 | +0.031 | no |

## I* by option family (comparison B)

| Family | N | AlphaEarth | N + AlphaEarth | STACK | N + STACK |
|---|---|---|---|---|---|
| Herbal leys | +0.170 | +0.186 | +0.188 | +0.184 | +0.183 |
| Cover crops | +0.056 | +0.072 | +0.079 | +0.089 | +0.086 |
| No-till | +0.094 | +0.098 | +0.099 | +0.097 | +0.101 |
| In-field flower and bird-food plots | +0.078 | +0.085 | +0.090 | +0.103 | +0.101 |
| Margins and corners | +0.008 | +0.005 | +0.005 | +0.010 | +0.014 |
| Grassland options | +0.069 | +0.077 | +0.070 | +0.072 | +0.068 |

## (i) N + STACK − N

| Family | difference | Holm interval | p (Holm) | 10 km Holm interval |
|---|---|---|---|---|
| Herbal leys | +0.013 | +0.002 to +0.023 | 0.000 | +0.001 to +0.024 |
| Cover crops | +0.031 | +0.020 to +0.043 | 0.000 | +0.017 to +0.044 |
| No-till | +0.008 | -0.001 to +0.017 | 0.102 | -0.004 to +0.019 |
| In-field flower and bird-food plots | +0.023 | +0.012 to +0.032 | 0.000 | +0.012 to +0.034 |
| Margins and corners | +0.006 | -0.003 to +0.015 | 0.272 | -0.004 to +0.016 |
| Grassland options | -0.002 | -0.012 to +0.008 | 0.716 | -0.014 to +0.010 |

## (ii) N + STACK − (N + AlphaEarth)

| Family | difference | Holm interval | p (Holm) | 10 km Holm interval |
|---|---|---|---|---|
| Herbal leys | -0.005 | -0.012 to +0.002 | 0.276 | -0.014 to +0.003 |
| Cover crops | +0.008 | -0.002 to +0.017 | 0.200 | -0.002 to +0.019 |
| No-till | +0.002 | -0.006 to +0.009 | 1.000 | -0.007 to +0.011 |
| In-field flower and bird-food plots | +0.011 | +0.001 to +0.020 | 0.036 | +0.000 to +0.023 |
| Margins and corners | +0.009 | -0.001 to +0.019 | 0.080 | -0.001 to +0.019 |
| Grassland options | -0.003 | -0.011 to +0.006 | 1.000 | -0.013 to +0.008 |

## (iii) STACK − AlphaEarth (AI only)

| Family | difference | Holm interval | p (Holm) | 10 km Holm interval |
|---|---|---|---|---|
| Herbal leys | -0.002 | -0.010 to +0.006 | 1.000 | -0.011 to +0.007 |
| Cover crops | +0.017 | +0.007 to +0.026 | 0.000 | +0.006 to +0.028 |
| No-till | -0.002 | -0.010 to +0.006 | 1.000 | -0.014 to +0.010 |
| In-field flower and bird-food plots | +0.018 | +0.009 to +0.027 | 0.000 | +0.008 to +0.029 |
| Margins and corners | +0.004 | -0.005 to +0.014 | 0.872 | -0.007 to +0.015 |
| Grassland options | -0.005 | -0.018 to +0.007 | 0.872 | -0.018 to +0.008 |

## Readings fixed in advance

| Family | interval (i) above zero | assembling adds to the indices | interval (iii) above zero | AI models complementary | invariance N + STACK |
|---|---|---|---|---|---|
| Herbal leys | yes | **no** | no | **no** | 0.026 |
| Cover crops | yes | **no** | yes | **no** | 0.019 |
| No-till | no | **no** | no | **no** | 0.026 |
| In-field flower and bird-food plots | yes | **no** | yes | **no** | 0.011 |
| Margins and corners | no | **no** | no | **no** | 0.013 |
| Grassland options | no | **no** | no | **no** | 0.020 |

Includes OlmoEarth v1.3 Embeddings by Ai2 (Source Cooperative), used under the OlmoEarth Artifact License (no military or extractive uses).
