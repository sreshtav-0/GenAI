# Async Ops

A staircase from blocking HTTP to structured asyncio programs: comparing sync vs async fetch times, tasks and `gather`, event-loop scheduling, concurrency limits, and production-style retries with `aiohttp`.

**Key points:** `asyncio.to_thread` for wrapping blocking `requests`; `create_task` / `gather`; semaphores for rate limiting; resilient async clients with timeouts and retries.

## Files

### `ASync_Await_I`
Side-by-side timing of synchronous `requests.get` loops versus `asyncio.to_thread` + `gather` over multiple URLs. Colored logging makes interleaving visible so the win from overlapping I/O is obvious. Good first proof that async helps when work is I/O-bound, not CPU-bound.

### `Async_Await_II`
Introduces `async def`, `await asyncio.sleep`, and `asyncio.gather` with named coroutines (`greet`). Shows sequential `await` versus concurrent scheduling and returned results from coroutines. Reinforces that async functions must be driven by an event loop (`asyncio.run(main())`).

### `Async_Await_III`
Documents what the **event loop** does (track tasks, cooperative switch on I/O waits) and demonstrates `asyncio.create_task` with staggered `await` order. Completed task results are collected explicitly. Useful mental model before touching HTTP clients.

### `Async_Await_IV`
Concurrent OpenWeatherMap fetches with **`aiohttp`** and a **`asyncio.Semaphore`** to cap parallel requests. Each worker acquires the semaphore before `session.get`, logging wait vs active fetch. Shows how to avoid hammering an API when fanning out many calls.

### `Async_Await_V`
End-to-end async recipe/weather-style client with `safe_api_call`: configurable retries, timeouts, optional headers, and JSON parsing via `aiohttp`. Loads base URLs and keys from the environment (`dotenv`). Demonstrates patterns you would keep in a small async service layer.
