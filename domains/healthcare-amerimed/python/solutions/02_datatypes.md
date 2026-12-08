# 02 · Python Datatypes — instructor solutions

[Instructor index](README.md) · [Student questions](../questions/02_datatypes.md) · Source: [02_datatypes.py](02_datatypes.py)

Reference answers only: any answer that produces the same result is acceptable. Output shown is from an actual run against `amerimed.py`.

## Beginner

### DTYPE-B01 · Numeric types

Create `beds = 250` (int), `avg_stay_days = 4.6` (float) and `impedance = 3 + 4j` (complex). Print each value with `type()`.

```python
beds, avg_stay_days, impedance = 250, 4.6, 3 + 4j
for v in (beds, avg_stay_days, impedance):
    print(v, type(v).__name__)
```

Output:

```text
250 int
4.6 float
(3+4j) complex
```

### DTYPE-B02 · Text type

Create `diagnosis = "Hypertension"` and print its type, its length and its first character.

```python
diagnosis = "Hypertension"
print(type(diagnosis).__name__, len(diagnosis), diagnosis[0])
```

Output:

```text
str 12 H
```

### DTYPE-B03 · Boolean type

Create `is_insured = True` and `has_allergy = False`. Print both, and print `is_insured and not has_allergy`.

```python
is_insured, has_allergy = True, False
print(is_insured, has_allergy, is_insured and not has_allergy)
```

Output:

```text
True False True
```

### DTYPE-B04 · None type

`ENCOUNTERS[9]["charge"]` has no value yet. Print the value and its type, and print `True` if it is missing.

```python
from amerimed import ENCOUNTERS
charge = ENCOUNTERS[9]["charge"]
print(charge, type(charge).__name__, charge is None)
```

Output:

```text
None NoneType True
```

### DTYPE-B05 · Sequence types

Create a list `drugs = ["Metformin", "Lisinopril"]`, a tuple `bp = (128, 82)` and `range(1, 4)`. Print each with its type.

```python
drugs = ["Metformin", "Lisinopril"]
bp = (128, 82)
days = range(1, 4)
for v in (drugs, bp, days):
    print(v, type(v).__name__)
```

Output:

```text
['Metformin', 'Lisinopril'] list
(128, 82) tuple
range(1, 4) range
```

### DTYPE-B06 · Mapping type

Create a dict `patient = {"id": 101, "name": "Maria Lopez"}` and print its type and the value for `"name"`.

```python
patient = {"id": 101, "name": "Maria Lopez"}
print(type(patient).__name__, patient["name"])
```

Output:

```text
dict Maria Lopez
```

### DTYPE-B07 · Set types

Create a set from `["Aetna", "Cigna", "Aetna", "Medicare"]` and print it with its length (duplicates removed).

```python
payers = set(["Aetna", "Cigna", "Aetna", "Medicare"])
print(sorted(payers), len(payers))
```

Output:

```text
['Aetna', 'Cigna', 'Medicare'] 3
```

### DTYPE-B08 · Type casting

The intake kiosk returns `"68"` (string). Convert it to int, add 2 and print the result and its type.

```python
age = int("68")
print(age + 2, type(age).__name__)
```

Output:

```text
70 int
```

### DTYPE-B09 · Type casting

Convert the float charge `1250.50` to int and to str, and print both results. Note what `int()` does to the decimals.

```python
charge = 1250.50
print(int(charge), repr(str(charge)))  # int() truncates toward zero
```

Output:

```text
1250 '1250.5'
```

### DTYPE-B10 · Type checking

Use `isinstance` to check whether `PATIENTS[0]["patient_id"]` is an int and `PATIENTS[0]["dob"]` is a str.

```python
from amerimed import PATIENTS
p = PATIENTS[0]
print(isinstance(p["patient_id"], int), isinstance(p["dob"], str))
```

Output:

```text
True True
```

### DTYPE-B11 · Boolean type

Print `bool()` of each of these values: `0`, `42`, `""`, `"N/A"`, `[]`, `[0]`, `None`. Which are "falsy"?

```python
for v in (0, 42, "", "N/A", [], [0], None):
    print(repr(v), bool(v))
```

Output:

```text
0 False
42 True
'' False
'N/A' True
[] False
[0] True
None False
```

### DTYPE-B12 · Numeric types

