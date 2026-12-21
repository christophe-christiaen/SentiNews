# W3-K: does the AI gain on an option exceed the AI gain on a control in the same comparison?

Run of [w3_k_gain_over_control_protocol.md](w3_k_gain_over_control_protocol.md) (registered 20 December 2026 before any statistic). Comparison B (management-only scheme land). Within-B control: clean buffer strips. K = ΔAI(option) − ΔAI(control). Holm across the five additions; 10 km block intervals in the JSON.

## Within-B control

| Control | fields | I*(N) | ΔAI AlphaEarth (Holm interval) | ΔAI TESSERA (Holm interval) | ΔAI Presto (Holm interval) | ΔAI OE13 (Holm interval) | ΔAI STACK (Holm interval) |
|---|---|---|---|---|---|---|---|
| clean | 10,113 | -0.001 | -0.006 (-0.018 to +0.007) | -0.002 (-0.014 to +0.009) | -0.000 (-0.011 to +0.009) | +0.004 (-0.008 to +0.016) | -0.003 (-0.015 to +0.009) |
| any_code | 15,000 | -0.001 | +0.002 (-0.006 to +0.010) | +0.005 (-0.004 to +0.014) | +0.003 (-0.006 to +0.011) | -0.000 (-0.008 to +0.008) | +0.009 (-0.001 to +0.020) |

- Sanity (I*(N) on the clean control within ±0.02): **passes** (-0.001).
- AlphaEarth: within-B control **passes** (interval includes zero)
- TESSERA: within-B control **passes** (interval includes zero)
- Presto: within-B control **passes** (interval includes zero)
- OE13: within-B control **passes** (interval includes zero)
- STACK: within-B control **passes** (interval includes zero)

## K by option (primary: clean control)

| Option | I*(N) | AlphaEarth: ΔAI → K (Holm interval) | TESSERA: ΔAI → K (Holm interval) | Presto: ΔAI → K (Holm interval) | OE13: ΔAI → K (Holm interval) | STACK: ΔAI → K (Holm interval) |
|---|---|---|---|---|---|---|
| Herbal leys | +0.170 | +0.018 → **+0.024** (+0.009 to +0.038) | +0.016 → **+0.019** (+0.005 to +0.035) | +0.004 → +0.005 (-0.009 to +0.018) | +0.007 → +0.003 (-0.009 to +0.015) | +0.013 → **+0.016** (+0.000 to +0.031) |
| Cover crops | +0.056 | +0.023 → **+0.029** (+0.013 to +0.046) | +0.034 → **+0.036** (+0.019 to +0.052) | +0.006 → +0.006 (-0.009 to +0.021) | +0.006 → +0.002 (-0.011 to +0.014) | +0.031 → **+0.034** (+0.017 to +0.051) |
| No-till | +0.094 | +0.006 → +0.012 (-0.003 to +0.028) | +0.013 → **+0.016** (+0.001 to +0.033) | +0.006 → +0.007 (-0.006 to +0.023) | +0.002 → -0.002 (-0.014 to +0.010) | +0.008 → +0.011 (-0.005 to +0.026) |
| In-field flower and bird-food plots | +0.078 | +0.012 → **+0.018** (+0.004 to +0.034) | +0.019 → **+0.022** (+0.006 to +0.037) | +0.005 → +0.005 (-0.006 to +0.018) | +0.020 → **+0.016** (+0.002 to +0.031) | +0.023 → **+0.026** (+0.009 to +0.042) |
| Margins and corners | +0.008 | -0.003 → +0.003 (-0.011 to +0.017) | -0.002 → -0.000 (-0.012 to +0.013) | +0.005 → +0.005 (-0.010 to +0.023) | -0.001 → -0.005 (-0.021 to +0.010) | +0.006 → +0.010 (-0.008 to +0.026) |
| Grassland options | +0.069 | +0.001 → +0.007 (-0.011 to +0.023) | +0.008 → +0.010 (-0.007 to +0.030) | -0.002 → -0.001 (-0.016 to +0.013) | -0.004 → -0.007 (-0.025 to +0.010) | -0.002 → +0.002 (-0.015 to +0.019) |

**AI gain beyond the control (K interval above zero and K ≥ +0.01):** Herbal leys: AlphaEarth (K +0.024); Herbal leys: TESSERA (K +0.019); Herbal leys: STACK (K +0.016); Cover crops: AlphaEarth (K +0.029); Cover crops: TESSERA (K +0.036); Cover crops: STACK (K +0.034); No-till: TESSERA (K +0.016); In-field flower and bird-food plots: AlphaEarth (K +0.018); In-field flower and bird-food plots: TESSERA (K +0.022); In-field flower and bird-food plots: OE13 (K +0.016); In-field flower and bird-food plots: STACK (K +0.026).

## Secondary: control = all buffer strips (any code)

| Option | K AlphaEarth (Holm interval) | K TESSERA (Holm interval) | K Presto (Holm interval) | K OE13 (Holm interval) | K STACK (Holm interval) |
|---|---|---|---|---|---|
| Herbal leys | +0.016 (+0.001 to +0.029) | +0.011 (-0.002 to +0.024) | +0.002 (-0.008 to +0.012) | +0.007 (-0.006 to +0.019) | +0.003 (-0.009 to +0.017) |
| Cover crops | +0.021 (+0.006 to +0.034) | +0.028 (+0.015 to +0.042) | +0.003 (-0.008 to +0.013) | +0.006 (-0.007 to +0.018) | +0.021 (+0.007 to +0.034) |
| No-till | +0.004 (-0.008 to +0.016) | +0.008 (-0.005 to +0.022) | +0.004 (-0.008 to +0.015) | +0.002 (-0.010 to +0.013) | -0.002 (-0.012 to +0.010) |
| In-field flower and bird-food plots | +0.010 (-0.002 to +0.021) | +0.014 (+0.001 to +0.028) | +0.002 (-0.007 to +0.012) | +0.020 (+0.007 to +0.034) | +0.013 (+0.000 to +0.026) |
| Margins and corners | -0.004 (-0.017 to +0.009) | -0.008 (-0.021 to +0.007) | +0.002 (-0.009 to +0.015) | -0.001 (-0.012 to +0.010) | -0.003 (-0.016 to +0.010) |
| Grassland options | -0.001 (-0.013 to +0.011) | +0.003 (-0.011 to +0.017) | -0.004 (-0.019 to +0.012) | -0.004 (-0.021 to +0.011) | -0.011 (-0.028 to +0.005) |

Shared management-only reference fields (share of the option sample's reference also in the clean control sample): Herbal leys 0.39; Cover crops 0.42; No-till 0.46; In-field flower and bird-food plots 0.43; Margins and corners 0.47; Grassland options 0.42.
