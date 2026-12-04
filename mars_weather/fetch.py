"""Download and save the NASA Curiosity REMS outreach weather feed."""

import json
from pathlib import Path
from typing import Any

import requests


def fetch_weather_feed(url: str) -> dict[str, Any]:
    """Request the weather feed and return the decoded JSON object."""
    response = requests.get(
        url,
        headers={
            "User-Agent": "MarsWeatherAnalysis/1.0",
            "Accept": "application/json",
        },
        timeout=30,
    )
    response.raise_for_status()

    weather_data = response.json()
    if not isinstance(weather_data, dict):
        raise ValueError("Expected the NASA weather feed to be a JSON object.")

    return weather_data


def save_raw_feed(weather_data: dict[str, Any], output_path: Path) -> None:
    """Save the original feed without replacing an existing file."""
    if output_path.exists():
        raise FileExistsError(
            f"Refusing to replace existing raw data file: {output_path}"
        )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8") as raw_file:
        json.dump(weather_data, raw_file, indent=2, ensure_ascii=False)
        raw_file.write("\n")
