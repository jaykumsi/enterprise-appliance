import sys; sys.path.insert(0, __file__.rsplit("solutions", 1)[0])  # noqa: E702
from bank import Topic, B, I, A, E

T = Topic("FUNC", "13 · Python Functions", "python-core-language/python-functions",
          "Subtopics: define and call, scope of variables, positional/keyword/default arguments, *args and **kwargs, "
          "empty and input parameters, loops and conditions inside functions, return values, list/tuple/dict parameters, "
          "pass by reference vs value, lambda functions.")

# ---------------- Beginner ----------------
@T.q(B, "Define and call", """
Write `greet_patient()` (no parameters) that prints `Welcome to AmeriMed Healthcare`. Call it twice.""")
def _():
    def greet_patient():
        print("Welcome to AmeriMed Healthcare")

    greet_patient()
    greet_patient()

@T.q(B, "Input parameters", """
Write `greet(name)` that prints `Hello, <name>`. Call it for every patient in PATIENTS.""")
def _():
    from amerimed import PATIENTS

    def greet(name):
        print(f"Hello, {name}")

    for p in PATIENTS:
        greet(p["name"])

@T.q(B, "Return value", """
Write `f_to_c(temp_f)` that returns the Celsius temperature rounded to 1 decimal. Print the result for 98.6 and 101.3.""")
def _():
    def f_to_c(temp_f):
        return round((temp_f - 32) * 5 / 9, 1)

    print(f_to_c(98.6), f_to_c(101.3))

@T.q(B, "Positional arguments", """
Write `bmi(weight_kg, height_m)` returning the BMI rounded to 1 decimal. Call it with positional arguments (82, 1.78).""")
def _():
    def bmi(weight_kg, height_m):
        return round(weight_kg / height_m ** 2, 1)

    print(bmi(82, 1.78))

@T.q(B, "Keyword arguments", """
Call the same `bmi` function with keyword arguments in reverse order: `bmi(height_m=1.65, weight_kg=68.5)`.""")
def _():
    def bmi(weight_kg, height_m):
        return round(weight_kg / height_m ** 2, 1)

    print(bmi(height_m=1.65, weight_kg=68.5))

@T.q(B, "Default arguments", """
Write `copay(charge, rate=0.2)` returning the patient's share. Call it with only the charge (180) and with rate 0.1.""")
def _():
    def copay(charge, rate=0.2):
        return round(charge * rate, 2)

    print(copay(180), copay(180, 0.1))

@T.q(B, "Variable length arguments", """
Write `total_charges(*charges)` that returns the sum of any number of charges. Call it with 1, 3 and 0 arguments.""")
def _():
    def total_charges(*charges):
        return sum(charges)

    print(total_charges(180), total_charges(180, 320, 150), total_charges())

@T.q(B, "Keyword variable length arguments", """
Write `print_record(**fields)` that prints each `key: value`. Call it with `id=101, name="Maria", state="TX"`.""")
def _():
    def print_record(**fields):
        for k, v in fields.items():
            print(f"{k}: {v}")

    print_record(id=101, name="Maria", state="TX")

@T.q(B, "Conditions in functions", """
Write `is_fever(temp_f)` that returns True when temp >= 100.4. Use it to print the patient ids with fever from VITALS.""")
def _():
    from amerimed import VITALS

    def is_fever(temp_f):
        return temp_f >= 100.4

    print([v["patient_id"] for v in VITALS if is_fever(v["temp_f"])])

@T.q(B, "Loops in functions", """
Write `count_status(status)` that loops over ENCOUNTERS and returns how many have that status. Call it for Open and Closed.""")
def _():
    from amerimed import ENCOUNTERS

    def count_status(status):
        n = 0
        for e in ENCOUNTERS:
            if e["status"] == status:
                n += 1
        return n

    print(count_status("Open"), count_status("Closed"))

@T.q(B, "Scope of variables", """
Show local vs global scope: a global `hospital = "AmeriMed"` and a function that creates a local `hospital = "Clinic"` and
prints it. Print the global after calling the function.""")
def _():
    hospital = "AmeriMed"

    def show():
        hospital = "Clinic"
        print("inside:", hospital)

    show()
    print("outside:", hospital)

@T.q(B, "Return value", """
Write `min_max_avg(values)` that returns three values (a tuple). Use it on the heart rates in VITALS (skip None).""")
def _():
    from amerimed import VITALS

    def min_max_avg(values):
        return min(values), max(values), round(sum(values) / len(values), 1)

    lo, hi, avg = min_max_avg([v["heart_rate"] for v in VITALS if v["heart_rate"] is not None])
    print(lo, hi, avg)

@T.q(B, "List input parameter", """
Write `average(numbers)` that takes a list and returns the average, or 0 for an empty list. Test both cases.""")
def _():
    def average(numbers):
        return sum(numbers) / len(numbers) if numbers else 0

    print(average([128, 152, 118]), average([]))

