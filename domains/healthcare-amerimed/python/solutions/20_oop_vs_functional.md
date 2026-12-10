# 20 · OOP vs Functional Programming — instructor solutions

[Instructor index](README.md) · [Student questions](../questions/20_oop_vs_functional.md) · Source: [20_oop_vs_functional.py](20_oop_vs_functional.py)

Reference answers only: any answer that produces the same result is acceptable. Output shown is from an actual run against `amerimed.py`.

## Beginner

### OOPFP-B01 · Functional style

Write a pure function `copay(charge, rate)` (no side effects, same input -> same output). Call it twice with the same values.

```python
def copay(charge, rate):
    return round(charge * rate, 2)

print(copay(180, 0.2), copay(180, 0.2))
```

Output:

```text
36.0 36.0
```

### OOPFP-B02 · OOP style

Write the same calculation as a class `CopayCalculator` that stores `rate` in `__init__` and has a method `copay(charge)`.

```python
class CopayCalculator:
    def __init__(self, rate):
        self.rate = rate

    def copay(self, charge):
        return round(charge * self.rate, 2)

print(CopayCalculator(0.2).copay(180))
```

Output:

```text
36.0
```

### OOPFP-B03 · Functional style

Use `map` with a function to convert all charges in ENCOUNTERS (None -> 0) to cents (int).

```python
from amerimed import ENCOUNTERS

def to_cents(charge):
    return round((charge or 0) * 100)

print(list(map(to_cents, (e["charge"] for e in ENCOUNTERS))))
```

Output:

```text
[18000, 540000, 125050, 32000, 890000, 15000, 210000, 21000, 98000, 0]
```

### OOPFP-B04 · Functional style

Use `filter` to keep only Closed encounters and print their ids.

```python
from amerimed import ENCOUNTERS
print([e["encounter_id"] for e in filter(lambda e: e["status"] == "Closed", ENCOUNTERS)])
```

Output:

```text
[1001, 1002, 1003, 1004, 1006, 1007, 1009]
```

### OOPFP-B05 · Functional style

Use `functools.reduce` to total the paid amount of all claims.

```python
from functools import reduce
from amerimed import CLAIMS
print(reduce(lambda total, c: total + c["paid"], CLAIMS, 0))
```

Output:

```text
7060.0
```

### OOPFP-B06 · OOP style

Write `class Counter` with a `count` attribute and `increment()` method; create one and increment it 3 times. Then write the
functional equivalent `increment(count) -> count + 1`.

```python
class Counter:
    def __init__(self):
        self.count = 0

    def increment(self):
        self.count += 1

c = Counter()
for _ in range(3):
    c.increment()

def increment(count):
    return count + 1

n = 0
for _ in range(3):
    n = increment(n)
print(c.count, n)
```

Output:

```text
3 3
```

### OOPFP-B07 · Side effects

Spot the side effect: `def add_charge(bill, amount): bill.append(amount); return sum(bill)`. Show that calling it twice with the
same list returns different results, then write a pure version.

```python
def add_charge(bill, amount):
    bill.append(amount)
    return sum(bill)

bill = [100]
print(add_charge(bill, 50), add_charge(bill, 50))

def add_charge_pure(bill, amount):
    return sum(bill) + amount

bill = [100]
print(add_charge_pure(bill, 50), add_charge_pure(bill, 50), bill)
```

Output:

```text
150 200
150 150 [100]
```

### OOPFP-B08 · Immutability

Represent a patient as a tuple (immutable) and as a dict (mutable). "Change" the state in each: for the tuple create a new tuple,
for the dict update it in place.

```python
p_tuple = (101, "Maria Lopez", "TX")
p_tuple = p_tuple[:2] + ("CA",)
p_dict = {"id": 101, "name": "Maria Lopez", "state": "TX"}
p_dict["state"] = "CA"
print(p_tuple, p_dict)
```

Output:

```text
(101, 'Maria Lopez', 'CA') {'id': 101, 'name': 'Maria Lopez', 'state': 'CA'}
```

### OOPFP-B09 · Functional style

Use a list comprehension (functional style) to get the names of patients on Medicare.

```python
from amerimed import PATIENTS
print([p["name"] for p in PATIENTS if p["insurance"] == "Medicare"])
```

Output:

```text
['Maria Lopez', 'David Wilson']
```

### OOPFP-B10 · OOP style

Write `class PatientList` that wraps PATIENTS and has a method `on_plan(plan)` returning names. Compare to the comprehension.

```python
from amerimed import PATIENTS

class PatientList:
    def __init__(self, rows):
        self.rows = rows

    def on_plan(self, plan):
        return [p["name"] for p in self.rows if p["insurance"] == plan]

print(PatientList(PATIENTS).on_plan("Medicare") == [p["name"] for p in PATIENTS if p["insurance"] == "Medicare"])
```

Output:

```text
True
```

### OOPFP-B11 · Higher-order functions

Write `apply_to_all(fn, values)` that returns `[fn(v) for v in values]`, and use it with `round` and with a lambda that converts
F to C on `[98.6, 101.3]`.

```python
def apply_to_all(fn, values):
    return [fn(v) for v in values]

print(apply_to_all(round, [98.6, 101.3]), apply_to_all(lambda f: round((f - 32) * 5 / 9, 1), [98.6, 101.3]))
```

Output:

```text
[99, 101] [37.0, 38.5]
```

### OOPFP-B12 · Functional style

Use `sorted` with a key function (no mutation of the original) to sort CLAIMS by billed amount; show the original order is
unchanged. Compare with `list.sort()` which mutates.

```python
from amerimed import CLAIMS
ordered = sorted(CLAIMS, key=lambda c: c["billed"])
print([c["claim_id"] for c in ordered][:3], CLAIMS[0]["claim_id"])
copy_ = list(CLAIMS)
copy_.sort(key=lambda c: c["billed"])
print(copy_[0]["claim_id"])
```

Output:

```text
['C-5006', 'C-5001', 'C-5004'] C-5001
C-5006
```

### OOPFP-B13 · OOP style

Write `class Thermometer` that remembers every reading (state) and has `average()`. Then write a pure function
`average(readings)`. Use both on the VITALS temperatures.

```python
from amerimed import VITALS

class Thermometer:
    def __init__(self):
        self.readings = []

    def record(self, t):
        self.readings.append(t)

    def average(self):
        return round(sum(self.readings) / len(self.readings), 2)

def average(readings):
    return round(sum(readings) / len(readings), 2)

t = Thermometer()
for v in VITALS:
    t.record(v["temp_f"])
print(t.average(), average([v["temp_f"] for v in VITALS]))
```

Output:

```text
99.12 99.12
```

### OOPFP-B14 · Functional style

Use `any()` and `all()` with generator expressions to check whether any patient is from FL and whether all claims have a
claim_id starting with `"C-"`.

```python
from amerimed import CLAIMS, PATIENTS
print(any(p["state"] == "FL" for p in PATIENTS), all(c["claim_id"].startswith("C-") for c in CLAIMS))
```

