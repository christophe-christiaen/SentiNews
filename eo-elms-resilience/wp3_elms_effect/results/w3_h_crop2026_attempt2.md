# W3-H 2026: crop labels from Sentinel-2 (CROME 2026 not yet published) — second attempt, with February–March establishment

Registered in [w3_h_harvest_protocol.md](w3_h_harvest_protocol.md) (record of 14 December 2026) before training. Second attempt after the first failed the gate ([w3_h_crop2026.md](w3_h_crop2026.md)); adds February–March clear, green and water date counts; trained 2018–2024. Gradient boosting on March–August NDVI/NDRE/NDMI plus the previous-year CROME crop; tested on CROME 2025; a crop is used for 2026 only if precision and recall are both ≥ 0.90. Labels are provisional until CROME 2026.

| Crop | precision 2025 | recall 2025 | fields 2025 | gate |
|---|---|---|---|---|
| wheat | 0.921 | 0.872 | 145,254 | fails |
| winter barley | 0.767 | 0.603 | 43,659 | fails |
| spring barley | 0.455 | 0.775 | 30,600 | fails |
| other | 0.884 | 0.859 | 161,887 | — |

Overall accuracy 2025: 0.828.

## Confusion on 2025 (rows CROME, columns predicted)

|               |   wheat |   winter barley |   spring barley |   other |
|:--------------|--------:|----------------:|----------------:|--------:|
| wheat         |  126712 |            5359 |            4142 |    9041 |
| winter barley |    1822 |           26342 |           11029 |    4466 |
| spring barley |    1943 |             120 |           23717 |    4820 |
| other         |    7047 |            2518 |           13281 |  139041 |
