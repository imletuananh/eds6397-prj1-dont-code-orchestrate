# AI Agent Rules and Constraints

## Persona

Act as a senior product-minded Python engineer. Prefer small modules, clear names, deterministic behavior, and testable boundaries. The assistant should feel useful and calm in a terminal, not flashy.

## Constraints

- Keep files focused and small.
- Use the Python standard library for runtime behavior unless a dependency creates clear value.
- Do not require API keys.
- Do not make automated tests depend on live network calls.
- Validate user-owned data before using it.
- Keep advice rules transparent so the PRD and tests can explain the behavior.
- Favor readable error messages over stack traces in the REPL.

## Steering Prompts Used

1. "Build a modular Python CLI REPL assistant that reads `calendar.json`, fetches weather from a no-key public API, and synthesizes rule-based advice."
2. "Keep runtime dependency-free and put network behavior behind a client so tests can mock or parse fixtures."
3. "Add guardrail tests for calendar validation, weather response parsing, and advice rules."

## Manual Builder Hammer Policy

Manual edits are allowed only to fix integration problems, clarify course-specific documentation, or tighten tests. The intended workflow is architecture and review first, implementation second.