Compute the BMI for weight 68.5 kg and height 1.65 m (`weight / height ** 2`). Print it rounded to 1 decimal and its type.

```python
bmi = 68.5 / 1.65 ** 2
print(round(bmi, 1), type(bmi).__name__)
```

Output:

```text
25.2 float
```

### DTYPE-B13 · Type casting

Convert the string `"98.6"` to float and the integer `1` to bool. Print both.

```python
print(float("98.6"), bool(1))
```

Output:

```text
98.6 True
```

### DTYPE-B14 · Sequence types

Create `bytes` from the string `"PHI"` using `.encode()` and print the value, its type and its length.

```python
data = "PHI".encode()
print(data, type(data).__name__, len(data))
```

Output:

```text
b'PHI' bytes 3
```

### DTYPE-B15 · Type checking

Print the type name of every value in `PATIENTS[3]` (the dict for patient 104), one line per key.

```python
from amerimed import PATIENTS
for k, v in PATIENTS[3].items():
    print(k, type(v).__name__)
```

Output:

```text
patient_id int
name str
dob str
gender str
state str
region str
insurance str
phone str
email NoneType
```

## Intermediate

### DTYPE-I01 · Numeric types

`0.1 + 0.2 == 0.3` is False. Show this, then compare correctly using `math.isclose`, and compute the exact total of
copays `["0.10", "0.20"]` with `decimal.Decimal`.

```python
import math
from decimal import Decimal
print(0.1 + 0.2 == 0.3, math.isclose(0.1 + 0.2, 0.3))
print(sum(Decimal(x) for x in ["0.10", "0.20"]))
```

Output:

```text
False True
0.30
```

### DTYPE-I02 · Type casting

Write `to_int(text)` that returns an int for valid strings like `" 42 "` and `None` for `"N/A"` or `""`. Test it on
`["42", " 7 ", "N/A", "", "3.5"]`.

```python
def to_int(text):
    try:
        return int(text.strip())
    except ValueError:
        return None

print([to_int(x) for x in ["42", " 7 ", "N/A", "", "3.5"]])
```

Output:

```text
[42, 7, None, None, None]
```

### DTYPE-I03 · Type checking

Count how many values of each type appear across all `PATIENTS` records (e.g. `str: 52, int: 8, NoneType: 2`).
Use a dict keyed by type name.

```python
from amerimed import PATIENTS
counts = {}
for p in PATIENTS:
    for v in p.values():
        counts[type(v).__name__] = counts.get(type(v).__name__, 0) + 1
print(counts)
```

Output:

```text
{'int': 8, 'str': 62, 'NoneType': 2}
```

### DTYPE-I04 · Mutable vs immutable

Classify these values as mutable or immutable by trying to change them: a list, tuple, str, dict, set, frozenset.
Print one line per type.

```python
samples = {"list": [1], "tuple": (1,), "str": "a", "dict": {}, "set": set(), "frozenset": frozenset()}
for name, v in samples.items():
    mutable = hasattr(v, "append") or hasattr(v, "add") or hasattr(v, "__setitem__")
    print(f"{name:10} {'mutable' if mutable else 'immutable'}")
```

Output:

```text
list       mutable
tuple      immutable
str        immutable
dict       mutable
set        mutable
frozenset  immutable
```

### DTYPE-I05 · Type casting

Total all encounter charges in `ENCOUNTERS`, treating `None` as 0. Print the total as a float with 2 decimals.

```python
from amerimed import ENCOUNTERS
total = sum(e["charge"] or 0 for e in ENCOUNTERS)
print(f"{total:.2f}")
```

Output:

```text
19490.50
```

### DTYPE-I06 · Numeric types

Use integer division and modulo to convert a length of stay of 1,000 minutes into hours and minutes. Then use `divmod`
to do the same in one call.

```python
minutes = 1000
print(minutes // 60, minutes % 60)
print(divmod(minutes, 60))
```

Output:

```text
16 40
(16, 40)
```

### DTYPE-I07 · Boolean type

`True` and `False` are integers. Count the Closed encounters with `sum(e["status"] == "Closed" for e in ENCOUNTERS)` and
explain in a comment why this works.

```python
from amerimed import ENCOUNTERS
closed = sum(e["status"] == "Closed" for e in ENCOUNTERS)
print(closed)  # bool is a subclass of int: True == 1, False == 0
```

Output:

```text
7
```

### DTYPE-I08 · Sequence types

