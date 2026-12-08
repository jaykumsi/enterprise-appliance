# 01 · Python Variables — instructor solutions

[Instructor index](README.md) · [Student questions](../questions/01_variables.md) · Source: [01_variables.py](01_variables.py)

Reference answers only: any answer that produces the same result is acceptable. Output shown is from an actual run against `amerimed.py`.

## Beginner

### VAR-B01 · Simple creation

Create variables `patient_name = "Maria Lopez"`, `age = 40`, `weight_kg = 68.5` and `is_admitted = False`.
Print each variable on its own line.

```python
patient_name = "Maria Lopez"
age = 40
weight_kg = 68.5
is_admitted = False
print(patient_name)
print(age)
print(weight_kg)
print(is_admitted)
```

Output:

```text
Maria Lopez
40
68.5
False
```

### VAR-B02 · Simple creation

Create `hospital = "AmeriMed Healthcare"` and `beds = 250`. Print one line: `AmeriMed Healthcare has 250 beds`.

```python
hospital = "AmeriMed Healthcare"
beds = 250
print(hospital, "has", beds, "beds")
```

Output:

```text
AmeriMed Healthcare has 250 beds
```

### VAR-B03 · Simple creation

Create `room_number = 204` and print the value and its type using `type()`.

```python
room_number = 204
print(room_number, type(room_number))
```

Output:

```text
204 <class 'int'>
```

### VAR-B04 · Reassign and delete

Create `status = "Waiting"`. Reassign it to `"In Triage"`, then to `"Discharged"`, printing it after every assignment.

```python
status = "Waiting"
print(status)
status = "In Triage"
print(status)
status = "Discharged"
print(status)
```

Output:

```text
Waiting
In Triage
Discharged
```

### VAR-B05 · Reassign and delete

Create `heart_rate = 72`, then reassign it to the string `"72 bpm"`. Print the type before and after to show that
Python variables can change type.

```python
heart_rate = 72
print(type(heart_rate))
heart_rate = "72 bpm"
print(type(heart_rate))
```

Output:

```text
<class 'int'>
<class 'str'>
```

### VAR-B06 · Reassign and delete

Create `temp_note = "recheck at 6pm"`, print it, delete it with `del`, then show (using `try/except NameError`) that it no
longer exists.

```python
temp_note = "recheck at 6pm"
print(temp_note)
del temp_note
try:
    print(temp_note)  # noqa: F821
except NameError as e:
    print("Deleted:", e)
```

Output:

```text
recheck at 6pm
Deleted: cannot access local variable 'temp_note' where it is not associated with a value
```

### VAR-B07 · Syntax variations

Assign three ward names in one line: `ward_a, ward_b, ward_c = "ICU", "ER", "Pediatrics"`. Print all three.

```python
ward_a, ward_b, ward_c = "ICU", "ER", "Pediatrics"
print(ward_a, ward_b, ward_c)
```

Output:

```text
ICU ER Pediatrics
```

### VAR-B08 · Syntax variations

Set the same starting value 0 for `admissions`, `discharges` and `transfers` in a single statement. Print them.

```python
admissions = discharges = transfers = 0
print(admissions, discharges, transfers)
```

Output:

```text
0 0 0
```

### VAR-B09 · Syntax variations

Which of these names are valid Python variables? `patient1`, `1patient`, `_patient`, `patient-id`, `patientId`, `class`.
Write a program that checks each with `str.isidentifier()` and `keyword.iskeyword()` and prints valid/invalid.

```python
import keyword
for name in ["patient1", "1patient", "_patient", "patient-id", "patientId", "class"]:
    ok = name.isidentifier() and not keyword.iskeyword(name)
    print(f"{name:12} {'valid' if ok else 'invalid'}")
```

Output:

```text
patient1     valid
1patient     invalid
_patient     valid
patient-id   invalid
patientId    valid
class        invalid
```

### VAR-B10 · Syntax variations

Create a constant `MAX_VISITORS = 2` (constants use UPPER_CASE by convention) and a variable `visitors = 1`.
Print `True` if another visitor is allowed.

```python
MAX_VISITORS = 2
visitors = 1
print(visitors < MAX_VISITORS)
```

Output:

```text
True
```

