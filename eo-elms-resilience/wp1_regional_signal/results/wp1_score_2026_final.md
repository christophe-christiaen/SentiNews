# Scoring the 2026 nowcast against Defra's final figures (10 December 2026)

Nowcast written 11 October 2026 (commit 8427362) **without looking at** Defra's provisional 2026 estimates; note those were **already published on 8 October 2026**, three days earlier, so this is a blind forecast, not a forecast made before publication. Defra figures from UK-cops-webseries-20261210.ods. Re-score W1-D (record of 14 December 2026); the provisional scoring is in [wp1_score_2026.md](wp1_score_2026.md). Revision = final − provisional.

## Summary (8 English regions)

|                                                                       |   mean error |   mean abs. error |   in 80% interval |   in 90% interval |   direction vs mean right |   nowcast, mean of regions |   actual, mean of regions |
|:----------------------------------------------------------------------|-------------:|------------------:|------------------:|------------------:|--------------------------:|---------------------------:|--------------------------:|
| ('first nowcast (11 Oct)', 'spring barley', 'end of August')          |         0.72 |              0.72 |              0.5  |              0.75 |                      0.75 |                       5.2  |                      4.48 |
| ('first nowcast (11 Oct)', 'spring barley', 'mid-July')               |         0.81 |              0.81 |              0.5  |              0.62 |                      0.62 |                       5.3  |                      4.48 |
| ('first nowcast (11 Oct)', 'wheat', 'end of August')                  |         0.9  |              0.9  |              0.5  |              0.5  |                      0.25 |                       7.98 |                      7.08 |
| ('first nowcast (11 Oct)', 'wheat', 'mid-July')                       |         0.99 |              0.99 |              0.5  |              0.5  |                      0.25 |                       8.07 |                      7.08 |
| ('first nowcast (11 Oct)', 'winter barley', 'end of August')          |         0.85 |              0.89 |              0.62 |              0.75 |                      0.5  |                       7.31 |                      6.46 |
| ('first nowcast (11 Oct)', 'winter barley', 'mid-July')               |         0.86 |              0.87 |              0.75 |              0.75 |                      0.5  |                       7.32 |                      6.46 |
| ('spring barley re-issue (12 Oct)', 'spring barley', 'end of August') |         0.68 |              0.68 |              0.62 |            nan    |                      0.75 |                       5.16 |                      4.48 |
| ('spring barley re-issue (12 Oct)', 'spring barley', 'mid-July')      |         0.84 |              0.84 |              0.5  |            nan    |                      0.62 |                       5.32 |                      4.48 |

England (Defra, area-weighted): wheat 7.14 t/ha, winter barley 6.49 t/ha, spring barley 4.57 t/ha.

## By region

