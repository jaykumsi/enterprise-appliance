import sys; sys.path.insert(0, __file__.rsplit("solutions", 1)[0])  # noqa: E702
from bank import Topic, B, I, A, E

T = Topic("CSVV", "32 · CSV Schema Validation (csvvalidator)", "python-libraries/csvvalidator",
          "Subtopics: defining a CSVValidator with expected header fields, value checks (`add_value_check`), header checks, "
          "record checks, unique checks, running `validate` and writing a validation log. Several answers also show the "
          "same rules in plain Python so you understand what the library does.\n\n"
          "Python 3 note: csvvalidator was written for Python 2. Before calling `add_unique_check`, add "
          "`import csvvalidator; csvvalidator.basestring = str`.", requires=["csvvalidator"])


def _patients_csv(path="patients.csv", extra_rows=()):
    """Helper used by the answers: write PATIENTS (+ optional bad rows) to a CSV file."""
    import csv
    from amerimed import PATIENTS
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(PATIENTS[0]))
        w.writeheader()
        w.writerows(PATIENTS)
        w.writerows(extra_rows)
    return path


# ---------------- Beginner ----------------
@T.q(B, "Creating a validator", """
Create a `CSVValidator` for the fields `("patient_id", "name", "state")` and add a header check. Validate a file with the right header.
Print the number of problems (0).""")
def _():
    import csv
    from csvvalidator import CSVValidator
    with open("p.csv", "w", newline="") as f:
        csv.writer(f).writerows([["patient_id", "name", "state"], ["101", "Maria Lopez", "TX"]])
    v = CSVValidator(("patient_id", "name", "state"))
    v.add_header_check()
    with open("p.csv", newline="") as f:
        print(len(v.validate(csv.reader(f))))

@T.q(B, "Header check", """
Validate a file whose header is wrong (`id,name,state`) and print the problem's `code` and `message`.""")
def _():
    import csv
    from csvvalidator import CSVValidator
    with open("p.csv", "w", newline="") as f:
        csv.writer(f).writerows([["id", "name", "state"], ["101", "Maria Lopez", "TX"]])
    v = CSVValidator(("patient_id", "name", "state"))
    v.add_header_check("EX1", "bad header")
    with open("p.csv", newline="") as f:
        for p in v.validate(csv.reader(f)):
            print(p["code"], p["message"])

@T.q(B, "Value check", """
Add a value check that `patient_id` is an int (`add_value_check("patient_id", int)`). Validate PATIENTS plus a row with id `"10x"`.""")
def _():
    import csv
    from csvvalidator import CSVValidator
    from amerimed import PATIENTS
    path = _patients_csv(extra_rows=[{**PATIENTS[0], "patient_id": "10x"}])
    v = CSVValidator(tuple(PATIENTS[0]))
    v.add_value_check("patient_id", int, "EX2", "patient_id must be an integer")
    with open(path, newline="") as f:
        for p in v.validate(csv.reader(f)):
            print(p["row"], p["field"], p["value"], p["message"])

@T.q(B, "Value check with enumeration", """
Use `csvvalidator.enumeration` to check `state` is one of `TX, NY, IL, CA, FL`. Add a bad row with state `ZZ`.""")
def _():
    import csv
    from csvvalidator import CSVValidator, enumeration
    from amerimed import PATIENTS
    path = _patients_csv(extra_rows=[{**PATIENTS[1], "patient_id": 200, "state": "ZZ"}])
    v = CSVValidator(tuple(PATIENTS[0]))
    v.add_value_check("state", enumeration("TX", "NY", "IL", "CA", "FL"), "EX3", "unknown state")
    with open(path, newline="") as f:
        print([(p["row"], p["value"]) for p in v.validate(csv.reader(f))])

@T.q(B, "Value check with match_pattern", """
Use `match_pattern` to check `dob` looks like `YYYY-MM-DD`. Add a row with dob `03/12/1984`.""")
def _():
    import csv
    from csvvalidator import CSVValidator, match_pattern
    from amerimed import PATIENTS
    path = _patients_csv(extra_rows=[{**PATIENTS[0], "patient_id": 201, "dob": "03/12/1984"}])
    v = CSVValidator(tuple(PATIENTS[0]))
    v.add_value_check("dob", match_pattern(r"\d{4}-\d{2}-\d{2}"), "EX4", "dob must be YYYY-MM-DD")
    with open(path, newline="") as f:
        print([(p["row"], p["value"]) for p in v.validate(csv.reader(f))])

@T.q(B, "Value check with datetime_string", """
Use `datetime_string("%Y-%m-%d")` to reject an impossible date like `1984-02-30`.""")
def _():
    import csv
    from csvvalidator import CSVValidator, datetime_string
    from amerimed import PATIENTS
    path = _patients_csv(extra_rows=[{**PATIENTS[0], "patient_id": 202, "dob": "1984-02-30"}])
    v = CSVValidator(tuple(PATIENTS[0]))
    v.add_value_check("dob", datetime_string("%Y-%m-%d"), "EX5", "invalid date")
    with open(path, newline="") as f:
        print([(p["row"], p["value"], p["message"]) for p in v.validate(csv.reader(f))])

@T.q(B, "Unique check", """
Add a unique check on `patient_id` and validate a file with a duplicated id 101.""")
def _():
    import csv
    from csvvalidator import CSVValidator
    import csvvalidator
    csvvalidator.basestring = str  # Python 3 fix: this old library still uses basestring
    from amerimed import PATIENTS
    path = _patients_csv(extra_rows=[PATIENTS[0]])
    v = CSVValidator(tuple(PATIENTS[0]))
    v.add_unique_check("patient_id", "EX6", "duplicate patient_id")
    with open(path, newline="") as f:
        print([(p["row"], p["key"], p["message"]) for p in v.validate(csv.reader(f))])

@T.q(B, "Record length check", """
Add a record length check and validate a file where one row has too few columns.""")
def _():
    import csv
    from csvvalidator import CSVValidator
    with open("p.csv", "w", newline="") as f:
        f.write("patient_id,name,state\n101,Maria Lopez,TX\n102,James Carter\n")
    v = CSVValidator(("patient_id", "name", "state"))
    v.add_record_length_check("EX7", "wrong number of columns")
    with open("p.csv", newline="") as f:
        print([(p["row"], p["length"], p["message"]) for p in v.validate(csv.reader(f))])