Output:

```text
True True
```

### OOPFP-B15 · Comparison

In 3-4 comment lines, write when you would pick a class vs functions for an AmeriMed feature, then print the two short
answers as a dict.

```python
advice = {
    "class": "when data and behaviour belong together and state changes over time (a Ward admitting patients)",
    "functions": "for stateless transformations of data (computing copays, filtering claims, reports)",
}
# Classes model long-lived things with state and rules; functions are simpler to test and compose.
# Many good designs mix both: small immutable data classes + pure functions that transform them.
print(advice)
```

Output:

```text
{'class': 'when data and behaviour belong together and state changes over time (a Ward admitting patients)', 'functions': 'for stateless transformations of data (computing copays, filtering claims, reports)'}
```

## Intermediate

### OOPFP-I01 · Same problem, two styles

Compute the total charges per patient twice: (a) OOP — a `BillingLedger` class with `post(encounter)` and `totals()`;
(b) functional — a pure function using a dict comprehension over sorted/grouped data. Assert both give the same result.

```python
from itertools import groupby
from amerimed import ENCOUNTERS

class BillingLedger:
    def __init__(self):
        self._totals = {}

    def post(self, e):
        self._totals[e["patient_id"]] = self._totals.get(e["patient_id"], 0) + (e["charge"] or 0)

    def totals(self):
        return dict(self._totals)

ledger = BillingLedger()
for e in ENCOUNTERS:
    ledger.post(e)

def totals(encounters):
    key = lambda e: e["patient_id"]  # noqa: E731
    return {pid: sum(e["charge"] or 0 for e in grp) for pid, grp in groupby(sorted(encounters, key=key), key)}

assert ledger.totals() == totals(ENCOUNTERS)
print(totals(ENCOUNTERS))
```

Output:

```text
{101: 500.0, 102: 6380.0, 103: 1250.5, 104: 8900.0, 105: 150.0, 106: 2100.0, 107: 210.0}
```

### OOPFP-I02 · Immutability

Model a claim as a frozen dataclass and write pure "update" functions `pay(claim, amount)` and `deny(claim)` that return NEW
claims using `dataclasses.replace`. Show the original is unchanged.

```python
from dataclasses import dataclass, replace

@dataclass(frozen=True)
class Claim:
    claim_id: str
    billed: float
    paid: float = 0.0
    status: str = "Pending"

def pay(claim, amount):
    return replace(claim, paid=claim.paid + amount, status="Paid")

def deny(claim):
    return replace(claim, status="Denied")

c = Claim("C-5005", 8900.0)
print(pay(c, 8000), deny(c), c, sep="\n")
```

Output:

```text
_.<locals>.Claim(claim_id='C-5005', billed=8900.0, paid=8000.0, status='Paid')
_.<locals>.Claim(claim_id='C-5005', billed=8900.0, paid=0.0, status='Denied')
_.<locals>.Claim(claim_id='C-5005', billed=8900.0, paid=0.0, status='Pending')
```

### OOPFP-I03 · Higher-order functions

Write `make_filter(**criteria)` that returns a predicate function, and combine predicates with `and_(*preds)` and `not_(pred)`.
Find Closed non-Emergency encounters with provider 2.

```python
from amerimed import ENCOUNTERS

def make_filter(**criteria):
    return lambda row: all(row.get(k) == v for k, v in criteria.items())

def and_(*preds):
    return lambda row: all(p(row) for p in preds)

def not_(pred):
    return lambda row: not pred(row)

pred = and_(make_filter(status="Closed", provider_id=2), not_(make_filter(type="Emergency")))
print([e["encounter_id"] for e in ENCOUNTERS if pred(e)])
```

Output:

```text
[1001, 1006]
```

### OOPFP-I04 · Function composition

Build a data pipeline as composed pure functions: `parse -> clean -> validate -> to_record` over INTAKE_LINES, using a
`compose` helper. Invalid lines return None and are dropped at the end.

```python
from functools import reduce
from amerimed import INTAKE_LINES

def compose(*fns):
    return lambda x: reduce(lambda acc, f: None if acc is None else f(acc), fns, x)

parse = lambda line: line.split("|")  # noqa: E731
clean = lambda parts: [p.strip() for p in parts]  # noqa: E731
validate = lambda parts: parts if len(parts) == 4 and parts[0].isdigit() else None  # noqa: E731
to_record = lambda p: {"id": int(p[0]), "name": p[1].title(), "state": p[3].upper()}  # noqa: E731
pipeline = compose(parse, clean, validate, to_record)
print([r for r in map(pipeline, INTAKE_LINES) if r is not None])
```

Output:

```text
[{'id': 101, 'name': 'Maria Lopez', 'state': 'TX'}, {'id': 102, 'name': 'James Carter', 'state': 'NY'}, {'id': 103, 'name': 'Aisha Khan', 'state': 'IL'}, {'id': 104, 'name': 'Robert Chen', 'state': 'CA'}]
```

### OOPFP-I05 · Closures vs objects

Implement a running-average tracker twice: as a closure (`make_averager()` returning a function that keeps state with
`nonlocal`) and as a class with `__call__`. Feed both the systolic readings from VITALS.

```python
from amerimed import VITALS

def make_averager():
    total, count = 0, 0

    def add(x):
        nonlocal total, count
        total, count = total + x, count + 1
        return round(total / count, 1)
    return add

class Averager:
    def __init__(self):
        self.total, self.count = 0, 0

    def __call__(self, x):
        self.total += x
        self.count += 1
        return round(self.total / self.count, 1)

f, obj = make_averager(), Averager()
readings = [v["systolic"] for v in VITALS]
print([f(x) for x in readings] == [obj(x) for x in readings], f(0))
```

Output:

```text
True 119.0
```

### OOPFP-I06 · Testing both styles

Write a tiny test for each style: a pure function `bmi(kg, m)` (test with direct asserts) and a `Scale` class with
state (needs setup before asserting). Run the tests and print `all tests passed`.

```python
def bmi(kg, m):
    return round(kg / m ** 2, 1)

class Scale:
    def __init__(self):
        self.weights = []

    def weigh(self, kg):
        self.weights.append(kg)

    def change(self):
        return self.weights[-1] - self.weights[0]

assert bmi(82, 1.78) == 25.9
assert bmi(68.5, 1.65) == 25.2
s = Scale()
s.weigh(70)
s.weigh(68.5)
assert s.change() == -1.5
print("all tests passed")
```

Output:

```text
all tests passed
```

### OOPFP-I07 · Functional style

Use `itertools` (functional building blocks) to: chain two lists of patient ids, take the first 3 with `islice`, compute
running totals of charges with `accumulate`, and group claims by status with `groupby`.

```python
from itertools import accumulate, chain, groupby, islice
from amerimed import CLAIMS, ENCOUNTERS
print(list(islice(chain([101, 102], [105, 106]), 3)))
print(list(accumulate(e["charge"] or 0 for e in ENCOUNTERS))[-1])
print({k: [c["claim_id"] for c in g] for k, g in groupby(sorted(CLAIMS, key=lambda c: c["status"]),
                                                         key=lambda c: c["status"])})
```