Convert the phone `"512-555-0101"` into a list of characters, a tuple of the three number groups and a set of its digits.
Print each.

```python
phone = "512-555-0101"
print(list(phone))
print(tuple(phone.split("-")))
print(sorted(set(phone) - {"-"}))
```

Output:

```text
['5', '1', '2', '-', '5', '5', '5', '-', '0', '1', '0', '1']
('512', '555', '0101')
['0', '1', '2', '5']
```

### DTYPE-I09 · Type checking

Write `describe(value)` that returns `"number"` for int/float (but not bool), `"text"` for str, `"missing"` for None,
`"collection"` for list/tuple/set/dict and `"other"` otherwise. Test it on `[5, 2.5, True, "x", None, [1], {}, b"x"]`.

```python
def describe(value):
    if value is None:
        return "missing"
    if isinstance(value, bool):
        return "other"
    if isinstance(value, (int, float)):
        return "number"
    if isinstance(value, str):
        return "text"
    if isinstance(value, (list, tuple, set, dict)):
        return "collection"
    return "other"

print([describe(v) for v in [5, 2.5, True, "x", None, [1], {}, b"x"]])
```

Output:

```text
['number', 'number', 'other', 'text', 'missing', 'collection', 'collection', 'other']
```

### DTYPE-I10 · Numeric types

Using `VITALS`, compute the average temperature (float) and the maximum systolic reading (int). Print both with their types.

```python
from amerimed import VITALS
avg_temp = sum(v["temp_f"] for v in VITALS) / len(VITALS)
max_sys = max(v["systolic"] for v in VITALS)
print(round(avg_temp, 2), type(avg_temp).__name__, max_sys, type(max_sys).__name__)
```

Output:

```text
99.12 float 165 int
```

### DTYPE-I11 · Type casting

Convert `"2024-01-05"` into a tuple of three ints `(2024, 1, 5)`, then into a `datetime.date`. Print both.

```python
from datetime import date
parts = tuple(int(x) for x in "2024-01-05".split("-"))
print(parts, date(*parts))
```

Output:

```text
(2024, 1, 5) 2024-01-05
```

### DTYPE-I12 · Numeric types

Format the paid amount 4860 as currency (`$4,860.00`), percent (0.9 -> `90.0%`) and scientific notation. Use format specs.

```python
print(f"${4860:,.2f}", f"{0.9:.1%}", f"{4860:.2e}")
```

Output:

```text
$4,860.00 90.0% 4.86e+03
```

### DTYPE-I13 · Type casting

Convert the int 101 to binary, octal and hex strings, then convert each string back to int with `int(text, base)`.

```python
n = 101
for text, base in ((bin(n), 2), (oct(n), 8), (hex(n), 16)):
    print(text, int(text, base))
```

Output:

```text
0b1100101 101
0o145 101
0x65 101
```

### DTYPE-I14 · None type

For each patient, print `email` or `"(no email on file)"` when it is None. Use a conditional expression, not `or`, and
explain in a comment why `or` would also replace an empty string.

```python
from amerimed import PATIENTS
for p in PATIENTS:
    email = p["email"] if p["email"] is not None else "(no email on file)"
    print(p["patient_id"], email)
```

Output:

```text
101 maria.lopez@example.com
102 jcarter@example.com
103 aisha.khan@example.com
104 (no email on file)
105 emily.d@example.com
106 dwilson@example.com
107 sofia.rossi@example.com
108 mbrown@example.com
```

### DTYPE-I15 · Mapping type

Build a dict mapping each Python type name to an example from the practice data: `int` -> a patient_id, `float` -> a charge,
`str` -> a name, `NoneType` -> a missing email, `tuple` -> a DIAGNOSES entry.

```python
from amerimed import DIAGNOSES, ENCOUNTERS, PATIENTS
examples = [PATIENTS[0]["patient_id"], ENCOUNTERS[0]["charge"], PATIENTS[0]["name"], PATIENTS[3]["email"], DIAGNOSES[0]]
print({type(v).__name__: v for v in examples})
```

Output:

```text
{'int': 101, 'float': 180.0, 'str': 'Maria Lopez', 'NoneType': None, 'tuple': (1001, 'E11.9')}
```

## Advanced

### DTYPE-A01 · Numeric types