### VAR-B11 · Simple creation

Python is case-sensitive. Create `patient = "Maria"` and `Patient = "James"` and print both to show they are different variables.

```python
patient = "Maria"
Patient = "James"
print(patient, Patient)
```

Output:

```text
Maria James
```

### VAR-B12 · Reassign and delete

Create `bed_count = 10`. Two patients are admitted: decrease it using `-=`. One is discharged: increase it using `+=`. Print the final value.

```python
bed_count = 10
bed_count -= 2
bed_count += 1
print(bed_count)
```

Output:

```text
9
```

### VAR-B13 · Syntax variations

Swap the values of `morning_nurse = "Ana"` and `night_nurse = "Ben"` in one line without a temporary variable.

```python
morning_nurse, night_nurse = "Ana", "Ben"
morning_nurse, night_nurse = night_nurse, morning_nurse
print(morning_nurse, night_nurse)
```

Output:

```text
Ben Ana
```

### VAR-B14 · Simple creation

Create `copay = None` for a patient whose copay is not known yet. Print the value and check it with `is None`.

```python
copay = None
print(copay, copay is None)
```

Output:

```text
None True
```

### VAR-B15 · Simple creation

Using `from amerimed import *`, store the first patient's name and insurance from `PATIENTS[0]` in variables
`first_name_full` and `plan`, then print them.

```python
from amerimed import PATIENTS
first_name_full = PATIENTS[0]["name"]
plan = PATIENTS[0]["insurance"]
print(first_name_full, plan)
```

Output:

```text
Maria Lopez Medicare
```

## Intermediate

### VAR-I01 · Reassign and delete

Show that two names can refer to the same object: `a = [120, 80]`, `b = a`, append 72 to `b`, then print `a`, and print
`id(a) == id(b)`. Then reassign `b = [120, 80]` and print the id comparison again.

```python
a = [120, 80]
b = a
b.append(72)
print(a, id(a) == id(b))
b = [120, 80]
print(id(a) == id(b))
```

Output:

```text
[120, 80, 72] True
False
```

### VAR-I02 · Syntax variations

Unpack the vitals string `"128/82"` into `systolic` and `diastolic` integer variables in one line using `split` and `map`.

```python
systolic, diastolic = map(int, "128/82".split("/"))
print(systolic, diastolic, type(systolic))
```

Output:

```text
128 82 <class 'int'>
```

### VAR-I03 · Syntax variations

Use starred assignment to split `readings = [98.6, 99.1, 101.3, 98.4, 98.9]` into `first`, `last` and `middle` (a list of the rest).

```python
readings = [98.6, 99.1, 101.3, 98.4, 98.9]
first, *middle, last = readings
print(first, middle, last)
```

Output:

```text
98.6 [99.1, 101.3, 98.4] 98.9
```

### VAR-I04 · Simple creation

Large numbers are easier to read with underscores. Create `annual_budget = 12_500_000` and print it, and print it
formatted with commas.

```python
annual_budget = 12_500_000
print(annual_budget)
print(f"{annual_budget:,}")
```

Output:

```text
12500000
12,500,000
```

### VAR-I05 · Reassign and delete

Show the difference between rebinding and mutating: write a function `add_allergy(allergies)` that appends `"Penicillin"`
and a function `reset(allergies)` that does `allergies = []`. Call both on the same list and print the list after each.

```python
def add_allergy(allergies):
    allergies.append("Penicillin")

def reset(allergies):
    allergies = []  # rebinds the local name only
    return allergies

allergy_list = ["Latex"]
add_allergy(allergy_list)
print(allergy_list)
reset(allergy_list)
print(allergy_list)
```

Output:

```text
['Latex', 'Penicillin']
['Latex', 'Penicillin']
```

### VAR-I06 · Syntax variations

Using `PATIENTS`, unpack the first three patients' `name` values into `p1, p2, p3` with a single statement.

```python
from amerimed import PATIENTS
p1, p2, p3 = (p["name"] for p in PATIENTS[:3])
print(p1, p2, p3, sep=" | ")
```

Output:

```text
Maria Lopez | James Carter | Aisha Khan
```

### VAR-I07 · Simple creation

