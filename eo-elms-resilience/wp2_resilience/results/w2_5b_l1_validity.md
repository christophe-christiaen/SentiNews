# W2-5b: is the AlphaEarth stress index (L1) a stress measure?

Run of [w2_5b_l1_validity_protocol.md](w2_5b_l1_validity_protocol.md) (registered 16 December 2026 before any run). Frame and L1 as W2-5; 95% intervals from 200 resamples of ERA5 cells.

| Check | Estimate | 95% interval | Passes |
|---|---|---|---|
| V1 corr(L1, L0), cell × season demeaned | +0.167 | +0.162 to +0.171 | yes |
| V1 (raw projection, before z-scoring) | +0.175 | +0.170 to +0.179 | — |
| V2 held-out shock − non-shock L1, 2021–2025 | -1.679 | -1.709 to -1.655 | yes (negative in 8 of 8 regions) |
| V3 L1 artefact against 21 placebo axes | L1 +0.004; placebo median +0.183 (range +0.013 to +0.267) | — | yes |
| V4 artefact, axis fitted on 2021–2025 | +0.106 (L1 +0.004, L0 +0.176) | +0.101 to +0.112 | no |

**Verdict for the Paper 1 ladder: stress measure, helps stands.**

## Placebo axes (V3)

| Axis | pooled T1 | Anderson–Hsiao T1 | artefact |
|---|---|---|---|
| random seed 100 | +0.259 | +0.076 | +0.183 |
| random seed 101 | +0.104 | -0.105 | +0.210 |
| random seed 102 | +0.023 | -0.092 | +0.115 |
| random seed 103 | +0.092 | -0.088 | +0.180 |
| random seed 104 | +0.123 | -0.096 | +0.219 |
| random seed 105 | +0.098 | -0.066 | +0.164 |
| random seed 106 | +0.373 | +0.151 | +0.223 |
| random seed 107 | +0.006 | -0.113 | +0.119 |
| random seed 108 | +0.266 | +0.019 | +0.247 |
| random seed 109 | +0.158 | -0.008 | +0.166 |
| random seed 110 | +0.188 | +0.057 | +0.131 |
| random seed 111 | +0.274 | +0.036 | +0.237 |
| random seed 112 | +0.182 | +0.003 | +0.179 |
| random seed 113 | +0.145 | -0.106 | +0.251 |
| random seed 114 | +0.243 | +0.023 | +0.221 |
| random seed 115 | +0.250 | +0.013 | +0.237 |
| random seed 116 | +0.060 | -0.103 | +0.163 |
| random seed 117 | +0.175 | -0.015 | +0.189 |
| random seed 118 | +0.147 | -0.031 | +0.178 |
| random seed 119 | +0.325 | +0.057 | +0.267 |
| permuted shock, seed 7 | +0.030 | +0.017 | +0.013 |

## V2 by region (2021–2025)

| Region | parcels | shock parcel-seasons | shock − non-shock L1 |
|---|---|---|---|
| East Midlands | 70,170 | 140,340 | -1.753 |
| East of England | 90,492 | 183,002 | -1.785 |
| London | 357 | 889 | -1.762 |
| North East | 18,425 | 39,573 | -1.414 |
| North West | 12,898 | 25,439 | -0.856 |
| South East | 44,680 | 103,450 | -1.755 |
| South West | 48,860 | 111,547 | -1.680 |
| West Midlands | 41,184 | 83,226 | -2.014 |
| Yorkshire and the Humber | 54,175 | 105,586 | -1.437 |

## Descriptive (no rule)

- Share clipped at ±6: L0 0.013, L1 0.007, L1 noise twin 0.007.
- Field normal-season SD of the projection (10/25/50/75/90th percentiles): 0.00351, 0.00502, 0.00703, 0.00944, 0.0118; SD over all parcel-seasons 0.00839.
- Lag-1 within-field correlation of the projection: -0.220.
- Share of parcel-seasons in shock: 2017 0.00, 2018 0.96, 2019 0.31, 2020 0.82, 2021 0.03, 2022 0.94, 2023 0.13, 2024 0.00, 2025 0.99.
- Reference (W2-5 code path): L0 artefact +0.176; L1 +0.004; L1 noise twin +0.125.
