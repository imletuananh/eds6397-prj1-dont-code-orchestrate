from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class Event:
    title: str
    start: datetime
    end: datetime
    location: str

    @property
    def is_outdoor_likely(self) -> bool:
        haystack = f"{self.title} {self.location}".lower()
        outdoor_terms = {
            "beach",
            "campus",
            "field",
            "garden",
            "hike",
            "outdoor",
            "park",
            "patio",
            "stadium",
            "trail",
            "walk",
        }
        return any(term in haystack for term in outdoor_terms)


@dataclass(frozen=True)
class WeatherSummary:
    location_name: str
    date: str
    condition: str
    temperature_min_c: float | None
    temperature_max_c: float | None
    precipitation_probability_max: int | None
    wind_speed_max_kmh: float | None

    @property
    def has_rain_risk(self) -> bool:
        return (self.precipitation_probability_max or 0) >= 45

    @property
    def is_hot(self) -> bool:
        return self.temperature_max_c is not None and self.temperature_max_c >= 32

    @property
    def is_cold(self) -> bool:
        return self.temperature_min_c is not None and self.temperature_min_c <= 6

    @property
    def is_windy(self) -> bool:
        return self.wind_speed_max_kmh is not None and self.wind_speed_max_kmh >= 30
