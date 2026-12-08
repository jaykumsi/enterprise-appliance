# 21 · Advanced Function Features — instructor solutions

[Instructor index](README.md) · [Student questions](../questions/21_advanced_functions.md) · Source: [21_advanced_functions.py](21_advanced_functions.py)

Reference answers only: any answer that produces the same result is acceptable. Output shown is from an actual run against `amerimed.py`.

## Beginner

### AFN-B01 · Functions as objects

Assign the function `len` to a variable `size` and call it on the PATIENTS list. Print `size.__name__`.

```python
from amerimed import PATIENTS
size = len
print(size(PATIENTS), size.__name__)
```

Output:

```text
8 len
```

### AFN-B02 · Functions as objects

Write `def fever(t): return t >= 100.4`. Store it in a dict `checks = {"fever": fever}` and call it through the dict for 101.3.

```python
def fever(t):
    return t >= 100.4

checks = {"fever": fever}
print(checks["fever"](101.3))
```

Output:

```text
True
```

### AFN-B03 · Passing a function as parameter

Write `apply(fn, value)` that returns `fn(value)`. Use it with `str.upper` on `"icu"` and with `abs` on `-5`.

```python
def apply(fn, value):
    return fn(value)

print(apply(str.upper, "icu"), apply(abs, -5))
```

Output:

```text
ICU 5
```

### AFN-B04 · Passing a function as parameter

Write `count_if(rows, test)` that counts rows where `test(row)` is True. Count Open encounters and Denied claims.

```python
from amerimed import CLAIMS, ENCOUNTERS

def count_if(rows, test):
    return sum(1 for r in rows if test(r))

def is_open(e):
    return e["status"] == "Open"

def is_denied(c):
    return c["status"] == "Denied"

print(count_if(ENCOUNTERS, is_open), count_if(CLAIMS, is_denied))
```

Output:

```text
3 2
```

### AFN-B05 · Nested function

Write `format_patient(p)` that defines an inner helper `initials(name)` and returns `"ML - Maria Lopez"`.

```python
from amerimed import PATIENTS

def format_patient(p):
    def initials(name):
        return "".join(w[0] for w in name.split())
    return f"{initials(p['name'])} - {p['name']}"

print(format_patient(PATIENTS[0]))
```

Output:

```text
ML - Maria Lopez
```

### AFN-B06 · Nested function

Show that the inner function cannot be called from outside: try calling `initials` after defining it inside
`format_patient` and catch the NameError.

```python
def format_patient(name):
    def initials(n):
        return "".join(w[0] for w in n.split())
    return initials(name)

print(format_patient("Maria Lopez"))
try:
    initials("x")  # noqa: F821
except NameError as e:
    print("NameError:", e)
```

Output:

```text
ML
NameError: name 'initials' is not defined
```

### AFN-B07 · Function returning a function

Write `make_greeter(greeting)` returning a function `greet(name)`. Create `hello = make_greeter("Hello")` and greet two patients.

```python
def make_greeter(greeting):
    def greet(name):
        return f"{greeting}, {name}"
    return greet

hello = make_greeter("Hello")
print(hello("Maria"), "|", hello("James"))
```

Output:

```text
Hello, Maria | Hello, James
```

### AFN-B08 · Function returning a function

Write `multiplier(k)` returning a function that multiplies by k. Create `to_cents = multiplier(100)` and convert 180.5.

```python
def multiplier(k):
    return lambda x: round(x * k)

to_cents = multiplier(100)
print(to_cents(180.5))
```

Output:

```text
18050
```

### AFN-B09 · Function wrappers

Write `shout(fn)` that returns a new function calling `fn` and upper-casing its string result. Wrap a function that returns a
ward name.

```python
def shout(fn):
    def wrapper():
        return fn().upper()
    return wrapper

def ward():
    return "intensive care"

print(shout(ward)())
```

Output:

```text
INTENSIVE CARE
```

### AFN-B10 · Functions as objects

Put three functions (`min`, `max`, `sum`) in a list and apply each to the systolic values from VITALS.

```python
from amerimed import VITALS
values = [v["systolic"] for v in VITALS]
for fn in [min, max, sum]:
    print(fn.__name__, fn(values))
```

Output:

```text
min 110
max 165
sum 1071
```

### AFN-B11 · Passing a function as parameter

Use `sorted` with `key=len` to sort ward names by length, and with `key=str.lower` to sort `["icu", "ER", "Ward"]`
case-insensitively.

```python
print(sorted(["Pediatrics", "ICU", "Ward", "ER"], key=len), sorted(["icu", "ER", "Ward"], key=str.lower))
```

Output:

```text
['ER', 'ICU', 'Ward', 'Pediatrics'] ['ER', 'icu', 'Ward']
```

### AFN-B12 · Function attributes

Print the `__name__`, `__doc__` and `__module__` of a function `copay(charge)` with a docstring.

