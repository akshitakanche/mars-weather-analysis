"""Turn the NASA feed into a tidy table and document cleaning decisions."""

from typing import Any

import pandas as pd


FIELD_NAMES = {
    "sol": "sol",
    "terrestrial_date": "terrestrial_date",
    "ls": "solar_longitude_deg",
    "season": "season",
    "min_temp": "min_temp_c",
    "max_temp": "max_temp_c",
    "pressure": "pressure_pa",
}

NUMERIC_COLUMNS = [
    "sol",
    "solar_longitude_deg",
    "min_temp_c",
    "max_temp_c",
    "pressure_pa",
]

MISSING_MARKERS = {"", "--", "-", "n/a", "na", "null", "none"}


def feed_to_dataframe(weather_data: dict[str, Any]) -> pd.DataFrame:
    """Extract the feed's `soles` list into one row per observation."""
    observations = weather_data.get("soles")
    if not isinstance(observations, list):
        raise ValueError("Expected the NASA feed to contain a 'soles' list.")

    rows = []
    for observation in observations:
        if not isinstance(observation, dict):
            continue
        row = {
            clean_name: observation.get(feed_name)
            for feed_name, clean_name in FIELD_NAMES.items()
        }
        rows.append(row)

    if not rows:
        raise ValueError("The NASA feed contains no usable sol records.")

    return pd.DataFrame(rows, columns=list(FIELD_NAMES.values()))


def clean_weather_data(
    raw_dataframe: pd.DataFrame,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Convert measurements to numeric values and return an audit log.

    Missing measurements stay missing. Duplicate sols are counted and kept so
    this function never discards observations without an explicit reason.
    """
    cleaned = raw_dataframe.copy()
    log_entries = []
    row_count = len(cleaned)

    log_entries.append(
        {
            "stage": "record_retention",
            "field": "all",
            "rows_checked": row_count,
            "count": 0,
            "details": (
                f"Input rows: {row_count}; output rows: {row_count}; "
                "no observation rows were removed."
            ),
        }
    )

    duplicate_sol_rows = int(cleaned["sol"].duplicated(keep="first").sum())
    log_entries.append(
        {
            "stage": "duplicate_check",
            "field": "sol",
            "rows_checked": row_count,
            "count": duplicate_sol_rows,
            "details": "Repeated sol rows were kept; no records were removed.",
        }
    )

    for column in NUMERIC_COLUMNS:
        original_values = cleaned[column]
        text_values = original_values.astype("string").str.strip()
        is_missing_marker = text_values.str.casefold().isin(MISSING_MARKERS)
        source_missing = original_values.isna()

        values_without_markers = original_values.mask(is_missing_marker, pd.NA)
        numeric_values = pd.to_numeric(values_without_markers, errors="coerce")
        invalid_text = (
            numeric_values.isna() & ~source_missing & ~is_missing_marker
        )

        cleaned[column] = numeric_values
        log_entries.append(
            {
                "stage": "numeric_conversion",
                "field": column,
                "rows_checked": row_count,
                "count": int(invalid_text.sum()),
                "details": (
                    f"Missing before: {int(source_missing.sum())}; "
                    f"missing markers: {int(is_missing_marker.sum())}; "
                    f"non-numeric text: {int(invalid_text.sum())}; "
                    f"missing after: {int(cleaned[column].isna().sum())}."
                ),
            }
        )

    cleaned["terrestrial_date"] = pd.to_datetime(
        cleaned["terrestrial_date"], errors="coerce"
    )
    date_missing = int(cleaned["terrestrial_date"].isna().sum())
    log_entries.append(
        {
            "stage": "date_conversion",
            "field": "terrestrial_date",
            "rows_checked": row_count,
            "count": date_missing,
            "details": f"Unparseable or missing dates after conversion: {date_missing}.",
        }
    )

    cleaned = cleaned.sort_values("sol", kind="stable", na_position="last")
    cleaned = cleaned.reset_index(drop=True)

    missing_counts = cleaned.isna().sum()
    for column, missing_count in missing_counts.items():
        log_entries.append(
            {
                "stage": "missing_value_summary",
                "field": column,
                "rows_checked": row_count,
                "count": int(missing_count),
                "details": "Missing values were retained; no values were imputed.",
            }
        )

    cleaning_log = pd.DataFrame(
        log_entries,
        columns=["stage", "field", "rows_checked", "count", "details"],
    )
    return cleaned, cleaning_log
