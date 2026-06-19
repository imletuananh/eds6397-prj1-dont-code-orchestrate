import unittest
from datetime import date

from personal_assistant.weather import WeatherError, parse_daily_forecast, weather_code_to_text


class WeatherParsingTests(unittest.TestCase):
    def test_parse_daily_forecast_for_target_date(self):
        payload = {
            "daily": {
                "time": ["2026-06-19", "2026-06-20"],
                "weather_code": [2, 63],
                "temperature_2m_max": [31.5, 28.1],
                "temperature_2m_min": [23.2, 21.0],
                "precipitation_probability_max": [20, 65],
                "wind_speed_10m_max": [14.4, 26.0],
            }
        }

        summary = parse_daily_forecast(
            payload, date(2026, 6, 20), "Dallas, Texas, United States"
        )

        self.assertEqual("2026-06-20", summary.date)
        self.assertEqual("Moderate rain", summary.condition)
        self.assertEqual(65, summary.precipitation_probability_max)

    def test_missing_target_date_raises_weather_error(self):
        payload = {"daily": {"time": ["2026-06-19"]}}

        with self.assertRaises(WeatherError):
            parse_daily_forecast(payload, date(2026, 6, 26), "Dallas")

    def test_unknown_weather_code_has_safe_label(self):
        self.assertEqual("Unknown conditions", weather_code_to_text(777))


if __name__ == "__main__":
    unittest.main()
