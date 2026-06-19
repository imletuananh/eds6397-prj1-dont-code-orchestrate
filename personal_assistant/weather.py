from __future__ import annotations

import json
from datetime import date
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from .models import WeatherSummary


class WeatherError(RuntimeError):
    """Raised when weather data cannot be fetched or interpreted."""


class OpenMeteoClient:
    geocoding_base_url = "https://geocoding-api.open-meteo.com/v1/search"
    forecast_base_url = "https://api.open-meteo.com/v1/forecast"

    def __init__(self, timeout_seconds: int = 10) -> None:
        self.timeout_seconds = timeout_seconds

    def forecast(self, city: str, target_date: date) -> WeatherSummary:
        place = self.geocode(city)
        payload = self._get_json(
            self.forecast_base_url,
            {
                "latitude": place["latitude"],
                "longitude": place["longitude"],
                "daily": ",".join(
                    [
                        "weather_code",
                        "temperature_2m_max",
                        "temperature_2m_min",
                        "precipitation_probability_max",
                        "wind_speed_10m_max",
                    ]
                ),
                "timezone": "auto",
                "forecast_days": 7,
            },
        )
        return parse_daily_forecast(payload, target_date, place["label"])

    def geocode(self, city: str) -> dict[str, Any]:
        payload = self._get_json(
            self.geocoding_base_url,
            {"name": city, "count": 1, "language": "en", "format": "json"},
        )
        results = payload.get("results") or []
        if not results:
            raise WeatherError(f"Could not find coordinates for '{city}'.")

        result = results[0]
        country = result.get("country", "")
        admin = result.get("admin1", "")
        label_parts = [result.get("name", city), admin, country]
        return {
            "latitude": result["latitude"],
            "longitude": result["longitude"],
            "label": ", ".join(part for part in label_parts if part),
        }

    def _get_json(self, base_url: str, params: dict[str, Any]) -> dict[str, Any]:
        url = f"{base_url}?{urlencode(params)}"
        request = Request(url, headers={"User-Agent": "eds6397-personal-assistant/0.1"})
        try:
            with urlopen(request, timeout=self.timeout_seconds) as response:
                body = response.read().decode("utf-8")
        except (HTTPError, URLError, TimeoutError) as exc:
            raise WeatherError(f"Weather service request failed: {exc}") from exc

        try:
            return json.loads(body)
        except json.JSONDecodeError as exc:
            raise WeatherError("Weather service returned invalid JSON.") from exc


def parse_daily_forecast(
    payload: dict[str, Any], target_date: date, location_name: str
) -> WeatherSummary:
    daily = payload.get("daily")
    if not isinstance(daily, dict):
        raise WeatherError("Forecast response did not include daily weather data.")

    dates = daily.get("time") or []
    target = target_date.isoformat()
    if target not in dates:
        raise WeatherError(
            f"Forecast for {target} is outside the available 7-day forecast window."
        )

    index = dates.index(target)
    return WeatherSummary(
        location_name=location_name,
        date=target,
        condition=weather_code_to_text(_at(daily, "weather_code", index)),
        temperature_min_c=_at(daily, "temperature_2m_min", index),
        temperature_max_c=_at(daily, "temperature_2m_max", index),
        precipitation_probability_max=_at(
            daily, "precipitation_probability_max", index
        ),
        wind_speed_max_kmh=_at(daily, "wind_speed_10m_max", index),
    )


def _at(daily: dict[str, Any], key: str, index: int) -> Any:
    values = daily.get(key) or []
    return values[index] if index < len(values) else None


def weather_code_to_text(code: object) -> str:
    mapping = {
        0: "Clear sky",
        1: "Mainly clear",
        2: "Partly cloudy",
        3: "Overcast",
        45: "Fog",
        48: "Depositing rime fog",
        51: "Light drizzle",
        53: "Moderate drizzle",
        55: "Dense drizzle",
        61: "Slight rain",
        63: "Moderate rain",
        65: "Heavy rain",
        71: "Slight snow",
        73: "Moderate snow",
        75: "Heavy snow",
        80: "Slight rain showers",
        81: "Moderate rain showers",
        82: "Violent rain showers",
        95: "Thunderstorm",
        96: "Thunderstorm with hail",
        99: "Thunderstorm with heavy hail",
    }
    return mapping.get(code, "Unknown conditions")