Money should not be stored as float. Compute the total of the `paid` column in `CLAIMS` with `Decimal`, quantised to
cents with `ROUND_HALF_UP`, and compute an 8.25% tax on `Decimal("1250.505")` rounded the same way.

```python
from decimal import ROUND_HALF_UP, Decimal
from amerimed import CLAIMS
cents = Decimal("0.01")
total = sum(Decimal(str(c["paid"])) for c in CLAIMS)
print(total.quantize(cents, ROUND_HALF_UP))
print((Decimal("1250.505") * Decimal("0.0825")).quantize(cents, ROUND_HALF_UP))
```

Output:

```text
7060.00
103.17
```

### DTYPE-A02 · Type casting

Write `infer(text)` that converts raw CSV text into the best Python type: `""`/`"NULL"` -> None, `"true"/"false"` -> bool,
integers -> int, decimals -> float, ISO dates -> `date`, else str. Test on
`["", "NULL", "true", "42", "-7", "3.14", "2024-03-01", "Maria"]`.

```python
from datetime import date

def infer(text):
    t = text.strip()
    if t in ("", "NULL"):
        return None
    if t.lower() in ("true", "false"):
        return t.lower() == "true"
    for cast in (int, float, date.fromisoformat):
        try:
            return cast(t)
        except ValueError:
            pass
    return t

for raw in ["", "NULL", "true", "42", "-7", "3.14", "2024-03-01", "Maria"]:
    v = infer(raw)
    print(f"{raw!r:14} -> {v!r} ({type(v).__name__})")
```

Output:

```text
''             -> None (NoneType)
'NULL'         -> None (NoneType)
'true'         -> True (bool)
'42'           -> 42 (int)
'-7'           -> -7 (int)
'3.14'         -> 3.14 (float)
'2024-03-01'   -> datetime.date(2024, 3, 1) (date)
'Maria'        -> 'Maria' (str)
```

### DTYPE-A03 · Type checking

Write a validator `check(record, schema)` where `schema = {"patient_id": int, "name": str, "email": (str, type(None))}`.
Return a list of error strings for wrong or missing fields. Run it on every `PATIENTS` row plus a bad row
`{"patient_id": "101", "name": None}`.

```python
from amerimed import PATIENTS
schema = {"patient_id": int, "name": str, "email": (str, type(None))}

def check(record, schema):
    errors = []
    for field, expected in schema.items():
        if field not in record:
            errors.append(f"{field}: missing")
        elif not isinstance(record[field], expected):
            errors.append(f"{field}: got {type(record[field]).__name__}")
    return errors

for rec in PATIENTS + [{"patient_id": "101", "name": None}]:
    if errs := check(rec, schema):
        print(rec.get("patient_id"), errs)
print("all PATIENTS rows valid:", all(not check(p, schema) for p in PATIENTS))
```

Output:

```text
101 ['patient_id: got str', 'name: got NoneType', 'email: missing']
all PATIENTS rows valid: True
```

### DTYPE-A04 · Numeric types

Show integer precision vs float precision: compute `2 ** 64 + 1` as int and as float and compare. Then show
`float("nan") == float("nan")`, and use `math.isnan` / `math.isinf` on `float("inf")`.

```python
import math
big = 2 ** 64 + 1
print(big, float(big), int(float(big)) == big)
nan, inf = float("nan"), float("inf")
print(nan == nan, math.isnan(nan), math.isinf(inf))
```

Output:

```text
18446744073709551617 1.8446744073709552e+19 False
False True True
```

### DTYPE-A05 · Sequence types

Compare memory use of storing 10,000 patient ids as a `list`, a `tuple`, a `range` and an `array('i')`. Use
`sys.getsizeof` and print the sizes sorted from smallest to largest.

```python
import sys
from array import array
ids = range(100_000, 110_000)
containers = {"list": list(ids), "tuple": tuple(ids), "range": ids, "array": array("i", ids)}
for name, size in sorted(((n, sys.getsizeof(c)) for n, c in containers.items()), key=lambda x: x[1]):
    print(f"{name:6} {size:>8} bytes")
```

Output:

```text
range        48 bytes
array     40420 bytes
tuple     80048 bytes
list      80056 bytes
```

### DTYPE-A06 · Mutable vs immutable

Explain why dict keys must be hashable: try to use a list `[101, "2024-01-05"]` as a key (catch the TypeError), then fix
it with a tuple. Build a dict `(patient_id, date) -> systolic` from `VITALS`.