Inside a function `front_desk()`, create `total_checkins = 0` and a nested function `check_in()` that increments it using
`nonlocal`. Call `check_in()` three times and print the total. (At module level you would use `global` instead.)

```python
total_checkins = 0

def check_in():
    nonlocal total_checkins
    total_checkins += 1

for _ in range(3):
    check_in()
print(total_checkins)
```

Output:

```text
3
```

### VAR-I08 · Reassign and delete

Create three variables for a discharge form (`patient_id`, `discharge_date`, `notes`). Delete all three in one `del`
statement, then confirm with `locals()` that none of them remain.

```python
patient_id, discharge_date, notes = 101, "2024-01-05", "stable"
del patient_id, discharge_date, notes
print([n for n in ("patient_id", "discharge_date", "notes") if n in locals()])
```

Output:

```text
[]
```

### VAR-I09 · Syntax variations

Small integers and short strings may be cached, so `is` can be misleading. Compare `x = 1000; y = int("1000")` with both `==`
and `is` and explain in a comment why `==` is the right choice for values.

```python
x = 1000
y = int("1000")
print(x == y, x is y)
```

Output:

```text
True False
```

### VAR-I10 · Simple creation

Create variables `name`, `age`, `insurance` from `PATIENTS[1]` with one dictionary unpacking step using
`operator.itemgetter`. Print them.

```python
from operator import itemgetter
from amerimed import PATIENTS
name, dob, insurance = itemgetter("name", "dob", "insurance")(PATIENTS[1])
print(name, dob, insurance)
```

Output:

```text
James Carter 1959-11-02 Aetna
```

### VAR-I11 · Syntax variations

Use nested unpacking to extract values from `record = (101, ("Maria", "Lopez"), [128, 82])` into `pid`, `first`, `last`,
`sys_bp`, `dia_bp` in one statement.

```python
record = (101, ("Maria", "Lopez"), [128, 82])
pid, (first, last), (sys_bp, dia_bp) = record
print(pid, first, last, sys_bp, dia_bp)
```

Output:

```text
101 Maria Lopez 128 82
```

### VAR-I12 · Reassign and delete

Immutable values are replaced, not changed. Show this with `name = "maria"`: print `id(name)`, then do `name = name.title()`
and print the new id and value.

```python
name = "maria"
before = id(name)
name = name.title()
print(name, before == id(name))
```

Output:

```text
Maria False
```

### VAR-I13 · Simple creation

Add type hints to these variables and print `__annotations__`-style info using a small class:
`patient_id: int`, `name: str`, `charge: float | None`. (Hint: define them in a class body and print `Visit.__annotations__`.)

```python
class Visit:
    patient_id: int = 101
    name: str = "Maria Lopez"
    charge: float | None = None
print(Visit.__annotations__)
```

Output:

```text
{'patient_id': <class 'int'>, 'name': <class 'str'>, 'charge': float | None}
```

### VAR-I14 · Syntax variations

Use the walrus operator `:=` to read the length of a patient's name once and reuse it: print `"Long name (N chars)"` only
when the name of each patient in `PATIENTS` is longer than 11 characters.

```python
from amerimed import PATIENTS
for p in PATIENTS:
    if (n := len(p["name"])) > 11:
        print(f"{p['name']}: long name ({n} chars)")
```

Output:

```text
James Carter: long name (12 chars)
David Wilson: long name (12 chars)
Michael Brown: long name (13 chars)
```

### VAR-I15 · Simple creation

Read configuration from environment variables: get `AMERIMED_ENV` with `os.environ.get`, defaulting to `"dev"`, and store it
in `env`. Print the value.

```python
import os
env = os.environ.get("AMERIMED_ENV", "dev")
print(env)
```

Output:

```text
dev
```

## Advanced

### VAR-A01 · Reassign and delete

Demonstrate the aliasing trap with default lists: build `ward = [[]] * 3` and append `"Maria"` to `ward[0]`. Print the result,
explain the problem in a comment, then build it correctly with a list comprehension.

```python
ward = [[]] * 3
ward[0].append("Maria")
print(ward)  # all three slots are the SAME list object
ward = [[] for _ in range(3)]
ward[0].append("Maria")
print(ward)
```

Output:

```text
[['Maria'], ['Maria'], ['Maria']]
[['Maria'], [], []]
```

### VAR-A02 · Reassign and delete

Use `copy.copy` and `copy.deepcopy` on `chart = {"id": 101, "allergies": ["Latex"]}`. Append to the allergies of each copy
and print the original after each step to show the difference.

```python
import copy
chart = {"id": 101, "allergies": ["Latex"]}
shallow = copy.copy(chart)
shallow["allergies"].append("Penicillin")
print(chart)
deep = copy.deepcopy(chart)
deep["allergies"].append("Sulfa")
print(chart)
```

Output:

```text
{'id': 101, 'allergies': ['Latex', 'Penicillin']}
{'id': 101, 'allergies': ['Latex', 'Penicillin']}
```

### VAR-A03 · Simple creation

Explain the LEGB lookup rule with code: write `outer()` that sets `level = "enclosing"` and contains `inner()` (sets its own
`level = "local"`) and `reads_enclosing()` (no assignment). Return what each sees, and show that `len` is found in the
built-in scope because no other scope defines it.

```python
import builtins

def outer():
    level = "enclosing"

    def inner():
        level = "local"
        return level

    def reads_enclosing():
        return level

    return inner(), reads_enclosing()

print(outer())
print("len comes from builtins:", len is builtins.len)
```

Output:

```text
('local', 'enclosing')
len comes from builtins: True
```

### VAR-A04 · Syntax variations

Write `safe_name(text)` that converts any column header like `"Patient ID"`, `"2nd Opinion?"` or `"class"` into a valid,
non-keyword snake_case Python variable name (prefix `_` when it starts with a digit, add `_` suffix for keywords).
Test it on the three headers.

```python
import keyword
import re

def safe_name(text):
    name = re.sub(r"\W+", "_", text.strip()).strip("_").lower()
    if not name or name[0].isdigit():
        name = "_" + name
    if keyword.iskeyword(name):
        name += "_"
    return name

for h in ["Patient ID", "2nd Opinion?", "class"]:
    print(f"{h!r} -> {safe_name(h)}")
```

Output:

```text
'Patient ID' -> patient_id
'2nd Opinion?' -> _2nd_opinion
'class' -> class_
```

### VAR-A05 · Simple creation

Create variables dynamically from a dict of settings `{"max_beds": 250, "er_wait_limit": 45}` WITHOUT using `globals()`
(use `types.SimpleNamespace`), and explain in a comment why creating variables with `globals()`/`exec` is a bad idea.

```python
from types import SimpleNamespace
settings = SimpleNamespace(**{"max_beds": 250, "er_wait_limit": 45})
print(settings.max_beds, settings.er_wait_limit)
```

Output:

```text
250 45
```

### VAR-A06 · Syntax variations

Make "constants" that cannot be reassigned: create a frozen dataclass `Limits` with `MAX_BEDS=250` and `MAX_VISITORS=2`.
Show that assigning to a field raises `FrozenInstanceError`.

```python
from dataclasses import FrozenInstanceError, dataclass

@dataclass(frozen=True)
class Limits:
    MAX_BEDS: int = 250
    MAX_VISITORS: int = 2

limits = Limits()
try:
    limits.MAX_BEDS = 300
except FrozenInstanceError as e:
    print("Blocked:", type(e).__name__)
```

Output:

```text
Blocked: FrozenInstanceError
```

### VAR-A07 · Reassign and delete

Use `sys.getrefcount` to show the reference count of a list `bed_list` rise when you assign it to two more names and fall
after `del`. Print the counts (exact numbers can vary between Python versions, so print the differences).

```python
import sys
bed_list = ["101A", "101B"]
base = sys.getrefcount(bed_list)
x = bed_list
y = bed_list
print("after two aliases:", sys.getrefcount(bed_list) - base)
del x, y
print("after del:", sys.getrefcount(bed_list) - base)
```

Output:

```text
after two aliases: 2
after del: 0
```

### VAR-A08 · Simple creation

Use `weakref` to show that deleting the last strong reference to an object frees it: create a class `Chart`, make a
`weakref.ref` to an instance, `del` the instance and print what the weak reference returns.

