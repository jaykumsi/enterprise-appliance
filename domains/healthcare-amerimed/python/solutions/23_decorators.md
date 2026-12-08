# 23 · Decorators — instructor solutions

[Instructor index](README.md) · [Student questions](../questions/23_decorators.md) · Source: [23_decorators.py](23_decorators.py)

Reference answers only: any answer that produces the same result is acceptable. Output shown is from an actual run against `amerimed.py`.

## Beginner

### DECO-B01 · User-defined decorator

Write a decorator `announce` that prints `Starting <function name>` before calling the function. Decorate `def
admit(pid)` and call it.

```python
def announce(fn):
    def wrapper(*args, **kwargs):
        print(f"Starting {fn.__name__}")
        return fn(*args, **kwargs)
    return wrapper

@announce
def admit(pid):
    return f"patient {pid} admitted"

print(admit(101))
```

Output:

```text
Starting admit
patient 101 admitted
```

### DECO-B02 · User-defined decorator

Show that `@announce` above `def f` is the same as `f = announce(f)` by applying it manually to a second function.

```python
def announce(fn):
    def wrapper(*args, **kwargs):
        print(f"Starting {fn.__name__}")
        return fn(*args, **kwargs)
    return wrapper

def discharge(pid):
    return f"patient {pid} discharged"

discharge = announce(discharge)
print(discharge(101))
```

Output:

```text
Starting discharge
patient 101 discharged
```

### DECO-B03 · User-defined decorator

Write a decorator `upper_result` that upper-cases the string returned by the decorated function. Decorate a function that
returns a ward name.

```python
def upper_result(fn):
    def wrapper(*args, **kwargs):
        return fn(*args, **kwargs).upper()
    return wrapper

@upper_result
def ward_for(pid):
    return "intensive care" if pid == 101 else "general ward"

print(ward_for(101), ward_for(102))
```

Output:

```text
INTENSIVE CARE GENERAL WARD
```

### DECO-B04 · functools.wraps

Without `functools.wraps`, a decorated function loses its name and docstring. Show the problem, then fix it with `@wraps`.

```python
import functools

def plain(fn):
    def wrapper(*a, **k):
        return fn(*a, **k)
    return wrapper

def proper(fn):
    @functools.wraps(fn)
    def wrapper(*a, **k):
        return fn(*a, **k)
    return wrapper

@plain
def copay(c):
    """Patient share."""
    return c * 0.2

@proper
def copay2(c):
    """Patient share."""
    return c * 0.2

print(copay.__name__, copay.__doc__, "|", copay2.__name__, copay2.__doc__)
```

Output:

```text
wrapper None | copay2 Patient share.
```

### DECO-B05 · Decorating functions with arguments

Write a decorator `log_args` that prints the positional and keyword arguments of any call. Decorate `bmi(kg, m)` and call it
with keyword arguments.

```python
def log_args(fn):
    def wrapper(*args, **kwargs):
        print("args:", args, "kwargs:", kwargs)
        return fn(*args, **kwargs)
    return wrapper

@log_args
def bmi(kg, m):
    return round(kg / m ** 2, 1)

print(bmi(82, m=1.78))
```

Output:

```text
args: (82,) kwargs: {'m': 1.78}
25.9
```

### DECO-B06 · Chaining decorators

Chain two decorators `@bold` and `@italic` (that wrap a string in `**` and `_`). Show that the order matters.

```python
def bold(fn):
    return lambda *a: f"**{fn(*a)}**"

def italic(fn):
    return lambda *a: f"_{fn(*a)}_"

@bold
@italic
def title1():
    return "AmeriMed"

@italic
@bold
def title2():
    return "AmeriMed"

print(title1(), title2())
```

Output:

```text
**_AmeriMed_** _**AmeriMed**_
```

### DECO-B07 · Callable functions

Functions are callable objects. Show `callable(fn)`, call a function stored in a list, and pass a function to another
function.

```python
def greet(name):
    return f"Hello {name}"

actions = [greet, str.upper]
print(callable(greet), actions[0]("Maria"), list(map(greet, ["James"])))
```

Output:

```text
True Hello Maria ['Hello James']
```

### DECO-B08 · Built-in class decorators

Use `@staticmethod` on a `Units` class for `lb_to_kg(lb)` and call it from the class and from an instance.

```python
class Units:
    @staticmethod
    def lb_to_kg(lb):
        return round(lb * 0.4536, 1)

print(Units.lb_to_kg(150), Units().lb_to_kg(200))
```

Output:

```text
68.0 90.7
```

### DECO-B09 · Built-in class decorators

Use `@classmethod` to write `Patient.from_row(row)` that builds a Patient from a PATIENTS dict.

```python
from amerimed import PATIENTS

class Patient:
    def __init__(self, pid, name):
        self.pid, self.name = pid, name

    @classmethod
    def from_row(cls, row):
        return cls(row["patient_id"], row["name"])

p = Patient.from_row(PATIENTS[2])
print(p.pid, p.name)
```

Output:

```text
103 Aisha Khan
```

### DECO-B10 · Built-in class decorators

Use `@property` to expose a read-only `full_name` built from `first` and `last` attributes.

```python
class Patient:
    def __init__(self, first, last):
        self.first, self.last = first, last

    @property
    def full_name(self):
        return f"{self.first} {self.last}"

p = Patient("Aisha", "Khan")
print(p.full_name)
try:
    p.full_name = "x"
except AttributeError as e:
    print("AttributeError:", e)
```

Output:

```text
Aisha Khan
AttributeError: property 'full_name' of '_.<locals>.Patient' object has no setter
```

