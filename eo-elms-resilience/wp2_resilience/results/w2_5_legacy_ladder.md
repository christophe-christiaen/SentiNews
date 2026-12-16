# W2-5: the geostack ladder on the drought-legacy task

Run of [w2_5_legacy_ladder_protocol.md](w2_5_legacy_ladder_protocol.md) (registered 15 December 2026 before any run). 381,400 cereal parcels, seasons 2017–2025, field normal 2017–2020. T1 = S_t on S_t−1 with cell × season effects; 95% intervals from 200 resamples of ERA5 cells. Closed-form value with no carry-over (n = 4, T = 9): +0.125.

| Rung | coverage | pooled T1 | Anderson–Hsiao T1 | artefact (pooled − AH) | shuffled placebo | field identity |
|---|---|---|---|---|---|---|
| L0 indices | 0.999 | +0.156 (+0.152 to +0.161) | -0.020 (-0.024 to -0.015) | +0.176 (+0.172 to +0.180) | +0.058 (+0.056 to +0.060) | 0.17 |
| L1 AlphaEarth | 1.000 | -0.003 (-0.007 to +0.002) | -0.007 (-0.012 to -0.000) | +0.004 (-0.002 to +0.010) | -0.028 (-0.030 to -0.026) | 0.09 |
| L1+ indices + AlphaEarth | 0.999 | +0.104 (+0.100 to +0.107) | +0.019 (+0.015 to +0.024) | +0.084 (+0.081 to +0.088) | +0.005 (+0.004 to +0.007) | 0.12 |
| L3a cloud hand-off | 1.000 | +0.078 (+0.072 to +0.084) | +0.014 (+0.009 to +0.019) | +0.065 (+0.057 to +0.071) | +0.010 (+0.008 to +0.013) | 0.13 |
| L1 AlphaEarth, noise twin | 1.000 | +0.103 (+0.101 to +0.105) | -0.022 (-0.025 to -0.019) | +0.125 (+0.122 to +0.128) | +0.060 (+0.059 to +0.062) | 0.16 |
| L1+ indices + AlphaEarth, noise twin | 0.999 | +0.126 (+0.124 to +0.129) | -0.021 (-0.024 to -0.019) | +0.148 (+0.145 to +0.150) | +0.058 (+0.057 to +0.060) | 0.17 |
| L3a cloud hand-off, noise twin | 1.000 | +0.100 (+0.097 to +0.103) | +0.016 (+0.011 to +0.019) | +0.084 (+0.079 to +0.089) | +0.041 (+0.040 to +0.043) | 0.15 |

## Readings (rules fixed in advance)

| Rung | R1 reduces artefact (L0 − rung, 95%) | below noise twin (twin − rung, 95%) | R2 same within-field answer | R3 more field identity (rung − L0 placebo, 95%) | verdict |
|---|---|---|---|---|---|
| L1 AlphaEarth | yes (+0.166 to +0.178) | +0.116 to +0.127 | yes | no (-0.089 to -0.083) | **helps** |
| L1+ indices + AlphaEarth | yes (+0.088 to +0.095) | +0.059 to +0.067 | yes | no (-0.054 to -0.051) | **helps** |
| L3a cloud hand-off | yes (+0.105 to +0.119) | +0.015 to +0.025 | yes | no (-0.051 to -0.044) | **helps** |

R1: rung artefact at most half of L0's, the interval of the reduction above zero, and (amendment of 16 December) the interval of (noise twin − rung) above zero. R2: Anderson–Hsiao within 0.05 of L0's. R3: shuffled-season placebo above L0's (interval above zero). Verdict: helps = R1 and R2 and not R3; shortcut = R3, or R1 failing with a larger pooled T1 than L0; no gain otherwise.
