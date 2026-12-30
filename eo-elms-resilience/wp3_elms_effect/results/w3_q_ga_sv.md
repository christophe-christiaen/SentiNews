# W3-Q for Galileo and the task-trained model: the control-signal battery

Run of [w3_q_new_models_battery_protocol.md](w3_q_new_models_battery_protocol.md) (registered 20 December 2026; run code recorded before running). Both models, alone and with N, fail the never-treated calibration in [W3-L](w3_l.md). Parcel Holm intervals; 10 km block intervals in the JSON.

## Part 2 · Does the gain exceed the gain on a control in the same comparison?

Clean buffer strips: 10,113; sanity I*(N) -0.001: passes. Control ΔAI: N + Galileo +0.001 (-0.011 to +0.013); N + task-trained +0.003 (-0.012 to +0.018). Holm over seven additions.

| Option | N + Galileo: ΔAI → K (Holm interval) | 10 km blocks | N + task-trained: ΔAI → K (Holm interval) | 10 km blocks |
|---|---|---|---|---|
| Herbal leys | +0.001 → -0.000 (-0.013 to +0.011) | -0.014 to +0.012 | +0.018 → +0.015 (-0.002 to +0.034) | -0.007 to +0.036 |
| Cover crops | +0.003 → +0.001 (-0.012 to +0.015) | -0.013 to +0.015 | +0.020 → +0.017 (-0.001 to +0.036) | -0.002 to +0.041 |
| No-till | +0.011 → +0.009 (-0.007 to +0.025) | -0.009 to +0.028 | +0.006 → +0.002 (-0.013 to +0.019) | -0.017 to +0.023 |
| In-field flower and bird-food plots | +0.001 → -0.000 (-0.013 to +0.013) | -0.013 to +0.013 | +0.017 → +0.014 (-0.003 to +0.031) | -0.005 to +0.035 |
| Margins and corners | +0.003 → +0.002 (-0.014 to +0.017) | -0.014 to +0.018 | -0.003 → -0.006 (-0.026 to +0.012) | -0.027 to +0.015 |
| Grassland options | -0.008 → -0.009 (-0.029 to +0.009) | -0.031 to +0.010 | -0.007 → -0.010 (-0.030 to +0.010) | -0.033 to +0.012 |

**Gain beyond the control (K interval above zero and K ≥ +0.01):** none. Neither product passes the never-treated calibration, so none is read as "AI helps detect that option" (Part 4).

| Option (secondary: all buffer strips) | K N + Galileo | K N + task-trained |
|---|---|---|
| Herbal leys | +0.004 (-0.009 to +0.017) | +0.015 (-0.002 to +0.030) |
| Cover crops | +0.005 (-0.007 to +0.018) | +0.018 (+0.001 to +0.034) |
| No-till | +0.013 (+0.001 to +0.028) | +0.003 (-0.012 to +0.017) |
| In-field flower and bird-food plots | +0.004 (-0.007 to +0.016) | +0.015 (+0.000 to +0.029) |
| Margins and corners | +0.006 (-0.008 to +0.021) | -0.006 (-0.022 to +0.008) |
| Grassland options | -0.005 (-0.020 to +0.012) | -0.010 (-0.030 to +0.007) |

## Part 3 · T1: is it crop?

| Control | kept | N: unmatched → matched | Galileo: unmatched → matched | N + Galileo: unmatched → matched | task-trained: unmatched → matched | N + task-trained: unmatched → matched |
|---|---|---|---|---|---|---|
| Buffer strips (control) | 0.859 | +0.008 → +0.011 | +0.014 → +0.019 | +0.015 → +0.018 | +0.017 → +0.021 | +0.021 → +0.019 |
| Management only (control) | 0.885 | +0.015 → +0.019 | +0.021 → +0.024 | +0.021 → +0.021 | +0.031 → +0.029 | +0.029 → +0.032 |

N sanity: within ±0.02. Galileo: **B not supported**; N + Galileo: **B not supported**; task-trained: **B not supported**; N + task-trained: **B not supported**.

## Part 3 · T3: fake labels on never-treated land

| Product | mean I* over 20 assignments (Holm interval) | reading |
|---|---|---|
| N | +0.000 (-0.003 to +0.003) | within +/-0.02 |
| Galileo | -0.001 (-0.004 to +0.002) | within +/-0.02 |
| N + Galileo | +0.000 (-0.002 to +0.003) | within +/-0.02 |
| task-trained | -0.004 (-0.006 to -0.001) | within +/-0.02 |
| N + task-trained | -0.004 (-0.007 to -0.000) | within +/-0.02 |

## Context test (descriptive): chip model against point models, same control parcels

| Control | n | TM | Presto | Galileo | N+TM | N+Presto | N+GA |
|---|---|---|---|---|---|---|---|
| Buffer strips (control) | 6,000 | +0.012 | -0.003 | +0.008 | +0.005 | +0.000 | +0.010 |
| Management only (control) | 6,000 | +0.007 | +0.041 | +0.017 | +0.013 | +0.019 | +0.023 |