### DECO-B11 · Decorators with return values

Write a decorator `round2` that rounds the numeric return value of a function to 2 decimals. Decorate a copay function.

```python
def round2(fn):
    def wrapper(*args, **kwargs):
        return round(fn(*args, **kwargs), 2)
    return wrapper

@round2
def copay(charge):
    return charge * 0.1875

print(copay(1250.5))
```

Output:

```text
234.47
```

### DECO-B12 · User-defined decorator

Write a decorator `count_calls` that stores the number of calls on `wrapper.calls`. Call the decorated function 3 times.

```python
def count_calls(fn):
    def wrapper(*args, **kwargs):
        wrapper.calls += 1
        return fn(*args, **kwargs)
    wrapper.calls = 0
    return wrapper

@count_calls
def view_chart(pid):
    return pid

for pid in (101, 102, 101):
    view_chart(pid)
print(view_chart.calls)
```

Output:

```text
3
```

### DECO-B13 · Decorators with parameters

Write a decorator with a parameter `repeat(n)` that calls the function n times. Use it to print a reminder 3 times.

```python
def repeat(n):
    def deco(fn):
        def wrapper(*args, **kwargs):
            for _ in range(n):
                fn(*args, **kwargs)
        return wrapper
    return deco

@repeat(3)
def remind(pid):
    print(f"Reminder: patient {pid} medication due")

remind(106)
```

Output:

```text
Reminder: patient 106 medication due
Reminder: patient 106 medication due
Reminder: patient 106 medication due
```

### DECO-B14 · Decorators with parameters

Write `prefix(text)` that adds a prefix to the string a function returns. Decorate a function with `@prefix("[ICU] ")`.

```python
def prefix(text):
    def deco(fn):
        def wrapper(*a, **k):
            return text + fn(*a, **k)
        return wrapper
    return deco

@prefix("[ICU] ")
def status(pid):
    return f"patient {pid} stable"

print(status(101))
```

Output:

```text
[ICU] patient 101 stable
```

### DECO-B15 · User-defined decorator

Write a decorator `not_none` that returns `"n/a"` instead of None from the decorated function. Use it on an email lookup.

```python
from amerimed import PATIENTS

def not_none(fn):
    def wrapper(*a, **k):
        result = fn(*a, **k)
        return "n/a" if result is None else result
    return wrapper

@not_none
def email_of(pid):
    return next(p["email"] for p in PATIENTS if p["patient_id"] == pid)

print(email_of(101), email_of(104))
```

Output:

```text
maria.lopez@example.com n/a
```

## Intermediate

### DECO-I01 · Timing decorator

Write `@timer` that measures how long the function takes with `time.perf_counter` and stores it on `wrapper.last_seconds`.
Decorate a function that sums a large range and confirm the time was recorded.

```python
import functools
import time

def timer(fn):
    @functools.wraps(fn)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        try:
            return fn(*args, **kwargs)
        finally:
            wrapper.last_seconds = time.perf_counter() - start
    wrapper.last_seconds = None
    return wrapper

@timer
def crunch(n):
    return sum(range(n))

print(crunch(1_000_000), crunch.last_seconds is not None and crunch.last_seconds >= 0)
```

Output:

```text
499999500000 True
```

### DECO-I02 · Access control decorator

Write `@requires_role("doctor")` that checks a `user` dict passed as the first argument and raises `PermissionError` if the role
is missing. Decorate `sign_note(user, pid)` and call it as a doctor and as a nurse.

```python
import functools

def requires_role(role):
    def deco(fn):
        @functools.wraps(fn)
        def wrapper(user, *args, **kwargs):
            if role not in user.get("roles", ()):
                raise PermissionError(f"{user['name']} needs role {role!r} for {fn.__name__}")
            return fn(user, *args, **kwargs)
        return wrapper
    return deco

@requires_role("doctor")
def sign_note(user, pid):
    return f"note for {pid} signed by {user['name']}"

print(sign_note({"name": "dr_reed", "roles": ["doctor"]}, 101))
try:
    sign_note({"name": "nurse01", "roles": ["nurse"]}, 101)
except PermissionError as e:
    print("PermissionError:", e)
```

Output:

```text
note for 101 signed by dr_reed
PermissionError: nurse01 needs role 'doctor' for sign_note
```

### DECO-I03 · Caching decorator

Write a `@memoize` decorator using a dict keyed by `args`, and compare it to `@functools.lru_cache` on a function that counts
encounters for a provider (count real executions).

```python
import functools
from amerimed import ENCOUNTERS
runs = {"memo": 0, "lru": 0}

def memoize(fn):
    cache = {}

    @functools.wraps(fn)
    def wrapper(*args):
        if args not in cache:
            cache[args] = fn(*args)
        return cache[args]
    return wrapper

@memoize
def visits_memo(pid):
    runs["memo"] += 1
    return sum(e["provider_id"] == pid for e in ENCOUNTERS)

@functools.lru_cache(maxsize=None)
def visits_lru(pid):
    runs["lru"] += 1
    return sum(e["provider_id"] == pid for e in ENCOUNTERS)

for pid in (1, 2, 1, 2, 3):
    visits_memo(pid)
    visits_lru(pid)
print(runs, visits_lru.cache_info().hits)
```

Output:

```text
{'memo': 3, 'lru': 3} 2
```

### DECO-I04 · Validation decorator

Write `@validate_positive` that raises `ValueError` if any numeric argument is negative. Decorate `apply_payment(claim_id,
amount)` and test with good and bad amounts.

