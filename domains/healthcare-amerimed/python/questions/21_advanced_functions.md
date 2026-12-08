# 21 · Advanced Function Features

[All topics](README.md) · [Practice data](DATA_GUIDE.md) · Study material: [python-libraries/advanced-fuction-features](https://github.com/tinitiateprime/python/tree/main/python-libraries/advanced-fuction-features)

Subtopics: simple functions as objects, passing a function as a parameter, nested functions, functions that return functions (closures), and function wrappers.

Put `amerimed.py` in the same folder as your answer file and start with `from amerimed import *` whenever a question uses PATIENTS, ENCOUNTERS, CLAIMS or the other practice data.

## Beginner

### AFN-B01 · Functions as objects

Assign the function `len` to a variable `size` and call it on the PATIENTS list. Print `size.__name__`.

### AFN-B02 · Functions as objects

Write `def fever(t): return t >= 100.4`. Store it in a dict `checks = {"fever": fever}` and call it through the dict for 101.3.

### AFN-B03 · Passing a function as parameter

Write `apply(fn, value)` that returns `fn(value)`. Use it with `str.upper` on `"icu"` and with `abs` on `-5`.

### AFN-B04 · Passing a function as parameter

Write `count_if(rows, test)` that counts rows where `test(row)` is True. Count Open encounters and Denied claims.

### AFN-B05 · Nested function

Write `format_patient(p)` that defines an inner helper `initials(name)` and returns `"ML - Maria Lopez"`.

### AFN-B06 · Nested function

Show that the inner function cannot be called from outside: try calling `initials` after defining it inside
`format_patient` and catch the NameError.

### AFN-B07 · Function returning a function

Write `make_greeter(greeting)` returning a function `greet(name)`. Create `hello = make_greeter("Hello")` and greet two patients.

### AFN-B08 · Function returning a function

Write `multiplier(k)` returning a function that multiplies by k. Create `to_cents = multiplier(100)` and convert 180.5.

### AFN-B09 · Function wrappers

Write `shout(fn)` that returns a new function calling `fn` and upper-casing its string result. Wrap a function that returns a
ward name.

### AFN-B10 · Functions as objects

Put three functions (`min`, `max`, `sum`) in a list and apply each to the systolic values from VITALS.

### AFN-B11 · Passing a function as parameter

Use `sorted` with `key=len` to sort ward names by length, and with `key=str.lower` to sort `["icu", "ER", "Ward"]`
case-insensitively.

### AFN-B12 · Function attributes

Print the `__name__`, `__doc__` and `__module__` of a function `copay(charge)` with a docstring.

### AFN-B13 · Nested function

Write `bill_summary(charges)` with a nested function `fmt(x)` that formats money, and return a list of formatted values.

### AFN-B14 · Function returning a function

Write `threshold_checker(limit)` returning a function `is_high(value)`. Create `high_bp = threshold_checker(140)` and test on
the systolic values.

### AFN-B15 · Callables

Use `callable()` to check `print`, `"text"`, a lambda and a class.

## Intermediate

### AFN-I01 · Closures

Inspect a closure: create `make_copay(rate)`, then print `fn.__closure__[0].cell_contents` and `fn.__code__.co_freevars`.

### AFN-I02 · Closures with state

Write `make_counter()` that returns `next_id()` producing encounter ids 1011, 1012, ... using `nonlocal`. Create two counters and
show they are independent.

### AFN-I03 · Function wrappers

Write a wrapper `timed(fn)` that returns a function which calls `fn`, measures the elapsed time with `time.perf_counter` and
returns `(result, elapsed_ok)` where elapsed_ok is True if under 1 second. Use it on a function summing charges.

### AFN-I04 · Function wrappers

Write a wrapper `with_logging(fn)` that prints the function name and arguments before calling and the result after. Preserve
the original name with `functools.wraps`.

### AFN-I05 · Passing a function as parameter

Write `group_by(rows, key_fn)` that groups rows into a dict using any key function. Group ENCOUNTERS by month (key_fn extracts
`date[:7]`) and PATIENTS by birth decade.

### AFN-I06 · Function returning a function

Write `make_validator(field, test, message)` that returns a function returning an error message or None. Build three validators
for patients and run them all on PATIENTS.

### AFN-I07 · Nested function

Use a nested helper to avoid repetition inside `vitals_report(v)` that formats several measurements with flags: inner
`flag(value, limit, label)` returns `"label!"` when above the limit. Report every VITALS row.

### AFN-I08 · Functions as objects

Build a dispatch table mapping claim status to a handler function (`Paid` -> archive, `Denied` -> appeal, `Pending` -> follow up)
and process every claim. Unknown statuses go to a default handler.

### AFN-I09 · Function wrappers

Write `safe(fn, default)` that returns a wrapper catching any exception from `fn` and returning `default` instead. Wrap
`float` and parse `["98.6", "N/A", "", "101"]`.

### AFN-I10 · Closures

Write a memoizing wrapper `memo(fn)` using a closure dict (no functools) and apply it to a slow `encounters_for(pid)` lookup;
count how many real lookups happen for repeated calls.

### AFN-I11 · Function returning a function

Write `compose(f, g)` returning `lambda x: f(g(x))`, and build `clean_name = compose(str.title, str.strip)`. Apply it to raw
intake names.

### AFN-I12 · Passing a function as parameter

Write `retry(fn, attempts)` that calls `fn()` until it succeeds or attempts run out, returning the result or raising the last
error. Test with a function that fails twice using a counter.

### AFN-I13 · Callable objects

Show that a class with `__call__` can be used anywhere a function is expected: pass a `ThresholdFilter(140)` object to
`filter()` on systolic values.

### AFN-I14 · Closures

Show the late-binding gotcha with closures created in a loop (`[lambda: i for i in range(3)]` all return 2) and fix it.

### AFN-I15 · Function introspection

Use `inspect.signature` to print the parameters (name, default, kind) of `schedule(patient_id, provider_id=None, *, day="Mon",
**extra)`.

## Advanced

### AFN-A01 · Function wrappers

Write a wrapper factory `validate_args(**checks)` where each check is a function per parameter name; the wrapper binds the
call's arguments with `inspect.signature(fn).bind` and raises `ValueError` naming the bad argument. Use it on
`prescribe(drug, dose_mg, days)`.

### AFN-A02 · Closures with state

Implement a rate limiter closure `make_rate_limiter(max_calls, per_seconds, clock)` returning `allow()` that returns True if a
call is allowed within the sliding window. Use a fake clock list to test 5 calls at times 0, 1, 2, 3, 11 with max 3 per 10s.

### AFN-A03 · Function returning a function

Write a tiny "query builder" made only of functions: `where(field, op, value)` returns a predicate; `select(*fields)` returns a
projector; `query(rows, *preds, project)` applies them. Run: Closed encounters with charge > 900 -> (id, type).

### AFN-A04 · Function wrappers

Write a wrapper that caches results with a time-to-live: `ttl_cache(seconds, clock)`. Calls within the TTL return the cached
value; after it expires the function runs again. Test with a fake clock.

### AFN-A05 · Currying

Implement `curry(fn)` that lets you call a 3-argument function one argument at a time (`f(a)(b)(c)`) or several at once
(`f(a, b)(c)`), using `inspect.signature` to know when enough arguments are collected. Curry `copay(charge, rate, cap)`.

### AFN-A06 · Nested functions

Write a recursive search inside a nested function that collects all leaf departments of a tree and their bed totals, using the
outer function's local result list (closure) instead of returning lists from every call.

### AFN-A07 · Function wrappers

Write a wrapper `trace_calls(fn)` that prints an indented call tree for recursive functions (depth tracked in the closure).
Apply it to a recursive function that counts beds in a nested tree.

### AFN-A08 · Higher-order functions

Implement your own `my_map`, `my_filter` and `my_reduce` (with optional initial value and a `TypeError` for an empty sequence
without initial), and verify them against the built-ins on charges.

### AFN-A09 · Generic dispatch

Write a function registry with a decorator `handles(event_type)` that maps event types to handler functions, plus
`dispatch(event)` that calls all handlers registered for the event's type (multiple allowed) in registration order.

### AFN-A10 · Partial application

Implement your own `my_partial(fn, *args, **kwargs)` that returns a function combining pre-filled and new arguments (new
keywords override), and compare with `functools.partial` on a `schedule(patient, provider, day, time)` function.

### AFN-A11 · Function wrappers

Write a wrapper that enforces type hints at runtime for simple types: read `fn.__annotations__`, check each argument and the
return value with `isinstance`, and raise `TypeError` with a clear message. Apply to `copay(charge: float, rate: float) -> float`.

### AFN-A12 · Closures vs classes

Implement a "circuit breaker" for a payer API twice — as a closure and as a class — with states closed/open: after 3
consecutive failures it opens and rejects calls immediately; a success resets the failure count. Run the same call sequence
through both and compare the results.

### AFN-A13 · Function objects

Attach attributes to functions to build a self-describing report registry: each report function gets `.title` and `.audience`
attributes set by a decorator; list all reports for the "billing" audience and run them on CLAIMS.

### AFN-A14 · Generators as functions

Write a function `make_id_generator(prefix)` that returns a generator-based function producing ids like `"RX-0001"` forever,
and a `take(n, gen_fn)` helper. Show two independent sequences.

### AFN-A15 · Function wrappers

Write a wrapper `deprecated(replacement)` that issues a `DeprecationWarning` once per function (not every call), keeping the
original function's metadata. Show the warning count after three calls.

## Expert

Expert questions are job-ready challenges: each one combines several ideas, has traps in the data and ends with **acceptance checks**. Paste the checks under your answer and run it: if every `assert` passes, your answer is correct.

### AFN-E01 · Functions that return functions (memoization)

Write `memoize(fn)` from scratch (no `functools.lru_cache`) that caches results by `(args, sorted kwargs)`, exposes
`.cache_info()` returning `(hits, misses, size)` and `.cache_clear()`, raises `TypeError` with a clear message for
unhashable arguments, and supports a `maxsize` (evict oldest). Use it to speed up a slow `risk_score(patient_id)` and
a recursive `ways(n)` (number of ways to climb `n` stairs taking 1 or 2 steps).

Acceptance checks:

```python
calls = []
@memoize
def risk_score(pid, *, model="v1"):
    calls.append(pid); return pid % 7
assert [risk_score(101), risk_score(101), risk_score(101, model="v2")] == [3, 3, 3] and calls == [101, 101]
assert risk_score.cache_info() == (1, 2, 2)
assert ways(80) == 37889062373143906
try:
    risk_score([101]); raise AssertionError
except TypeError as e:
    assert "unhashable" in str(e)
```

### AFN-E02 · Closures (late binding trap)

This code is supposed to build one alert function per threshold but every function uses the **last** threshold:

```python
alerts = [lambda v: v > t for t in (120, 140, 160)]
```

Show the bug, explain it (closures capture variables, not values), and fix it two ways: a default argument and a
factory function. Then write `make_alerts(thresholds)` returning a dict `{threshold: fn}` and use it to label every
VITALS systolic reading with the highest threshold it exceeds.

Acceptance checks:

```python
from amerimed import VITALS
buggy = [lambda v: v > t for t in (120, 140, 160)]
assert [f(130) for f in buggy] == [False, False, False]
fixed = make_alerts((120, 140, 160))
assert [fixed[t](130) for t in (120, 140, 160)] == [True, False, False]
assert highest_band([v["systolic"] for v in VITALS], fixed) == [120, 140, None, 120, 140, None, 160, 120]
```

### AFN-E03 · Passing a function as a parameter (strategy and dependency injection)

Write `export_report(rows, *, formatter, writer, clock)` where every external dependency is a function parameter:
`formatter(rows) -> str`, `writer(name, text) -> None` and `clock() -> datetime`. The file name is
`report_YYYYMMDD_HHMM.<ext>` where the extension comes from `formatter.ext`. Provide `csv_formatter` and
`markdown_formatter` (set the `.ext` attribute on the functions). Test with a fake writer and a fixed clock, no real
files.

Acceptance checks:

```python
import datetime as dt
from amerimed import CLAIMS
files = {}
name = export_report(CLAIMS[:2], formatter=markdown_formatter, writer=files.__setitem__,
                     clock=lambda: dt.datetime(2024, 4, 1, 9, 5))
assert name == "report_20240401_0905.md"
assert files[name].splitlines()[:3] == ["| claim_id | encounter_id | payer | billed | paid | status |",
                                        "|---|---|---|---|---|---|", "| C-5001 | 1001 | Medicare | 180.0 | 144.0 | Paid |"]
name2 = export_report(CLAIMS, formatter=csv_formatter, writer=files.__setitem__, clock=lambda: dt.datetime(2024, 4, 1))
assert name2.endswith(".csv") and files[name2].count("\n") == 9
```

### AFN-E04 · Function wrappers (functools.partial and signatures)

Use `functools.partial` and `inspect.signature` to build a tiny **command registry**: `register(name, fn, **preset)`
stores a partial with preset keyword arguments; `call(name, **kwargs)` validates the remaining arguments against the
partial's signature with `sig.bind` (unknown or missing arguments raise `TypeError` with a readable message) and calls
it; `help_text(name)` shows the remaining parameters. Register `filter_encounters(rows, status, min_charge=0)` as
`open_encounters` with `rows=ENCOUNTERS, status="Open"`.

Acceptance checks:

```python
register("open_encounters", filter_encounters, rows=ENCOUNTERS, status="Open")
assert [e["encounter_id"] for e in call("open_encounters", min_charge=200)] == [1005, 1008]
assert help_text("open_encounters") == "open_encounters(*, rows=..., status='Open', min_charge=0)"
try:
    call("open_encounters", colour="red"); raise AssertionError
except TypeError as e:
    assert "colour" in str(e)
```

### AFN-E05 · Nested functions (generic event handler registry)

Write `make_event_bus()` returning `(on, emit, off)` that share private state through closures. `on(event)` is a
**decorator factory** that registers a handler (several handlers per event, called in registration order); handlers
can register with a `priority` keyword (higher first). `emit(event, **data)` calls handlers, collects their return
values, and if a handler raises, the error is recorded and the other handlers still run. `off(event, handler)`
unregisters.

Acceptance checks:

```python
on, emit, off = make_event_bus()
seen = []
@on("admit")
def log(pid): seen.append(f"log {pid}"); return "logged"
@on("admit", priority=10)
def bed(pid): seen.append(f"bed {pid}"); return "bed"
@on("admit")
def broken(pid): raise RuntimeError("pager down")
results, errors = emit("admit", pid=104)
assert seen == ["bed 104", "log 104"] and results == ["bed", "logged"]
assert errors == [("broken", "RuntimeError: pager down")]
off("admit", broken)
assert emit("admit", pid=105)[1] == [] and emit("discharge", pid=1) == ([], [])
```
