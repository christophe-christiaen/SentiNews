# W3-N: within-agreement detection (selection held fixed by design)

Run of [w3_n_within_agreement_protocol.md](w3_n_within_agreement_protocol.md) (registered 15 December 2026 before any feature was read). Option fields compared only with fields of the same agreement carrying no visible option. D_W = within-agreement AUC of the 2025 detector; D0_W = the same detector on the 2020 record (placebo); I*_W as I* with within-agreement AUCs. 95% intervals from 1,000 resamples of agreements within held-out regions; 10 km blocks beside. N = Sentinel-2 indices.

## Samples

| Sample | Family | agreements | option fields | comparison fields | pairs |
|---|---|---|---|---|---|
| full | Herbal leys | 1,873 | 4,790 | 12,366 | 39,222 |
| full | Cover crops | 2,618 | 14,366 | 20,952 | 142,497 |
| full | No-till | 65 | 610 | 310 | 2,946 |
| full | In-field flower and bird-food plots | 3,006 | 11,617 | 24,840 | 139,535 |
| full | Margins and corners | 2,809 | 14,921 | 19,310 | 122,207 |
| full | Grassland options | 1,211 | 2,072 | 8,939 | 17,791 |
| full | Buffer strips (control) | 1,934 | 14,985 | 8,280 | 73,782 |
| full | Management only (control) | 905 | 12,530 | 2,955 | 31,026 |
| embedded | Herbal leys | 1,823 | 4,678 | 11,820 | 37,320 |
| embedded | Cover crops | 2,579 | 14,197 | 20,574 | 140,262 |
| embedded | No-till | 62 | 599 | 294 | 2,860 |
| embedded | In-field flower and bird-food plots | 2,947 | 11,418 | 24,177 | 136,531 |
| embedded | Margins and corners | 2,487 | 13,354 | 17,430 | 108,218 |
| embedded | Grassland options | 1,095 | 1,927 | 8,115 | 16,465 |
| embedded | Buffer strips (control) | 1,394 | 11,150 | 5,133 | 43,938 |
| embedded | Management only (control) | 366 | 3,307 | 1,627 | 12,151 |

## Full sample: D_W and placebo D0_W

| Product | Herbal leys | Cover crops | No-till | In-field flower and bird-food plots | Margins and corners | Grassland options | Buffer strips (control) | Management only (control) |
|---|---|---|---|---|---|---|---|---|
| N | 0.749 (0.719–0.779); D0 0.524 | 0.564 (0.548–0.580); D0 0.516 | 0.588 (0.527–0.654); D0 0.500 | 0.573 (0.536–0.608); D0 0.520 | 0.513 (0.500–0.527); D0 0.501 | 0.757 (0.720–0.790); D0 0.610 | 0.537 (0.516–0.557); D0 0.508 | 0.619 (0.582–0.660); D0 0.559 |

| Product | label | calibrated | controls (D_W − 0.5) | worst placebo (D0_W − 0.5) | detected (of the 5 I*-detected) | I*_W by family |
|---|---|---|---|---|---|---|
| N | **fails** | no | Buffer strips +0.037, Management only +0.119 | Grassland options +0.110 | 5 (Herbal leys, Cover crops, No-till, In-field flower and bird-food plots, Grassland options) | Herbal +0.204; Cover +0.053; No-till +0.066; In-field +0.029; Margins +0.002; Grassland +0.104 |

## Embedded subset: D_W and placebo D0_W