```python
import gc
import weakref

class Chart:
    pass

c = Chart()
r = weakref.ref(c)
print(r() is c)
del c
gc.collect()
print(r())
```

Output:

```text
True
None
```

### VAR-A09 · Syntax variations

Parse each line of `INTAKE_LINES` with unpacking: `pid, name, dob, state = ...`. Skip lines that do not unpack into exactly
four fields (catch `ValueError`). Normalise name to title case and state to upper case and print the clean records.

```python
from amerimed import INTAKE_LINES
for line in INTAKE_LINES:
    try:
        pid, name, dob, state = (part.strip() for part in line.split("|"))
    except ValueError:
        print("skipped:", line.strip())
        continue
    print(int(pid), name.title(), dob, state.upper())
```

Output:

```text
101 Maria Lopez 1984-03-12 TX
102 James Carter 1959-11-02 NY
103 Aisha Khan 1992-07-25 IL
skipped: bad line without separators
104 Robert Chen 1975-01-30 CA
```

### VAR-A10 · Reassign and delete

Explain the `UnboundLocalError` trap: write a function that reads a module-level counter `visits` then tries `visits += 1`
without `global`. Catch and print the error, then show the fixed version using a closure with `nonlocal`.

```python
visits = 0

def broken():
    def inc():
        visits += 1  # noqa: F823 - local because it is assigned in this scope
    inc()

try:
    broken()
except UnboundLocalError as e:
    print("Error:", e)

def fixed():
    nonlocal visits
    visits += 1

fixed()
print("visits =", visits)
```

Output:

```text
Error: cannot access local variable 'visits' where it is not associated with a value
visits = 1
```

### VAR-A11 · Syntax variations

Use `match`/`case` with capture patterns to bind variables from each `ENCOUNTERS` row: print
`"<id>: ER visit for patient <pid>"` for Emergency encounters and `"<id>: <type>"` for the rest.

```python
from amerimed import ENCOUNTERS
for enc in ENCOUNTERS:
    match enc:
        case {"encounter_id": eid, "type": "Emergency", "patient_id": pid}:
            print(f"{eid}: ER visit for patient {pid}")
        case {"encounter_id": eid, "type": kind}:
            print(f"{eid}: {kind}")
```

Output:

```text
1001: Outpatient
1002: Inpatient
1003: ER visit for patient 103
1004: Outpatient
1005: Inpatient
1006: Outpatient
1007: ER visit for patient 106
1008: Outpatient
1009: ER visit for patient 102
1010: Outpatient
```

### VAR-A12 · Simple creation

Show that variables in a comprehension do not leak: run `[pid for pid in range(3)]` inside a function, then check whether
`pid` is defined afterwards. Compare with a normal `for` loop, where the loop variable does survive.

```python
def demo():
    _ = [pid for pid in range(3)]
    print("comprehension leaks:", "pid" in locals())
    for bed in range(3):
        pass
    print("for-loop leaks:", "bed" in locals(), bed)
demo()
```

Output:

```text
comprehension leaks: False
for-loop leaks: True 2
```

### VAR-A13 · Syntax variations

Write `describe(**vars)` that prints each variable name, its value, type and whether it is mutable
(mutable = list, dict, set, bytearray). Call it with a name, age, allergies list and a frozenset of flags.

```python
def describe(**variables):
    for name, value in variables.items():
        mutable = isinstance(value, (list, dict, set, bytearray))
        print(f"{name:10} {value!r:30} {type(value).__name__:10} mutable={mutable}")

describe(name="Maria", age=40, allergies=["Latex"], flags=frozenset({"VIP"}))
```

Output:

```text
name       'Maria'                        str        mutable=False
age        40                             int        mutable=False
allergies  ['Latex']                      list       mutable=True
flags      frozenset({'VIP'})             frozenset  mutable=False
```

### VAR-A14 · Reassign and delete

Use an f-string debug specifier (`f"{var=}"`) to print a compact snapshot of `patient_id`, `charge` and `charge * 0.8`
(expected payer share) for encounter 1002 from `ENCOUNTERS`.

```python
from amerimed import ENCOUNTERS
enc = next(e for e in ENCOUNTERS if e["encounter_id"] == 1002)
patient_id, charge = enc["patient_id"], enc["charge"]
print(f"{patient_id=}, {charge=}, {charge * 0.8=}")
```