```python
from amerimed import VITALS
try:
    {[101, "2024-01-05"]: 128}
except TypeError as e:
    print("TypeError:", e)
bp = {(v["patient_id"], v["date"]): v["systolic"] for v in VITALS}
print(bp[(101, "2024-02-02")], len(bp))
```

Output:

```text
TypeError: cannot use 'list' as a dict key (unhashable type: 'list')
135 8
```

### DTYPE-A07 · Type checking

`isinstance(True, int)` is True, which breaks naive numeric checks. Write `is_number(x)` that rejects bool and accepts
int, float, Decimal and Fraction using `numbers.Number`. Test it.

```python
from decimal import Decimal
from fractions import Fraction
from numbers import Number

def is_number(x):
    return isinstance(x, Number) and not isinstance(x, bool)

print([is_number(v) for v in (1, 2.5, Decimal("1"), Fraction(1, 3), True, "1", None)])
```

Output:

```text
[True, True, True, True, False, False, False]
```

### DTYPE-A08 · Type casting

Encode the patient name `"José Müller"` to UTF-8 bytes and to ASCII (replace errors), decode the UTF-8 bytes back, and
show the byte lengths. Explain why the lengths differ.

```python
name = "José Müller"
utf8 = name.encode("utf-8")
ascii_ = name.encode("ascii", errors="replace")
print(utf8, len(utf8))
print(ascii_, len(ascii_))
print(utf8.decode("utf-8") == name)  # é and ü need two bytes each in UTF-8
```

Output:

```text
b'Jos\xc3\xa9 M\xc3\xbcller' 13
b'Jos? M?ller' 11
True
```

### DTYPE-A09 · Numeric types

Use `fractions.Fraction` to split a $100 bill three ways exactly, then convert to cents with banker's vs half-up rounding.
Show that the three float shares do not add back to exactly 100.

```python
from decimal import ROUND_HALF_UP, Decimal
from fractions import Fraction
share = Fraction(100, 3)
print(share, share * 3 == 100)
print(round(float(share), 2), Decimal(str(float(share))).quantize(Decimal("0.01"), ROUND_HALF_UP))
print(sum([100 / 3] * 3) == 100, sum([round(100 / 3, 2)] * 3))
```

Output:

```text
100/3 True
33.33 33.33
True 99.99
```

### DTYPE-A10 · Type checking

Use `typing` to annotate a function `total_billed(claims: list[dict[str, object]]) -> float`, then inspect its
annotations with `typing.get_type_hints` and print them.

```python
from typing import get_type_hints
from amerimed import CLAIMS

def total_billed(claims: list[dict[str, object]]) -> float:
    return float(sum(c["billed"] for c in claims))

print(total_billed(CLAIMS))
print(get_type_hints(total_billed))
```

Output:

```text
19280.5
{'claims': list[dict[str, object]], 'return': <class 'float'>}
```

### DTYPE-A11 · Mapping type

Build a "column type profile" for `ENCOUNTERS`: for every key, list the set of type names seen and whether any value is
None. Print a table.

```python
from amerimed import ENCOUNTERS
profile = {}
for row in ENCOUNTERS:
    for k, v in row.items():
        profile.setdefault(k, set()).add(type(v).__name__)
for k, types in profile.items():
    print(f"{k:13} {sorted(types)} nullable={'NoneType' in types}")
```

Output:

```text
encounter_id  ['int'] nullable=False
patient_id    ['int'] nullable=False
provider_id   ['int'] nullable=False
date          ['str'] nullable=False
type          ['str'] nullable=False
status        ['str'] nullable=False
charge        ['NoneType', 'float'] nullable=True
```

### DTYPE-A12 · Set types

Show that `frozenset` can be a dict key while `set` cannot: build a dict mapping the frozenset of drugs per patient (from
`PRESCRIPTIONS`) to the list of patient ids that share exactly that drug combination.

```python
from amerimed import PRESCRIPTIONS
per_patient = {}
for rx in PRESCRIPTIONS:
    per_patient.setdefault(rx["patient_id"], set()).add(rx["drug"])
combos = {}
for pid, drugs in per_patient.items():
    combos.setdefault(frozenset(drugs), []).append(pid)
for drugs, pids in combos.items():
    print(sorted(drugs), pids)
```

Output:

```text
['Lisinopril', 'Metformin'] [101]
['Atorvastatin', 'Lisinopril'] [102]
['Ibuprofen'] [104]
['Warfarin'] [106]
['Amoxicillin'] [107]
```

### DTYPE-A13 · Type casting

Write `parse_bp(text)` returning `(systolic, diastolic)` ints from inputs like `"128/82"`, `" 152 / 95 "`, `"120-80"`.
Raise `ValueError` with a clear message for `"high"` or `"120/"`. Test all five inputs.

```python
import re

def parse_bp(text):
    m = re.fullmatch(r"\s*(\d{2,3})\s*[/-]\s*(\d{2,3})\s*", text)
    if not m:
        raise ValueError(f"not a blood pressure: {text!r}")
    return int(m[1]), int(m[2])

for t in ["128/82", " 152 / 95 ", "120-80", "high", "120/"]:
    try:
        print(repr(t), parse_bp(t))
    except ValueError as e:
        print("error:", e)
```

Output:

```text
'128/82' (128, 82)
' 152 / 95 ' (152, 95)
'120-80' (120, 80)
error: not a blood pressure: 'high'
error: not a blood pressure: '120/'
```

### DTYPE-A14 · Mutable vs immutable

Use `types.MappingProxyType` to give callers a read-only view of a configuration dict. Show that reading works, writing
raises `TypeError`, and changes to the underlying dict are visible through the view.

```python
from types import MappingProxyType
config = {"max_beds": 250}
view = MappingProxyType(config)
print(view["max_beds"])
try:
    view["max_beds"] = 300
except TypeError as e:
    print("TypeError:", e)
config["max_beds"] = 260
print(view["max_beds"])
```

Output:

```text
250
TypeError: 'mappingproxy' object does not support item assignment
260
```

### DTYPE-A15 · Numeric types

Using `VITALS`, compute the mean and population standard deviation of systolic pressure with the `statistics` module,
and flag readings more than 1 standard deviation above the mean.

```python
import statistics as st
from amerimed import VITALS
values = [v["systolic"] for v in VITALS]
mean, sd = st.mean(values), st.pstdev(values)
print(f"mean={mean:.1f} sd={sd:.1f}")
print([(v["patient_id"], v["systolic"]) for v in VITALS if v["systolic"] > mean + sd])
```

Output:

```text
mean=133.9 sd=17.1
[(102, 152), (106, 165)]
```

## Expert

### DTYPE-E01 · Numeric types (float vs Decimal)

Finance says the total billed from CLAIMS must be exact to the cent. Show that summing the `billed` floats in a
different order can give a different result, then write `money_totals(claims)` that returns
`(billed, paid, collection_rate)` as `Decimal`s: amounts to 2 places, rate = paid / billed to 4 places, rounded
half-up. Convert each float through `str()`, never `Decimal(float)` directly.

Acceptance checks:

```python
from decimal import Decimal
from amerimed import CLAIMS
billed, paid, rate = money_totals(CLAIMS)
assert billed == Decimal("19280.50") and paid == Decimal("7060.00")
assert rate == Decimal("0.3662")
assert str(billed) == "19280.50"
assert money_totals([]) == (Decimal("0.00"), Decimal("0.00"), Decimal("0.0000"))
```

```python
from decimal import Decimal, ROUND_HALF_UP
from amerimed import CLAIMS

print(0.1 + 0.2 == 0.3, sum([0.1] * 10) == 1.0)  # float rounding in action

def money_totals(claims):
    cent, basis = Decimal("0.01"), Decimal("0.0001")
    billed = sum((Decimal(str(c["billed"])) for c in claims), Decimal("0")).quantize(cent)
    paid = sum((Decimal(str(c["paid"])) for c in claims), Decimal("0")).quantize(cent)
    rate = (paid / billed).quantize(basis, ROUND_HALF_UP) if billed else Decimal("0.0000")
    return billed, paid, rate

billed, paid, rate = money_totals(CLAIMS)
assert billed == Decimal("19280.50") and paid == Decimal("7060.00")
assert rate == Decimal("0.3662")
assert str(billed) == "19280.50"
assert money_totals([]) == (Decimal("0.00"), Decimal("0.00"), Decimal("0.0000"))
print(billed, paid, rate)
```

Output:

```text
False True
19280.50 7060.00 0.3662
```

### DTYPE-E02 · Type checking and casting

