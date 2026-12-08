# 22 · Lambda Functions — instructor solutions

[Instructor index](README.md) · [Student questions](../questions/22_lambda.md) · Source: [22_lambda.py](22_lambda.py)

Reference answers only: any answer that produces the same result is acceptable. Output shown is from an actual run against `amerimed.py`.

## Beginner

### LAM-B01 · Lambda vs normal function

Write `def double_dose(mg): return mg * 2` and the same as a lambda `double = lambda mg: mg * 2`. Call both with 250.

```python
def double_dose(mg):
    return mg * 2

double = lambda mg: mg * 2  # noqa: E731
print(double_dose(250), double(250))
```

Output:

```text
500 500
```

### LAM-B02 · Lambda vs normal function

Write a lambda with two parameters `bmi = lambda kg, m: round(kg / m ** 2, 1)` and call it for 82 kg, 1.78 m.

```python
bmi = lambda kg, m: round(kg / m ** 2, 1)  # noqa: E731
print(bmi(82, 1.78))
```

Output:

```text
25.9
```

### LAM-B03 · Lambda with if-else

Write `label = lambda t: "fever" if t >= 100.4 else "normal"` and apply it to 98.6 and 101.3.

```python
label = lambda t: "fever" if t >= 100.4 else "normal"  # noqa: E731
print(label(98.6), label(101.3))
```

Output:

```text
normal fever
```

### LAM-B04 · Lambda with map

Use `map` with a lambda to convert the temperatures in VITALS to Celsius (1 decimal).

```python
from amerimed import VITALS
print(list(map(lambda v: round((v["temp_f"] - 32) * 5 / 9, 1), VITALS)))
```

Output:

```text
[37.0, 37.3, 38.5, 36.9, 37.2, 36.8, 37.7, 37.1]
```

### LAM-B05 · Lambda with map

Use `map` with a lambda to get the upper-case names of all patients.

```python
from amerimed import PATIENTS
print(list(map(lambda p: p["name"].upper(), PATIENTS)))
```

Output:

```text
['MARIA LOPEZ', 'JAMES CARTER', 'AISHA KHAN', 'ROBERT CHEN', 'EMILY DAVIS', 'DAVID WILSON', 'SOFIA ROSSI', 'MICHAEL BROWN']
```

### LAM-B06 · Lambda with filter

Use `filter` with a lambda to get the claims with status `"Paid"` and print their ids.

```python
from amerimed import CLAIMS
print([c["claim_id"] for c in filter(lambda c: c["status"] == "Paid", CLAIMS)])
```

Output:

```text
['C-5001', 'C-5002', 'C-5004', 'C-5006', 'C-5007']
```

### LAM-B07 · Lambda with filter

Use `filter` to keep only even patient ids from 101-108.

```python
print(list(filter(lambda n: n % 2 == 0, range(101, 109))))
```

Output:

```text
[102, 104, 106, 108]
```

### LAM-B08 · Lambda with reduce

Use `functools.reduce` with a lambda to compute the total billed amount of all claims.

```python
from functools import reduce
from amerimed import CLAIMS
print(reduce(lambda total, c: total + c["billed"], CLAIMS, 0))
```

Output:

```text
19280.5
```

### LAM-B09 · Lambda with reduce

Use `reduce` with a lambda to find the largest systolic reading (without `max`).

```python
from functools import reduce
from amerimed import VITALS
print(reduce(lambda a, b: a if a > b else b, (v["systolic"] for v in VITALS)))
```

Output:

```text
165
```

### LAM-B10 · Lambda as sort key

Sort PATIENTS by date of birth with `sorted(..., key=lambda p: p["dob"])` and print the names.

```python
from amerimed import PATIENTS
print([p["name"] for p in sorted(PATIENTS, key=lambda p: p["dob"])])
```

Output:

```text
['David Wilson', 'James Carter', 'Michael Brown', 'Robert Chen', 'Maria Lopez', 'Sofia Rossi', 'Aisha Khan', 'Emily Davis']
```

### LAM-B11 · Lambda as sort key

Sort CLAIMS by paid amount descending using a lambda key and `reverse=True`.

```python
from amerimed import CLAIMS
print([(c["claim_id"], c["paid"]) for c in sorted(CLAIMS, key=lambda c: c["paid"], reverse=True)])
```

Output:

```text
[('C-5002', 4860.0), ('C-5007', 1680.0), ('C-5004', 256.0), ('C-5001', 144.0), ('C-5006', 120.0), ('C-5003', 0.0), ('C-5005', 0.0), ('C-5008', 0.0)]
```

### LAM-B12 · Lambda with max/min

Use `max` and `min` with a lambda key to find the most and least expensive encounters (skip None charges).

```python
from amerimed import ENCOUNTERS
valid = [e for e in ENCOUNTERS if e["charge"] is not None]
print(max(valid, key=lambda e: e["charge"])["encounter_id"], min(valid, key=lambda e: e["charge"])["encounter_id"])
```

