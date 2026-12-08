import sys; sys.path.insert(0, __file__.rsplit("solutions", 1)[0])  # noqa: E702
from bank import Topic, B, I, A, E

T = Topic("DTYPE", "02 · Python Datatypes", "python-core-language/python-datatypes",
          "Subtopics: numeric types (int, float, complex), str, bool, None, sequence/mapping/set types, type checking and casting.")

# ---------------- Beginner ----------------
@T.q(B, "Numeric types", """
Create `beds = 250` (int), `avg_stay_days = 4.6` (float) and `impedance = 3 + 4j` (complex). Print each value with `type()`.""")
def _():
    beds, avg_stay_days, impedance = 250, 4.6, 3 + 4j
    for v in (beds, avg_stay_days, impedance):
        print(v, type(v).__name__)

@T.q(B, "Text type", """
Create `diagnosis = "Hypertension"` and print its type, its length and its first character.""")
def _():
    diagnosis = "Hypertension"
    print(type(diagnosis).__name__, len(diagnosis), diagnosis[0])

@T.q(B, "Boolean type", """
Create `is_insured = True` and `has_allergy = False`. Print both, and print `is_insured and not has_allergy`.""")
def _():
    is_insured, has_allergy = True, False
    print(is_insured, has_allergy, is_insured and not has_allergy)

@T.q(B, "None type", """
`ENCOUNTERS[9]["charge"]` has no value yet. Print the value and its type, and print `True` if it is missing.""")
def _():
    from amerimed import ENCOUNTERS
    charge = ENCOUNTERS[9]["charge"]
    print(charge, type(charge).__name__, charge is None)

@T.q(B, "Sequence types", """
Create a list `drugs = ["Metformin", "Lisinopril"]`, a tuple `bp = (128, 82)` and `range(1, 4)`. Print each with its type.""")
def _():
    drugs = ["Metformin", "Lisinopril"]
    bp = (128, 82)
    days = range(1, 4)
    for v in (drugs, bp, days):
        print(v, type(v).__name__)

@T.q(B, "Mapping type", """
Create a dict `patient = {"id": 101, "name": "Maria Lopez"}` and print its type and the value for `"name"`.""")
def _():
    patient = {"id": 101, "name": "Maria Lopez"}
    print(type(patient).__name__, patient["name"])

@T.q(B, "Set types", """
Create a set from `["Aetna", "Cigna", "Aetna", "Medicare"]` and print it with its length (duplicates removed).""")
def _():
    payers = set(["Aetna", "Cigna", "Aetna", "Medicare"])
    print(sorted(payers), len(payers))

@T.q(B, "Type casting", """
The intake kiosk returns `"68"` (string). Convert it to int, add 2 and print the result and its type.""")
def _():
    age = int("68")
    print(age + 2, type(age).__name__)

@T.q(B, "Type casting", """
Convert the float charge `1250.50` to int and to str, and print both results. Note what `int()` does to the decimals.""")
def _():
    charge = 1250.50
    print(int(charge), repr(str(charge)))  # int() truncates toward zero

@T.q(B, "Type checking", """
Use `isinstance` to check whether `PATIENTS[0]["patient_id"]` is an int and `PATIENTS[0]["dob"]` is a str.""")
def _():
    from amerimed import PATIENTS
    p = PATIENTS[0]
    print(isinstance(p["patient_id"], int), isinstance(p["dob"], str))

@T.q(B, "Boolean type", """
Print `bool()` of each of these values: `0`, `42`, `""`, `"N/A"`, `[]`, `[0]`, `None`. Which are "falsy"?""")
def _():
    for v in (0, 42, "", "N/A", [], [0], None):
        print(repr(v), bool(v))

@T.q(B, "Numeric types", """
Compute the BMI for weight 68.5 kg and height 1.65 m (`weight / height ** 2`). Print it rounded to 1 decimal and its type.""")
def _():
    bmi = 68.5 / 1.65 ** 2
    print(round(bmi, 1), type(bmi).__name__)

@T.q(B, "Type casting", """
Convert the string `"98.6"` to float and the integer `1` to bool. Print both.""")
def _():
    print(float("98.6"), bool(1))

@T.q(B, "Sequence types", """
Create `bytes` from the string `"PHI"` using `.encode()` and print the value, its type and its length.""")
def _():
    data = "PHI".encode()
    print(data, type(data).__name__, len(data))

@T.q(B, "Type checking", """
Print the type name of every value in `PATIENTS[3]` (the dict for patient 104), one line per key.""")
def _():
    from amerimed import PATIENTS
    for k, v in PATIENTS[3].items():
        print(k, type(v).__name__)