```python
def copay(charge):
    """Patient share of a charge (20%)."""
    return charge * 0.2

print(copay.__name__, "|", copay.__doc__, "|", copay.__module__ is not None)
```

Output:

```text
copay | Patient share of a charge (20%). | True
```

### AFN-B13 · Nested function

Write `bill_summary(charges)` with a nested function `fmt(x)` that formats money, and return a list of formatted values.

```python
def bill_summary(charges):
    def fmt(x):
        return f"${x:,.2f}"
    return [fmt(c) for c in charges]

print(bill_summary([180, 5400, 1250.5]))
```

Output:

```text
['$180.00', '$5,400.00', '$1,250.50']
```

### AFN-B14 · Function returning a function

Write `threshold_checker(limit)` returning a function `is_high(value)`. Create `high_bp = threshold_checker(140)` and test on
the systolic values.

```python
from amerimed import VITALS

def threshold_checker(limit):
    def is_high(value):
        return value >= limit
    return is_high

high_bp = threshold_checker(140)
print([v["systolic"] for v in VITALS if high_bp(v["systolic"])])
```

Output:

```text
[152, 141, 165]
```

### AFN-B15 · Callables

Use `callable()` to check `print`, `"text"`, a lambda and a class.

```python
class Ward:
    pass

print(callable(print), callable("text"), callable(lambda: 1), callable(Ward))
```

Output:

```text
True False True True
```

## Intermediate

### AFN-I01 · Closures

Inspect a closure: create `make_copay(rate)`, then print `fn.__closure__[0].cell_contents` and `fn.__code__.co_freevars`.

```python
def make_copay(rate):
    def copay(charge):
        return charge * rate
    return copay

fn = make_copay(0.2)
print(fn.__code__.co_freevars, fn.__closure__[0].cell_contents, fn(180))
```

Output:

```text
('rate',) 0.2 36.0
```

### AFN-I02 · Closures with state

Write `make_counter()` that returns `next_id()` producing encounter ids 1011, 1012, ... using `nonlocal`. Create two counters and
show they are independent.

```python
def make_counter(start=1011):
    current = start - 1

    def next_id():
        nonlocal current
        current += 1
        return current
    return next_id

a, b = make_counter(), make_counter(2000)
print(a(), a(), b(), a())
```

Output:

```text
1011 1012 2000 1013
```

### AFN-I03 · Function wrappers

Write a wrapper `timed(fn)` that returns a function which calls `fn`, measures the elapsed time with `time.perf_counter` and
returns `(result, elapsed_ok)` where elapsed_ok is True if under 1 second. Use it on a function summing charges.

```python
import time
from amerimed import ENCOUNTERS

def timed(fn):
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        result = fn(*args, **kwargs)
        return result, time.perf_counter() - start < 1
    return wrapper

def total(rows):
    return sum(r["charge"] or 0 for r in rows)

print(timed(total)(ENCOUNTERS))
```

Output:

```text
(19490.5, True)
```

### AFN-I04 · Function wrappers

Write a wrapper `with_logging(fn)` that prints the function name and arguments before calling and the result after. Preserve
the original name with `functools.wraps`.

```python
import functools

def with_logging(fn):
    @functools.wraps(fn)
    def wrapper(*args, **kwargs):
        print(f"calling {fn.__name__} args={args} kwargs={kwargs}")
        result = fn(*args, **kwargs)
        print(f"{fn.__name__} returned {result!r}")
        return result
    return wrapper

def bmi(kg, m):
    return round(kg / m ** 2, 1)

logged = with_logging(bmi)
logged(82, m=1.78)
print(logged.__name__)
```

Output:

```text
calling bmi args=(82,) kwargs={'m': 1.78}
bmi returned 25.9
bmi
```

### AFN-I05 · Passing a function as parameter

Write `group_by(rows, key_fn)` that groups rows into a dict using any key function. Group ENCOUNTERS by month (key_fn extracts
`date[:7]`) and PATIENTS by birth decade.

```python
from amerimed import ENCOUNTERS, PATIENTS

def group_by(rows, key_fn):
    out = {}
    for r in rows:
        out.setdefault(key_fn(r), []).append(r)
    return out

print({k: len(v) for k, v in group_by(ENCOUNTERS, lambda e: e["date"][:7]).items()})
print({k: [p["name"] for p in v] for k, v in group_by(PATIENTS, lambda p: p["dob"][:3] + "0s").items()})
```

Output:

```text
{'2024-01': 3, '2024-02': 3, '2024-03': 4}
{'1980s': ['Maria Lopez', 'Sofia Rossi'], '1950s': ['James Carter'], '1990s': ['Aisha Khan'], '1970s': ['Robert Chen'], '2000s': ['Emily Davis'], '1940s': ['David Wilson'], '1960s': ['Michael Brown']}
```

### AFN-I06 · Function returning a function

Write `make_validator(field, test, message)` that returns a function returning an error message or None. Build three validators
for patients and run them all on PATIENTS.