Output:

```text
1005 1006
```

### LAM-B13 · Immediately invoked lambda

Call a lambda immediately: `(lambda a, b: a + b)(180, 320)`.

```python
print((lambda a, b: a + b)(180, 320))
```

Output:

```text
500
```

### LAM-B14 · Lambda with default arguments

Write `copay = lambda charge, rate=0.2: round(charge * rate, 2)` and call it with and without the rate.

```python
copay = lambda charge, rate=0.2: round(charge * rate, 2)  # noqa: E731
print(copay(180), copay(180, 0.1))
```

Output:

```text
36.0 18.0
```

### LAM-B15 · Lambda vs normal function

Print `type()` and `__name__` of a lambda and a normal function, and explain in a comment why named functions are better
for debugging.

```python
f = lambda x: x  # noqa: E731

def g(x):
    return x

print(type(f).__name__, f.__name__, g.__name__)  # tracebacks show '<lambda>' instead of a useful name
```

Output:

```text
function <lambda> g
```

## Intermediate

### LAM-I01 · Lambda with map (multiple iterables)

Use `map` with a lambda and TWO lists to compute balances: `billed = [...]`, `paid = [...]` from CLAIMS.

```python
from amerimed import CLAIMS
billed = [c["billed"] for c in CLAIMS]
paid = [c["paid"] for c in CLAIMS]
print(list(map(lambda b, p: round(b - p, 2), billed, paid)))
```

Output:

```text
[36.0, 540.0, 1250.5, 64.0, 8900.0, 30.0, 420.0, 980.0]
```

### LAM-I02 · Lambda with map (multiple iterables)

Use `map` with three lists (drug, dose, days) to build label strings `"Metformin 500mg x90"`.

```python
from amerimed import PRESCRIPTIONS
drugs = [r["drug"] for r in PRESCRIPTIONS]
doses = [r["dose_mg"] for r in PRESCRIPTIONS]
days = [r["days"] for r in PRESCRIPTIONS]
print(list(map(lambda d, mg, n: f"{d} {mg}mg x{n}", drugs, doses, days)))
```

Output:

```text
['Metformin 500mg x90', 'Atorvastatin 20mg x30', 'Lisinopril 10mg x30', 'Ibuprofen 400mg x10', 'Warfarin 5mg x60', 'Amoxicillin 500mg x7', 'Lisinopril 10mg x90']
```

### LAM-I03 · Lambda with if-else

Use a nested conditional inside a lambda to classify blood pressure into Normal/Elevated/High and map it over VITALS.

```python
from amerimed import VITALS
classify = lambda s: "High" if s >= 140 else "Elevated" if s >= 120 else "Normal"  # noqa: E731
print(list(map(lambda v: (v["patient_id"], classify(v["systolic"])), VITALS)))
```

Output:

```text
[(101, 'Elevated'), (102, 'High'), (103, 'Normal'), (101, 'Elevated'), (104, 'High'), (105, 'Normal'), (106, 'High'), (107, 'Elevated')]
```

### LAM-I04 · Lambda as sort key

Sort ENCOUNTERS by (type, charge desc) with a lambda returning a tuple; None charges go last within each type.

```python
from amerimed import ENCOUNTERS
ordered = sorted(ENCOUNTERS, key=lambda e: (e["type"], e["charge"] is None, -(e["charge"] or 0)))
print([(e["type"], e["charge"]) for e in ordered])
```

Output:

```text
[('Emergency', 2100.0), ('Emergency', 1250.5), ('Emergency', 980.0), ('Inpatient', 8900.0), ('Inpatient', 5400.0), ('Outpatient', 320.0), ('Outpatient', 210.0), ('Outpatient', 180.0), ('Outpatient', 150.0), ('Outpatient', None)]
```

### LAM-I05 · Lambda with filter

Combine `filter` and `map`: names of patients born before 1980 who have an email.

```python
from amerimed import PATIENTS
print(list(map(lambda p: p["name"], filter(lambda p: p["dob"] < "1980" and p["email"], PATIENTS))))
```

Output:

```text
['James Carter', 'David Wilson', 'Michael Brown']
```

### LAM-I06 · Lambda with reduce

Use `reduce` with a lambda to build a dict of `{payer: total_paid}` from CLAIMS (start with `{}` and return a new dict each step).

```python
from functools import reduce
from amerimed import CLAIMS
totals = reduce(lambda acc, c: {**acc, c["payer"]: acc.get(c["payer"], 0) + c["paid"]}, CLAIMS, {})
print(totals)
```

Output:

```text
{'Medicare': 2080.0, 'Aetna': 4980.0, 'Cigna': 0.0, 'Medicaid': 0.0}
```

### LAM-I07 · Lambda with reduce

Use `reduce` to flatten a list of drug lists `[["Metformin"], ["Atorvastatin", "Lisinopril"], ["Warfarin"]]` into one list.