| Product | Herbal leys | Cover crops | No-till | In-field flower and bird-food plots | Margins and corners | Grassland options | Buffer strips (control) | Management only (control) |
|---|---|---|---|---|---|---|---|---|
| N | 0.746 (0.713–0.776); D0 0.526 | 0.553 (0.537–0.570); D0 0.510 | 0.567 (0.489–0.629); D0 0.501 | 0.574 (0.542–0.606); D0 0.529 | 0.508 (0.493–0.522); D0 0.497 | 0.743 (0.706–0.776); D0 0.608 | 0.535 (0.519–0.551); D0 0.508 | 0.507 (0.471–0.543); D0 0.521 |
| AlphaEarth | 0.815 (0.786–0.840); D0 0.513 | 0.571 (0.555–0.588); D0 0.511 | 0.638 (0.571–0.676); D0 0.527 | 0.598 (0.573–0.623); D0 0.525 | 0.530 (0.517–0.544); D0 0.523 | 0.771 (0.744–0.797); D0 0.647 | 0.553 (0.531–0.574); D0 0.528 | 0.571 (0.532–0.610); D0 0.520 |
| TESSERA | 0.814 (0.782–0.841); D0 0.516 | 0.582 (0.564–0.596); D0 0.515 | 0.564 (0.523–0.635); D0 0.559 | 0.620 (0.598–0.643); D0 0.531 | 0.526 (0.512–0.540); D0 0.509 | 0.774 (0.740–0.805); D0 0.654 | 0.538 (0.519–0.557); D0 0.501 | 0.584 (0.542–0.626); D0 0.535 |
| Presto | 0.756 (0.724–0.785); D0 0.530 | 0.551 (0.533–0.568); D0 0.504 | 0.519 (0.472–0.564); D0 0.500 | 0.576 (0.538–0.613); D0 0.530 | 0.515 (0.502–0.527); D0 0.515 | 0.726 (0.689–0.764); D0 0.654 | 0.551 (0.530–0.573); D0 0.517 | 0.587 (0.548–0.624); D0 0.497 |
| OE13 | 0.796 (0.769–0.823); D0 0.546 | 0.565 (0.547–0.582); D0 0.508 | 0.544 (0.467–0.659); D0 0.507 | 0.620 (0.599–0.642); D0 0.550 | 0.551 (0.538–0.564); D0 0.527 | 0.760 (0.722–0.798); D0 0.657 | 0.562 (0.540–0.585); D0 0.528 | 0.608 (0.570–0.645); D0 0.526 |
| N+AlphaEarth | 0.816 (0.785–0.842); D0 0.524 | 0.575 (0.559–0.592); D0 0.512 | 0.649 (0.577–0.698); D0 0.512 | 0.605 (0.579–0.629); D0 0.533 | 0.522 (0.508–0.535); D0 0.512 | 0.786 (0.758–0.811); D0 0.656 | 0.551 (0.529–0.574); D0 0.522 | 0.534 (0.500–0.573); D0 0.523 |
| N+TESSERA | 0.810 (0.780–0.837); D0 0.508 | 0.580 (0.563–0.597); D0 0.511 | 0.563 (0.513–0.642); D0 0.555 | 0.612 (0.586–0.640); D0 0.529 | 0.538 (0.525–0.551); D0 0.506 | 0.776 (0.743–0.806); D0 0.663 | 0.545 (0.527–0.566); D0 0.504 | 0.569 (0.529–0.611); D0 0.529 |
| N+Presto | 0.756 (0.726–0.785); D0 0.515 | 0.546 (0.528–0.563); D0 0.507 | 0.607 (0.539–0.658); D0 0.500 | 0.578 (0.540–0.614); D0 0.534 | 0.511 (0.496–0.526); D0 0.506 | 0.746 (0.708–0.779); D0 0.624 | 0.537 (0.516–0.560); D0 0.512 | 0.574 (0.541–0.608); D0 0.529 |
| N+OE13 | 0.794 (0.768–0.819); D0 0.545 | 0.565 (0.547–0.585); D0 0.512 | 0.546 (0.471–0.652); D0 0.514 | 0.605 (0.571–0.637); D0 0.545 | 0.539 (0.525–0.553); D0 0.521 | 0.769 (0.741–0.802); D0 0.668 | 0.554 (0.532–0.577); D0 0.530 | 0.575 (0.538–0.615); D0 0.552 |
| STACK | 0.826 (0.796–0.851); D0 0.515 | 0.588 (0.569–0.606); D0 0.510 | 0.630 (0.576–0.686); D0 0.557 | 0.610 (0.579–0.641); D0 0.548 | 0.547 (0.532–0.562); D0 0.536 | 0.779 (0.750–0.810); D0 0.665 | 0.560 (0.536–0.584); D0 0.535 | 0.624 (0.585–0.660); D0 0.543 |
| N+STACK | 0.824 (0.795–0.850); D0 0.518 | 0.580 (0.561–0.599); D0 0.511 | 0.641 (0.591–0.692); D0 0.569 | 0.620 (0.594–0.648); D0 0.539 | 0.549 (0.537–0.560); D0 0.537 | 0.790 (0.759–0.820); D0 0.689 | 0.549 (0.525–0.572); D0 0.529 | 0.620 (0.586–0.655); D0 0.535 |

