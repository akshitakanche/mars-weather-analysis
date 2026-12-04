"""Write a readable Markdown report from calculated project outputs."""

from pathlib import Path
from typing import Any

import pandas as pd


def _format_range(values: list[float], unit: str) -> str:
    """Format a two-value range for the report."""
    return f"{values[0]:.2f} to {values[1]:.2f} {unit}"


def write_analysis_report(
    weather: pd.DataFrame,
    summary: dict[str, Any],
    output_path: Path,
) -> None:
    """Write calculated summaries and a sourced seasonal-pressure note."""
    lines = [
        "# Curiosity Weather Analysis Findings",
        "",
        "This report is generated from the cleaned NASA Curiosity REMS outreach feed.",
        "The listed values are calculated from this feed; they are not universal Mars climatology.",
        "",
        "## Data coverage",
        "",
        f"- Observation rows retained: {summary['observation_rows']}",
        f"- Minimum-temperature readings: {summary['min_temperature_readings']}",
        f"- Pressure readings: {summary['pressure_readings']}",
        f"- Solar-longitude readings: {summary['solar_longitude_readings']}",
    ]

    if "terrestrial_date_range" in summary:
        start_date, end_date = summary["terrestrial_date_range"]
        lines.append(f"- Earth-date coverage: {start_date} through {end_date}")

    lines.extend(["", "## Temperature and pressure", ""])
    if "minimum_temperature_range_c" in summary:
        lines.append(
            "- Minimum air temperature range: "
            + _format_range(summary["minimum_temperature_range_c"], "°C")
        )
        lines.append(
            f"- Median minimum air temperature: "
            f"{summary['minimum_temperature_median_c']:.2f} °C"
        )
    if "maximum_temperature_range_c" in summary:
        lines.append(
            "- Maximum air temperature range: "
            + _format_range(summary["maximum_temperature_range_c"], "°C")
        )
        lines.append(
            f"- Median maximum air temperature: "
            f"{summary['maximum_temperature_median_c']:.2f} °C"
        )
    if "pressure_range_pa" in summary:
        lines.append(
            "- Atmospheric pressure range: "
            + _format_range(summary["pressure_range_pa"], "Pa")
        )
        lines.append(
            f"- Median atmospheric pressure: {summary['pressure_median_pa']:.2f} Pa"
        )
    if "solar_longitude_range_deg" in summary:
        lines.append(
            "- Solar-longitude range represented: "
            + _format_range(summary["solar_longitude_range_deg"], "degrees")
        )

    lines.extend(
        [
            "",
            "## Pressure by NASA season label",
            "",
            "Median pressure is grouped by the season labels supplied in the feed. "
            "Groups with fewer readings should be interpreted cautiously.",
            "",
            "| Feed season | Readings | Median pressure (Pa) |",
            "|---|---:|---:|",
        ]
    )
    pressure_by_season = (
        weather.dropna(subset=["season", "pressure_pa"])
        .groupby("season", sort=True)["pressure_pa"]
        .agg(["count", "median"])
        .rename(columns={"count": "readings", "median": "median_pressure"})
    )
    if pressure_by_season.empty:
        lines.append("| No usable season/pressure pairs | 0 | — |")
    else:
        def season_sort_key(label: object) -> tuple[int, str]:
            digits = "".join(character for character in str(label) if character.isdigit())
            return (int(digits) if digits else 10_000, str(label))

        for season in sorted(pressure_by_season.index, key=season_sort_key):
            row = pressure_by_season.loc[season]
            lines.append(
                f"| {season} | {int(row['readings'])} | "
                f"{row['median_pressure']:.2f} |"
            )

    outlier_count = summary.get("minimum_temperature_outlier_count", 0)
    lines.extend(
        [
            "",
            "## Minimum-temperature outlier review",
            "",
            f"The 21-observation rolling-median/MAD method flagged {outlier_count} "
            "candidate reading(s). These are points for inspection, not automatic proof "
            "of bad measurements. The rolling window follows observation rows, which "
            "may be separated by gaps in sol coverage.",
            "",
            "## Why pressure changes with the seasons",
            "",
            "Mars' seasonal polar caps exchange carbon dioxide with the atmosphere. "
            "As a polar cap warms in spring, frozen CO₂ sublimates into gas and adds "
            "mass to the atmosphere; in fall and winter, CO₂ condenses onto the cold "
            "cap and atmospheric mass decreases. Surface pressure reflects the mass "
            "of the air column above the rover, so this exchange creates a seasonal "
            "pressure cycle. NASA describes this effect in its [Curiosity pressure-cycle "
            "overview](https://science.nasa.gov/resource/pressure-cycles-on-mars/) and "
            "[Gale Crater seasonal pressure curve](https://science.nasa.gov/resource/seasonal-pressure-curve-peaks-at-gale-crater/).",
            "",
            "Curiosity samples one location in Gale Crater. Its pressure record can "
            "show the seasonal signal, but the chart alone does not isolate CO₂ exchange "
            "from local weather, the rover environment, measurement gaps, or other "
            "atmospheric circulation effects. The NASA outreach feed also notes that "
            "REMS does not measure continuously and that rover position, shade, and "
            "instrument condition can influence the observations.",
            "",
            "## Sources",
            "",
            "- [NASA/JPL Curiosity REMS outreach weather feed](https://mars.nasa.gov/rss/api/?feed=weather&category=msl&feedtype=json&ver=1.0)",
            "- [NASA: Pressure Cycles on Mars](https://science.nasa.gov/resource/pressure-cycles-on-mars/)",
            "- [NASA: Seasonal Pressure Curve Peaks at Gale Crater](https://science.nasa.gov/resource/seasonal-pressure-curve-peaks-at-gale-crater/)",
            "",
        ]
    )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text("\n".join(lines), encoding="utf-8")