| Version | crop | cutoff | region | nowcast | 80% interval | Defra 2026 | error | revision |
|---|---|---|---|---|---|---|---|---|
| first nowcast (11 Oct) | wheat | mid-July | East Midlands | 8.09 | 7.27–9.17 | 7.31 | +0.78 | -0.10 |
| first nowcast (11 Oct) | wheat | mid-July | Eastern | 8.47 | 7.47–9.61 | 6.91 | +1.56 | -0.12 |
| first nowcast (11 Oct) | wheat | mid-July | North East | 8.51 | 7.75–9.30 | 8.27 | +0.24 | -0.13 |
| first nowcast (11 Oct) | wheat | mid-July | North West and Merseyside | 5.97 | 5.37–7.03 | 5.86 | +0.11 | -0.68 |
| first nowcast (11 Oct) | wheat | mid-July | South East and London | 8.54 | 7.69–9.62 | 6.81 | +1.73 | +0.10 |
| first nowcast (11 Oct) | wheat | mid-July | South West | 8.15 | 7.35–9.21 | 6.65 | +1.50 | +0.04 |
| first nowcast (11 Oct) | wheat | mid-July | West Midlands | 8.12 | 7.12–9.20 | 6.63 | +1.49 | +0.05 |
| first nowcast (11 Oct) | wheat | mid-July | Yorkshire & The Humber | 8.71 | 7.83–9.58 | 8.19 | +0.52 | -0.01 |
| first nowcast (11 Oct) | wheat | end of August | East Midlands | 8.05 | 7.05–9.12 | 7.31 | +0.74 | -0.10 |
| first nowcast (11 Oct) | wheat | end of August | Eastern | 8.15 | 7.16–9.53 | 6.91 | +1.24 | -0.12 |
| first nowcast (11 Oct) | wheat | end of August | North East | 8.55 | 7.52–9.30 | 8.27 | +0.28 | -0.13 |
| first nowcast (11 Oct) | wheat | end of August | North West and Merseyside | 6.26 | 5.30–7.06 | 5.86 | +0.40 | -0.68 |
| first nowcast (11 Oct) | wheat | end of August | South East and London | 8.32 | 7.35–9.50 | 6.81 | +1.51 | +0.10 |
| first nowcast (11 Oct) | wheat | end of August | South West | 8.06 | 7.11–9.17 | 6.65 | +1.41 | +0.04 |
| first nowcast (11 Oct) | wheat | end of August | West Midlands | 7.83 | 6.87–8.98 | 6.63 | +1.20 | +0.05 |
| first nowcast (11 Oct) | wheat | end of August | Yorkshire & The Humber | 8.62 | 7.64–9.51 | 8.19 | +0.43 | -0.01 |
| first nowcast (11 Oct) | winter barley | mid-July | East Midlands | 7.27 | 6.38–8.22 | 6.74 | +0.53 | -0.29 |
| first nowcast (11 Oct) | winter barley | mid-July | Eastern | 7.42 | 6.50–8.26 | 5.85 | +1.57 | -0.20 |
| first nowcast (11 Oct) | winter barley | mid-July | North East | 7.51 | 6.46–8.51 | 7.54 | -0.03 | +0.07 |
| first nowcast (11 Oct) | winter barley | mid-July | North West and Merseyside | 6.44 | 5.60–7.37 | 5.76 | +0.68 | +0.19 |
| first nowcast (11 Oct) | winter barley | mid-July | South East and London | 7.31 | 6.48–8.51 | 5.42 | +1.89 | -0.28 |
| first nowcast (11 Oct) | winter barley | mid-July | South West | 7.34 | 6.45–8.39 | 6.50 | +0.84 | -0.03 |
| first nowcast (11 Oct) | winter barley | mid-July | West Midlands | 7.21 | 6.16–8.16 | 6.48 | +0.73 | -0.06 |
| first nowcast (11 Oct) | winter barley | mid-July | Yorkshire & The Humber | 8.02 | 7.00–8.92 | 7.38 | +0.64 | +0.06 |
| first nowcast (11 Oct) | winter barley | end of August | East Midlands | 7.20 | 6.38–7.99 | 6.74 | +0.46 | -0.29 |
| first nowcast (11 Oct) | winter barley | end of August | Eastern | 7.39 | 6.55–8.16 | 5.85 | +1.54 | -0.20 |
| first nowcast (11 Oct) | winter barley | end of August | North East | 7.41 | 6.59–8.21 | 7.54 | -0.13 | +0.07 |
| first nowcast (11 Oct) | winter barley | end of August | North West and Merseyside | 6.69 | 5.88–7.47 | 5.76 | +0.93 | +0.19 |
| first nowcast (11 Oct) | winter barley | end of August | South East and London | 7.19 | 6.25–7.96 | 5.42 | +1.77 | -0.28 |
| first nowcast (11 Oct) | winter barley | end of August | South West | 7.38 | 6.47–8.13 | 6.50 | +0.88 | -0.03 |
| first nowcast (11 Oct) | winter barley | end of August | West Midlands | 7.21 | 6.34–8.00 | 6.48 | +0.73 | -0.06 |
| first nowcast (11 Oct) | winter barley | end of August | Yorkshire & The Humber | 8.03 | 7.23–8.84 | 7.38 | +0.65 | +0.06 |
| first nowcast (11 Oct) | spring barley | mid-July | East Midlands | 5.54 | 4.79–6.26 | 4.91 | +0.63 | +0.17 |
| first nowcast (11 Oct) | spring barley | mid-July | Eastern | 4.99 | 4.26–5.72 | 4.63 | +0.36 | -0.13 |
| first nowcast (11 Oct) | spring barley | mid-July | North East | 6.26 | 5.52–6.94 | 5.02 | +1.24 | +0.37 |
| first nowcast (11 Oct) | spring barley | mid-July | North West and Merseyside | 4.19 | 3.46–4.90 | 3.78 | +0.41 | -0.58 |
| first nowcast (11 Oct) | spring barley | mid-July | South East and London | 5.25 | 4.57–5.95 | 4.32 | +0.93 | +0.08 |
| first nowcast (11 Oct) | spring barley | mid-July | South West | 5.27 | 4.54–5.99 | 4.12 | +1.15 | -0.02 |
| first nowcast (11 Oct) | spring barley | mid-July | West Midlands | 4.84 | 4.13–5.48 | 3.47 | +1.37 | -0.40 |
| first nowcast (11 Oct) | spring barley | mid-July | Yorkshire & The Humber | 6.05 | 5.28–6.73 | 5.63 | +0.42 | +0.11 |
| first nowcast (11 Oct) | spring barley | end of August | East Midlands | 5.43 | 4.67–6.12 | 4.91 | +0.52 | +0.17 |
| first nowcast (11 Oct) | spring barley | end of August | Eastern | 5.00 | 4.35–5.72 | 4.63 | +0.37 | -0.13 |
| first nowcast (11 Oct) | spring barley | end of August | North East | 6.05 | 5.19–6.71 | 5.02 | +1.03 | +0.37 |
| first nowcast (11 Oct) | spring barley | end of August | North West and Merseyside | 4.14 | 3.44–4.85 | 3.78 | +0.36 | -0.58 |
| first nowcast (11 Oct) | spring barley | end of August | South East and London | 5.20 | 4.54–5.92 | 4.32 | +0.88 | +0.08 |
| first nowcast (11 Oct) | spring barley | end of August | South West | 5.19 | 4.50–5.88 | 4.12 | +1.07 | -0.02 |
| first nowcast (11 Oct) | spring barley | end of August | West Midlands | 4.65 | 3.93–5.34 | 3.47 | +1.18 | -0.40 |
| first nowcast (11 Oct) | spring barley | end of August | Yorkshire & The Humber | 5.97 | 5.22–6.66 | 5.63 | +0.34 | +0.11 |
| spring barley re-issue (12 Oct) | spring barley | mid-July | East Midlands | 5.56 | 4.83–6.24 | 4.91 | +0.65 | +0.17 |
| spring barley re-issue (12 Oct) | spring barley | mid-July | Eastern | 4.93 | 4.25–5.68 | 4.63 | +0.30 | -0.13 |
| spring barley re-issue (12 Oct) | spring barley | mid-July | North East | 6.37 | 5.66–7.02 | 5.02 | +1.35 | +0.37 |
| spring barley re-issue (12 Oct) | spring barley | mid-July | North West and Merseyside | 4.21 | 3.56–4.91 | 3.78 | +0.43 | -0.58 |
| spring barley re-issue (12 Oct) | spring barley | mid-July | South East and London | 5.16 | 4.47–5.93 | 4.32 | +0.84 | +0.08 |
| spring barley re-issue (12 Oct) | spring barley | mid-July | South West | 5.24 | 4.54–5.99 | 4.12 | +1.12 | -0.02 |
| spring barley re-issue (12 Oct) | spring barley | mid-July | West Midlands | 4.86 | 4.16–5.53 | 3.47 | +1.39 | -0.40 |
| spring barley re-issue (12 Oct) | spring barley | mid-July | Yorkshire & The Humber | 6.23 | 5.47–6.89 | 5.63 | +0.60 | +0.11 |
| spring barley re-issue (12 Oct) | spring barley | end of August | East Midlands | 5.36 | 4.57–6.02 | 4.91 | +0.45 | +0.17 |
| spring barley re-issue (12 Oct) | spring barley | end of August | Eastern | 4.90 | 4.18–5.62 | 4.63 | +0.27 | -0.13 |
| spring barley re-issue (12 Oct) | spring barley | end of August | North East | 6.11 | 5.28–6.75 | 5.02 | +1.09 | +0.37 |
| spring barley re-issue (12 Oct) | spring barley | end of August | North West and Merseyside | 4.17 | 3.44–4.80 | 3.78 | +0.39 | -0.58 |
| spring barley re-issue (12 Oct) | spring barley | end of August | South East and London | 5.01 | 4.28–5.72 | 4.32 | +0.69 | +0.08 |
| spring barley re-issue (12 Oct) | spring barley | end of August | South West | 5.11 | 4.38–5.86 | 4.12 | +0.99 | -0.02 |
| spring barley re-issue (12 Oct) | spring barley | end of August | West Midlands | 4.56 | 3.77–5.22 | 3.47 | +1.09 | -0.40 |
| spring barley re-issue (12 Oct) | spring barley | end of August | Yorkshire & The Humber | 6.09 | 5.24–6.83 | 5.63 | +0.46 | +0.11 |
