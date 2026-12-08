# 18 · OOP Built-in (Dunder) Methods and Attributes — instructor solutions

[Instructor index](README.md) · [Student questions](../questions/18_oop_builtins.md) · Source: [18_oop_builtins.py](18_oop_builtins.py)

Reference answers only: any answer that produces the same result is acceptable. Output shown is from an actual run against `amerimed.py`.

## Beginner

### DUNDER-B01 · __init__

Write `class Medication` with `__init__(self, drug, dose_mg)` and print an object's attributes.

```python
class Medication:
    def __init__(self, drug, dose_mg):
        self.drug, self.dose_mg = drug, dose_mg

m = Medication("Metformin", 500)
print(m.drug, m.dose_mg)
```

Output:

```text
Metformin 500
```

### DUNDER-B02 · __str__

Add `__str__` to `Medication` so `print(m)` shows `Metformin 500 mg`.

```python
class Medication:
    def __init__(self, drug, dose_mg):
        self.drug, self.dose_mg = drug, dose_mg

    def __str__(self):
        return f"{self.drug} {self.dose_mg} mg"

print(Medication("Metformin", 500))
```

Output:

```text
Metformin 500 mg
```

### DUNDER-B03 · __repr__

Add `__repr__` returning `Medication('Metformin', 500)`. Print a list of two medications to see `__repr__` being used.

```python
class Medication:
    def __init__(self, drug, dose_mg):
        self.drug, self.dose_mg = drug, dose_mg

    def __repr__(self):
        return f"Medication({self.drug!r}, {self.dose_mg})"

print([Medication("Metformin", 500), Medication("Warfarin", 5)])
```

Output:

```text
[Medication('Metformin', 500), Medication('Warfarin', 5)]
```

### DUNDER-B04 · __len__

Write `class WaitingRoom` holding a list of patient ids and implement `__len__`. Print `len(room)` after adding 3 patients.

```python
class WaitingRoom:
    def __init__(self):
        self.patients = []

    def __len__(self):
        return len(self.patients)

room = WaitingRoom()
room.patients += [101, 102, 103]
print(len(room))
```

Output:

```text
3
```

### DUNDER-B05 · __getitem__

Implement `__getitem__` in `WaitingRoom` so `room[0]` returns the first patient id and `room[-1]` the last.

```python
class WaitingRoom:
    def __init__(self, patients):
        self.patients = list(patients)

    def __getitem__(self, i):
        return self.patients[i]

room = WaitingRoom([101, 102, 103])
print(room[0], room[-1])
```

Output:

```text
101 103
```

### DUNDER-B06 · __setitem__

Implement `__setitem__` in a `BedBoard` class so `board["101A"] = 101` assigns a patient to a bed. Print the internal dict.

```python
class BedBoard:
    def __init__(self):
        self.beds = {}

    def __setitem__(self, bed, pid):
        self.beds[bed] = pid

board = BedBoard()
board["101A"] = 101
board["101B"] = 104
print(board.beds)
```

Output:

```text
{'101A': 101, '101B': 104}
```

### DUNDER-B07 · __add__

Implement `__add__` on `Charge(amount)` so `Charge(180) + Charge(320)` returns a new `Charge(500)`.

```python
class Charge:
    def __init__(self, amount):
        self.amount = amount

    def __add__(self, other):
        return Charge(self.amount + other.amount)

    def __repr__(self):
        return f"Charge({self.amount})"

print(Charge(180) + Charge(320))
```

Output:

```text
Charge(500)
```

### DUNDER-B08 · __iter__

Implement `__iter__` on `WaitingRoom` so you can loop `for pid in room:`.

```python
class WaitingRoom:
    def __init__(self, patients):
        self.patients = list(patients)

    def __iter__(self):
        return iter(self.patients)

for pid in WaitingRoom([101, 102, 103]):
    print(pid)
```

Output:

```text
101
102
103
```

### DUNDER-B09 · __doc__

Give a class `Ward` a docstring and print `Ward.__doc__`.

```python
class Ward:
    """A hospital ward with a fixed number of beds."""

print(Ward.__doc__)
```

Output:

```text
A hospital ward with a fixed number of beds.
```

### DUNDER-B10 · __dict__