Output:

```text
[101, 102, 105]
19490.5
{'Denied': ['C-5003', 'C-5008'], 'Paid': ['C-5001', 'C-5002', 'C-5004', 'C-5006', 'C-5007'], 'Pending': ['C-5005']}
```

### OOPFP-I08 · OOP style

Model a `Ward` as an object with invariants (never more patients than beds). Show that the class protects its invariant in
`admit()`, while a plain dict-based functional approach needs every function to re-check it.

```python
class Ward:
    def __init__(self, beds):
        self.beds, self._patients = beds, []

    def admit(self, pid):
        if len(self._patients) >= self.beds:
            raise RuntimeError("ward full")
        self._patients.append(pid)

    @property
    def patients(self):
        return tuple(self._patients)

w = Ward(1)
w.admit(101)
try:
    w.admit(102)
except RuntimeError as e:
    print("class:", e)

def admit(ward, pid):
    if len(ward["patients"]) >= ward["beds"]:
        raise RuntimeError("ward full")
    return {**ward, "patients": ward["patients"] + [pid]}

ward = {"beds": 1, "patients": []}
ward = admit(ward, 101)
ward["patients"].append(102)  # nothing stops direct mutation of the dict
print("dict:", ward)
```

Output:

```text
class: ward full
dict: {'beds': 1, 'patients': [101, 102]}
```

### OOPFP-I09 · Partial application

Use `functools.partial` to specialise a general function `price(charge, rate, cap)` into `medicare_share` and `aetna_share`,
and compare with creating small classes for each payer.

```python
from functools import partial

def price(charge, rate, cap):
    return round(min(charge * rate, cap), 2)

medicare_share = partial(price, rate=0.2, cap=500)
aetna_share = partial(price, rate=0.1, cap=250)

class PayerShare:
    def __init__(self, rate, cap):
        self.rate, self.cap = rate, cap

    def __call__(self, charge):
        return price(charge, self.rate, self.cap)

print(medicare_share(5400), aetna_share(5400), PayerShare(0.2, 500)(5400))
```

Output:

```text
500 250 500
```

### OOPFP-I10 · Recursion vs iteration

Sum the beds in a nested department tree recursively (functional) and with an explicit stack in a `TreeWalker` class
(imperative/OOP). Assert both totals match.

```python
tree = {"beds": 0, "children": [{"beds": 10, "children": [{"beds": 4, "children": []}]},
                                {"beds": 6, "children": [{"beds": 12, "children": []}]}]}

def total_beds(node):
    return node["beds"] + sum(total_beds(c) for c in node["children"])

class TreeWalker:
    def __init__(self, root):
        self.root = root

    def total(self):
        total, stack = 0, [self.root]
        while stack:
            node = stack.pop()
            total += node["beds"]
            stack.extend(node["children"])
        return total

assert total_beds(tree) == TreeWalker(tree).total()
print(total_beds(tree))
```

Output:

```text
32
```

### OOPFP-I11 · Data vs behaviour

Separate data from behaviour: define patients as `NamedTuple`s (data only) and a module of pure functions
(`age_on(p, date)`, `is_senior(p, date)`, `contact(p)`). Apply them to all PATIENTS.

```python
from datetime import date
from typing import NamedTuple
from amerimed import PATIENTS

class Patient(NamedTuple):
    pid: int
    name: str
    dob: date
    phone: str | None
    email: str | None

def age_on(p, d):
    return d.year - p.dob.year - ((d.month, d.day) < (p.dob.month, p.dob.day))

def is_senior(p, d):
    return age_on(p, d) >= 65

def contact(p):
    return p.phone or p.email or "none"

pts = [Patient(r["patient_id"], r["name"], date.fromisoformat(r["dob"]), r["phone"], r["email"]) for r in PATIENTS]
today = date(2024, 6, 1)
print([(p.name, age_on(p, today), contact(p)) for p in pts if is_senior(p, today)])
```

Output:

```text
[('David Wilson', 76, 'dwilson@example.com')]
```

### OOPFP-I12 · Lazy evaluation

Compare eager lists vs lazy generators: build a generator pipeline (`(e for e in ...)` -> map -> filter) over ENCOUNTERS that
prints when each item is processed, and show that nothing runs until you consume it with `next()`.

```python
from amerimed import ENCOUNTERS

def trace(e):
    print("  processing", e["encounter_id"])
    return e

pipeline = filter(lambda e: e["type"] == "Emergency", map(trace, (e for e in ENCOUNTERS)))
print("pipeline built, nothing processed yet")
print("first emergency:", next(pipeline)["encounter_id"])
```

Output:

```text
pipeline built, nothing processed yet
  processing 1001
  processing 1002
  processing 1003
first emergency: 1003
```

### OOPFP-I13 · OOP style

Implement a `ClaimProcessor` class whose methods `validate()`, `adjudicate()`, `report()` share state through `self`, then a
functional version where each step is a function that takes and returns a plain dict. Print the final reports of both.

```python
from amerimed import CLAIMS

class ClaimProcessor:
    def __init__(self, claims):
        self.claims, self.valid, self.totals = claims, [], {}

    def validate(self):
        self.valid = [c for c in self.claims if c["billed"] > 0]
        return self

    def adjudicate(self):
        for c in self.valid:
            self.totals[c["status"]] = self.totals.get(c["status"], 0) + c["billed"]
        return self

    def report(self):
        return dict(sorted(self.totals.items()))

def validate(state):
    return {**state, "valid": [c for c in state["claims"] if c["billed"] > 0]}

def adjudicate(state):
    totals = {}
    for c in state["valid"]:
        totals[c["status"]] = totals.get(c["status"], 0) + c["billed"]
    return {**state, "totals": totals}

def report(state):
    return dict(sorted(state["totals"].items()))

print(ClaimProcessor(CLAIMS).validate().adjudicate().report())
print(report(adjudicate(validate({"claims": CLAIMS}))))
```

Output:

```text
{'Denied': 2230.5, 'Paid': 8150.0, 'Pending': 8900.0}
{'Denied': 2230.5, 'Paid': 8150.0, 'Pending': 8900.0}
```

### OOPFP-I14 · Higher-order functions

Write a decorator `audited` (functional technique) that logs calls to any function into a list, and apply it to a pure
`discharge_summary(pid)` function. Compare with adding a logging method to a class.

```python
import functools
from amerimed import PATIENTS
log = []

def audited(fn):
    @functools.wraps(fn)
    def wrapper(*args, **kwargs):
        log.append(f"{fn.__name__}{args}")
        return fn(*args, **kwargs)
    return wrapper

@audited
def discharge_summary(pid):
    p = next(x for x in PATIENTS if x["patient_id"] == pid)
    return f"Discharge summary for {p['name']}"

print(discharge_summary(101), discharge_summary(104), log)
```

Output:

```text
Discharge summary for Maria Lopez Discharge summary for Robert Chen ['discharge_summary(101,)', 'discharge_summary(104,)']
```

### OOPFP-I15 · Mutability bugs

Show a shared-state bug in OOP: a class-level `notes = []` default shared by all charts. Then show the functional approach
(return new tuples) can't have this bug.

```python
class Chart:
    notes = []  # shared by all instances!

    def add(self, text):
        self.notes.append(text)

a, b = Chart(), Chart()
a.add("BP stable")
print("chart b sees:", b.notes)

def add_note(notes: tuple, text):
    return notes + (text,)

na = add_note((), "BP stable")
nb = ()
print("functional:", na, nb)
```

Output:

```text
chart b sees: ['BP stable']
functional: ('BP stable',) ()
```

## Advanced

### OOPFP-A01 · Event sourcing

Implement a patient account functionally with event sourcing: a list of events (`charge`, `payment`, `adjustment`) and a pure
`apply(state, event)` reduced over the events to get the balance; replay to any point in time. Then show the OOP equivalent
mutating a balance and why the event log is more auditable.

```python
from functools import reduce
events = [("charge", 5400.0), ("payment", 4860.0), ("adjustment", -200.0), ("charge", 980.0), ("payment", 300.0)]

def apply(state, event):
    kind, amount = event
    sign = {"charge": 1, "payment": -1, "adjustment": 1}[kind]
    return {"balance": round(state["balance"] + sign * amount, 2), "n": state["n"] + 1}

start = {"balance": 0.0, "n": 0}
print(reduce(apply, events, start))
print("after 3 events:", reduce(apply, events[:3], start))

class Account:
    def __init__(self):
        self.balance = 0.0

    def charge(self, amt):
        self.balance += amt

    def pay(self, amt):
        self.balance -= amt

acc = Account()
acc.charge(5400)
acc.pay(4860)
print("OOP balance (history lost):", acc.balance)
```

Output:

```text
{'balance': 1020.0, 'n': 5}
after 3 events: {'balance': 340.0, 'n': 3}
OOP balance (history lost): 540.0
```

### OOPFP-A02 · Expression problem

Show the "expression problem": with classes, adding a new TYPE (Telehealth encounter) is easy but adding a new OPERATION
(export_hl7) touches every class; with functions + `singledispatch`, adding an operation is easy. Implement both and add a
new type and a new operation to each.

```python
from dataclasses import dataclass
from functools import singledispatch

class Outpatient:
    def bill(self):
        return 180

class Emergency:
    def bill(self):
        return 1250

class Telehealth:  # new type: one new class, nothing else changes
    def bill(self):
        return 90

print([v.bill() for v in (Outpatient(), Emergency(), Telehealth())])

@dataclass
class OP:
    pid: int

@dataclass
class ER:
    pid: int

@singledispatch
def bill(v):
    raise TypeError(type(v))

bill.register(OP, lambda v: 180)
bill.register(ER, lambda v: 1250)

@singledispatch  # new operation: added without touching OP or ER
def export_hl7(v):
    raise TypeError(type(v))

export_hl7.register(OP, lambda v: f"PV1|O|{v.pid}")
export_hl7.register(ER, lambda v: f"PV1|E|{v.pid}")
print([bill(v) for v in (OP(101), ER(102))], [export_hl7(v) for v in (OP(101), ER(102))])
```

Output:

```text
[180, 1250, 90]
[180, 1250] ['PV1|O|101', 'PV1|E|102']
```

### OOPFP-A03 · Functional core, imperative shell

Structure a nightly "denied claims" job as a functional core (pure functions: select denied, compute appeal priority, build
letters) and an imperative shell (I/O: read data, write letter files, print summary). Run it and show the files written.

```python
from pathlib import Path
from amerimed import CLAIMS, ENCOUNTERS, PATIENTS

# ---- functional core (pure, easy to unit test)
def denied(claims):
    return [c for c in claims if c["status"] == "Denied"]

def priority(claim):
    return "HIGH" if claim["billed"] >= 1000 else "NORMAL"

def letter(claim, patient):
    return f"Re: claim {claim['claim_id']} for {patient['name']}\nAmount ${claim['billed']:,.2f}\nPriority {priority(claim)}\n"

# ---- imperative shell (I/O)
def run():
    enc = {e["encounter_id"]: e for e in ENCOUNTERS}
    pts = {p["patient_id"]: p for p in PATIENTS}
    out = Path("letters")
    out.mkdir()
    for c in denied(CLAIMS):
        p = pts[enc[c["encounter_id"]]["patient_id"]]
        (out / f"{c['claim_id']}.txt").write_text(letter(c, p))
    return sorted(f.name for f in out.iterdir())

print(run())
print(Path("letters/C-5003.txt").read_text())
```

Output:

```text
['C-5003.txt', 'C-5008.txt']
Re: claim C-5003 for Aisha Khan
Amount $1,250.50
Priority HIGH
```

### OOPFP-A04 · Immutable data structures

Implement an immutable, persistent "waiting list" as a tuple-based linked list (`(head, tail)` pairs) with pure `push`, `pop`
and `to_list` functions. Show that older versions remain valid after pushes (structural sharing).

```python
EMPTY = None

def push(lst, item):
    return (item, lst)

def pop(lst):
    head, tail = lst
    return head, tail

def to_list(lst):
    out = []
    while lst is not None:
        out.append(lst[0])
        lst = lst[1]
    return out

v1 = push(push(EMPTY, 101), 102)
v2 = push(v1, 103)
head, v3 = pop(v2)
print(to_list(v1), to_list(v2), head, to_list(v3), v3 is v1)
```

Output:

```text
[102, 101] [103, 102, 101] 103 [102, 101] True
```

### OOPFP-A05 · Testing

Use property-based thinking without libraries: generate 1,000 random claims and check invariants of a pure function
`settle(claim, payment)` (paid never exceeds billed, balance never negative, status Paid iff balance == 0). Show how a stateful
class version is harder to check (needs reset between cases).

```python
import random
random.seed(7)

def settle(claim, payment):
    paid = min(claim["paid"] + payment, claim["billed"])
    balance = round(claim["billed"] - paid, 2)
    return {**claim, "paid": paid, "balance": balance, "status": "Paid" if balance == 0 else "Partial"}

for _ in range(1000):
    billed = round(random.uniform(10, 10_000), 2)
    claim = {"billed": billed, "paid": round(random.uniform(0, billed), 2)}
    r = settle(claim, round(random.uniform(0, 12_000), 2))
    assert r["paid"] <= r["billed"]
    assert r["balance"] >= 0
    assert (r["status"] == "Paid") == (r["balance"] == 0)
print("1000 random cases passed")
```

Output:

```text
1000 random cases passed
```

### OOPFP-A06 · Concurrency friendliness

Explain why pure functions are safe to run in parallel: compute copays for all encounters with `concurrent.futures
.ThreadPoolExecutor.map` using a pure function, then show a race-prone class that increments a shared counter from threads
(protect it with a Lock to fix).

