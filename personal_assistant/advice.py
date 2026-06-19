from __future__ import annotations

from .models import Event, WeatherSummary


def synthesize_advice(events: tuple[Event, ...], weather: WeatherSummary) -> str:
    lines = [
        f"Weather for {weather.location_name} on {weather.date}: {weather.condition}.",
        _weather_numbers(weather),
    ]

    if events:
        lines.append(f"You have {len(events)} scheduled event(s).")
    else:
        lines.append("Your calendar is open for this date.")

    recommendations = _recommendations(events, weather)
    lines.append("Advice:")
    lines.extend(f"- {item}" for item in recommendations)
    return "\n".join(lines)


def _weather_numbers(weather: WeatherSummary) -> str:
    low = _format_number(weather.temperature_min_c, "C")
    high = _format_number(weather.temperature_max_c, "C")
    rain = _format_number(weather.precipitation_probability_max, "%")
    wind = _format_number(weather.wind_speed_max_kmh, "km/h")
    return f"Low/High: {low}/{high}. Rain chance: {rain}. Max wind: {wind}."


def _recommendations(events: tuple[Event, ...], weather: WeatherSummary) -> list[str]:
    recommendations: list[str] = []

    outdoor_events = [event for event in events if event.is_outdoor_likely]
    if weather.has_rain_risk:
        recommendations.append("Carry an umbrella or rain jacket.")
    if outdoor_events and (weather.precipitation_probability_max or 0) >= 35:
        names = ", ".join(event.title for event in outdoor_events)
        recommendations.append(f"Have an indoor backup for outdoor event(s): {names}.")
    if weather.is_hot:
        recommendations.append("Bring water and plan for heat breaks.")
    if weather.is_cold:
        recommendations.append("Wear a warm layer before heading out.")
    if weather.is_windy:
        recommendations.append("Leave extra travel time and secure loose items.")
    if events and any(event.start.hour < 9 for event in events):
        recommendations.append("Prep your bag the night before your early event.")
    if not recommendations:
        recommendations.append("No major weather conflicts detected. Keep your normal plan.")

    return recommendations


def _format_number(value: float | int | None, suffix: str) -> str:
    if value is None:
        return "n/a"
    if isinstance(value, float) and value.is_integer():
        value = int(value)
    return f"{value}{suffix}"
