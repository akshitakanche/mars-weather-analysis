"""Entry point for the Mars Weather Analysis project."""

import argparse
import json
from datetime import datetime
from pathlib import Path

from mars_weather.analysis import add_min_temperature_outliers, summarize_weather
from mars_weather.cleaning import clean_weather_data, feed_to_dataframe
from mars_weather.fetch import fetch_weather_feed, save_raw_feed
from mars_weather.reporting import write_analysis_report
from mars_weather.visualization import create_weather_plots


PROJECT_ROOT = Path(__file__).resolve().parent
RAW_DATA_PATH = PROJECT_ROOT / "data" / "raw_weather.json"
PROCESSED_DATA_PATH = PROJECT_ROOT / "data" / "curiosity_weather_cleaned.csv"
CLEANING_LOG_PATH = PROJECT_ROOT / "reports" / "data_cleaning_log.csv"
FINDINGS_PATH = PROJECT_ROOT / "reports" / "analysis_findings.md"
PLOTS_DIR = PROJECT_ROOT / "plots"
WEATHER_FEED_URL = (
    "https://mars.nasa.gov/rss/api/"
    "?feed=weather&category=msl&feedtype=json&ver=1.0"
)


def load_raw_feed(input_path: Path) -> dict:
    """Read a previously downloaded NASA response from disk."""
    with input_path.open("r", encoding="utf-8") as raw_file:
        return json.load(raw_file)


def latest_raw_feed_path() -> Path | None:
    """Return the newest saved raw feed, if one is available."""
    saved_feeds = sorted((PROJECT_ROOT / "data").glob("raw_weather*.json"))
    return saved_feeds[-1] if saved_feeds else None


def main() -> None:
    """Fetch the feed when needed, then report its observed structure."""
    parser = argparse.ArgumentParser(description="Inspect Curiosity weather data.")
    parser.add_argument(
        "--refresh",
        action="store_true",
        help="Fetch a fresh copy instead of using the saved raw feed.",
    )
    args = parser.parse_args()

    saved_feed_path = latest_raw_feed_path()
    if saved_feed_path is not None and not args.refresh:
        print(f"Using saved raw feed: {saved_feed_path}")
        weather_data = load_raw_feed(saved_feed_path)
        raw_data_path = saved_feed_path
    else:
        print("Fetching Curiosity REMS weather observations...")
        weather_data = fetch_weather_feed(WEATHER_FEED_URL)
        if saved_feed_path is None:
            raw_data_path = RAW_DATA_PATH
        else:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
            raw_data_path = PROJECT_ROOT / "data" / f"raw_weather_{timestamp}.json"
        save_raw_feed(weather_data, raw_data_path)

    top_level_keys = list(weather_data.keys())
    observations = weather_data.get("soles", [])
    print(f"Raw feed file: {raw_data_path}")
    print(f"Top-level keys: {top_level_keys}")
    print(f"Observation records (soles): {len(observations)}")

    if observations:
        first_record = observations[0]
        print(f"Example sol: {first_record.get('sol')}")
        print(f"Fields in that sol: {list(first_record.keys())}")

    raw_table = feed_to_dataframe(weather_data)
    cleaned_table, cleaning_log = clean_weather_data(raw_table)
    analyzed_table = add_min_temperature_outliers(cleaned_table)
    summary = summarize_weather(analyzed_table)

    PROCESSED_DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    analyzed_table.to_csv(PROCESSED_DATA_PATH, index=False, date_format="%Y-%m-%d")
    CLEANING_LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    cleaning_log.to_csv(CLEANING_LOG_PATH, index=False)
    plot_files = create_weather_plots(analyzed_table, PLOTS_DIR)
    write_analysis_report(analyzed_table, summary, FINDINGS_PATH)

    print(f"Cleaned data: {PROCESSED_DATA_PATH}")
    print(f"Cleaning log: {CLEANING_LOG_PATH}")
    print(f"Findings report: {FINDINGS_PATH}")
    print("Charts:")
    for plot_file in plot_files:
        print(f"  - {plot_file}")
    print(f"Rows retained after cleaning: {summary['observation_rows']}")
    print(
        "Candidate minimum-temperature outliers: "
        f"{summary.get('minimum_temperature_outlier_count', 0)}"
    )


if __name__ == "__main__":
    main()