```python
import threading
from concurrent.futures import ThreadPoolExecutor
from amerimed import ENCOUNTERS

def copay(e):
    return round((e["charge"] or 0) * 0.2, 2)

with ThreadPoolExecutor(4) as pool:
    print(list(pool.map(copay, ENCOUNTERS)))

class Stats:
    def __init__(self):
        self.count = 0
        self.lock = threading.Lock()

    def add(self):
        with self.lock:  # without the lock, read-modify-write can interleave
            self.count += 1

s = Stats()
threads = [threading.Thread(target=lambda: [s.add() for _ in range(10_000)]) for _ in range(4)]
for t in threads:
    t.start()
for t in threads:
    t.join()
print(s.count)
```

Output:

```text
[36.0, 1080.0, 250.1, 64.0, 1780.0, 30.0, 420.0, 42.0, 196.0, 0.0]
40000
```

### OOPFP-A07 · Monads lite

Implement a minimal `Result` type (Ok/Err) to chain validations without exceptions: `parse_id -> find_patient ->
check_insurance`, where any step can fail. Use a `bind` method and run it for ids `"101"`, `"x"`, `"999"`, `"108"` (Self-Pay
-> error).

```python
from dataclasses import dataclass
from amerimed import PATIENTS

@dataclass(frozen=True)
class Result:
    value: object = None
    error: str | None = None

    def bind(self, fn):
        return self if self.error else fn(self.value)

def parse_id(text):
    return Result(int(text)) if text.isdigit() else Result(error=f"bad id {text!r}")

def find_patient(pid):
    p = next((x for x in PATIENTS if x["patient_id"] == pid), None)
    return Result(p) if p else Result(error=f"patient {pid} not found")

def check_insurance(p):
    return Result(error=f"{p['name']} is Self-Pay") if p["insurance"] == "Self-Pay" else Result(p["name"])

for raw in ("101", "x", "999", "108"):
    r = parse_id(raw).bind(find_patient).bind(check_insurance)
    print(raw, "->", r.error or f"ok: {r.value}")
```

Output:

```text
101 -> ok: Maria Lopez
x -> bad id 'x'
999 -> patient 999 not found
108 -> Michael Brown is Self-Pay
```

### OOPFP-A08 · Memoization

Pure functions can be cached safely. Cache an "expensive" risk score `risk(pid)` with `functools.lru_cache` and show the speed
of repeated calls; then show why caching a METHOD that depends on mutable `self` state can return stale results.

```python
from functools import lru_cache
from amerimed import ENCOUNTERS
calls = 0

@lru_cache(maxsize=None)
def risk(pid):
    nonlocal calls
    calls += 1
    return sum(1 for e in ENCOUNTERS if e["patient_id"] == pid and e["type"] == "Emergency")

for _ in range(3):
    [risk(p) for p in (101, 102, 103)]
print("computed", calls, "times for 9 calls")

class Chart:
    def __init__(self):
        self.visits = 1

    @lru_cache(maxsize=None)
    def score(self):
        return self.visits * 10

c = Chart()
print(c.score())
c.visits = 5
print(c.score(), "<- stale: cache ignores the changed state")
```

Output:

```text
computed 3 times for 9 calls
10
10 <- stale: cache ignores the changed state
```

### OOPFP-A09 · Point-free pipelines

Build a reusable report pipeline from small functions using `operator.itemgetter`, `functools.partial`, `map`, `filter`, and
`sorted`, with NO explicit loops or lambdas: names of patients with Paid claims, sorted.

```python
from functools import partial
from itertools import compress
from operator import eq, itemgetter
from amerimed import CLAIMS, ENCOUNTERS, PATIENTS
enc_pid = dict(map(itemgetter("encounter_id", "patient_id"), ENCOUNTERS))
names = dict(map(itemgetter("patient_id", "name"), PATIENTS))
is_paid_mask = map(partial(eq, "Paid"), map(itemgetter("status"), CLAIMS))
paid_encounters = compress(map(itemgetter("encounter_id"), CLAIMS), is_paid_mask)
print(sorted(set(map(names.get, map(enc_pid.get, paid_encounters)))))
```

Output:

```text
['David Wilson', 'Emily Davis', 'James Carter', 'Maria Lopez']
```

### OOPFP-A10 · Hybrid design

Design a hybrid: immutable dataclasses for data (`Encounter`, `Claim`), a small stateful `Hospital` object only where state is
essential (bed occupancy), and pure functions for every calculation (revenue, denial rate). Show a short scenario using all
three parts.

```python
from dataclasses import dataclass
from amerimed import CLAIMS

@dataclass(frozen=True)
class Claim:
    claim_id: str
    billed: float
    paid: float
    status: str

def revenue(claims):
    return round(sum(c.paid for c in claims), 2)

def denial_rate(claims):
    return round(sum(c.status == "Denied" for c in claims) / len(claims), 3)

class Hospital:
    def __init__(self, beds):
        self.free = beds

    def admit(self):
        if not self.free:
            raise RuntimeError("full")
        self.free -= 1

claims = [Claim(c["claim_id"], c["billed"], c["paid"], c["status"]) for c in CLAIMS]
h = Hospital(2)
h.admit()
print(revenue(claims), denial_rate(claims), h.free)
```

Output:

```text
7060.0 0.25 1
```

### OOPFP-A11 · Refactoring

Refactor an imperative, stateful function (given) that computes "average charge per encounter type, ignoring None, rounded"
into a pure functional version. Keep the original, run both on ENCOUNTERS, and assert they match.

```python
from statistics import mean
from amerimed import ENCOUNTERS

def imperative(encounters):
    sums, counts = {}, {}
    for e in encounters:
        if e["charge"] is None:
            continue
        t = e["type"]
        sums[t] = sums.get(t, 0) + e["charge"]
        counts[t] = counts.get(t, 0) + 1
    result = {}
    for t in sums:
        result[t] = round(sums[t] / counts[t], 2)
    return result

def functional(encounters):
    valid = [e for e in encounters if e["charge"] is not None]
    types = {e["type"] for e in valid}
    return {t: round(mean(e["charge"] for e in valid if e["type"] == t), 2) for t in types}

assert imperative(ENCOUNTERS) == functional(ENCOUNTERS)
print(functional(ENCOUNTERS))
```

Output:

```text
{'Inpatient': 7150.0, 'Emergency': 1443.5, 'Outpatient': 215.0}
```

### OOPFP-A12 · Dependency injection

Make code testable in both styles by injecting dependencies: an OOP `ReminderService(clock, sender)` and a functional
`send_reminders(encounters, now, send)`. Test both with a fake clock and a fake sender that records messages.