@T.q(B, "Lambda functions", """
Write a lambda `full_name = lambda first, last: ...` that returns `"Last, First"` and call it.""")
def _():
    full_name = lambda first, last: f"{last}, {first}"  # noqa: E731
    print(full_name("Maria", "Lopez"))

@T.q(B, "Dict input parameter", """
Write `describe_patient(patient)` that takes a patient dict and returns `"Maria Lopez (TX, Medicare)"`. Use it on all PATIENTS.""")
def _():
    from amerimed import PATIENTS

    def describe_patient(patient):
        return f"{patient['name']} ({patient['state']}, {patient['insurance']})"

    for p in PATIENTS:
        print(describe_patient(p))

# ---------------- Intermediate ----------------
@T.q(I, "Default arguments", """
Show the mutable default argument bug: `add_allergy(allergy, allergies=[])` called twice keeps old data. Fix it with
`allergies=None`.""")
def _():
    def add_allergy_bad(allergy, allergies=[]):
        allergies.append(allergy)
        return allergies

    print(add_allergy_bad("Latex"), add_allergy_bad("Sulfa"))

    def add_allergy(allergy, allergies=None):
        if allergies is None:
            allergies = []
        allergies.append(allergy)
        return allergies

    print(add_allergy("Latex"), add_allergy("Sulfa"))

@T.q(I, "Pass by reference", """
Python passes object references. Write `discharge(census, pid)` that removes `pid` from a list in place, and
`rename(name)` that reassigns its parameter. Show which change is visible to the caller.""")
def _():
    def discharge(census, pid):
        census.remove(pid)

    def rename(name):
        name = name.upper()
        return name

    census = [101, 102, 103]
    discharge(census, 102)
    name = "maria"
    rename(name)
    print(census, name)

@T.q(I, "Pass by value", """
Show that ints/strings/tuples behave "like pass-by-value": a function that does `count += 1` on its parameter does not change
the caller's int. Then return the new value instead.""")
def _():
    def bump(count):
        count += 1
        return count

    beds = 10
    bump(beds)
    print(beds)
    beds = bump(beds)
    print(beds)

@T.q(I, "Keyword-only and positional-only", """
Write `schedule(patient_id, /, provider_id, *, day="Mon", time="09:00")`. Show valid calls and catch the TypeError for
`schedule(patient_id=101, provider_id=2)` and `schedule(101, 2, "Tue")`.""")
def _():
    def schedule(patient_id, /, provider_id, *, day="Mon", time="09:00"):
        return f"{patient_id} with {provider_id} on {day} {time}"

    print(schedule(101, 2), schedule(101, provider_id=2, day="Tue"))
    for call in (lambda: schedule(patient_id=101, provider_id=2), lambda: schedule(101, 2, "Tue")):
        try:
            call()
        except TypeError as e:
            print("TypeError:", e)

@T.q(I, "Variable length arguments", """
Write `log_event(level, *messages, sep=" | ", **context)` that prints `[LEVEL] msg1 | msg2 {context}`. Call it with several
combinations.""")
def _():
    def log_event(level, *messages, sep=" | ", **context):
        print(f"[{level.upper()}] {sep.join(messages)}", context if context else "")

    log_event("info", "patient admitted")
    log_event("warn", "bed shortage", "ICU at 95%", ward="ICU", beds=1)
    log_event("error", "claim rejected", sep=" / ", claim="C-5003")

@T.q(I, "Unpacking arguments", """
Call `bmi(weight_kg, height_m)` with a tuple using `*` and with a dict using `**`. Then call `print_record(**PATIENTS[0])`.""")
def _():
    from amerimed import PATIENTS

    def bmi(weight_kg, height_m):
        return round(weight_kg / height_m ** 2, 1)

    def print_record(**fields):
        print(", ".join(f"{k}={v}" for k, v in fields.items()))

    print(bmi(*(82, 1.78)), bmi(**{"weight_kg": 68.5, "height_m": 1.65}))
    print_record(**PATIENTS[0])

@T.q(I, "Lambda functions", """
Use lambdas as sort keys: sort PATIENTS by insurance then name, and CLAIMS by the unpaid amount (billed - paid) descending.""")
def _():
    from amerimed import CLAIMS, PATIENTS
    print([p["name"] for p in sorted(PATIENTS, key=lambda p: (p["insurance"], p["name"]))])
    print([c["claim_id"] for c in sorted(CLAIMS, key=lambda c: c["billed"] - c["paid"], reverse=True)])

