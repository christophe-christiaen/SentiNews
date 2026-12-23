# W3-L · Galileo (GA) and a task-trained model (SV) as L1 rungs for option detection

Protocol: [w3_l_galileo_supervised_protocol.md](w3_l_galileo_supervised_protocol.md) (registered 18 December 2026; code registered 19 December 2026 before any GA or SV statistic). Frame of the registered ΔAI run; Holm within each family over six embeddings.

Sample parcels 114,327; GA complete vectors: pre 114,327, y2020 114,327, post 114,327.

## Calibration (controls against never-treated land, I*)

| Product | Buffer strips | Management only | passes ±0.02 |
|---|---|---|---|
| GA | +0.014 | +0.021 | no |
| SV | +0.017 | +0.031 | no |
| N | +0.008 | +0.015 | yes |
| N+GA | +0.015 | +0.021 | no |
| N+SV | +0.021 | +0.029 | no |

**SV reading:** trained model also in the trap. Mean training-fold AUC (pre+post): Herbal leys 0.867; Cover crops 0.732; No-till 0.861; In-field flower and bird-food plots 0.737; Margins and corners 0.674; Grassland options 0.850.

## I* alone and ΔAI by family (comparison B)

| Family | I*(N) | I*(GA) [95%] | I*(SV) [95%] | ΔAI(GA) Holm interval | ΔAI(SV) Holm interval | Reading GA | Reading SV |
|---|---|---|---|---|---|---|---|
| Herbal leys | +0.170 | +0.167 [+0.159, +0.177] | +0.190 [+0.181, +0.198] | +0.001 (-0.006 to +0.008) | +0.018 (+0.008 to +0.029) | adds nothing shown | interval above zero, but fails calibration or invariance |
| Cover crops | +0.056 | +0.062 [+0.054, +0.069] | +0.075 [+0.069, +0.082] | +0.003 (-0.005 to +0.010) | +0.020 (+0.009 to +0.032) | adds nothing shown | interval above zero, but fails calibration or invariance |
| No-till | +0.094 | +0.092 [+0.083, +0.101] | +0.086 [+0.079, +0.093] | +0.011 (+0.001 to +0.020) | +0.006 (-0.003 to +0.014) | interval above zero, but fails calibration or invariance | adds nothing shown |
| In-field flower and bird-food plots | +0.078 | +0.073 [+0.066, +0.081] | +0.088 [+0.081, +0.096] | +0.001 (-0.006 to +0.008) | +0.017 (+0.007 to +0.027) | adds nothing shown | interval above zero, but fails calibration or invariance |
| Margins and corners | +0.008 | +0.007 [+0.001, +0.014] | +0.009 [+0.003, +0.015] | +0.003 (-0.008 to +0.014) | -0.003 (-0.014 to +0.007) | adds nothing shown | adds nothing shown |
| Grassland options | +0.069 | +0.058 [+0.046, +0.069] | +0.069 [+0.059, +0.079] | -0.008 (-0.021 to +0.005) | -0.007 (-0.020 to +0.005) | adds nothing shown | adds nothing shown |

## Router extension (N → TESSERA → OlmoEarth v1.3 → GA → SV → abstain)

Controls on the check half: Buffer strips (control) -0.000 (W3-R -0.001); Management only (control) +0.007 (W3-R +0.006) → calibrated. Regions admitting GA: North East, South West, West Midlands; SV: West Midlands.

| Family | coverage (W3-R → extended) | I* W3-R | I* extended | difference, Holm interval | 10 km Holm interval | adds |
|---|---|---|---|---|---|---|
| Herbal leys | 0.673 → 0.852 | +0.143 | +0.165 | +0.022 (+0.016 to +0.027) | +0.013 to +0.032 | **yes** |
| Cover crops | 0.648 → 0.775 | +0.036 | +0.041 | +0.006 (+0.002 to +0.010) | +0.001 to +0.011 | **yes** |
| No-till | 0.672 → 0.762 | +0.072 | +0.082 | +0.010 (+0.006 to +0.014) | +0.005 to +0.016 | **yes** |
| In-field flower and bird-food plots | 0.651 → 0.748 | +0.060 | +0.063 | +0.003 (-0.000 to +0.006) | -0.001 to +0.007 | no |
| Margins and corners | 0.588 → 0.663 | -0.001 | -0.001 | +0.000 (-0.002 to +0.003) | -0.003 to +0.003 | no |
| Grassland options | 0.665 → 0.762 | +0.060 | +0.062 | +0.002 (-0.003 to +0.008) | -0.004 to +0.009 | no |

## Fresh samples (W3-Z2)

N + GA controls: +0.007, +0.018; N + SV controls: -0.001, +0.024.
Confirmations (only where the original samples show a gain): Cover crops: not confirmed.