```python
from amerimed import PATIENTS

def make_validator(field, test, message):
    def validate(row):
        return None if test(row.get(field)) else f"{row['patient_id']}: {message}"
    return validate

validators = [
    make_validator("email", lambda v: v is not None, "missing email"),
    make_validator("phone", lambda v: v is not None, "missing phone"),
    make_validator("state", lambda v: len(v) == 2, "bad state"),
]
print([err for p in PATIENTS for v in validators if (err := v(p))])
```

Output:

```text
['104: missing email', '106: missing phone']
```

### AFN-I07 · Nested function

Use a nested helper to avoid repetition inside `vitals_report(v)` that formats several measurements with flags: inner
`flag(value, limit, label)` returns `"label!"` when above the limit. Report every VITALS row.

```python
from amerimed import VITALS

def vitals_report(v):
    def flag(value, limit, label):
        return f"{label}{'!' if value is not None and value > limit else ''}"
    return " ".join([flag(v["systolic"], 139, "BP"), flag(v["heart_rate"], 100, "HR"), flag(v["temp_f"], 100.3, "T")])

for v in VITALS:
    print(v["patient_id"], vitals_report(v))
```

Output:

```text
101 BP HR T
102 BP! HR T
103 BP HR! T!
101 BP HR T
104 BP! HR T
105 BP HR T
106 BP! HR T
107 BP HR T
```

### AFN-I08 · Functions as objects

Build a dispatch table mapping claim status to a handler function (`Paid` -> archive, `Denied` -> appeal, `Pending` -> follow up)
and process every claim. Unknown statuses go to a default handler.

```python
from amerimed import CLAIMS

def archive(c):
    return f"archive {c['claim_id']}"

def appeal(c):
    return f"appeal {c['claim_id']} (${c['billed']:,.2f})"

def follow_up(c):
    return f"call {c['payer']} about {c['claim_id']}"

def unknown(c):
    return f"review {c['claim_id']}"

handlers = {"Paid": archive, "Denied": appeal, "Pending": follow_up}
for c in CLAIMS:
    print(handlers.get(c["status"], unknown)(c))
```

Output:

```text
archive C-5001
archive C-5002
appeal C-5003 ($1,250.50)
archive C-5004
call Medicaid about C-5005
archive C-5006
archive C-5007
appeal C-5008 ($980.00)
```

### AFN-I09 · Function wrappers

Write `safe(fn, default)` that returns a wrapper catching any exception from `fn` and returning `default` instead. Wrap
`float` and parse `["98.6", "N/A", "", "101"]`.

```python
def safe(fn, default=None):
    def wrapper(*args, **kwargs):
        try:
            return fn(*args, **kwargs)
        except Exception:
            return default
    return wrapper

safe_float = safe(float)
print([safe_float(x) for x in ["98.6", "N/A", "", "101"]])
```

Output:

```text
[98.6, None, None, 101.0]
```

### AFN-I10 · Closures

Write a memoizing wrapper `memo(fn)` using a closure dict (no functools) and apply it to a slow `encounters_for(pid)` lookup;
count how many real lookups happen for repeated calls.

```python
from amerimed import ENCOUNTERS
real_calls = 0

def memo(fn):
    cache = {}

    def wrapper(arg):
        if arg not in cache:
            cache[arg] = fn(arg)
        return cache[arg]
    return wrapper

def encounters_for(pid):
    nonlocal real_calls
    real_calls += 1
    return [e["encounter_id"] for e in ENCOUNTERS if e["patient_id"] == pid]

fast = memo(encounters_for)
for pid in (101, 102, 101, 101, 102):
    fast(pid)
print(fast(101), "real lookups:", real_calls)
```

Output:

```text
[1001, 1004] real lookups: 2
```

### AFN-I11 · Function returning a function

Write `compose(f, g)` returning `lambda x: f(g(x))`, and build `clean_name = compose(str.title, str.strip)`. Apply it to raw
intake names.

```python
def compose(f, g):
    return lambda x: f(g(x))

clean_name = compose(str.title, str.strip)
print([clean_name(n) for n in ["  maria lopez ", "JAMES CARTER", " aisha khan"]])
```

Output:

```text
['Maria Lopez', 'James Carter', 'Aisha Khan']
```

### AFN-I12 · Passing a function as parameter

Write `retry(fn, attempts)` that calls `fn()` until it succeeds or attempts run out, returning the result or raising the last
error. Test with a function that fails twice using a counter.

```python
def retry(fn, attempts):
    last = None
    for i in range(1, attempts + 1):
        try:
            return fn()
        except ConnectionError as e:
            print(f"  attempt {i} failed")
            last = e
    raise last

calls = 0

def fetch_lab():
    nonlocal calls
    calls += 1
    if calls < 3:
        raise ConnectionError("lab system down")
    return "CBC normal"

print(retry(fetch_lab, 5))
```

Output:

```text
  attempt 1 failed
  attempt 2 failed
CBC normal
```

