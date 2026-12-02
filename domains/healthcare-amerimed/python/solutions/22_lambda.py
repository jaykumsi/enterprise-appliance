import sys; sys.path.insert(0, __file__.rsplit("solutions", 1)[0])  # noqa: E702
from bank import Topic, B, I, A

T = Topic("LAM", "22 · Lambda Functions", "python-libraries/lambda",
          "Subtopics: lambda vs normal functions, lambda with if-else, lambda with map (single and multiple iterables), "
          "lambda with filter and lambda with reduce.")

# ---------------- Beginner ----------------
@T.q(B, "Lambda vs normal function", """
Write `def double_dose(mg): return mg * 2` and the same as a lambda `double = lambda mg: mg * 2`. Call both with 250.""")
def _():
    def double_dose(mg):
        return mg * 2

    double = lambda mg: mg * 2  # noqa: E731
    print(double_dose(250), double(250))

@T.q(B, "Lambda vs normal function", """
Write a lambda with two parameters `bmi = lambda kg, m: round(kg / m ** 2, 1)` and call it for 82 kg, 1.78 m.""")
def _():
    bmi = lambda kg, m: round(kg / m ** 2, 1)  # noqa: E731
    print(bmi(82, 1.78))

@T.q(B, "Lambda with if-else", """
Write `label = lambda t: "fever" if t >= 100.4 else "normal"` and apply it to 98.6 and 101.3.""")
def _():
    label = lambda t: "fever" if t >= 100.4 else "normal"  # noqa: E731
    print(label(98.6), label(101.3))

@T.q(B, "Lambda with map", """
Use `map` with a lambda to convert the temperatures in VITALS to Celsius (1 decimal).""")
def _():
    from amerimed import VITALS
    print(list(map(lambda v: round((v["temp_f"] - 32) * 5 / 9, 1), VITALS)))

@T.q(B, "Lambda with map", """
Use `map` with a lambda to get the upper-case names of all patients.""")
def _():
    from amerimed import PATIENTS
    print(list(map(lambda p: p["name"].upper(), PATIENTS)))

@T.q(B, "Lambda with filter", """
Use `filter` with a lambda to get the claims with status `"Paid"` and print their ids.""")
def _():
    from amerimed import CLAIMS
    print([c["claim_id"] for c in filter(lambda c: c["status"] == "Paid", CLAIMS)])

@T.q(B, "Lambda with filter", """
Use `filter` to keep only even patient ids from 101-108.""")
def _():
    print(list(filter(lambda n: n % 2 == 0, range(101, 109))))

@T.q(B, "Lambda with reduce", """
Use `functools.reduce` with a lambda to compute the total billed amount of all claims.""")
def _():
    from functools import reduce
    from amerimed import CLAIMS
    print(reduce(lambda total, c: total + c["billed"], CLAIMS, 0))

@T.q(B, "Lambda with reduce", """
Use `reduce` with a lambda to find the largest systolic reading (without `max`).""")
def _():
    from functools import reduce
    from amerimed import VITALS
    print(reduce(lambda a, b: a if a > b else b, (v["systolic"] for v in VITALS)))

@T.q(B, "Lambda as sort key", """
Sort PATIENTS by date of birth with `sorted(..., key=lambda p: p["dob"])` and print the names.""")
def _():
    from amerimed import PATIENTS
    print([p["name"] for p in sorted(PATIENTS, key=lambda p: p["dob"])])

@T.q(B, "Lambda as sort key", """
Sort CLAIMS by paid amount descending using a lambda key and `reverse=True`.""")
def _():
    from amerimed import CLAIMS
    print([(c["claim_id"], c["paid"]) for c in sorted(CLAIMS, key=lambda c: c["paid"], reverse=True)])

@T.q(B, "Lambda with max/min", """
Use `max` and `min` with a lambda key to find the most and least expensive encounters (skip None charges).""")
def _():
    from amerimed import ENCOUNTERS
    valid = [e for e in ENCOUNTERS if e["charge"] is not None]
    print(max(valid, key=lambda e: e["charge"])["encounter_id"], min(valid, key=lambda e: e["charge"])["encounter_id"])