# ---------------- Intermediate ----------------
@T.q(I, "Numeric types", """
`0.1 + 0.2 == 0.3` is False. Show this, then compare correctly using `math.isclose`, and compute the exact total of
copays `["0.10", "0.20"]` with `decimal.Decimal`.""")
def _():
    import math
    from decimal import Decimal
    print(0.1 + 0.2 == 0.3, math.isclose(0.1 + 0.2, 0.3))
    print(sum(Decimal(x) for x in ["0.10", "0.20"]))

@T.q(I, "Type casting", """
Write `to_int(text)` that returns an int for valid strings like `" 42 "` and `None` for `"N/A"` or `""`. Test it on
`["42", " 7 ", "N/A", "", "3.5"]`.""")
def _():
    def to_int(text):
        try:
            return int(text.strip())
        except ValueError:
            return None

    print([to_int(x) for x in ["42", " 7 ", "N/A", "", "3.5"]])

@T.q(I, "Type checking", """
Count how many values of each type appear across all `PATIENTS` records (e.g. `str: 52, int: 8, NoneType: 2`).
Use a dict keyed by type name.""")
def _():
    from amerimed import PATIENTS
    counts = {}
    for p in PATIENTS:
        for v in p.values():
            counts[type(v).__name__] = counts.get(type(v).__name__, 0) + 1
    print(counts)

@T.q(I, "Mutable vs immutable", """
Classify these values as mutable or immutable by trying to change them: a list, tuple, str, dict, set, frozenset.
Print one line per type.""")
def _():
    samples = {"list": [1], "tuple": (1,), "str": "a", "dict": {}, "set": set(), "frozenset": frozenset()}
    for name, v in samples.items():
        mutable = hasattr(v, "append") or hasattr(v, "add") or hasattr(v, "__setitem__")
        print(f"{name:10} {'mutable' if mutable else 'immutable'}")

@T.q(I, "Type casting", """
Total all encounter charges in `ENCOUNTERS`, treating `None` as 0. Print the total as a float with 2 decimals.""")
def _():
    from amerimed import ENCOUNTERS
    total = sum(e["charge"] or 0 for e in ENCOUNTERS)
    print(f"{total:.2f}")

