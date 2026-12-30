# W2-7b: Prithvi on the drought-legacy ladder, 300-tile gate

Run of [w2_7b_prithvi_300_tile_amendment.md](w2_7b_prithvi_300_tile_amendment.md) (registered 27 December 2026). 40,992 parcels, 599 ERA5 cells, 2017–2025; 95% intervals from 200 resamples of cells.

**Gate: FAIL**

| Condition | Estimate (95%) | Result |
|---|---|---|
| G1 strict artefact − half of L0's | +0.083 (+0.059 to +0.107) | fail |
| G2 strict noise twin − strict artefact | -0.046 (-0.075 to -0.019) | fail |
| G3 V1 correlation with L0 | +0.146 (+0.139 to +0.155) | pass (V1 and V2) |
| G3 V2 shock − non-shock | -0.868 (-0.934 to -0.811), negative in 7 of 7 regions | |
| G4 R2 and not R3 | R2 True, R3 False | pass |

Prithvi − AlphaEarth, strict artefact: +0.066 (+0.038 to +0.094).

## Rungs

| Index | pooled T1 | Anderson–Hsiao T1 | artefact | shuffled placebo | field identity |
|---|---|---|---|---|---|
| L0 indices | +0.157 | -0.016 | +0.174 (+0.162 to +0.188) | +0.056 | 0.17 |
| L1 AlphaEarth | +0.007 | -0.016 | +0.022 (+0.007 to +0.037) | -0.025 | 0.10 |
| L1 AlphaEarth, strict | +0.106 | +0.001 | +0.104 (+0.088 to +0.119) | +0.004 | 0.12 |
| L1-P Prithvi | +0.125 | -0.019 | +0.144 (+0.122 to +0.169) | -0.021 | 0.12 |
| **L1-Ps Prithvi, strict** | +0.197 | +0.027 | +0.170 (+0.145 to +0.196) | -0.044 | 0.10 |
| L1+P indices + Prithvi | +0.134 | -0.042 | +0.176 (+0.162 to +0.189) | +0.007 | 0.13 |
| L2 stack (AlphaEarth + Prithvi) | +0.040 | -0.005 | +0.045 (+0.030 to +0.059) | -0.043 | 0.09 |
| AlphaEarth, noise twin | +0.095 | -0.026 | +0.121 (+0.113 to +0.130) | +0.054 | 0.16 |
| Prithvi, noise twin | +0.104 | -0.021 | +0.125 (+0.116 to +0.132) | +0.063 | 0.16 |
| Prithvi strict, noise twin | +0.102 | -0.022 | +0.124 (+0.114 to +0.134) | +0.059 | 0.16 |
| indices + Prithvi, noise twin | +0.129 | -0.021 | +0.149 (+0.141 to +0.157) | +0.058 | 0.17 |
| stack, noise twin | +0.100 | -0.026 | +0.126 (+0.118 to +0.132) | +0.058 | 0.16 |

| Rung (registered rules, this sample) | R1 | R2 | R3 | verdict |
|---|---|---|---|---|
| L1-P Prithvi | False | True | False | no gain |
| **L1-Ps Prithvi, strict** | False | True | False | shortcut |
| L1+P indices + Prithvi | False | True | False | no gain |
| L2 stack (AlphaEarth + Prithvi) | True | True | False | helps |
| L1 AlphaEarth | True | True | False | helps |

## Validity of L1-P (registered construction)

- V1 +0.154 (+0.146 to +0.164): True. V2 -0.605 (-0.652 to -0.558): True. V3 artefact +0.144 against placebo median +0.162 (range +0.135 to +0.202): False. V4 +0.170: False.

## Secondary

- S1, one parcel per token (22,682 parcels): artefact L0 +0.176, L1-P +0.144, L1-Ps +0.161 (+0.142 to +0.185).
- S4, share of parcels with a missing value in some frame, by season: 2017 0.252, 2018 0.008, 2019 0.030, 2020 0.049, 2021 0.008, 2022 0.056, 2023 0.184, 2024 0.068, 2025 0.001.
