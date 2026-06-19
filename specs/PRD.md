# Product Requirements Document: CLI Personal Assistant

## Summary

Build a command-line REPL assistant that reads a local `calendar.json`, fetches weather forecasts from Open-Meteo, and synthesizes practical schedule advice with transparent rules.

## Users

- Primary user: a student or working learner coordinating classes, study blocks, and local errands.
- Secondary user: the course evaluator checking modularity, guardrails, and orchestration discipline.

## Goals

- Provide a fast terminal workflow for agenda, weather, and advice.
- Avoid API keys so the project is easy to run and review.
- Keep logic modular enough that an AI coding agent can extend one layer without rewriting the system.
- Prove the schedule parsing, weather parsing, and advice rules with automated tests.

## Non-Goals

- No hosted web app.
- No persistent database beyond `calendar.json`.
- No LLM call at runtime. Advice is rule-based so behavior is deterministic, testable, and inexpensive.

## User Stories

- As a user, I can run `python -m personal_assistant` and enter commands in a REPL.
- As a user, I can type `agenda` to see today's events from `calendar.json`.
- As a user, I can type `weather Dallas` to fetch today's forecast.
- As a user, I can type `advise 2026-06-21 Dallas` to receive combined weather and calendar guidance.
- As a maintainer, I can run tests without making network calls.

## Functional Requirements

- Load a JSON calendar file containing a list of events.
- Validate each event has `title`, `start`, `end`, and `location`.
- Parse `start` and `end` as ISO-8601 datetimes.
- Fetch coordinates through Open-Meteo Geocoding API.
- Fetch daily forecast through Open-Meteo Forecast API.
- Generate advice from deterministic weather and calendar rules.
- Provide REPL commands: `help`, `agenda`, `upcoming`, `weather`, `advise`, `reload`, and `exit`.
- Use `calendar.json` as the default calendar path.
- Use `Dallas` as the default weather city when the user does not provide one.
- Keep all command output plain text so it can be read in any terminal.

## Data Contract

`calendar.json` must be a list:

```json
[
  {
    "title": "Campus study group",
    "start": "2026-06-19T14:00:00",
    "end": "2026-06-19T15:30:00",
    "location": "University campus lawn"
  }
]
```

## Advice Rules

- Rain probability at or above 45% recommends an umbrella or rain jacket.
- Outdoor events with rain probability at or above 35% recommend an indoor backup.
- High temperature at or above 32C recommends water and heat breaks.
- Low temperature at or below 6C recommends a warm layer.
- Wind at or above 30 km/h recommends extra travel time and securing loose items.
- Events before 9:00 recommend packing the night before.
- If no rule triggers, return a no-conflict message.

Outdoor events are detected with a transparent keyword heuristic over the event title and location. The first version should treat these terms as outdoor signals: `beach`, `campus`, `field`, `garden`, `hike`, `outdoor`, `park`, `patio`, `stadium`, `trail`, and `walk`.

## Reference Behavior

The REPL prompt must be:

```text
assistant>
```

The `advise` command combines the target date's events with the target city's forecast. Its output must include:

- Weather location, date, and condition.
- Low/high temperature, rain probability, and wind speed.
- Count of scheduled events for that date, or a message that the calendar is open.
- An `Advice:` section with one bullet per recommendation.

Example shape:

```text
assistant> advise 2026-06-19 Dallas
Weather for Dallas, Texas, United States on 2026-06-19: Thunderstorm.
Low/High: 23.1C/29.6C. Rain chance: 63%. Max wind: 25.6km/h.
You have 2 scheduled event(s).
Advice:
- Carry an umbrella or rain jacket.
- Have an indoor backup for outdoor event(s): Campus study group.
- Prep your bag the night before your early event.
```

The exact weather numbers may vary because Open-Meteo forecasts update over time, but the output structure and rule-triggered advice must stay stable.

## Architecture

- `personal_assistant/cli.py`: REPL and command routing.
- `personal_assistant/calendar_store.py`: calendar loading, validation, and filtering.
- `personal_assistant/weather.py`: Open-Meteo API integration and response parsing.
- `personal_assistant/advice.py`: deterministic synthesis rules.
- `personal_assistant/models.py`: shared dataclasses.
- `tests/`: automated guardrails using standard-library `unittest`.

The CLI layer may print and parse commands, but it must not own calendar validation, weather interpretation, or advice synthesis. Those behaviors belong in their dedicated modules so a future AI agent can modify one concern at a time without changing the whole app.

## API Choice

The project uses Open-Meteo because it is free for non-commercial use and does not require an API key. The forecast endpoint returns JSON daily forecasts, and the geocoding endpoint turns city names into coordinates.

References:

- https://open-meteo.com/en/docs
- https://open-meteo.com/en/docs/geocoding-api

## Success Metrics

- `python -m unittest discover -s tests` passes.
- The REPL starts successfully with the included `calendar.json`.
- The advice output includes both weather context and schedule-aware recommendations.

## Risks

- Network calls can fail; the CLI catches weather errors and keeps the REPL alive.
- Open-Meteo forecast range is limited; dates outside the available window return a clear error.
- City names can be ambiguous; the first geocoding result is used for simplicity.