Output:

```text
patient_id=102, charge=5400.0, charge * 0.8=4320.0
```

### VAR-A15 · Simple creation

Build a small "variable inspector": for every global name in the `amerimed` module that is UPPER_CASE, print the name,
type and length (for collections). Use `vars(module)`.

```python
import amerimed
for name, value in vars(amerimed).items():
    if name.isupper():
        size = len(value) if hasattr(value, "__len__") else "-"
        print(f"{name:14} {type(value).__name__:6} {size}")
```

Output:

```text
HOSPITAL       str    19
PATIENTS       list   8
PROVIDERS      list   4
ENCOUNTERS     list   10
CLAIMS         list   8
PRESCRIPTIONS  list   7
VITALS         list   8
INTAKE_LINES   list   5
ICD10_CODES    dict   6
DIAGNOSES      list   10
```

## Expert

### VAR-E01 · Reassign and delete (aliasing)

A nurse writes `saved = census` to "save" the ward census before updating it, and the saved copy changes too.
Write `snapshot(census)` that returns a copy that never changes when `census` (a dict of ward -> list of patient ids)
is modified later, and `diff(before, after)` that returns `{ward: (added_ids, removed_ids)}` for the wards that changed.

Acceptance checks:

```python
census = {"ICU": [101, 102], "ER": [103]}
before = snapshot(census)
census["ICU"].append(104); census["ER"].remove(103); census["Peds"] = [105]
assert before == {"ICU": [101, 102], "ER": [103]}
assert before["ICU"] is not census["ICU"]
assert diff(before, census) == {"ICU": ([104], []), "ER": ([], [103]), "Peds": ([105], [])}
```

```python
import copy

def snapshot(census):
    return copy.deepcopy(census)  # a shallow .copy() would still share the inner lists

def diff(before, after):
    out = {}
    for ward in {**before, **after}:
        old, new = before.get(ward, []), after.get(ward, [])
        added = [p for p in new if p not in old]
        removed = [p for p in old if p not in new]
        if added or removed:
            out[ward] = (added, removed)
    return out

census = {"ICU": [101, 102], "ER": [103]}
before = snapshot(census)
census["ICU"].append(104); census["ER"].remove(103); census["Peds"] = [105]
assert before == {"ICU": [101, 102], "ER": [103]}
assert before["ICU"] is not census["ICU"]
assert diff(before, census) == {"ICU": ([104], []), "ER": ([], [103]), "Peds": ([105], [])}
print(diff(before, census))
```

Output:

```text
{'ICU': ([104], []), 'ER': ([], [103]), 'Peds': ([105], [])}
```

### VAR-E02 · Multiple assignment

Three providers rotate on call: `("Nair", "Reed", "Kim")` means Nair is primary, Reed backup and Kim off.
Each day everyone moves up one place. Write `rotate(oncall, days)` that uses only tuple unpacking and assignment for
the move (no list methods) and never moves more than 2 times, even for a huge `days`. Then write `schedule(oncall, n)`
that returns `n` daily tuples starting with today.

Acceptance checks:

```python
assert rotate(("Nair", "Reed", "Kim"), 1) == ("Reed", "Kim", "Nair")
assert rotate(("Nair", "Reed", "Kim"), 3) == ("Nair", "Reed", "Kim")
assert rotate(("Nair", "Reed", "Kim"), 1_000_000_001) == ("Kim", "Nair", "Reed")
assert schedule(("Nair", "Reed", "Kim"), 4)[-1] == ("Nair", "Reed", "Kim")
```

```python
def rotate(oncall, days):
    a, b, c = oncall
    for _ in range(days % 3):  # 0, 1 or 2 moves
        a, b, c = b, c, a
    return a, b, c

def schedule(oncall, n):
    return [rotate(oncall, d) for d in range(n)]

assert rotate(("Nair", "Reed", "Kim"), 1) == ("Reed", "Kim", "Nair")
assert rotate(("Nair", "Reed", "Kim"), 3) == ("Nair", "Reed", "Kim")
assert rotate(("Nair", "Reed", "Kim"), 1_000_000_001) == ("Kim", "Nair", "Reed")
assert schedule(("Nair", "Reed", "Kim"), 4)[-1] == ("Nair", "Reed", "Kim")
for day, t in enumerate(schedule(("Nair", "Reed", "Kim"), 4)):
    print(day, t)
```

