import json
import tempfile
import unittest
from datetime import date, datetime
from pathlib import Path

from personal_assistant.calendar_store import CalendarError, CalendarStore


class CalendarStoreTests(unittest.TestCase):
    def test_loads_and_sorts_events(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "calendar.json"
            path.write_text(
                json.dumps(
                    [
                        {
                            "title": "Later",
                            "start": "2026-06-20T12:00:00",
                            "end": "2026-06-20T13:00:00",
                            "location": "Room B",
                        },
                        {
                            "title": "Earlier",
                            "start": "2026-06-19T08:00:00",
                            "end": "2026-06-19T09:00:00",
                            "location": "Room A",
                        },
                    ]
                ),
                encoding="utf-8",
            )

            store = CalendarStore(path)
            events = store.load()

        self.assertEqual(["Earlier", "Later"], [event.title for event in events])

    def test_filters_events_on_date(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "calendar.json"
            path.write_text(
                json.dumps(
                    [
                        {
                            "title": "Target",
                            "start": "2026-06-19T08:00:00",
                            "end": "2026-06-19T09:00:00",
                            "location": "Room A",
                        },
                        {
                            "title": "Other",
                            "start": "2026-06-20T08:00:00",
                            "end": "2026-06-20T09:00:00",
                            "location": "Room B",
                        },
                    ]
                ),
                encoding="utf-8",
            )
            store = CalendarStore(path)
            store.load()

        self.assertEqual(["Target"], [event.title for event in store.events_on(date(2026, 6, 19))])

    def test_rejects_missing_required_field(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "calendar.json"
            path.write_text(
                json.dumps(
                    [
                        {
                            "title": "Broken",
                            "start": "2026-06-19T08:00:00",
                            "end": "2026-06-19T09:00:00",
                        }
                    ]
                ),
                encoding="utf-8",
            )

            with self.assertRaises(CalendarError):
                CalendarStore(path).load()

    def test_upcoming_ignores_finished_events(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "calendar.json"
            path.write_text(
                json.dumps(
                    [
                        {
                            "title": "Past",
                            "start": "2026-06-19T08:00:00",
                            "end": "2026-06-19T09:00:00",
                            "location": "Room A",
                        },
                        {
                            "title": "Future",
                            "start": "2026-06-19T10:00:00",
                            "end": "2026-06-19T11:00:00",
                            "location": "Room B",
                        },
                    ]
                ),
                encoding="utf-8",
            )
            store = CalendarStore(path)
            store.load()

        upcoming = store.upcoming(datetime(2026, 6, 19, 9, 30))
        self.assertEqual(["Future"], [event.title for event in upcoming])


if __name__ == "__main__":
    unittest.main()