@T.q(B, "Immediately invoked lambda", """
Call a lambda immediately: `(lambda a, b: a + b)(180, 320)`.""")
def _():
    print((lambda a, b: a + b)(180, 320))

@T.q(B, "Lambda with default arguments", """
Write `copay = lambda charge, rate=0.2: round(charge * rate, 2)` and call it with and without the rate.""")
def _():
    copay = lambda charge, rate=0.2: round(charge * rate, 2)  # noqa: E731
    print(copay(180), copay(180, 0.1))

@T.q(B, "Lambda vs normal function", """
Print `type()` and `__name__` of a lambda and a normal function, and explain in a comment why named functions are better
for debugging.""")
def _():
    f = lambda x: x  # noqa: E731

    def g(x):
        return x

    print(type(f).__name__, f.__name__, g.__name__)  # tracebacks show '<lambda>' instead of a useful name

# ---------------- Intermediate ----------------
@T.q(I, "Lambda with map (multiple iterables)", """
Use `map` with a lambda and TWO lists to compute balances: `billed = [...]`, `paid = [...]` from CLAIMS.""")
def _():
    from amerimed import CLAIMS
    billed = [c["billed"] for c in CLAIMS]
    paid = [c["paid"] for c in CLAIMS]
    print(list(map(lambda b, p: round(b - p, 2), billed, paid)))

@T.q(I, "Lambda with map (multiple iterables)", """
Use `map` with three lists (drug, dose, days) to build label strings `"Metformin 500mg x90"`.""")
def _():
    from amerimed import PRESCRIPTIONS
    drugs = [r["drug"] for r in PRESCRIPTIONS]
    doses = [r["dose_mg"] for r in PRESCRIPTIONS]
    days = [r["days"] for r in PRESCRIPTIONS]
    print(list(map(lambda d, mg, n: f"{d} {mg}mg x{n}", drugs, doses, days)))

@T.q(I, "Lambda with if-else", """
Use a nested conditional inside a lambda to classify blood pressure into Normal/Elevated/High and map it over VITALS.""")
def _():
    from amerimed import VITALS
    classify = lambda s: "High" if s >= 140 else "Elevated" if s >= 120 else "Normal"  # noqa: E731
    print(list(map(lambda v: (v["patient_id"], classify(v["systolic"])), VITALS)))

@T.q(I, "Lambda as sort key", """
Sort ENCOUNTERS by (type, charge desc) with a lambda returning a tuple; None charges go last within each type.""")
def _():
    from amerimed import ENCOUNTERS
    ordered = sorted(ENCOUNTERS, key=lambda e: (e["type"], e["charge"] is None, -(e["charge"] or 0)))
    print([(e["type"], e["charge"]) for e in ordered])

@T.q(I, "Lambda with filter", """
Combine `filter` and `map`: names of patients born before 1980 who have an email.""")
def _():
    from amerimed import PATIENTS
    print(list(map(lambda p: p["name"], filter(lambda p: p["dob"] < "1980" and p["email"], PATIENTS))))

@T.q(I, "Lambda with reduce", """
Use `reduce` with a lambda to build a dict of `{payer: total_paid}` from CLAIMS (start with `{}` and return a new dict each step).""")
def _():
    from functools import reduce
    from amerimed import CLAIMS
    totals = reduce(lambda acc, c: {**acc, c["payer"]: acc.get(c["payer"], 0) + c["paid"]}, CLAIMS, {})
    print(totals)

@T.q(I, "Lambda with reduce", """
Use `reduce` to flatten a list of drug lists `[["Metformin"], ["Atorvastatin", "Lisinopril"], ["Warfarin"]]` into one list.""")
def _():
    from functools import reduce
    print(reduce(lambda acc, lst: acc + lst, [["Metformin"], ["Atorvastatin", "Lisinopril"], ["Warfarin"]], []))