@T.q(I, "Scope of variables", """
Use `global` to keep a module-level counter of chart views: create `VIEWS = 0` at module level and write
`view_chart(pid)` that increments `VIEWS` and returns the count. Call it three times.""")
def _():
    global VIEWS  # only needed here because this answer runs inside a wrapper; in a script, start at the next line
    VIEWS = 0

    def view_chart(pid):
        global VIEWS
        VIEWS += 1
        return VIEWS

    for pid in (101, 102, 101):
        print(pid, view_chart(pid))
    print("VIEWS =", VIEWS)

@T.q(I, "Return value", """
Write `find_patient(pid)` that returns the patient dict or `None`. Write `patient_name(pid)` that uses it and returns
`"Unknown"` when not found. Explain why returning None is better than printing inside the function.""")
def _():
    from amerimed import PATIENTS

    def find_patient(pid):
        for p in PATIENTS:
            if p["patient_id"] == pid:
                return p
        return None

    def patient_name(pid):
        p = find_patient(pid)
        return p["name"] if p else "Unknown"

    print(patient_name(103), patient_name(999))  # returning values lets callers decide what to do

@T.q(I, "Tuple input parameter", """
Write `bp_category(reading)` that accepts a `(systolic, diastolic)` tuple and returns Normal / Elevated / Stage 1 / Stage 2
(Stage 2 if sys >= 140 or dia >= 90; Stage 1 if sys >= 130 or dia >= 80; Elevated if sys >= 120). Apply to VITALS.""")
def _():
    from amerimed import VITALS

    def bp_category(reading):
        s, d = reading
        if s >= 140 or d >= 90:
            return "Stage 2"
        if s >= 130 or d >= 80:
            return "Stage 1"
        if s >= 120:
            return "Elevated"
        return "Normal"

    print([(v["patient_id"], bp_category((v["systolic"], v["diastolic"]))) for v in VITALS])

@T.q(I, "Functions as values", """
Store functions in a dict to compute different statistics (`"min"`, `"max"`, `"avg"`) over the charges and call them by name.""")
def _():
    from amerimed import ENCOUNTERS
    charges = [e["charge"] for e in ENCOUNTERS if e["charge"] is not None]

    def avg(xs):
        return round(sum(xs) / len(xs), 2)

    stats = {"min": min, "max": max, "avg": avg}
    for name, fn in stats.items():
        print(name, fn(charges))

@T.q(I, "Docstrings and annotations", """
Write `claim_balance(billed: float, paid: float) -> float` with a docstring. Print `help`-style info: `__doc__`,
`__annotations__` and `__name__`.""")
def _():
    def claim_balance(billed: float, paid: float) -> float:
        """Return the amount still owed on a claim (never negative)."""
        return max(billed - paid, 0.0)

    print(claim_balance(1250.5, 0), claim_balance.__name__)
    print(claim_balance.__doc__)
    print(claim_balance.__annotations__)

@T.q(I, "Recursion", """
Write a recursive function `count_beds(dept)` that totals beds in a nested department tree
`{"beds": 4, "children": [{"beds": 10, "children": []}, ...]}`.""")
def _():
    tree = {"name": "Hospital", "beds": 0, "children": [
        {"name": "Surgery", "beds": 4, "children": [{"name": "Ortho", "beds": 10, "children": []}]},
        {"name": "Medicine", "beds": 6, "children": [{"name": "Cardio", "beds": 8, "children": []},
                                                     {"name": "ICU", "beds": 12, "children": []}]}]}

    def count_beds(dept):
        return dept["beds"] + sum(count_beds(c) for c in dept["children"])

    print(count_beds(tree))

@T.q(I, "Lambda functions", """
Use `map`, `filter` and lambdas to get the names (upper case) of patients born before 1970.""")
def _():
    from amerimed import PATIENTS
    print(list(map(lambda p: p["name"].upper(), filter(lambda p: p["dob"] < "1970", PATIENTS))))

@T.q(I, "Validation in functions", """
Write `admit(patient_id, ward, beds_free)` that raises `ValueError` for an unknown patient id or an unknown ward and returns
the new beds_free otherwise. Call it with good and bad values inside try/except.""")
def _():
    from amerimed import PATIENTS
    WARDS = {"ICU", "ER", "Ward"}
    ids = {p["patient_id"] for p in PATIENTS}

    def admit(patient_id, ward, beds_free):
        if patient_id not in ids:
            raise ValueError(f"unknown patient {patient_id}")
        if ward not in WARDS:
            raise ValueError(f"unknown ward {ward!r}")
        if beds_free <= 0:
            raise ValueError(f"no beds in {ward}")
        return beds_free - 1

    for args in [(101, "ICU", 3), (999, "ICU", 3), (102, "Roof", 3), (103, "ER", 0)]:
        try:
            print(args, "->", admit(*args))
        except ValueError as e:
            print(args, "->", e)