### AFN-I13 · Callable objects

Show that a class with `__call__` can be used anywhere a function is expected: pass a `ThresholdFilter(140)` object to
`filter()` on systolic values.

```python
from amerimed import VITALS

class ThresholdFilter:
    def __init__(self, limit):
        self.limit = limit

    def __call__(self, value):
        return value >= self.limit

print(list(filter(ThresholdFilter(140), (v["systolic"] for v in VITALS))))
```

Output:

```text
[152, 141, 165]
```

### AFN-I14 · Closures

Show the late-binding gotcha with closures created in a loop (`[lambda: i for i in range(3)]` all return 2) and fix it.

```python
bad = [lambda: i for i in range(3)]
good = [lambda i=i: i for i in range(3)]
print([f() for f in bad], [f() for f in good])
```

Output:

```text
[2, 2, 2] [0, 1, 2]
```

### AFN-I15 · Function introspection

Use `inspect.signature` to print the parameters (name, default, kind) of `schedule(patient_id, provider_id=None, *, day="Mon",
**extra)`.

```python
import inspect

def schedule(patient_id, provider_id=None, *, day="Mon", **extra):
    pass

for name, p in inspect.signature(schedule).parameters.items():
    default = None if p.default is inspect.Parameter.empty else p.default
    print(name, p.kind.name, default)
```

Output:

```text
patient_id POSITIONAL_OR_KEYWORD None
provider_id POSITIONAL_OR_KEYWORD None
day KEYWORD_ONLY Mon
extra VAR_KEYWORD None
```

## Advanced

### AFN-A01 · Function wrappers

Write a wrapper factory `validate_args(**checks)` where each check is a function per parameter name; the wrapper binds the
call's arguments with `inspect.signature(fn).bind` and raises `ValueError` naming the bad argument. Use it on
`prescribe(drug, dose_mg, days)`.

```python
import functools
import inspect

def validate_args(**checks):
    def deco(fn):
        sig = inspect.signature(fn)

        @functools.wraps(fn)
        def wrapper(*args, **kwargs):
            bound = sig.bind(*args, **kwargs)
            bound.apply_defaults()
            for name, check in checks.items():
                if not check(bound.arguments[name]):
                    raise ValueError(f"invalid {name}={bound.arguments[name]!r}")
            return fn(*args, **kwargs)
        return wrapper
    return deco

def prescribe(drug, dose_mg, days=30):
    return f"{drug} {dose_mg}mg x {days}d"

safe_prescribe = validate_args(dose_mg=lambda d: 0 < d <= 1000, days=lambda d: 1 <= d <= 90)(prescribe)
print(safe_prescribe("Metformin", 500))
for args in (("Warfarin", 0), ("Metformin", 500, 365)):
    try:
        safe_prescribe(*args)
    except ValueError as e:
        print(e)
```

Output:

```text
Metformin 500mg x 30d
invalid dose_mg=0
invalid days=365
```

### AFN-A02 · Closures with state

Implement a rate limiter closure `make_rate_limiter(max_calls, per_seconds, clock)` returning `allow()` that returns True if a
call is allowed within the sliding window. Use a fake clock list to test 5 calls at times 0, 1, 2, 3, 11 with max 3 per 10s.

```python
from collections import deque

def make_rate_limiter(max_calls, per_seconds, clock):
    calls = deque()

    def allow():
        now = clock()
        while calls and now - calls[0] >= per_seconds:
            calls.popleft()
        if len(calls) < max_calls:
            calls.append(now)
            return True
        return False
    return allow

times = iter([0, 1, 2, 3, 11])
allow = make_rate_limiter(3, 10, lambda: next(times))
print([allow() for _ in range(5)])
```

Output:

```text
[True, True, True, False, True]
```

### AFN-A03 · Function returning a function

Write a tiny "query builder" made only of functions: `where(field, op, value)` returns a predicate; `select(*fields)` returns a
projector; `query(rows, *preds, project)` applies them. Run: Closed encounters with charge > 900 -> (id, type).

```python
import operator
from amerimed import ENCOUNTERS
OPS = {">": operator.gt, "<": operator.lt, "==": operator.eq, "!=": operator.ne}

def where(field, op, value):
    return lambda row: row[field] is not None and OPS[op](row[field], value)

def select(*fields):
    return lambda row: tuple(row[f] for f in fields)

def query(rows, *preds, project):
    return [project(r) for r in rows if all(p(r) for p in preds)]

print(query(ENCOUNTERS, where("status", "==", "Closed"), where("charge", ">", 900),
            project=select("encounter_id", "type")))
```

Output:

```text
[(1002, 'Inpatient'), (1003, 'Emergency'), (1007, 'Emergency'), (1009, 'Emergency')]
```

### AFN-A04 · Function wrappers

Write a wrapper that caches results with a time-to-live: `ttl_cache(seconds, clock)`. Calls within the TTL return the cached
value; after it expires the function runs again. Test with a fake clock.

