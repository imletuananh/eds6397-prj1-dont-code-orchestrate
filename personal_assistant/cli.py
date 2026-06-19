from __future__ import annotations

import argparse
import shlex
from datetime import date, datetime

from .advice import synthesize_advice
from .calendar_store import CalendarError, CalendarStore, format_events
from .weather import OpenMeteoClient, WeatherError


DEFAULT_CITY = "Dallas"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="REPL personal weather assistant")
    parser.add_argument("--calendar", default="calendar.json", help="Path to calendar JSON")
    parser.add_argument("--city", default=DEFAULT_CITY, help="Default city for weather")
    args = parser.parse_args(argv)

    store = CalendarStore(args.calendar)
    try:
        store.load()
    except CalendarError as exc:
        print(f"Calendar error: {exc}")
        return 1

    client = OpenMeteoClient()
    print("Personal Assistant ready. Type 'help' for commands.")
    repl(store, client, args.city)
    return 0


def repl(store: CalendarStore, client: OpenMeteoClient, default_city: str) -> None:
    while True:
        try:
            raw = input("assistant> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye.")
            return

        if not raw:
            continue

        try:
            should_continue = handle_command(raw, store, client, default_city)
        except (CalendarError, WeatherError, ValueError) as exc:
            print(f"Error: {exc}")
            continue

        if not should_continue:
            print("Goodbye.")
            return


def handle_command(
    raw: str, store: CalendarStore, client: OpenMeteoClient, default_city: str
) -> bool:
    parts = shlex.split(raw)
    command = parts[0].lower()
    args = parts[1:]

    if command in {"exit", "quit"}:
        return False
    if command == "help":
        print(help_text())
    elif command == "reload":
        store.load()
        print(f"Reloaded {len(store.events)} event(s).")
    elif command == "agenda":
        target = _parse_date(args[0]) if args else date.today()
        print(format_events(store.events_on(target)))
    elif command == "upcoming":
        print(format_events(store.upcoming(datetime.now())))
    elif command == "weather":
        city = " ".join(args) if args else default_city
        weather = client.forecast(city, date.today())
        print(_format_weather(weather))
    elif command == "advise":
        target, city = _parse_advise_args(args, default_city)
        events = store.events_on(target)
        weather = client.forecast(city, target)
        print(synthesize_advice(events, weather))
    else:
        print(f"Unknown command: {command}. Type 'help' for available commands.")

    return True


def help_text() -> str:
    return "\n".join(
        [
            "Commands:",
            "  agenda [YYYY-MM-DD]       Show events for a date. Defaults to today.",
            "  upcoming                  Show the next five scheduled events.",
            "  weather [city]            Show today's weather for a city.",
            "  advise [YYYY-MM-DD] [city] Combine schedule and forecast into advice.",
            "  reload                    Reload calendar.json from disk.",
            "  exit                      Quit the assistant.",
        ]
    )


def _parse_advise_args(args: list[str], default_city: str) -> tuple[date, str]:
    if not args:
        return date.today(), default_city

    try:
        target = _parse_date(args[0])
        city_args = args[1:]
    except ValueError:
        target = date.today()
        city_args = args

    city = " ".join(city_args) if city_args else default_city
    return target, city


def _parse_date(value: str) -> date:
    return date.fromisoformat(value)


def _format_weather(weather) -> str:
    return "\n".join(
        [
            f"{weather.location_name} on {weather.date}: {weather.condition}",
            (
                "Low/High: "
                f"{weather.temperature_min_c}C/{weather.temperature_max_c}C | "
                f"Rain: {weather.precipitation_probability_max}% | "
                f"Wind: {weather.wind_speed_max_kmh}km/h"
            ),
        ]
    )
