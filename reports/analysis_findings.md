# Curiosity Weather Analysis Findings

This report is generated from the cleaned NASA Curiosity REMS outreach feed.
The listed values are calculated from this feed; they are not universal Mars climatology.

## Data coverage

- Observation rows retained: 4745
- Minimum-temperature readings: 4717
- Pressure readings: 4718
- Solar-longitude readings: 4745
- Earth-date coverage: 2012-08-07 through 2026-08-25

## Temperature and pressure

- Minimum air temperature range: -100.00 to -44.00 °C
- Median minimum air temperature: -74.00 °C
- Maximum air temperature range: -67.00 to 11.00 °C
- Median maximum air temperature: -11.00 °C
- Atmospheric pressure range: 679.00 to 925.00 Pa
- Median atmospheric pressure: 830.00 Pa
- Solar-longitude range represented: 0.00 to 359.00 degrees

## Pressure by NASA season label

Median pressure is grouped by the season labels supplied in the feed. Groups with fewer readings should be interpreted cautiously.

| Feed season | Readings | Median pressure (Pa) |
|---|---:|---:|
| Month 1 | 403 | 842.00 |
| Month 2 | 428 | 871.00 |
| Month 3 | 458 | 859.00 |
| Month 4 | 442 | 787.00 |
| Month 5 | 388 | 727.00 |
| Month 6 | 405 | 722.00 |
| Month 7 | 380 | 772.00 |
| Month 8 | 373 | 845.00 |
| Month 9 | 330 | 887.50 |
| Month 10 | 342 | 862.00 |
| Month 11 | 387 | 829.00 |
| Month 12 | 382 | 816.50 |

## Minimum-temperature outlier review

The 21-observation rolling-median/MAD method flagged 74 candidate reading(s). These are points for inspection, not automatic proof of bad measurements. The rolling window follows observation rows, which may be separated by gaps in sol coverage.

## Why pressure changes with the seasons

Mars' seasonal polar caps exchange carbon dioxide with the atmosphere. As a polar cap warms in spring, frozen CO₂ sublimates into gas and adds mass to the atmosphere; in fall and winter, CO₂ condenses onto the cold cap and atmospheric mass decreases. Surface pressure reflects the mass of the air column above the rover, so this exchange creates a seasonal pressure cycle. NASA describes this effect in its [Curiosity pressure-cycle overview](https://science.nasa.gov/resource/pressure-cycles-on-mars/) and [Gale Crater seasonal pressure curve](https://science.nasa.gov/resource/seasonal-pressure-curve-peaks-at-gale-crater/).

Curiosity samples one location in Gale Crater. Its pressure record can show the seasonal signal, but the chart alone does not isolate CO₂ exchange from local weather, the rover environment, measurement gaps, or other atmospheric circulation effects. The NASA outreach feed also notes that REMS does not measure continuously and that rover position, shade, and instrument condition can influence the observations.

## Sources

- [NASA/JPL Curiosity REMS outreach weather feed](https://mars.nasa.gov/rss/api/?feed=weather&category=msl&feedtype=json&ver=1.0)
- [NASA: Pressure Cycles on Mars](https://science.nasa.gov/resource/pressure-cycles-on-mars/)
- [NASA: Seasonal Pressure Curve Peaks at Gale Crater](https://science.nasa.gov/resource/seasonal-pressure-curve-peaks-at-gale-crater/)
