# API Fetching

Progressive exercises in calling public REST APIs with Python: loading secrets from the environment, composing URLs, parsing JSON, and handling binary image responses. Together they show how API keys, query parameters, and error handling show up in real client code.

**Key points:** `python-dotenv` for keys; `requests` for HTTP; separation of fetch, parse, and display logic; one external service per script (weather, recipes, API Ninjas).

## Files

### `API_Basics_I`
OpenWeatherMap weather lookup driven by a user-entered city. Loads `OPEN_WEATHER_MAP` from `.env`, builds a query URL with `appid` and units, and prints a formatted report from the JSON payload. Functions are passed as callables (`get_api_key`, `get_city`) so fetch logic stays testable. Timestamp fields are converted with timezone offset for readable local time.

### `API_Basics_II`
Recipe search against TheMealDB without an API key. Uses `urllib.parse.quote` for safe query strings, `requests.get` with a timeout, and `raise_for_status` for HTTP failures. `display_recipe` walks meal fields and ingredient keys to print category, area, and ingredients. Demonstrates public JSON APIs and defensive handling when the network or payload fails.

### `API_Basics_III`
Multi-endpoint client for API Ninjas (`NINJA_API_KEY`): jokes JSON, QR code PNG bytes, and related utilities. Shows header-based authentication (`X-Api-Key`), streaming/binary saves with Pillow, and typed helpers for user input. Illustrates when an API returns images instead of JSON and how to persist them locally.