```python
import functools

def ttl_cache(seconds, clock):
    def deco(fn):
        cache = {}

        @functools.wraps(fn)
        def wrapper(*args):
            now = clock()
            if args in cache and now - cache[args][1] < seconds:
                return cache[args][0]
            value = fn(*args)
            cache[args] = (value, now)
            return value
        return wrapper
    return deco

now = [0]
calls = []

@ttl_cache(60, lambda: now[0])
def census(ward):
    calls.append(now[0])
    return f"{ward} census at t={now[0]}"

for t in (0, 30, 59, 61, 100):
    now[0] = t
    print(t, census("ICU"))
print("real calls at:", calls)
```

Output:

```text
0 ICU census at t=0
30 ICU census at t=0
59 ICU census at t=0
61 ICU census at t=61
100 ICU census at t=61
real calls at: [0, 61]
```

### AFN-A05 · Currying

Implement `curry(fn)` that lets you call a 3-argument function one argument at a time (`f(a)(b)(c)`) or several at once
(`f(a, b)(c)`), using `inspect.signature` to know when enough arguments are collected. Curry `copay(charge, rate, cap)`.

```python
import inspect

def curry(fn):
    n = len(inspect.signature(fn).parameters)

    def collect(*args):
        if len(args) >= n:
            return fn(*args[:n])
        return lambda *more: collect(*args, *more)
    return collect

def copay(charge, rate, cap):
    return round(min(charge * rate, cap), 2)

c = curry(copay)
print(c(5400)(0.2)(500), c(5400, 0.1)(250), c(180, 0.2, 500))
```

Output:

```text
500 250 36.0
```

### AFN-A06 · Nested functions

Write a recursive search inside a nested function that collects all leaf departments of a tree and their bed totals, using the
outer function's local result list (closure) instead of returning lists from every call.

```python
tree = {"name": "AmeriMed", "beds": 0, "children": [
    {"name": "Surgery", "beds": 0, "children": [{"name": "Ortho", "beds": 10, "children": []},
                                                 {"name": "General", "beds": 14, "children": []}]},
    {"name": "ICU", "beds": 12, "children": []}]}

def leaves(root):
    found = []

    def walk(node, path):
        path = path + [node["name"]]
        if not node["children"]:
            found.append((" > ".join(path), node["beds"]))
        for child in node["children"]:
            walk(child, path)

    walk(root, [])
    return found

print(leaves(tree))
```

Output:

```text
[('AmeriMed > Surgery > Ortho', 10), ('AmeriMed > Surgery > General', 14), ('AmeriMed > ICU', 12)]
```

### AFN-A07 · Function wrappers

Write a wrapper `trace_calls(fn)` that prints an indented call tree for recursive functions (depth tracked in the closure).
Apply it to a recursive function that counts beds in a nested tree.

```python
import functools

def trace_calls(fn):
    depth = 0

    @functools.wraps(fn)
    def wrapper(node):
        nonlocal depth
        print("  " * depth + f"-> {node['name']}")
        depth += 1
        try:
            result = fn(node)
        finally:
            depth -= 1
        print("  " * depth + f"<- {node['name']} = {result}")
        return result
    return wrapper

@trace_calls
def beds(node):
    return node["beds"] + sum(beds(c) for c in node["children"])

tree = {"name": "Hospital", "beds": 0, "children": [{"name": "ICU", "beds": 12, "children": []},
                                                    {"name": "Surgery", "beds": 4,
                                                     "children": [{"name": "Ortho", "beds": 10, "children": []}]}]}
beds(tree)
```

Output:

```text
-> Hospital
  -> ICU
  <- ICU = 12
  -> Surgery
    -> Ortho
    <- Ortho = 10
  <- Surgery = 14
<- Hospital = 26
```

### AFN-A08 · Higher-order functions

Implement your own `my_map`, `my_filter` and `my_reduce` (with optional initial value and a `TypeError` for an empty sequence
without initial), and verify them against the built-ins on charges.

```python
from functools import reduce
from amerimed import ENCOUNTERS
_missing = object()

def my_map(fn, it):
    return [fn(x) for x in it]

def my_filter(pred, it):
    return [x for x in it if pred(x)]

def my_reduce(fn, it, initial=_missing):
    it = iter(it)
    acc = next(it, _missing) if initial is _missing else initial
    if acc is _missing:
        raise TypeError("my_reduce() of empty iterable with no initial value")
    for x in it:
        acc = fn(acc, x)
    return acc

charges = my_filter(lambda c: c is not None, my_map(lambda e: e["charge"], ENCOUNTERS))
print(my_reduce(lambda a, b: a + b, charges) == reduce(lambda a, b: a + b, charges))
try:
    my_reduce(lambda a, b: a + b, [])
except TypeError as e:
    print(e)
```

Output:

```text
True
my_reduce() of empty iterable with no initial value
```

### AFN-A09 · Generic dispatch