```python
from datetime import date
from amerimed import ENCOUNTERS

def due(encounters, now):
    return [e for e in encounters if e["status"] == "Open" and (now - date.fromisoformat(e["date"])).days > 14]

class ReminderService:
    def __init__(self, clock, sender):
        self.clock, self.sender = clock, sender

    def run(self, encounters):
        for e in due(encounters, self.clock()):
            self.sender(f"reminder for encounter {e['encounter_id']}")

def send_reminders(encounters, now, send):
    for e in due(encounters, now):
        send(f"reminder for encounter {e['encounter_id']}")

sent_a, sent_b = [], []
ReminderService(lambda: date(2024, 4, 1), sent_a.append).run(ENCOUNTERS)
send_reminders(ENCOUNTERS, date(2024, 4, 1), sent_b.append)
print(sent_a == sent_b, sent_a)
```

Output:

```text
True ['reminder for encounter 1005', 'reminder for encounter 1008']
```

### OOPFP-A13 · State machines

Model encounter status transitions as data (a dict of allowed transitions) with a pure `transition(state, event)` function, and
reduce a list of events over it. Compare with a class holding state. Invalid events should return the state unchanged plus an
error list.

```python
from functools import reduce
TRANSITIONS = {("Scheduled", "check_in"): "CheckedIn", ("CheckedIn", "start"): "InProgress",
               ("InProgress", "finish"): "Completed", ("Scheduled", "cancel"): "Cancelled",
               ("CheckedIn", "cancel"): "Cancelled"}

def transition(acc, event):
    state, errors = acc
    nxt = TRANSITIONS.get((state, event))
    return (nxt, errors) if nxt else (state, errors + [f"{event} not allowed in {state}"])

events = ["check_in", "finish", "start", "finish", "cancel"]
print(reduce(transition, events, ("Scheduled", [])))

class Encounter:
    def __init__(self):
        self.state, self.errors = "Scheduled", []

    def handle(self, event):
        self.state, self.errors = transition((self.state, self.errors), event)

e = Encounter()
for ev in events:
    e.handle(ev)
print(e.state, len(e.errors))
```

Output:

```text
('Completed', ['finish not allowed in CheckedIn', 'cancel not allowed in Completed'])
Completed 2
```

### OOPFP-A14 · Generators as functional streams

Process a (simulated) infinite stream of monitor readings functionally with generators: `readings()` yields heart rates forever
(cycle through VITALS values, None skipped), `windows(stream, n)` yields rolling windows, `alerts(windows)` yields a message when
the window average exceeds 85. Take the first 3 alerts with `itertools.islice`. Then write the same as a stateful `Monitor`
class with `feed(hr)` returning an alert or None.

```python
from collections import deque
from itertools import cycle, islice
from amerimed import VITALS

def readings():
    for hr in cycle(v["heart_rate"] for v in VITALS):
        if hr is not None:
            yield hr

def windows(stream, n):
    win = deque(maxlen=n)
    for x in stream:
        win.append(x)
        if len(win) == n:
            yield tuple(win)

def alerts(wins):
    for w in wins:
        if sum(w) / len(w) > 85:
            yield f"avg {sum(w) / len(w):.1f} over {w}"

print(list(islice(alerts(windows(readings(), 3)), 3)))

class Monitor:
    def __init__(self, n):
        self.win = deque(maxlen=n)

    def feed(self, hr):
        self.win.append(hr)
        if len(self.win) == self.win.maxlen and sum(self.win) / len(self.win) > 85:
            return f"avg {sum(self.win) / len(self.win):.1f} over {tuple(self.win)}"
        return None

m, found = Monitor(3), []
for hr in readings():
    if (a := m.feed(hr)) is not None:
        found.append(a)
    if len(found) == 3:
        break
print(found == list(islice(alerts(windows(readings(), 3)), 3)))
```

Output:

```text
['avg 88.0 over (72, 88, 104)', 'avg 87.3 over (88, 104, 70)', 'avg 88.0 over (72, 88, 104)']
True
```

### OOPFP-A15 · Performance trade-offs

Compare performance of three styles for summing paid amounts of Paid claims over 200,000 generated claims: OOP (objects with
methods), functional (`sum` + generator), and imperative loop. Print which was fastest (varies) and verify equal results.

```python
import random
import timeit
random.seed(1)
rows = [{"paid": round(random.uniform(0, 1000), 2), "status": random.choice(["Paid", "Denied"])} for _ in range(200_000)]

class Claim:
    __slots__ = ("paid", "status")

    def __init__(self, paid, status):
        self.paid, self.status = paid, status

    def paid_amount(self):
        return self.paid if self.status == "Paid" else 0

objs = [Claim(**r) for r in rows]

def oop():
    return round(sum(c.paid_amount() for c in objs), 2)

def functional():
    return round(sum(r["paid"] for r in rows if r["status"] == "Paid"), 2)

def imperative():
    total = 0.0
    for r in rows:
        if r["status"] == "Paid":
            total += r["paid"]
    return round(total, 2)

assert oop() == functional() == imperative()
t = {f.__name__: round(timeit.timeit(f, number=3), 3) for f in (oop, functional, imperative)}
print("results equal; seconds for 3 runs (varies by machine):", sorted(t))
```

Output:

```text
results equal; seconds for 3 runs (varies by machine): ['functional', 'imperative', 'oop']
```

## Expert

### OOPFP-E01 · Same problem, two styles (billing engine)

Implement the same claim-payment calculation twice and prove both give identical results:
(a) **OOP**: a `BillingEngine` with registered rule objects, each having `applies(claim)` and `apply(amount, claim)`;
(b) **functional**: a pure `calculate(claim, rules)` where rules are `(predicate, transform)` function pairs combined
with `functools.reduce`. Rules: Medicare pays 80%; Aetna pays 90%; Cigna and Medicaid pay 85%; Denied claims pay 0;
anything billed over 5,000 has a 2% processing fee taken off **after** the payer rate. Round to cents at the end.

Acceptance checks:

```python
from amerimed import CLAIMS
oop = {c["claim_id"]: BillingEngine.default().calculate(c) for c in CLAIMS}
fp = {c["claim_id"]: calculate(c, RULES) for c in CLAIMS}
assert oop == fp
assert oop["C-5001"] == 144.0 and oop["C-5003"] == 0.0 and oop["C-5002"] == 4762.8 and oop["C-5005"] == 7413.7
```

```python
from functools import reduce
from amerimed import CLAIMS

RATES = {"Medicare": 0.80, "Aetna": 0.90, "Cigna": 0.85, "Medicaid": 0.85}

# (a) OOP: rules are objects with state-free behaviour, the engine owns the list
class RateRule:
    def applies(self, claim):
        return claim["payer"] in RATES

    def apply(self, amount, claim):
        return amount * RATES[claim["payer"]]

class DeniedRule:
    def applies(self, claim):
        return claim["status"] == "Denied"

    def apply(self, amount, claim):
        return 0.0

class LargeClaimFee:
    def applies(self, claim):
        return claim["billed"] > 5000

    def apply(self, amount, claim):
        return amount * 0.98

class BillingEngine:
    def __init__(self):
        self.rules = []

    def register(self, rule):
        self.rules.append(rule)
        return self

    @classmethod
    def default(cls):
        return cls().register(RateRule()).register(DeniedRule()).register(LargeClaimFee())

    def calculate(self, claim):
        amount = claim["billed"]
        for rule in self.rules:
            if rule.applies(claim):
                amount = rule.apply(amount, claim)
        return round(amount, 2)

# (b) functional: data in, data out
RULES = [
    (lambda c: c["payer"] in RATES, lambda amt, c: amt * RATES[c["payer"]]),
    (lambda c: c["status"] == "Denied", lambda amt, c: 0.0),
    (lambda c: c["billed"] > 5000, lambda amt, c: amt * 0.98),
]

def calculate(claim, rules):
    return round(reduce(lambda amt, rule: rule[1](amt, claim) if rule[0](claim) else amt, rules, claim["billed"]), 2)

oop = {c["claim_id"]: BillingEngine.default().calculate(c) for c in CLAIMS}
fp = {c["claim_id"]: calculate(c, RULES) for c in CLAIMS}
print(oop)
assert oop == fp
assert oop["C-5001"] == 144.0 and oop["C-5003"] == 0.0 and oop["C-5002"] == 4762.8 and oop["C-5005"] == 7413.7
```