| Product | label | calibrated | controls (D_W − 0.5) | worst placebo (D0_W − 0.5) | detected (of the 5 I*-detected) | I*_W by family |
|---|---|---|---|---|---|---|
| N | **partial** | no | Buffer strips +0.035, Management only +0.007 | Grassland options +0.108 | 4 (Herbal leys, Cover crops, In-field flower and bird-food plots, Grassland options) | Herbal +0.210; Cover +0.044; No-till +0.012; In-field +0.031; Margins -0.008; Grassland +0.078 |
| AlphaEarth | **partial** | no | Buffer strips +0.053, Management only +0.071 | Grassland options +0.147 | 5 (Herbal leys, Cover crops, No-till, In-field flower and bird-food plots, Grassland options) | Herbal +0.269; Cover +0.042; No-till +0.130; In-field +0.053; Margins -0.007; Grassland +0.087 |
| TESSERA | **partial** | no | Buffer strips +0.038, Management only +0.084 | Grassland options +0.154 | 5 (Herbal leys, Cover crops, No-till, In-field flower and bird-food plots, Grassland options) | Herbal +0.244; Cover +0.070; No-till +0.092; In-field +0.048; Margins -0.006; Grassland +0.104 |
| Presto | **fails** | no | Buffer strips +0.051, Management only +0.087 | Grassland options +0.154 | 4 (Herbal leys, Cover crops, In-field flower and bird-food plots, Grassland options) | Herbal +0.211; Cover +0.038; No-till +0.038; In-field +0.035; Margins +0.008; Grassland +0.075 |
| OE13 | **fails** | no | Buffer strips +0.062, Management only +0.108 | Grassland options +0.157 | 4 (Herbal leys, Cover crops, In-field flower and bird-food plots, Margins and corners, Grassland options) | Herbal +0.215; Cover +0.051; No-till +0.075; In-field +0.050; Margins +0.001; Grassland +0.069 |
| N+AlphaEarth | **fails** | no | Buffer strips +0.051, Management only +0.034 | Grassland options +0.156 | 5 (Herbal leys, Cover crops, No-till, In-field flower and bird-food plots, Grassland options) | Herbal +0.253; Cover +0.058; No-till +0.143; In-field +0.045; Margins -0.007; Grassland +0.085 |
| N+TESSERA | **fails** | no | Buffer strips +0.045, Management only +0.069 | Grassland options +0.163 | 4 (Herbal leys, Cover crops, In-field flower and bird-food plots, Margins and corners, Grassland options) | Herbal +0.245; Cover +0.050; No-till +0.078; In-field +0.051; Margins -0.006; Grassland +0.107 |
| N+Presto | **fails** | no | Buffer strips +0.037, Management only +0.074 | Grassland options +0.124 | 5 (Herbal leys, Cover crops, No-till, In-field flower and bird-food plots, Grassland options) | Herbal +0.202; Cover +0.035; No-till +0.071; In-field +0.048; Margins +0.000; Grassland +0.064 |
| N+OE13 | **fails** | no | Buffer strips +0.054, Management only +0.075 | Grassland options +0.168 | 4 (Herbal leys, Cover crops, In-field flower and bird-food plots, Margins and corners, Grassland options) | Herbal +0.239; Cover +0.048; No-till +0.098; In-field +0.051; Margins +0.003; Grassland +0.062 |
| STACK | **fails** | no | Buffer strips +0.060, Management only +0.124 | Grassland options +0.165 | 5 (Herbal leys, Cover crops, No-till, In-field flower and bird-food plots, Margins and corners, Grassland options) | Herbal +0.246; Cover +0.064; No-till +0.138; In-field +0.056; Margins +0.005; Grassland +0.086 |
| N+STACK | **fails** | no | Buffer strips +0.049, Management only +0.120 | Grassland options +0.189 | 5 (Herbal leys, Cover crops, No-till, In-field flower and bird-food plots, Margins and corners, Grassland options) | Herbal +0.257; Cover +0.063; No-till +0.130; In-field +0.044; Margins -0.001; Grassland +0.079 |

## AI added within agreements (embedded subset; Holm across six families)