```python
import functools

def validate_positive(fn):
    @functools.wraps(fn)
    def wrapper(*args, **kwargs):
        for v in (*args, *kwargs.values()):
            if isinstance(v, (int, float)) and v < 0:
                raise ValueError(f"{fn.__name__}: negative value {v}")
        return fn(*args, **kwargs)
    return wrapper

@validate_positive
def apply_payment(claim_id, amount):
    return f"{claim_id}: paid {amount}"

print(apply_payment("C-5005", 500))
try:
    apply_payment("C-5005", amount=-20)
except ValueError as e:
    print(e)
```

Output:

```text
C-5005: paid 500
apply_payment: negative value -20
```

### DECO-I05 · Retry decorator

Write `@retry(times=3, exceptions=(ConnectionError,))` that retries the function. Test with a function failing twice (counter
in a list).

```python
import functools

def retry(times=3, exceptions=(Exception,)):
    def deco(fn):
        @functools.wraps(fn)
        def wrapper(*args, **kwargs):
            for attempt in range(1, times + 1):
                try:
                    return fn(*args, **kwargs)
                except exceptions as e:
                    print(f"  attempt {attempt} failed: {e}")
                    if attempt == times:
                        raise
        return wrapper
    return deco

attempts = []

@retry(times=3, exceptions=(ConnectionError,))
def submit_claim(cid):
    attempts.append(cid)
    if len(attempts) < 3:
        raise ConnectionError("payer timeout")
    return f"{cid} accepted"

print(submit_claim("C-5005"))
```

Output:

```text
  attempt 1 failed: payer timeout
  attempt 2 failed: payer timeout
C-5005 accepted
```

### DECO-I06 · Chaining decorators

Chain `@timer`-like `@log_calls` and `@validate_positive` on the same function and show the order in which their messages
appear. Explain the order in a comment.

```python
import functools

def log_calls(fn):
    @functools.wraps(fn)
    def wrapper(*a, **k):
        print("log_calls: before")
        r = fn(*a, **k)
        print("log_calls: after")
        return r
    return wrapper

def validate_positive(fn):
    @functools.wraps(fn)
    def wrapper(*a, **k):
        print("validate_positive: checking")
        if any(isinstance(x, (int, float)) and x < 0 for x in a):
            raise ValueError("negative")
        return fn(*a, **k)
    return wrapper

@log_calls          # applied last -> runs first (outermost)
@validate_positive  # applied first -> wraps the real function
def charge(amount):
    print("charge: running")
    return amount

charge(180)
```

Output:

```text
log_calls: before
validate_positive: checking
charge: running
log_calls: after
```

### DECO-I07 · Decorators with optional parameters

Write a decorator `audit` that works both as `@audit` and `@audit(level="HIGH")` (detect whether the first argument is a
function).

```python
import functools

def audit(fn=None, *, level="INFO"):
    def deco(f):
        @functools.wraps(f)
        def wrapper(*a, **k):
            print(f"[{level}] {f.__name__}{a}")
            return f(*a, **k)
        return wrapper
    return deco(fn) if callable(fn) else deco

@audit
def view_chart(pid):
    return pid

@audit(level="HIGH")
def delete_chart(pid):
    return pid

view_chart(101)
delete_chart(102)
```

Output:

```text
[INFO] view_chart(101,)
[HIGH] delete_chart(102,)
```

### DECO-I08 · Built-in class decorators

Use `@property` with a setter and deleter for `Patient.weight_kg`: the setter rejects values outside 1-400, the deleter
resets it to None. Demonstrate all three.

```python
class Patient:
    def __init__(self):
        self._weight = None

    @property
    def weight_kg(self):
        return self._weight

    @weight_kg.setter
    def weight_kg(self, value):
        if not 1 <= value <= 400:
            raise ValueError("weight must be 1-400 kg")
        self._weight = value

    @weight_kg.deleter
    def weight_kg(self):
        self._weight = None

p = Patient()
p.weight_kg = 68.5
print(p.weight_kg)
try:
    p.weight_kg = 900
except ValueError as e:
    print(e)
del p.weight_kg
print(p.weight_kg)
```

Output:

```text
68.5
weight must be 1-400 kg
None
```

### DECO-I09 · Class decorators

Write a class decorator `@add_repr` that adds a `__repr__` showing all instance attributes. Apply it to a `Claim` class.

```python
def add_repr(cls):
    def __repr__(self):
        fields = ", ".join(f"{k}={v!r}" for k, v in vars(self).items())
        return f"{cls.__name__}({fields})"
    cls.__repr__ = __repr__
    return cls

@add_repr
class Claim:
    def __init__(self, claim_id, status):
        self.claim_id, self.status = claim_id, status

print(Claim("C-5003", "Denied"))
```

Output:

```text
Claim(claim_id='C-5003', status='Denied')
```

### DECO-I10 · Registration decorator

Write a `@report("name")` decorator that registers functions in a dict without wrapping them, then run every registered report
on CLAIMS.

```python
from amerimed import CLAIMS
REPORTS = {}

def report(name):
    def deco(fn):
        REPORTS[name] = fn
        return fn
    return deco

@report("denied")
def denied(claims):
    return [c["claim_id"] for c in claims if c["status"] == "Denied"]

@report("total_paid")
def total_paid(claims):
    return sum(c["paid"] for c in claims)

for name, fn in REPORTS.items():
    print(name, fn(CLAIMS))
```

Output:

```text
denied ['C-5003', 'C-5008']
total_paid 7060.0
```

### DECO-I11 · Decorating methods

Write a decorator `@log_method` for methods that prints the class name and method name (use `self.__class__.__name__`). Apply it
to `Ward.admit`.