@T.q(I, "Lambdas in data structures", """
Store lambdas in a dict to define unit conversions (`"lb->kg"`, `"in->cm"`, `"F->C"`) and convert a list of
`(value, conversion)` pairs.""")
def _():
    conv = {"lb->kg": lambda x: round(x * 0.4536, 1), "in->cm": lambda x: round(x * 2.54, 1),
            "F->C": lambda x: round((x - 32) * 5 / 9, 1)}
    print([conv[c](v) for v, c in [(150, "lb->kg"), (65, "in->cm"), (101.3, "F->C")]])

@T.q(I, "Lambda returning lambda", """
Write `make_discount = lambda pct: lambda amount: round(amount * (1 - pct), 2)`; create a 10% and a 25% discount and apply them.""")
def _():
    make_discount = lambda pct: lambda amount: round(amount * (1 - pct), 2)  # noqa: E731
    ten, quarter = make_discount(0.10), make_discount(0.25)
    print(ten(5400), quarter(5400))

@T.q(I, "Lambda with operator module", """
Replace simple lambdas with `operator` functions: sort with `itemgetter("dob")`, sum with `operator.add`, and get two fields
with `itemgetter("name", "state")`.""")
def _():
    import operator
    from functools import reduce
    from operator import itemgetter
    from amerimed import PATIENTS, PRESCRIPTIONS
    print([p["name"] for p in sorted(PATIENTS, key=itemgetter("dob"))][:3])
    print(reduce(operator.add, map(itemgetter("days"), PRESCRIPTIONS)))
    print(list(map(itemgetter("name", "state"), PATIENTS[:2])))

@T.q(I, "Lambda with filter", """
Use `filter(None, values)` to drop falsy values from the list of patient emails, and compare with a lambda filter that only
drops None.""")
def _():
    from amerimed import PATIENTS
    emails = [p["email"] for p in PATIENTS] + [""]
    print(len(list(filter(None, emails))), len(list(filter(lambda e: e is not None, emails))))

@T.q(I, "Lambda as sort key", """
Group-then-sort: sort patients first by number of encounters (desc) then by name, using a lambda that looks up a counts dict.""")
def _():
    from amerimed import ENCOUNTERS, PATIENTS
    counts = {}
    for e in ENCOUNTERS:
        counts[e["patient_id"]] = counts.get(e["patient_id"], 0) + 1
    print([(p["name"], counts.get(p["patient_id"], 0))
           for p in sorted(PATIENTS, key=lambda p: (-counts.get(p["patient_id"], 0), p["name"]))])

@T.q(I, "Lambda vs comprehension", """
Write the same transformation (charges of Emergency encounters, doubled) with `map`+`filter`+lambda and with a list
comprehension; assert equal and say in a comment which is more readable.""")
def _():
    from amerimed import ENCOUNTERS
    a = list(map(lambda e: e["charge"] * 2, filter(lambda e: e["type"] == "Emergency", ENCOUNTERS)))
    b = [e["charge"] * 2 for e in ENCOUNTERS if e["type"] == "Emergency"]
    print(a == b, b)  # the comprehension reads left-to-right and needs no lambdas

@T.q(I, "Lambda with if-else", """
Use a lambda with `and`/`or` short-circuit to return the phone, else the email, else `"no contact"` for each patient.""")
def _():
    from amerimed import PATIENTS
    contact = lambda p: p["phone"] or p["email"] or "no contact"  # noqa: E731
    print(list(map(contact, PATIENTS)))

@T.q(I, "Lambda with reduce", """
Use `reduce` to compose a list of string-cleaning lambdas (strip, collapse spaces, title) into one function and apply it.""")
def _():
    from functools import reduce
    steps = [str.strip, lambda s: " ".join(s.split()), str.title]
    clean = reduce(lambda f, g: lambda x: g(f(x)), steps)
    print(clean("   maria    LOPEZ  "))