A CSV import delivers every value as text. Write `infer(text)` that converts one raw value to the most specific type:
`""`, `"NULL"`, `"n/a"` (any case, surrounding spaces ignored) -> `None`; `"true"`/`"false"` (any case) -> `bool`;
whole numbers -> `int`; decimals and exponents -> `float`; `YYYY-MM-DD` -> `datetime.date`; everything else stays `str`.
**Trap:** values with a leading zero such as ZIP codes (`"07030"`) and phone numbers must stay strings.

Acceptance checks:

```python
import datetime as dt
assert infer(" NULL ") is None and infer("") is None and infer("N/A") is None
assert infer("TRUE") is True and infer("false") is False
assert infer("42") == 42 and type(infer("42")) is int and infer("-7") == -7
assert infer("98.6") == 98.6 and infer("1e3") == 1000.0
assert infer("2024-01-05") == dt.date(2024, 1, 5)
assert infer("07030") == "07030" and infer("0") == 0 and infer("0.5") == 0.5
assert infer("2024-13-45") == "2024-13-45" and infer("Maria") == "Maria"
```

```python
import datetime as dt
import re

def infer(text):
    s = text.strip()
    if s.lower() in ("", "null", "n/a", "none"):
        return None
    if s.lower() in ("true", "false"):
        return s.lower() == "true"
    if re.fullmatch(r"-?0\d+", s):  # leading zero: an identifier, not a number
        return s
    if re.fullmatch(r"-?\d+", s):
        return int(s)
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", s):
        try:
            return dt.date.fromisoformat(s)
        except ValueError:
            return s
    try:
        return float(s)
    except ValueError:
        return s

assert infer(" NULL ") is None and infer("") is None and infer("N/A") is None
assert infer("TRUE") is True and infer("false") is False
assert infer("42") == 42 and type(infer("42")) is int and infer("-7") == -7
assert infer("98.6") == 98.6 and infer("1e3") == 1000.0
assert infer("2024-01-05") == dt.date(2024, 1, 5)
assert infer("07030") == "07030" and infer("0") == 0 and infer("0.5") == 0.5
assert infer("2024-13-45") == "2024-13-45" and infer("Maria") == "Maria"
for raw in ["42", "98.6", "true", "07030", "2024-01-05", "NULL", "nan"]:
    print(repr(raw), "->", repr(infer(raw)))
```

Output:

```text
'42' -> 42
'98.6' -> 98.6
'true' -> True
'07030' -> '07030'
'2024-01-05' -> datetime.date(2024, 1, 5)
'NULL' -> None
'nan' -> nan
```

### DTYPE-E03 · bool and None

Write `count_truthy(rows, field)` that returns a dict with four counts for a field across rows:
`missing` (key absent), `none` (value is `None`), `falsy` (present, not None, but falsy such as `0`, `0.0`, `""`) and
`truthy`. The point: `if not value` cannot tell `None` from `0`. Run it on ENCOUNTERS `charge`, PATIENTS `email`
and CLAIMS `paid`.

Acceptance checks:

```python
from amerimed import ENCOUNTERS, PATIENTS, CLAIMS
assert count_truthy(ENCOUNTERS, "charge") == {"missing": 0, "none": 1, "falsy": 0, "truthy": 9}
assert count_truthy(PATIENTS, "email") == {"missing": 0, "none": 1, "falsy": 0, "truthy": 7}
assert count_truthy(CLAIMS, "paid") == {"missing": 0, "none": 0, "falsy": 3, "truthy": 5}
assert count_truthy([{}, {"x": False}], "x") == {"missing": 1, "none": 0, "falsy": 1, "truthy": 0}
```

```python
from amerimed import ENCOUNTERS, PATIENTS, CLAIMS

def count_truthy(rows, field):
    counts = {"missing": 0, "none": 0, "falsy": 0, "truthy": 0}
    for r in rows:
        if field not in r:
            counts["missing"] += 1
        elif r[field] is None:
            counts["none"] += 1
        elif not r[field]:
            counts["falsy"] += 1
        else:
            counts["truthy"] += 1
    return counts

assert count_truthy(ENCOUNTERS, "charge") == {"missing": 0, "none": 1, "falsy": 0, "truthy": 9}
assert count_truthy(PATIENTS, "email") == {"missing": 0, "none": 1, "falsy": 0, "truthy": 7}
assert count_truthy(CLAIMS, "paid") == {"missing": 0, "none": 0, "falsy": 3, "truthy": 5}
assert count_truthy([{}, {"x": False}], "x") == {"missing": 1, "none": 0, "falsy": 1, "truthy": 0}
print(count_truthy(CLAIMS, "paid"))
```

