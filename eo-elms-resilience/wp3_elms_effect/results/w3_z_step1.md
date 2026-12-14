# W3-Z agentic geo, Step 1: competence signals (inputs only)

Registered in [w3_z_agentic_geo_protocol.md](w3_z_agentic_geo_protocol.md) (record of 14 December 2026) before it ran. 114,327 fields (union of the registered W3-4 samples); no label, score or outcome read.

## Data signals

| Period | S2 clear obs (5%/25%/50%/75%) | share < 5 clear | S2 half-months with none | S1 scenes (median) | S1 half-months with none | no S2 / no S1 data |
|---|---|---|---|---|---|---|
| pre | 8 / 16 / 19 / 38 | 0.0% | 22.7% | 250 | 0.0% | 0.0% / 0.0% |
| y2020 | 12 / 20 / 26 / 43 | 0.0% | 16.3% | 220 | 0.0% | 0.0% / 0.0% |
| post | 15 / 28 / 33 / 66 | 0.0% | 11.1% | 153 | 0.0% | 0.0% / 0.0% |

## Out of range (share of fields beyond the 99th percentile of other regions)

| Period | N | AlphaEarth | TESSERA | Presto | OlmoEarth v1.3 |
|---|---|---|---|---|---|
| pre | 0.6% | 1.1% | 1.1% | 1.1% | 1.1% |
| y2020 | 0.1% | 1.1% | 1.2% | 1.0% | 1.1% |
| post | 0.2% | 0.8% | 1.1% | 1.1% | 0.9% |

Rank correlation of the models' out-of-range percentiles, post period (low = models are unsure about different fields):

|                |    N |   AlphaEarth |   TESSERA |   Presto |   OlmoEarth v1.3 |
|:---------------|-----:|-------------:|----------:|---------:|-----------------:|
| N              | 1    |         0.38 |      0.41 |     0.33 |             0.22 |
| AlphaEarth     | 0.38 |         1    |      0.33 |     0.47 |             0.51 |
| TESSERA        | 0.41 |         0.33 |      1    |     0.1  |             0.23 |
| Presto         | 0.33 |         0.47 |      0.1  |     1    |             0.42 |
| OlmoEarth v1.3 | 0.22 |         0.51 |      0.23 |     0.42 |             1    |

## Season fit (declared)

| Model | inputs see |
|---|---|
| N | Sentinel-2 March–August; Sentinel-1 whole farm season (October–September) |
| AlphaEarth | calendar year (January–December), annual embedding |
| TESSERA | calendar year, annual embedding from Sentinel-1 and -2 time series |
| Presto | farm season October–September, monthly inputs (sees winter) |
| OlmoEarth v1.3 | calendar year, twelve 30-day mosaics of Sentinel-1, -2 and Landsat |

Geometry: no field outlines in the project data and all current models are point-based; added with TerraMind/Clay. Includes OlmoEarth v1.3 Embeddings by Ai2 (Source Cooperative), used under the OlmoEarth Artifact License (no military or extractive uses).