```python
from functools import reduce
print(reduce(lambda acc, lst: acc + lst, [["Metformin"], ["Atorvastatin", "Lisinopril"], ["Warfarin"]], []))
```

Output:

```text
['Metformin', 'Atorvastatin', 'Lisinopril', 'Warfarin']
```

### LAM-I08 · Lambdas in data structures

Store lambdas in a dict to define unit conversions (`"lb->kg"`, `"in->cm"`, `"F->C"`) and convert a list of
`(value, conversion)` pairs.

```python
conv = {"lb->kg": lambda x: round(x * 0.4536, 1), "in->cm": lambda x: round(x * 2.54, 1),
        "F->C": lambda x: round((x - 32) * 5 / 9, 1)}
print([conv[c](v) for v, c in [(150, "lb->kg"), (65, "in->cm"), (101.3, "F->C")]])
```

Output:

```text
[68.0, 165.1, 38.5]
```

### LAM-I09 · Lambda returning lambda

Write `make_discount = lambda pct: lambda amount: round(amount * (1 - pct), 2)`; create a 10% and a 25% discount and apply them.

```python
make_discount = lambda pct: lambda amount: round(amount * (1 - pct), 2)  # noqa: E731
ten, quarter = make_discount(0.10), make_discount(0.25)
print(ten(5400), quarter(5400))
```

Output:

```text
4860.0 4050.0
```

### LAM-I10 · Lambda with operator module

Replace simple lambdas with `operator` functions: sort with `itemgetter("dob")`, sum with `operator.add`, and get two fields
with `itemgetter("name", "state")`.

```python
import operator
from functools import reduce
from operator import itemgetter
from amerimed import PATIENTS, PRESCRIPTIONS
print([p["name"] for p in sorted(PATIENTS, key=itemgetter("dob"))][:3])
print(reduce(operator.add, map(itemgetter("days"), PRESCRIPTIONS)))
print(list(map(itemgetter("name", "state"), PATIENTS[:2])))
```

Output:

```text
['David Wilson', 'James Carter', 'Michael Brown']
317
[('Maria Lopez', 'TX'), ('James Carter', 'NY')]
```

### LAM-I11 · Lambda with filter

Use `filter(None, values)` to drop falsy values from the list of patient emails, and compare with a lambda filter that only
drops None.

```python
from amerimed import PATIENTS
emails = [p["email"] for p in PATIENTS] + [""]
print(len(list(filter(None, emails))), len(list(filter(lambda e: e is not None, emails))))
```

Output:

```text
7 8
```

### LAM-I12 · Lambda as sort key

Group-then-sort: sort patients first by number of encounters (desc) then by name, using a lambda that looks up a counts dict.

```python
from amerimed import ENCOUNTERS, PATIENTS
counts = {}
for e in ENCOUNTERS:
    counts[e["patient_id"]] = counts.get(e["patient_id"], 0) + 1
print([(p["name"], counts.get(p["patient_id"], 0))
       for p in sorted(PATIENTS, key=lambda p: (-counts.get(p["patient_id"], 0), p["name"]))])
```

Output:

```text
[('Aisha Khan', 2), ('James Carter', 2), ('Maria Lopez', 2), ('David Wilson', 1), ('Emily Davis', 1), ('Robert Chen', 1), ('Sofia Rossi', 1), ('Michael Brown', 0)]
```

### LAM-I13 · Lambda vs comprehension

Write the same transformation (charges of Emergency encounters, doubled) with `map`+`filter`+lambda and with a list
comprehension; assert equal and say in a comment which is more readable.

```python
from amerimed import ENCOUNTERS
a = list(map(lambda e: e["charge"] * 2, filter(lambda e: e["type"] == "Emergency", ENCOUNTERS)))
b = [e["charge"] * 2 for e in ENCOUNTERS if e["type"] == "Emergency"]
print(a == b, b)  # the comprehension reads left-to-right and needs no lambdas
```

Output:

```text
True [2501.0, 4200.0, 1960.0]
```

### LAM-I14 · Lambda with if-else

Use a lambda with `and`/`or` short-circuit to return the phone, else the email, else `"no contact"` for each patient.

```python
from amerimed import PATIENTS
contact = lambda p: p["phone"] or p["email"] or "no contact"  # noqa: E731
print(list(map(contact, PATIENTS)))
```

Output:

```text
['512-555-0101', '212-555-0102', '312-555-0103', '415-555-0104', '713-555-0105', 'dwilson@example.com', '619-555-0107', '718-555-0108']
```

### LAM-I15 · Lambda with reduce

Use `reduce` to compose a list of string-cleaning lambdas (strip, collapse spaces, title) into one function and apply it.

```python
from functools import reduce
steps = [str.strip, lambda s: " ".join(s.split()), str.title]
clean = reduce(lambda f, g: lambda x: g(f(x)), steps)
print(clean("   maria    LOPEZ  "))
```

Output:

```text
Maria Lopez
```

## Advanced

### LAM-A01 · Lambda limitations

Show what lambdas cannot do: no statements (assignments, `try`, loops) — demonstrate with `compile` that `lambda x: y = x`
is a SyntaxError, then show the walrus workaround `lambda x: (y := x * 2) + y` and explain when to switch to `def`.

```python
try:
    compile("lambda x: y = x", "<demo>", "eval")
except SyntaxError as e:
    print("SyntaxError:", e.msg)
f = lambda x: (y := x * 2) + y  # noqa: E731
print(f(5))  # anything needing statements/error handling/docstrings deserves a named def
```

Output:

```text
SyntaxError: invalid syntax
20
```

### LAM-A02 · Closures in lambdas

Build a list of lambdas in a loop that each check whether a reading exceeds a different threshold `[120, 140, 160]`. Show the
late-binding bug and fix it with a default argument and with `functools.partial`.

```python
import operator
from functools import partial
limits = [120, 140, 160]
bad = [lambda x: x >= lim for lim in limits]
good = [lambda x, lim=lim: x >= lim for lim in limits]
part = [partial(operator.le, lim) for lim in limits]
print([f(150) for f in bad], [f(150) for f in good], [f(150) for f in part])
```

Output:

```text
[False, False, False] [True, True, False] [True, True, False]
```

### LAM-A03 · Lambda with reduce

Use `reduce` with a lambda to compute running statistics (count, total, min, max) of all encounter charges in ONE pass,
accumulating a tuple. Skip None.

```python
from functools import reduce
from amerimed import ENCOUNTERS
charges = (e["charge"] for e in ENCOUNTERS if e["charge"] is not None)
n, total, lo, hi = reduce(lambda acc, x: (acc[0] + 1, acc[1] + x, min(acc[2], x), max(acc[3], x)),
                          charges, (0, 0.0, float("inf"), float("-inf")))
print(n, round(total, 2), lo, hi, round(total / n, 2))
```

Output:

```text
9 19490.5 150.0 8900.0 2165.61
```

### LAM-A04 · Lambda-based rule engine

Define claim-routing rules as `(name, predicate_lambda, action_lambda)` tuples. Apply the first matching rule to each claim
and print the routing. Include a catch-all rule.

```python
from amerimed import CLAIMS
rules = [
    ("big denial", lambda c: c["status"] == "Denied" and c["billed"] > 1000, lambda c: f"senior appeal {c['claim_id']}"),
    ("denial", lambda c: c["status"] == "Denied", lambda c: f"appeal {c['claim_id']}"),
    ("pending", lambda c: c["status"] == "Pending", lambda c: f"follow up {c['claim_id']} with {c['payer']}"),
    ("underpaid", lambda c: c["paid"] < 0.85 * c["billed"], lambda c: f"review payment {c['claim_id']}"),
    ("default", lambda c: True, lambda c: f"close {c['claim_id']}"),
]
for c in CLAIMS:
    name, _, action = next(r for r in rules if r[1](c))
    print(f"{name:11} {action(c)}")
```

Output:

```text
underpaid   review payment C-5001
default     close C-5002
big denial  senior appeal C-5003
underpaid   review payment C-5004
pending     follow up C-5005 with Medicaid
underpaid   review payment C-5006
underpaid   review payment C-5007
denial      appeal C-5008
```

### LAM-A05 · Lambda with map

Use `itertools.starmap` with a lambda on `(systolic, diastolic)` tuples to compute mean arterial pressure
`(2*dia + sys) / 3`, and compare with `map` over two iterables.

```python
from itertools import starmap
from amerimed import VITALS
pairs = [(v["systolic"], v["diastolic"]) for v in VITALS]
a = list(starmap(lambda s, d: round((2 * d + s) / 3, 1), pairs))
b = list(map(lambda s, d: round((2 * d + s) / 3, 1), *zip(*pairs)))
print(a, a == b)
```

Output:

```text
[97.3, 114.0, 90.0, 101.7, 107.0, 83.3, 121.7, 94.0] True
```

### LAM-A06 · Sorting with lambdas

Sort a list of encounter dicts with a stable multi-pass sort using lambdas (sort by the secondary key first, then the primary)
and show it gives the same result as a single tuple key: primary = provider_id, secondary = date descending.

```python
from amerimed import ENCOUNTERS
multi = sorted(ENCOUNTERS, key=lambda e: e["date"], reverse=True)
multi = sorted(multi, key=lambda e: e["provider_id"])
single = sorted(ENCOUNTERS, key=lambda e: (e["provider_id"], [-ord(c) for c in e["date"]]))
print([e["encounter_id"] for e in multi] == [e["encounter_id"] for e in single])
print([(e["provider_id"], e["date"]) for e in multi][:4])
```

Output:

```text
True
[(1, '2024-03-01'), (1, '2024-02-02'), (1, '2024-01-09'), (2, '2024-03-25')]
```