Write a function registry with a decorator `handles(event_type)` that maps event types to handler functions, plus
`dispatch(event)` that calls all handlers registered for the event's type (multiple allowed) in registration order.

```python
from collections import defaultdict
HANDLERS = defaultdict(list)

def handles(event_type):
    def deco(fn):
        HANDLERS[event_type].append(fn)
        return fn
    return deco

def dispatch(event):
    return [fn(event) for fn in HANDLERS.get(event["type"], [])]

@handles("admit")
def assign_bed(e):
    return f"bed assigned to {e['pid']}"

@handles("admit")
def notify_family(e):
    return f"family of {e['pid']} notified"

@handles("discharge")
def bill(e):
    return f"final bill for {e['pid']}"

for ev in ({"type": "admit", "pid": 101}, {"type": "discharge", "pid": 101}, {"type": "transfer", "pid": 101}):
    print(ev["type"], dispatch(ev))
```

Output:

```text
admit ['bed assigned to 101', 'family of 101 notified']
discharge ['final bill for 101']
transfer []
```

### AFN-A10 · Partial application

Implement your own `my_partial(fn, *args, **kwargs)` that returns a function combining pre-filled and new arguments (new
keywords override), and compare with `functools.partial` on a `schedule(patient, provider, day, time)` function.

```python
from functools import partial

def my_partial(fn, *pre_args, **pre_kwargs):
    def wrapper(*args, **kwargs):
        return fn(*pre_args, *args, **{**pre_kwargs, **kwargs})
    return wrapper

def schedule(patient, provider, day="Mon", time="09:00"):
    return f"{patient}/{provider} {day} {time}"

mine, theirs = my_partial(schedule, 101, day="Tue"), partial(schedule, 101, day="Tue")
print(mine(2), mine(2, day="Fri") == theirs(2, day="Fri"), theirs(3, time="10:00"))
```

Output:

```text
101/2 Tue 09:00 True 101/3 Tue 10:00
```

### AFN-A11 · Function wrappers

Write a wrapper that enforces type hints at runtime for simple types: read `fn.__annotations__`, check each argument and the
return value with `isinstance`, and raise `TypeError` with a clear message. Apply to `copay(charge: float, rate: float) -> float`.

```python
import functools
import inspect

def enforce_types(fn):
    sig = inspect.signature(fn)
    hints = fn.__annotations__

    @functools.wraps(fn)
    def wrapper(*args, **kwargs):
        bound = sig.bind(*args, **kwargs)
        for name, value in bound.arguments.items():
            if name in hints and not isinstance(value, hints[name]):
                raise TypeError(f"{name} must be {hints[name].__name__}, got {type(value).__name__}")
        result = fn(*args, **kwargs)
        if "return" in hints and not isinstance(result, hints["return"]):
            raise TypeError(f"return must be {hints['return'].__name__}")
        return result
    return wrapper

@enforce_types
def copay(charge: float, rate: float) -> float:
    return charge * rate

print(copay(180.0, 0.2))
try:
    copay("180", 0.2)
except TypeError as e:
    print("TypeError:", e)
```

Output:

```text
36.0
TypeError: charge must be float, got str
```

### AFN-A12 · Closures vs classes

Implement a "circuit breaker" for a payer API twice — as a closure and as a class — with states closed/open: after 3
consecutive failures it opens and rejects calls immediately; a success resets the failure count. Run the same call sequence
through both and compare the results.

```python
def make_breaker(fn, limit=3):
    failures = 0

    def call(x):
        nonlocal failures
        if failures >= limit:
            return "rejected (open)"
        try:
            r = fn(x)
            failures = 0
            return r
        except ConnectionError:
            failures += 1
            return "failed"
    return call

class Breaker:
    def __init__(self, fn, limit=3):
        self.fn, self.limit, self.failures = fn, limit, 0

    def __call__(self, x):
        if self.failures >= self.limit:
            return "rejected (open)"
        try:
            r = self.fn(x)
            self.failures = 0
            return r
        except ConnectionError:
            self.failures += 1
            return "failed"

def payer_api(ok):
    if not ok:
        raise ConnectionError
    return "ok"

seq = [True, False, False, True, False, False, False, True]
a, b = make_breaker(payer_api), Breaker(payer_api)
ra, rb = [a(x) for x in seq], [b(x) for x in seq]
print(ra, ra == rb)
```

Output:

```text
['ok', 'failed', 'failed', 'ok', 'failed', 'failed', 'failed', 'rejected (open)'] True
```

### AFN-A13 · Function objects

Attach attributes to functions to build a self-describing report registry: each report function gets `.title` and `.audience`
attributes set by a decorator; list all reports for the "billing" audience and run them on CLAIMS.