| Test | Family | difference in D_W | Holm interval | p (Holm) | 10 km Holm interval | adds (rule) |
|---|---|---|---|---|---|---|
| N+AlphaEarth - N | Herbal leys | +0.070 | +0.045 to +0.099 | 0.000 | +0.049 to +0.093 | no |
| N+AlphaEarth - N | Cover crops | +0.023 | +0.006 to +0.039 | 0.004 | +0.011 to +0.037 | no |
| N+AlphaEarth - N | No-till | +0.083 | +0.017 to +0.137 | 0.000 | +0.065 to +0.096 | no |
| N+AlphaEarth - N | In-field flower and bird-food plots | +0.031 | +0.012 to +0.048 | 0.000 | +0.014 to +0.045 | no |
| N+AlphaEarth - N | Margins and corners | +0.014 | -0.001 to +0.029 | 0.076 | +0.001 to +0.027 | no |
| N+AlphaEarth - N | Grassland options | +0.043 | +0.022 to +0.066 | 0.000 | +0.029 to +0.056 | no |
| N+TESSERA - N | Herbal leys | +0.065 | +0.040 to +0.088 | 0.000 | +0.046 to +0.084 | no |
| N+TESSERA - N | Cover crops | +0.027 | +0.007 to +0.047 | 0.000 | +0.010 to +0.044 | no |
| N+TESSERA - N | No-till | -0.004 | -0.059 to +0.090 | 0.984 | -0.007 to +0.000 | no |
| N+TESSERA - N | In-field flower and bird-food plots | +0.038 | +0.018 to +0.055 | 0.000 | +0.019 to +0.052 | no |
| N+TESSERA - N | Margins and corners | +0.030 | +0.012 to +0.048 | 0.000 | +0.014 to +0.045 | no |
| N+TESSERA - N | Grassland options | +0.034 | +0.014 to +0.054 | 0.000 | +0.020 to +0.047 | no |
| N+Presto - N | Herbal leys | +0.010 | -0.003 to +0.024 | 0.380 | -0.001 to +0.022 | no |
| N+Presto - N | Cover crops | -0.007 | -0.023 to +0.010 | 1.000 | -0.022 to +0.006 | no |
| N+Presto - N | No-till | +0.040 | -0.011 to +0.091 | 0.168 | +0.036 to +0.043 | no |
| N+Presto - N | In-field flower and bird-food plots | +0.005 | -0.009 to +0.022 | 1.000 | -0.006 to +0.018 | no |
| N+Presto - N | Margins and corners | +0.003 | -0.011 to +0.017 | 1.000 | -0.010 to +0.015 | no |
| N+Presto - N | Grassland options | +0.003 | -0.010 to +0.017 | 1.000 | -0.005 to +0.011 | no |
| N+OE13 - N | Herbal leys | +0.048 | +0.027 to +0.072 | 0.000 | +0.031 to +0.066 | no |
| N+OE13 - N | Cover crops | +0.012 | -0.003 to +0.028 | 0.176 | +0.000 to +0.026 | no |
| N+OE13 - N | No-till | -0.021 | -0.108 to +0.089 | 0.826 | -0.047 to -0.000 | no |
| N+OE13 - N | In-field flower and bird-food plots | +0.031 | +0.013 to +0.050 | 0.000 | +0.017 to +0.046 | no |
| N+OE13 - N | Margins and corners | +0.031 | +0.013 to +0.047 | 0.000 | +0.017 to +0.043 | no |
| N+OE13 - N | Grassland options | +0.026 | -0.009 to +0.064 | 0.168 | +0.001 to +0.051 | no |
| N+STACK - N | Herbal leys | +0.078 | +0.054 to +0.108 | 0.000 | +0.058 to +0.100 | no |
| N+STACK - N | Cover crops | +0.028 | +0.003 to +0.051 | 0.000 | +0.010 to +0.046 | no |
| N+STACK - N | No-till | +0.074 | +0.024 to +0.139 | 0.002 | +0.051 to +0.093 | no |
| N+STACK - N | In-field flower and bird-food plots | +0.046 | +0.022 to +0.067 | 0.000 | +0.025 to +0.063 | no |
| N+STACK - N | Margins and corners | +0.041 | +0.022 to +0.061 | 0.000 | +0.025 to +0.056 | no |
| N+STACK - N | Grassland options | +0.047 | +0.022 to +0.075 | 0.000 | +0.032 to +0.063 | no |
| STACK - best single | Herbal leys | +0.011 | -0.000 to +0.021 | 0.072 | +0.003 to +0.018 | no |
| STACK - best single | Cover crops | +0.006 | -0.010 to +0.023 | 1.000 | -0.006 to +0.020 | no |
| STACK - best single | No-till | -0.008 | -0.056 to +0.061 | 1.000 | -0.020 to +0.001 | no |
| STACK - best single | In-field flower and bird-food plots | -0.010 | -0.027 to +0.008 | 0.970 | -0.024 to +0.006 | no |
| STACK - best single | Margins and corners | -0.003 | -0.020 to +0.014 | 1.000 | -0.014 to +0.008 | no |
| STACK - best single | Grassland options | +0.006 | -0.009 to +0.022 | 1.000 | -0.005 to +0.016 | no |

Rules fixed in advance: detects = D_W 95% interval lower end above 0.52; calibrated = both controls and every placebo within 0.5 ± 0.02; works = calibrated and ≥ 4 of the 5 I*-detected families detected; partial = calibrated with fewer, or controls at most half as far from 0.5 as STD (W3-M) against never-treated land; AI adds = Holm interval above zero, N + embedding calibrated, and N labelled works or partial on the subset.

Includes OlmoEarth v1.3 Embeddings by Ai2 (Source Cooperative), used under the OlmoEarth Artifact License (no military or extractive uses).