```python
import functools

def log_method(fn):
    @functools.wraps(fn)
    def wrapper(self, *args, **kwargs):
        print(f"{type(self).__name__}.{fn.__name__}{args}")
        return fn(self, *args, **kwargs)
    return wrapper

class Ward:
    def __init__(self):
        self.patients = []

    @log_method
    def admit(self, pid):
        self.patients.append(pid)
        return len(self.patients)

w = Ward()
print(w.admit(101), w.admit(102))
```

Output:

```text
Ward.admit(101,)
Ward.admit(102,)
1 2
```

### DECO-I12 · Decorators with parameters

Write `@range_check(low, high)` that checks the function's RETURN value and raises `ValueError` if it's out of range. Use it on
a BMI calculator with 10-80.

```python
import functools

def range_check(low, high):
    def deco(fn):
        @functools.wraps(fn)
        def wrapper(*a, **k):
            result = fn(*a, **k)
            if not low <= result <= high:
                raise ValueError(f"{fn.__name__} returned {result}, outside {low}-{high}")
            return result
        return wrapper
    return deco

@range_check(10, 80)
def bmi(kg, m):
    return round(kg / m ** 2, 1)

print(bmi(82, 1.78))
try:
    bmi(82, 0.5)
except ValueError as e:
    print(e)
```

Output:

```text
25.9
bmi returned 328.0, outside 10-80
```

### DECO-I13 · Callable classes as decorators

Implement a decorator as a class (`__init__` takes the function, `__call__` runs it) that counts calls, and use
`functools.update_wrapper` to keep metadata.

```python
import functools

class CountCalls:
    def __init__(self, fn):
        functools.update_wrapper(self, fn)
        self.fn, self.calls = fn, 0

    def __call__(self, *args, **kwargs):
        self.calls += 1
        return self.fn(*args, **kwargs)

@CountCalls
def lookup(pid):
    """Look up a patient."""
    return pid

lookup(101)
lookup(102)
print(lookup.calls, lookup.__name__, lookup.__doc__)
```

Output:

```text
2 lookup Look up a patient.
```

### DECO-I14 · Built-in class decorators

Use `@functools.cached_property` for an expensive `Patient.encounter_count` computed from ENCOUNTERS and show it is computed
only once.

```python
from functools import cached_property
from amerimed import ENCOUNTERS

class Patient:
    computed = 0

    def __init__(self, pid):
        self.pid = pid

    @cached_property
    def encounter_count(self):
        Patient.computed += 1
        return sum(e["patient_id"] == self.pid for e in ENCOUNTERS)

p = Patient(101)
print(p.encounter_count, p.encounter_count, Patient.computed)
```

Output:

```text
2 2 1
```

### DECO-I15 · Decorator stacking with built-ins

Combine `@classmethod` with `@functools.lru_cache` to cache `Formulary.load()` (the classmethod must be the OUTER decorator).
Show `load()` runs once.

```python
from functools import lru_cache
from amerimed import PRESCRIPTIONS
loads = []

class Formulary:
    @classmethod
    @lru_cache(maxsize=1)
    def load(cls):
        loads.append(1)
        return frozenset(r["drug"] for r in PRESCRIPTIONS)

print(len(Formulary.load()), len(Formulary.load()), "loads:", len(loads))
```

Output:

```text
6 6 loads: 1
```

## Advanced

### DECO-A01 · Decorators with state

Write a `@rate_limited(max_calls, period, clock)` decorator that raises `RuntimeError` when a function is called more than
`max_calls` times within `period` seconds (sliding window). Test with a fake clock.

```python
import functools
from collections import deque

def rate_limited(max_calls, period, clock):
    def deco(fn):
        calls = deque()

        @functools.wraps(fn)
        def wrapper(*a, **k):
            now = clock()
            while calls and now - calls[0] >= period:
                calls.popleft()
            if len(calls) >= max_calls:
                raise RuntimeError(f"{fn.__name__} rate limit exceeded")
            calls.append(now)
            return fn(*a, **k)
        return wrapper
    return deco

t = [0]

@rate_limited(2, 10, lambda: t[0])
def query_payer(cid):
    return f"status of {cid}"

for now in (0, 1, 2, 11):
    t[0] = now
    try:
        print(now, query_payer("C-5005"))
    except RuntimeError as e:
        print(now, e)
```

Output:

```text
0 status of C-5005
1 status of C-5005
2 query_payer rate limit exceeded
11 status of C-5005
```

### DECO-A02 · Type-checking decorator

Write `@typechecked` that reads the function's type hints (`typing.get_type_hints`) and validates argument types at call time
(support plain classes and `X | None`). Decorate `prescribe(drug: str, dose_mg: int, note: str | None = None)`.

```python
import functools
import inspect
import types
import typing

def typechecked(fn):
    hints = typing.get_type_hints(fn)
    sig = inspect.signature(fn)

    def ok(value, hint):
        if isinstance(hint, types.UnionType) or typing.get_origin(hint) is typing.Union:
            return any(ok(value, h) for h in typing.get_args(hint))
        return isinstance(value, hint)

    @functools.wraps(fn)
    def wrapper(*args, **kwargs):
        bound = sig.bind(*args, **kwargs)
        for name, value in bound.arguments.items():
            if name in hints and not ok(value, hints[name]):
                raise TypeError(f"{name}={value!r} is not {hints[name]}")
        return fn(*args, **kwargs)
    return wrapper

@typechecked
def prescribe(drug: str, dose_mg: int, note: str | None = None):
    return f"{drug} {dose_mg}mg {note or ''}".strip()

print(prescribe("Metformin", 500), "|", prescribe("Warfarin", 5, note="check INR"))
try:
    prescribe("Warfarin", "5mg")
except TypeError as e:
    print("TypeError:", e)
```

