# 23 · Decorators

[All topics](README.md) · [Practice data](DATA_GUIDE.md) · Study material: [python-libraries/decorators](https://github.com/tinitiateprime/python/tree/main/python-libraries/decorators)

Subtopics: callable functions, user-defined decorators, chaining decorators, decorators with parameters and built-in class decorators (@staticmethod, @classmethod, @property).

Put `amerimed.py` in the same folder as your answer file and start with `from amerimed import *` whenever a question uses PATIENTS, ENCOUNTERS, CLAIMS or the other practice data.

## Beginner

### DECO-B01 · User-defined decorator

Write a decorator `announce` that prints `Starting <function name>` before calling the function. Decorate `def
admit(pid)` and call it.

### DECO-B02 · User-defined decorator

Show that `@announce` above `def f` is the same as `f = announce(f)` by applying it manually to a second function.

### DECO-B03 · User-defined decorator

Write a decorator `upper_result` that upper-cases the string returned by the decorated function. Decorate a function that
returns a ward name.

### DECO-B04 · functools.wraps

Without `functools.wraps`, a decorated function loses its name and docstring. Show the problem, then fix it with `@wraps`.

### DECO-B05 · Decorating functions with arguments

Write a decorator `log_args` that prints the positional and keyword arguments of any call. Decorate `bmi(kg, m)` and call it
with keyword arguments.

### DECO-B06 · Chaining decorators

Chain two decorators `@bold` and `@italic` (that wrap a string in `**` and `_`). Show that the order matters.

### DECO-B07 · Callable functions

Functions are callable objects. Show `callable(fn)`, call a function stored in a list, and pass a function to another
function.

### DECO-B08 · Built-in class decorators

Use `@staticmethod` on a `Units` class for `lb_to_kg(lb)` and call it from the class and from an instance.

### DECO-B09 · Built-in class decorators

Use `@classmethod` to write `Patient.from_row(row)` that builds a Patient from a PATIENTS dict.

### DECO-B10 · Built-in class decorators

Use `@property` to expose a read-only `full_name` built from `first` and `last` attributes.

### DECO-B11 · Decorators with return values

Write a decorator `round2` that rounds the numeric return value of a function to 2 decimals. Decorate a copay function.

### DECO-B12 · User-defined decorator

Write a decorator `count_calls` that stores the number of calls on `wrapper.calls`. Call the decorated function 3 times.

### DECO-B13 · Decorators with parameters

Write a decorator with a parameter `repeat(n)` that calls the function n times. Use it to print a reminder 3 times.

### DECO-B14 · Decorators with parameters

Write `prefix(text)` that adds a prefix to the string a function returns. Decorate a function with `@prefix("[ICU] ")`.

### DECO-B15 · User-defined decorator

Write a decorator `not_none` that returns `"n/a"` instead of None from the decorated function. Use it on an email lookup.

## Intermediate

### DECO-I01 · Timing decorator

Write `@timer` that measures how long the function takes with `time.perf_counter` and stores it on `wrapper.last_seconds`.
Decorate a function that sums a large range and confirm the time was recorded.

### DECO-I02 · Access control decorator

Write `@requires_role("doctor")` that checks a `user` dict passed as the first argument and raises `PermissionError` if the role
is missing. Decorate `sign_note(user, pid)` and call it as a doctor and as a nurse.

### DECO-I03 · Caching decorator

Write a `@memoize` decorator using a dict keyed by `args`, and compare it to `@functools.lru_cache` on a function that counts
encounters for a provider (count real executions).

### DECO-I04 · Validation decorator

Write `@validate_positive` that raises `ValueError` if any numeric argument is negative. Decorate `apply_payment(claim_id,
amount)` and test with good and bad amounts.

### DECO-I05 · Retry decorator

Write `@retry(times=3, exceptions=(ConnectionError,))` that retries the function. Test with a function failing twice (counter
in a list).

### DECO-I06 · Chaining decorators

Chain `@timer`-like `@log_calls` and `@validate_positive` on the same function and show the order in which their messages
appear. Explain the order in a comment.

### DECO-I07 · Decorators with optional parameters

Write a decorator `audit` that works both as `@audit` and `@audit(level="HIGH")` (detect whether the first argument is a
function).

### DECO-I08 · Built-in class decorators

Use `@property` with a setter and deleter for `Patient.weight_kg`: the setter rejects values outside 1-400, the deleter
resets it to None. Demonstrate all three.

### DECO-I09 · Class decorators

Write a class decorator `@add_repr` that adds a `__repr__` showing all instance attributes. Apply it to a `Claim` class.

### DECO-I10 · Registration decorator

Write a `@report("name")` decorator that registers functions in a dict without wrapping them, then run every registered report
on CLAIMS.

### DECO-I11 · Decorating methods

Write a decorator `@log_method` for methods that prints the class name and method name (use `self.__class__.__name__`). Apply it
to `Ward.admit`.

### DECO-I12 · Decorators with parameters

Write `@range_check(low, high)` that checks the function's RETURN value and raises `ValueError` if it's out of range. Use it on
a BMI calculator with 10-80.

### DECO-I13 · Callable classes as decorators

Implement a decorator as a class (`__init__` takes the function, `__call__` runs it) that counts calls, and use
`functools.update_wrapper` to keep metadata.

### DECO-I14 · Built-in class decorators

Use `@functools.cached_property` for an expensive `Patient.encounter_count` computed from ENCOUNTERS and show it is computed
only once.

### DECO-I15 · Decorator stacking with built-ins

Combine `@classmethod` with `@functools.lru_cache` to cache `Formulary.load()` (the classmethod must be the OUTER decorator).
Show `load()` runs once.

## Advanced

### DECO-A01 · Decorators with state

Write a `@rate_limited(max_calls, period, clock)` decorator that raises `RuntimeError` when a function is called more than
`max_calls` times within `period` seconds (sliding window). Test with a fake clock.

### DECO-A02 · Type-checking decorator

Write `@typechecked` that reads the function's type hints (`typing.get_type_hints`) and validates argument types at call time
(support plain classes and `X | None`). Decorate `prescribe(drug: str, dose_mg: int, note: str | None = None)`.

### DECO-A03 · Class decorators

Write a class decorator `@singleton` that makes a class return the same instance every time (store instances in a closure
dict). Show that two `AuditLog()` calls give the same object, and discuss in a comment why a module-level instance is often
simpler.

### DECO-A04 · Decorators and async

Write a decorator that works for both normal and `async` functions (use `inspect.iscoroutinefunction`) and logs the call. Run an
async lab-fetch function with `asyncio.run` and a normal one.

### DECO-A05 · Context-aware decorators

Write a decorator `@transactional` for methods of an in-memory `Store` that snapshots `self.data` before the call and restores
it if the method raises. Show a failed multi-step update being rolled back.

### DECO-A06 · Decorators with parameters

Write a `@cache_by(*arg_names)` decorator that caches results using only the named arguments as the key (ignoring others like a
`verbose` flag), using `inspect.signature(...).bind`.

### DECO-A07 · Descriptor-based decorators

Explain why a class-based decorator breaks on methods (no `self` binding) and fix it by implementing `__get__` (descriptor
protocol) so it works on both functions and methods.

### DECO-A08 · Built-in class decorators

Implement your own minimal `my_property` descriptor class (supporting getter and `.setter`) and use it like `@property` on a
`Vital.systolic` with validation.

### DECO-A09 · Dataclass decorator

Use `@dataclass(order=True, frozen=True, slots=True)` for an `Appointment(time, patient_id)` and show the generated methods:
ordering, immutability, hashing (use in a set) and `__slots__`.

### DECO-A10 · Decorator for generators

Write a decorator `@primed` that advances a generator-based coroutine to its first `yield` automatically. Use it for a running
average coroutine that receives heart rates via `send`.

### DECO-A11 · Single dispatch

Use `functools.singledispatchmethod` in a `Exporter` class to export a `dict` (one row), a `list` (many rows) and a `str`
(already CSV) differently.

### DECO-A12 · Decorators and testing

Show how to bypass a decorator in tests: with `functools.wraps`, the original function is available as `__wrapped__`. Call a
`@requires_role`-protected function directly through `__wrapped__`, and use `inspect.unwrap` on a doubly-decorated function.

### DECO-A13 · Parametrized class decorator

Write a class decorator factory `@validate_fields(**rules)` that wraps the class's `__init__` to validate attributes after
construction (rules are predicates per attribute). Apply to a `Prescription` class.

### DECO-A14 · Decorator ordering pitfalls

Show the pitfall of putting `@staticmethod` under another decorator in older styles vs above it: decorate a static method with
`@log_calls` correctly (staticmethod outermost) and show it works from the class and an instance.

### DECO-A15 · Observability decorator

Build a `@traced` decorator that records structured spans `{name, args, ok, error}` into a list (like a tracing library), and
nests correctly when traced functions call each other (track a parent span id with a stack).

## Expert

Expert questions are job-ready challenges: each one combines several ideas, has traps in the data and ends with **acceptance checks**. Paste the checks under your answer and run it: if every `assert` passes, your answer is correct.

### DECO-E01 · Decorators with parameters (role-based access)

Write `requires(*roles, audit=None)`: a decorator factory that checks the **current user** (passed as the first
argument `user`, a dict with `name` and `roles`) has at least one of the roles, otherwise raises `PermissionError`.
Every call (allowed or denied) is appended to the `audit` list as `(user_name, function_name, "allowed"/"denied")`.
Use `functools.wraps` so the wrapped function keeps its name and docstring, and expose the required roles as
`fn.required_roles`.

Acceptance checks:

```python
from amerimed import PATIENTS
audit = []
@requires("doctor", "nurse", audit=audit)
def view_chart(user, pid):
    "Return a patient's chart."
    return next(p["name"] for p in PATIENTS if p["patient_id"] == pid)
@requires("billing", audit=audit)
def view_claims(user, pid):
    return []
nurse = {"name": "ann", "roles": {"nurse"}}
assert view_chart(nurse, 101) == "Maria Lopez"
try:
    view_claims(nurse, 101); raise AssertionError
except PermissionError:
    pass
assert audit == [("ann", "view_chart", "allowed"), ("ann", "view_claims", "denied")]
assert view_chart.__name__ == "view_chart" and view_chart.__doc__ == "Return a patient's chart."
assert view_chart.required_roles == {"doctor", "nurse"}
```

### DECO-E02 · Chaining decorators (order matters)

Write three decorators: `timed(log)` (records `(name, elapsed_ms)` with `time.perf_counter`), `retry(times, on)`
(retries on the given exception) and `cached` (caches by arguments). Apply them to a flaky `fetch_eligibility(pid)` in
two different orders and **prove** the order matters: with `@cached` outermost a second call does not even get timed,
and with `@retry` outside `@timed` every attempt is timed separately. Count the calls.

Acceptance checks:

```python
log1, log2 = [], []
f1 = make_fetch(fail_times=1)
a = cached(timed(log1)(retry(3, ConnectionError)(f1)))
assert a(101) == "eligible" and a(101) == "eligible" and len(log1) == 1 and f1.calls == 2
f2 = make_fetch(fail_times=2)
b = retry(3, ConnectionError)(timed(log2)(f2))
assert b(101) == "eligible" and len(log2) == 3 and f2.calls == 3
```

### DECO-E03 · Built-in class decorators (@property with validation and caching)

Write a `LabResult` class with: a `value` property whose setter validates the range for the test (`glucose` 20-600,
`potassium` 1.5-9.0, else `ValueError`) and records every change in a history list; a read-only `flag` property
(`"LOW"`, `"NORMAL"`, `"HIGH"` against reference ranges); a `functools.cached_property` `reference_text` that is
computed once; a `@classmethod` `from_hl7(segment)` parsing `"OBX|glucose|182|mg/dL"`; and a `@staticmethod`
`mg_dl_to_mmol(glucose)`. Show that `cached_property` is computed only once.

Acceptance checks:

```python
r = LabResult.from_hl7("OBX|glucose|182|mg/dL")
assert (r.test, r.value, r.unit, r.flag) == ("glucose", 182.0, "mg/dL", "HIGH")
r.value = 90; assert r.flag == "NORMAL" and r.history == [182.0, 90.0]
try:
    r.value = 2000; raise AssertionError
except ValueError:
    pass
assert r.reference_text == "glucose 70-140 mg/dL" and r.reference_text and LabResult.computed == 1
assert LabResult.mg_dl_to_mmol(180) == 10.0
try:
    r.flag = "LOW"; raise AssertionError
except AttributeError:
    pass
```

### DECO-E04 · User-defined decorators (class decorators)

A decorator can take a **class**. Write `@register_model(table="...")` that adds the class to a `MODELS` registry,
adds a `table` class attribute, generates `__repr__` from the `__init__` parameter names (use `inspect.signature`) and
adds a `to_row()` method returning a dict of those fields. Also write `@validated(**checks)` (class decorator) that wraps
`__init__` so each field must pass its check function. Stack both on a `Prescription` class.

Acceptance checks:

```python
from amerimed import PRESCRIPTIONS
rx = Prescription(**PRESCRIPTIONS[0])
assert repr(rx) == "Prescription(rx_id=9001, patient_id=101, drug='Metformin', dose_mg=500, days=90)"
assert rx.to_row() == PRESCRIPTIONS[0] and Prescription.table == "prescriptions" and MODELS["prescriptions"] is Prescription
try:
    Prescription(**{**PRESCRIPTIONS[0], "dose_mg": 0}); raise AssertionError
except ValueError as e:
    assert "dose_mg" in str(e)
```

### DECO-E05 · Callable functions (class-based decorators with state)

Write a class-based decorator `RateLimit(calls, per_seconds, clock=time.monotonic)` that allows at most `calls` calls
in any rolling window of `per_seconds`; extra calls raise `RuntimeError("rate limit ...")`. The instance must be
usable as `@RateLimit(2, 1.0)`, keep the function's metadata (`functools.update_wrapper`) and expose `.remaining()`.
Test it with a fake clock you advance manually, against a fake payer eligibility API.

Acceptance checks:

```python
now = [0.0]
@RateLimit(2, 1.0, clock=lambda: now[0])
def check_eligibility(pid):
    "Ask the payer."
    return f"{pid}: ok"
assert check_eligibility(101) == "101: ok" and check_eligibility(102) == "102: ok"
try:
    check_eligibility(103); raise AssertionError
except RuntimeError:
    pass
now[0] = 0.5; assert check_eligibility.remaining() == 0
now[0] = 1.01; assert check_eligibility.remaining() == 2 and check_eligibility(103) == "103: ok"
assert check_eligibility.__name__ == "check_eligibility" and check_eligibility.__doc__ == "Ask the payer."
```
