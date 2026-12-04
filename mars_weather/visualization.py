"""Create labeled charts from cleaned Curiosity weather observations."""

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


def create_weather_plots(weather: pd.DataFrame, output_dir: Path) -> list[Path]:
    """Save three PNG charts and return their file paths."""
    output_dir.mkdir(parents=True, exist_ok=True)
    created_files = []

    temperature_data = weather.dropna(subset=["sol", "min_temp_c", "max_temp_c"])
    if not temperature_data.empty:
        figure, axis = plt.subplots(figsize=(11, 6))
        axis.plot(
            temperature_data["sol"],
            temperature_data["min_temp_c"],
            color="#2a6fbb",
            linewidth=1.4,
            label="Minimum air temperature",
        )
        axis.plot(
            temperature_data["sol"],
            temperature_data["max_temp_c"],
            color="#d45b43",
            linewidth=1.4,
            label="Maximum air temperature",
        )
        axis.fill_between(
            temperature_data["sol"],
            temperature_data["min_temp_c"],
            temperature_data["max_temp_c"],
            color="#9bbce2",
            alpha=0.2,
            label="Daily temperature range",
        )
        axis.set_title("Curiosity air temperature by Martian sol")
        axis.set_xlabel("Curiosity sol (Martian day)")
        axis.set_ylabel("Air temperature (°C)")
        axis.grid(True, alpha=0.25)
        axis.legend(frameon=False)
        figure.tight_layout()
        path = output_dir / "temperature_range.png"
        figure.savefig(path, dpi=180, bbox_inches="tight")
        plt.close(figure)
        created_files.append(path)

    pressure_data = weather.dropna(subset=["solar_longitude_deg", "pressure_pa", "sol"])
    if not pressure_data.empty:
        figure, axis = plt.subplots(figsize=(10, 6))
        points = axis.scatter(
            pressure_data["solar_longitude_deg"],
            pressure_data["pressure_pa"],
            c=pressure_data["sol"],
            cmap="viridis",
            alpha=0.72,
            s=24,
            edgecolors="none",
        )
        colorbar = figure.colorbar(points, ax=axis)
        colorbar.set_label("Curiosity sol")
        axis.set_xlim(0, 360)
        axis.set_xticks(range(0, 361, 45))
        axis.set_title("Atmospheric pressure across Mars' seasonal orbit")
        axis.set_xlabel("Solar longitude, Ls (degrees)")
        axis.set_ylabel("Atmospheric pressure (Pa)")
        axis.grid(True, alpha=0.25)
        figure.tight_layout()
        path = output_dir / "pressure_by_solar_longitude.png"
        figure.savefig(path, dpi=180, bbox_inches="tight")
        plt.close(figure)
        created_files.append(path)

    outlier_data = weather.dropna(subset=["sol", "min_temp_c"])
    if not outlier_data.empty:
        figure, axis = plt.subplots(figsize=(11, 6))
        axis.plot(
            outlier_data["sol"],
            outlier_data["min_temp_c"],
            color="#8794a3",
            linewidth=1.1,
            label="Minimum air temperature",
        )

        if "min_temp_rolling_median_c" in outlier_data.columns:
            axis.plot(
                outlier_data["sol"],
                outlier_data["min_temp_rolling_median_c"],
                color="#2a6fbb",
                linewidth=1.7,
                label="21-observation rolling median",
            )

        flagged = outlier_data["min_temp_outlier"].fillna(False)
        flagged_data = outlier_data.loc[flagged]
        if not flagged_data.empty:
            axis.scatter(
                flagged_data["sol"],
                flagged_data["min_temp_c"],
                color="#cf3f36",
                marker="x",
                s=55,
                label="Candidate outlier",
                zorder=3,
            )
        else:
            axis.text(
                0.02,
                0.04,
                "No candidate outliers were flagged in the available data.",
                transform=axis.transAxes,
                fontsize=9,
            )

        axis.set_title("Minimum air temperature and local outlier flags")
        axis.set_xlabel("Curiosity sol (Martian day)")
        axis.set_ylabel("Minimum air temperature (°C)")
        axis.grid(True, alpha=0.25)
        axis.legend(frameon=False)
        figure.tight_layout()
        path = output_dir / "minimum_temperature_outliers.png"
        figure.savefig(path, dpi=180, bbox_inches="tight")
        plt.close(figure)
        created_files.append(path)

    return created_files