Output:

```text
{'C-5001': 144.0, 'C-5002': 4762.8, 'C-5003': 0.0, 'C-5004': 256.0, 'C-5005': 7413.7, 'C-5006': 135.0, 'C-5007': 1680.0, 'C-5008': 0.0}
```

### OOPFP-E02 · Immutability (frozen dataclasses and replace)

Rewrite an encounter update flow without mutation: `Encounter` is a `@dataclass(frozen=True)`. Write pure functions
`close(enc, charge)`, `reassign(enc, provider_id)` and `apply_all(enc, *steps)` that return **new** objects using
`dataclasses.replace`. Show that the original is unchanged, that frozen instances are hashable and usable as set
members, and that attempting `enc.status = "Closed"` raises `dataclasses.FrozenInstanceError`.

Acceptance checks:

```python
from amerimed import ENCOUNTERS
e = Encounter(**ENCOUNTERS[7])                     # 1008, Open
done = apply_all(e, lambda x: reassign(x, 3), lambda x: close(x, 250.0))
assert (done.status, done.provider_id, done.charge) == ("Closed", 3, 250.0)
assert (e.status, e.provider_id, e.charge) == ("Open", 2, 210.0)
assert len({e, Encounter(**ENCOUNTERS[7]), done}) == 2
try:
    e.status = "Closed"; raise AssertionError
except dataclasses.FrozenInstanceError:
    pass
try:
    close(done, 10.0); raise AssertionError
except ValueError:
    pass
```

```python
import dataclasses
from dataclasses import dataclass, replace
from functools import reduce
from amerimed import ENCOUNTERS

@dataclass(frozen=True)
class Encounter:
    encounter_id: int
    patient_id: int
    provider_id: int
    date: str
    type: str
    status: str
    charge: float | None

def close(enc, charge):
    if enc.status == "Closed":
        raise ValueError(f"{enc.encounter_id} is already closed")
    return replace(enc, status="Closed", charge=charge)

def reassign(enc, provider_id):
    return replace(enc, provider_id=provider_id)

def apply_all(enc, *steps):
    return reduce(lambda acc, step: step(acc), steps, enc)

e = Encounter(**ENCOUNTERS[7])
done = apply_all(e, lambda x: reassign(x, 3), lambda x: close(x, 250.0))
assert (done.status, done.provider_id, done.charge) == ("Closed", 3, 250.0)
assert (e.status, e.provider_id, e.charge) == ("Open", 2, 210.0)
assert len({e, Encounter(**ENCOUNTERS[7]), done}) == 2
try:
    e.status = "Closed"
    raise AssertionError
except dataclasses.FrozenInstanceError as err:
    print("FrozenInstanceError:", err)
try:
    close(done, 10.0)
    raise AssertionError
except ValueError as err:
    print("ValueError:", err)
print(done)
```

Output:

```text
FrozenInstanceError: cannot assign to field 'status'
ValueError: 1008 is already closed
_.<locals>.Encounter(encounter_id=1008, patient_id=107, provider_id=3, date='2024-03-07', type='Outpatient', status='Closed', charge=250.0)
```

### OOPFP-E03 · Higher-order functions (pipelines)

Write `pipeline(*steps)` that composes functions left to right, and small reusable step factories: `where(pred)`,
`select(*fields)`, `sort_by(field, reverse=False)`, `take(n)` and `add_field(name, fn)`. Each step takes and returns a
list of dicts and must not mutate its input. Use them to answer: "top 3 closed encounters by charge, with patient
name, showing id, name and charge".

Acceptance checks:

```python
from amerimed import ENCOUNTERS, PATIENTS
names = {p["patient_id"]: p["name"] for p in PATIENTS}
top = pipeline(where(lambda e: e["status"] == "Closed"), add_field("name", lambda e: names[e["patient_id"]]),
               sort_by("charge", reverse=True), take(3), select("encounter_id", "name", "charge"))
assert top(ENCOUNTERS) == [{"encounter_id": 1002, "name": "James Carter", "charge": 5400.0},
                           {"encounter_id": 1007, "name": "David Wilson", "charge": 2100.0},
                           {"encounter_id": 1003, "name": "Aisha Khan", "charge": 1250.5}]
assert "name" not in ENCOUNTERS[0]
assert pipeline()(ENCOUNTERS) == ENCOUNTERS
```

```python
from functools import reduce
from amerimed import ENCOUNTERS, PATIENTS

def pipeline(*steps):
    return lambda rows: reduce(lambda acc, step: step(acc), steps, rows)

def where(pred):
    return lambda rows: [r for r in rows if pred(r)]

def select(*fields):
    return lambda rows: [{f: r[f] for f in fields} for r in rows]

def sort_by(field, reverse=False):
    return lambda rows: sorted(rows, key=lambda r: r[field], reverse=reverse)

def take(n):
    return lambda rows: rows[:n]

def add_field(name, fn):
    return lambda rows: [{**r, name: fn(r)} for r in rows]  # new dicts, input untouched

names = {p["patient_id"]: p["name"] for p in PATIENTS}
top = pipeline(where(lambda e: e["status"] == "Closed"), add_field("name", lambda e: names[e["patient_id"]]),
               sort_by("charge", reverse=True), take(3), select("encounter_id", "name", "charge"))
result = top(ENCOUNTERS)
for r in result:
    print(r)
assert result == [{"encounter_id": 1002, "name": "James Carter", "charge": 5400.0},
                  {"encounter_id": 1007, "name": "David Wilson", "charge": 2100.0},
                  {"encounter_id": 1003, "name": "Aisha Khan", "charge": 1250.5}]
assert "name" not in ENCOUNTERS[0]
assert pipeline()(ENCOUNTERS) == ENCOUNTERS
```

Output:

```text
{'encounter_id': 1002, 'name': 'James Carter', 'charge': 5400.0}
{'encounter_id': 1007, 'name': 'David Wilson', 'charge': 2100.0}
{'encounter_id': 1003, 'name': 'Aisha Khan', 'charge': 1250.5}
```

