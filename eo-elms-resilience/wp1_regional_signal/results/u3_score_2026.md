# U3: blind 2026 wheat nowcast for Scotland and Northern Ireland, scored

Nowcast committed publicly 18 October 2026 (e99e529), before any official 2026 Scottish or NI yield was looked at; scoring rules fixed 14 December 2026 before the regional and NI figures were opened ([u3_protocol.md](u3_protocol.md)). Targets: Scottish Government final estimates 2026 (regional table, 10 December 2026) and Defra *Cereal and oilseed production in the UK 2026* (10 December 2026), both Open Government Licence v3.0. Design D1 (England model transferred), Sentinel-2 + weather ridge.

| Cutoff | Region | Nowcast | 80% interval | Official | Error | Inside | Baseline (past mean) error |
|---|---|---|---|---|---|---|---|
| mid-July | Eastern Scotland | 8.70 | 7.83–9.57 | 8.93 | -0.23 | yes | -0.23 |
| mid-July | Highlands and Islands | 7.86 | 6.99–8.73 | 8.51 | -0.65 | yes | -0.33 |
| mid-July | North Eastern Scotland | 8.77 | 7.90–9.65 | 9.40 | -0.63 | yes | -0.46 |
| mid-July | Northern Ireland | 6.45 | 5.57–7.32 | 7.22 | -0.77 | yes | +0.22 |
| mid-July | Southern Scotland | 8.28 | 7.40–9.15 | 8.35 | -0.07 | yes | +0.09 |
| end of August | Eastern Scotland | 9.05 | 8.16–9.95 | 8.93 | +0.12 | yes | -0.23 |
| end of August | Highlands and Islands | 8.90 | 8.01–9.79 | 8.51 | +0.39 | yes | -0.33 |
| end of August | North Eastern Scotland | 9.29 | 8.40–10.18 | 9.40 | -0.11 | yes | -0.46 |
| end of August | Northern Ireland | 7.22 | 6.32–8.11 | 7.22 | +0.00 | yes | +0.22 |
| end of August | Southern Scotland | 8.76 | 7.87–9.66 | 8.35 | +0.41 | yes | +0.09 |

| Cutoff | mean error | RMSE | coverage of 80% intervals | baseline RMSE | skill vs baseline |
|---|---|---|---|---|---|
| mid-July | -0.47 | 0.54 | 5 of 5 | 0.29 | -0.84 |
| end of August | +0.16 | 0.26 | 5 of 5 | 0.29 | +0.11 |

Five targets per cutoff: descriptive, no test. Skill > 0 means the nowcast beat each region's past mean.