Output:

```text
Metformin 500mg | Warfarin 5mg check INR
TypeError: dose_mg='5mg' is not <class 'int'>
```

### DECO-A03 · Class decorators

Write a class decorator `@singleton` that makes a class return the same instance every time (store instances in a closure
dict). Show that two `AuditLog()` calls give the same object, and discuss in a comment why a module-level instance is often
simpler.

```python
import functools

def singleton(cls):
    instances = {}

    @functools.wraps(cls)
    def get(*args, **kwargs):
        if cls not in instances:
            instances[cls] = cls(*args, **kwargs)
        return instances[cls]
    return get

@singleton
class AuditLog:
    def __init__(self):
        self.events = []

a, b = AuditLog(), AuditLog()
a.events.append("login")
print(a is b, b.events)  # note: AuditLog is now a function, so isinstance(a, AuditLog) no longer works
```

Output:

```text
True ['login']
```

### DECO-A04 · Decorators and async

Write a decorator that works for both normal and `async` functions (use `inspect.iscoroutinefunction`) and logs the call. Run an
async lab-fetch function with `asyncio.run` and a normal one.

```python
import asyncio
import functools
import inspect

def logged(fn):
    if inspect.iscoroutinefunction(fn):
        @functools.wraps(fn)
        async def awrapper(*a, **k):
            print(f"async call {fn.__name__}{a}")
            return await fn(*a, **k)
        return awrapper

    @functools.wraps(fn)
    def wrapper(*a, **k):
        print(f"call {fn.__name__}{a}")
        return fn(*a, **k)
    return wrapper

@logged
async def fetch_lab(pid):
    await asyncio.sleep(0)
    return f"labs for {pid}"

@logged
def local_lookup(pid):
    return f"chart {pid}"

print(asyncio.run(fetch_lab(101)), "|", local_lookup(101))
```

Output:

```text
async call fetch_lab(101,)
call local_lookup(101,)
labs for 101 | chart 101
```

### DECO-A05 · Context-aware decorators

Write a decorator `@transactional` for methods of an in-memory `Store` that snapshots `self.data` before the call and restores
it if the method raises. Show a failed multi-step update being rolled back.

```python
import copy
import functools

def transactional(method):
    @functools.wraps(method)
    def wrapper(self, *a, **k):
        snapshot = copy.deepcopy(self.data)
        try:
            return method(self, *a, **k)
        except Exception:
            self.data = snapshot
            raise
    return wrapper

class Store:
    def __init__(self):
        self.data = {"beds_free": 2, "admitted": []}

    @transactional
    def admit_many(self, pids):
        for pid in pids:
            if self.data["beds_free"] == 0:
                raise RuntimeError("no beds")
            self.data["beds_free"] -= 1
            self.data["admitted"].append(pid)

s = Store()
try:
    s.admit_many([101, 102, 103])
except RuntimeError as e:
    print(e, "->", s.data)
s.admit_many([101])
print(s.data)
```

Output:

```text
no beds -> {'beds_free': 2, 'admitted': []}
{'beds_free': 1, 'admitted': [101]}
```

### DECO-A06 · Decorators with parameters

Write a `@cache_by(*arg_names)` decorator that caches results using only the named arguments as the key (ignoring others like a
`verbose` flag), using `inspect.signature(...).bind`.

```python
import functools
import inspect

def cache_by(*names):
    def deco(fn):
        sig, cache = inspect.signature(fn), {}

        @functools.wraps(fn)
        def wrapper(*a, **k):
            bound = sig.bind(*a, **k)
            bound.apply_defaults()
            key = tuple(bound.arguments[n] for n in names)
            if key not in cache:
                cache[key] = fn(*a, **k)
            return cache[key]
        wrapper.cache = cache
        return wrapper
    return deco

runs = []

@cache_by("pid")
def summary(pid, verbose=False):
    runs.append(pid)
    return f"summary {pid}"

summary(101)
summary(101, verbose=True)
summary(pid=102)
print(runs, list(summary.cache))
```

Output:

```text
[101, 102] [(101,), (102,)]
```

### DECO-A07 · Descriptor-based decorators

Explain why a class-based decorator breaks on methods (no `self` binding) and fix it by implementing `__get__` (descriptor
protocol) so it works on both functions and methods.

```python
import functools
import types

class CountCalls:
    def __init__(self, fn):
        functools.update_wrapper(self, fn)
        self.fn, self.calls = fn, 0

    def __call__(self, *a, **k):
        self.calls += 1
        return self.fn(*a, **k)

    def __get__(self, obj, objtype=None):
        return self if obj is None else types.MethodType(self, obj)

class Ward:
    def __init__(self, name):
        self.name = name

    @CountCalls
    def census(self):
        return f"{self.name} census"

w = Ward("ICU")
print(w.census(), w.census(), Ward.census.calls)
```

Output:

```text
ICU census ICU census 2
```

### DECO-A08 · Built-in class decorators

Implement your own minimal `my_property` descriptor class (supporting getter and `.setter`) and use it like `@property` on a
`Vital.systolic` with validation.