# ---------------- Advanced ----------------
@T.q(A, "Closures", """
Write a factory `make_copay_calculator(rate, cap)` that returns a function computing `min(charge * rate, cap)`. Create
calculators for Medicare (20%, cap 500) and Aetna (10%, cap 250) and apply them to encounters by payer.""")
def _():
    from amerimed import ENCOUNTERS, PATIENTS

    def make_copay_calculator(rate, cap):
        def calc(charge):
            return round(min(charge * rate, cap), 2)
        return calc

    calculators = {"Medicare": make_copay_calculator(0.2, 500), "Aetna": make_copay_calculator(0.1, 250)}
    plan = {p["patient_id"]: p["insurance"] for p in PATIENTS}
    for e in ENCOUNTERS:
        calc = calculators.get(plan[e["patient_id"]])
        if calc and e["charge"] is not None:
            print(e["encounter_id"], plan[e["patient_id"]], calc(e["charge"]))

@T.q(A, "Higher-order functions", """
Write `pipeline(*steps)` that returns a function applying each step in order to a record. Build a cleaning pipeline for
INTAKE_LINES: strip -> split on `|` -> strip fields -> validate 4 fields (else None) -> to dict.""")
def _():
    from amerimed import INTAKE_LINES

    def pipeline(*steps):
        def run(value):
            for step in steps:
                if value is None:
                    return None
                value = step(value)
            return value
        return run

    clean = pipeline(
        str.strip,
        lambda s: s.split("|"),
        lambda parts: [p.strip() for p in parts],
        lambda parts: parts if len(parts) == 4 else None,
        lambda p: {"id": int(p[0]), "name": p[1].title(), "dob": p[2], "state": p[3].upper()},
    )
    for line in INTAKE_LINES:
        print(clean(line))

@T.q(A, "Recursion", """
Write a recursive `flatten(obj)` that turns any nesting of lists/tuples into a flat list, and a recursive
`depth(obj)` that returns the maximum nesting depth. Then rewrite `flatten` iteratively with a stack.""")
def _():
    data = [101, [102, (103, [104, [105]])], [], 106]

    def flatten(obj):
        if isinstance(obj, (list, tuple)):
            return [x for item in obj for x in flatten(item)]
        return [obj]

    def depth(obj):
        if isinstance(obj, (list, tuple)):
            return 1 + max((depth(x) for x in obj), default=0)
        return 0

    def flatten_iter(obj):
        out, stack = [], [obj]
        while stack:
            cur = stack.pop()
            if isinstance(cur, (list, tuple)):
                stack.extend(reversed(cur))
            else:
                out.append(cur)
        return out

    print(flatten(data), depth(data), flatten_iter(data) == flatten(data))

@T.q(A, "Memoization", """
Compute the number of ways to schedule `n` visits using 1-day and 2-day blocks (a Fibonacci-like recurrence) recursively.
Show how slow it is for n=30 without caching (count calls), then use `functools.cache`.""")
def _():
    from functools import cache
    calls = 0

    def ways(n):
        nonlocal calls
        calls += 1
        return 1 if n <= 1 else ways(n - 1) + ways(n - 2)

    print(ways(25), "calls:", calls)

    @cache
    def ways_fast(n):
        return 1 if n <= 1 else ways_fast(n - 1) + ways_fast(n - 2)

    print(ways_fast(30), ways_fast(200) > 0, ways_fast.cache_info().currsize)

@T.q(A, "Scope of variables", """
Demonstrate closures capturing variables by reference in a loop: create a list of lambdas for wards `["ICU", "ER", "Ward"]`
that each should return their ward name; show the late-binding bug and fix it two ways (default arg, factory function).""")
def _():
    wards = ["ICU", "ER", "Ward"]
    bad = [lambda: w for w in wards]
    print([f() for f in bad])
    fixed1 = [lambda w=w: w for w in wards]

    def make(w):
        return lambda: w

    fixed2 = [make(w) for w in wards]
    print([f() for f in fixed1], [f() for f in fixed2])

@T.q(A, "Function introspection", """
Use `inspect.signature` to write `call_with_available(fn, data)` that calls a function passing only the parameters it
accepts from a big dict. Use it to call several report functions with one PATIENTS record.""")
def _():
    import inspect
    from amerimed import PATIENTS

    def call_with_available(fn, data):
        params = inspect.signature(fn).parameters
        return fn(**{k: v for k, v in data.items() if k in params})

    def contact(name, phone, email=None):
        return f"{name}: {phone or '-'} / {email or '-'}"

    def coverage(insurance, state):
        return f"{insurance} in {state}"

    for fn in (contact, coverage):
        print(call_with_available(fn, PATIENTS[3]))