```python
from amerimed import CLAIMS
REPORTS = []

def report(title, audience):
    def deco(fn):
        fn.title, fn.audience = title, audience
        REPORTS.append(fn)
        return fn
    return deco

@report("Denied claims", "billing")
def denied(claims):
    return [c["claim_id"] for c in claims if c["status"] == "Denied"]

@report("Outstanding balance", "billing")
def outstanding(claims):
    return round(sum(c["billed"] - c["paid"] for c in claims), 2)

@report("Claims count", "executive")
def count(claims):
    return len(claims)

for fn in REPORTS:
    if fn.audience == "billing":
        print(fn.title, "->", fn(CLAIMS))
```

Output:

```text
Denied claims -> ['C-5003', 'C-5008']
Outstanding balance -> 12220.5
```

### AFN-A14 · Generators as functions

Write a function `make_id_generator(prefix)` that returns a generator-based function producing ids like `"RX-0001"` forever,
and a `take(n, gen_fn)` helper. Show two independent sequences.

```python
from itertools import count

def make_id_generator(prefix):
    gen = (f"{prefix}-{n:04d}" for n in count(1))
    return lambda: next(gen)

def take(n, fn):
    return [fn() for _ in range(n)]

rx, lab = make_id_generator("RX"), make_id_generator("LAB")
print(take(3, rx), take(2, lab), rx())
```

Output:

```text
['RX-0001', 'RX-0002', 'RX-0003'] ['LAB-0001', 'LAB-0002'] RX-0004
```

### AFN-A15 · Function wrappers

Write a wrapper `deprecated(replacement)` that issues a `DeprecationWarning` once per function (not every call), keeping the
original function's metadata. Show the warning count after three calls.

```python
import functools
import warnings

def deprecated(replacement):
    def deco(fn):
        warned = False

        @functools.wraps(fn)
        def wrapper(*args, **kwargs):
            nonlocal warned
            if not warned:
                warnings.warn(f"{fn.__name__} is deprecated; use {replacement}", DeprecationWarning, stacklevel=2)
                warned = True
            return fn(*args, **kwargs)
        return wrapper
    return deco

@deprecated("get_patient")
def get_pt(pid):
    return pid

with warnings.catch_warnings(record=True) as caught:
    warnings.simplefilter("always")
    for pid in (101, 102, 103):
        get_pt(pid)
print(len(caught), caught[0].message, get_pt.__name__)
```

Output:

```text
1 get_pt is deprecated; use get_patient get_pt
```

## Expert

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

```python
from collections import OrderedDict
from functools import wraps

def memoize(fn=None, *, maxsize=None):
    def decorate(fn):
        cache, stats = OrderedDict(), {"hits": 0, "misses": 0}

        @wraps(fn)
        def wrapper(*args, **kwargs):
            key = (args, tuple(sorted(kwargs.items())))
            try:
                hash(key)
            except TypeError:
                raise TypeError(f"{fn.__name__}: unhashable argument in {key!r}") from None
            if key in cache:
                stats["hits"] += 1
                return cache[key]
            stats["misses"] += 1
            result = cache[key] = fn(*args, **kwargs)
            if maxsize is not None and len(cache) > maxsize:
                cache.popitem(last=False)
            return result

        wrapper.cache_info = lambda: (stats["hits"], stats["misses"], len(cache))
        wrapper.cache_clear = lambda: (cache.clear(), stats.update(hits=0, misses=0))
        return wrapper
    return decorate(fn) if fn else decorate

calls = []

@memoize
def risk_score(pid, *, model="v1"):
    calls.append(pid)
    return pid % 7

assert [risk_score(101), risk_score(101), risk_score(101, model="v2")] == [3, 3, 3] and calls == [101, 101]
assert risk_score.cache_info() == (1, 2, 2)

@memoize
def ways(n):
    return 1 if n <= 1 else ways(n - 1) + ways(n - 2)

assert ways(80) == 37889062373143906
try:
    risk_score([101])
    raise AssertionError
except TypeError as e:
    print(e)
    assert "unhashable" in str(e)
print(ways(80), ways.cache_info())
```

Output:

```text
risk_score: unhashable argument in (([101],), ())
37889062373143906 (79, 81, 81)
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

```python
from amerimed import VITALS

buggy = [lambda v: v > t for t in (120, 140, 160)]  # every lambda looks up t when CALLED: t is 160 by then
print("buggy:", [f(130) for f in buggy])

fixed_default = [lambda v, t=t: v > t for t in (120, 140, 160)]  # default is evaluated now

def make_alert(t):  # factory: each call gets its own t
    return lambda v: v > t

def make_alerts(thresholds):
    return {t: make_alert(t) for t in thresholds}

def highest_band(values, alerts):
    return [max((t for t, f in alerts.items() if f(v)), default=None) for v in values]

assert [f(130) for f in buggy] == [False, False, False]
assert [f(130) for f in fixed_default] == [True, False, False]
fixed = make_alerts((120, 140, 160))
assert [fixed[t](130) for t in (120, 140, 160)] == [True, False, False]
bands = highest_band([v["systolic"] for v in VITALS], fixed)
print(bands)
assert bands == [120, 140, None, 120, 140, None, 160, 120]
```

Output:

```text
buggy: [False, False, False]
[120, 140, None, 120, 140, None, 160, 120]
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