```python
class my_property:
    def __init__(self, fget, fset=None):
        self.fget, self.fset = fget, fset

    def setter(self, fset):
        return my_property(self.fget, fset)

    def __get__(self, obj, objtype=None):
        return self if obj is None else self.fget(obj)

    def __set__(self, obj, value):
        if self.fset is None:
            raise AttributeError("read-only")
        self.fset(obj, value)

class Vital:
    @my_property
    def systolic(self):
        return self._s

    @systolic.setter
    def systolic(self, v):
        if not 70 <= v <= 250:
            raise ValueError("systolic out of range")
        self._s = v

v = Vital()
v.systolic = 128
print(v.systolic)
try:
    v.systolic = 400
except ValueError as e:
    print(e)
```

Output:

```text
128
systolic out of range
```

### DECO-A09 · Dataclass decorator

Use `@dataclass(order=True, frozen=True, slots=True)` for an `Appointment(time, patient_id)` and show the generated methods:
ordering, immutability, hashing (use in a set) and `__slots__`.

```python
from dataclasses import FrozenInstanceError, dataclass

@dataclass(order=True, frozen=True, slots=True)
class Appointment:
    time: str
    patient_id: int

appts = [Appointment("10:30", 103), Appointment("09:00", 101), Appointment("09:00", 101)]
print(sorted(set(appts)), hasattr(Appointment, "__slots__"))
try:
    appts[0].time = "11:00"
except FrozenInstanceError:
    print("frozen: cannot change time")
```

Output:

```text
[_.<locals>.Appointment(time='09:00', patient_id=101), _.<locals>.Appointment(time='10:30', patient_id=103)] True
frozen: cannot change time
```

### DECO-A10 · Decorator for generators

Write a decorator `@primed` that advances a generator-based coroutine to its first `yield` automatically. Use it for a running
average coroutine that receives heart rates via `send`.

```python
import functools
from amerimed import VITALS

def primed(gen_fn):
    @functools.wraps(gen_fn)
    def wrapper(*a, **k):
        gen = gen_fn(*a, **k)
        next(gen)
        return gen
    return wrapper

@primed
def averager():
    total = count = 0
    avg = None
    while True:
        value = yield avg
        total, count = total + value, count + 1
        avg = round(total / count, 1)

avg = averager()
print([avg.send(v["heart_rate"]) for v in VITALS if v["heart_rate"] is not None])
```

Output:

```text
[72.0, 80.0, 88.0, 83.5, 82.6, 84.8, 82.1]
```

### DECO-A11 · Single dispatch

Use `functools.singledispatchmethod` in a `Exporter` class to export a `dict` (one row), a `list` (many rows) and a `str`
(already CSV) differently.

```python
from functools import singledispatchmethod
from amerimed import CLAIMS

class Exporter:
    @singledispatchmethod
    def export(self, data):
        raise TypeError(f"cannot export {type(data).__name__}")

    @export.register
    def _(self, data: dict):
        return ",".join(str(v) for v in data.values())

    @export.register
    def _(self, data: list):
        return "\n".join(self.export(row) for row in data)

    @export.register
    def _(self, data: str):
        return data

e = Exporter()
print(e.export(CLAIMS[0]))
print(e.export(CLAIMS[1:3]))
print(e.export("raw,csv"))
```

Output:

```text
C-5001,1001,Medicare,180.0,144.0,Paid
C-5002,1002,Aetna,5400.0,4860.0,Paid
C-5003,1003,Cigna,1250.5,0.0,Denied
raw,csv
```

### DECO-A12 · Decorators and testing

Show how to bypass a decorator in tests: with `functools.wraps`, the original function is available as `__wrapped__`. Call a
`@requires_role`-protected function directly through `__wrapped__`, and use `inspect.unwrap` on a doubly-decorated function.

```python
import functools
import inspect

def requires_admin(fn):
    @functools.wraps(fn)
    def wrapper(user, *a):
        if user != "admin":
            raise PermissionError("admin only")
        return fn(user, *a)
    return wrapper

def logged(fn):
    @functools.wraps(fn)
    def wrapper(*a):
        return fn(*a)
    return wrapper

@logged
@requires_admin
def purge_chart(user, pid):
    return f"purged {pid}"

print(inspect.unwrap(purge_chart)("tester", 101))
try:
    purge_chart("tester", 101)
except PermissionError as e:
    print("decorated:", e)
```

Output:

```text
purged 101
decorated: admin only
```

### DECO-A13 · Parametrized class decorator

Write a class decorator factory `@validate_fields(**rules)` that wraps the class's `__init__` to validate attributes after
construction (rules are predicates per attribute). Apply to a `Prescription` class.

```python
import functools

def validate_fields(**rules):
    def deco(cls):
        original = cls.__init__

        @functools.wraps(original)
        def __init__(self, *a, **k):
            original(self, *a, **k)
            for field, rule in rules.items():
                if not rule(getattr(self, field)):
                    raise ValueError(f"{cls.__name__}.{field}={getattr(self, field)!r} is invalid")
        cls.__init__ = __init__
        return cls
    return deco

@validate_fields(dose_mg=lambda d: 0 < d <= 1000, days=lambda d: 1 <= d <= 90)
class Prescription:
    def __init__(self, drug, dose_mg, days):
        self.drug, self.dose_mg, self.days = drug, dose_mg, days

print(vars(Prescription("Metformin", 500, 90)))
try:
    Prescription("Warfarin", 5, 365)
except ValueError as e:
    print(e)
```

Output:

```text
{'drug': 'Metformin', 'dose_mg': 500, 'days': 90}
Prescription.days=365 is invalid
```

### DECO-A14 · Decorator ordering pitfalls

Show the pitfall of putting `@staticmethod` under another decorator in older styles vs above it: decorate a static method with
`@log_calls` correctly (staticmethod outermost) and show it works from the class and an instance.