@T.q(I, "Numeric types", """
Use integer division and modulo to convert a length of stay of 1,000 minutes into hours and minutes. Then use `divmod`
to do the same in one call.""")
def _():
    minutes = 1000
    print(minutes // 60, minutes % 60)
    print(divmod(minutes, 60))

@T.q(I, "Boolean type", """
`True` and `False` are integers. Count the Closed encounters with `sum(e["status"] == "Closed" for e in ENCOUNTERS)` and
explain in a comment why this works.""")
def _():
    from amerimed import ENCOUNTERS
    closed = sum(e["status"] == "Closed" for e in ENCOUNTERS)
    print(closed)  # bool is a subclass of int: True == 1, False == 0

@T.q(I, "Sequence types", """
Convert the phone `"512-555-0101"` into a list of characters, a tuple of the three number groups and a set of its digits.
Print each.""")
def _():
    phone = "512-555-0101"
    print(list(phone))
    print(tuple(phone.split("-")))
    print(sorted(set(phone) - {"-"}))

@T.q(I, "Type checking", """
Write `describe(value)` that returns `"number"` for int/float (but not bool), `"text"` for str, `"missing"` for None,
`"collection"` for list/tuple/set/dict and `"other"` otherwise. Test it on `[5, 2.5, True, "x", None, [1], {}, b"x"]`.""")
def _():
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

@T.q(I, "Numeric types", """
Using `VITALS`, compute the average temperature (float) and the maximum systolic reading (int). Print both with their types.""")
def _():
    from amerimed import VITALS
    avg_temp = sum(v["temp_f"] for v in VITALS) / len(VITALS)
    max_sys = max(v["systolic"] for v in VITALS)
    print(round(avg_temp, 2), type(avg_temp).__name__, max_sys, type(max_sys).__name__)

@T.q(I, "Type casting", """
Convert `"2024-01-05"` into a tuple of three ints `(2024, 1, 5)`, then into a `datetime.date`. Print both.""")
def _():
    from datetime import date
    parts = tuple(int(x) for x in "2024-01-05".split("-"))
    print(parts, date(*parts))

@T.q(I, "Numeric types", """
Format the paid amount 4860 as currency (`$4,860.00`), percent (0.9 -> `90.0%`) and scientific notation. Use format specs.""")
def _():
    print(f"${4860:,.2f}", f"{0.9:.1%}", f"{4860:.2e}")

@T.q(I, "Type casting", """
Convert the int 101 to binary, octal and hex strings, then convert each string back to int with `int(text, base)`.""")
def _():
    n = 101
    for text, base in ((bin(n), 2), (oct(n), 8), (hex(n), 16)):
        print(text, int(text, base))

@T.q(I, "None type", """
For each patient, print `email` or `"(no email on file)"` when it is None. Use a conditional expression, not `or`, and
explain in a comment why `or` would also replace an empty string.""")
def _():
    from amerimed import PATIENTS
    for p in PATIENTS:
        email = p["email"] if p["email"] is not None else "(no email on file)"
        print(p["patient_id"], email)
    # `p["email"] or default` would also replace "" and other falsy values.

@T.q(I, "Mapping type", """
Build a dict mapping each Python type name to an example from the practice data: `int` -> a patient_id, `float` -> a charge,
`str` -> a name, `NoneType` -> a missing email, `tuple` -> a DIAGNOSES entry.""")
def _():
    from amerimed import DIAGNOSES, ENCOUNTERS, PATIENTS
    examples = [PATIENTS[0]["patient_id"], ENCOUNTERS[0]["charge"], PATIENTS[0]["name"], PATIENTS[3]["email"], DIAGNOSES[0]]
    print({type(v).__name__: v for v in examples})

# ---------------- Advanced ----------------
@T.q(A, "Numeric types", """
Money should not be stored as float. Compute the total of the `paid` column in `CLAIMS` with `Decimal`, quantised to
cents with `ROUND_HALF_UP`, and compute an 8.25% tax on `Decimal("1250.505")` rounded the same way.""")
def _():
    from decimal import ROUND_HALF_UP, Decimal
    from amerimed import CLAIMS
    cents = Decimal("0.01")
    total = sum(Decimal(str(c["paid"])) for c in CLAIMS)
    print(total.quantize(cents, ROUND_HALF_UP))
    print((Decimal("1250.505") * Decimal("0.0825")).quantize(cents, ROUND_HALF_UP))

@T.q(A, "Type casting", """
Write `infer(text)` that converts raw CSV text into the best Python type: `""`/`"NULL"` -> None, `"true"/"false"` -> bool,
integers -> int, decimals -> float, ISO dates -> `date`, else str. Test on
`["", "NULL", "true", "42", "-7", "3.14", "2024-03-01", "Maria"]`.""")
def _():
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

@T.q(A, "Type checking", """
Write a validator `check(record, schema)` where `schema = {"patient_id": int, "name": str, "email": (str, type(None))}`.
Return a list of error strings for wrong or missing fields. Run it on every `PATIENTS` row plus a bad row
`{"patient_id": "101", "name": None}`.""")
def _():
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

@T.q(A, "Numeric types", """
Show integer precision vs float precision: compute `2 ** 64 + 1` as int and as float and compare. Then show
`float("nan") == float("nan")`, and use `math.isnan` / `math.isinf` on `float("inf")`.""")
def _():
    import math
    big = 2 ** 64 + 1
    print(big, float(big), int(float(big)) == big)
    nan, inf = float("nan"), float("inf")
    print(nan == nan, math.isnan(nan), math.isinf(inf))

@T.q(A, "Sequence types", """
Compare memory use of storing 10,000 patient ids as a `list`, a `tuple`, a `range` and an `array('i')`. Use
`sys.getsizeof` and print the sizes sorted from smallest to largest.""")
def _():
    import sys
    from array import array
    ids = range(100_000, 110_000)
    containers = {"list": list(ids), "tuple": tuple(ids), "range": ids, "array": array("i", ids)}
    for name, size in sorted(((n, sys.getsizeof(c)) for n, c in containers.items()), key=lambda x: x[1]):
        print(f"{name:6} {size:>8} bytes")

@T.q(A, "Mutable vs immutable", """
Explain why dict keys must be hashable: try to use a list `[101, "2024-01-05"]` as a key (catch the TypeError), then fix
it with a tuple. Build a dict `(patient_id, date) -> systolic` from `VITALS`.""")
def _():
    from amerimed import VITALS
    try:
        {[101, "2024-01-05"]: 128}
    except TypeError as e:
        print("TypeError:", e)
    bp = {(v["patient_id"], v["date"]): v["systolic"] for v in VITALS}
    print(bp[(101, "2024-02-02")], len(bp))

@T.q(A, "Type checking", """
`isinstance(True, int)` is True, which breaks naive numeric checks. Write `is_number(x)` that rejects bool and accepts
int, float, Decimal and Fraction using `numbers.Number`. Test it.""")
def _():
    from decimal import Decimal
    from fractions import Fraction
    from numbers import Number

    def is_number(x):
        return isinstance(x, Number) and not isinstance(x, bool)

    print([is_number(v) for v in (1, 2.5, Decimal("1"), Fraction(1, 3), True, "1", None)])

@T.q(A, "Type casting", """
Encode the patient name `"José Müller"` to UTF-8 bytes and to ASCII (replace errors), decode the UTF-8 bytes back, and
show the byte lengths. Explain why the lengths differ.""")
def _():
    name = "José Müller"
    utf8 = name.encode("utf-8")
    ascii_ = name.encode("ascii", errors="replace")
    print(utf8, len(utf8))
    print(ascii_, len(ascii_))
    print(utf8.decode("utf-8") == name)  # é and ü need two bytes each in UTF-8

@T.q(A, "Numeric types", """
Use `fractions.Fraction` to split a $100 bill three ways exactly, then convert to cents with banker's vs half-up rounding.
Show that the three float shares do not add back to exactly 100.""")
def _():
    from decimal import ROUND_HALF_UP, Decimal
    from fractions import Fraction
    share = Fraction(100, 3)
    print(share, share * 3 == 100)
    print(round(float(share), 2), Decimal(str(float(share))).quantize(Decimal("0.01"), ROUND_HALF_UP))
    print(sum([100 / 3] * 3) == 100, sum([round(100 / 3, 2)] * 3))

@T.q(A, "Type checking", """
Use `typing` to annotate a function `total_billed(claims: list[dict[str, object]]) -> float`, then inspect its
annotations with `typing.get_type_hints` and print them.""")
def _():
    from typing import get_type_hints
    from amerimed import CLAIMS

    def total_billed(claims: list[dict[str, object]]) -> float:
        return float(sum(c["billed"] for c in claims))

    print(total_billed(CLAIMS))
    print(get_type_hints(total_billed))

@T.q(A, "Mapping type", """
Build a "column type profile" for `ENCOUNTERS`: for every key, list the set of type names seen and whether any value is
None. Print a table.""")
def _():
    from amerimed import ENCOUNTERS
    profile = {}
    for row in ENCOUNTERS:
        for k, v in row.items():
            profile.setdefault(k, set()).add(type(v).__name__)
    for k, types in profile.items():
        print(f"{k:13} {sorted(types)} nullable={'NoneType' in types}")

@T.q(A, "Set types", """
Show that `frozenset` can be a dict key while `set` cannot: build a dict mapping the frozenset of drugs per patient (from
`PRESCRIPTIONS`) to the list of patient ids that share exactly that drug combination.""")
def _():
    from amerimed import PRESCRIPTIONS
    per_patient = {}
    for rx in PRESCRIPTIONS:
        per_patient.setdefault(rx["patient_id"], set()).add(rx["drug"])
    combos = {}
    for pid, drugs in per_patient.items():
        combos.setdefault(frozenset(drugs), []).append(pid)
    for drugs, pids in combos.items():
        print(sorted(drugs), pids)

@T.q(A, "Type casting", """
Write `parse_bp(text)` returning `(systolic, diastolic)` ints from inputs like `"128/82"`, `" 152 / 95 "`, `"120-80"`.
Raise `ValueError` with a clear message for `"high"` or `"120/"`. Test all five inputs.""")
def _():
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

@T.q(A, "Mutable vs immutable", """
Use `types.MappingProxyType` to give callers a read-only view of a configuration dict. Show that reading works, writing
raises `TypeError`, and changes to the underlying dict are visible through the view.""")
def _():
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

@T.q(A, "Numeric types", """
Using `VITALS`, compute the mean and population standard deviation of systolic pressure with the `statistics` module,
and flag readings more than 1 standard deviation above the mean.""")
def _():
    import statistics as st
    from amerimed import VITALS
    values = [v["systolic"] for v in VITALS]
    mean, sd = st.mean(values), st.pstdev(values)
    print(f"mean={mean:.1f} sd={sd:.1f}")
    print([(v["patient_id"], v["systolic"]) for v in VITALS if v["systolic"] > mean + sd])


# ---------------- Expert ----------------
@T.q(E, "Numeric types (float vs Decimal)", """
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
```""")
def _():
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


@T.q(E, "Type checking and casting", """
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
```""")
def _():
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


@T.q(E, "bool and None", """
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
```""")
def _():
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


@T.q(E, "Sequence, mapping and set types", """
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
```""")
def _():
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


@T.q(E, "Numeric types (int, float, complex)", """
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
```""")
def _():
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
