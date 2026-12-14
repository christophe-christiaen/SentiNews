# W3-Z agentic geo, Step 0: is there anything to hand off?

Registered in [w3_z_agentic_geo_protocol.md](w3_z_agentic_geo_protocol.md) on 14 December 2026, before it ran. Cached out-of-fold predictions of the registered runs; no model refitted. Options against management-only land (B), controls against never-treated land (A). Ranks within each model; the ceiling picks one model per field **using labels**, so it is an upper bound, and its inflation is measured on the two controls.

| Family | comp. | fields | I* N | I* best single | ceiling I* | headroom over N | excess over controls | median Jaccard of misses | median Spearman |
|---|---|---|---|---|---|---|---|---|---|
| Herbal leys | B | 15,870 | +0.170 | +0.190 (TESSERA) | +0.252 | +0.081 | -0.055 | 0.59 | 0.81 |
| Cover crops | B | 30,000 | +0.056 | +0.087 (TESSERA) | +0.281 | +0.226 | +0.089 | 0.29 | 0.46 |
| No-till | B | 15,540 | +0.094 | +0.100 (TESSERA) | +0.196 | +0.102 | -0.034 | 0.38 | 0.67 |
| In-field flower and bird-food plots | B | 30,000 | +0.078 | +0.104 (TESSERA) | +0.308 | +0.231 | +0.094 | 0.33 | 0.59 |
| Margins and corners | B | 30,000 | +0.008 | +0.009 (Presto) | +0.234 | +0.226 | +0.090 | 0.28 | 0.42 |
| Grassland options | B | 6,662 | +0.069 | +0.082 (TESSERA) | +0.155 | +0.085 | -0.051 | 0.56 | 0.80 |
| Buffer strips (control) | A | 30,000 | +0.008 | +0.020 (TESSERA) | +0.131 | +0.123 | -0.014 | 0.34 | 0.64 |
| Management only (control) | A | 30,000 | +0.015 | +0.034 (TESSERA) | +0.165 | +0.150 | +0.014 | 0.32 | 0.60 |

Null headroom (mean of the two controls): +0.136. Option families with excess headroom ≥ 0.02: 3 of 6. Median pairwise Jaccard of misses over option families: 0.36.

**Go/stop (fixed in advance): GO — Steps 1–3 may be designed.**

## Pairwise overlap of misses (Jaccard, option families pooled: median)

| Pair | median Jaccard | median Spearman |
|---|---|---|
| N | AlphaEarth | 0.34 | 0.61 |
| N | TESSERA | 0.39 | 0.68 |
| N | Presto | 0.38 | 0.65 |
| N | OlmoEarth v1.3 | 0.35 | 0.62 |
| AlphaEarth | TESSERA | 0.38 | 0.67 |
| AlphaEarth | Presto | 0.35 | 0.61 |
| AlphaEarth | OlmoEarth v1.3 | 0.34 | 0.62 |
| TESSERA | Presto | 0.37 | 0.65 |
| TESSERA | OlmoEarth v1.3 | 0.37 | 0.66 |
| Presto | OlmoEarth v1.3 | 0.34 | 0.60 |

Descriptive; no intervals. Includes OlmoEarth v1.3 Embeddings by Ai2 (Source Cooperative), used under the OlmoEarth Artifact License (no military or extractive uses).