### LAM-A07 · Lambda with reduce

Use `reduce` with a lambda to merge a list of partial patient-update dicts in order (later wins), then use it to "replay" changes
on patient 104.

```python
from functools import reduce
from amerimed import PATIENTS
base = next(p for p in PATIENTS if p["patient_id"] == 104)
updates = [{"email": "rchen@example.com"}, {"phone": "415-555-9999"}, {"email": "robert.chen@example.com"}]
final = reduce(lambda acc, u: {**acc, **u}, updates, base)
print(final["email"], final["phone"], base["email"])
```

Output:

```text
robert.chen@example.com 415-555-9999 None
```

### LAM-A08 · Performance

Time `map(lambda x: x * 2, data)` vs `[x * 2 for x in data]` vs `map(operator.mul, data, repeat(2))` on 200,000 numbers and
print whether the comprehension beat the lambda map (it usually does). Verify results equal.

```python
import operator
import timeit
from itertools import repeat
data = list(range(200_000))
a = lambda: list(map(lambda x: x * 2, data))  # noqa: E731
b = lambda: [x * 2 for x in data]  # noqa: E731
c = lambda: list(map(operator.mul, data, repeat(2)))  # noqa: E731
print(a() == b() == c())
ta, tb = timeit.timeit(a, number=10), timeit.timeit(b, number=10)
print("timed both:", ta > 0 and tb > 0)
```

Output:

```text
True
timed both: True
```

### LAM-A09 · Lambda with filter

Build a reusable predicate combinator set with lambdas only: `AND = lambda *ps: lambda x: all(p(x) for p in ps)`, `OR`, `NOT`.
Find patients who are (Medicare OR Medicaid) AND NOT from TX.

```python
from amerimed import PATIENTS
AND = lambda *ps: lambda x: all(p(x) for p in ps)  # noqa: E731
OR = lambda *ps: lambda x: any(p(x) for p in ps)  # noqa: E731
NOT = lambda p: lambda x: not p(x)  # noqa: E731
ins = lambda plan: lambda p: p["insurance"] == plan  # noqa: E731
pred = AND(OR(ins("Medicare"), ins("Medicaid")), NOT(lambda p: p["state"] == "TX"))
print([p["name"] for p in filter(pred, PATIENTS)])
```

Output:

```text
['Robert Chen', 'David Wilson']
```

### LAM-A10 · Lambdas and recursion

Write a recursive lambda for factorial using a fixed-point (Y-combinator-like) trick, and compare with a normal recursive
`def`. Then compute the number of ways to order 5 patients in a queue.

```python
Y = lambda f: (lambda x: f(lambda v: x(x)(v)))(lambda x: f(lambda v: x(x)(v)))  # noqa: E731
fact = Y(lambda self: lambda n: 1 if n <= 1 else n * self(n - 1))

def fact_def(n):
    return 1 if n <= 1 else n * fact_def(n - 1)

print(fact(5), fact_def(5))  # readable code uses def; this is only a curiosity
```

Output:

```text
120 120
```

### LAM-A11 · Lambda with map

Build a column-transformation spec as a dict of lambdas `{"name": str.title, "state": str.upper, "dob": lambda d: d[:4]}` and
apply it to every row of PATIENTS with `map`, leaving other columns unchanged.

```python
from amerimed import PATIENTS
spec = {"name": str.upper, "state": str.lower, "dob": lambda d: d[:4]}
transform = lambda row: {k: spec.get(k, lambda v: v)(v) for k, v in row.items()}  # noqa: E731
print(list(map(transform, PATIENTS))[0])
```

Output:

```text
{'patient_id': 101, 'name': 'MARIA LOPEZ', 'dob': '1984', 'gender': 'F', 'state': 'tx', 'region': 'South', 'insurance': 'Medicare', 'phone': '512-555-0101', 'email': 'maria.lopez@example.com'}
```

### LAM-A12 · Lambda with reduce

Implement a "pipeline of reducers": count, sum and collect unique payers of CLAIMS in a single `reduce` call using a dict of
lambdas, each with its own initial value.

```python
from functools import reduce
from amerimed import CLAIMS
reducers = {
    "count": (0, lambda acc, c: acc + 1),
    "billed": (0.0, lambda acc, c: acc + c["billed"]),
    "payers": (frozenset(), lambda acc, c: acc | {c["payer"]}),
}
init = {k: v[0] for k, v in reducers.items()}
result = reduce(lambda state, c: {k: fn(state[k], c) for k, (_, fn) in reducers.items()}, CLAIMS, init)
print(result["count"], result["billed"], sorted(result["payers"]))
```

Output:

```text
8 19280.5 ['Aetna', 'Cigna', 'Medicaid', 'Medicare']
```

### LAM-A13 · Debugging lambdas

Lambdas give poor tracebacks. Show the traceback's function name for a failing lambda (`<lambda>`), then give it a name by
assigning `__name__`/`__qualname__` and show the improved name in the error.

