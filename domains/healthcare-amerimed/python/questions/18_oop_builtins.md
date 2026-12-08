# 18 · OOP Built-in (Dunder) Methods and Attributes

[All topics](README.md) · [Practice data](DATA_GUIDE.md) · Study material: [python-object-oriented-programming/oop-builtins](https://github.com/tinitiateprime/python/tree/main/python-object-oriented-programming/oop-builtins)

Subtopics: __init__, __del__, __str__, __repr__, __sizeof__, __len__, __add__, __getitem__ and __setitem__, __iter__, __class__, __bases__, __dict__ and __doc__.

Put `amerimed.py` in the same folder as your answer file and start with `from amerimed import *` whenever a question uses PATIENTS, ENCOUNTERS, CLAIMS or the other practice data.

## Beginner

### DUNDER-B01 · __init__

Write `class Medication` with `__init__(self, drug, dose_mg)` and print an object's attributes.

### DUNDER-B02 · __str__

Add `__str__` to `Medication` so `print(m)` shows `Metformin 500 mg`.

### DUNDER-B03 · __repr__

Add `__repr__` returning `Medication('Metformin', 500)`. Print a list of two medications to see `__repr__` being used.

### DUNDER-B04 · __len__

Write `class WaitingRoom` holding a list of patient ids and implement `__len__`. Print `len(room)` after adding 3 patients.

### DUNDER-B05 · __getitem__

Implement `__getitem__` in `WaitingRoom` so `room[0]` returns the first patient id and `room[-1]` the last.

### DUNDER-B06 · __setitem__

Implement `__setitem__` in a `BedBoard` class so `board["101A"] = 101` assigns a patient to a bed. Print the internal dict.

### DUNDER-B07 · __add__

Implement `__add__` on `Charge(amount)` so `Charge(180) + Charge(320)` returns a new `Charge(500)`.

### DUNDER-B08 · __iter__

Implement `__iter__` on `WaitingRoom` so you can loop `for pid in room:`.

### DUNDER-B09 · __doc__

Give a class `Ward` a docstring and print `Ward.__doc__`.

### DUNDER-B10 · __dict__

Print the `__dict__` of a `Patient` object and of the `Patient` class (only keys that don't start with `__`).

### DUNDER-B11 · __class__

Print `obj.__class__` and `obj.__class__.__name__` for a `Patient` object, an int and a list.

### DUNDER-B12 · __bases__

Create `class Staff`, `class Nurse(Staff)` and print `Nurse.__bases__` and `Staff.__bases__`.

### DUNDER-B13 · __del__

Add `__del__` to a `TempFileHandle` class that prints `cleaning up <name>`. Create an object and delete it with `del`.

### DUNDER-B14 · __sizeof__

Print `sys.getsizeof()` for an empty list, a list of 8 patient ids and a `Patient` object, and call `__sizeof__()` directly
on the list.

### DUNDER-B15 · __str__ vs __repr__

Write a class with BOTH `__str__` and `__repr__` and show which one `print()`, `str()`, `repr()` and an f-string with
`!r` use.

## Intermediate

### DUNDER-I01 · __eq__ and __hash__

Implement `__eq__` and `__hash__` on `Medication(drug, dose_mg)` so two equal medications are de-duplicated in a set. Build
Medications from PRESCRIPTIONS (Lisinopril 10 appears twice).

### DUNDER-I02 · Comparison methods

Implement `__lt__` (and use `functools.total_ordering`) on `Appointment(time, patient)` so a list of appointments can be
sorted with `sorted()` and compared with `<=`.

### DUNDER-I03 · __getitem__ and __setitem__

Write `VitalsSeries` that stores readings by date and supports `series["2024-01-05"]`, assignment, `del series[date]`
(`__delitem__`), `in` (`__contains__`) and `len`.

### DUNDER-I04 · __getitem__ with slices

Make `__getitem__` support slices: `room[1:3]` should return a new `WaitingRoom`, while `room[0]` returns a patient id.

### DUNDER-I05 · __iter__

Make a class `ClaimBatch` iterable using a generator in `__iter__` that yields only claims of a given status passed to the
constructor. Loop over Denied claims.

### DUNDER-I06 · __add__ and __radd__

Implement `__add__` and `__radd__` on `Charge` so `sum([Charge(...), ...])` works (sum starts with 0). Total all encounter
charges (skip None).

### DUNDER-I07 · __bool__

Implement `__bool__` on `WaitingRoom` (True when not empty) and use it in `if room:` / `while room:` to process patients.

### DUNDER-I08 · __call__

Implement `__call__` on a `CopayCalculator(rate, cap)` so its instances can be used like functions: `medicare(5400)`.

### DUNDER-I09 · __contains__

Implement `__contains__` on a `Formulary` class that checks drug names case-insensitively, so `"warfarin" in formulary`
is True.

### DUNDER-I10 · __dict__

Use `__dict__` to write a generic `to_dict(obj)` and `from_dict(cls, data)` for simple classes; round-trip a `Patient`
object.

### DUNDER-I11 · __class__

Use `type(self)(...)` / `self.__class__(...)` in a method so subclasses return instances of their own type: `Charge.scale(k)`
should return a `CopayCharge` when called on a `CopayCharge`.

### DUNDER-I12 · __bases__ and __mro__

Print `__mro__` for a class hierarchy `Person -> Staff -> Nurse` and `Nurse.__bases__`; use `issubclass` to check
relationships.

### DUNDER-I13 · __format__

Implement `__format__` on `Vital` so `f"{v:bp}"` shows `128/82`, `f"{v:full}"` shows `BP 128/82 HR 72`, and the default
shows the BP. Format all VITALS rows.

### DUNDER-I14 · __del__

Explain why `__del__` is unreliable for clean-up: show it does not run while another reference exists, and use
`weakref.finalize` as a safer alternative.

### DUNDER-I15 · __len__ and __iter__

Write `class Census` built from ENCOUNTERS that supports `len()` (distinct patients), iteration (patient ids sorted) and
`reversed()` via `__reversed__`.

## Advanced

### DUNDER-A01 · Container protocol

Implement a `PatientRegistry` that behaves like a read-only mapping by subclassing `collections.abc.Mapping` and implementing
only `__getitem__`, `__iter__` and `__len__`. Show you get `keys()`, `items()`, `get()`, `in` and `==` for free.

### DUNDER-A02 · Arithmetic protocol

Implement a full numeric protocol for `Dose(mg)`: `__add__`, `__sub__`, `__mul__`, `__rmul__`, `__truediv__` (Dose/Dose ->
float, Dose/number -> Dose), `__neg__`, `__abs__`, `__eq__`, `__lt__`, `__bool__` and return `NotImplemented` for unsupported
types. Show `Dose(5) + "x"` raises TypeError.

### DUNDER-A03 · Context manager protocol

Implement `__enter__`/`__exit__` on an `AuditSession` that records start/end, counts actions, and on an exception records the
error type and suppresses only `PermissionError` (returning True), letting other errors propagate.

### DUNDER-A04 · Attribute access

Write a `FhirResource` wrapper around a dict where attribute access falls back to the dict's keys via `__getattr__`
(`res.gender` reads `data["gender"]`), and `__setattr__` blocks changes except through an `update()` method. Show that
missing attributes raise AttributeError.

### DUNDER-A05 · Iterator protocol

Write a separate iterator class `PageIterator` (with `__iter__` returning self and `__next__` raising StopIteration) for a
`Paginated` container of encounters, so the container can be iterated multiple times independently. Show two independent
iterations interleaved.

### DUNDER-A06 · __new__

Use `__new__` to implement an interning cache for `Icd10Code(code)`: creating the same code twice returns the same object.
Show `Icd10Code("I10") is Icd10Code("I10")` and that unknown codes raise ValueError before `__init__` runs.

### DUNDER-A07 · __sizeof__

Implement `__sizeof__` on a `ChartArchive` class that holds a list of note strings so `sys.getsizeof(archive)` includes the
size of the list and every note. Compare with the default size.

### DUNDER-A08 · Hashing rules

Show the hash/eq contract: (a) a class that defines `__eq__` gets `__hash__ = None` automatically; (b) a mutable object used
as a dict key whose hash changes after insertion can no longer be found. Demonstrate both and explain the fix.

### DUNDER-A09 · Rich comparison

Implement `__eq__`/`__lt__` that compare `Priority` objects AND plain ints (ESI levels), returning `NotImplemented` for other
types so Python can try the reflected operation. Show `Priority(2) < 3`, `1 < Priority(2)` and sorting a mixed list.

### DUNDER-A10 · __getitem__ on a class

Implement `__class_getitem__` so `TypedList[int]` returns a subclass that validates item types on `append`. Use it for a list
of patient ids, then try appending a string.

### DUNDER-A11 · __repr__ design

Write a mixin `ReprMixin` whose `__repr__` lists the object's `__dict__` items (excluding private `_` keys) as
`ClassName(field=value, ...)`, so `eval(repr(obj))` recreates the object for simple classes. Use it on `Patient` and verify.

### DUNDER-A12 · __init_subclass__ and __set_name__

Use `__set_name__` in a `Field` descriptor so it knows its own attribute name, and `__init_subclass__` on a `Record` base to
collect all `Field`s into `cls._fields`. Build a `ClaimRecord` with three fields and a generic `__init__` that sets them in
order.

### DUNDER-A13 · Operator overloading design

Build a `DateRange(start, end)` value class with `__contains__` (date in range), `__len__` (days), `__and__` (overlap ->
DateRange or None), `__iter__` (each day), `__eq__`, `__hash__` and `__repr__`. Find which encounters fall in the overlap of
two ranges.

### DUNDER-A14 · __copy__ and __deepcopy__

Implement `__copy__` and `__deepcopy__` on a `CarePlan` (patient id, list of tasks, and a shared reference to a `Provider`
object that must NOT be duplicated even in a deep copy). Show which parts are shared after each kind of copy.

### DUNDER-A15 · Introspection

Write `describe_class(cls)` that prints the class name, docstring, bases, MRO, public methods (with signatures) and class
attributes, using `__name__`, `__doc__`, `__bases__`, `__mro__`, `__dict__` and `inspect.signature`. Run it on a small `Nurse`
class hierarchy.

## Expert

Expert questions are job-ready challenges: each one combines several ideas, has traps in the data and ends with **acceptance checks**. Paste the checks under your answer and run it: if every `assert` passes, your answer is correct.

### DUNDER-E01 · __add__, comparison and __hash__ (a Money value type)

Write an immutable `Money(amount, currency="USD")` value type that stores cents as an int. Support `+`, `-`,
`*` by an int/float (rounded half-up to the cent), `sum()` (needs `__radd__` with 0), `==`/`<` (via
`functools.total_ordering`), `__hash__` consistent with `__eq__`, `__bool__` (zero is falsy), and `__str__` like
`$1,250.50`. Adding different currencies raises `TypeError`. Return `NotImplemented` for unsupported operand types.

Acceptance checks:

```python
from amerimed import CLAIMS
total = sum(Money(c["billed"]) for c in CLAIMS)
assert str(total) == "$19,280.50" and total == Money(19280.5)
assert str(Money(1250.50) * 0.85) == "$1,062.93"
assert Money(5) - Money(7.5) == Money(-2.5) and str(Money(-2.5)) == "-$2.50"
assert len({Money(1), Money(1.00), Money(2)}) == 2 and not Money(0) and Money(1) < Money(2)
try:
    Money(1) + Money(1, "EUR"); raise AssertionError
except TypeError:
    pass
try:
    Money(1) + 5; raise AssertionError
except TypeError:
    pass
```

### DUNDER-E02 · __getitem__, __setitem__, __len__ and __iter__ (a typed table)

Write a `Table` class wrapping a list of row dicts that behaves like a mini DataFrame:
`len(t)`, iteration over rows, `t[3]` (a row), `t[2:5]` (a new `Table`), `t["charge"]` (a column list),
`t[["encounter_id", "charge"]]` (a new Table with only those columns), `t["discounted"] = [...]` (adds a column; the
length must match, else `ValueError`), and a boolean-mask filter `t[[True, False, ...]]`. Any other key type raises
`TypeError`.

Acceptance checks:

```python
from amerimed import ENCOUNTERS
t = Table(ENCOUNTERS)
assert len(t) == 10 and t[0]["encounter_id"] == 1001 and len(t[2:5]) == 3 and isinstance(t[2:5], Table)
assert t["charge"][-1] is None
slim = t[["encounter_id", "charge"]]
assert list(slim[0]) == ["encounter_id", "charge"]
t["open"] = [e["status"] == "Open" for e in t]
assert [r["encounter_id"] for r in t[t["open"]]] == [1005, 1008, 1010]
assert "open" not in ENCOUNTERS[0]
for bad in (lambda: t.__setitem__("x", [1]), lambda: t[1.5]):
    try:
        bad(); raise AssertionError
    except (ValueError, TypeError):
        pass
```

### DUNDER-E03 · __enter__/__exit__ and __del__ (a context manager class)

Write a class `AuditSession(user, log)` used with `with`: `__enter__` appends `"open <user>"` and returns the session;
inside the block the code calls `session.record(action)`; `__exit__` appends `"close <user> ok"` or
`"close <user> error <ExceptionName>"`, **re-raises** every exception except `PermissionError`, which it logs and
suppresses (return True). Also give it a `__del__` that appends `"gc <user>"` only if the session was never closed,
and show why you should not rely on `__del__` for cleanup.

Acceptance checks:

```python
log = []
with AuditSession("nurse1", log) as s:
    s.record("view 101")
with AuditSession("nurse2", log) as s:
    raise PermissionError("no access to 108")
try:
    with AuditSession("nurse3", log) as s:
        raise KeyError("bad")
except KeyError:
    pass
assert log == ["open nurse1", "nurse1: view 101", "close nurse1 ok", "open nurse2",
               "close nurse2 error PermissionError", "open nurse3", "close nurse3 error KeyError"]
```

### DUNDER-E04 · __repr__, __str__, __format__ and __eq__ (a vital-sign reading)

Write a `Reading(kind, value, unit)` class where: `repr` round-trips (`eval(repr(r)) == r`), `str` is friendly
(`"BP 128/82 mmHg"` for blood pressure stored as a tuple, `"Temp 98.6 °F"`), and `format(r, "c")` converts temperatures
to Celsius (`"Temp 37.0 °C"`) while `format(r, "")` equals `str(r)`; an unknown format spec raises `ValueError`.
Readings compare equal when kind, value and unit match. Use it in an f-string table of VITALS for patient 101.

Acceptance checks:

```python
bp, t = Reading("BP", (128, 82), "mmHg"), Reading("Temp", 98.6, "°F")
assert str(bp) == "BP 128/82 mmHg" and str(t) == "Temp 98.6 °F"
assert eval(repr(bp)) == bp and eval(repr(t)) == t
assert f"{t:c}" == "Temp 37.0 °C" and f"{t}" == str(t) and f"{bp:c}" == str(bp)
try:
    format(t, "k"); raise AssertionError
except ValueError:
    pass
```

### DUNDER-E05 · __class__, __bases__, __dict__ and __doc__ (introspection)

Write `describe_class(cls)` that returns a dict describing any class: its name, docstring's first line, the full
MRO as names (`__mro__`), direct bases (`__bases__`), the public methods **defined on the class itself** (from
`cls.__dict__`, sorted), class attributes that are not callables, and properties. Write `instance_state(obj)` that
returns `vars(obj)` plus `__slots__` values. Test it on a small `Claim` / `DeniedClaim` hierarchy.

Acceptance checks:

```python
d = describe_class(DeniedClaim)
assert d["name"] == "DeniedClaim" and d["doc"] == "A claim the payer refused."
assert d["mro"] == ["DeniedClaim", "Claim", "object"] and d["bases"] == ["Claim"]
assert d["methods"] == ["appeal"] and d["attributes"] == {"STATUS": "Denied"} and d["properties"] == ["days_open"]
assert describe_class(Claim)["methods"] == ["total"]
assert instance_state(DeniedClaim("C-5003", 1250.5)) == {"claim_id": "C-5003", "billed": 1250.5}
```
