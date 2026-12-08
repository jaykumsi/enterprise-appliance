# 44 · asyncio (Asynchronous Programming)

[All topics](README.md) · [Practice data](DATA_GUIDE.md) · Study material: [python-libraries/async](https://github.com/tinitiateprime/python/tree/main/python-libraries/async)

Subtopics: coroutines, tasks, gather and wait, timeouts, async context managers, async iterators and generators, queues, synchronisation primitives (Lock, Semaphore, Event), running blocking code in executors, streams and async HTTP. Sleeps are tiny (milliseconds) so answers run fast; HTTP examples use a local asyncio server.

Put `amerimed.py` in the same folder as your answer file and start with `from amerimed import *` whenever a question uses PATIENTS, ENCOUNTERS, CLAIMS or the other practice data.

## Beginner

### ASYNC-B01 · Coroutines

Write `async def greet(name)` that returns `"Hello <name>"` and run it with `asyncio.run`. Show that calling `greet("Maria")` without running it only
creates a coroutine object.

### ASYNC-B02 · await

Write `fetch_vitals(pid)` that awaits `asyncio.sleep(0.01)` (simulating I/O) and returns a reading; call it from `main()` for patient 101.

### ASYNC-B03 · Sequential vs concurrent

Fetch 3 lab results that each take 0.05 s: once sequentially (await one after another) and once concurrently with `asyncio.gather`. Show the
concurrent version takes about 0.05 s instead of 0.15 s.

### ASYNC-B04 · gather results

Use `asyncio.gather` to fetch names for patients 101-104 concurrently (simulated I/O); results come back in the order of the arguments.

### ASYNC-B05 · Tasks

Create tasks with `asyncio.create_task` for two background jobs (census and billing), do other work, then await both tasks.

### ASYNC-B06 · Timeouts

Wrap a slow call (0.2 s) in `asyncio.wait_for(..., timeout=0.05)` and catch `TimeoutError`.

### ASYNC-B07 · asyncio.timeout

Use the `async with asyncio.timeout(0.05):` context manager (Python 3.11+) for the same timeout.

### ASYNC-B08 · Exceptions in coroutines

Show that an exception raised inside a coroutine propagates to the `await`. Catch a `ValueError` from `parse_dose("abc")`.

### ASYNC-B09 · Async for

Write an async generator `stream_readings()` that yields 4 heart rates with a tiny sleep between them, and consume it with `async for`.

### ASYNC-B10 · Async comprehension

Use an async list comprehension to collect only readings above 80 from `stream_readings()`.

### ASYNC-B11 · Async context managers

Write a class with `__aenter__`/`__aexit__` (`ChartConnection`) that prints when it opens and closes, and use it with `async with`.

### ASYNC-B12 · Don't block the loop

Show that `time.sleep` blocks the event loop (two tasks run back to back) while `asyncio.sleep` lets them overlap. Measure both.

### ASYNC-B13 · Running a coroutine function per item

Compute copays for all encounters concurrently with a coroutine `copay(e)` (simulated pricing service delay) and `gather`.

### ASYNC-B14 · Task names and status

Create a named task (`name="nightly-census"`), check `task.done()` before and after awaiting, and print `task.get_name()`.

### ASYNC-B15 · Coroutine vs function

Use `inspect.iscoroutinefunction` to check two functions, and explain in a comment why you must `await` (or run) coroutines.

## Intermediate

### ASYNC-I01 · gather with errors

Run 4 lookups where one raises. Use `gather(..., return_exceptions=True)` so you get all results and errors instead of losing the successful ones.

### ASYNC-I02 · TaskGroup

Use `asyncio.TaskGroup` (Python 3.11+) to run 3 tasks; when one fails, the others are cancelled and an `ExceptionGroup` is raised. Handle it with
`except*`.

### ASYNC-I03 · asyncio.wait

Start 3 payer eligibility checks with different delays and use `asyncio.wait(..., return_when=FIRST_COMPLETED)` to act on the first answer, then
cancel the rest.

### ASYNC-I04 · as_completed

Process lab results as soon as each finishes with `asyncio.as_completed` and print them in completion order.

### ASYNC-I05 · Semaphore

Limit concurrency to 2 simultaneous "API calls" with `asyncio.Semaphore(2)` while fetching 6 patients; record the peak number running at once.

### ASYNC-I06 · Queue (producer/consumer)

Use an `asyncio.Queue`: a producer puts ENCOUNTERS on the queue; 2 consumer workers process them (tiny sleep) and record which worker handled
each. Stop the workers with `queue.join()` and cancellation.

### ASYNC-I07 · Lock

Show a race on a shared counter when a coroutine awaits between read and write, then fix it with `asyncio.Lock`.

### ASYNC-I08 · Event

Use an `asyncio.Event` so 3 waiting nurse tasks start rounds only when the "shift started" event is set.

### ASYNC-I09 · Executor for blocking code

Run a blocking function (CSV parsing with `time.sleep`) in a thread with `asyncio.to_thread` so the event loop keeps running a heartbeat task.

### ASYNC-I10 · Cancellation

Cancel a long-running task, handle `CancelledError` inside it to clean up (print "rollback"), and re-raise. Show `task.cancelled()`.

### ASYNC-I11 · Async iterator class

Implement an async iterator class `PagedPatients(page_size)` with `__aiter__`/`__anext__` that "fetches" PATIENTS page by page (simulated delay) and
raises `StopAsyncIteration` at the end.

### ASYNC-I12 · Retry with backoff

Write an async `retry(coro_fn, attempts, base_delay)` helper with exponential backoff and use it on a flaky coroutine that fails twice.

### ASYNC-I13 · Periodic tasks

Run a periodic "bed census" every 10 ms for 5 iterations inside a task, while another task finishes earlier. Cancel the periodic task cleanly.

### ASYNC-I14 · Streams (TCP)

Start an asyncio TCP echo server for a "vitals relay" with `asyncio.start_server`, connect a client with `asyncio.open_connection`, send a line and
read the reply.

### ASYNC-I15 · Async HTTP (standard library)

Write a minimal async HTTP GET using streams (`open_connection`, send `GET /patients/101 HTTP/1.1`) against a tiny asyncio HTTP server you start,
parse the status line and JSON body. (Real projects use aiohttp/httpx.)

## Advanced

### ASYNC-A01 · Concurrent API fan-out

Fetch details for all PATIENTS from 3 simulated services (demographics, encounters, claims) concurrently per patient, with a global concurrency limit
of 4 and a per-call timeout of 50 ms (one service is slow for one patient). Build a summary per patient, marking timed-out parts.

### ASYNC-A02 · Pipeline with queues

Build a 3-stage async pipeline with bounded queues (maxsize 2): reader -> validator (drops encounters with None charge) -> writer (collects). Use
sentinels to shut down each stage in order, and show back-pressure kept queue sizes <= 2.

### ASYNC-A03 · Rate limiter

Implement an async token-bucket rate limiter (5 calls per 50 ms) as an async context manager and use it to throttle 12 calls; show calls are
spread across at least 3 windows.

### ASYNC-A04 · Graceful shutdown

Run several worker tasks consuming a queue; on a shutdown signal (an Event set after 30 ms) stop accepting new work, let in-flight items finish, then
cancel idle workers. Report processed vs remaining items.

### ASYNC-A05 · Async generators pipeline

Chain async generators: `source()` yields vitals, `smooth(src, n)` yields moving averages of systolic, `alerts(src, limit)` yields only values above
the limit. Consume the chain with `async for`.

### ASYNC-A06 · Structured concurrency with timeouts

Use a TaskGroup with an overall deadline (`asyncio.timeout`) for a discharge workflow (pharmacy, billing, transport): if the whole workflow exceeds
the deadline, all child tasks are cancelled. Show both a success and a timeout run.

### ASYNC-A07 · Async caching

Build an async cache that de-duplicates concurrent requests for the same key ("single flight"): if 5 coroutines ask for patient 101 at once, the
backend is called once. Use a dict of in-flight futures.

### ASYNC-A08 · Mixing threads and asyncio

Call into asyncio from a regular thread with `asyncio.run_coroutine_threadsafe(coro, loop)`: a background "device" thread submits readings to a
coroutine running on the main event loop, which stores them.

### ASYNC-A09 · Debugging slow callbacks

Enable asyncio debug mode (`asyncio.run(main(), debug=True)` with `loop.slow_callback_duration = 0.01`) and capture the warning logged when a
coroutine blocks the loop with `time.sleep(0.05)`.

### ASYNC-A10 · Async state machine

Model ER patient flow with coroutines: each patient goes triage -> wait for one of 2 doctors (Semaphore) -> treatment (duration by ESI) ->
discharge. Run 5 patients and print the event log with simulated timestamps (use a shared virtual clock incremented by each sleep).

### ASYNC-A11 · Testing async code

Write unit tests for async functions using `unittest.IsolatedAsyncioTestCase`: test a `fetch_with_timeout` coroutine for success and timeout, and run
the tests programmatically.

### ASYNC-A12 · Async context variables

Use `contextvars` with asyncio so each request task has its own `current_user`, even when tasks interleave. Show two concurrent requests logging their
own user.

### ASYNC-A13 · Bounded parallel map

Write a reusable `async def bounded_map(fn, items, limit)` that runs `fn` on all items with at most `limit` running at once, returns results in input
order, and propagates the first exception after cancelling the remaining work.

### ASYNC-A14 · Async vs threads vs sync

Compare three ways of making 20 simulated 10 ms I/O calls: sequential sync, ThreadPoolExecutor(10) and asyncio.gather. Print the ranking (asyncio and
threads should both be much faster than sync).

### ASYNC-A15 · Async server with protocol

Build a tiny line-based asyncio server for a "bed board": commands `ADMIT <pid> <ward>`, `DISCHARGE <pid>`, `CENSUS`. Handle several clients
concurrently with shared state protected by a Lock, and test it with two client coroutines.

## Expert

Expert questions are job-ready challenges: each one combines several ideas, has traps in the data and ends with **acceptance checks**. Paste the checks under your answer and run it: if every `assert` passes, your answer is correct.

### ASYNC-E01 · Semaphores and gather (bounded concurrency with partial failures)

Check eligibility for every patient against a fake async payer API (`await asyncio.sleep(0.05)` per call) with **at most
3 calls in flight** (`asyncio.Semaphore`), a per-call timeout of 0.2 s (`asyncio.timeout` / `wait_for`), and
`gather(..., return_exceptions=True)` so one failure does not cancel the rest. Patient 104's call hangs (1 s) and
patient 107's call raises `ConnectionError`. Return `{pid: "active" | "timeout" | "error"}` and the peak concurrency
you measured.

Acceptance checks:

```python
import asyncio
from amerimed import PATIENTS
results, peak = asyncio.run(check_all([p["patient_id"] for p in PATIENTS]))
assert results[101] == "active" and results[104] == "timeout" and results[107] == "error"
assert sum(v == "active" for v in results.values()) == 6 and peak == 3
```

### ASYNC-E02 · Queues (producer/consumer pipeline with backpressure and shutdown)

Build an async pipeline: a producer reads CLAIMS into an `asyncio.Queue(maxsize=2)` (backpressure), 3 workers price each
claim (sleep 0.01 s) and push results into a second queue, and one writer collects them. Shut down cleanly with
`queue.join()` and **sentinel** values (or task cancellation), with no task left pending. Record the maximum size the
first queue ever reached and prove every claim was processed exactly once.

Acceptance checks:

```python
import asyncio
from amerimed import CLAIMS
out, max_seen, pending = asyncio.run(pipeline(CLAIMS))
assert sorted(c["claim_id"] for c in out) == sorted(c["claim_id"] for c in CLAIMS)
assert max_seen <= 2 and pending == 0
assert next(c for c in out if c["claim_id"] == "C-5002")["patient_share"] == 540.0
```

### ASYNC-E03 · Tasks and cancellation (TaskGroup, shielding and cleanup)

Use `asyncio.TaskGroup` (Python 3.11+) to load a patient dashboard from three async sources (demographics 0.05 s,
claims 0.1 s, vitals 0.15 s). If **any** source fails, the TaskGroup cancels the others: prove the cancelled tasks ran
their `finally` cleanup. Also show `asyncio.shield` protecting an audit-log write from an outer timeout, so the audit
entry is still written even though the caller gives up.

Acceptance checks:

```python
import asyncio
data = asyncio.run(dashboard(101))
assert set(data) == {"demographics", "claims", "vitals"} and data["demographics"]["name"] == "Maria Lopez"
log = []
try:
    asyncio.run(dashboard(101, fail="claims", log=log)); raise AssertionError
except* ConnectionError:
    pass
assert "vitals cleaned up" in log and "demographics done" in log
audit = asyncio.run(audited_with_timeout())
assert audit == ["audit written"]
```

### ASYNC-E04 · Running blocking code in executors (mixing sync libraries)

A legacy PDF generator is a **blocking** function (`time.sleep(0.2)`). Calling it directly inside a coroutine freezes
the event loop: prove it by running a "heartbeat" coroutine that ticks every 0.05 s and counting ticks while 4 PDFs are
generated (a) directly (almost no ticks) and (b) with `asyncio.to_thread` (ticks keep flowing and the PDFs run in
parallel). Return both tick counts and durations.

Acceptance checks:

```python
import asyncio
r = asyncio.run(compare())
assert r["direct"]["ticks"] <= 2 and r["direct"]["seconds"] >= 0.8
assert r["threaded"]["ticks"] >= 3 and r["threaded"]["seconds"] < 0.5
```

### ASYNC-E05 · Streams (a tiny async TCP service and client)

Write an async TCP "vitals gateway" with `asyncio.start_server`: each line a client sends is a JSON vital reading;
the server validates it and replies one JSON line `{"ok": true, "flag": "HIGH"|"NORMAL"}` or `{"ok": false, "error":
...}` for bad input, keeps per-connection counts, and handles many clients concurrently. Write a client with
`asyncio.open_connection` that sends several readings and reads the replies. Run server and 3 clients in one
`asyncio.run` (`demo()`, returning each client's replies) and shut the server down cleanly. Client 1 sends
systolic 128 then 152, client 2 sends 165, client 3 sends `"n/a"`.

Acceptance checks:

```python
import asyncio
replies = asyncio.run(demo())
assert replies[0] == [{"ok": True, "flag": "NORMAL"}, {"ok": True, "flag": "HIGH"}]
assert replies[2][0]["ok"] is False and "systolic" in replies[2][0]["error"]
assert len(replies) == 3
```
