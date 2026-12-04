"""Summaries and rolling-median outlier detection for weather observations."""

from typing import Any

import pandas as pd


def add_min_temperature_outliers(
    weather: pd.DataFrame,
    window: int = 21,
    mad_multiplier: float = 3.5,
) -> pd.DataFrame:
    """Flag local minimum-temperature outliers using a rolling median/MAD.

    The returned columns show the local median, robust distance threshold, and
    a nullable Boolean flag. A missing flag means there was not enough nearby
    data to make a reliable comparison.
    """
    if window < 3:
        raise ValueError("The rolling window must be at least 3 observations.")
    if window % 2 == 0:
        raise ValueError("Use an odd rolling window so it has a clear center.")

    result = weather.copy()
    values = result["min_temp_c"].astype(float)
    min_periods = max(3, window // 2)

    rolling_median = values.rolling(
        window=window,
        center=True,
        min_periods=min_periods,
    ).median()
    absolute_deviation = (values - rolling_median).abs()
    rolling_mad = absolute_deviation.rolling(
        window=window,
        center=True,
        min_periods=min_periods,
    ).median()

    # 1.4826 rescales MAD to be comparable with standard deviation for normal
    # data. The median and MAD still work well when occasional spikes exist.
    robust_threshold = mad_multiplier * 1.4826 * rolling_mad
    can_compare = (
        values.notna()
        & rolling_median.notna()
        & rolling_mad.notna()
        & rolling_mad.gt(0)
    )

    outlier_flags = pd.Series(pd.NA, index=result.index, dtype="boolean")
    outlier_flags.loc[can_compare] = (
        absolute_deviation.loc[can_compare] > robust_threshold.loc[can_compare]
    )

    result["min_temp_rolling_median_c"] = rolling_median
    result["min_temp_rolling_mad_c"] = rolling_mad
    result["min_temp_outlier"] = outlier_flags
    return result


def summarize_weather(weather: pd.DataFrame) -> dict[str, Any]:
    """Calculate data-backed overview statistics for the cleaned observations."""
    temperature = weather["min_temp_c"].dropna()
    pressure = weather["pressure_pa"].dropna()
    solar_longitude = weather["solar_longitude_deg"].dropna()

    summary: dict[str, Any] = {
        "observation_rows": int(len(weather)),
        "min_temperature_readings": int(temperature.size),
        "pressure_readings": int(pressure.size),
        "solar_longitude_readings": int(solar_longitude.size),
    }

    if not temperature.empty:
        summary["minimum_temperature_range_c"] = [
            float(temperature.min()),
            float(temperature.max()),
        ]
        summary["minimum_temperature_median_c"] = float(temperature.median())

    maximum_temperature = weather["max_temp_c"].dropna()
    if not maximum_temperature.empty:
        summary["maximum_temperature_range_c"] = [
            float(maximum_temperature.min()),
            float(maximum_temperature.max()),
        ]
        summary["maximum_temperature_median_c"] = float(
            maximum_temperature.median()
        )

    if not pressure.empty:
        summary["pressure_range_pa"] = [float(pressure.min()), float(pressure.max())]
        summary["pressure_median_pa"] = float(pressure.median())

    if not solar_longitude.empty:
        summary["solar_longitude_range_deg"] = [
            float(solar_longitude.min()),
            float(solar_longitude.max()),
        ]

    if "min_temp_outlier" in weather.columns:
        flagged = weather["min_temp_outlier"].fillna(False)
        summary["minimum_temperature_outlier_count"] = int(flagged.sum())

    if weather["terrestrial_date"].notna().any():
        valid_dates = weather["terrestrial_date"].dropna()
        summary["terrestrial_date_range"] = [
            valid_dates.min().date().isoformat(),
            valid_dates.max().date().isoformat(),
        ]

    return summary
