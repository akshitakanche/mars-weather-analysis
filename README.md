# Mars Weather Analysis

An educational Python project that fetches and analyzes NASA Curiosity rover
weather observations from Gale Crater. It uses Requests to download the REMS
outreach feed, pandas to clean and summarize it, and Matplotlib to create charts.

> The NASA feed is provided for outreach purposes. It is not a substitute for
> the calibrated scientific data in NASA's Planetary Data System. Measurements
> are made at Curiosity's location and can be affected by the rover, instrument
> availability, and gaps in observation times.

## What the project does

1. Fetches the latest Curiosity REMS JSON feed when no saved copy exists.
2. Saves the original JSON locally, then inspects its structure.
3. Converts the `soles` records into a tidy table with readable column names.
4. Converts numeric strings to numbers and marks feed placeholders such as
   `"--"` as missing values. Missing readings are retained; the project does not
   invent replacement values.
5. Records duplicate sols, conversions, and missing-value counts in a cleaning
   log.
6. Summarizes air temperature, pressure, and solar longitude.
7. Flags candidate minimum-temperature outliers using a rolling median and
   rolling median absolute deviation (MAD).
8. Saves three labeled charts and a Markdown findings report.

## Project layout

```text
mars-weather-analysis/
├── data/
│   └── curiosity_weather_cleaned.csv  # Generated cleaned observations
├── mars_weather/
│   ├── analysis.py                    # Summaries and rolling outlier method
│   ├── cleaning.py                    # Feed parsing and cleaning log
│   ├── fetch.py                       # NASA request and raw JSON saving
│   ├── reporting.py                   # Markdown findings report
│   └── visualization.py               # Matplotlib chart functions
├── plots/                             # Generated PNG charts
├── reports/
│   ├── analysis_findings.md           # Generated results and interpretation
│   └── data_cleaning_log.csv          # Generated cleaning audit trail
├── main.py                            # Runs the complete workflow
├── requirements.txt                   # Direct Python dependencies
└── .gitignore                         # Excludes environment and raw feed files
```

`main.py` coordinates the workflow. Each file under `mars_weather/` handles one
part of the work so it can be read and improved on its own.

## Setup on Windows 11

Open the project folder in VS Code, then run these commands in its PowerShell
terminal:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

The virtual environment keeps these packages separate from other Python
projects. Activation should add `(.venv)` to the start of the terminal prompt.

## Run the project

With `.venv` active, run:

```powershell
python main.py
```

The first run fetches the NASA feed and saves an ignored raw JSON copy at
`data/raw_weather.json`. Later runs reuse the saved copy, so the analysis is
repeatable and does not need a network request each time. To fetch a fresh feed
without replacing the previous raw file, run:

```powershell
python main.py --refresh
```

Generated files are written to `data/curiosity_weather_cleaned.csv`,
`reports/data_cleaning_log.csv`, `reports/analysis_findings.md`, and the `plots/`
folder. These derived outputs are refreshed by the workflow on each run. Raw
JSON files are excluded from Git; the cleaned table, log, report, and charts can
be reviewed and committed as project outputs.

## Cleaning rules

- NASA's `soles` list becomes one row per observation.
- `sol`, `ls`, `min_temp`, `max_temp`, and `pressure` become numeric columns.
- `ls` is named `solar_longitude_deg`; air temperatures are in degrees Celsius;
  pressure is in pascals.
- Placeholders (`--`, blank strings, and common null markers) are converted to
  pandas missing values (`NaN`/`NaT`).
- No missing weather values are filled in. Rows are not removed. Repeated sols
  are counted in the log and retained for review.
- The cleaning log records how many source values were missing, placeholders,
  non-numeric text, or missing after conversion, plus per-column missing counts.

## Outlier method

For minimum air temperature, the project calculates a centered rolling median
over 21 observation rows. It then calculates the rolling median absolute
deviation (MAD) from that local median. A value is flagged when its distance
from the rolling median is greater than `3.5 × 1.4826 × rolling MAD`. The factor
1.4826 puts MAD on a scale comparable with standard deviation for normally
distributed data.

The window counts observations, not a guaranteed 21 consecutive sols. The
feed can have gaps. If a local MAD is zero or there are too few neighboring
readings, the point is left unclassified. A flag is a review prompt, not proof
of a sensor error; seasonal shifts and real weather can also create unusual
values.

## Reading the seasonal pressure cycle

Mars' seasonal polar caps store and release atmospheric carbon dioxide. In
spring, warming CO₂ frost sublimates directly into gas, adding mass to the
atmosphere and tending to raise surface pressure. In fall and winter, CO₂
condenses onto cold polar caps, removing mass from the atmosphere and tending to
lower pressure. Atmospheric pressure at the rover reflects the mass of the air
column above it. NASA describes this process in its [Curiosity pressure-cycle
overview](https://science.nasa.gov/resource/pressure-cycles-on-mars/) and its
[Gale Crater seasonal pressure curve](https://science.nasa.gov/resource/seasonal-pressure-curve-peaks-at-gale-crater/).

Curiosity measures weather at one site in Gale Crater. Its observations can
show the seasonal pattern, but pressure is also affected by local weather,
topography, atmospheric circulation, rover influences, and gaps in measurement.
The project describes what appears in this feed and does not claim that one
local chart independently measures the global CO₂ exchange.

## Visualizations

The run creates:

- `plots/temperature_range.png` — minimum and maximum air temperature by sol
- `plots/pressure_by_solar_longitude.png` — pressure against solar longitude
- `plots/minimum_temperature_outliers.png` — minimum temperature, rolling
  median, and any candidate outliers

Every chart labels its axes and units. A chart is skipped if the feed does not
contain enough usable values for it.

## Data source

- [NASA/JPL Curiosity REMS outreach weather feed](https://mars.nasa.gov/rss/api/?feed=weather&category=msl&feedtype=json&ver=1.0)
- [NASA: Pressure Cycles on Mars](https://science.nasa.gov/resource/pressure-cycles-on-mars/)
- [NASA: Seasonal Pressure Curve Peaks at Gale Crater](https://science.nasa.gov/resource/seasonal-pressure-curve-peaks-at-gale-crater/)

## Limitations

The feed is intended for outreach and can include missing fields, irregular
sampling, and instrument-related changes. Results describe only the observations
available in the downloaded feed. They should be interpreted with the source
disclaimer and the cleaning log in view.