@T.q(A, "Generic functions", """
Use `functools.singledispatch` to write `render(value)` that formats floats as money, dates as `MM/DD/YYYY`, lists as comma
lists, None as `-` and anything else with `str`. Render a mixed row.""")
def _():
    from datetime import date
    from functools import singledispatch

    @singledispatch
    def render(value):
        return str(value)

    @render.register
    def _(value: float):
        return f"${value:,.2f}"

    @render.register
    def _(value: date):
        return value.strftime("%m/%d/%Y")

    @render.register
    def _(value: list):
        return ", ".join(render(v) for v in value)

    @render.register
    def _(value: type(None)):
        return "-"

    print([render(v) for v in [5400.0, date(2024, 1, 9), ["I10", 3.5], None, 101]])

@T.q(A, "Partial functions", """
Use `functools.partial` to create `medicare_copay = partial(copay, rate=0.2, cap=500)` and `aetna_copay`. Show the partial's
`.func`, `.args`, `.keywords` and compare with a lambda-based version.""")
def _():
    from functools import partial

    def copay(charge, rate, cap):
        return round(min(charge * rate, cap), 2)

    medicare_copay = partial(copay, rate=0.2, cap=500)
    aetna_copay = partial(copay, rate=0.1, cap=250)
    print(medicare_copay(5400), aetna_copay(5400), medicare_copay.func.__name__, medicare_copay.keywords)
    lam = lambda charge: copay(charge, 0.2, 500)  # noqa: E731
    print(lam(5400) == medicare_copay(5400))

@T.q(A, "Generators as functions", """
Write a generator function `encounters_for(pid)` that yields encounters lazily, and `paged(iterable, size)` that yields
lists of `size`. Show lazy evaluation by printing when each item is produced.""")
def _():
    from amerimed import ENCOUNTERS

    def encounters_for(pids):
        for e in ENCOUNTERS:
            if e["patient_id"] in pids:
                print("  producing", e["encounter_id"])
                yield e

    def paged(iterable, size):
        page = []
        for item in iterable:
            page.append(item)
            if len(page) == size:
                yield page
                page = []
        if page:
            yield page

    for page in paged(encounters_for({101, 102, 103}), 2):
        print("page:", [e["encounter_id"] for e in page])

@T.q(A, "Recursion", """
Write a recursive backtracking function that assigns 4 nurses to 3 shifts (Day, Evening, Night) so that each shift has at
least one nurse and Ana does not work Night. Count all valid assignments and print the first two.""")
def _():
    nurses = ["Ana", "Ben", "Cara", "Dev"]
    shifts = ["Day", "Evening", "Night"]
    results = []

    def assign(i, current):
        if i == len(nurses):
            if set(current.values()) == set(shifts):
                results.append(dict(current))
            return
        for s in shifts:
            if nurses[i] == "Ana" and s == "Night":
                continue
            current[nurses[i]] = s
            assign(i + 1, current)
            del current[nurses[i]]

    assign(0, {})
    print(len(results), results[:2])

@T.q(A, "Return value", """
Write `analyze_claims(claims)` returning a `NamedTuple` `ClaimStats(count, billed, paid, denied_ids, rate)` instead of a bare
tuple, and explain in a comment why it's better for callers.""")
def _():
    from typing import NamedTuple
    from amerimed import CLAIMS

    class ClaimStats(NamedTuple):
        count: int
        billed: float
        paid: float
        denied_ids: list
        rate: float

    def analyze_claims(claims):
        billed = sum(c["billed"] for c in claims)
        paid = sum(c["paid"] for c in claims)
        return ClaimStats(len(claims), billed, paid, [c["claim_id"] for c in claims if c["status"] == "Denied"],
                          round(paid / billed, 3))

    stats = analyze_claims(CLAIMS)
    print(stats.rate, stats.denied_ids)  # named fields are self-documenting and order-independent for readers

@T.q(A, "Keyword variable length arguments", """
Write `query(table, *, order_by=None, limit=None, **filters)` that filters a list of dicts with equality filters, supports
`field__gt`/`field__lt`/`field__in` suffixes, sorting and limit. Run three queries on ENCOUNTERS.""")
def _():
    import operator
    from amerimed import ENCOUNTERS
    OPS = {"gt": operator.gt, "lt": operator.lt, "in": lambda a, b: a in b, "eq": operator.eq}

    def query(table, *, order_by=None, limit=None, **filters):
        rows = []
        for r in table:
            ok = True
            for key, want in filters.items():
                field, _, op = key.partition("__")
                v = r.get(field)
                if v is None or not OPS[op or "eq"](v, want):
                    ok = False
                    break
            if ok:
                rows.append(r)
        if order_by:
            rows.sort(key=lambda r: r[order_by.lstrip("-")], reverse=order_by.startswith("-"))
        return rows[:limit]

    print([e["encounter_id"] for e in query(ENCOUNTERS, status="Closed", charge__gt=1000, order_by="-charge")])
    print([e["encounter_id"] for e in query(ENCOUNTERS, type__in=("Emergency",), limit=2)])
    print([e["encounter_id"] for e in query(ENCOUNTERS, provider_id=2, charge__lt=200)])