```python
import functools

def log_calls(fn):
    @functools.wraps(fn)
    def wrapper(*a):
        print("calling", fn.__name__, a)
        return fn(*a)
    return wrapper

class Units:
    @staticmethod
    @log_calls
    def f_to_c(f):
        return round((f - 32) * 5 / 9, 1)

print(Units.f_to_c(98.6), Units().f_to_c(101.3))
```

Output:

```text
calling f_to_c (98.6,)
calling f_to_c (101.3,)
37.0 38.5
```

### DECO-A15 · Observability decorator

Build a `@traced` decorator that records structured spans `{name, args, ok, error}` into a list (like a tracing library), and
nests correctly when traced functions call each other (track a parent span id with a stack).

```python
import functools
import itertools
SPANS, STACK, IDS = [], [], itertools.count(1)

def traced(fn):
    @functools.wraps(fn)
    def wrapper(*a, **k):
        span = {"id": next(IDS), "parent": STACK[-1] if STACK else None, "name": fn.__name__, "ok": True}
        STACK.append(span["id"])
        try:
            return fn(*a, **k)
        except Exception as e:
            span.update(ok=False, error=type(e).__name__)
            raise
        finally:
            STACK.pop()
            SPANS.append(span)
    return wrapper

@traced
def load_patient(pid):
    if pid == 999:
        raise KeyError(pid)
    return pid

@traced
def discharge(pid):
    load_patient(pid)
    return "ok"

discharge(101)
try:
    discharge(999)
except KeyError:
    pass
for s in SPANS:
    print(s)
```

Output:

```text
{'id': 2, 'parent': 1, 'name': 'load_patient', 'ok': True}
{'id': 1, 'parent': None, 'name': 'discharge', 'ok': True}
{'id': 4, 'parent': 3, 'name': 'load_patient', 'ok': False, 'error': 'KeyError'}
{'id': 3, 'parent': None, 'name': 'discharge', 'ok': False, 'error': 'KeyError'}
```

## Expert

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

```python
from functools import wraps
from amerimed import PATIENTS

def requires(*roles, audit=None):
    needed = set(roles)

    def decorator(fn):
        @wraps(fn)
        def wrapper(user, *args, **kwargs):
            allowed = bool(needed & set(user.get("roles", ())))
            if audit is not None:
                audit.append((user["name"], fn.__name__, "allowed" if allowed else "denied"))
            if not allowed:
                raise PermissionError(f"{user['name']} needs one of {sorted(needed)} for {fn.__name__}")
            return fn(user, *args, **kwargs)

        wrapper.required_roles = needed
        return wrapper
    return decorator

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
    view_claims(nurse, 101)
    raise AssertionError
except PermissionError as e:
    print("PermissionError:", e)
assert audit == [("ann", "view_chart", "allowed"), ("ann", "view_claims", "denied")]
assert view_chart.__name__ == "view_chart" and view_chart.__doc__ == "Return a patient's chart."
assert view_chart.required_roles == {"doctor", "nurse"}
print(audit)
```

Output:

```text
PermissionError: ann needs one of ['billing'] for view_claims
[('ann', 'view_chart', 'allowed'), ('ann', 'view_claims', 'denied')]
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

```python
import time
from functools import wraps