Output:

```text
{'missing': 0, 'none': 0, 'falsy': 3, 'truthy': 5}
```

### DTYPE-E04 · Sequence, mapping and set types

Write `type_report(value)` that walks any nested structure (dict, list, tuple, set, frozenset and scalars) and returns
a `collections.Counter` of type names for every value it contains, including the outer value itself. Dict keys count
too. **Trap:** `bool` is a subclass of `int`; report it as `bool`. Then report on `{"patients": PATIENTS[:2]}`.

Acceptance checks:

```python
from amerimed import PATIENTS
r = type_report({"ids": [101, 102], "flags": (True, None), "codes": frozenset({"I10"})})
assert r == {"dict": 1, "str": 4, "list": 1, "int": 2, "tuple": 1, "bool": 1, "NoneType": 1, "frozenset": 1}
p = type_report({"patients": PATIENTS[:2]})
assert p["dict"] == 3 and p["int"] == 2 and p["list"] == 1 and p["str"] == 1 + 2 * 17
```

```python
from collections import Counter
from amerimed import PATIENTS

def type_report(value):
    counts = Counter()
    stack = [value]
    while stack:
        v = stack.pop()
        counts[type(v).__name__] += 1  # type(v), not isinstance, so True counts as bool
        if isinstance(v, dict):
            stack.extend(v.keys())
            stack.extend(v.values())
        elif isinstance(v, (list, tuple, set, frozenset)):
            stack.extend(v)
    return counts

r = type_report({"ids": [101, 102], "flags": (True, None), "codes": frozenset({"I10"})})
assert r == {"dict": 1, "str": 4, "list": 1, "int": 2, "tuple": 1, "bool": 1, "NoneType": 1, "frozenset": 1}
p = type_report({"patients": PATIENTS[:2]})
assert p["dict"] == 3 and p["int"] == 2 and p["list"] == 1 and p["str"] == 1 + 2 * 17
print(dict(p))
```

Output:

```text
{'dict': 3, 'list': 1, 'str': 35, 'int': 2}
```

### DTYPE-E05 · Numeric types (int, float, complex)

Ward rooms are laid out on a grid. Store each room's position as a `complex` number (`x + yj`).
Write `nearest_rooms(rooms, start, k)` returning the `k` closest room names by straight-line distance (`abs`),
breaking ties by name, and `route_length(rooms, order)` returning the total distance of walking the rooms in order,
rounded to 2 decimals. Use only complex arithmetic (no `math.hypot`).

Acceptance checks:

```python
rooms = {"ICU": 0 + 0j, "ER": 3 + 4j, "Lab": -3 + 4j, "Pharmacy": 6 + 8j, "Peds": 1 - 1j}
assert nearest_rooms(rooms, "ICU", 3) == ["Peds", "ER", "Lab"]
assert route_length(rooms, ["ICU", "ER", "Pharmacy"]) == 10.0
assert route_length(rooms, ["Lab", "ER", "Peds"]) == 11.39
assert route_length(rooms, ["ICU"]) == 0
```

```python
def nearest_rooms(rooms, start, k):
    here = rooms[start]
    others = [name for name in rooms if name != start]
    return sorted(others, key=lambda n: (abs(rooms[n] - here), n))[:k]

def route_length(rooms, order):
    return round(sum(abs(rooms[b] - rooms[a]) for a, b in zip(order, order[1:])), 2)

rooms = {"ICU": 0 + 0j, "ER": 3 + 4j, "Lab": -3 + 4j, "Pharmacy": 6 + 8j, "Peds": 1 - 1j}
assert nearest_rooms(rooms, "ICU", 3) == ["Peds", "ER", "Lab"]
assert route_length(rooms, ["ICU", "ER", "Pharmacy"]) == 10.0
assert route_length(rooms, ["Lab", "ER", "Peds"]) == 11.39
assert route_length(rooms, ["ICU"]) == 0
print(nearest_rooms(rooms, "ICU", 3), route_length(rooms, ["Lab", "ER", "Peds"]))
```

Output:

```text
['Peds', 'ER', 'Lab'] 11.39
```