@T.q(A, "Lambda functions", """
Compose functions: write `compose(*fns)` so `compose(f, g, h)(x) == f(g(h(x)))` using `functools.reduce`. Use it with
lambdas to turn a raw name `"  maria LOPEZ "` into `"LOPEZ, Maria"`.""")
def _():
    from functools import reduce

    def compose(*fns):
        return reduce(lambda f, g: lambda x: f(g(x)), fns)

    to_last_first = compose(
        lambda parts: f"{parts[1].upper()}, {parts[0].title()}",
        str.split,
        str.strip,
    )
    print(to_last_first("  maria LOPEZ "))

@T.q(A, "Pass by reference", """
Write a "pure" version and an "in-place" version of `apply_payment(claim, amount)`. The pure version returns a new dict and
leaves the original untouched; the in-place one mutates and returns None. Show both behaviours on a copy of `CLAIMS[4]`.""")
def _():
    from amerimed import CLAIMS

    def apply_payment_pure(claim, amount):
        paid = claim["paid"] + amount
        return {**claim, "paid": paid, "status": "Paid" if paid >= claim["billed"] else "Partial"}

    def apply_payment_inplace(claim, amount):
        claim["paid"] += amount
        claim["status"] = "Paid" if claim["paid"] >= claim["billed"] else "Partial"

    original = dict(CLAIMS[4])
    new = apply_payment_pure(original, 5000)
    print(original["paid"], new["paid"], new["status"])
    result = apply_payment_inplace(original, 8900)
    print(result, original["paid"], original["status"])

@T.q(A, "Type hints", """
Write a fully typed function `summarize(rows: Iterable[Mapping[str, Any]], key: str, value: str) -> dict[str, float]` that
sums `value` grouped by `key`, skipping None. Use it for charges by type and paid by payer; print `typing.get_type_hints`.""")
def _():
    from collections.abc import Iterable, Mapping
    from typing import Any, get_type_hints
    from amerimed import CLAIMS, ENCOUNTERS

    def summarize(rows: Iterable[Mapping[str, Any]], key: str, value: str) -> dict[str, float]:
        out: dict[str, float] = {}
        for r in rows:
            if r.get(value) is not None:
                out[r[key]] = out.get(r[key], 0.0) + float(r[value])
        return out

    print(summarize(ENCOUNTERS, "type", "charge"))
    print(summarize(CLAIMS, "payer", "paid"))
    print(get_type_hints(summarize)["return"])


# ---------------- Expert ----------------
@T.q(E, "Default arguments (the mutable default trap)", """
This function has a bug that only shows up on the second call:

```python
def add_allergy(allergy, allergies=[]):
    allergies.append(allergy)
    return allergies
```

Demonstrate the bug, explain it in a comment, then write a correct `add_allergy(allergy, allergies=None)` that also
refuses duplicates (case-insensitive) and returns a **new** list without changing the caller's list.

Acceptance checks:

```python
assert add_allergy("Latex") == ["Latex"]
assert add_allergy("Sulfa") == ["Sulfa"]                 # the buggy version returns ["Latex", "Sulfa"]
mine = ["Penicillin"]
assert add_allergy("penicillin", mine) == ["Penicillin"]
assert add_allergy("Latex", mine) == ["Penicillin", "Latex"] and mine == ["Penicillin"]
```""")
def _():
    def add_allergy_buggy(allergy, allergies=[]):  # the [] is created ONCE, when def runs
        allergies.append(allergy)
        return allergies

    add_allergy_buggy("Latex")
    print("buggy second call:", add_allergy_buggy("Sulfa"))

    def add_allergy(allergy, allergies=None):
        current = list(allergies) if allergies is not None else []
        if allergy.casefold() not in {a.casefold() for a in current}:
            current.append(allergy)
        return current

    assert add_allergy("Latex") == ["Latex"]
    assert add_allergy("Sulfa") == ["Sulfa"]
    mine = ["Penicillin"]
    assert add_allergy("penicillin", mine) == ["Penicillin"]
    assert add_allergy("Latex", mine) == ["Penicillin", "Latex"] and mine == ["Penicillin"]
    print("fixed:", add_allergy("Sulfa"))