def timed(log):
    def deco(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            start = time.perf_counter()
            try:
                return fn(*args, **kwargs)
            finally:  # time failures too
                log.append((fn.__name__, round((time.perf_counter() - start) * 1000, 3)))
        return wrapper
    return deco

def retry(times, on):
    def deco(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            for attempt in range(1, times + 1):
                try:
                    return fn(*args, **kwargs)
                except on:
                    if attempt == times:
                        raise
        return wrapper
    return deco

def cached(fn):
    cache = {}

    @wraps(fn)
    def wrapper(*args):
        if args not in cache:
            cache[args] = fn(*args)
        return cache[args]
    return wrapper

def make_fetch(fail_times):
    def fetch_eligibility(pid):
        fetch_eligibility.calls += 1
        if fetch_eligibility.calls <= fail_times:
            raise ConnectionError("payer timeout")
        return "eligible"
    fetch_eligibility.calls = 0
    return fetch_eligibility

log1, log2 = [], []
f1 = make_fetch(fail_times=1)
a = cached(timed(log1)(retry(3, ConnectionError)(f1)))
assert a(101) == "eligible" and a(101) == "eligible" and len(log1) == 1 and f1.calls == 2
f2 = make_fetch(fail_times=2)
b = retry(3, ConnectionError)(timed(log2)(f2))
assert b(101) == "eligible" and len(log2) == 3 and f2.calls == 3
print("cached outermost:", len(log1), "timing(s);", "retry outermost:", len(log2), "timing(s)")
```

Output:

```text
cached outermost: 1 timing(s); retry outermost: 3 timing(s)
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

```python
from functools import cached_property

class LabResult:
    LIMITS = {"glucose": (20, 600), "potassium": (1.5, 9.0)}
    REFERENCE = {"glucose": (70, 140), "potassium": (3.5, 5.1)}
    computed = 0

    def __init__(self, test, value, unit):
        self.test, self.unit, self.history = test, unit, []
        self.value = value  # goes through the setter

    @property
    def value(self):
        return self._value

    @value.setter
    def value(self, v):
        lo, hi = self.LIMITS[self.test]
        v = float(v)
        if not lo <= v <= hi:
            raise ValueError(f"{self.test} {v} outside {lo}..{hi}")
        self._value = v
        self.history.append(v)

    @property
    def flag(self):
        lo, hi = self.REFERENCE[self.test]
        return "LOW" if self._value < lo else "HIGH" if self._value > hi else "NORMAL"

    @cached_property
    def reference_text(self):
        LabResult.computed += 1
        lo, hi = self.REFERENCE[self.test]
        return f"{self.test} {lo}-{hi} {self.unit}"

    @classmethod
    def from_hl7(cls, segment):
        kind, test, value, unit = segment.split("|")
        if kind != "OBX":
            raise ValueError("not an OBX segment")
        return cls(test, value, unit)

    @staticmethod
    def mg_dl_to_mmol(glucose):
        return round(glucose / 18, 1)

r = LabResult.from_hl7("OBX|glucose|182|mg/dL")
assert (r.test, r.value, r.unit, r.flag) == ("glucose", 182.0, "mg/dL", "HIGH")
r.value = 90
assert r.flag == "NORMAL" and r.history == [182.0, 90.0]
try:
    r.value = 2000
    raise AssertionError
except ValueError as e:
    print("ValueError:", e)
assert r.reference_text == "glucose 70-140 mg/dL" and r.reference_text and LabResult.computed == 1
assert LabResult.mg_dl_to_mmol(180) == 10.0
try:
    r.flag = "LOW"
    raise AssertionError
except AttributeError as e:
    print("AttributeError:", e)
print(r.history, r.reference_text)
```

Output:

```text
ValueError: glucose 2000.0 outside 20..600
AttributeError: property 'flag' of '_.<locals>.LabResult' object has no setter
[182.0, 90.0] glucose 70-140 mg/dL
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

```python
import inspect
from functools import wraps
from amerimed import PRESCRIPTIONS

MODELS = {}

def register_model(table):
    def decorate(cls):
        fields = [p for p in inspect.signature(cls.__init__).parameters if p != "self"]

        def __repr__(self):
            body = ", ".join(f"{f}={getattr(self, f)!r}" for f in fields)
            return f"{cls.__name__}({body})"

        def to_row(self):
            return {f: getattr(self, f) for f in fields}

        cls.table, cls.__repr__, cls.to_row = table, __repr__, to_row
        MODELS[table] = cls
        return cls
    return decorate

def validated(**checks):
    def decorate(cls):
        original = cls.__init__

        @wraps(original)  # keeps the signature that register_model reads
        def __init__(self, *args, **kwargs):
            bound = inspect.signature(original).bind(self, *args, **kwargs)
            for field, check in checks.items():
                if field in bound.arguments and not check(bound.arguments[field]):
                    raise ValueError(f"{cls.__name__}.{field} failed check: {bound.arguments[field]!r}")
            original(self, *args, **kwargs)

        cls.__init__ = __init__
        return cls
    return decorate

@register_model(table="prescriptions")
@validated(dose_mg=lambda v: v > 0, days=lambda v: 1 <= v <= 365, drug=lambda v: bool(v and v.strip()))
class Prescription:
    def __init__(self, rx_id, patient_id, drug, dose_mg, days):
        self.rx_id, self.patient_id, self.drug, self.dose_mg, self.days = rx_id, patient_id, drug, dose_mg, days

rx = Prescription(**PRESCRIPTIONS[0])
assert repr(rx) == "Prescription(rx_id=9001, patient_id=101, drug='Metformin', dose_mg=500, days=90)"
assert rx.to_row() == PRESCRIPTIONS[0] and Prescription.table == "prescriptions"
assert MODELS["prescriptions"] is Prescription
try:
    Prescription(**{**PRESCRIPTIONS[0], "dose_mg": 0})
    raise AssertionError
except ValueError as e:
    print("ValueError:", e)
    assert "dose_mg" in str(e)
print(rx)
```

Output:

```text
ValueError: Prescription.dose_mg failed check: 0
Prescription(rx_id=9001, patient_id=101, drug='Metformin', dose_mg=500, days=90)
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

```python
import time
from collections import deque
from functools import update_wrapper

class RateLimit:
    def __init__(self, calls, per_seconds, clock=time.monotonic):
        self.calls, self.per, self.clock = calls, per_seconds, clock

    def __call__(self, fn):
        limiter = self
        stamps = deque()

        def wrapper(*args, **kwargs):
            now = limiter.clock()
            while stamps and now - stamps[0] >= limiter.per:
                stamps.popleft()
            if len(stamps) >= limiter.calls:
                raise RuntimeError(f"rate limit {limiter.calls}/{limiter.per}s exceeded for {fn.__name__}")
            stamps.append(now)
            return fn(*args, **kwargs)

        def remaining():
            now = limiter.clock()
            return limiter.calls - sum(1 for s in stamps if now - s < limiter.per)

        update_wrapper(wrapper, fn)
        wrapper.remaining = remaining
        return wrapper

now = [0.0]

@RateLimit(2, 1.0, clock=lambda: now[0])
def check_eligibility(pid):
    "Ask the payer."
    return f"{pid}: ok"

assert check_eligibility(101) == "101: ok" and check_eligibility(102) == "102: ok"
try:
    check_eligibility(103)
    raise AssertionError
except RuntimeError as e:
    print("RuntimeError:", e)
now[0] = 0.5
assert check_eligibility.remaining() == 0
now[0] = 1.01
assert check_eligibility.remaining() == 2 and check_eligibility(103) == "103: ok"
assert check_eligibility.__name__ == "check_eligibility" and check_eligibility.__doc__ == "Ask the payer."
print("remaining after 103:", check_eligibility.remaining())
```

Output:

```text
RuntimeError: rate limit 2/1.0s exceeded for check_eligibility
remaining after 103: 1
```