# ---------------- Advanced ----------------
@T.q(A, "Lambda limitations", """
Show what lambdas cannot do: no statements (assignments, `try`, loops) — demonstrate with `compile` that `lambda x: y = x`
is a SyntaxError, then show the walrus workaround `lambda x: (y := x * 2) + y` and explain when to switch to `def`.""")
def _():
    try:
        compile("lambda x: y = x", "<demo>", "eval")
    except SyntaxError as e:
        print("SyntaxError:", e.msg)
    f = lambda x: (y := x * 2) + y  # noqa: E731
    print(f(5))  # anything needing statements/error handling/docstrings deserves a named def

@T.q(A, "Closures in lambdas", """
Build a list of lambdas in a loop that each check whether a reading exceeds a different threshold `[120, 140, 160]`. Show the
late-binding bug and fix it with a default argument and with `functools.partial`.""")
def _():
    import operator
    from functools import partial
    limits = [120, 140, 160]
    bad = [lambda x: x >= lim for lim in limits]
    good = [lambda x, lim=lim: x >= lim for lim in limits]
    part = [partial(operator.le, lim) for lim in limits]
    print([f(150) for f in bad], [f(150) for f in good], [f(150) for f in part])

@T.q(A, "Lambda with reduce", """
Use `reduce` with a lambda to compute running statistics (count, total, min, max) of all encounter charges in ONE pass,
accumulating a tuple. Skip None.""")
def _():
    from functools import reduce
    from amerimed import ENCOUNTERS
    charges = (e["charge"] for e in ENCOUNTERS if e["charge"] is not None)
    n, total, lo, hi = reduce(lambda acc, x: (acc[0] + 1, acc[1] + x, min(acc[2], x), max(acc[3], x)),
                              charges, (0, 0.0, float("inf"), float("-inf")))
    print(n, round(total, 2), lo, hi, round(total / n, 2))

@T.q(A, "Lambda-based rule engine", """
Define claim-routing rules as `(name, predicate_lambda, action_lambda)` tuples. Apply the first matching rule to each claim
and print the routing. Include a catch-all rule.""")
def _():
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

@T.q(A, "Lambda with map", """
Use `itertools.starmap` with a lambda on `(systolic, diastolic)` tuples to compute mean arterial pressure
`(2*dia + sys) / 3`, and compare with `map` over two iterables.""")
def _():
    from itertools import starmap
    from amerimed import VITALS
    pairs = [(v["systolic"], v["diastolic"]) for v in VITALS]
    a = list(starmap(lambda s, d: round((2 * d + s) / 3, 1), pairs))
    b = list(map(lambda s, d: round((2 * d + s) / 3, 1), *zip(*pairs)))
    print(a, a == b)

@T.q(A, "Sorting with lambdas", """
Sort a list of encounter dicts with a stable multi-pass sort using lambdas (sort by the secondary key first, then the primary)
and show it gives the same result as a single tuple key: primary = provider_id, secondary = date descending.""")
def _():
    from amerimed import ENCOUNTERS
    multi = sorted(ENCOUNTERS, key=lambda e: e["date"], reverse=True)
    multi = sorted(multi, key=lambda e: e["provider_id"])
    single = sorted(ENCOUNTERS, key=lambda e: (e["provider_id"], [-ord(c) for c in e["date"]]))
    print([e["encounter_id"] for e in multi] == [e["encounter_id"] for e in single])
    print([(e["provider_id"], e["date"]) for e in multi][:4])

@T.q(A, "Lambda with reduce", """
Use `reduce` with a lambda to merge a list of partial patient-update dicts in order (later wins), then use it to "replay" changes
on patient 104.""")
def _():
    from functools import reduce
    from amerimed import PATIENTS
    base = next(p for p in PATIENTS if p["patient_id"] == 104)
    updates = [{"email": "rchen@example.com"}, {"phone": "415-555-9999"}, {"email": "robert.chen@example.com"}]
    final = reduce(lambda acc, u: {**acc, **u}, updates, base)
    print(final["email"], final["phone"], base["email"])

