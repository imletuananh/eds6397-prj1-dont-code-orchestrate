import unittest
from datetime import datetime

from personal_assistant.advice import synthesize_advice
from personal_assistant.models import Event, WeatherSummary


class AdviceTests(unittest.TestCase):
    def test_flags_rain_for_outdoor_event(self):
        event = Event(
            title="Study walk",
            start=datetime(2026, 6, 19, 14),
            end=datetime(2026, 6, 19, 15),
            location="Campus trail",
        )
        weather = WeatherSummary(
            location_name="Dallas, Texas, United States",
            date="2026-06-19",
            condition="Moderate rain",
            temperature_min_c=22,
            temperature_max_c=29,
            precipitation_probability_max=70,
            wind_speed_max_kmh=12,
        )

        advice = synthesize_advice((event,), weather)

        self.assertIn("Carry an umbrella", advice)
        self.assertIn("indoor backup", advice)

    def test_flags_heat_wind_and_early_event(self):
        event = Event(
            title="Lecture prep",
            start=datetime(2026, 6, 19, 8),
            end=datetime(2026, 6, 19, 9),
            location="Home office",
        )
        weather = WeatherSummary(
            location_name="Austin, Texas, United States",
            date="2026-06-19",
            condition="Clear sky",
            temperature_min_c=25,
            temperature_max_c=35,
            precipitation_probability_max=10,
            wind_speed_max_kmh=34,
        )

        advice = synthesize_advice((event,), weather)

        self.assertIn("Bring water", advice)
        self.assertIn("secure loose items", advice)
        self.assertIn("Prep your bag", advice)

    def test_no_conflicts_falls_back_to_normal_plan(self):
        weather = WeatherSummary(
            location_name="Dallas, Texas, United States",
            date="2026-06-19",
            condition="Partly cloudy",
            temperature_min_c=19,
            temperature_max_c=26,
            precipitation_probability_max=5,
            wind_speed_max_kmh=8,
        )

        advice = synthesize_advice((), weather)

        self.assertIn("calendar is open", advice)
        self.assertIn("No major weather conflicts", advice)


if __name__ == "__main__":
    unittest.main()