### OOPFP-E04 · Testing each style (side effects at the edges)

"Functional core, imperative shell": write a **pure** `plan_reminders(patients, encounters, today)` that returns a
list of `(patient_id, channel, message)` for patients not seen in the last 60 days (channel: email if present, else SMS
if phone present, else `"letter"`), and an impure shell `send_reminders(plan, senders)` that performs I/O through
injected sender functions and returns counts. Test the core with plain asserts (no mocks) and the shell with fake
senders.

Acceptance checks:

```python
from amerimed import PATIENTS, ENCOUNTERS
plan = plan_reminders(PATIENTS, ENCOUNTERS, "2024-04-15")
assert plan == [(101, "email", "Maria Lopez, it has been 73 days since your last visit."),
                (104, "sms", "Robert Chen, it has been 64 days since your last visit."),
                (108, "email", "Michael Brown, it has been a long time since your last visit.")]
sent = []
counts = send_reminders(plan, {"email": lambda to, m: sent.append(to), "sms": lambda to, m: None, "letter": lambda to, m: None})
assert counts == {"email": 2, "sms": 1} and len(sent) == 2
```

```python
from datetime import date
from amerimed import PATIENTS, ENCOUNTERS

def plan_reminders(patients, encounters, today):  # pure: no I/O, no clock, no globals
    today = date.fromisoformat(today)
    last = {}
    for e in encounters:
        last[e["patient_id"]] = max(last.get(e["patient_id"], ""), e["date"])
    plan = []
    for p in patients:
        seen = last.get(p["patient_id"])
        days = (today - date.fromisoformat(seen)).days if seen else None
        if days is not None and days <= 60:
            continue
        channel = "email" if p["email"] else "sms" if p["phone"] else "letter"
        when = f"{days} days" if days is not None else "a long time"
        plan.append((p["patient_id"], channel, f"{p['name']}, it has been {when} since your last visit."))
    return plan

def send_reminders(plan, senders):  # imperative shell: all side effects live here
    counts = {}
    patients = {p["patient_id"]: p for p in PATIENTS}
    for pid, channel, message in plan:
        to = patients[pid]["email"] if channel == "email" else patients[pid]["phone"]
        senders[channel](to, message)
        counts[channel] = counts.get(channel, 0) + 1
    return counts

plan = plan_reminders(PATIENTS, ENCOUNTERS, "2024-04-15")
for p in plan:
    print(p)
sent = []
counts = send_reminders(plan, {"email": lambda to, m: sent.append(to), "sms": lambda to, m: None,
                               "letter": lambda to, m: None})
print(counts)
assert plan == [(101, "email", "Maria Lopez, it has been 73 days since your last visit."),
                (104, "sms", "Robert Chen, it has been 64 days since your last visit."),
                (108, "email", "Michael Brown, it has been a long time since your last visit.")]
assert counts == {"email": 2, "sms": 1} and len(sent) == 2
```

Output:

```text
(101, 'email', 'Maria Lopez, it has been 73 days since your last visit.')
(104, 'sms', 'Robert Chen, it has been 64 days since your last visit.')
(108, 'email', 'Michael Brown, it has been a long time since your last visit.')
{'email': 2, 'sms': 1}
```

### OOPFP-E05 · OOP vs functional (event sourcing)

Model a patient account two ways. **Event sourcing (functional):** the account state is never stored, only derived:
`balance = fold(apply_event, events, initial)` where `apply_event(state, event)` is pure and returns a new state dict.
Events: `charged`, `paid`, `adjusted`, `refunded`. Write `state_at(events, when)` to answer "what was the balance on a
given date" and `replay_with_fix(events, bad_id, corrected)` that fixes a wrong past event and recomputes. Compare with a
mutable `Account` class that cannot answer the historical question.

Acceptance checks:

```python
events = [("e1", "2024-01-05", "charged", 180.0), ("e2", "2024-02-02", "charged", 320.0),
          ("e3", "2024-02-20", "paid", 144.0), ("e4", "2024-03-10", "paid", 256.0), ("e5", "2024-03-15", "adjusted", -20.0)]
assert state_at(events, "2024-12-31") == {"balance": 80.0, "charged": 500.0, "paid": 400.0, "events": 5}
assert state_at(events, "2024-02-28")["balance"] == 356.0
fixed = replay_with_fix(events, "e3", ("e3", "2024-02-20", "paid", 154.0))
assert state_at(fixed, "2024-12-31")["balance"] == 70.0 and events[2][3] == 144.0
acct = Account(); [acct.apply(*e[2:]) for e in events]
assert acct.balance == 80.0
```

```python
from functools import reduce

INITIAL = {"balance": 0.0, "charged": 0.0, "paid": 0.0, "events": 0}

def apply_event(state, event):
    _, _, kind, amount = event
    new = {**state, "events": state["events"] + 1}
    if kind == "charged":
        new.update(balance=state["balance"] + amount, charged=state["charged"] + amount)
    elif kind == "paid":
        new.update(balance=state["balance"] - amount, paid=state["paid"] + amount)
    elif kind == "refunded":
        new.update(balance=state["balance"] + amount, paid=state["paid"] - amount)
    elif kind == "adjusted":
        new.update(balance=state["balance"] + amount)
    return new

def state_at(events, when):
    upto = [e for e in sorted(events, key=lambda e: e[1]) if e[1] <= when]
    return reduce(apply_event, upto, INITIAL)

def replay_with_fix(events, bad_id, corrected):
    return [corrected if e[0] == bad_id else e for e in events]

class Account:  # mutable: only knows "now"
    def __init__(self):
        self.balance = 0.0

    def apply(self, kind, amount):
        self.balance += {"charged": amount, "paid": -amount, "refunded": amount, "adjusted": amount}[kind]

events = [("e1", "2024-01-05", "charged", 180.0), ("e2", "2024-02-02", "charged", 320.0),
          ("e3", "2024-02-20", "paid", 144.0), ("e4", "2024-03-10", "paid", 256.0),
          ("e5", "2024-03-15", "adjusted", -20.0)]
assert state_at(events, "2024-12-31") == {"balance": 80.0, "charged": 500.0, "paid": 400.0, "events": 5}
assert state_at(events, "2024-02-28")["balance"] == 356.0
fixed = replay_with_fix(events, "e3", ("e3", "2024-02-20", "paid", 154.0))
assert state_at(fixed, "2024-12-31")["balance"] == 70.0 and events[2][3] == 144.0
acct = Account()
for e in events:
    acct.apply(*e[2:])
assert acct.balance == 80.0
for d in ("2024-01-31", "2024-02-28", "2024-03-31"):
    print(d, state_at(events, d))
```

Output:

```text
2024-01-31 {'balance': 180.0, 'charged': 180.0, 'paid': 0.0, 'events': 1}
2024-02-28 {'balance': 356.0, 'charged': 500.0, 'paid': 144.0, 'events': 3}
2024-03-31 {'balance': 80.0, 'charged': 500.0, 'paid': 400.0, 'events': 5}
```