```python
import csv
import datetime as dt
import io
from amerimed import CLAIMS

def csv_formatter(rows):
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return buf.getvalue()

csv_formatter.ext = "csv"

def markdown_formatter(rows):
    cols = list(rows[0])
    lines = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    lines += ["| " + " | ".join(str(r[c]) for c in cols) + " |" for r in rows]
    return "\n".join(lines) + "\n"

markdown_formatter.ext = "md"

def export_report(rows, *, formatter, writer, clock):
    name = f"report_{clock():%Y%m%d_%H%M}.{formatter.ext}"
    writer(name, formatter(rows))
    return name

files = {}
name = export_report(CLAIMS[:2], formatter=markdown_formatter, writer=files.__setitem__,
                     clock=lambda: dt.datetime(2024, 4, 1, 9, 5))
assert name == "report_20240401_0905.md"
assert files[name].splitlines()[:3] == ["| claim_id | encounter_id | payer | billed | paid | status |",
                                        "|---|---|---|---|---|---|",
                                        "| C-5001 | 1001 | Medicare | 180.0 | 144.0 | Paid |"]
name2 = export_report(CLAIMS, formatter=csv_formatter, writer=files.__setitem__,
                      clock=lambda: dt.datetime(2024, 4, 1))
assert name2.endswith(".csv") and files[name2].count("\n") == 9
print(name, name2)
print(files[name])
```

Output:

```text
report_20240401_0905.md report_20240401_0000.csv
| claim_id | encounter_id | payer | billed | paid | status |
|---|---|---|---|---|---|
| C-5001 | 1001 | Medicare | 180.0 | 144.0 | Paid |
| C-5002 | 1002 | Aetna | 5400.0 | 4860.0 | Paid |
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

```python
import inspect
from functools import partial
from amerimed import ENCOUNTERS

REGISTRY = {}

def filter_encounters(rows, status, min_charge=0):
    return [e for e in rows if e["status"] == status and (e["charge"] or 0) >= min_charge]

def register(name, fn, **preset):
    REGISTRY[name] = partial(fn, **preset)

def call(name, **kwargs):
    fn = REGISTRY[name]
    try:
        inspect.signature(fn).bind(**kwargs)
    except TypeError as e:
        raise TypeError(f"{name}: {e}") from None
    return fn(**kwargs)

def help_text(name):
    params = []
    for p in inspect.signature(REGISTRY[name]).parameters.values():
        default = "..." if isinstance(p.default, list) else repr(p.default)
        params.append(f"{p.name}={default}" if p.default is not p.empty else p.name)
    return f"{name}(*, {', '.join(params)})"

register("open_encounters", filter_encounters, rows=ENCOUNTERS, status="Open")
assert [e["encounter_id"] for e in call("open_encounters", min_charge=200)] == [1005, 1008]
print(help_text("open_encounters"))
assert help_text("open_encounters") == "open_encounters(*, rows=..., status='Open', min_charge=0)"
try:
    call("open_encounters", colour="red")
    raise AssertionError
except TypeError as e:
    print("TypeError:", e)
    assert "colour" in str(e)
```

Output:

```text
open_encounters(*, rows=..., status='Open', min_charge=0)
TypeError: open_encounters: got an unexpected keyword argument 'colour'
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

```python
def make_event_bus():
    handlers = {}  # event -> list of (priority, order, fn)
    counter = [0]

    def on(event, priority=0):
        def register(fn):
            counter[0] += 1
            handlers.setdefault(event, []).append((-priority, counter[0], fn))
            handlers[event].sort(key=lambda h: h[:2])
            return fn
        return register

    def emit(event, **data):
        results, errors = [], []
        for _, _, fn in handlers.get(event, []):
            try:
                results.append(fn(**data))
            except Exception as e:
                errors.append((fn.__name__, f"{type(e).__name__}: {e}"))
        return results, errors

    def off(event, fn):
        handlers[event] = [h for h in handlers.get(event, []) if h[2] is not fn]

    return on, emit, off

on, emit, off = make_event_bus()
seen = []

@on("admit")
def log(pid):
    seen.append(f"log {pid}")
    return "logged"

@on("admit", priority=10)
def bed(pid):
    seen.append(f"bed {pid}")
    return "bed"

@on("admit")
def broken(pid):
    raise RuntimeError("pager down")

results, errors = emit("admit", pid=104)
assert seen == ["bed 104", "log 104"] and results == ["bed", "logged"]
assert errors == [("broken", "RuntimeError: pager down")]
off("admit", broken)
assert emit("admit", pid=105)[1] == [] and emit("discharge", pid=1) == ([], [])
print(results, errors)
```

Output:

```text
['bed', 'logged'] [('broken', 'RuntimeError: pager down')]
```