@T.q(B, "Number range", """
Use `number_range_inclusive(0, 10000, float)` to check claim `billed` amounts. Include a bad row with `-5`.""")
def _():
    import csv
    from csvvalidator import CSVValidator, number_range_inclusive
    from amerimed import CLAIMS
    with open("claims.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(CLAIMS[0]))
        w.writeheader()
        w.writerows(CLAIMS + [{**CLAIMS[0], "claim_id": "C-9999", "billed": -5}])
    v = CSVValidator(tuple(CLAIMS[0]))
    v.add_value_check("billed", number_range_inclusive(0, 10000, float), "EX8", "billed out of range")
    with open("claims.csv", newline="") as f:
        print([(p["row"], p["value"]) for p in v.validate(csv.reader(f))])

@T.q(B, "Problem dictionary", """
Print all keys of one problem dict returned by `validate` to see what information you get (code, message, row, field, value...).""")
def _():
    import csv
    from csvvalidator import CSVValidator
    with open("p.csv", "w", newline="") as f:
        f.write("patient_id\nabc\n")
    v = CSVValidator(("patient_id",))
    v.add_value_check("patient_id", int)
    with open("p.csv", newline="") as f:
        print(sorted(v.validate(csv.reader(f))[0].keys()))

@T.q(B, "Plain Python equivalent", """
Without the library, write a plain-Python header check: compare the CSV header with the expected field list and print missing and extra
columns.""")
def _():
    import csv
    with open("p.csv", "w", newline="") as f:
        f.write("patient_id,full_name,state,notes\n")
    expected = ["patient_id", "name", "state"]
    with open("p.csv", newline="") as f:
        header = next(csv.reader(f))
    print("missing:", [c for c in expected if c not in header], "extra:", [c for c in header if c not in expected])

@T.q(B, "Validation log", """
Write every problem as a line `row=<row> field=<field> value=<value> message=<message>` to `validation.log` and print it.""")
def _():
    import csv
    from csvvalidator import CSVValidator, enumeration
    from amerimed import PATIENTS
    path = _patients_csv(extra_rows=[{**PATIENTS[0], "patient_id": "X", "state": "ZZ"}])
    v = CSVValidator(tuple(PATIENTS[0]))
    v.add_value_check("patient_id", int, "E1", "id not int")
    v.add_value_check("state", enumeration("TX", "NY", "IL", "CA", "FL"), "E2", "bad state")
    with open(path, newline="") as f, open("validation.log", "w") as log:
        for p in v.validate(csv.reader(f)):
            log.write(f"row={p['row']} field={p['field']} value={p['value']} message={p['message']}\n")
    print(open("validation.log").read(), end="")

@T.q(B, "Summarize", """
Summarise problems by code with `collections.Counter`, printing `code: count (message)`. (The library's own `write_problems` helper
uses Python 2 dict methods and crashes on Python 3, so build the summary yourself.)""")
def _():
    import csv
    from collections import Counter
    from csvvalidator import CSVValidator, enumeration
    from amerimed import PATIENTS
    path = _patients_csv(extra_rows=[{**PATIENTS[0], "patient_id": "X"}, {**PATIENTS[1], "patient_id": "Y", "state": "ZZ"}])
    v = CSVValidator(tuple(PATIENTS[0]))
    v.add_value_check("patient_id", int, "E1", "id not int")
    v.add_value_check("state", enumeration("TX", "NY", "IL", "CA", "FL"), "E2", "unknown state")
    with open(path, newline="") as f:
        problems = v.validate(csv.reader(f))
    messages = {p["code"]: p["message"] for p in problems}
    for code, n in Counter(p["code"] for p in problems).most_common():
        print(f"{code}: {n} ({messages[code]})")

@T.q(B, "Validation result", """
Return `True/False` from a function `is_valid(path)` depending on whether the validator found any problems; test with a good and a bad file.""")
def _():
    import csv
    from csvvalidator import CSVValidator
    from amerimed import PATIENTS

    def is_valid(path):
        v = CSVValidator(tuple(PATIENTS[0]))
        v.add_header_check()
        v.add_value_check("patient_id", int)
        with open(path, newline="") as f:
            return not v.validate(csv.reader(f))

    print(is_valid(_patients_csv("good.csv")), is_valid(_patients_csv("bad.csv", [{**PATIENTS[0], "patient_id": "?"}])))

@T.q(B, "Multiple fields", """
Add value checks for several fields at once by looping over a dict `{field: checker}` (patient_id int, gender M/F, region one of 4).""")
def _():
    import csv
    from csvvalidator import CSVValidator, enumeration
    from amerimed import PATIENTS
    path = _patients_csv(extra_rows=[{**PATIENTS[0], "patient_id": 300, "gender": "X", "region": "Mars"}])
    checks = {"patient_id": int, "gender": enumeration("M", "F"), "region": enumeration("North", "South", "West", "East")}
    v = CSVValidator(tuple(PATIENTS[0]))
    for field, fn in checks.items():
        v.add_value_check(field, fn, f"E-{field}", f"invalid {field}")
    with open(path, newline="") as f:
        print([(p["field"], p["value"]) for p in v.validate(csv.reader(f))])

# ---------------- Intermediate ----------------
@T.q(I, "Record check", """
Add a record check (a function receiving the whole row dict) that raises `RecordError` when `paid > billed` for claims.""")
def _():
    import csv
    from csvvalidator import CSVValidator, RecordError
    from amerimed import CLAIMS

    def paid_not_above_billed(r):
        if float(r["paid"]) > float(r["billed"]):
            raise RecordError("EX10", "paid exceeds billed")

    with open("claims.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(CLAIMS[0]))
        w.writeheader()
        w.writerows(CLAIMS + [{**CLAIMS[0], "claim_id": "C-9001", "paid": 999}])
    v = CSVValidator(tuple(CLAIMS[0]))
    v.add_record_check(paid_not_above_billed)
    with open("claims.csv", newline="") as f:
        print([(p["row"], p["code"], p["message"]) for p in v.validate(csv.reader(f))])

@T.q(I, "Custom value checks", """
Write a custom value checker function for US phone numbers (raise `ValueError` if invalid; allow empty) and use it with
`add_value_check`.""")
def _():
    import csv
    import re
    from csvvalidator import CSVValidator
    from amerimed import PATIENTS

    def us_phone(value):
        if value and not re.fullmatch(r"\d{3}-\d{3}-\d{4}", value):
            raise ValueError(value)

    path = _patients_csv(extra_rows=[{**PATIENTS[0], "patient_id": 301, "phone": "555-01"}])
    v = CSVValidator(tuple(PATIENTS[0]))
    v.add_value_check("phone", us_phone, "EX11", "invalid phone")
    with open(path, newline="") as f:
        print([(p["row"], p["value"]) for p in v.validate(csv.reader(f))])

@T.q(I, "Composite unique check", """
Add a unique check on a combination of fields `("patient_id", "date")` for VITALS so the same patient can't have two readings on the
same day.""")
def _():
    import csv
    from csvvalidator import CSVValidator
    import csvvalidator
    csvvalidator.basestring = str  # Python 3 fix: this old library still uses basestring
    from amerimed import VITALS
    with open("vitals.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(VITALS[0]))
        w.writeheader()
        w.writerows(VITALS + [{**VITALS[0], "systolic": 130}])
    v = CSVValidator(tuple(VITALS[0]))
    v.add_unique_check(("patient_id", "date"), "EX12", "duplicate reading")
    with open("vitals.csv", newline="") as f:
        print([(p["row"], p["key"]) for p in v.validate(csv.reader(f))])

@T.q(I, "Optional fields", """
Allow empty values for optional fields: write a wrapper `optional(checker)` that skips the check when the value is empty, and use it for
`email` (must contain `@` when present).""")
def _():
    import csv
    from csvvalidator import CSVValidator
    from amerimed import PATIENTS

    def optional(checker):
        def check(value):
            if value != "":
                checker(value)
        return check

    def has_at(value):
        if "@" not in value:
            raise ValueError(value)

    path = _patients_csv(extra_rows=[{**PATIENTS[0], "patient_id": 302, "email": "nope"}])
    v = CSVValidator(tuple(PATIENTS[0]))
    v.add_value_check("email", optional(has_at), "EX13", "invalid email")
    with open(path, newline="") as f:
        print([(p["row"], p["value"]) for p in v.validate(csv.reader(f))])

@T.q(I, "Limiting problems", """
Validate a 1,000-row file with many errors but stop after the first 5 problems using `validate(..., limit=5)`.""")
def _():
    import csv
    from csvvalidator import CSVValidator
    with open("many.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["patient_id"])
        w.writerows([[f"bad{i}"] for i in range(1000)])
    v = CSVValidator(("patient_id",))
    v.add_value_check("patient_id", int)
    with open("many.csv", newline="") as f:
        print(len(v.validate(csv.reader(f), limit=5)))

@T.q(I, "Summarize problems", """
Group validation problems by `(field, code)` with a Counter to produce a summary table, for a file containing several kinds of errors.""")
def _():
    import csv
    from collections import Counter
    from csvvalidator import CSVValidator, enumeration
    from amerimed import PATIENTS
    bad = [{**PATIENTS[0], "patient_id": "a", "state": "ZZ"}, {**PATIENTS[1], "patient_id": "b"}, {**PATIENTS[2], "state": "QQ"}]
    path = _patients_csv(extra_rows=bad)
    v = CSVValidator(tuple(PATIENTS[0]))
    v.add_value_check("patient_id", int, "E1", "id")
    v.add_value_check("state", enumeration("TX", "NY", "IL", "CA", "FL"), "E2", "state")
    with open(path, newline="") as f:
        print(Counter((p["field"], p["code"]) for p in v.validate(csv.reader(f))))

@T.q(I, "Cross-file check", """
Validate that every `patient_id` in an encounters CSV exists in the patients CSV (referential integrity) using a record check that
closes over a set of known ids.""")
def _():
    import csv
    from csvvalidator import CSVValidator, RecordError
    from amerimed import ENCOUNTERS, PATIENTS
    known = {str(p["patient_id"]) for p in PATIENTS}
    with open("enc.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(ENCOUNTERS[0]))
        w.writeheader()
        w.writerows(ENCOUNTERS + [{**ENCOUNTERS[0], "encounter_id": 2000, "patient_id": 999}])

    def patient_exists(r):
        if r["patient_id"] not in known:
            raise RecordError("FK1", f"unknown patient {r['patient_id']}")

    v = CSVValidator(tuple(ENCOUNTERS[0]))
    v.add_record_check(patient_exists)
    with open("enc.csv", newline="") as f:
        print([(p["row"], p["message"]) for p in v.validate(csv.reader(f))])

@T.q(I, "Plain Python validator", """
Implement a minimal validator class in plain Python with `add_value_check(field, fn, code)`, `add_unique_check(field)` and
`validate(rows)` returning problem dicts like csvvalidator. Use it on PATIENTS with a duplicate.""")
def _():
    from amerimed import PATIENTS

    class MiniValidator:
        def __init__(self):
            self.value_checks, self.unique = [], []

        def add_value_check(self, field, fn, code):
            self.value_checks.append((field, fn, code))

        def add_unique_check(self, field):
            self.unique.append(field)

        def validate(self, rows):
            problems, seen = [], {f: set() for f in self.unique}
            for i, row in enumerate(rows, 2):
                for field, fn, code in self.value_checks:
                    try:
                        fn(row[field])
                    except (ValueError, TypeError):
                        problems.append({"row": i, "field": field, "code": code, "value": row[field]})
                for f in self.unique:
                    if row[f] in seen[f]:
                        problems.append({"row": i, "field": f, "code": "UNIQUE", "value": row[f]})
                    seen[f].add(row[f])
            return problems

    v = MiniValidator()
    v.add_value_check("patient_id", int, "INT")
    v.add_unique_check("patient_id")
    print(v.validate(PATIENTS + [PATIENTS[0], {**PATIENTS[0], "patient_id": "x"}]))

@T.q(I, "Header strictness", """
Compare strict header checking with tolerant checking: strip spaces and lower-case header names before validating, so `" Patient_ID"`
matches `patient_id`. Show the tolerant version passes.""")
def _():
    import csv
    from csvvalidator import CSVValidator
    with open("p.csv", "w", newline="") as f:
        f.write(" Patient_ID,NAME ,state\n101,Maria Lopez,TX\n")
    v = CSVValidator(("patient_id", "name", "state"))
    v.add_header_check()
    with open("p.csv", newline="") as f:
        strict = v.validate(csv.reader(f))
    with open("p.csv", newline="") as f:
        r = csv.reader(f)
        header = [h.strip().lower() for h in next(r)]
        tolerant = v.validate(iter([header, *r]))
    print(len(strict), len(tolerant))

@T.q(I, "Date logic checks", """
Add a record check that encounter dates are not in the future (relative to 2024-06-01) and not before the patient's dob (join with
PATIENTS).""")
def _():
    import csv
    from datetime import date
    from csvvalidator import CSVValidator, RecordError
    from amerimed import ENCOUNTERS, PATIENTS
    dob = {str(p["patient_id"]): p["dob"] for p in PATIENTS}
    with open("enc.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(ENCOUNTERS[0]))
        w.writeheader()
        w.writerows(ENCOUNTERS + [{**ENCOUNTERS[0], "date": "2030-01-01"}, {**ENCOUNTERS[4], "date": "1960-01-01"}])

    def date_logic(r):
        d = date.fromisoformat(r["date"])
        if d > date(2024, 6, 1):
            raise RecordError("D1", "date in future")
        if r["date"] < dob[r["patient_id"]]:
            raise RecordError("D2", "encounter before birth")

    v = CSVValidator(tuple(ENCOUNTERS[0]))
    v.add_record_check(date_logic)
    with open("enc.csv", newline="") as f:
        print([(p["row"], p["code"]) for p in v.validate(csv.reader(f))])

@T.q(I, "Validation context", """
Each problem includes a `context` you pass to `validate(..., context=...)`. Validate two files with contexts `{"file": name}` and print
which file each problem came from.""")
def _():
    import csv
    from csvvalidator import CSVValidator
    from amerimed import PATIENTS
    a = _patients_csv("site_a.csv", [{**PATIENTS[0], "patient_id": "bad"}])
    b = _patients_csv("site_b.csv", [{**PATIENTS[1], "patient_id": "oops"}])
    v = CSVValidator(tuple(PATIENTS[0]))
    v.add_value_check("patient_id", int)
    for path in (a, b):
        with open(path, newline="") as f:
            print([(p["context"]["file"], p["value"]) for p in v.validate(csv.reader(f), context={"file": path})])

@T.q(I, "Skip checks", """
Use `add_skip(fn)` to skip validating rows that are marked as test data (`name` starts with `TEST`).""")
def _():
    import csv
    from csvvalidator import CSVValidator
    from amerimed import PATIENTS
    path = _patients_csv(extra_rows=[{**PATIENTS[0], "patient_id": "x", "name": "TEST Patient"}])
    v = CSVValidator(tuple(PATIENTS[0]))
    v.add_value_check("patient_id", int)
    v.add_skip(lambda r: r["name"].startswith("TEST"))
    with open(path, newline="") as f:
        print(len(v.validate(csv.reader(f))))

@T.q(I, "Exit codes", """
Write a validation script function `main(path)` that prints problems and returns exit code 0 (valid) or 1 (invalid), as a CI pipeline
would expect.""")
def _():
    import csv
    from csvvalidator import CSVValidator
    from amerimed import PATIENTS

    def main(path):
        v = CSVValidator(tuple(PATIENTS[0]))
        v.add_header_check()
        v.add_value_check("patient_id", int, "E1", "id must be int")
        with open(path, newline="") as f:
            problems = v.validate(csv.reader(f))
        for p in problems:
            print(f"  {path}:{p.get('row', 1)} {p['message']}")
        return 1 if problems else 0

    print(main(_patients_csv("ok.csv")), main(_patients_csv("bad.csv", [{**PATIENTS[0], "patient_id": "?"}])))

@T.q(I, "Numeric precision", """
Validate that money columns have at most 2 decimal places using `decimal.Decimal` in a custom check (`"144.001"` should fail).""")
def _():
    import csv
    from decimal import Decimal, InvalidOperation
    from csvvalidator import CSVValidator
    from amerimed import CLAIMS

    def money(value):
        try:
            if Decimal(value).as_tuple().exponent < -2:
                raise ValueError(value)
        except InvalidOperation:
            raise ValueError(value)

    with open("claims.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(CLAIMS[0]))
        w.writeheader()
        w.writerows(CLAIMS + [{**CLAIMS[0], "paid": "144.001"}])
    v = CSVValidator(tuple(CLAIMS[0]))
    for col in ("billed", "paid"):
        v.add_value_check(col, money, "M1", f"{col} must have <= 2 decimals")
    with open("claims.csv", newline="") as f:
        print([(p["row"], p["value"]) for p in v.validate(csv.reader(f))])

@T.q(I, "Reusable validator factory", """
Write `build_validator(spec)` that creates a CSVValidator from a declarative spec dict
`{"fields": [...], "values": {field: check}, "unique": [...]}`. Build validators for patients and claims from specs.""")
def _():
    import csv
    from csvvalidator import CSVValidator, enumeration
    import csvvalidator
    csvvalidator.basestring = str  # Python 3 fix: this old library still uses basestring
    from amerimed import CLAIMS

    def build_validator(spec):
        v = CSVValidator(tuple(spec["fields"]))
        v.add_header_check()
        for field, check in spec.get("values", {}).items():
            v.add_value_check(field, check, f"V-{field}", f"invalid {field}")
        for key in spec.get("unique", []):
            v.add_unique_check(key, f"U-{key}", f"duplicate {key}")
        return v

    claims_spec = {"fields": list(CLAIMS[0]), "values": {"billed": float, "status": enumeration("Paid", "Denied", "Pending")},
                   "unique": ["claim_id"]}
    with open("claims.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(CLAIMS[0]))
        w.writeheader()
        w.writerows(CLAIMS + [{**CLAIMS[0], "status": "Lost"}])
    with open("claims.csv", newline="") as f:
        print([(p["code"], p["row"]) for p in build_validator(claims_spec).validate(csv.reader(f))])

# ---------------- Advanced ----------------
@T.q(A, "Full pipeline", """
Build a complete validation pipeline for an encounters upload: header, record length, types (ids int, date ISO, charge float or empty),
enumerations (type, status), uniqueness of encounter_id, referential integrity with PATIENTS/PROVIDERS and a business rule (Closed
encounters must have a charge). Print a summarised report.""")
def _():
    import csv
    from collections import Counter
    from csvvalidator import CSVValidator, RecordError, datetime_string, enumeration
    import csvvalidator
    csvvalidator.basestring = str  # Python 3 fix: this old library still uses basestring
    from amerimed import ENCOUNTERS, PATIENTS, PROVIDERS
    bad = [{**ENCOUNTERS[0]}, {**ENCOUNTERS[1], "encounter_id": 3001, "patient_id": 999},
           {**ENCOUNTERS[2], "encounter_id": 3002, "status": "Closed", "charge": ""},
           {**ENCOUNTERS[3], "encounter_id": 3003, "type": "Telepathy", "date": "2024-02-30"}]
    with open("upload.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(ENCOUNTERS[0]))
        w.writeheader()
        w.writerows(ENCOUNTERS + bad)
    pids = {str(p["patient_id"]) for p in PATIENTS}
    provs = {str(p["provider_id"]) for p in PROVIDERS}

    def optional_float(v):
        if v != "":
            float(v)

    def references(r):
        if r["patient_id"] not in pids:
            raise RecordError("FK-PATIENT", "unknown patient")
        if r["provider_id"] not in provs:
            raise RecordError("FK-PROVIDER", "unknown provider")

    def closed_has_charge(r):
        if r["status"] == "Closed" and r["charge"] == "":
            raise RecordError("RULE-CHARGE", "closed encounter without charge")

    v = CSVValidator(tuple(ENCOUNTERS[0]))
    v.add_header_check("HEADER", "bad header")
    v.add_record_length_check("LENGTH", "wrong column count")
    v.add_value_check("encounter_id", int, "TYPE-ID", "bad id")
    v.add_value_check("date", datetime_string("%Y-%m-%d"), "TYPE-DATE", "bad date")
    v.add_value_check("charge", optional_float, "TYPE-CHARGE", "bad charge")
    v.add_value_check("type", enumeration("Outpatient", "Inpatient", "Emergency"), "ENUM-TYPE", "bad type")
    v.add_value_check("status", enumeration("Open", "Closed"), "ENUM-STATUS", "bad status")
    v.add_unique_check("encounter_id", "UNIQUE-ID", "duplicate id")
    v.add_record_check(references)
    v.add_record_check(closed_has_charge)
    with open("upload.csv", newline="") as f:
        problems = v.validate(csv.reader(f))
    print(sorted(Counter(p["code"] for p in problems).items()))

@T.q(A, "Streaming validation", """
Validate a 200,000-row file in a streaming way and report the time and number of problems, then compare speed with a plain-Python loop
doing the same int + enumeration checks.""")
def _():
    import csv
    import random
    import time
    from csvvalidator import CSVValidator, enumeration
    random.seed(2)
    with open("big.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["id", "status"])
        w.writerows([i if random.random() > 0.001 else "x", random.choice(["Paid", "Denied", "Pending", "Lost"])]
                    for i in range(200_000))
    v = CSVValidator(("id", "status"))
    v.add_value_check("id", int)
    v.add_value_check("status", enumeration("Paid", "Denied", "Pending"))
    t0 = time.perf_counter()
    with open("big.csv", newline="") as f:
        lib = len(v.validate(csv.reader(f)))
    t1 = time.perf_counter()
    plain = 0
    with open("big.csv", newline="") as f:
        for row in csv.DictReader(f):
            plain += (not row["id"].lstrip("-").isdigit()) + (row["status"] not in {"Paid", "Denied", "Pending"})
    t2 = time.perf_counter()
    print(lib == plain, lib > 0, "timed:", t1 - t0 > 0 and t2 - t1 > 0)

@T.q(A, "Error report for users", """
Turn raw problems into a user-friendly HTML table report (`report.html`) with row, column, value and a human message; escape values
with `html.escape` because the CSV may contain `<script>`.""")
def _():
    import csv
    import html
    from csvvalidator import CSVValidator
    from amerimed import PATIENTS
    path = _patients_csv(extra_rows=[{**PATIENTS[0], "patient_id": "<script>alert(1)</script>"}])
    v = CSVValidator(tuple(PATIENTS[0]))
    v.add_value_check("patient_id", int, "E1", "Patient ID must be a whole number")
    with open(path, newline="") as f:
        problems = v.validate(csv.reader(f))
    rows = "".join(f"<tr><td>{p['row']}</td><td>{html.escape(p['field'])}</td><td>{html.escape(str(p['value']))}</td>"
                   f"<td>{html.escape(p['message'])}</td></tr>" for p in problems)
    with open("report.html", "w") as f:
        f.write(f"<table><tr><th>Row</th><th>Column</th><th>Value</th><th>Problem</th></tr>{rows}</table>")
    print("<script>" not in open("report.html").read(), open("report.html").read()[:80])

@T.q(A, "Auto-fix", """
After validation, auto-fix the fixable problems (trim spaces, upper-case states, convert `MM/DD/YYYY` dates to ISO) and re-validate to
show only unfixable problems remain. Write the fixed file.""")
def _():
    import csv
    import re
    from csvvalidator import CSVValidator, enumeration, match_pattern
    from amerimed import PATIENTS
    bad = [{**PATIENTS[0], "patient_id": 401, "state": " tx ", "dob": "03/12/1984"},
           {**PATIENTS[1], "patient_id": 402, "state": "ZZ"}]
    path = _patients_csv(extra_rows=bad)

    def make_validator():
        v = CSVValidator(tuple(PATIENTS[0]))
        v.add_value_check("state", enumeration("TX", "NY", "IL", "CA", "FL"), "S", "state")
        v.add_value_check("dob", match_pattern(r"\d{4}-\d{2}-\d{2}"), "D", "dob")
        return v

    def fix(row):
        row["state"] = row["state"].strip().upper()
        if m := re.fullmatch(r"(\d{2})/(\d{2})/(\d{4})", row["dob"]):
            row["dob"] = f"{m[3]}-{m[1]}-{m[2]}"
        return row

    with open(path, newline="") as f:
        print("before:", len(make_validator().validate(csv.reader(f))))
    with open(path, newline="") as f:
        r = csv.DictReader(f)
        rows, fields = [fix(row) for row in r], r.fieldnames
    with open("fixed.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    with open("fixed.csv", newline="") as f:
        print("after:", [(p["row"], p["value"]) for p in make_validator().validate(csv.reader(f))])

@T.q(A, "Validation as tests", """
Express data-quality rules as pytest-style test functions that run csvvalidator over a file and assert no problems; run them manually
and report pass/fail per rule.""")
def _():
    import csv
    from csvvalidator import CSVValidator, enumeration
    import csvvalidator
    csvvalidator.basestring = str  # Python 3 fix: this old library still uses basestring
    from amerimed import PATIENTS
    path = _patients_csv(extra_rows=[{**PATIENTS[0], "patient_id": 101, "state": "TX"}])

    def problems(setup):
        v = CSVValidator(tuple(PATIENTS[0]))
        setup(v)
        with open(path, newline="") as f:
            return v.validate(csv.reader(f))

    def test_ids_are_ints():
        assert not problems(lambda v: v.add_value_check("patient_id", int))

    def test_ids_unique():
        assert not problems(lambda v: v.add_unique_check("patient_id"))

    def test_states_known():
        assert not problems(lambda v: v.add_value_check("state", enumeration("TX", "NY", "IL", "CA", "FL")))

    for test in (test_ids_are_ints, test_ids_unique, test_states_known):
        try:
            test()
            print("PASS", test.__name__)
        except AssertionError:
            print("FAIL", test.__name__)

@T.q(A, "Severity levels", """
Add severity to rules (`ERROR` blocks the load, `WARNING` only reports). Missing email is a WARNING, bad patient_id an ERROR. Decide
whether the file can be loaded.""")
def _():
    import csv
    from csvvalidator import CSVValidator
    from amerimed import PATIENTS
    path = _patients_csv(extra_rows=[{**PATIENTS[0], "patient_id": 500, "email": ""}])
    severity = {"E-ID": "ERROR", "W-EMAIL": "WARNING"}

    def present(v):
        if not v:
            raise ValueError

    v = CSVValidator(tuple(PATIENTS[0]))
    v.add_value_check("patient_id", int, "E-ID", "bad id")
    v.add_value_check("email", present, "W-EMAIL", "missing email")
    with open(path, newline="") as f:
        problems = v.validate(csv.reader(f))
    by_level = {lvl: [p["row"] for p in problems if severity[p["code"]] == lvl] for lvl in ("ERROR", "WARNING")}
    print(by_level, "load allowed:", not by_level["ERROR"])

@T.q(A, "Statistical checks", """
Add a statistical record check: flag claims whose `billed` is more than 3 standard deviations from the payer's mean (computed in a first
pass). Generate 200 claims with two outliers.""")
def _():
    import csv
    import random
    import statistics
    from csvvalidator import CSVValidator, RecordError
    random.seed(4)
    rows = [{"claim_id": f"C-{i}", "payer": random.choice(["Aetna", "Cigna"]), "billed": round(random.gauss(500, 50), 2)}
            for i in range(200)]
    rows[10]["billed"], rows[150]["billed"] = 5000.0, 4800.0
    with open("c.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["claim_id", "payer", "billed"])
        w.writeheader()
        w.writerows(rows)
    by_payer = {}
    for r in rows:
        by_payer.setdefault(r["payer"], []).append(r["billed"])
    stats = {p: (statistics.mean(v), statistics.pstdev(v)) for p, v in by_payer.items()}

    def outlier(r):
        mean, sd = stats[r["payer"]]
        if abs(float(r["billed"]) - mean) > 3 * sd:
            raise RecordError("OUTLIER", "billed amount is an outlier")

    v = CSVValidator(("claim_id", "payer", "billed"))
    v.add_record_check(outlier)
    with open("c.csv", newline="") as f:
        print([p["row"] for p in v.validate(csv.reader(f))])

@T.q(A, "Schema from metadata", """
Generate csvvalidator checks automatically from a JSON metadata file describing columns (`type`, `required`, `allowed`, `pattern`), so
data stewards can change rules without code. Validate CLAIMS with a couple of bad rows.""")
def _():
    import csv
    import json
    import re
    from csvvalidator import CSVValidator
    from amerimed import CLAIMS
    meta = {"claim_id": {"type": "str", "required": True, "pattern": r"C-\d{4}"},
            "billed": {"type": "float", "required": True}, "status": {"type": "str", "allowed": ["Paid", "Denied", "Pending"]}}
    with open("meta.json", "w") as f:
        json.dump(meta, f)
    with open("claims.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(CLAIMS[0]))
        w.writeheader()
        w.writerows(CLAIMS + [{**CLAIMS[0], "claim_id": "BAD", "billed": ""}, {**CLAIMS[1], "status": "Lost"}])

    def make_check(spec):
        cast = {"str": str, "float": float, "int": int}[spec["type"]]

        def check(value):
            if value == "":
                if spec.get("required"):
                    raise ValueError("required")
                return
            cast(value)
            if "allowed" in spec and value not in spec["allowed"]:
                raise ValueError("not allowed")
            if "pattern" in spec and not re.fullmatch(spec["pattern"], value):
                raise ValueError("pattern")
        return check

    v = CSVValidator(tuple(CLAIMS[0]))
    for col, spec in json.load(open("meta.json")).items():
        v.add_value_check(col, make_check(spec), f"META-{col}", f"{col} violates metadata")
    with open("claims.csv", newline="") as f:
        print([(p["row"], p["field"]) for p in v.validate(csv.reader(f))])

@T.q(A, "Comparing libraries", """
Validate the same file with csvvalidator and with `jsonschema` (convert each row to a typed dict and validate against a JSON Schema).
Show both find the same bad rows.""")
def _():
    import csv
    import jsonschema
    from csvvalidator import CSVValidator, enumeration
    from amerimed import PATIENTS
    path = _patients_csv(extra_rows=[{**PATIENTS[0], "patient_id": "x"}, {**PATIENTS[1], "patient_id": 600, "state": "ZZ"}])
    v = CSVValidator(tuple(PATIENTS[0]))
    v.add_value_check("patient_id", int)
    v.add_value_check("state", enumeration("TX", "NY", "IL", "CA", "FL"))
    with open(path, newline="") as f:
        lib_rows = sorted({p["row"] for p in v.validate(csv.reader(f))})
    schema = {"type": "object", "properties": {"patient_id": {"type": "string", "pattern": r"^\d+$"},
                                               "state": {"enum": ["TX", "NY", "IL", "CA", "FL"]}}}
    validator = jsonschema.Draft202012Validator(schema)
    with open(path, newline="") as f:
        js_rows = [i for i, row in enumerate(csv.DictReader(f), 2) if list(validator.iter_errors(row))]
    print(lib_rows, js_rows, lib_rows == js_rows)

@T.q(A, "Incremental validation", """
Validate only new rows appended since the last run: store the last validated row count in a state file and validate the tail of the file
on the next run (keeping uniqueness across runs by also storing seen ids).""")
def _():
    import csv
    import json
    import os
    from csvvalidator import CSVValidator
    from amerimed import PATIENTS

    def run(path, state="state.json"):
        st = json.load(open(state)) if os.path.exists(state) else {"rows": 0, "ids": []}
        seen = set(st["ids"])
        v = CSVValidator(tuple(PATIENTS[0]))
        v.add_value_check("patient_id", int)
        with open(path, newline="") as f:
            r = csv.reader(f)
            header = next(r)
            rows = list(r)
        new = rows[st["rows"]:]
        problems = v.validate(iter([header, *new]))
        dups = [row[0] for row in new if row[0] in seen]
        seen |= {row[0] for row in new}
        json.dump({"rows": len(rows), "ids": sorted(seen)}, open(state, "w"))
        return len(new), len(problems), dups

    path = _patients_csv("feed.csv")
    print(run(path))
    with open(path, "a", newline="") as f:
        csv.writer(f).writerows([[101, *list(PATIENTS[0].values())[1:]], ["bad", *list(PATIENTS[1].values())[1:]]])
    print(run(path))

@T.q(A, "Validating encodings and BOM", """
Real uploads may be in Windows-1252 or have a UTF-8 BOM, which breaks the header check (`\\ufeffpatient_id`). Detect the BOM, decode
correctly (try utf-8-sig then cp1252), and validate.""")
def _():
    import csv
    import io
    from csvvalidator import CSVValidator
    raw_bom = "﻿patient_id,name\n101,José Müller\n".encode("utf-8")
    raw_1252 = "patient_id,name\n102,Zoë Smith\n".encode("cp1252")

    def decode(raw):
        for enc in ("utf-8-sig", "cp1252"):
            try:
                return raw.decode(enc)
            except UnicodeDecodeError:
                continue
        raise ValueError("unknown encoding")

    v = CSVValidator(("patient_id", "name"))
    v.add_header_check()
    print(len(v.validate(csv.reader(io.StringIO(raw_bom.decode("utf-8"))))), "problems with naive utf-8")
    for raw in (raw_bom, raw_1252):
        text = decode(raw)
        print(len(v.validate(csv.reader(io.StringIO(text)))), text.splitlines()[1])

@T.q(A, "Quarantine bad rows", """
Split an upload into `clean.csv` and `quarantine.csv` (with an extra `errors` column listing problems per row), using the problem
`row` numbers from csvvalidator.""")
def _():
    import csv
    from collections import defaultdict
    from csvvalidator import CSVValidator, enumeration
    from amerimed import PATIENTS
    path = _patients_csv(extra_rows=[{**PATIENTS[0], "patient_id": "x"}, {**PATIENTS[2], "patient_id": 700, "state": "ZZ"}])
    v = CSVValidator(tuple(PATIENTS[0]))
    v.add_value_check("patient_id", int, "E1", "patient_id not int")
    v.add_value_check("state", enumeration("TX", "NY", "IL", "CA", "FL"), "E2", "unknown state")
    with open(path, newline="") as f:
        errors = defaultdict(list)
        for p in v.validate(csv.reader(f)):
            errors[p["row"]].append(p["message"])
    with open(path, newline="") as f, open("clean.csv", "w", newline="") as c, open("quarantine.csv", "w", newline="") as q:
        r = csv.DictReader(f)
        wc = csv.DictWriter(c, fieldnames=r.fieldnames)
        wq = csv.DictWriter(q, fieldnames=[*r.fieldnames, "errors"])
        wc.writeheader()
        wq.writeheader()
        for i, row in enumerate(r, 2):
            (wq.writerow({**row, "errors": "; ".join(errors[i])}) if i in errors else wc.writerow(row))
    print(len(open("clean.csv").read().splitlines()) - 1, open("quarantine.csv").read().splitlines()[1:])

@T.q(A, "Configurable thresholds", """
Reject the whole file only when more than X% of rows have errors (configurable, e.g. 5%); otherwise accept and quarantine. Test with 2%
and 10% error rates on generated data.""")
def _():
    import csv
    import random
    from csvvalidator import CSVValidator

    def check(error_rate, threshold=0.05, n=500):
        random.seed(int(error_rate * 100))
        with open("gen.csv", "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["id"])
            w.writerows(["bad" if random.random() < error_rate else i] for i in range(n))
        v = CSVValidator(("id",))
        v.add_value_check("id", int)
        with open("gen.csv", newline="") as f:
            bad_rows = {p["row"] for p in v.validate(csv.reader(f))}
        rate = len(bad_rows) / n
        return round(rate, 3), "REJECT" if rate > threshold else "ACCEPT"

    print(check(0.02), check(0.10))

@T.q(A, "Library maintenance risk", """
csvvalidator is unmaintained (Python 2 code paths). Write a thin adapter `Validator` with the same `add_value_check` / `add_unique_check`
/ `validate` API that delegates to csvvalidator when it works and falls back to your own implementation for unique checks, so the rest of
your code doesn't depend on the library's quirks. Show both paths produce the same problems.""")
def _():
    import csv
    from csvvalidator import CSVValidator
    from amerimed import PATIENTS

    class Validator:
        def __init__(self, fields):
            self._lib = CSVValidator(tuple(fields))
            self._unique = []

        def add_value_check(self, field, fn, code="VALUE", message="invalid value"):
            self._lib.add_value_check(field, fn, code, message)

        def add_unique_check(self, field, code="UNIQUE", message="duplicate"):
            self._unique.append((field, code, message))  # avoid the library's Python 2 code path

        def validate(self, rows):
            rows = list(rows)
            problems = self._lib.validate(iter(rows))
            header = rows[0]
            for field, code, message in self._unique:
                seen, idx = set(), header.index(field)
                for n, row in enumerate(rows[1:], 2):
                    if row[idx] in seen:
                        problems.append({"code": code, "message": message, "row": n, "key": row[idx]})
                    seen.add(row[idx])
            return problems

    path = _patients_csv(extra_rows=[PATIENTS[0], {**PATIENTS[1], "patient_id": "z"}])
    v = Validator(PATIENTS[0])
    v.add_value_check("patient_id", int, "E1", "not int")
    v.add_unique_check("patient_id")
    with open(path, newline="") as f:
        mine = sorted((p["code"], p["row"]) for p in v.validate(csv.reader(f)))
    import csvvalidator
    csvvalidator.basestring = str
    lib = CSVValidator(tuple(PATIENTS[0]))
    lib.add_value_check("patient_id", int, "E1", "not int")
    lib.add_unique_check("patient_id", "UNIQUE", "duplicate")
    with open(path, newline="") as f:
        theirs = sorted((p["code"], p["row"]) for p in lib.validate(csv.reader(f)))
    print(mine, mine == theirs)

@T.q(A, "Documentation", """
Generate a human-readable data dictionary (Markdown table) from your validator configuration (column, rule, error code) so the rules
are documented automatically. Use the declarative spec approach.""")
def _():
    spec = [("patient_id", "integer, unique", "E-ID"), ("name", "first and last name", "E-NAME"),
            ("dob", "date YYYY-MM-DD, not in future", "E-DOB"), ("state", "one of TX, NY, IL, CA, FL", "E-STATE"),
            ("email", "optional, must contain @", "W-EMAIL")]
    lines = ["| Column | Rule | Code |", "|---|---|---|"] + [f"| `{c}` | {r} | {code} |" for c, r, code in spec]
    with open("DATA_DICTIONARY.md", "w") as f:
        f.write("\n".join(lines) + "\n")
    print(open("DATA_DICTIONARY.md").read(), end="")


# ---------------- Expert ----------------
@T.q(E, "Building a validator from a schema", r"""
Hard-coding checks does not scale. Write `validator_from_schema(schema)` that builds a `CSVValidator` from a plain dict
`{field: {"type": int|float|str, "required": bool, "choices": [...], "pattern": regex, "min": x, "max": y}}` plus
`"__unique__": [fields]`. **Trap:** csvvalidator throws away the `ValueError` message, so register **one value check
per rule** with its own code (`EX_REQUIRED_<field>`, `EX_TYPE_<field>`, `EX_CHOICES_<field>`, `EX_PATTERN_<field>`,
`EX_RANGE_<field>`). Optional fields accept an empty string; a value of the wrong type should only raise the type
code (the other rules pass). Return problem codes per row number, sorted.

Acceptance checks:

```python
import csv
from amerimed import PATIENTS
schema = {"patient_id": {"type": int, "required": True, "min": 100, "max": 999},
          "name": {"type": str, "required": True},
          "gender": {"type": str, "required": True, "choices": ["M", "F", "X"]},
          "state": {"type": str, "required": True, "pattern": r"[A-Z]{2}"},
          "email": {"type": str, "required": False, "pattern": r"[^@\s]+@[^@\s]+\.[a-z]+"},
          "__unique__": ["patient_id"]}
bad = [{"patient_id": "101", "name": "Dup", "gender": "F", "state": "TX", "email": ""},
       {"patient_id": "abc", "name": "", "gender": "Q", "state": "Texas", "email": "nope"},
       {"patient_id": "1500", "name": "Big", "gender": "M", "state": "ny", "email": "big@example.com"}]
fields = ["patient_id", "name", "gender", "state", "email"]
with open("p.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=fields)
    w.writeheader()
    w.writerows({k: p[k] or "" for k in fields} for p in PATIENTS)
    w.writerows(bad)
assert validate_file(validator_from_schema(schema), "p.csv") == {
    10: ["EX_UNIQUE"],
    11: ["EX_CHOICES_gender", "EX_PATTERN_email", "EX_PATTERN_state", "EX_REQUIRED_name", "EX_TYPE_patient_id"],
    12: ["EX_PATTERN_state", "EX_RANGE_patient_id"]}
```""")
def _():
    import csv
    import re
    import csvvalidator
    from csvvalidator import CSVValidator
    from amerimed import PATIENTS
    csvvalidator.basestring = str  # Python 3 fix: this old library still uses basestring

    def rule_checks(rule):
        """Yield (code_suffix, check) pairs; each check raises ValueError for its own rule only."""
        kind = rule.get("type", str)

        def typed(value):
            try:
                return kind(value)
            except ValueError:
                return None  # the type check reports this

        if rule.get("required"):
            def required(value):
                if value == "":
                    raise ValueError
            yield "REQUIRED", required

        def type_ok(value):
            if value != "" and typed(value) is None:
                raise ValueError
        yield "TYPE", type_ok

        if "choices" in rule:
            def choices(value):
                if value != "" and typed(value) is not None and typed(value) not in rule["choices"]:
                    raise ValueError
            yield "CHOICES", choices
        if "pattern" in rule:
            def pattern(value):
                if value != "" and not re.fullmatch(rule["pattern"], value):
                    raise ValueError
            yield "PATTERN", pattern
        if "min" in rule or "max" in rule:
            def in_range(value):
                t = typed(value) if value != "" else None
                if t is not None and not (rule.get("min", t) <= t <= rule.get("max", t)):
                    raise ValueError
            yield "RANGE", in_range

    def validator_from_schema(schema):
        fields = [f for f in schema if not f.startswith("__")]
        v = CSVValidator(fields)
        v.add_header_check("EX_HEADER", "unexpected header")
        for field in fields:
            for suffix, check in rule_checks(schema[field]):
                v.add_value_check(field, check, f"EX_{suffix}_{field}", f"{field}: {suffix.lower()} rule failed")
        for key in schema.get("__unique__", []):
            v.add_unique_check(key, "EX_UNIQUE", "duplicate value")
        return v

    def validate_file(validator, path):
        with open(path, newline="") as f:
            problems = validator.validate(csv.reader(f))
        by_row = {}
        for p in problems:
            by_row.setdefault(p.get("row"), []).append(p["code"])
        return {row: sorted(codes) for row, codes in sorted(by_row.items())}

    schema = {"patient_id": {"type": int, "required": True, "min": 100, "max": 999},
              "name": {"type": str, "required": True},
              "gender": {"type": str, "required": True, "choices": ["M", "F", "X"]},
              "state": {"type": str, "required": True, "pattern": r"[A-Z]{2}"},
              "email": {"type": str, "required": False, "pattern": r"[^@\s]+@[^@\s]+\.[a-z]+"},
              "__unique__": ["patient_id"]}
    bad = [{"patient_id": "101", "name": "Dup", "gender": "F", "state": "TX", "email": ""},
           {"patient_id": "abc", "name": "", "gender": "Q", "state": "Texas", "email": "nope"},
           {"patient_id": "1500", "name": "Big", "gender": "M", "state": "ny", "email": "big@example.com"}]
    fields = ["patient_id", "name", "gender", "state", "email"]
    with open("p.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows({k: p[k] or "" for k in fields} for p in PATIENTS)
        w.writerows(bad)
    result = validate_file(validator_from_schema(schema), "p.csv")
    print(result)
    assert result == {
        10: ["EX_UNIQUE"],
        11: ["EX_CHOICES_gender", "EX_PATTERN_email", "EX_PATTERN_state", "EX_REQUIRED_name", "EX_TYPE_patient_id"],
        12: ["EX_PATTERN_state", "EX_RANGE_patient_id"]}


@T.q(E, "Record checks (cross-field and referential rules)", """
Validate a claims CSV with **record checks** that raise `csvvalidator.RecordError(code, message)`:
`EX_PAID_GT_BILLED` (paid > billed), `EX_DENIED_PAID` (Denied but paid > 0), `EX_PAID_ZERO` (status Paid but paid is 0),
and `EX_NO_ENCOUNTER` (encounter_id not in ENCOUNTERS: a referential check using a set captured in a closure).
One record check may raise only one error, so register one check per rule. Return `{claim_id: [codes]}`.

Acceptance checks:

```python
import csv
from amerimed import CLAIMS
extra = [{"claim_id": "C-9001", "encounter_id": 1008, "payer": "Cigna", "billed": 210.0, "paid": 300.0, "status": "Paid"},
         {"claim_id": "C-9002", "encounter_id": 1003, "payer": "Cigna", "billed": 10.0, "paid": 5.0, "status": "Denied"},
         {"claim_id": "C-9003", "encounter_id": 4242, "payer": "Aetna", "billed": 50.0, "paid": 0.0, "status": "Paid"}]
with open("claims.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(CLAIMS[0])); w.writeheader(); w.writerows(CLAIMS + extra)
assert claim_problems("claims.csv") == {"C-9001": ["EX_PAID_GT_BILLED"], "C-9002": ["EX_DENIED_PAID"],
                                        "C-9003": ["EX_NO_ENCOUNTER", "EX_PAID_ZERO"]}
```""")
def _():
    import csv
    import csvvalidator
    from csvvalidator import CSVValidator, RecordError
    from amerimed import CLAIMS, ENCOUNTERS
    csvvalidator.basestring = str

    def build_validator(known_encounters):
        v = CSVValidator(list(CLAIMS[0]))
        v.add_header_check()

        def paid_le_billed(r):
            if float(r["paid"]) > float(r["billed"]):
                raise RecordError("EX_PAID_GT_BILLED", "paid is more than billed")

        def denied_not_paid(r):
            if r["status"] == "Denied" and float(r["paid"]) > 0:
                raise RecordError("EX_DENIED_PAID", "a denied claim has a payment")

        def paid_not_zero(r):
            if r["status"] == "Paid" and float(r["paid"]) == 0:
                raise RecordError("EX_PAID_ZERO", "status Paid with no payment")

        def encounter_exists(r):
            if int(r["encounter_id"]) not in known_encounters:
                raise RecordError("EX_NO_ENCOUNTER", f"unknown encounter {r['encounter_id']}")

        for check in (paid_le_billed, denied_not_paid, paid_not_zero, encounter_exists):
            v.add_record_check(check)
        return v

    def claim_problems(path):
        v = build_validator({e["encounter_id"] for e in ENCOUNTERS})
        with open(path, newline="") as f:
            problems = v.validate(csv.reader(f))
        out = {}
        for p in problems:
            out.setdefault(p["record"][0], []).append(p["code"])
        return {k: sorted(v) for k, v in out.items()}

    extra = [{"claim_id": "C-9001", "encounter_id": 1008, "payer": "Cigna", "billed": 210.0, "paid": 300.0,
              "status": "Paid"},
             {"claim_id": "C-9002", "encounter_id": 1003, "payer": "Cigna", "billed": 10.0, "paid": 5.0,
              "status": "Denied"},
             {"claim_id": "C-9003", "encounter_id": 4242, "payer": "Aetna", "billed": 50.0, "paid": 0.0,
              "status": "Paid"}]
    with open("claims.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(CLAIMS[0]))
        w.writeheader()
        w.writerows(CLAIMS + extra)
    result = claim_problems("claims.csv")
    print(result)
    assert result == {"C-9001": ["EX_PAID_GT_BILLED"], "C-9002": ["EX_DENIED_PAID"],
                      "C-9003": ["EX_NO_ENCOUNTER", "EX_PAID_ZERO"]}


@T.q(E, "Subclassing CSVValidator (assert and finally_assert methods)", """
csvvalidator calls every method whose name starts with `assert` on each record (as a dict) and every method starting
with `finally_assert` once at the end. A failing `assert` can carry a `(code, message)` tuple. Subclass
`CSVValidator` as `VitalsValidator` that: checks systolic > diastolic per row (`EX_BP_ORDER`); keeps running state to
flag a patient with more than 2 readings on the same date (`EX_DUP_READING`); and at the end asserts the file had at
least 5 rows (`EX_TOO_FEW_ROWS`) and that fewer than 25% of heart rates were blank (`EX_HR_MISSING`).

Acceptance checks:

```python
import csv
from amerimed import VITALS
def write(path, rows):
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(VITALS[0])); w.writeheader()
        w.writerows({k: "" if v is None else v for k, v in r.items()} for r in rows)
write("ok.csv", VITALS)
assert run("ok.csv") == []
bad = VITALS[:3] + [dict(VITALS[0], systolic=70, diastolic=90)] * 2 + [dict(VITALS[0], heart_rate=None)] * 2
write("bad.csv", bad)
assert run("bad.csv") == [(5, "EX_BP_ORDER"), (6, "EX_BP_ORDER"), (6, "EX_DUP_READING"), (7, "EX_DUP_READING"),
                          (8, "EX_DUP_READING"), (None, "EX_HR_MISSING")]
write("tiny.csv", VITALS[:2])
assert run("tiny.csv") == [(None, "EX_TOO_FEW_ROWS")]
```""")
def _():
    import csv
    from collections import Counter
    import csvvalidator
    from csvvalidator import CSVValidator
    from amerimed import VITALS
    csvvalidator.basestring = str

    class VitalsValidator(CSVValidator):
        def __init__(self):
            super().__init__(list(VITALS[0]))
            self.rows, self.blank_hr, self.seen = 0, 0, Counter()

        def assert_bp_order(self, r):
            assert int(r["systolic"]) > int(r["diastolic"]), ("EX_BP_ORDER", "systolic must exceed diastolic")

        def assert_track(self, r):  # runs for every row: keep state for the final checks
            self.rows += 1
            self.blank_hr += r["heart_rate"] == ""
            self.seen[(r["patient_id"], r["date"])] += 1
            assert self.seen[(r["patient_id"], r["date"])] <= 2, ("EX_DUP_READING", "more than 2 readings that day")

        def finally_assert_enough_rows(self):
            assert self.rows >= 5, ("EX_TOO_FEW_ROWS", f"only {self.rows} rows")

        def finally_assert_heart_rate(self):
            assert self.rows == 0 or self.blank_hr / self.rows < 0.25, ("EX_HR_MISSING", "too many blank heart rates")

    def run(path):
        with open(path, newline="") as f:
            problems = VitalsValidator().validate(csv.reader(f))
        return [(p.get("row"), p["code"]) for p in problems]

    def write(path, rows):
        with open(path, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(VITALS[0]))
            w.writeheader()
            w.writerows({k: "" if v is None else v for k, v in r.items()} for r in rows)

    write("ok.csv", VITALS)
    assert run("ok.csv") == []
    bad = VITALS[:3] + [dict(VITALS[0], systolic=70, diastolic=90)] * 2 + [dict(VITALS[0], heart_rate=None)] * 2
    write("bad.csv", bad)
    print(run("bad.csv"))
    assert run("bad.csv") == [(5, "EX_BP_ORDER"), (6, "EX_BP_ORDER"), (6, "EX_DUP_READING"), (7, "EX_DUP_READING"),
                              (8, "EX_DUP_READING"), (None, "EX_HR_MISSING")]
    write("tiny.csv", VITALS[:2])
    assert run("tiny.csv") == [(None, "EX_TOO_FEW_ROWS")]


@T.q(E, "Validation log (summaries, limits and exit codes)", """
Write a command-style function `validate_cli(path, validator, max_problems=50, log_path="validation.log")` that:
runs `validate(..., limit=max_problems)` so a terrible file stops early; writes a log with a summary table
(`code count first_rows`) sorted by count desc, then the first 3 examples per code (row, field, value); and returns an
exit code: 0 = clean, 1 = problems found, 2 = stopped at the limit (the file may contain more). Use
`summarize=True` in a second pass only if the limit was not hit, to cross-check the counts.

Test files (columns `patient_id,name,state`): `good.csv` holds the 8 PATIENTS; `many_bad.csv` holds the same 8
plus 30 rows with ids 200-229, names `P0`-`P29` and state `texas`. `make_validator()` checks that patient_id is an
int (`EX_ID`) and state is two capital letters (`EX_STATE`).

Acceptance checks:

```python
from pathlib import Path
assert validate_cli("many_bad.csv", make_validator(), max_problems=10) == 2
assert validate_cli("many_bad.csv", make_validator(), max_problems=100) == 1
log = Path("validation.log").read_text().splitlines()
assert log[0] == "code         count  first_rows" and log[1].startswith("EX_STATE        30  10, 11, 12")
assert validate_cli("good.csv", make_validator()) == 0
```""")
def _():
    import csv
    import re
    from collections import Counter, defaultdict
    from pathlib import Path
    import csvvalidator
    from csvvalidator import CSVValidator
    from amerimed import PATIENTS
    csvvalidator.basestring = str

    fields = ["patient_id", "name", "state"]

    def make_validator():
        v = CSVValidator(fields)
        v.add_header_check("EX_HEADER", "bad header")
        v.add_value_check("patient_id", int, "EX_ID", "id must be an integer")

        def state(value):
            if not re.fullmatch(r"[A-Z]{2}", value):
                raise ValueError
        v.add_value_check("state", state, "EX_STATE", "state must be 2 capital letters")
        return v

    def write(path, rows):
        with open(path, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
            w.writeheader()
            w.writerows(rows)

    def validate_cli(path, validator, max_problems=50, log_path="validation.log"):
        with open(path, newline="") as f:
            problems = validator.validate(csv.reader(f), limit=max_problems)
        hit_limit = max_problems and len(problems) >= max_problems
        counts = Counter(p["code"] for p in problems)
        if not hit_limit:
            with open(path, newline="") as f:
                summary = validator.validate(csv.reader(f), summarize=True)
            assert Counter(p["code"] for p in summary) == counts
        examples = defaultdict(list)
        for p in problems:
            examples[p["code"]].append(p)
        lines = ["code         count  first_rows"]
        for code, n in counts.most_common():
            rows = ", ".join(str(p["row"]) for p in examples[code][:3])
            lines.append(f"{code:<12}{n:>6}  {rows}")
        lines.append("")
        for code in counts:
            for p in examples[code][:3]:
                lines.append(f"{code} row {p['row']} {p.get('field')}={p.get('value')!r}")
        Path(log_path).write_text("\n".join(lines) + "\n")
        return 2 if hit_limit else 1 if problems else 0

    good = [{k: p[k] for k in fields} for p in PATIENTS]
    write("good.csv", good)
    write("many_bad.csv", good + [{"patient_id": 200 + i, "name": f"P{i}", "state": "texas"} for i in range(30)])
    assert validate_cli("many_bad.csv", make_validator(), max_problems=10) == 2
    assert validate_cli("many_bad.csv", make_validator(), max_problems=100) == 1
    log = Path("validation.log").read_text().splitlines()
    print("\n".join(log[:6]))
    assert log[0] == "code         count  first_rows" and log[1].startswith("EX_STATE        30  10, 11, 12")
    assert validate_cli("good.csv", make_validator()) == 0


@T.q(E, "Value checks vs plain Python (equivalence testing)", """
Implement the same PRESCRIPTIONS rules twice: once with csvvalidator (`add_value_check`, `add_value_predicate`,
`add_unique_check`, `add_record_length_check`) and once in plain Python with the `csv` module. Rules: rx_id unique int;
patient_id must exist in PATIENTS; dose_mg a positive int; days between 1 and 365; drug from a formulary list;
every row has exactly 5 fields. Generate 200 random rows (fixed `random.seed(7)`, ~20% broken) and prove both
implementations report **exactly the same set** of `(row, code)` pairs.

Acceptance checks:

```python
make_random_file("rx.csv", 200, seed=7)
lib, plain = with_library("rx.csv"), with_plain_python("rx.csv")
assert lib == plain and len(lib) > 20
assert {code for _, code in lib} <= {"EX_RX_ID", "EX_PATIENT", "EX_DOSE", "EX_DAYS", "EX_DRUG", "EX_UNIQUE", "EX_LENGTH"}
```""")
def _():
    import csv
    import random
    import csvvalidator
    from csvvalidator import CSVValidator
    from amerimed import PATIENTS, PRESCRIPTIONS
    csvvalidator.basestring = str

    FIELDS = ["rx_id", "patient_id", "drug", "dose_mg", "days"]
    FORMULARY = {r["drug"] for r in PRESCRIPTIONS}
    PATIENT_IDS = {str(p["patient_id"]) for p in PATIENTS}

    def make_random_file(path, n, seed):
        rnd = random.Random(seed)
        with open(path, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(FIELDS)
            for i in range(n):
                row = [str(9000 + i), rnd.choice(sorted(PATIENT_IDS)), rnd.choice(sorted(FORMULARY)),
                       str(rnd.choice([5, 10, 20, 500])), str(rnd.randint(1, 365))]
                if rnd.random() < 0.2:
                    k = rnd.randint(0, 6)
                    if k == 0:
                        row[0] = "x" + row[0]
                    elif k == 1:
                        row[1] = "999"
                    elif k == 2:
                        row[2] = "Unobtainium"
                    elif k == 3:
                        row[3] = rnd.choice(["0", "-5", "ten"])
                    elif k == 4:
                        row[4] = rnd.choice(["0", "400"])
                    elif k == 5:
                        row[0] = str(9000 + rnd.randint(0, max(i - 1, 0)))  # duplicate id
                    else:
                        row = row[:4]  # missing a field
                w.writerow(row)

    def positive_int(v):
        if int(v) <= 0:
            raise ValueError

    def days_ok(v):
        if not 1 <= int(v) <= 365:
            raise ValueError

    def with_library(path):
        v = CSVValidator(FIELDS)
        v.add_record_length_check("EX_LENGTH")
        v.add_value_check("rx_id", int, "EX_RX_ID")
        v.add_value_predicate("patient_id", lambda x: x in PATIENT_IDS, "EX_PATIENT")
        v.add_value_predicate("drug", lambda x: x in FORMULARY, "EX_DRUG")
        v.add_value_check("dose_mg", positive_int, "EX_DOSE")
        v.add_value_check("days", days_ok, "EX_DAYS")
        v.add_unique_check("rx_id", "EX_UNIQUE")
        with open(path, newline="") as f:
            return {(p["row"], p["code"]) for p in v.validate(csv.reader(f))}

    def with_plain_python(path):
        found, seen = set(), set()
        checks = [("rx_id", int, "EX_RX_ID"), ("patient_id", lambda x: x in PATIENT_IDS or 1 / 0, "EX_PATIENT"),
                  ("drug", lambda x: x in FORMULARY or 1 / 0, "EX_DRUG"), ("dose_mg", positive_int, "EX_DOSE"),
                  ("days", days_ok, "EX_DAYS")]
        with open(path, newline="") as f:
            reader = csv.reader(f)
            next(reader)
            for row_no, row in enumerate(reader, start=2):
                if len(row) != len(FIELDS):
                    found.add((row_no, "EX_LENGTH"))
                for field, check, code in checks:
                    i = FIELDS.index(field)
                    if i < len(row):  # csvvalidator skips values that are not there
                        try:
                            check(row[i])
                        except (ValueError, ZeroDivisionError):
                            found.add((row_no, code))
                if row[0] in seen:
                    found.add((row_no, "EX_UNIQUE"))
                seen.add(row[0])
        return found

    make_random_file("rx.csv", 200, seed=7)
    lib, plain = with_library("rx.csv"), with_plain_python("rx.csv")
    print(len(lib), "problems;", sorted(lib)[:6], "...")
    assert lib == plain and len(lib) > 20
    assert {code for _, code in lib} <= {"EX_RX_ID", "EX_PATIENT", "EX_DOSE", "EX_DAYS", "EX_DRUG", "EX_UNIQUE",
                                         "EX_LENGTH"}