@T.q(A, "Performance", """
Time `map(lambda x: x * 2, data)` vs `[x * 2 for x in data]` vs `map(operator.mul, data, repeat(2))` on 200,000 numbers and
print whether the comprehension beat the lambda map (it usually does). Verify results equal.""")
def _():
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

@T.q(A, "Lambda with filter", """
Build a reusable predicate combinator set with lambdas only: `AND = lambda *ps: lambda x: all(p(x) for p in ps)`, `OR`, `NOT`.
Find patients who are (Medicare OR Medicaid) AND NOT from TX.""")
def _():
    from amerimed import PATIENTS
    AND = lambda *ps: lambda x: all(p(x) for p in ps)  # noqa: E731
    OR = lambda *ps: lambda x: any(p(x) for p in ps)  # noqa: E731
    NOT = lambda p: lambda x: not p(x)  # noqa: E731
    ins = lambda plan: lambda p: p["insurance"] == plan  # noqa: E731
    pred = AND(OR(ins("Medicare"), ins("Medicaid")), NOT(lambda p: p["state"] == "TX"))
    print([p["name"] for p in filter(pred, PATIENTS)])

@T.q(A, "Lambdas and recursion", """
Write a recursive lambda for factorial using a fixed-point (Y-combinator-like) trick, and compare with a normal recursive
`def`. Then compute the number of ways to order 5 patients in a queue.""")
def _():
    Y = lambda f: (lambda x: f(lambda v: x(x)(v)))(lambda x: f(lambda v: x(x)(v)))  # noqa: E731
    fact = Y(lambda self: lambda n: 1 if n <= 1 else n * self(n - 1))

    def fact_def(n):
        return 1 if n <= 1 else n * fact_def(n - 1)

    print(fact(5), fact_def(5))  # readable code uses def; this is only a curiosity

@T.q(A, "Lambda with map", """
Build a column-transformation spec as a dict of lambdas `{"name": str.title, "state": str.upper, "dob": lambda d: d[:4]}` and
apply it to every row of PATIENTS with `map`, leaving other columns unchanged.""")
def _():
    from amerimed import PATIENTS
    spec = {"name": str.upper, "state": str.lower, "dob": lambda d: d[:4]}
    transform = lambda row: {k: spec.get(k, lambda v: v)(v) for k, v in row.items()}  # noqa: E731
    print(list(map(transform, PATIENTS))[0])

@T.q(A, "Lambda with reduce", """
Implement a "pipeline of reducers": count, sum and collect unique payers of CLAIMS in a single `reduce` call using a dict of
lambdas, each with its own initial value.""")
def _():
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

@T.q(A, "Debugging lambdas", """
Lambdas give poor tracebacks. Show the traceback's function name for a failing lambda (`<lambda>`), then give it a name by
assigning `__name__`/`__qualname__` and show the improved name in the error.""")
def _():
    import sys
    import traceback
    parse = lambda s: int(s)  # noqa: E731
    try:
        parse("x")
    except ValueError:
        print([f.name for f in traceback.extract_tb(sys.exc_info()[2])][-2:])
    parse.__name__ = parse.__qualname__ = "parse_patient_id"
    print(parse.__name__, "(but the traceback still uses the code object's name:", parse.__code__.co_name + ")")

@T.q(A, "Lambda with sorting", """
Implement a "natural sort" key lambda so bed ids `["10B", "2A", "1C", "10A", "2B"]` sort as `1C, 2A, 2B, 10A, 10B` (numbers
compared numerically). Use `re.split`.""")
def _():
    import re
    natural = lambda s: [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", s)]  # noqa: E731
    print(sorted(["10B", "2A", "1C", "10A", "2B"], key=natural), sorted(["10B", "2A", "1C", "10A", "2B"]))

@T.q(A, "Lambda vs normal function", """
Refactor this unreadable one-liner into named functions and prove both give the same result:
`sorted({p["state"] for p in PATIENTS if (lambda p: p["insurance"] != "Self-Pay")(p)}, key=lambda s: (-sum(1 for x in PATIENTS
if x["state"] == s), s))`.""")
def _():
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
