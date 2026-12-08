# 02 · Python Datatypes

[All topics](README.md) · [Practice data](DATA_GUIDE.md) · Study material: [python-core-language/python-datatypes](https://github.com/tinitiateprime/python/tree/main/python-core-language/python-datatypes)

Subtopics: numeric types (int, float, complex), str, bool, None, sequence/mapping/set types, type checking and casting.

Put `amerimed.py` in the same folder as your answer file and start with `from amerimed import *` whenever a question uses PATIENTS, ENCOUNTERS, CLAIMS or the other practice data.

## Beginner

### DTYPE-B01 · Numeric types

Create `beds = 250` (int), `avg_stay_days = 4.6` (float) and `impedance = 3 + 4j` (complex). Print each value with `type()`.

### DTYPE-B02 · Text type

Create `diagnosis = "Hypertension"` and print its type, its length and its first character.

### DTYPE-B03 · Boolean type

Create `is_insured = True` and `has_allergy = False`. Print both, and print `is_insured and not has_allergy`.

### DTYPE-B04 · None type

`ENCOUNTERS[9]["charge"]` has no value yet. Print the value and its type, and print `True` if it is missing.

### DTYPE-B05 · Sequence types

Create a list `drugs = ["Metformin", "Lisinopril"]`, a tuple `bp = (128, 82)` and `range(1, 4)`. Print each with its type.

### DTYPE-B06 · Mapping type

Create a dict `patient = {"id": 101, "name": "Maria Lopez"}` and print its type and the value for `"name"`.

### DTYPE-B07 · Set types

Create a set from `["Aetna", "Cigna", "Aetna", "Medicare"]` and print it with its length (duplicates removed).

### DTYPE-B08 · Type casting

The intake kiosk returns `"68"` (string). Convert it to int, add 2 and print the result and its type.

### DTYPE-B09 · Type casting

Convert the float charge `1250.50` to int and to str, and print both results. Note what `int()` does to the decimals.

### DTYPE-B10 · Type checking

Use `isinstance` to check whether `PATIENTS[0]["patient_id"]` is an int and `PATIENTS[0]["dob"]` is a str.

### DTYPE-B11 · Boolean type

Print `bool()` of each of these values: `0`, `42`, `""`, `"N/A"`, `[]`, `[0]`, `None`. Which are "falsy"?

### DTYPE-B12 · Numeric types

Compute the BMI for weight 68.5 kg and height 1.65 m (`weight / height ** 2`). Print it rounded to 1 decimal and its type.

### DTYPE-B13 · Type casting

Convert the string `"98.6"` to float and the integer `1` to bool. Print both.

### DTYPE-B14 · Sequence types

Create `bytes` from the string `"PHI"` using `.encode()` and print the value, its type and its length.

### DTYPE-B15 · Type checking

Print the type name of every value in `PATIENTS[3]` (the dict for patient 104), one line per key.

## Intermediate

### DTYPE-I01 · Numeric types

`0.1 + 0.2 == 0.3` is False. Show this, then compare correctly using `math.isclose`, and compute the exact total of
copays `["0.10", "0.20"]` with `decimal.Decimal`.

### DTYPE-I02 · Type casting

Write `to_int(text)` that returns an int for valid strings like `" 42 "` and `None` for `"N/A"` or `""`. Test it on
`["42", " 7 ", "N/A", "", "3.5"]`.

### DTYPE-I03 · Type checking

Count how many values of each type appear across all `PATIENTS` records (e.g. `str: 52, int: 8, NoneType: 2`).
Use a dict keyed by type name.

### DTYPE-I04 · Mutable vs immutable

Classify these values as mutable or immutable by trying to change them: a list, tuple, str, dict, set, frozenset.
Print one line per type.

### DTYPE-I05 · Type casting

Total all encounter charges in `ENCOUNTERS`, treating `None` as 0. Print the total as a float with 2 decimals.

### DTYPE-I06 · Numeric types

Use integer division and modulo to convert a length of stay of 1,000 minutes into hours and minutes. Then use `divmod`
to do the same in one call.

### DTYPE-I07 · Boolean type

`True` and `False` are integers. Count the Closed encounters with `sum(e["status"] == "Closed" for e in ENCOUNTERS)` and
explain in a comment why this works.

### DTYPE-I08 · Sequence types

Convert the phone `"512-555-0101"` into a list of characters, a tuple of the three number groups and a set of its digits.
Print each.

### DTYPE-I09 · Type checking

Write `describe(value)` that returns `"number"` for int/float (but not bool), `"text"` for str, `"missing"` for None,
`"collection"` for list/tuple/set/dict and `"other"` otherwise. Test it on `[5, 2.5, True, "x", None, [1], {}, b"x"]`.

### DTYPE-I10 · Numeric types

Using `VITALS`, compute the average temperature (float) and the maximum systolic reading (int). Print both with their types.

### DTYPE-I11 · Type casting

Convert `"2024-01-05"` into a tuple of three ints `(2024, 1, 5)`, then into a `datetime.date`. Print both.

### DTYPE-I12 · Numeric types

Format the paid amount 4860 as currency (`$4,860.00`), percent (0.9 -> `90.0%`) and scientific notation. Use format specs.

### DTYPE-I13 · Type casting

Convert the int 101 to binary, octal and hex strings, then convert each string back to int with `int(text, base)`.

### DTYPE-I14 · None type

For each patient, print `email` or `"(no email on file)"` when it is None. Use a conditional expression, not `or`, and
explain in a comment why `or` would also replace an empty string.

### DTYPE-I15 · Mapping type

Build a dict mapping each Python type name to an example from the practice data: `int` -> a patient_id, `float` -> a charge,
`str` -> a name, `NoneType` -> a missing email, `tuple` -> a DIAGNOSES entry.

## Advanced

### DTYPE-A01 · Numeric types

Money should not be stored as float. Compute the total of the `paid` column in `CLAIMS` with `Decimal`, quantised to
cents with `ROUND_HALF_UP`, and compute an 8.25% tax on `Decimal("1250.505")` rounded the same way.

### DTYPE-A02 · Type casting

Write `infer(text)` that converts raw CSV text into the best Python type: `""`/`"NULL"` -> None, `"true"/"false"` -> bool,
integers -> int, decimals -> float, ISO dates -> `date`, else str. Test on
`["", "NULL", "true", "42", "-7", "3.14", "2024-03-01", "Maria"]`.

### DTYPE-A03 · Type checking

Write a validator `check(record, schema)` where `schema = {"patient_id": int, "name": str, "email": (str, type(None))}`.
Return a list of error strings for wrong or missing fields. Run it on every `PATIENTS` row plus a bad row
`{"patient_id": "101", "name": None}`.

### DTYPE-A04 · Numeric types

Show integer precision vs float precision: compute `2 ** 64 + 1` as int and as float and compare. Then show
`float("nan") == float("nan")`, and use `math.isnan` / `math.isinf` on `float("inf")`.

### DTYPE-A05 · Sequence types

Compare memory use of storing 10,000 patient ids as a `list`, a `tuple`, a `range` and an `array('i')`. Use
`sys.getsizeof` and print the sizes sorted from smallest to largest.

### DTYPE-A06 · Mutable vs immutable

Explain why dict keys must be hashable: try to use a list `[101, "2024-01-05"]` as a key (catch the TypeError), then fix
it with a tuple. Build a dict `(patient_id, date) -> systolic` from `VITALS`.

### DTYPE-A07 · Type checking

`isinstance(True, int)` is True, which breaks naive numeric checks. Write `is_number(x)` that rejects bool and accepts
int, float, Decimal and Fraction using `numbers.Number`. Test it.

### DTYPE-A08 · Type casting

Encode the patient name `"José Müller"` to UTF-8 bytes and to ASCII (replace errors), decode the UTF-8 bytes back, and
show the byte lengths. Explain why the lengths differ.

### DTYPE-A09 · Numeric types

Use `fractions.Fraction` to split a $100 bill three ways exactly, then convert to cents with banker's vs half-up rounding.
Show that the three float shares do not add back to exactly 100.

### DTYPE-A10 · Type checking

Use `typing` to annotate a function `total_billed(claims: list[dict[str, object]]) -> float`, then inspect its
annotations with `typing.get_type_hints` and print them.

### DTYPE-A11 · Mapping type

Build a "column type profile" for `ENCOUNTERS`: for every key, list the set of type names seen and whether any value is
None. Print a table.

### DTYPE-A12 · Set types

Show that `frozenset` can be a dict key while `set` cannot: build a dict mapping the frozenset of drugs per patient (from
`PRESCRIPTIONS`) to the list of patient ids that share exactly that drug combination.

### DTYPE-A13 · Type casting

Write `parse_bp(text)` returning `(systolic, diastolic)` ints from inputs like `"128/82"`, `" 152 / 95 "`, `"120-80"`.
Raise `ValueError` with a clear message for `"high"` or `"120/"`. Test all five inputs.

### DTYPE-A14 · Mutable vs immutable

Use `types.MappingProxyType` to give callers a read-only view of a configuration dict. Show that reading works, writing
raises `TypeError`, and changes to the underlying dict are visible through the view.

### DTYPE-A15 · Numeric types

Using `VITALS`, compute the mean and population standard deviation of systolic pressure with the `statistics` module,
and flag readings more than 1 standard deviation above the mean.

## Expert

Expert questions are job-ready challenges: each one combines several ideas, has traps in the data and ends with **acceptance checks**. Paste the checks under your answer and run it: if every `assert` passes, your answer is correct.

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
