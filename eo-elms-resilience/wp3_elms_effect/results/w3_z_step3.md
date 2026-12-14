# W3-Z agentic geo, Step 3: does the hand-off beat N?

Registered design ([w3_z_step2_design_draft.md](w3_z_step2_design_draft.md)) and implementation (record of 14 December 2026 in [w3_z_agentic_geo_protocol.md](w3_z_agentic_geo_protocol.md)), both fixed before scoring. Hand-off: N, then TESSERA, then OlmoEarth v1.3, then abstain; learned gate beside. All scores isotonic-calibrated within training regions; N is calibrated the same way. Abstained fields count as chance.

## Calibration (controls against never-treated land, I*; must be within ±0.02)

| | Buffer strips | Management only | passes |
|---|---|---|---|
| N | +0.009 | +0.015 | yes |
| hand-off | +0.010 | +0.019 | yes |
| gate | +0.016 | +0.019 | yes |

## Option families (comparison B)

| Family | coverage N / hand-off / gate | I* N | I* hand-off | Δ hand-off (Holm interval) | I* gate | Δ gate (Holm interval) | invariance N / hand-off / gate | I* STACK | R1 / R2 hand-off | R1 / R2 gate | R3 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Herbal leys | 1.000 / 1.000 / 1.000 | +0.172 | +0.178 | +0.006 (+0.000 to +0.010) | +0.194 | +0.021 (+0.010 to +0.032) | 0.014 / 0.021 / 0.029 | +0.184 | yes / no | yes / no | no |
| Cover crops | 1.000 / 1.000 / 1.000 | +0.056 | +0.059 | +0.003 (-0.002 to +0.008) | +0.084 | +0.028 (+0.016 to +0.040) | 0.008 / 0.010 / 0.023 | +0.089 | no / no | yes / no | no |
| No-till | 1.000 / 1.000 / 1.000 | +0.092 | +0.091 | -0.001 (-0.005 to +0.004) | +0.095 | +0.003 (-0.007 to +0.013) | 0.015 / 0.016 / 0.022 | +0.097 | no / no | no / no | no |
| In-field flower and bird-food plots | 1.000 / 1.000 / 1.000 | +0.079 | +0.083 | +0.004 (-0.000 to +0.009) | +0.093 | +0.014 (+0.004 to +0.025) | 0.014 / 0.011 / 0.016 | +0.103 | no / no | yes / no | no |
| Margins and corners | 1.000 / 1.000 / 1.000 | +0.006 | +0.009 | +0.003 (-0.002 to +0.006) | +0.005 | -0.002 (-0.011 to +0.007) | 0.011 / 0.010 / 0.017 | +0.010 | no / no | no / no | no |
| Grassland options | 1.000 / 1.000 / 1.000 | +0.070 | +0.071 | +0.001 (-0.004 to +0.006) | +0.069 | -0.000 (-0.013 to +0.010) | 0.022 / 0.026 / 0.015 | +0.072 | no / no | no / no | no |

10 km block intervals (Holm): Herbal leys: hand-off -0.000 to +0.012, gate +0.008 to +0.034; Cover crops: hand-off -0.003 to +0.008, gate +0.015 to +0.042; No-till: hand-off -0.007 to +0.005, gate -0.011 to +0.017; In-field flower and bird-food plots: hand-off -0.000 to +0.010, gate +0.003 to +0.027; Margins and corners: hand-off -0.002 to +0.007, gate -0.011 to +0.009; Grassland options: hand-off -0.004 to +0.007, gate -0.013 to +0.013.

## Routing (share of fields, comparison B; controls A)

| Family | hand-off: N / TESSERA / OlmoEarth / abstain | gate: N / TESSERA / OlmoEarth / abstain | I* raw N (answered) |
|---|---|---|---|
| Herbal leys (B) | 0.814 / 0.173 / 0.012 / 0.000 | 0.000 / 0.976 / 0.024 / 0.000 | +0.170 |
| Cover crops (B) | 0.839 / 0.154 / 0.007 / 0.000 | 0.001 / 0.939 / 0.059 / 0.000 | +0.056 |
| No-till (B) | 0.833 / 0.160 / 0.007 / 0.000 | 0.004 / 0.956 / 0.041 / 0.000 | +0.094 |
| In-field flower and bird-food plots (B) | 0.847 / 0.147 / 0.006 / 0.000 | 0.000 / 0.693 / 0.307 / 0.000 | +0.078 |
| Margins and corners (B) | 0.860 / 0.135 / 0.005 / 0.000 | 0.000 / 0.004 / 0.996 / 0.000 | +0.008 |
| Grassland options (B) | 0.851 / 0.144 / 0.006 / 0.000 | 0.022 / 0.038 / 0.939 / 0.000 | +0.069 |
| Buffer strips (control) (A) | 0.854 / 0.139 / 0.007 / 0.000 | 0.000 / 0.001 / 0.999 / 0.000 | +0.008 |
| Management only (control) (A) | 0.850 / 0.143 / 0.007 / 0.000 | 0.018 / 0.108 / 0.875 / 0.000 | +0.015 |

R1: Holm interval above zero, calibration and invariance pass. R2: coverage above N, answered-field I* not more than 0.01 below N, calibration passes. R3: the rule passes R1 or R2 and the gate does not. R4: STACK column (STACK already fails calibration). Includes OlmoEarth v1.3 Embeddings by Ai2 (Source Cooperative), used under the OlmoEarth Artifact License (no military or extractive uses).