@T.q(E, "*args and **kwargs (keyword-only and positional-only)", """
Write `query(table, /, *conditions, limit=None, order_by=None, **equals)` that builds a parameterised SQL string and a
parameter list. `table` is positional-only, `limit`/`order_by` are keyword-only, `*conditions` are raw SQL fragments,
`**equals` become `col = %s` with the value as a parameter (a `None` value becomes `col IS NULL` with no parameter).
Conditions are joined with `AND` in this order: raw conditions, then equals in the order given. Reject column names
that are not identifiers with `ValueError` (SQL injection guard).

Acceptance checks:

```python
sql, params = query("encounters", "charge > 1000", status="Closed", provider_id=1, order_by="date", limit=5)
assert sql == "SELECT * FROM encounters WHERE charge > 1000 AND status = %s AND provider_id = %s ORDER BY date LIMIT 5"
assert params == ["Closed", 1]
assert query("claims", paid=None) == ("SELECT * FROM claims WHERE paid IS NULL", [])
assert query("patients") == ("SELECT * FROM patients", [])
for bad in (lambda: query(table="x"), lambda: query("x", 5), lambda: query("x", order_by="date; DROP TABLE x")):
    try:
        bad(); raise AssertionError
    except (TypeError, ValueError):
        pass
```""")
def _():
    def query(table, /, *conditions, limit=None, order_by=None, **equals):
        for name in (table, *equals, *([order_by] if order_by else [])):
            if not name.isidentifier():
                raise ValueError(f"bad identifier {name!r}")
        where, params = [], []
        for cond in conditions:
            if not isinstance(cond, str):
                raise TypeError("conditions must be SQL strings")
            where.append(cond)
        for col, value in equals.items():
            if value is None:
                where.append(f"{col} IS NULL")
            else:
                where.append(f"{col} = %s")
                params.append(value)
        sql = f"SELECT * FROM {table}"
        if where:
            sql += " WHERE " + " AND ".join(where)
        if order_by:
            sql += f" ORDER BY {order_by}"
        if limit is not None:
            sql += f" LIMIT {int(limit)}"
        return sql, params

    sql, params = query("encounters", "charge > 1000", status="Closed", provider_id=1, order_by="date", limit=5)
    print(sql, params)
    assert sql == ("SELECT * FROM encounters WHERE charge > 1000 AND status = %s AND provider_id = %s "
                   "ORDER BY date LIMIT 5")
    assert params == ["Closed", 1]
    assert query("claims", paid=None) == ("SELECT * FROM claims WHERE paid IS NULL", [])
    assert query("patients") == ("SELECT * FROM patients", [])
    for bad in (lambda: query(table="x"), lambda: query("x", 5), lambda: query("x", order_by="date; DROP TABLE x")):
        try:
            bad()
            raise AssertionError
        except (TypeError, ValueError) as e:
            print(type(e).__name__, e)


@T.q(E, "Recursion", """
Write `explode_bom(item, bom, qty=1)` that recursively expands a surgical kit bill of materials into base supplies with
total quantities, where `bom = {kit: [(component, qty), ...]}` and anything not in `bom` is a base supply. Detect
cycles (a kit that contains itself, directly or indirectly) and raise `ValueError` showing the cycle path. Return a dict
sorted by supply name.

Acceptance checks:

```python
bom = {"ortho_kit": [("suture_kit", 2), ("gauze", 10), ("cast_kit", 1)],
       "suture_kit": [("suture", 3), ("gauze", 2), ("gloves", 2)],
       "cast_kit": [("plaster", 4), ("gloves", 2)]}
assert explode_bom("ortho_kit", bom) == {"gauze": 14, "gloves": 6, "plaster": 4, "suture": 6}
assert explode_bom("ortho_kit", bom, 3)["gloves"] == 18
assert explode_bom("gauze", bom) == {"gauze": 1}
try:
    explode_bom("a", {"a": [("b", 1)], "b": [("c", 1)], "c": [("a", 1)]}); raise AssertionError
except ValueError as e:
    assert "a -> b -> c -> a" in str(e)
```""")
def _():
    def explode_bom(item, bom, qty=1, _path=()):
        if item in _path:
            raise ValueError("cycle: " + " -> ".join((*_path, item)))
        if item not in bom:
            return {item: qty}
        totals = {}
        for component, n in bom[item]:
            for supply, q in explode_bom(component, bom, qty * n, (*_path, item)).items():
                totals[supply] = totals.get(supply, 0) + q
        return dict(sorted(totals.items()))

    bom = {"ortho_kit": [("suture_kit", 2), ("gauze", 10), ("cast_kit", 1)],
           "suture_kit": [("suture", 3), ("gauze", 2), ("gloves", 2)],
           "cast_kit": [("plaster", 4), ("gloves", 2)]}
    print(explode_bom("ortho_kit", bom))
    assert explode_bom("ortho_kit", bom) == {"gauze": 14, "gloves": 6, "plaster": 4, "suture": 6}
    assert explode_bom("ortho_kit", bom, 3)["gloves"] == 18
    assert explode_bom("gauze", bom) == {"gauze": 1}
    try:
        explode_bom("a", {"a": [("b", 1)], "b": [("c", 1)], "c": [("a", 1)]})
        raise AssertionError
    except ValueError as e:
        print(e)
        assert "a -> b -> c -> a" in str(e)