Print the `__dict__` of a `Patient` object and of the `Patient` class (only keys that don't start with `__`).

```python
class Patient:
    hospital = "AmeriMed"

    def __init__(self, pid, name):
        self.pid, self.name = pid, name

    def describe(self):
        return self.name

p = Patient(101, "Maria Lopez")
print(p.__dict__)
print([k for k in Patient.__dict__ if not k.startswith("__")])
```

Output:

```text
{'pid': 101, 'name': 'Maria Lopez'}
['hospital', 'describe']
```

### DUNDER-B11 · __class__

Print `obj.__class__` and `obj.__class__.__name__` for a `Patient` object, an int and a list.

```python
class Patient:
    pass

for obj in (Patient(), 101, [1, 2]):
    print(obj.__class__.__name__)
```

Output:

```text
Patient
int
list
```

### DUNDER-B12 · __bases__

Create `class Staff`, `class Nurse(Staff)` and print `Nurse.__bases__` and `Staff.__bases__`.

```python
class Staff:
    pass

class Nurse(Staff):
    pass

print([c.__name__ for c in Nurse.__bases__], [c.__name__ for c in Staff.__bases__])
```

Output:

```text
['Staff'] ['object']
```

### DUNDER-B13 · __del__

Add `__del__` to a `TempFileHandle` class that prints `cleaning up <name>`. Create an object and delete it with `del`.

```python
import gc

class TempFileHandle:
    def __init__(self, name):
        self.name = name

    def __del__(self):
        print(f"cleaning up {self.name}")

h = TempFileHandle("export.tmp")
del h
gc.collect()
```

Output:

```text
cleaning up export.tmp
```

### DUNDER-B14 · __sizeof__

Print `sys.getsizeof()` for an empty list, a list of 8 patient ids and a `Patient` object, and call `__sizeof__()` directly
on the list.

```python
import sys

class Patient:
    def __init__(self, pid):
        self.pid = pid

ids = list(range(101, 109))
print(sys.getsizeof([]) < sys.getsizeof(ids), ids.__sizeof__() > 0, sys.getsizeof(Patient(101)) > 0)
```

Output:

```text
True True True
```

### DUNDER-B15 · __str__ vs __repr__

Write a class with BOTH `__str__` and `__repr__` and show which one `print()`, `str()`, `repr()` and an f-string with
`!r` use.

```python
class Claim:
    def __str__(self):
        return "claim C-5001 (Paid)"

    def __repr__(self):
        return "Claim('C-5001')"

c = Claim()
print(c, str(c), repr(c), f"{c}", f"{c!r}")
```

Output:

```text
claim C-5001 (Paid) claim C-5001 (Paid) Claim('C-5001') claim C-5001 (Paid) Claim('C-5001')
```

## Intermediate

### DUNDER-I01 · __eq__ and __hash__

Implement `__eq__` and `__hash__` on `Medication(drug, dose_mg)` so two equal medications are de-duplicated in a set. Build
Medications from PRESCRIPTIONS (Lisinopril 10 appears twice).

```python
from amerimed import PRESCRIPTIONS

class Medication:
    def __init__(self, drug, dose_mg):
        self.drug, self.dose_mg = drug, dose_mg

    def __eq__(self, other):
        return (self.drug, self.dose_mg) == (other.drug, other.dose_mg)

    def __hash__(self):
        return hash((self.drug, self.dose_mg))

    def __repr__(self):
        return f"{self.drug} {self.dose_mg}"

meds = [Medication(r["drug"], r["dose_mg"]) for r in PRESCRIPTIONS]
print(len(meds), len(set(meds)))
```

Output:

```text
7 6
```

### DUNDER-I02 · Comparison methods

Implement `__lt__` (and use `functools.total_ordering`) on `Appointment(time, patient)` so a list of appointments can be
sorted with `sorted()` and compared with `<=`.

```python
from functools import total_ordering

@total_ordering
class Appointment:
    def __init__(self, time, patient):
        self.time, self.patient = time, patient

    def __eq__(self, other):
        return self.time == other.time

    def __lt__(self, other):
        return self.time < other.time

    def __repr__(self):
        return f"{self.time}:{self.patient}"

appts = [Appointment("10:30", 103), Appointment("09:00", 101), Appointment("09:30", 102)]
print(sorted(appts), appts[1] <= appts[2])
```

Output:

```text
[09:00:101, 09:30:102, 10:30:103] True
```

### DUNDER-I03 · __getitem__ and __setitem__

Write `VitalsSeries` that stores readings by date and supports `series["2024-01-05"]`, assignment, `del series[date]`
(`__delitem__`), `in` (`__contains__`) and `len`.

```python
from amerimed import VITALS

class VitalsSeries:
    def __init__(self):
        self._data = {}

    def __getitem__(self, date):
        return self._data[date]

    def __setitem__(self, date, reading):
        self._data[date] = reading

    def __delitem__(self, date):
        del self._data[date]

    def __contains__(self, date):
        return date in self._data

    def __len__(self):
        return len(self._data)

s = VitalsSeries()
for v in VITALS:
    if v["patient_id"] == 101:
        s[v["date"]] = (v["systolic"], v["diastolic"])
print(len(s), s["2024-01-05"], "2024-02-02" in s)
del s["2024-01-05"]
print(len(s), "2024-01-05" in s)
```

Output:

```text
2 (128, 82) True
1 False
```

### DUNDER-I04 · __getitem__ with slices

Make `__getitem__` support slices: `room[1:3]` should return a new `WaitingRoom`, while `room[0]` returns a patient id.

```python
class WaitingRoom:
    def __init__(self, patients):
        self.patients = list(patients)

    def __getitem__(self, key):
        if isinstance(key, slice):
            return WaitingRoom(self.patients[key])
        return self.patients[key]

    def __repr__(self):
        return f"WaitingRoom({self.patients})"

room = WaitingRoom([101, 102, 103, 104])
print(room[0], room[1:3], room[::-1])
```

Output:

```text
101 WaitingRoom([102, 103]) WaitingRoom([104, 103, 102, 101])
```

### DUNDER-I05 · __iter__

Make a class `ClaimBatch` iterable using a generator in `__iter__` that yields only claims of a given status passed to the
constructor. Loop over Denied claims.

```python
from amerimed import CLAIMS

class ClaimBatch:
    def __init__(self, claims, status):
        self.claims, self.status = claims, status

    def __iter__(self):
        for c in self.claims:
            if c["status"] == self.status:
                yield c["claim_id"]

print(list(ClaimBatch(CLAIMS, "Denied")), list(ClaimBatch(CLAIMS, "Paid"))[:2])
```

Output:

```text
['C-5003', 'C-5008'] ['C-5001', 'C-5002']
```

### DUNDER-I06 · __add__ and __radd__

Implement `__add__` and `__radd__` on `Charge` so `sum([Charge(...), ...])` works (sum starts with 0). Total all encounter
charges (skip None).

```python
from amerimed import ENCOUNTERS

class Charge:
    def __init__(self, amount):
        self.amount = amount

    def __add__(self, other):
        other_amount = other.amount if isinstance(other, Charge) else other
        return Charge(self.amount + other_amount)

    __radd__ = __add__

    def __repr__(self):
        return f"Charge({self.amount:.2f})"

print(sum(Charge(e["charge"]) for e in ENCOUNTERS if e["charge"] is not None))
```

Output:

```text
Charge(19490.50)
```

### DUNDER-I07 · __bool__

Implement `__bool__` on `WaitingRoom` (True when not empty) and use it in `if room:` / `while room:` to process patients.

```python
class WaitingRoom:
    def __init__(self, patients):
        self.patients = list(patients)

    def __bool__(self):
        return bool(self.patients)

    def next_patient(self):
        return self.patients.pop(0)

room = WaitingRoom([101, 102])
while room:
    print("seeing", room.next_patient())
print("empty:", not room)
```

Output:

```text
seeing 101
seeing 102
empty: True
```

### DUNDER-I08 · __call__

Implement `__call__` on a `CopayCalculator(rate, cap)` so its instances can be used like functions: `medicare(5400)`.

```python
class CopayCalculator:
    def __init__(self, rate, cap):
        self.rate, self.cap = rate, cap

    def __call__(self, charge):
        return round(min(charge * self.rate, self.cap), 2)

medicare = CopayCalculator(0.2, 500)
print(medicare(180), medicare(5400), callable(medicare))
```

Output:

```text
36.0 500 True
```

### DUNDER-I09 · __contains__

Implement `__contains__` on a `Formulary` class that checks drug names case-insensitively, so `"warfarin" in formulary`
is True.

```python
from amerimed import PRESCRIPTIONS

class Formulary:
    def __init__(self, drugs):
        self._drugs = {d.casefold() for d in drugs}

    def __contains__(self, drug):
        return drug.casefold() in self._drugs

f = Formulary(r["drug"] for r in PRESCRIPTIONS)
print("warfarin" in f, "ASPIRIN" in f)
```

Output:

```text
True False
```

### DUNDER-I10 · __dict__

Use `__dict__` to write a generic `to_dict(obj)` and `from_dict(cls, data)` for simple classes; round-trip a `Patient`
object.

```python
class Patient:
    def __init__(self, pid=None, name=None, state=None):
        self.pid, self.name, self.state = pid, name, state

def to_dict(obj):
    return dict(obj.__dict__)

def from_dict(cls, data):
    obj = cls.__new__(cls)
    obj.__dict__.update(data)
    return obj

p = Patient(101, "Maria Lopez", "TX")
d = to_dict(p)
q = from_dict(Patient, d)
print(d, q.name, type(q).__name__)
```

Output:

```text
{'pid': 101, 'name': 'Maria Lopez', 'state': 'TX'} Maria Lopez Patient
```

### DUNDER-I11 · __class__

Use `type(self)(...)` / `self.__class__(...)` in a method so subclasses return instances of their own type: `Charge.scale(k)`
should return a `CopayCharge` when called on a `CopayCharge`.

```python
class Charge:
    def __init__(self, amount):
        self.amount = amount

    def scale(self, k):
        return self.__class__(self.amount * k)

class CopayCharge(Charge):
    pass

print(type(Charge(100).scale(0.2)).__name__, type(CopayCharge(100).scale(0.2)).__name__)
```

Output:

```text
Charge CopayCharge
```

### DUNDER-I12 · __bases__ and __mro__

Print `__mro__` for a class hierarchy `Person -> Staff -> Nurse` and `Nurse.__bases__`; use `issubclass` to check
relationships.

```python
class Person:
    pass

class Staff(Person):
    pass

class Nurse(Staff):
    pass

print([c.__name__ for c in Nurse.__mro__], [c.__name__ for c in Nurse.__bases__])
print(issubclass(Nurse, Person), issubclass(Person, Nurse))
```

Output:

```text
['Nurse', 'Staff', 'Person', 'object'] ['Staff']
True False
```

### DUNDER-I13 · __format__

Implement `__format__` on `Vital` so `f"{v:bp}"` shows `128/82`, `f"{v:full}"` shows `BP 128/82 HR 72`, and the default
shows the BP. Format all VITALS rows.

```python
from amerimed import VITALS

class Vital:
    def __init__(self, s, d, hr):
        self.s, self.d, self.hr = s, d, hr

    def __format__(self, spec):
        if spec == "full":
            return f"BP {self.s}/{self.d} HR {self.hr if self.hr is not None else 'n/a'}"
        return f"{self.s}/{self.d}"

for v in VITALS[:4]:
    vit = Vital(v["systolic"], v["diastolic"], v["heart_rate"])
    print(f"{vit:bp} | {vit:full} | {vit}")
```

Output:

```text
128/82 | BP 128/82 HR 72 | 128/82
152/95 | BP 152/95 HR 88 | 152/95
118/76 | BP 118/76 HR 104 | 118/76
135/85 | BP 135/85 HR 70 | 135/85
```

### DUNDER-I14 · __del__

Explain why `__del__` is unreliable for clean-up: show it does not run while another reference exists, and use
`weakref.finalize` as a safer alternative.

```python
import gc
import weakref

class Session:
    def __init__(self, user):
        self.user = user

    def __del__(self):
        print(f"__del__ {self.user}")

s = Session("nurse01")
alias = s
del s
print("still alive via alias")
del alias
gc.collect()

class Session2:
    pass

s2 = Session2()
weakref.finalize(s2, print, "finalize: session closed")
del s2
gc.collect()
```

Output:

```text
still alive via alias
__del__ nurse01
finalize: session closed
```

### DUNDER-I15 · __len__ and __iter__

Write `class Census` built from ENCOUNTERS that supports `len()` (distinct patients), iteration (patient ids sorted) and
`reversed()` via `__reversed__`.

```python
from amerimed import ENCOUNTERS

class Census:
    def __init__(self, encounters):
        self._ids = sorted({e["patient_id"] for e in encounters})

    def __len__(self):
        return len(self._ids)

    def __iter__(self):
        return iter(self._ids)

    def __reversed__(self):
        return reversed(self._ids)

c = Census(ENCOUNTERS)
print(len(c), list(c), list(reversed(c)))
```

Output:

```text
7 [101, 102, 103, 104, 105, 106, 107] [107, 106, 105, 104, 103, 102, 101]
```

## Advanced

### DUNDER-A01 · Container protocol

Implement a `PatientRegistry` that behaves like a read-only mapping by subclassing `collections.abc.Mapping` and implementing
only `__getitem__`, `__iter__` and `__len__`. Show you get `keys()`, `items()`, `get()`, `in` and `==` for free.

```python
from collections.abc import Mapping
from amerimed import PATIENTS

class PatientRegistry(Mapping):
    def __init__(self, rows):
        self._data = {r["patient_id"]: r["name"] for r in rows}

    def __getitem__(self, key):
        return self._data[key]

    def __iter__(self):
        return iter(self._data)

    def __len__(self):
        return len(self._data)

reg = PatientRegistry(PATIENTS)
print(list(reg.keys())[:3], reg.get(999, "unknown"), 103 in reg, reg == {r["patient_id"]: r["name"] for r in PATIENTS})
```

Output:

```text
[101, 102, 103] unknown True True
```

### DUNDER-A02 · Arithmetic protocol

Implement a full numeric protocol for `Dose(mg)`: `__add__`, `__sub__`, `__mul__`, `__rmul__`, `__truediv__` (Dose/Dose ->
float, Dose/number -> Dose), `__neg__`, `__abs__`, `__eq__`, `__lt__`, `__bool__` and return `NotImplemented` for unsupported
types. Show `Dose(5) + "x"` raises TypeError.

```python
from functools import total_ordering

@total_ordering
class Dose:
    def __init__(self, mg):
        self.mg = mg

    def __add__(self, o):
        return Dose(self.mg + o.mg) if isinstance(o, Dose) else NotImplemented

    def __sub__(self, o):
        return Dose(self.mg - o.mg) if isinstance(o, Dose) else NotImplemented

    def __mul__(self, k):
        return Dose(self.mg * k) if isinstance(k, (int, float)) else NotImplemented

    __rmul__ = __mul__

    def __truediv__(self, o):
        if isinstance(o, Dose):
            return self.mg / o.mg
        if isinstance(o, (int, float)):
            return Dose(self.mg / o)
        return NotImplemented

    def __neg__(self):
        return Dose(-self.mg)

    def __abs__(self):
        return Dose(abs(self.mg))

    def __eq__(self, o):
        return isinstance(o, Dose) and self.mg == o.mg

    def __lt__(self, o):
        return self.mg < o.mg if isinstance(o, Dose) else NotImplemented

    def __bool__(self):
        return self.mg != 0

    def __repr__(self):
        return f"Dose({self.mg}mg)"

print(Dose(500) + Dose(250), 2 * Dose(5), Dose(1000) / Dose(250), Dose(1000) / 4, abs(-Dose(5)),
      Dose(5) < Dose(10), bool(Dose(0)))
try:
    Dose(5) + "x"
except TypeError as e:
    print("TypeError:", e)
```

Output:

```text
Dose(750mg) Dose(10mg) 4.0 Dose(250.0mg) Dose(5mg) True False
TypeError: unsupported operand type(s) for +: 'Dose' and 'str'
```

### DUNDER-A03 · Context manager protocol

Implement `__enter__`/`__exit__` on an `AuditSession` that records start/end, counts actions, and on an exception records the
error type and suppresses only `PermissionError` (returning True), letting other errors propagate.

```python
class AuditSession:
    def __init__(self, user):
        self.user, self.actions, self.log = user, 0, []

    def __enter__(self):
        self.log.append(f"start {self.user}")
        return self

    def act(self, what):
        self.actions += 1
        if what == "delete chart":
            raise PermissionError("not allowed")
        if what == "crash":
            raise RuntimeError("bug")

    def __exit__(self, exc_type, exc, tb):
        self.log.append(f"end {self.user} actions={self.actions} error={exc_type.__name__ if exc_type else None}")
        return exc_type is PermissionError

with AuditSession("nurse01") as s:
    s.act("view chart")
    s.act("delete chart")
print(s.log)
try:
    with AuditSession("dev") as s2:
        s2.act("crash")
except RuntimeError as e:
    print("propagated:", e, s2.log[-1])
```

Output:

```text
['start nurse01', 'end nurse01 actions=2 error=PermissionError']
propagated: bug end dev actions=1 error=RuntimeError
```

### DUNDER-A04 · Attribute access

Write a `FhirResource` wrapper around a dict where attribute access falls back to the dict's keys via `__getattr__`
(`res.gender` reads `data["gender"]`), and `__setattr__` blocks changes except through an `update()` method. Show that
missing attributes raise AttributeError.

```python
class FhirResource:
    def __init__(self, data):
        object.__setattr__(self, "_data", dict(data))

    def __getattr__(self, name):  # only called when normal lookup fails
        try:
            return self._data[name]
        except KeyError:
            raise AttributeError(f"{type(self).__name__} has no field {name!r}") from None

    def __setattr__(self, name, value):
        raise AttributeError("resource is read-only; use update()")

    def update(self, **changes):
        self._data.update(changes)

from amerimed import PATIENTS
r = FhirResource(PATIENTS[0])
print(r.name, r.gender)
for action in (lambda: r.blood_type, lambda: setattr(r, "name", "X")):
    try:
        action()
    except AttributeError as e:
        print("AttributeError:", e)
r.update(name="Maria L. Lopez")
print(r.name)
```

Output:

```text
Maria Lopez F
AttributeError: FhirResource has no field 'blood_type'
AttributeError: resource is read-only; use update()
Maria L. Lopez
```

### DUNDER-A05 · Iterator protocol

Write a separate iterator class `PageIterator` (with `__iter__` returning self and `__next__` raising StopIteration) for a
`Paginated` container of encounters, so the container can be iterated multiple times independently. Show two independent
iterations interleaved.

```python
from amerimed import ENCOUNTERS

class PageIterator:
    def __init__(self, items, size):
        self.items, self.size, self.pos = items, size, 0

    def __iter__(self):
        return self

    def __next__(self):
        if self.pos >= len(self.items):
            raise StopIteration
        page = self.items[self.pos:self.pos + self.size]
        self.pos += self.size
        return [e["encounter_id"] for e in page]

class Paginated:
    def __init__(self, items, size):
        self.items, self.size = items, size

    def __iter__(self):
        return PageIterator(self.items, self.size)

pages = Paginated(ENCOUNTERS, 4)
a, b = iter(pages), iter(pages)
print(next(a), next(a), next(b))
print(list(pages))
```

Output:

```text
[1001, 1002, 1003, 1004] [1005, 1006, 1007, 1008] [1001, 1002, 1003, 1004]
[[1001, 1002, 1003, 1004], [1005, 1006, 1007, 1008], [1009, 1010]]
```

### DUNDER-A06 · __new__

Use `__new__` to implement an interning cache for `Icd10Code(code)`: creating the same code twice returns the same object.
Show `Icd10Code("I10") is Icd10Code("I10")` and that unknown codes raise ValueError before `__init__` runs.

```python
from amerimed import ICD10_CODES

class Icd10Code:
    _cache = {}

    def __new__(cls, code):
        if code not in ICD10_CODES:
            raise ValueError(f"unknown ICD-10 code {code}")
        if code not in cls._cache:
            obj = super().__new__(cls)
            obj.code, obj.description = code, ICD10_CODES[code]
            cls._cache[code] = obj
        return cls._cache[code]

    def __repr__(self):
        return f"{self.code} ({self.description})"

print(Icd10Code("I10") is Icd10Code("I10"), Icd10Code("E11.9"), len(Icd10Code._cache))
try:
    Icd10Code("ZZZ")
except ValueError as e:
    print(e)
```

Output:

```text
True E11.9 (Type 2 diabetes) 2
unknown ICD-10 code ZZZ
```

### DUNDER-A07 · __sizeof__

Implement `__sizeof__` on a `ChartArchive` class that holds a list of note strings so `sys.getsizeof(archive)` includes the
size of the list and every note. Compare with the default size.

```python
import sys

class Plain:
    def __init__(self, notes):
        self.notes = notes

class ChartArchive(Plain):
    def __sizeof__(self):
        return object.__sizeof__(self) + sys.getsizeof(self.notes) + sum(sys.getsizeof(n) for n in self.notes)

notes = [f"note {i}: patient stable, vitals within range" for i in range(100)]
print(sys.getsizeof(Plain(notes)) < sys.getsizeof(ChartArchive(notes)))
```

Output:

```text
True
```

### DUNDER-A08 · Hashing rules

Show the hash/eq contract: (a) a class that defines `__eq__` gets `__hash__ = None` automatically; (b) a mutable object used
as a dict key whose hash changes after insertion can no longer be found. Demonstrate both and explain the fix.

```python
class OnlyEq:
    def __eq__(self, other):
        return True

print("OnlyEq.__hash__ is None:", OnlyEq.__hash__ is None)

class BadKey:
    def __init__(self, pid):
        self.pid = pid

    def __eq__(self, other):
        return self.pid == other.pid

    def __hash__(self):
        return hash(self.pid)

k = BadKey(101)
d = {k: "Maria"}
k.pid = 999  # hash changed after insertion
print(k in d, BadKey(101) in d)  # both False: entry is "lost"
```

Output:

```text
OnlyEq.__hash__ is None: True
False False
```

### DUNDER-A09 · Rich comparison

Implement `__eq__`/`__lt__` that compare `Priority` objects AND plain ints (ESI levels), returning `NotImplemented` for other
types so Python can try the reflected operation. Show `Priority(2) < 3`, `1 < Priority(2)` and sorting a mixed list.

```python
from functools import total_ordering

@total_ordering
class Priority:
    def __init__(self, esi):
        self.esi = esi

    def _value(self, other):
        if isinstance(other, Priority):
            return other.esi
        if isinstance(other, int):
            return other
        return NotImplemented

    def __eq__(self, other):
        v = self._value(other)
        return NotImplemented if v is NotImplemented else self.esi == v

    def __lt__(self, other):
        v = self._value(other)
        return NotImplemented if v is NotImplemented else self.esi < v

    def __repr__(self):
        return f"P{self.esi}"

print(Priority(2) < 3, 1 < Priority(2), sorted([Priority(3), 1, Priority(2), 4]))
```

Output:

```text
True True [1, P2, P3, 4]
```

### DUNDER-A10 · __getitem__ on a class

Implement `__class_getitem__` so `TypedList[int]` returns a subclass that validates item types on `append`. Use it for a list
of patient ids, then try appending a string.

```python
class TypedList(list):
    item_type = object

    def __class_getitem__(cls, item_type):
        return type(f"TypedList[{item_type.__name__}]", (cls,), {"item_type": item_type})

    def append(self, item):
        if not isinstance(item, self.item_type):
            raise TypeError(f"expected {self.item_type.__name__}, got {type(item).__name__}")
        super().append(item)

ids = TypedList[int]()
ids.append(101)
try:
    ids.append("102")
except TypeError as e:
    print("TypeError:", e)
print(type(ids).__name__, ids)
```

Output:

```text
TypeError: expected int, got str
TypedList[int] [101]
```

### DUNDER-A11 · __repr__ design

Write a mixin `ReprMixin` whose `__repr__` lists the object's `__dict__` items (excluding private `_` keys) as
`ClassName(field=value, ...)`, so `eval(repr(obj))` recreates the object for simple classes. Use it on `Patient` and verify.

```python
class ReprMixin:
    def __repr__(self):
        fields = ", ".join(f"{k}={v!r}" for k, v in vars(self).items() if not k.startswith("_"))
        return f"{type(self).__name__}({fields})"

class Patient(ReprMixin):
    def __init__(self, pid, name, state):
        self.pid, self.name, self.state = pid, name, state
        self._cache = {}

    def __eq__(self, other):
        return vars(self) == vars(other)

p = Patient(101, "Maria Lopez", "TX")
text = repr(p)
print(text, eval(text, {"Patient": Patient}) == p)
```

Output:

```text
Patient(pid=101, name='Maria Lopez', state='TX') True
```

### DUNDER-A12 · __init_subclass__ and __set_name__

Use `__set_name__` in a `Field` descriptor so it knows its own attribute name, and `__init_subclass__` on a `Record` base to
collect all `Field`s into `cls._fields`. Build a `ClaimRecord` with three fields and a generic `__init__` that sets them in
order.

```python
class Field:
    def __init__(self, kind):
        self.kind = kind

    def __set_name__(self, owner, name):
        self.name = name

    def __get__(self, obj, objtype=None):
        return self if obj is None else obj.__dict__[self.name]

    def __set__(self, obj, value):
        if not isinstance(value, self.kind):
            raise TypeError(f"{self.name} must be {self.kind.__name__}")
        obj.__dict__[self.name] = value

class Record:
    def __init_subclass__(cls):
        cls._fields = [n for n, v in vars(cls).items() if isinstance(v, Field)]

    def __init__(self, *values):
        for name, value in zip(self._fields, values, strict=True):
            setattr(self, name, value)

    def __repr__(self):
        return f"{type(self).__name__}({', '.join(f'{f}={getattr(self, f)!r}' for f in self._fields)})"

class ClaimRecord(Record):
    claim_id = Field(str)
    billed = Field(float)
    status = Field(str)

print(ClaimRecord._fields, ClaimRecord("C-5001", 180.0, "Paid"))
try:
    ClaimRecord("C-5002", "lots", "Paid")
except TypeError as e:
    print("TypeError:", e)
```

Output:

```text
['claim_id', 'billed', 'status'] ClaimRecord(claim_id='C-5001', billed=180.0, status='Paid')
TypeError: billed must be float
```

### DUNDER-A13 · Operator overloading design

Build a `DateRange(start, end)` value class with `__contains__` (date in range), `__len__` (days), `__and__` (overlap ->
DateRange or None), `__iter__` (each day), `__eq__`, `__hash__` and `__repr__`. Find which encounters fall in the overlap of
two ranges.

```python
from datetime import date, timedelta
from amerimed import ENCOUNTERS

class DateRange:
    def __init__(self, start, end):
        self.start, self.end = date.fromisoformat(str(start)), date.fromisoformat(str(end))

    def __contains__(self, d):
        return self.start <= date.fromisoformat(str(d)) <= self.end

    def __len__(self):
        return (self.end - self.start).days + 1

    def __and__(self, other):
        s, e = max(self.start, other.start), min(self.end, other.end)
        return DateRange(s, e) if s <= e else None

    def __iter__(self):
        for i in range(len(self)):
            yield self.start + timedelta(days=i)

    def __eq__(self, other):
        return (self.start, self.end) == (other.start, other.end)

    def __hash__(self):
        return hash((self.start, self.end))

    def __repr__(self):
        return f"DateRange({self.start}, {self.end})"

q1, shift = DateRange("2024-01-01", "2024-02-15"), DateRange("2024-02-01", "2024-03-31")
overlap = q1 & shift
print(overlap, len(overlap), [e["encounter_id"] for e in ENCOUNTERS if e["date"] in overlap])
print(list(DateRange("2024-03-01", "2024-03-03")))
```

Output:

```text
DateRange(2024-02-01, 2024-02-15) 15 [1004, 1005]
[datetime.date(2024, 3, 1), datetime.date(2024, 3, 2), datetime.date(2024, 3, 3)]
```

### DUNDER-A14 · __copy__ and __deepcopy__

Implement `__copy__` and `__deepcopy__` on a `CarePlan` (patient id, list of tasks, and a shared reference to a `Provider`
object that must NOT be duplicated even in a deep copy). Show which parts are shared after each kind of copy.

```python
import copy

class Provider:
    def __init__(self, name):
        self.name = name

class CarePlan:
    def __init__(self, pid, tasks, provider):
        self.pid, self.tasks, self.provider = pid, tasks, provider

    def __copy__(self):
        return CarePlan(self.pid, self.tasks, self.provider)

    def __deepcopy__(self, memo):
        return CarePlan(self.pid, copy.deepcopy(self.tasks, memo), self.provider)  # provider stays shared

plan = CarePlan(101, ["check BP"], Provider("Dr. Priya Nair"))
shallow, deep = copy.copy(plan), copy.deepcopy(plan)
print("shallow shares tasks:", shallow.tasks is plan.tasks, "| deep shares tasks:", deep.tasks is plan.tasks)
print("deep shares provider:", deep.provider is plan.provider)
```

Output:

```text
shallow shares tasks: True | deep shares tasks: False
deep shares provider: True
```

### DUNDER-A15 · Introspection

Write `describe_class(cls)` that prints the class name, docstring, bases, MRO, public methods (with signatures) and class
attributes, using `__name__`, `__doc__`, `__bases__`, `__mro__`, `__dict__` and `inspect.signature`. Run it on a small `Nurse`
class hierarchy.

```python
import inspect

class Staff:
    """Any AmeriMed employee."""
    org = "AmeriMed"

    def badge(self):
        return "staff"

class Nurse(Staff):
    """A registered nurse."""
    max_patients = 5

    def __init__(self, name, ward):
        self.name, self.ward = name, ward

    def assign(self, pid, *, shift="Day"):
        return pid

def describe_class(cls):
    print(cls.__name__, "-", cls.__doc__)
    print("bases:", [b.__name__ for b in cls.__bases__], "| mro:", [c.__name__ for c in cls.__mro__])
    for name, value in cls.__dict__.items():
        if name.startswith("_"):
            continue
        if callable(value):
            print(f"  method {name}{inspect.signature(value)}")
        else:
            print(f"  attr {name} = {value!r}")

describe_class(Nurse)
```

Output:

```text
Nurse - A registered nurse.
bases: ['Staff'] | mro: ['Nurse', 'Staff', 'object']
  attr max_patients = 5
  method assign(self, pid, *, shift='Day')
```

## Expert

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

```python
import functools
from decimal import Decimal, ROUND_HALF_UP
from amerimed import CLAIMS

@functools.total_ordering
class Money:
    __slots__ = ("cents", "currency")

    def __init__(self, amount, currency="USD", *, cents=None):
        c = cents if cents is not None else int(Decimal(str(amount)).scaleb(2).quantize(0, ROUND_HALF_UP))
        object.__setattr__(self, "cents", c)
        object.__setattr__(self, "currency", currency)

    def __setattr__(self, name, value):
        raise AttributeError("Money is immutable")

    def _same(self, other):
        if not isinstance(other, Money):
            return False
        if other.currency != self.currency:
            raise TypeError(f"cannot mix {self.currency} and {other.currency}")
        return True

    def __add__(self, other):
        if not self._same(other):
            return NotImplemented
        return Money(0, self.currency, cents=self.cents + other.cents)

    def __radd__(self, other):
        if other == 0:  # sum() starts with 0
            return self
        return NotImplemented

    def __sub__(self, other):
        if not self._same(other):
            return NotImplemented
        return Money(0, self.currency, cents=self.cents - other.cents)

    def __mul__(self, factor):
        if not isinstance(factor, (int, float)) or isinstance(factor, bool):
            return NotImplemented
        cents = (Decimal(self.cents) * Decimal(str(factor))).quantize(0, ROUND_HALF_UP)
        return Money(0, self.currency, cents=int(cents))

    __rmul__ = __mul__

    def __eq__(self, other):
        if not isinstance(other, Money):
            return NotImplemented
        return (self.cents, self.currency) == (other.cents, other.currency)

    def __lt__(self, other):
        if not self._same(other):
            return NotImplemented
        return self.cents < other.cents

    def __hash__(self):
        return hash((self.cents, self.currency))

    def __bool__(self):
        return self.cents != 0

    def __str__(self):
        sign = "-" if self.cents < 0 else ""
        return f"{sign}${abs(self.cents) / 100:,.2f}"

    def __repr__(self):
        return f"Money({self.cents / 100!r}, {self.currency!r})"

total = sum(Money(c["billed"]) for c in CLAIMS)
assert str(total) == "$19,280.50" and total == Money(19280.5)
assert str(Money(1250.50) * 0.85) == "$1,062.93"
assert Money(5) - Money(7.5) == Money(-2.5) and str(Money(-2.5)) == "-$2.50"
assert len({Money(1), Money(1.00), Money(2)}) == 2 and not Money(0) and Money(1) < Money(2)
for bad in (lambda: Money(1) + Money(1, "EUR"), lambda: Money(1) + 5):
    try:
        bad()
        raise AssertionError
    except TypeError as e:
        print("TypeError:", e)
print(total, repr(total), Money(1250.50) * 0.85)
```

Output:

```text
TypeError: cannot mix USD and EUR
TypeError: unsupported operand type(s) for +: 'Money' and 'int'
$19,280.50 Money(19280.5, 'USD') $1,062.93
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

```python
from amerimed import ENCOUNTERS

class Table:
    def __init__(self, rows):
        self._rows = [dict(r) for r in rows]  # copy: never change the caller's data

    def __len__(self):
        return len(self._rows)

    def __iter__(self):
        return iter(self._rows)

    def __getitem__(self, key):
        if isinstance(key, int):
            return self._rows[key]
        if isinstance(key, slice):
            return Table(self._rows[key])
        if isinstance(key, str):
            return [r.get(key) for r in self._rows]
        if isinstance(key, list) and key and all(isinstance(k, bool) for k in key):
            if len(key) != len(self):
                raise ValueError("mask length does not match")
            return Table(r for r, keep in zip(self._rows, key) if keep)
        if isinstance(key, list) and all(isinstance(k, str) for k in key):
            return Table({k: r.get(k) for k in key} for r in self._rows)
        raise TypeError(f"unsupported key {key!r}")

    def __setitem__(self, column, values):
        if not isinstance(column, str):
            raise TypeError("column name must be a string")
        values = list(values)
        if len(values) != len(self):
            raise ValueError(f"expected {len(self)} values, got {len(values)}")
        for r, v in zip(self._rows, values):
            r[column] = v

    def __repr__(self):
        return f"Table({len(self)} rows)"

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
        bad()
        raise AssertionError
    except (ValueError, TypeError) as e:
        print(type(e).__name__, e)
print(t, t[t["open"]], slim[0])
```

Output:

```text
ValueError expected 10 values, got 1
TypeError unsupported key 1.5
Table(10 rows) Table(3 rows) {'encounter_id': 1001, 'charge': 180.0}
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

```python
import gc

class AuditSession:
    def __init__(self, user, log):
        self.user, self.log, self.closed = user, log, False

    def __enter__(self):
        self.log.append(f"open {self.user}")
        return self

    def record(self, action):
        self.log.append(f"{self.user}: {action}")

    def __exit__(self, exc_type, exc, tb):
        self.closed = True
        if exc_type is None:
            self.log.append(f"close {self.user} ok")
            return False
        self.log.append(f"close {self.user} error {exc_type.__name__}")
        return issubclass(exc_type, PermissionError)  # True suppresses the exception

    def __del__(self):
        if not self.closed:  # runs at an unpredictable time (or never): not a cleanup strategy
            self.log.append(f"gc {self.user}")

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
leaked = []
AuditSession("nurse4", leaked)  # never entered or closed
gc.collect()
print(log)
print("never closed:", leaked)
```

Output:

```text
['open nurse1', 'nurse1: view 101', 'close nurse1 ok', 'open nurse2', 'close nurse2 error PermissionError', 'open nurse3', 'close nurse3 error KeyError']
never closed: ['gc nurse4']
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

```python
from amerimed import VITALS

class Reading:
    def __init__(self, kind, value, unit):
        self.kind, self.value, self.unit = kind, value, unit

    def __repr__(self):
        return f"Reading({self.kind!r}, {self.value!r}, {self.unit!r})"

    def __str__(self):
        v = "/".join(map(str, self.value)) if isinstance(self.value, tuple) else self.value
        return f"{self.kind} {v} {self.unit}"

    def __format__(self, spec):
        if spec == "":
            return str(self)
        if spec == "c":
            if self.unit == "°F":
                return f"{self.kind} {(self.value - 32) * 5 / 9:.1f} °C"
            return str(self)
        raise ValueError(f"unknown format spec {spec!r} for Reading")

    def __eq__(self, other):
        if not isinstance(other, Reading):
            return NotImplemented
        return (self.kind, self.value, self.unit) == (other.kind, other.value, other.unit)

bp, t = Reading("BP", (128, 82), "mmHg"), Reading("Temp", 98.6, "°F")
assert str(bp) == "BP 128/82 mmHg" and str(t) == "Temp 98.6 °F"
assert eval(repr(bp)) == bp and eval(repr(t)) == t
assert f"{t:c}" == "Temp 37.0 °C" and f"{t}" == str(t) and f"{bp:c}" == str(bp)
try:
    format(t, "k")
    raise AssertionError
except ValueError as e:
    print("ValueError:", e)
for v in VITALS:
    if v["patient_id"] == 101:
        r1 = Reading("BP", (v["systolic"], v["diastolic"]), "mmHg")
        r2 = Reading("Temp", v["temp_f"], "°F")
        print(f"{v['date']}  {r1!s:<16} {r2:c}")
```

Output:

```text
ValueError: unknown format spec 'k' for Reading
2024-01-05  BP 128/82 mmHg   Temp 37.0 °C
2024-02-02  BP 135/85 mmHg   Temp 36.9 °C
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

```python
class Claim:
    """An insurance claim.

    Longer description that should not be returned."""
    STATUS = "Submitted"

    def __init__(self, claim_id, billed):
        self.claim_id, self.billed = claim_id, billed

    def total(self):
        return self.billed

class DeniedClaim(Claim):
    """A claim the payer refused."""
    STATUS = "Denied"

    def appeal(self):
        return f"appeal {self.claim_id}"

    @property
    def days_open(self):
        return 30

    def _internal(self):
        pass

def describe_class(cls):
    own = cls.__dict__
    return {
        "name": cls.__name__,
        "doc": (cls.__doc__ or "").strip().splitlines()[0] if cls.__doc__ else "",
        "mro": [c.__name__ for c in cls.__mro__],
        "bases": [b.__name__ for b in cls.__bases__],
        "methods": sorted(n for n, v in own.items() if callable(v) and not n.startswith("_")),
        "attributes": {n: v for n, v in own.items()
                       if not n.startswith("_") and not callable(v) and not isinstance(v, property)},
        "properties": sorted(n for n, v in own.items() if isinstance(v, property)),
    }

def instance_state(obj):
    state = dict(getattr(obj, "__dict__", {}))
    for name in getattr(type(obj), "__slots__", ()):
        if hasattr(obj, name):
            state[name] = getattr(obj, name)
    return state

d = describe_class(DeniedClaim)
print(d)
assert d["name"] == "DeniedClaim" and d["doc"] == "A claim the payer refused."
assert d["mro"] == ["DeniedClaim", "Claim", "object"] and d["bases"] == ["Claim"]
assert d["methods"] == ["appeal"] and d["attributes"] == {"STATUS": "Denied"} and d["properties"] == ["days_open"]
assert describe_class(Claim)["methods"] == ["total"]
assert describe_class(Claim)["doc"] == "An insurance claim."
assert instance_state(DeniedClaim("C-5003", 1250.5)) == {"claim_id": "C-5003", "billed": 1250.5}
```

Output:

```text
{'name': 'DeniedClaim', 'doc': 'A claim the payer refused.', 'mro': ['DeniedClaim', 'Claim', 'object'], 'bases': ['Claim'], 'methods': ['appeal'], 'attributes': {'STATUS': 'Denied'}, 'properties': ['days_open']}
```
