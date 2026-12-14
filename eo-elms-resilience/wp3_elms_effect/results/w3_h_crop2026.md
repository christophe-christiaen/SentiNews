# W3-H 2026: crop labels from Sentinel-2 (CROME 2026 not yet published)

Registered in [w3_h_harvest_protocol.md](w3_h_harvest_protocol.md) (record of 14 December 2026) before training. Gradient boosting on March–August NDVI/NDRE/NDMI plus the previous-year CROME crop; trained 2017–2024, tested on CROME 2025; a crop is used for 2026 only if precision and recall are both ≥ 0.90. Labels are provisional until CROME 2026.

| Crop | precision 2025 | recall 2025 | fields 2025 | gate |
|---|---|---|---|---|
| wheat | 0.918 | 0.870 | 145,254 | fails |
| winter barley | 0.768 | 0.602 | 43,659 | fails |
| spring barley | 0.455 | 0.757 | 30,600 | fails |
| other | 0.877 | 0.859 | 161,887 | — |

Overall accuracy 2025: 0.826.

## Confusion on 2025 (rows CROME, columns predicted)

|               |   wheat |   winter barley |   spring barley |   other |
|:--------------|--------:|----------------:|----------------:|--------:|
| wheat         |  126360 |            5447 |            3907 |    9540 |
| winter barley |    1898 |           26291 |           10724 |    4746 |
| spring barley |    2166 |              93 |           23160 |    5181 |
| other         |    7241 |            2421 |           13133 |  139092 |
