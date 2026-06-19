import contextlib
import io
import json
import tempfile
import unittest
from datetime import date
from pathlib import Path

from personal_assistant.calendar_store import CalendarStore
from personal_assistant.cli import handle_command
from personal_assistant.models import WeatherSummary


class FakeWeatherClient:
    def __init__(self):
        self.calls = []

    def forecast(self, city, target_date):
        self.calls.append((city, target_date))
        return WeatherSummary(
            location_name=f"{city}, Texas, United States",
            date=target_date.isoformat(),
            condition="Moderate rain",
            temperature_min_c=23.0,
            temperature_max_c=30.0,
            precipitation_probability_max=70,
            wind_speed_max_kmh=18.0,
        )


class CliCommandTests(unittest.TestCase):
    def test_advise_routes_calendar_and_weather_into_advice(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "calendar.json"
            path.write_text(
                json.dumps(
                    [
                        {
                            "title": "Campus study group",
                            "start": "2026-06-19T14:00:00",
                            "end": "2026-06-19T15:30:00",
                            "location": "University campus lawn",
                        }
                    ]
                ),
                encoding="utf-8",
            )
            store = CalendarStore(path)
            store.load()
            client = FakeWeatherClient()

            buffer = io.StringIO()
            with contextlib.redirect_stdout(buffer):
                should_continue = handle_command(
                    "advise 2026-06-19 Dallas", store, client, "Dallas"
                )

        output = buffer.getvalue()
        self.assertTrue(should_continue)
        self.assertEqual([("Dallas", date(2026, 6, 19))], client.calls)
        self.assertIn("Weather for Dallas, Texas, United States", output)
        self.assertIn("You have 1 scheduled event(s).", output)
        self.assertIn("Carry an umbrella", output)
        self.assertIn("indoor backup", output)

    def test_exit_command_stops_repl_loop(self):
        store = object()
        client = object()

        self.assertFalse(handle_command("exit", store, client, "Dallas"))


if __name__ == "__main__":
    unittest.main()