Output:

```text
0 ('Nair', 'Reed', 'Kim')
1 ('Reed', 'Kim', 'Nair')
2 ('Kim', 'Nair', 'Reed')
3 ('Nair', 'Reed', 'Kim')
```

### VAR-E03 · Naming rules

Column headers from a lab export must become Python variable names. Write `to_identifier(label)`:
lower-case; every run of characters other than `a-z` and `0-9` becomes one `_`; no leading or trailing `_`; a leading
digit gets a `_` prefix; a Python keyword gets a `_` suffix. Also write `is_valid_name(s)`, True only for valid
identifiers that are not keywords. Every output of `to_identifier` must pass `is_valid_name`.

Acceptance checks:

```python
assert to_identifier("Heart Rate (bpm)") == "heart_rate_bpm"
assert to_identifier("  2nd Opinion?? ") == "_2nd_opinion"
assert to_identifier("class") == "class_"
assert to_identifier("Temp °F") == "temp_f"
assert not is_valid_name("2nd") and not is_valid_name("for") and is_valid_name("_x1")
assert all(is_valid_name(to_identifier(s)) for s in ["Heart Rate (bpm)", "2nd Opinion", "class", "None", "a-b-c", "!!"])
```

```python
import keyword
import re

def is_valid_name(s):
    return s.isidentifier() and not keyword.iskeyword(s)

def to_identifier(label):
    name = re.sub(r"[^0-9a-z]+", "_", label.lower()).strip("_") or "_"
    if name[0].isdigit():
        name = "_" + name
    if keyword.iskeyword(name):
        name += "_"
    return name

assert to_identifier("Heart Rate (bpm)") == "heart_rate_bpm"
assert to_identifier("  2nd Opinion?? ") == "_2nd_opinion"
assert to_identifier("class") == "class_"
assert to_identifier("Temp °F") == "temp_f"
assert not is_valid_name("2nd") and not is_valid_name("for") and is_valid_name("_x1")
labels = ["Heart Rate (bpm)", "2nd Opinion", "class", "None", "a-b-c", "!!"]
assert all(is_valid_name(to_identifier(s)) for s in labels)
print({s: to_identifier(s) for s in labels})
```

Output:

```text
{'Heart Rate (bpm)': 'heart_rate_bpm', '2nd Opinion': '_2nd_opinion', 'class': 'class_', 'None': 'none', 'a-b-c': 'a_b_c', '!!': '_'}
```

### VAR-E04 · Simple creation, reassign and delete

Build a tiny "variable table" interpreter for a nurse's scratchpad. `run(lines)` executes the commands and returns the
final table (a dict). Commands: `set NAME VALUE` (VALUE is an int, or an existing NAME whose value is copied),
`del NAME` and `swap A B`. Unknown names, invalid identifiers and unknown commands raise `ValueError` with the line
number in the message. Do **not** use `eval` or `exec`.

Acceptance checks:

```python
assert run(["set bed 4", "set icu bed", "set bed 7", "swap bed icu"]) == {"bed": 4, "icu": 7}
assert run(["set a 1", "del a"]) == {}
assert run(["set t -3"]) == {"t": -3}
for bad in (["del ghost"], ["set 9x 1"], ["set a b"], ["jump a"]):
    try:
        run(bad); raise AssertionError("should fail")
    except ValueError as e:
        assert "line 1" in str(e)
```

