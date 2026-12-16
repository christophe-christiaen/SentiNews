# W3-R: a self-auditing router

Run of [w3_r_router_protocol.md](w3_r_router_protocol.md) (approved and registered 16 December 2026 before any router statistic). Tools N → TESSERA → OlmoEarth v1.3 (cached, calibrated leave-one-region-out scores; no refitting). A tool is admitted in a region if both negative controls are within ±0.02 (I*) on the audit half of the control fields; fields with no eligible, admitted tool abstain (chance).

## Admission (audit half, τ = 0.02)

| Tool | East Midlands | East of England | North East | North West | South East | South West | West Midlands | Yorkshire and the Humber |
|---|---|---|---|---|---|---|---|---|
| N | **in** | out | out | out | **in** | **in** | **in** | **in** |
| TESSERA | out | out | out | out | out | out | out | out |
| OlmoEarth v1.3 | **in** | out | out | out | out | out | out | **in** |

Audit statistics (buffer strips / management only) per tool and region are in the JSON.

## Calibration on the check half (controls against never-treated land, I*)

| | Buffer strips | Management only | within ±0.02 |
|---|---|---|---|
| router | -0.001 | +0.006 | yes |
| N | +0.009 | +0.014 | yes |

## Option families (comparison B, original samples)

| Family | coverage | share N / TESSERA / OlmoEarth / abstain | I* N | I* router | router − N (Holm interval) | 10 km Holm | invariance | R-adds | R-confirmed (fresh) |
|---|---|---|---|---|---|---|---|---|---|
| Herbal leys | 0.673 | 0.646 / 0.000 / 0.027 / 0.327 | +0.172 | +0.143 | -0.029 (-0.038 to -0.021) | -0.041 to -0.017 | 0.008 | no | n/a |
| Cover crops | 0.648 | 0.609 / 0.000 / 0.038 / 0.352 | +0.056 | +0.036 | -0.020 (-0.027 to -0.013) | -0.029 to -0.011 | 0.007 | no | n/a |
| No-till | 0.672 | 0.631 / 0.000 / 0.041 / 0.328 | +0.092 | +0.072 | -0.020 (-0.027 to -0.012) | -0.037 to -0.006 | 0.005 | no | n/a |
| In-field flower and bird-food plots | 0.651 | 0.604 / 0.000 / 0.047 / 0.349 | +0.079 | +0.060 | -0.019 (-0.026 to -0.013) | -0.027 to -0.011 | 0.001 | no | n/a |
| Margins and corners | 0.588 | 0.549 / 0.000 / 0.039 / 0.412 | +0.006 | -0.001 | -0.007 (-0.014 to -0.001) | -0.015 to +0.000 | 0.009 | no | n/a |
| Grassland options | 0.665 | 0.631 / 0.000 / 0.034 / 0.335 | +0.070 | +0.060 | -0.010 (-0.018 to -0.001) | -0.020 to +0.001 | 0.014 | no | n/a |

Router reduces to N: **no** (mean share of fields answered by TESSERA or OlmoEarth: 0.038).

## Fresh samples (W3-Z2; admission from the original audit, unchanged)

Controls (router I*): Buffer strips (control) +0.006, Management only (control) +0.008 — calibrated: yes.

| Family | coverage | I* N | I* router | router − N (Holm interval) |
|---|---|---|---|---|
| Cover crops | 0.669 | +0.066 | +0.051 | -0.014 (-0.025 to -0.004) |
| In-field flower and bird-food plots | 0.639 | +0.108 | +0.080 | -0.028 (-0.050 to -0.008) |

## Coverage and reliability (descriptive; not used in any rule)

| τ, gap | controls (check half) | coverage by family | answered-field I* by family |
|---|---|---|---|
| tau=0.01 gap=0.33 | -0.003 / +0.003 | 0.43 / 0.38 / 0.45 / 0.38 / 0.39 / 0.39 | +0.177 / +0.050 / +0.077 / +0.078 / +0.001 / +0.059 |
| tau=0.01 gap=0.4 | -0.002 / +0.008 | 0.49 / 0.45 / 0.53 / 0.45 / 0.46 / 0.46 | +0.174 / +0.053 / +0.078 / +0.075 / +0.004 / +0.065 |
| tau=0.01 gap=0.5 | +0.002 / +0.007 | 0.56 / 0.51 / 0.59 / 0.51 / 0.52 / 0.52 | +0.168 / +0.055 / +0.082 / +0.075 / +0.004 / +0.067 |
| tau=0.02 gap=0.33 | -0.003 / +0.002 | 0.62 / 0.61 / 0.62 / 0.62 / 0.55 / 0.62 | +0.174 / +0.056 / +0.089 / +0.080 / -0.003 / +0.063 |
| tau=0.02 gap=0.4 | -0.001 / +0.006 | 0.67 / 0.65 / 0.67 / 0.65 / 0.59 / 0.66 | +0.170 / +0.056 / +0.088 / +0.077 / +0.000 / +0.066 |
| tau=0.02 gap=0.5 | +0.003 / +0.007 | 0.73 / 0.69 / 0.72 / 0.69 / 0.62 / 0.70 | +0.167 / +0.054 / +0.089 / +0.076 / -0.001 / +0.068 |
| tau=0.03 gap=0.33 | -0.001 / +0.005 | 0.72 / 0.67 / 0.70 / 0.67 / 0.61 / 0.69 | +0.175 / +0.058 / +0.090 / +0.081 / -0.002 / +0.066 |
| tau=0.03 gap=0.4 | +0.000 / +0.008 | 0.74 / 0.69 / 0.72 / 0.69 / 0.62 / 0.71 | +0.172 / +0.056 / +0.089 / +0.078 / +0.000 / +0.068 |
| tau=0.03 gap=0.5 | +0.003 / +0.008 | 0.76 / 0.71 / 0.74 / 0.70 / 0.64 / 0.72 | +0.169 / +0.054 / +0.089 / +0.077 / -0.001 / +0.067 |

Family order in the last two columns: Herbal leys, Cover crops, No-till, In-field flower and bird-food plots, Margins and corners, Grassland options.

Rules fixed in advance: router calibrated = both controls within ±0.02 on the check half; R-adds = calibrated, Holm interval of router − N above zero, invariance |I*(A) − I*(B)| < 0.03; R-confirmed = R-adds, calibrated on fresh controls, Holm interval above zero on fresh fields (two families). Includes OlmoEarth v1.3 Embeddings by Ai2 (Source Cooperative), used under the OlmoEarth Artifact License (no military or extractive uses).
