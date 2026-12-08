# 22 · Lambda Functions

[All topics](README.md) · [Practice data](DATA_GUIDE.md) · Study material: [python-libraries/lambda](https://github.com/tinitiateprime/python/tree/main/python-libraries/lambda)

Subtopics: lambda vs normal functions, lambda with if-else, lambda with map (single and multiple iterables), lambda with filter and lambda with reduce.

Put `amerimed.py` in the same folder as your answer file and start with `from amerimed import *` whenever a question uses PATIENTS, ENCOUNTERS, CLAIMS or the other practice data.

## Beginner

### LAM-B01 · Lambda vs normal function

Write `def double_dose(mg): return mg * 2` and the same as a lambda `double = lambda mg: mg * 2`. Call both with 250.

### LAM-B02 · Lambda vs normal function

Write a lambda with two parameters `bmi = lambda kg, m: round(kg / m ** 2, 1)` and call it for 82 kg, 1.78 m.

### LAM-B03 · Lambda with if-else

Write `label = lambda t: "fever" if t >= 100.4 else "normal"` and apply it to 98.6 and 101.3.

### LAM-B04 · Lambda with map

Use `map` with a lambda to convert the temperatures in VITALS to Celsius (1 decimal).

### LAM-B05 · Lambda with map

Use `map` with a lambda to get the upper-case names of all patients.

### LAM-B06 · Lambda with filter

Use `filter` with a lambda to get the claims with status `"Paid"` and print their ids.

### LAM-B07 · Lambda with filter

Use `filter` to keep only even patient ids from 101-108.

### LAM-B08 · Lambda with reduce

Use `functools.reduce` with a lambda to compute the total billed amount of all claims.

### LAM-B09 · Lambda with reduce

Use `reduce` with a lambda to find the largest systolic reading (without `max`).

### LAM-B10 · Lambda as sort key

Sort PATIENTS by date of birth with `sorted(..., key=lambda p: p["dob"])` and print the names.

### LAM-B11 · Lambda as sort key

Sort CLAIMS by paid amount descending using a lambda key and `reverse=True`.

### LAM-B12 · Lambda with max/min

Use `max` and `min` with a lambda key to find the most and least expensive encounters (skip None charges).

### LAM-B13 · Immediately invoked lambda

Call a lambda immediately: `(lambda a, b: a + b)(180, 320)`.

### LAM-B14 · Lambda with default arguments

Write `copay = lambda charge, rate=0.2: round(charge * rate, 2)` and call it with and without the rate.

### LAM-B15 · Lambda vs normal function

Print `type()` and `__name__` of a lambda and a normal function, and explain in a comment why named functions are better
for debugging.

## Intermediate

### LAM-I01 · Lambda with map (multiple iterables)

Use `map` with a lambda and TWO lists to compute balances: `billed = [...]`, `paid = [...]` from CLAIMS.

### LAM-I02 · Lambda with map (multiple iterables)

Use `map` with three lists (drug, dose, days) to build label strings `"Metformin 500mg x90"`.

### LAM-I03 · Lambda with if-else

Use a nested conditional inside a lambda to classify blood pressure into Normal/Elevated/High and map it over VITALS.

### LAM-I04 · Lambda as sort key

Sort ENCOUNTERS by (type, charge desc) with a lambda returning a tuple; None charges go last within each type.

### LAM-I05 · Lambda with filter

Combine `filter` and `map`: names of patients born before 1980 who have an email.

### LAM-I06 · Lambda with reduce

Use `reduce` with a lambda to build a dict of `{payer: total_paid}` from CLAIMS (start with `{}` and return a new dict each step).

### LAM-I07 · Lambda with reduce

Use `reduce` to flatten a list of drug lists `[["Metformin"], ["Atorvastatin", "Lisinopril"], ["Warfarin"]]` into one list.

### LAM-I08 · Lambdas in data structures

Store lambdas in a dict to define unit conversions (`"lb->kg"`, `"in->cm"`, `"F->C"`) and convert a list of
`(value, conversion)` pairs.

### LAM-I09 · Lambda returning lambda

Write `make_discount = lambda pct: lambda amount: round(amount * (1 - pct), 2)`; create a 10% and a 25% discount and apply them.

### LAM-I10 · Lambda with operator module

Replace simple lambdas with `operator` functions: sort with `itemgetter("dob")`, sum with `operator.add`, and get two fields
with `itemgetter("name", "state")`.

### LAM-I11 · Lambda with filter

Use `filter(None, values)` to drop falsy values from the list of patient emails, and compare with a lambda filter that only
drops None.

### LAM-I12 · Lambda as sort key

Group-then-sort: sort patients first by number of encounters (desc) then by name, using a lambda that looks up a counts dict.

### LAM-I13 · Lambda vs comprehension

Write the same transformation (charges of Emergency encounters, doubled) with `map`+`filter`+lambda and with a list
comprehension; assert equal and say in a comment which is more readable.

### LAM-I14 · Lambda with if-else

Use a lambda with `and`/`or` short-circuit to return the phone, else the email, else `"no contact"` for each patient.

### LAM-I15 · Lambda with reduce

Use `reduce` to compose a list of string-cleaning lambdas (strip, collapse spaces, title) into one function and apply it.

## Advanced

### LAM-A01 · Lambda limitations

Show what lambdas cannot do: no statements (assignments, `try`, loops) — demonstrate with `compile` that `lambda x: y = x`
is a SyntaxError, then show the walrus workaround `lambda x: (y := x * 2) + y` and explain when to switch to `def`.

### LAM-A02 · Closures in lambdas

Build a list of lambdas in a loop that each check whether a reading exceeds a different threshold `[120, 140, 160]`. Show the
late-binding bug and fix it with a default argument and with `functools.partial`.

### LAM-A03 · Lambda with reduce

Use `reduce` with a lambda to compute running statistics (count, total, min, max) of all encounter charges in ONE pass,
accumulating a tuple. Skip None.

### LAM-A04 · Lambda-based rule engine

Define claim-routing rules as `(name, predicate_lambda, action_lambda)` tuples. Apply the first matching rule to each claim
and print the routing. Include a catch-all rule.

### LAM-A05 · Lambda with map

Use `itertools.starmap` with a lambda on `(systolic, diastolic)` tuples to compute mean arterial pressure
`(2*dia + sys) / 3`, and compare with `map` over two iterables.

### LAM-A06 · Sorting with lambdas

Sort a list of encounter dicts with a stable multi-pass sort using lambdas (sort by the secondary key first, then the primary)
and show it gives the same result as a single tuple key: primary = provider_id, secondary = date descending.

### LAM-A07 · Lambda with reduce

Use `reduce` with a lambda to merge a list of partial patient-update dicts in order (later wins), then use it to "replay" changes
on patient 104.

### LAM-A08 · Performance

Time `map(lambda x: x * 2, data)` vs `[x * 2 for x in data]` vs `map(operator.mul, data, repeat(2))` on 200,000 numbers and
print whether the comprehension beat the lambda map (it usually does). Verify results equal.

### LAM-A09 · Lambda with filter

Build a reusable predicate combinator set with lambdas only: `AND = lambda *ps: lambda x: all(p(x) for p in ps)`, `OR`, `NOT`.
Find patients who are (Medicare OR Medicaid) AND NOT from TX.

### LAM-A10 · Lambdas and recursion

Write a recursive lambda for factorial using a fixed-point (Y-combinator-like) trick, and compare with a normal recursive
`def`. Then compute the number of ways to order 5 patients in a queue.

### LAM-A11 · Lambda with map

Build a column-transformation spec as a dict of lambdas `{"name": str.title, "state": str.upper, "dob": lambda d: d[:4]}` and
apply it to every row of PATIENTS with `map`, leaving other columns unchanged.

### LAM-A12 · Lambda with reduce

Implement a "pipeline of reducers": count, sum and collect unique payers of CLAIMS in a single `reduce` call using a dict of
lambdas, each with its own initial value.

### LAM-A13 · Debugging lambdas

Lambdas give poor tracebacks. Show the traceback's function name for a failing lambda (`<lambda>`), then give it a name by
assigning `__name__`/`__qualname__` and show the improved name in the error.

### LAM-A14 · Lambda with sorting

Implement a "natural sort" key lambda so bed ids `["10B", "2A", "1C", "10A", "2B"]` sort as `1C, 2A, 2B, 10A, 10B` (numbers
compared numerically). Use `re.split`.

### LAM-A15 · Lambda vs normal function

Refactor this unreadable one-liner into named functions and prove both give the same result:
`sorted({p["state"] for p in PATIENTS if (lambda p: p["insurance"] != "Self-Pay")(p)}, key=lambda s: (-sum(1 for x in PATIENTS
if x["state"] == s), s))`.

## Expert

Expert questions are job-ready challenges: each one combines several ideas, has traps in the data and ends with **acceptance checks**. Paste the checks under your answer and run it: if every `assert` passes, your answer is correct.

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