```python
def run(lines):
    table = {}
    for n, line in enumerate(lines, 1):
        cmd, *args = line.split()

        def name(s):
            if not s.isidentifier():
                raise ValueError(f"line {n}: invalid name {s!r}")
            return s

        def known(s):
            if s not in table:
                raise ValueError(f"line {n}: unknown name {s!r}")
            return s

        if cmd == "set" and len(args) == 2:
            target, value = name(args[0]), args[1]
            table[target] = int(value) if value.lstrip("-").isdigit() else table[known(value)]
        elif cmd == "del" and len(args) == 1:
            del table[known(args[0])]
        elif cmd == "swap" and len(args) == 2:
            a, b = known(args[0]), known(args[1])
            table[a], table[b] = table[b], table[a]
        else:
            raise ValueError(f"line {n}: bad command {line!r}")
    return table

assert run(["set bed 4", "set icu bed", "set bed 7", "swap bed icu"]) == {"bed": 4, "icu": 7}
assert run(["set a 1", "del a"]) == {}
assert run(["set t -3"]) == {"t": -3}
for bad in (["del ghost"], ["set 9x 1"], ["set a b"], ["jump a"]):
    try:
        run(bad)
        raise AssertionError("should fail")
    except ValueError as e:
        assert "line 1" in str(e)
        print(e)
```

Output:

```text
line 1: unknown name 'ghost'
line 1: invalid name '9x'
line 1: unknown name 'b'
line 1: bad command 'jump a'
```

### VAR-E05 · Constants

Python has no real constants. Make `LIMITS` a read-only settings object for vital-sign limits that supports attribute
access (`LIMITS.MAX_SYSTOLIC`) and mapping access (`LIMITS["MAX_SYSTOLIC"]`), where **any** attempt to assign, delete or
add a value raises `AttributeError` or `TypeError`. Use it to flag VITALS rows above `MAX_SYSTOLIC = 140` or
`MAX_HEART_RATE = 100` (a missing heart rate is not a flag), returning `(patient_id, date)` pairs.

Acceptance checks:

```python
from amerimed import VITALS
assert LIMITS.MAX_SYSTOLIC == LIMITS["MAX_SYSTOLIC"] == 140
for attempt in (lambda: setattr(LIMITS, "MAX_SYSTOLIC", 200),
                lambda: LIMITS.__setitem__("MAX_SYSTOLIC", 200),
                lambda: delattr(LIMITS, "MAX_HEART_RATE"),
                lambda: setattr(LIMITS, "NEW", 1)):
    try:
        attempt(); raise AssertionError("constant was changed")
    except (AttributeError, TypeError):
        pass
assert flagged(VITALS) == [(102, "2024-01-09"), (103, "2024-01-15"), (104, "2024-02-11"), (106, "2024-03-01")]
```

```python
from types import MappingProxyType
from amerimed import VITALS

class Constants:
    __slots__ = ("_data",)

    def __init__(self, **values):
        object.__setattr__(self, "_data", MappingProxyType(dict(values)))

    def __getattr__(self, name):
        try:
            return self._data[name]
        except KeyError:
            raise AttributeError(name) from None

    def __getitem__(self, name):
        return self._data[name]

    def __setattr__(self, name, value):
        raise AttributeError(f"{name} is a constant")

    def __delattr__(self, name):
        raise AttributeError(f"{name} is a constant")

LIMITS = Constants(MAX_SYSTOLIC=140, MAX_HEART_RATE=100)

def flagged(rows):
    return [(v["patient_id"], v["date"]) for v in rows
            if v["systolic"] > LIMITS.MAX_SYSTOLIC
            or (v["heart_rate"] is not None and v["heart_rate"] > LIMITS.MAX_HEART_RATE)]

assert LIMITS.MAX_SYSTOLIC == LIMITS["MAX_SYSTOLIC"] == 140
for attempt in (lambda: setattr(LIMITS, "MAX_SYSTOLIC", 200),
                lambda: LIMITS.__setitem__("MAX_SYSTOLIC", 200),
                lambda: delattr(LIMITS, "MAX_HEART_RATE"),
                lambda: setattr(LIMITS, "NEW", 1)):
    try:
        attempt()
        raise AssertionError("constant was changed")
    except (AttributeError, TypeError) as e:
        print(type(e).__name__, e)
assert flagged(VITALS) == [(102, "2024-01-09"), (103, "2024-01-15"), (104, "2024-02-11"), (106, "2024-03-01")]
print(flagged(VITALS))
```

Output:

```text
AttributeError MAX_SYSTOLIC is a constant
AttributeError __setitem__
AttributeError MAX_HEART_RATE is a constant
AttributeError NEW is a constant
[(102, '2024-01-09'), (103, '2024-01-15'), (104, '2024-02-11'), (106, '2024-03-01')]
```