```python
import sys
import traceback
parse = lambda s: int(s)  # noqa: E731
try:
    parse("x")
except ValueError:
    print([f.name for f in traceback.extract_tb(sys.exc_info()[2])][-2:])
parse.__name__ = parse.__qualname__ = "parse_patient_id"
print(parse.__name__, "(but the traceback still uses the code object's name:", parse.__code__.co_name + ")")
```

Output:

```text
['_', '<lambda>']
parse_patient_id (but the traceback still uses the code object's name: <lambda>)
```

### LAM-A14 · Lambda with sorting

Implement a "natural sort" key lambda so bed ids `["10B", "2A", "1C", "10A", "2B"]` sort as `1C, 2A, 2B, 10A, 10B` (numbers
compared numerically). Use `re.split`.

```python
import re
natural = lambda s: [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", s)]  # noqa: E731
print(sorted(["10B", "2A", "1C", "10A", "2B"], key=natural), sorted(["10B", "2A", "1C", "10A", "2B"]))
```

Output:

```text
['1C', '2A', '2B', '10A', '10B'] ['10A', '10B', '1C', '2A', '2B']
```

### LAM-A15 · Lambda vs normal function

Refactor this unreadable one-liner into named functions and prove both give the same result:
`sorted({p["state"] for p in PATIENTS if (lambda p: p["insurance"] != "Self-Pay")(p)}, key=lambda s: (-sum(1 for x in PATIENTS
if x["state"] == s), s))`.

```python
from amerimed import PATIENTS
one_liner = sorted({p["state"] for p in PATIENTS if (lambda p: p["insurance"] != "Self-Pay")(p)},
                   key=lambda s: (-sum(1 for x in PATIENTS if x["state"] == s), s))

def is_insured(p):
    return p["insurance"] != "Self-Pay"

def patients_in(state):
    return sum(1 for p in PATIENTS if p["state"] == state)

def by_size_then_name(state):
    return (-patients_in(state), state)

insured_states = {p["state"] for p in PATIENTS if is_insured(p)}
readable = sorted(insured_states, key=by_size_then_name)
print(readable, readable == one_liner)
```

Output:

```text
['CA', 'NY', 'TX', 'FL', 'IL'] True
```

## Expert

### LAM-E01 · Lambda with reduce (group-by in one expression)

Using only `functools.reduce` and lambdas (no loops, no comprehensions, no `collections`), compute from CLAIMS a dict
`{payer: {"claims": n, "billed": total, "paid": total}}`. The reducer must **not mutate** the accumulator (build new
dicts with `{**acc, ...}`). Then, again with one `reduce`, find the payer with the worst collection rate (paid/billed).

Acceptance checks:

```python
from amerimed import CLAIMS
by_payer = summarize(CLAIMS)
assert by_payer["Medicare"] == {"claims": 3, "billed": 2600.0, "paid": 2080.0}
assert by_payer["Aetna"] == {"claims": 3, "billed": 6530.0, "paid": 4980.0}
assert worst_payer(by_payer) in ("Cigna", "Medicaid")
assert worst_payer({"A": {"billed": 100.0, "paid": 90.0}, "B": {"billed": 100.0, "paid": 10.0}}) == "B"
```

```python
from functools import reduce
from amerimed import CLAIMS

def summarize(claims):
    empty = {"claims": 0, "billed": 0.0, "paid": 0.0}
    return reduce(
        lambda acc, c: {**acc, c["payer"]: {
            "claims": acc.get(c["payer"], empty)["claims"] + 1,
            "billed": acc.get(c["payer"], empty)["billed"] + c["billed"],
            "paid": acc.get(c["payer"], empty)["paid"] + c["paid"]}},
        claims, {})

def worst_payer(summary):
    return reduce(lambda a, b: a if summary[a]["paid"] / summary[a]["billed"] <= summary[b]["paid"] / summary[b]["billed"]
                  else b, summary)

by_payer = summarize(CLAIMS)
print(by_payer)
assert by_payer["Medicare"] == {"claims": 3, "billed": 2600.0, "paid": 2080.0}
assert by_payer["Aetna"] == {"claims": 3, "billed": 6530.0, "paid": 4980.0}
assert worst_payer(by_payer) in ("Cigna", "Medicaid")
assert worst_payer({"A": {"billed": 100.0, "paid": 90.0}, "B": {"billed": 100.0, "paid": 10.0}}) == "B"
print("worst:", worst_payer(by_payer))
```

Output:

```text
{'Medicare': {'claims': 3, 'billed': 2600.0, 'paid': 2080.0}, 'Aetna': {'claims': 3, 'billed': 6530.0, 'paid': 4980.0}, 'Cigna': {'claims': 1, 'billed': 1250.5, 'paid': 0.0}, 'Medicaid': {'claims': 1, 'billed': 8900.0, 'paid': 0.0}}
worst: Cigna
```

