# AGENTS.md

Use Japanese for discussion and English for code, commands, APIs, and technical specifications.

## Project rules

- Keep the scanner read-only: it must never modify the inspected repository.
- Use the Python standard library for runtime code.
- Add tests for every new check or exit-code behavior.
- Avoid printing secret values; report only the file and finding type.
- Prefer deterministic output ordered by path and check code.
- Run `python -m pytest` before claiming success.

