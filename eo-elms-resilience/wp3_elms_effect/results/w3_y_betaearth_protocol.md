# W3-Y protocol: which input causes AlphaEarth's false signal on never-treated land?

**Status: REGISTERED, 2 January 2027, before any run.** Nothing downloaded. Steps 1 and 2 need the project lead's approval of the download.

## Why, and why not harvest
BetaEarth (Czerkawski 2026, doi:10.31223/X5GN8B, weights CC BY 4.0) imitates AlphaEarth from public Sentinel-1, Sentinel-2 and terrain data.
The backlog had it as a harvest model. That test is now poor value: In-Season, which imitates AlphaEarth more closely on our fields (similarity
0.96 to 0.97; BetaEarth reports 0.89 on its own test set), was adopted in none of six harvest cases.

BetaEarth can do something no other model on our list can: run on **optical only or radar only**. AlphaEarth is closed, so we cannot do
this with the original. It lets us ask why AlphaEarth "detects" schemes on control land, where there is nothing to detect.

## Model and data
- `betaearth-segformer-film-robust`, the version trained to accept any subset of inputs. 420 MB. Reported similarity: all inputs 0.88, optical 0.83, radar 0.72, terrain 0.55.
- Fields: the two never-treated control samples of the TerraMind sample (6,000 fields each). Years 2018, 2019, 2020, 2025, as registered.
- Imagery: Sentinel-2 and Sentinel-1 scenes from Planetary Computer, up to four clear dates per field-year, one prediction per date, averaged. Imagery is discarded after use.

## Steps and gates
| Step | What | Go on only if |
|---|---|---|
| 0 | **Free.** AlphaEarth's own I\* on these control fields, from embeddings we hold | it lies outside ±0.02 on at least one control; otherwise there is no failure here to explain: stop |
| 1 | Pilot, 200 fields, four years | (a) median similarity to the real AlphaEarth ≥ 0.80 in every year; (b) the **change** from before to 2025 correlates with AlphaEarth's own change at ≥ 0.5 (median over fields); (c) the full extraction would take under 72 hours |
| 2 | All 12,000 fields, three versions: all inputs, optical only, radar only | all-input I\* is outside ±0.02 on the control where AlphaEarth fails; otherwise the imitation does not reproduce the failure: report and stop |

Gate 1(b) matters most: I\* is about change, and a model can copy AlphaEarth's average picture while missing how it changes.

## Reading
Registered probe, I\*, bootstrap and Holm, unchanged. On the control where AlphaEarth fails:

| Result | Reading |
|---|---|
| Optical only outside ±0.02, radar only inside | The false signal comes through the optical input |
| Radar only outside ±0.02, optical only inside | It comes through the radar input |
| Both outside | It is in both: a real difference between the land groups, not a sensor fault |
| Both inside | It needs the combination; not attributable |

"Outside" also needs the Holm interval to exclude zero. All statements are about the imitation, and carry to AlphaEarth only as far as gate 1 supports.

## Limits stated now
AlphaEarth uses more inputs than BetaEarth (Landsat and others). Single-date inputs averaged over a few dates are not AlphaEarth's full-year
summary. The pilot's thresholds are judgement, not theory.

## Cost
One 420 MB download. Step 0: minutes. Step 1: a few hours. Step 2: days of imagery streaming, estimated in step 1.

## Record
| Date | Entry | Kind |
|---|---|---|
| 2027-01-02 | Draft. Read beforehand: BetaEarth's public model card; all registered W3 and harvest results | Draft |
| 2027-01-02 | Approved and registered. Step 0 fixed in detail: AlphaEarth alone (64 values, before = mean of 2018 and 2019, as registered), registered boosting, the sample's two comparison-A controls, `w3_y_step0.py`. The gate uses the point value, as every calibration check here; intervals are reported. AlphaEarth's I\* on these samples has not been computed before; on the larger control samples it fails | Registration |
| 2027-01-02 | **Step 0 result: go on.** AlphaEarth alone, 6,000 fields each: buffer strips +0.026 (95% interval +0.015 to +0.036; 10 km blocks +0.015 to +0.039); management-only land +0.006 (95% interval -0.006 to +0.019; 10 km blocks -0.007 to +0.020). Limit ±0.02. Output `w3_y_step0.json`. Step 1 waits for approval of the download | Result |