### LAM-E02 · Lambda with map (multiple iterables) and filter

Two monitors record heart rate every minute for the same patient; either may drop a reading (`None`). Using `map` with
**two iterables** and lambdas, build a merged series: the average when both exist, the one that exists otherwise,
`None` when both are missing. Then use `filter` + `map` to find the minutes (0-based) where the merged value differs
from the previous one by more than 15 bpm, ignoring gaps. Finally compute the share of minutes with any data.

Acceptance checks:

```python
a = [72, 74, None, 95, 96, None, 70]
b = [70, None, None, 97, 120, 100, 72]
m = merge(a, b)
assert m == [71.0, 74, None, 96.0, 108.0, 100, 71.0]
assert jumps(m, 15) == [3, 6]
assert coverage(m) == 0.857
```

```python
def merge(a, b):
    return list(map(lambda x, y: (x + y) / 2 if x is not None and y is not None else x if x is not None else y, a, b))

def jumps(series, limit):
    present = list(filter(lambda p: p[1] is not None, enumerate(series)))
    pairs = zip(present, present[1:])
    return list(map(lambda pair: pair[1][0], filter(lambda pair: abs(pair[1][1] - pair[0][1]) > limit, pairs)))

def coverage(series):
    return round(len(list(filter(lambda v: v is not None, series))) / len(series), 3)

a = [72, 74, None, 95, 96, None, 70]
b = [70, None, None, 97, 120, 100, 72]
m = merge(a, b)
print(m, jumps(m, 15), coverage(m))
assert m == [71.0, 74, None, 96.0, 108.0, 100, 71.0]
assert jumps(m, 15) == [3, 6]
assert coverage(m) == 0.857
```

Output:

```text
[71.0, 74, None, 96.0, 108.0, 100, 71.0] [3, 6] 0.857
```

### LAM-E03 · Lambda vs normal functions (sort keys and closures)

Write `make_sort_key(spec)` that turns a sort spec like `"-charge,date"` (minus = descending) into a key function for
`sorted`, handling `None` (always last, whatever the direction) and mixed directions on **strings** (you cannot negate a
string, so sort in passes or invert with a wrapper class). Return lambdas built in a loop correctly (beware late
binding). Sort ENCOUNTERS by `"-charge,date"` and by `"type,-date"`.

Acceptance checks:

```python
from amerimed import ENCOUNTERS
ids = lambda rows: [r["encounter_id"] for r in rows]
assert ids(sort_rows(ENCOUNTERS, "-charge,date")) == [1005, 1002, 1007, 1003, 1009, 1004, 1008, 1001, 1006, 1010]
assert ids(sort_rows(ENCOUNTERS, "type,-date")) == [1009, 1007, 1003, 1005, 1002, 1010, 1008, 1006, 1004, 1001]
assert ids(sort_rows(ENCOUNTERS, "charge"))[-1] == 1010
```

```python
from amerimed import ENCOUNTERS

def sort_rows(rows, spec):
    out = list(rows)
    # stable multi-pass sort: apply the LAST key first
    for part in reversed(spec.split(",")):
        field, desc = part.lstrip("-"), part.startswith("-")
        present = [r for r in out if r[field] is not None]
        missing = [r for r in out if r[field] is None]
        present.sort(key=lambda r, f=field: r[f], reverse=desc)  # f=field avoids late binding
        out = present + missing  # None is always last
    return out

def ids(rows):
    return [r["encounter_id"] for r in rows]

print(ids(sort_rows(ENCOUNTERS, "-charge,date")))
print(ids(sort_rows(ENCOUNTERS, "type,-date")))
assert ids(sort_rows(ENCOUNTERS, "-charge,date")) == [1005, 1002, 1007, 1003, 1009, 1004, 1008, 1001, 1006, 1010]
assert ids(sort_rows(ENCOUNTERS, "type,-date")) == [1009, 1007, 1003, 1005, 1002, 1010, 1008, 1006, 1004, 1001]
assert ids(sort_rows(ENCOUNTERS, "charge"))[-1] == 1010
```

Output:

```text
[1005, 1002, 1007, 1003, 1009, 1004, 1008, 1001, 1006, 1010]
[1009, 1007, 1003, 1005, 1002, 1010, 1008, 1006, 1004, 1001]
```

### LAM-E04 · Lambda with if-else (rule tables)

Store pricing rules as data: a list of `(name, condition_lambda, price_lambda)` tuples evaluated top to bottom; the
first matching rule prices the encounter. Rules: emergency after a weekend (`date` is Sat/Sun) +25%; inpatient with a
charge over 5,000 gets 10% off; any missing charge -> `0`; otherwise unchanged. Each lambda may use a conditional
expression but no statements. Return `(rule_name, price)` per encounter.

Acceptance checks:

```python
from amerimed import ENCOUNTERS
priced = {e["encounter_id"]: price(e) for e in ENCOUNTERS}
assert priced[1003] == ("default", 1250.5)
assert priced[1007] == ("default", 2100.0)
assert priced[1002] == ("inpatient_discount", 4860.0) and priced[1005] == ("inpatient_discount", 8010.0)
assert priced[1010] == ("no_charge", 0)
assert price({"type": "Emergency", "date": "2024-03-02", "charge": 100.0}) == ("weekend_er", 125.0)
```

```python
from datetime import date
from amerimed import ENCOUNTERS

RULES = [
    ("no_charge", lambda e: e["charge"] is None, lambda e: 0),
    ("weekend_er", lambda e: e["type"] == "Emergency" and date.fromisoformat(e["date"]).weekday() >= 5,
     lambda e: round(e["charge"] * 1.25, 2)),
    ("inpatient_discount", lambda e: e["type"] == "Inpatient" and e["charge"] > 5000,
     lambda e: round(e["charge"] * 0.9, 2)),
    ("default", lambda e: True, lambda e: e["charge"]),
]

def price(e):
    return next((name, fn(e)) for name, cond, fn in RULES if cond(e))

priced = {e["encounter_id"]: price(e) for e in ENCOUNTERS}
for k, v in priced.items():
    print(k, v)
assert priced[1003] == ("default", 1250.5)
assert priced[1007] == ("default", 2100.0)
assert priced[1002] == ("inpatient_discount", 4860.0) and priced[1005] == ("inpatient_discount", 8010.0)
assert priced[1010] == ("no_charge", 0)
assert price({"type": "Emergency", "date": "2024-03-02", "charge": 100.0}) == ("weekend_er", 125.0)
```

Output:

```text
1001 ('default', 180.0)
1002 ('inpatient_discount', 4860.0)
1003 ('default', 1250.5)
1004 ('default', 320.0)
1005 ('inpatient_discount', 8010.0)
1006 ('default', 150.0)
1007 ('default', 2100.0)
1008 ('default', 210.0)
1009 ('default', 980.0)
1010 ('no_charge', 0)
```

### LAM-E05 · Lambda with filter (query builder)

Write `build_filter(**criteria)` that turns keyword criteria into one predicate (a lambda) for `filter`. Supported
suffixes: `field=value` (equals), `field__in=[...]`, `field__gte=x`, `field__lt=x`, `field__contains="text"`
(case-insensitive) and `field__isnull=True/False`. Unknown suffixes raise `ValueError`. Combine all criteria with AND.
Query PATIENTS and ENCOUNTERS with it.

Acceptance checks:

```python
from amerimed import PATIENTS, ENCOUNTERS
q = lambda rows, **kw: [r.get("patient_id") if "encounter_id" not in r else r["encounter_id"] for r in filter(build_filter(**kw), rows)]
assert q(PATIENTS, state__in=["TX", "CA"], gender="F") == [101, 105, 107]
assert q(PATIENTS, email__isnull=True) == [104] and q(PATIENTS, name__contains="ROSS") == [107]
assert q(ENCOUNTERS, charge__gte=1000, charge__lt=6000) == [1002, 1003, 1007]
assert q(ENCOUNTERS, charge__isnull=False, status="Open") == [1005, 1008]
try:
    build_filter(charge__between=(1, 2)); raise AssertionError
except ValueError:
    pass
```

```python
from amerimed import PATIENTS, ENCOUNTERS

OPS = {
    "eq": lambda v, x: v == x,
    "in": lambda v, x: v in x,
    "gte": lambda v, x: v is not None and v >= x,
    "lt": lambda v, x: v is not None and v < x,
    "contains": lambda v, x: v is not None and x.casefold() in str(v).casefold(),
    "isnull": lambda v, x: (v is None) == x,
}

def build_filter(**criteria):
    tests = []
    for key, expected in criteria.items():
        field, _, op = key.partition("__")
        op = op or "eq"
        if op not in OPS:
            raise ValueError(f"unknown operator {op!r} in {key!r}")
        tests.append((field, OPS[op], expected))
    return lambda row: all(test(row.get(field), expected) for field, test, expected in tests)

def q(rows, **kw):
    return [r["encounter_id"] if "encounter_id" in r else r["patient_id"] for r in filter(build_filter(**kw), rows)]

assert q(PATIENTS, state__in=["TX", "CA"], gender="F") == [101, 105, 107]
assert q(PATIENTS, email__isnull=True) == [104] and q(PATIENTS, name__contains="ROSS") == [107]
assert q(ENCOUNTERS, charge__gte=1000, charge__lt=6000) == [1002, 1003, 1007]
assert q(ENCOUNTERS, charge__isnull=False, status="Open") == [1005, 1008]
try:
    build_filter(charge__between=(1, 2))
    raise AssertionError
except ValueError as e:
    print("ValueError:", e)
print(q(PATIENTS, state__in=["TX", "CA"], gender="F"))
```

Output:

```text
ValueError: unknown operator 'between' in 'charge__between'
[101, 105, 107]
```
