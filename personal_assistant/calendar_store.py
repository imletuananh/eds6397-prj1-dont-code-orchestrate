from __future__ import annotations

import json
from datetime import date, datetime
from pathlib import Path
from typing import Iterable

from .models import Event


REQUIRED_EVENT_FIELDS = {"title", "start", "end", "location"}


class CalendarError(ValueError):
    """Raised when the local calendar file cannot be loaded safely."""


class CalendarStore:
    def __init__(self, path: str | Path) -> None:
        self.path = Path(path)
        self._events: list[Event] = []

    @property
    def events(self) -> tuple[Event, ...]:
        return tuple(self._events)

    def load(self) -> tuple[Event, ...]:
        if not self.path.exists():
            raise CalendarError(f"Calendar file not found: {self.path}")

        try:
            raw = json.loads(self.path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            raise CalendarError(f"Calendar JSON is invalid: {exc}") from exc

        if not isinstance(raw, list):
            raise CalendarError("Calendar must be a JSON list of event objects.")

        events = [self._parse_event(item, index) for index, item in enumerate(raw)]
        self._events = sorted(events, key=lambda event: event.start)
        return self.events

    def events_on(self, target: date) -> tuple[Event, ...]:
        return tuple(event for event in self._events if event.start.date() == target)

    def upcoming(self, now: datetime, limit: int = 5) -> tuple[Event, ...]:
        future_events = (event for event in self._events if event.end >= now)
        return tuple(sorted(future_events, key=lambda event: event.start)[:limit])

    @staticmethod
    def _parse_event(item: object, index: int) -> Event:
        if not isinstance(item, dict):
            raise CalendarError(f"Event #{index + 1} must be an object.")

        missing = REQUIRED_EVENT_FIELDS - item.keys()
        if missing:
            missing_fields = ", ".join(sorted(missing))
            raise CalendarError(f"Event #{index + 1} is missing: {missing_fields}.")

        try:
            start = datetime.fromisoformat(str(item["start"]))
            end = datetime.fromisoformat(str(item["end"]))
        except ValueError as exc:
            raise CalendarError(
                f"Event #{index + 1} has an invalid ISO-8601 start or end."
            ) from exc

        if end <= start:
            raise CalendarError(f"Event #{index + 1} must end after it starts.")

        return Event(
            title=str(item["title"]).strip(),
            start=start,
            end=end,
            location=str(item["location"]).strip(),
        )


def format_events(events: Iterable[Event]) -> str:
    rows = []
    for event in events:
        start = event.start.strftime("%Y-%m-%d %H:%M")
        end = event.end.strftime("%H:%M")
        rows.append(f"- {start}-{end} | {event.title} @ {event.location}")
    return "\n".join(rows) if rows else "No events found."
