# W3-Q for TerraMind and Clay: the control-signal battery

Run of [w3_q_new_models_battery_protocol.md](w3_q_new_models_battery_protocol.md) (registered 20 December 2026; run code recorded before running). TM: 3,000-positive sample (primary). Clay: 1,000-positive subsample, reported, not read. Parcel Holm intervals; 10 km block intervals in the JSON.

## TerraMind (primary)

### Part 0 · I* and calibration (controls against never-treated land, limit ±0.02)

| Family | Comparison | N | TM | N+TM |
|---|---|---|---|---|
| Buffer strips (control) | A | +0.004 | +0.012 | +0.005 |
| Cover crops | B | +0.055 | +0.022 | +0.015 |
| Grassland options | B | +0.071 | +0.045 | +0.064 |
| Herbal leys | B | +0.169 | +0.123 | +0.155 |
| In-field flower and bird-food plots | B | +0.103 | +0.058 | +0.093 |
| Management only (control) | A | +0.018 | +0.007 | +0.013 |
| Margins and corners | B | +0.005 | +0.003 | +0.013 |
| No-till | B | +0.117 | +0.032 | +0.090 |

Calibration: N **passes**; TM **passes**; N+TM **passes**.

### Part 1 · ΔAI over the indices (comparison B)

| Option | N+TM ΔAI (Holm interval) |
|---|---|
| Herbal leys | -0.015 (-0.028 to -0.002) |
| Cover crops | -0.040 (-0.061 to -0.021) |
| No-till | -0.027 (-0.040 to -0.014) |
| In-field flower and bird-food plots | -0.010 (-0.030 to +0.009) |
| Margins and corners | +0.008 (-0.013 to +0.028) |
| Grassland options | -0.007 (-0.019 to +0.003) |

### Part 2 · W3-K inside the sample (clean buffer strips: 2,008; sanity I*(N) -0.005: passes)

Within-sample control ΔAI: N+TM +0.024 (-0.001 to +0.048).

| Option | N+TM K (Holm interval) |
|---|---|
| Herbal leys | -0.038 (-0.065 to -0.009) |
| Cover crops | -0.064 (-0.098 to -0.035) |
| No-till | -0.051 (-0.078 to -0.023) |
| In-field flower and bird-food plots | -0.034 (-0.065 to -0.002) |
| Margins and corners | -0.016 (-0.048 to +0.016) |
| Grassland options | -0.031 (-0.058 to -0.004) |

### Part 3 · Where the control signal comes from (only if calibration fails)

- TM: not run: passes calibration

## Clay (secondary, not read)

### Part 0 · I* and calibration (controls against never-treated land, limit ±0.02)

| Family | Comparison | N | Clay | N+Clay | TM | N+TM |
|---|---|---|---|---|---|---|
| Buffer strips (control) | A | -0.031 | -0.006 | -0.006 | -0.004 | -0.000 |
| Cover crops | B | +0.028 | +0.019 | +0.039 | +0.022 | +0.009 |
| Grassland options | B | +0.092 | +0.006 | +0.054 | +0.015 | +0.052 |
| Herbal leys | B | +0.166 | +0.125 | +0.152 | +0.119 | +0.136 |
| In-field flower and bird-food plots | B | +0.110 | +0.076 | +0.131 | +0.054 | +0.118 |
| Management only (control) | A | +0.002 | +0.014 | +0.003 | +0.021 | -0.003 |
| Margins and corners | B | -0.000 | +0.008 | -0.010 | +0.004 | +0.012 |
| No-till | B | +0.116 | +0.027 | +0.083 | +0.044 | +0.087 |

Calibration: N **fails**; Clay **passes**; N+Clay **passes**; TM **fails**; N+TM **passes**.

### Part 1 · ΔAI over the indices (comparison B)

| Option | N+Clay ΔAI (Holm interval) | N+TM ΔAI (Holm interval) |
|---|---|---|
| Herbal leys | -0.014 (-0.037 to +0.009) | -0.030 (-0.057 to -0.005) |
| Cover crops | +0.011 (-0.023 to +0.046) | -0.019 (-0.055 to +0.017) |
| No-till | -0.033 (-0.061 to -0.008) | -0.028 (-0.050 to -0.007) |
| In-field flower and bird-food plots | +0.021 (-0.013 to +0.056) | +0.008 (-0.022 to +0.042) |
| Margins and corners | -0.009 (-0.043 to +0.024) | +0.012 (-0.027 to +0.049) |
| Grassland options | -0.038 (-0.057 to -0.018) | -0.040 (-0.058 to -0.021) |

### Part 2 · W3-K inside the sample (clean buffer strips: 674; sanity I*(N) -0.047: fails, uninformative)

Within-sample control ΔAI: N+Clay +0.046 (+0.005 to +0.088); N+TM +0.052 (+0.005 to +0.097).

| Option | N+Clay K (Holm interval) | N+TM K (Holm interval) |
|---|---|---|
| Herbal leys | -0.061 (-0.109 to -0.011) | -0.082 (-0.130 to -0.029) |
| Cover crops | -0.035 (-0.091 to +0.017) | -0.071 (-0.134 to -0.012) |
| No-till | -0.079 (-0.127 to -0.032) | -0.080 (-0.131 to -0.029) |
| In-field flower and bird-food plots | -0.025 (-0.080 to +0.027) | -0.043 (-0.099 to +0.018) |
| Margins and corners | -0.056 (-0.118 to +0.001) | -0.039 (-0.092 to +0.009) |
| Grassland options | -0.084 (-0.137 to -0.031) | -0.091 (-0.135 to -0.045) |

### Part 3 · Where the control signal comes from (only if calibration fails)

- Clay: not run: passes calibration
- TM T1 Buffer strips (control): kept 0.75 (read); crop-matched I* N +0.000, TM -0.004, N+TM +0.004
- TM T1 Management only (control): kept 0.72 (read); crop-matched I* N -0.023, TM -0.001, N+TM -0.017
- TM T3 (fake labels, 1,884 never-treated fields): N +0.003 (within +/-0.02), TM +0.005 (within +/-0.02), N+TM +0.002 (within +/-0.02)

## Context test (descriptive): chip model against point model on the same control parcels

| Control | n | TM | Presto | N+TM | N+Presto |
|---|---|---|---|---|---|
| Buffer strips (control) | 6,000 | +0.012 | -0.003 | +0.005 | +0.000 |
| Management only (control) | 6,000 | +0.007 | +0.041 | +0.013 | +0.019 |
