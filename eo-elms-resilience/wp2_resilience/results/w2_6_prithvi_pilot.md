# W2-6: Prithvi-EO-2.0 pilot (feasibility; no labels or outcomes read)

Run of [w2_6_prithvi_pilot_protocol.md](w2_6_prithvi_pilot_protocol.md). 200 pilot parcels (square 10_2), monthly frames April–July, 30 m, 1,024-d field token (480 m cell), mean over frames.

| Comparison | same-field cosine (median) | random-pair cosine (median) | share of fields above random median |
|---|---|---|---|
| hls 2020 vs 2025 | 0.961 | 0.885 | 0.980 |
| hlslike 2018 vs 2025 | 0.952 | 0.888 | 0.950 |
| hlslike 2020 vs 2025 | 0.959 | 0.890 | 0.975 |
| 2020 hls vs hlslike | 0.990 | 0.884 | 1.000 |
| 2025 hls vs hlslike | 0.993 | 0.886 | 1.000 |

- Embedding time: 6.63 s per chip-season (4 frames, CPU, 4 threads); non-finite embeddings: 0.
- Imagery time per route-season over the pilot area (3,156 km²): hlslike_2018 18 min; hls_2020 9 min; hlslike_2020 17 min; hls_2025 12 min; hlslike_2025 31 min.
- Share of pilot parcels whose 480 m token cell holds another pilot parcel: 0.085 (pilot points are sparse; real parcel density is far higher).
- Share of pixels with no clear observation, per frame: hlslike_2018_4 0.00; hlslike_2018_5 0.00; hlslike_2018_6 0.00; hlslike_2018_7 0.00; hls_2020_4 0.00; hls_2020_5 0.00; hls_2020_6 0.00; hls_2020_7 0.01; hlslike_2020_4 0.00; hlslike_2020_5 0.00; hlslike_2020_6 0.00; hlslike_2020_7 0.00; hls_2025_4 0.00; hls_2025_5 0.00; hls_2025_6 0.00; hls_2025_7 0.00; hlslike_2025_4 0.00; hlslike_2025_5 0.00; hlslike_2025_6 0.00; hlslike_2025_7 0.00.

## Cost projection (rough, sequential, this laptop)

- legacy_chips_per_season: 2865
- legacy_seasons: 9
- legacy_hours_hlslike_all_years: 157.2
- legacy_hours_hls_2020_2025_plus_hlslike_2017_2019: 128.1
- addendum_f_chip_seasons: 13224
- addendum_f_hours_per_cutoff_hls_route: 58.3
- note: fetch scaled by area from the pilot (one region, one machine); sequential; excludes overlap savings and network variation
