# GenAI Homework (IV–IX)

Assigned exercises spanning unit conversion, public APIs, CLI tools, SQLite inventory, async weather, and email validation. Each file is one homework module; names `GenAI-HW-*` map to assignment numbers, not internal concept ids.

**Key points:** Defensive validation and timeouts; `argparse` + env for APIs; SQL CRUD; sync vs async weather fetch; regex input verification.

## Files

### `GenAI-HW-IV.py`
**Unit conversion**: MPG to km/L with explicit constants, input validation (`math.isfinite`, non-negative mpg), and configurable decimal precision. Pure function style without external APIs.

### `GenAI-HW-V`
**TheMealDB recipe CLI**: `fetch_recipe` with timeout, HTTP error handling, and pretty printing of meal metadata and ingredients. Default dish name provided for quick runs.

### `GenAI-HW-VI`
**OMDb movie lookup CLI**: `argparse`, optional API key from flag or `OMDB_API_KEY`, structured exit codes, and `requests` to `omdbapi.com`. Demonstrates script-style tools with `.env` support.

### `GenAI-HW-VII`
**SQLite product inventory**: schema creation, seed data, insert-or-ignore, and queries over `products` with expiry dates. Reinforces CRUD from the Introduction branch in a graded shape.

### `GenAI-HW-VIII`
**Async vs sync weather**: blocking `requests` fetch compared with an async pathway using OpenWeatherMap and `OPEN_WEATHER_MAP` from `.env`. Highlights when to adopt asyncio for I/O-bound homework extensions.

### `GenAI-HW-IX`
**Email validation loop**: interactive REPL testing addresses against `EMAIL_PATTERN` until blank input exits. Focuses on practical regex and user messaging rather than network calls.