@T.q(E, "Scope of variables (global, nonlocal, closures)", """
Write `make_counter_bank()` that returns three functions sharing private state through a closure:
`issue(prefix)` returns the next id for a prefix (`"RX-0001"`, `"RX-0002"`, `"LAB-0001"`, ...), `peek(prefix)` returns
the last issued number without changing it (0 if none), and `reset(prefix=None)` resets one prefix or all of them.
Use `nonlocal` where needed, and **no** globals or classes. Two banks must be independent.

Acceptance checks:

```python
issue, peek, reset = make_counter_bank()
assert [issue("RX"), issue("RX"), issue("LAB")] == ["RX-0001", "RX-0002", "LAB-0001"]
assert peek("RX") == 2 and peek("XR") == 0
reset("RX"); assert issue("RX") == "RX-0001" and peek("LAB") == 1
reset(); assert peek("LAB") == 0
issue2, peek2, _ = make_counter_bank()
assert issue2("RX") == "RX-0001" and peek("RX") == 0
```""")
def _():
    def make_counter_bank():
        counters = {}

        def issue(prefix):
            counters[prefix] = counters.get(prefix, 0) + 1
            return f"{prefix}-{counters[prefix]:04d}"

        def peek(prefix):
            return counters.get(prefix, 0)

        def reset(prefix=None):
            nonlocal counters
            if prefix is None:
                counters = {}  # rebinding needs nonlocal; mutating (above) does not
            else:
                counters.pop(prefix, None)

        return issue, peek, reset

    issue, peek, reset = make_counter_bank()
    assert [issue("RX"), issue("RX"), issue("LAB")] == ["RX-0001", "RX-0002", "LAB-0001"]
    assert peek("RX") == 2 and peek("XR") == 0
    reset("RX")
    assert issue("RX") == "RX-0001" and peek("LAB") == 1
    reset()
    assert peek("LAB") == 0
    issue2, peek2, _ = make_counter_bank()
    assert issue2("RX") == "RX-0001" and peek("RX") == 0
    print(issue("RX"), issue("RX"), issue2("RX"))


@T.q(E, "Return values and function design (validation pipeline)", """
Write a validation pipeline: `validate(record, *checks)` runs every check function on a record and returns
`(is_valid, errors)` where `errors` is a list of strings. Each check returns `None` (ok) or an error message. Write the
checks as small functions: `required(*fields)` and `in_range(field, lo, hi)` are **check factories** that return
check functions; `valid_date(field)` checks ISO dates. Validate every ENCOUNTERS row with: required encounter_id,
patient_id, date; charge in 0..10000; valid date.

Acceptance checks:

```python
from amerimed import ENCOUNTERS
checks = (required("encounter_id", "patient_id", "date", "charge"), in_range("charge", 0, 10000), valid_date("date"))
results = {e["encounter_id"]: validate(e, *checks) for e in ENCOUNTERS}
assert results[1001] == (True, [])
assert results[1010] == (False, ["charge is required", "charge is missing"])
bad = {"encounter_id": 1, "patient_id": None, "date": "2024-02-30", "charge": -5}
assert validate(bad, *checks) == (False, ["patient_id is required", "charge -5 outside 0..10000", "date '2024-02-30' is not a valid date"])
```""")
def _():
    from datetime import date
    from amerimed import ENCOUNTERS

    def required(*fields):
        def check(rec):
            missing = [f"{f} is required" for f in fields if rec.get(f) is None]
            return "; ".join(missing) or None
        return check

    def in_range(field, lo, hi):
        def check(rec):
            v = rec.get(field)
            if v is None:
                return f"{field} is missing"
            return None if lo <= v <= hi else f"{field} {v} outside {lo}..{hi}"
        return check

    def valid_date(field):
        def check(rec):
            try:
                date.fromisoformat(rec.get(field) or "")
                return None
            except ValueError:
                return f"{field} {rec.get(field)!r} is not a valid date"
        return check

    def validate(record, *checks):
        errors = [msg for check in checks if (msg := check(record))]
        return not errors, errors

    checks = (required("encounter_id", "patient_id", "date", "charge"), in_range("charge", 0, 10000),
              valid_date("date"))
    results = {e["encounter_id"]: validate(e, *checks) for e in ENCOUNTERS}
    assert results[1001] == (True, [])
    assert results[1010] == (False, ["charge is required", "charge is missing"])
    bad = {"encounter_id": 1, "patient_id": None, "date": "2024-02-30", "charge": -5}
    assert validate(bad, *checks) == (False, ["patient_id is required", "charge -5 outside 0..10000",
                                              "date '2024-02-30' is not a valid date"])
    for eid, r in results.items():
        print(eid, r)
