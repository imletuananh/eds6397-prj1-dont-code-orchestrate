# EDS6397 Project 1: Don't Code, Orchestrate

A CLI-based Personal Assistant that reads a local schedule, fetches weather from Open-Meteo, and synthesizes practical advice in a REPL.

## Quick Start

```powershell
python -m personal_assistant
```

Optional defaults:

```powershell
python -m personal_assistant --calendar calendar.json --city Dallas
```

## REPL Commands

```text
help                       Show commands
agenda [YYYY-MM-DD]        Show events for a date, defaulting to today
upcoming                   Show the next five upcoming events
weather [city]             Fetch today's weather for a city
advise [YYYY-MM-DD] [city] Combine schedule and forecast into advice
reload                     Reload calendar.json
exit                       Quit
```

Example:

```text
assistant> advise 2026-06-21 Dallas
```

## Project Structure

```text
personal_assistant/
  advice.py          Rule-based synthesis
  calendar_store.py  Local calendar loading and validation
  cli.py             REPL command routing
  models.py          Dataclasses
  weather.py         Open-Meteo integration
specs/PRD.md         Product source of truth
docs/rules.md        Agent persona and constraints
tests/               Automated guardrails
calendar.json        Example local schedule
```

## Tests

```powershell
python -m unittest discover -s tests
```

The tests avoid live network calls. They cover calendar validation, event filtering, forecast parsing, weather-code labeling, and advice rules.

## Vibe Report

**Where did the AI's vibe drift?**  
The first drift was scope creep. The assistant could have become a mini platform with accounts, databases, notifications, and LLM calls. I redirected the build toward the assignment's real center: a small professional REPL, local schedule data, a no-key weather API, and deterministic advice that can be tested. The second drift was presentation polish; I kept the UI plain text because the rubric rewards orchestration, guardrails, and intent more than decoration.

**When did I use the Builder Hammer?**  
I used the Builder Hammer when integration choices affected reliability. I kept the weather layer dependency-free with `urllib`, chose Open-Meteo to avoid API keys, and made the advice engine rule-based instead of LLM-powered. I also tightened the PRD after review by adding reference output, default city behavior, and the outdoor-event keyword heuristic so a fresh AI model would preserve the same product intent.

**Most successful steering prompt**  
"Build a modular Python CLI REPL assistant that reads `calendar.json`, fetches weather from a no-key public API, and synthesizes rule-based advice. Keep runtime dependency-free, isolate the API client, keep all tests off the live network, and document the exact product behavior in the PRD so another AI could rebuild it without losing the vibe."

**Context management lesson**  
The most useful steering move was separating intent from implementation. The PRD defines the product contract, `docs/rules.md` defines the agent constraints, and tests define the non-negotiable behavior. That gave the AI room to implement while keeping the system from drifting into a different app.

## API Note

This project uses Open-Meteo Forecast and Geocoding APIs. They do not require an API key for this non-commercial class project.
