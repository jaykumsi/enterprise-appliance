import sys; sys.path.insert(0, __file__.rsplit("solutions", 1)[0])  # noqa: E702
from bank import Topic, B, I, A, E

T = Topic("TUP", "09 · Python Tuples", "python-core-language/python-tuples",
          "Subtopics: creation, accessing elements, nested tuples, packing and unpacking, methods, slicing, update and delete, "
          "comprehensions (generator to tuple), membership testing, immutability, tuples in lists and use cases.")

# ---------------- Beginner ----------------
@T.q(B, "Creation", """
Create a tuple `bp = (128, 82)`, a single-item tuple `("ICU",)` and an empty tuple. Print each with `type()`. Show that
`("ICU")` without the comma is just a string.""")
def _():
    bp, single, empty = (128, 82), ("ICU",), ()
    print(bp, single, empty, type(single).__name__, type(("ICU")).__name__)

@T.q(B, "Accessing elements", """
`visit = (1001, 101, "2024-01-05", "Outpatient")`. Print the encounter id, the date and the last element.""")
def _():
    visit = (1001, 101, "2024-01-05", "Outpatient")
    print(visit[0], visit[2], visit[-1])

@T.q(B, "Packing and unpacking", """
Pack a patient's name, age and state into a tuple, then unpack it into three variables and print them.""")
def _():
    patient = "Maria Lopez", 40, "TX"
    name, age, state = patient
    print(name, age, state)

@T.q(B, "Slicing", """
`hours = (6, 8, 10, 12, 14, 16, 18)`. Print the first three, the last two and the reversed tuple.""")
def _():
    hours = (6, 8, 10, 12, 14, 16, 18)
    print(hours[:3], hours[-2:], hours[::-1])

@T.q(B, "Methods", """
`statuses = ("Closed", "Closed", "Open", "Closed", "Open")`. Use `.count("Open")` and `.index("Open")`.""")
def _():
    statuses = ("Closed", "Closed", "Open", "Closed", "Open")
    print(statuses.count("Open"), statuses.index("Open"))

@T.q(B, "Membership testing", """
Check if `"E11.9"` is in the tuple of codes `("I10", "E11.9", "R50.9")` and if `"J45.909"` is not in it.""")
def _():
    codes = ("I10", "E11.9", "R50.9")
    print("E11.9" in codes, "J45.909" not in codes)

@T.q(B, "Immutability", """
Try to change `bp[0] = 130` for `bp = (128, 82)` and catch the TypeError. Print the message.""")
def _():
    bp = (128, 82)
    try:
        bp[0] = 130
    except TypeError as e:
        print("TypeError:", e)

@T.q(B, "Update and delete", """
"Update" a tuple by creating a new one: replace the systolic in `bp = (128, 82)` with 130 using slicing and concatenation.""")
def _():
    bp = (128, 82)
    bp = (130,) + bp[1:]
    print(bp)

@T.q(B, "Update and delete", """
Delete a whole tuple variable with `del` and show (with try/except) that it no longer exists.""")
def _():
    shift = ("Ana", "Day")
    del shift
    try:
        print(shift)  # noqa: F821
    except NameError as e:
        print("NameError:", e)

@T.q(B, "Nested tuples", """
`schedule = (("Mon", "09:00"), ("Tue", "11:00"), ("Wed", "14:00"))`. Print Tuesday's time and loop through all pairs.""")
def _():
    schedule = (("Mon", "09:00"), ("Tue", "11:00"), ("Wed", "14:00"))
    print(schedule[1][1])
    for day, time in schedule:
        print(day, time)

@T.q(B, "Creation", """
Convert the list of drugs from `PRESCRIPTIONS` into a tuple with `tuple()` and print its length.""")
def _():
    from amerimed import PRESCRIPTIONS
    drugs = tuple(r["drug"] for r in PRESCRIPTIONS)
    print(drugs, len(drugs))

@T.q(B, "Accessing elements", """
Loop through `DIAGNOSES` (a list of tuples) and print `encounter_id -> code`.""")
def _():
    from amerimed import DIAGNOSES
    for eid, code in DIAGNOSES:
        print(eid, "->", code)

@T.q(B, "Operations", """
Concatenate `("ICU", "ER")` and `("Ward",)`, repeat `("--",)` 3 times, and print `len`, `min` and `max` of `(72, 88, 104)`.""")
def _():
    print(("ICU", "ER") + ("Ward",), ("--",) * 3, len((72, 88, 104)), min((72, 88, 104)), max((72, 88, 104)))

@T.q(B, "Packing and unpacking", """
Write a function `min_max(values)` that returns the minimum and maximum as a tuple; unpack the result for the systolic
values in `VITALS`.""")
def _():
    from amerimed import VITALS

    def min_max(values):
        return min(values), max(values)

    lo, hi = min_max([v["systolic"] for v in VITALS])
    print(lo, hi)

@T.q(B, "Comprehensions", """
Tuples have no comprehension syntax. Build a tuple of all patient ids with `tuple(... for ...)` and show that
`(x for x in ...)` alone is a generator.""")
def _():
    from amerimed import PATIENTS
    ids = tuple(p["patient_id"] for p in PATIENTS)
    gen = (p["patient_id"] for p in PATIENTS)
    print(ids, type(gen).__name__)

# ---------------- Intermediate ----------------
@T.q(I, "Packing and unpacking", """
Use extended unpacking on `visit = (1002, 102, 1, "2024-01-09", "Inpatient", "Closed", 5400.0)` to get the id, the charge
(last) and everything in between as a list.""")
def _():
    visit = (1002, 102, 1, "2024-01-09", "Inpatient", "Closed", 5400.0)
    eid, *middle, charge = visit
    print(eid, charge, middle)

@T.q(I, "Use cases", """
Use tuples as dictionary keys: build `{(patient_id, date): (systolic, diastolic)}` from VITALS and look up patient 101 on
2024-02-02.""")
def _():
    from amerimed import VITALS
    bp = {(v["patient_id"], v["date"]): (v["systolic"], v["diastolic"]) for v in VITALS}
    print(bp[(101, "2024-02-02")])

@T.q(I, "Tuples in lists", """
Convert ENCOUNTERS into a list of tuples `(encounter_id, patient_id, date, charge)` and sort it by charge descending
(None last).""")
def _():
    from amerimed import ENCOUNTERS
    rows = [(e["encounter_id"], e["patient_id"], e["date"], e["charge"]) for e in ENCOUNTERS]
    rows.sort(key=lambda r: (r[3] is None, -(r[3] or 0)))
    for r in rows:
        print(r)

@T.q(I, "Comparison", """
Tuples compare element by element. Sort appointment tuples `(date, time, patient)` and show `("2024-01-05", "09:00") <
("2024-01-05", "10:30")`.""")
def _():
    appts = [("2024-01-06", "09:00", 102), ("2024-01-05", "14:00", 101), ("2024-01-05", "09:30", 103)]
    print(sorted(appts))
    print(("2024-01-05", "09:00") < ("2024-01-05", "10:30"))

@T.q(I, "Immutability", """
A tuple can contain a mutable list. Show that `t = (101, ["Latex"])` lets you append to `t[1]`, and that such a tuple
cannot be hashed (try `hash(t)`).""")
def _():
    t = (101, ["Latex"])
    t[1].append("Penicillin")
    print(t)
    try:
        hash(t)
    except TypeError as e:
        print("TypeError:", e)

@T.q(I, "Packing and unpacking", """
Swap the first and last nurse in `rota = ["Ana", "Ben", "Cara"]` using tuple unpacking in one line.""")
def _():
    rota = ["Ana", "Ben", "Cara"]
    rota[0], rota[-1] = rota[-1], rota[0]
    print(rota)

@T.q(I, "Use cases", """
Return multiple values from a function: `claim_summary(claims)` returns `(count, total_billed, total_paid, rate)`.
Unpack and print the result for CLAIMS.""")
def _():
    from amerimed import CLAIMS

    def claim_summary(claims):
        billed = sum(c["billed"] for c in claims)
        paid = sum(c["paid"] for c in claims)
        return len(claims), billed, paid, round(paid / billed, 3)

    count, billed, paid, rate = claim_summary(CLAIMS)
    print(count, billed, paid, rate)

@T.q(I, "Use cases", """
Use `zip` to build a tuple of `(drug, dose_mg)` pairs, then "unzip" it back into two tuples with `zip(*pairs)`.""")
def _():
    from amerimed import PRESCRIPTIONS
    pairs = tuple(zip((r["drug"] for r in PRESCRIPTIONS), (r["dose_mg"] for r in PRESCRIPTIONS)))
    drugs, doses = zip(*pairs)
    print(pairs[:3], drugs, doses)

@T.q(I, "Named tuples", """
Create a `namedtuple` `Vital(patient_id, date, systolic, diastolic)` and build a list of them from VITALS. Access fields by
name and print the readings with systolic >= 140.""")
def _():
    from collections import namedtuple
    from amerimed import VITALS
    Vital = namedtuple("Vital", "patient_id date systolic diastolic")
    vitals = [Vital(v["patient_id"], v["date"], v["systolic"], v["diastolic"]) for v in VITALS]
    print([(v.patient_id, v.systolic) for v in vitals if v.systolic >= 140])

@T.q(I, "Membership testing", """
For each encounter, check whether it has a diabetes code (`"E11.9"`) using `(eid, "E11.9") in DIAGNOSES`.""")
def _():
    from amerimed import DIAGNOSES, ENCOUNTERS
    print([e["encounter_id"] for e in ENCOUNTERS if (e["encounter_id"], "E11.9") in DIAGNOSES])

@T.q(I, "Nested tuples", """
Build a nested tuple of `(provider_name, ((encounter_id, date), ...))` for every provider and print it.""")
def _():
    from amerimed import ENCOUNTERS, PROVIDERS
    data = tuple((p["name"], tuple((e["encounter_id"], e["date"]) for e in ENCOUNTERS if e["provider_id"] == p["provider_id"]))
                 for p in PROVIDERS)
    for name, visits in data:
        print(name, visits)

@T.q(I, "Use cases", """
Use `enumerate` (which yields tuples) to find the positions of Denied claims, and `divmod` (returns a tuple) to show a
stay of 130 hours as days and hours.""")
def _():
    from amerimed import CLAIMS
    print([i for i, c in enumerate(CLAIMS) if c["status"] == "Denied"], divmod(130, 24))

@T.q(I, "Slicing", """
Given `week = ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")`, slice out weekdays and weekend, and rotate the tuple so it
starts on Sunday.""")
def _():
    week = ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")
    print(week[:5], week[5:], week[-1:] + week[:-1])

@T.q(I, "Tuples in lists", """
Count diagnoses per code from `DIAGNOSES` and return a list of `(code, count)` tuples sorted by count desc, then code.""")
def _():
    from amerimed import DIAGNOSES
    counts = {}
    for _, code in DIAGNOSES:
        counts[code] = counts.get(code, 0) + 1
    print(sorted(counts.items(), key=lambda kv: (-kv[1], kv[0])))

@T.q(I, "Immutability", """
Show that a function cannot change a tuple argument but can change a list argument: write `add_flag(x)` that does
`x += ("VIP",)` / `x += ["VIP"]` and compare the caller's objects after the call.""")
def _():
    def add_flag(x):
        x += ("VIP",) if isinstance(x, tuple) else ["VIP"]

    t, l = ("Latex",), ["Latex"]
    add_flag(t)
    add_flag(l)
    print(t, l)

# ---------------- Advanced ----------------
@T.q(A, "Named tuples", """
Define `class Claim(typing.NamedTuple)` with fields and types, a default `status="Pending"`, and a method/property
`balance` (billed - paid). Build Claims from CLAIMS, use `._replace` to mark C-5005 as Paid with paid=8900, and `._asdict()`.""")
def _():
    from typing import NamedTuple
    from amerimed import CLAIMS

    class Claim(NamedTuple):
        claim_id: str
        payer: str
        billed: float
        paid: float = 0.0
        status: str = "Pending"

        @property
        def balance(self):
            return self.billed - self.paid

    claims = [Claim(c["claim_id"], c["payer"], c["billed"], c["paid"], c["status"]) for c in CLAIMS]
    c5 = next(c for c in claims if c.claim_id == "C-5005")
    fixed = c5._replace(status="Paid", paid=8900.0)
    print(c5.balance, fixed.balance, fixed._asdict())

@T.q(A, "Use cases", """
Compare memory and speed of tuples vs lists: `sys.getsizeof` for 1,000 ids, and `timeit` for creating `(1, 2, 3, 4, 5)` vs
`[1, 2, 3, 4, 5]` (1,000,000 runs). Explain the constant-folding result in a comment.""")
def _():
    import sys
    import timeit
    ids = range(1000)
    print("tuple", sys.getsizeof(tuple(ids)), "list", sys.getsizeof(list(ids)))
    t = timeit.timeit("(1, 2, 3, 4, 5)", number=1_000_000)
    l = timeit.timeit("[1, 2, 3, 4, 5]", number=1_000_000)
    print("tuple literal faster:", t < l)  # constant tuples are built once at compile time; lists are built every time

@T.q(A, "Use cases", """
Use tuples as composite keys for memoisation: write a cached function `copay(insurance, encounter_type, charge)` with
`functools.lru_cache`, call it for all encounters and print the cache statistics.""")
def _():
    from functools import lru_cache
    from amerimed import ENCOUNTERS, PATIENTS
    plan = {p["patient_id"]: p["insurance"] for p in PATIENTS}

    @lru_cache(maxsize=None)
    def copay(insurance, encounter_type, charge):
        if insurance == "Medicaid":
            return 0.0
        if encounter_type == "Emergency":
            return 250.0
        return round(charge * (0.2 if insurance == "Medicare" else 0.1), 2)

    for e in ENCOUNTERS + ENCOUNTERS:
        if e["charge"] is not None:
            copay(plan[e["patient_id"]], e["type"], e["charge"])
    print(copay.cache_info())

@T.q(A, "Packing and unpacking", """
Write `parse(record)` using nested unpacking and `match` to handle three record shapes: `(pid, name)`,
`(pid, name, (sys, dia))` and `(pid, name, (sys, dia), [meds...])`. Return a dict for each shape; reject others.""")
def _():
    def parse(record):
        match record:
            case (int(pid), str(name)):
                return {"pid": pid, "name": name}
            case (int(pid), str(name), (int(s), int(d))):
                return {"pid": pid, "name": name, "bp": f"{s}/{d}"}
            case (int(pid), str(name), (int(s), int(d)), [*meds]):
                return {"pid": pid, "name": name, "bp": f"{s}/{d}", "meds": meds}
            case _:
                raise ValueError(f"unknown record: {record!r}")

    for r in [(101, "Maria"), (102, "James", (152, 95)), (103, "Aisha", (118, 76), ["Ibuprofen"]), ("x",)]:
        try:
            print(parse(r))
        except ValueError as e:
            print(e)

@T.q(A, "Immutability", """
Build an immutable, hashable "snapshot" of a patient record (a dict containing a list of allergies) by recursively
converting dicts to tuples of sorted items and lists to tuples. Use it to detect whether two records are identical with a set.""")
def _():
    def freeze(obj):
        if isinstance(obj, dict):
            return tuple(sorted((k, freeze(v)) for k, v in obj.items()))
        if isinstance(obj, (list, set)):
            return tuple(freeze(v) for v in obj)
        return obj

    a = {"id": 101, "allergies": ["Latex"], "meta": {"vip": False}}
    b = {"meta": {"vip": False}, "allergies": ["Latex"], "id": 101}
    c = {"id": 101, "allergies": ["Latex", "Sulfa"], "meta": {"vip": False}}
    snapshots = {freeze(a), freeze(b), freeze(c)}
    print(len(snapshots), freeze(a) == freeze(b))

@T.q(A, "Tuples in lists", """
Use `heapq` with tuples `(priority, arrival_seq, patient)` to run a triage queue. Show why the arrival sequence number is
needed when two patients have the same priority and the third element is not comparable (use dicts as patients).""")
def _():
    import heapq
    q = []
    patients = [(2, {"id": 101}), (1, {"id": 102}), (2, {"id": 103})]
    try:
        bad = []
        for prio, p in patients:
            heapq.heappush(bad, (prio, p))
    except TypeError as e:
        print("TypeError without seq:", e)
    for seq, (prio, p) in enumerate(patients):
        heapq.heappush(q, (prio, seq, p))
    print([heapq.heappop(q)[2]["id"] for _ in range(len(q))])

@T.q(A, "Use cases", """
Represent date ranges of admissions as tuples `(start, end)` and merge overlapping ranges for the same patient:
`[("2024-01-01","2024-01-05"),("2024-01-04","2024-01-10"),("2024-02-01","2024-02-03")]`.""")
def _():
    stays = [("2024-01-04", "2024-01-10"), ("2024-01-01", "2024-01-05"), ("2024-02-01", "2024-02-03")]
    merged = []
    for start, end in sorted(stays):
        if merged and start <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(merged[-1][1], end))
        else:
            merged.append((start, end))
    print(merged)

@T.q(A, "Comprehensions", """
Build a tuple-based "relational" join: from ENCOUNTERS and CLAIMS create tuples `(encounter_id, type, billed, paid)` for
encounters that have claims (inner join) and `(encounter_id, type, None, None)` for those without (left join). Use
generator expressions and `tuple()`.""")
def _():
    from amerimed import CLAIMS, ENCOUNTERS
    claim = {c["encounter_id"]: c for c in CLAIMS}
    inner = tuple((e["encounter_id"], e["type"], claim[e["encounter_id"]]["billed"], claim[e["encounter_id"]]["paid"])
                  for e in ENCOUNTERS if e["encounter_id"] in claim)
    left = tuple((e["encounter_id"], e["type"], *((claim[e["encounter_id"]]["billed"], claim[e["encounter_id"]]["paid"])
                  if e["encounter_id"] in claim else (None, None))) for e in ENCOUNTERS)
    print(len(inner), len(left))
    print([r for r in left if r[2] is None])

@T.q(A, "Named tuples", """
Show why namedtuples are memory-light: compare `sys.getsizeof` of a namedtuple instance, a dict and a class instance
(with `__dict__`) and a class with `__slots__` holding the same 4 vital fields.""")
def _():
    import sys
    from collections import namedtuple
    VitalNT = namedtuple("VitalNT", "pid sys dia hr")

    class VitalObj:
        def __init__(self, pid, s, d, hr):
            self.pid, self.sys, self.dia, self.hr = pid, s, d, hr

    class VitalSlots:
        __slots__ = ("pid", "sys", "dia", "hr")

        def __init__(self, pid, s, d, hr):
            self.pid, self.sys, self.dia, self.hr = pid, s, d, hr

    nt, dct = VitalNT(101, 128, 82, 72), {"pid": 101, "sys": 128, "dia": 82, "hr": 72}
    obj, slots = VitalObj(101, 128, 82, 72), VitalSlots(101, 128, 82, 72)
    print("namedtuple", sys.getsizeof(nt), "dict", sys.getsizeof(dct),
          "object+__dict__", sys.getsizeof(obj) + sys.getsizeof(obj.__dict__), "slots", sys.getsizeof(slots))

@T.q(A, "Use cases", """
Implement a sparse matrix of patient × drug (1 if prescribed) as a dict keyed by `(row, col)` tuples. Write
`get(r, c)` that defaults to 0 and print the dense matrix.""")
def _():
    from amerimed import PRESCRIPTIONS
    pids = sorted({r["patient_id"] for r in PRESCRIPTIONS})
    drugs = sorted({r["drug"] for r in PRESCRIPTIONS})
    sparse = {(pids.index(r["patient_id"]), drugs.index(r["drug"])): 1 for r in PRESCRIPTIONS}

    def get(r, c):
        return sparse.get((r, c), 0)

    print(" " * 4, " ".join(d[:4] for d in drugs))
    for i, pid in enumerate(pids):
        print(pid, " ", "    ".join(str(get(i, j)) for j in range(len(drugs))))

@T.q(A, "Packing and unpacking", """
Write a function `call_with(fn, args_tuple, kwargs_dict)` that unpacks both into the call, and use it to call
`schedule(patient, provider, *, day="Mon", time="09:00")` with several argument tuples.""")
def _():
    def schedule(patient, provider, *, day="Mon", time="09:00"):
        return f"{patient} with provider {provider} on {day} at {time}"

    def call_with(fn, args, kwargs):
        return fn(*args, **kwargs)

    for args, kwargs in [((101, 2), {}), ((102, 1), {"day": "Tue"}), ((103, 3), {"day": "Fri", "time": "14:00"})]:
        print(call_with(schedule, args, kwargs))

@T.q(A, "Immutability", """
Explain tuple identity and interning: show `t1 = (1, 2)`, `t2 = (1, 2)` may be the same object in a module, but
`tuple([1, 2])` creates a new one each time. Print `==` and `is` comparisons and explain why `is` must not be used for
value equality.""")
def _():
    t1 = (1, 2)
    t2 = tuple([1, 2])
    t3 = tuple([1, 2])
    print(t1 == t2, t2 is t3, t2 == t3)  # identity depends on how/when the tuple was built; compare values with ==

@T.q(A, "Tuples in lists", """
Write `top_n_per_group(rows, group, value, n)` that returns `{group: [(value, id), ...]}` with the n highest values per
group using `heapq.nlargest` on tuples. Get the top 2 charges per encounter type.""")
def _():
    import heapq
    from amerimed import ENCOUNTERS

    def top_n_per_group(rows, group, value, n):
        groups = {}
        for r in rows:
            if r[value] is not None:
                groups.setdefault(r[group], []).append((r[value], r["encounter_id"]))
        return {g: heapq.nlargest(n, items) for g, items in groups.items()}

    print(top_n_per_group(ENCOUNTERS, "type", "charge", 2))

@T.q(A, "Slicing", """
Write `sliding_pairs(seq)` and `windows(seq, n)` that return tuples of consecutive items using slicing and `zip`
(e.g. `zip(seq, seq[1:])`). Use them on the systolic readings of patient 101 and all VITALS to print the change between
consecutive readings and 3-reading windows. Compare with `itertools.pairwise`.""")
def _():
    from itertools import pairwise
    from amerimed import VITALS
    systolic = tuple(v["systolic"] for v in VITALS)

    def sliding_pairs(seq):
        return tuple(zip(seq, seq[1:]))

    def windows(seq, n):
        return tuple(zip(*(seq[i:] for i in range(n))))

    print([b - a for a, b in sliding_pairs(systolic)])
    print(windows(systolic, 3)[:3])
    print(sliding_pairs(systolic) == tuple(pairwise(systolic)))

@T.q(A, "Use cases", """
Make an enum of encounter types whose values are tuples `(code, follow_up_days)` and use it to annotate each encounter.
Use `Enum` members' `.value` unpacking.""")
def _():
    from enum import Enum
    from amerimed import ENCOUNTERS

    class EncType(Enum):
        Outpatient = ("OP", 7)
        Inpatient = ("IP", 14)
        Emergency = ("ER", 3)

    for e in ENCOUNTERS[:5]:
        code, days = EncType[e["type"]].value
        print(e["encounter_id"], code, f"follow up in {days} days")


# ---------------- Expert ----------------
@T.q(E, "Immutability", """
A tuple is immutable, but the objects inside it may not be. Write `freeze(value)` that turns any nested structure of
dicts, lists and sets into a deeply immutable, hashable equivalent (dict -> tuple of sorted `(key, value)` pairs,
list -> tuple, set -> frozenset) so a patient record can be used as a dict key or set member. Show that
`hash(("a", [1]))` fails and that two records with the same content but different key order freeze to the same value.

Acceptance checks:

```python
from amerimed import PATIENTS
f = freeze({"id": 101, "tags": ["x", "y"], "codes": {"I10"}, "addr": {"state": "TX"}})
assert f == (("addr", (("state", "TX"),)), ("codes", frozenset({"I10"})), ("id", 101), ("tags", ("x", "y")))
hash(f)
assert freeze({"b": 1, "a": 2}) == freeze({"a": 2, "b": 1})
assert len({freeze(p) for p in PATIENTS + PATIENTS[:3]}) == 8
try:
    hash(("a", [1])); raise AssertionError
except TypeError:
    pass
```""")
def _():
    from amerimed import PATIENTS

    def freeze(value):
        if isinstance(value, dict):
            return tuple(sorted((k, freeze(v)) for k, v in value.items()))
        if isinstance(value, (list, tuple)):
            return tuple(freeze(v) for v in value)
        if isinstance(value, (set, frozenset)):
            return frozenset(freeze(v) for v in value)
        return value

    f = freeze({"id": 101, "tags": ["x", "y"], "codes": {"I10"}, "addr": {"state": "TX"}})
    print(f, hash(f) is not None)
    assert f == (("addr", (("state", "TX"),)), ("codes", frozenset({"I10"})), ("id", 101), ("tags", ("x", "y")))
    assert freeze({"b": 1, "a": 2}) == freeze({"a": 2, "b": 1})
    assert len({freeze(p) for p in PATIENTS + PATIENTS[:3]}) == 8
    try:
        hash(("a", [1]))
        raise AssertionError
    except TypeError as e:
        print("TypeError:", e)


@T.q(E, "Packing and unpacking", """
Write `split_name(full)` that handles `"Maria Lopez"`, `"Dr. Priya Nair"`, `"Mary Ann de la Cruz"` and `"Cher"` using
star-unpacking (`first, *middle, last = ...`): titles (`Dr.`, `Mr.`, `Ms.`, `Mrs.`) are separated, and lowercase
particles (`de`, `la`, `van`, `von`, `da`) before the last word belong to the last name. Return a tuple
`(title, first, middle, last)` with `""` for missing parts.

Acceptance checks:

```python
assert split_name("Maria Lopez") == ("", "Maria", "", "Lopez")
assert split_name("Dr. Priya Nair") == ("Dr.", "Priya", "", "Nair")
assert split_name("Mary Ann de la Cruz") == ("", "Mary", "Ann", "de la Cruz")
assert split_name("Cher") == ("", "Cher", "", "")
assert split_name("  Dr.  Samuel   van Ortiz ") == ("Dr.", "Samuel", "", "van Ortiz")
```""")
def _():
    TITLES = {"Dr.", "Mr.", "Ms.", "Mrs."}
    PARTICLES = {"de", "la", "van", "von", "da"}

    def split_name(full):
        title, (first, *rest) = "", full.split()
        if first in TITLES and rest:
            title, (first, *rest) = first, rest
        if not rest:
            return title, first, "", ""
        *middle, last = rest
        last_parts = [last]
        while middle and middle[-1] in PARTICLES:
            *middle, particle = middle
            last_parts.insert(0, particle)
        return title, first, " ".join(middle), " ".join(last_parts)

    assert split_name("Maria Lopez") == ("", "Maria", "", "Lopez")
    assert split_name("Dr. Priya Nair") == ("Dr.", "Priya", "", "Nair")
    assert split_name("Mary Ann de la Cruz") == ("", "Mary", "Ann", "de la Cruz")
    assert split_name("Cher") == ("", "Cher", "", "")
    assert split_name("  Dr.  Samuel   van Ortiz ") == ("Dr.", "Samuel", "", "van Ortiz")
    for n in ["Dr. Priya Nair", "Mary Ann de la Cruz", "Cher"]:
        print(split_name(n))


@T.q(E, "Tuples in lists and use cases (named records)", """
Use `typing.NamedTuple` to define `Dx(encounter_id, code, description)` and build the list of all DIAGNOSES with their
ICD-10 description. Then write `co_occurring(dx_list)` that returns a sorted list of `(code_a, code_b, count)` tuples
for every pair of codes diagnosed in the **same encounter** (code_a < code_b). Tuples must be used as dict keys.

Acceptance checks:

```python
dx = build_dx()
assert dx[0] == Dx(1001, "E11.9", "Type 2 diabetes") and dx[0].description == "Type 2 diabetes"
assert co_occurring(dx) == [("E11.9", "I10", 1)]
extra = dx + [Dx(1002, "E11.9", "Type 2 diabetes"), Dx(1007, "E11.9", "Type 2 diabetes")]
assert co_occurring(extra) == [("E11.9", "I10", 3)]
```""")
def _():
    from itertools import combinations
    from typing import NamedTuple
    from amerimed import DIAGNOSES, ICD10_CODES

    class Dx(NamedTuple):
        encounter_id: int
        code: str
        description: str

    def build_dx():
        return [Dx(e, c, ICD10_CODES[c]) for e, c in DIAGNOSES]

    def co_occurring(dx_list):
        by_enc = {}
        for d in dx_list:
            by_enc.setdefault(d.encounter_id, set()).add(d.code)
        pairs = {}
        for codes in by_enc.values():
            for pair in combinations(sorted(codes), 2):
                pairs[pair] = pairs.get(pair, 0) + 1
        return sorted((a, b, n) for (a, b), n in pairs.items())

    dx = build_dx()
    assert dx[0] == Dx(1001, "E11.9", "Type 2 diabetes") and dx[0].description == "Type 2 diabetes"
    assert co_occurring(dx) == [("E11.9", "I10", 1)]
    extra = dx + [Dx(1002, "E11.9", "Type 2 diabetes"), Dx(1007, "E11.9", "Type 2 diabetes")]
    assert co_occurring(extra) == [("E11.9", "I10", 3)]
    print(dx[:2], co_occurring(extra))


@T.q(E, "Comparison and sorting of tuples", """
Tuples compare element by element. Write `version_key(v)` that turns medical-device firmware versions such as
`"2.10.1"`, `"2.9"`, `"2.10.0-beta"` into tuples so that `sorted` orders them correctly: numeric parts compare as ints,
a missing part counts as 0, and a pre-release (`-beta`, `-rc1`) sorts **before** the same release. Also write
`newest(devices)` returning the device with the highest version.

Acceptance checks:

```python
vs = ["2.10.1", "2.9", "2.10.0-beta", "2.10", "2.10.0-rc1", "10.0", "2.9.0"]
assert sorted(vs, key=version_key) == ["2.9", "2.9.0", "2.10.0-beta", "2.10.0-rc1", "2.10", "2.10.1", "10.0"]
assert version_key("2.9") == version_key("2.9.0")
assert newest({"pump-1": "2.9", "pump-2": "2.10.0-rc1", "monitor": "2.10"}) == "monitor"
```""")
def _():
    def version_key(v):
        release, _, pre = v.partition("-")
        nums = tuple(int(p) for p in release.split("."))
        nums += (0,) * (3 - len(nums))
        return nums + ((0, pre) if pre else (1, ""))  # a pre-release sorts before the release

    def newest(devices):
        return max(devices, key=lambda d: version_key(devices[d]))

    vs = ["2.10.1", "2.9", "2.10.0-beta", "2.10", "2.10.0-rc1", "10.0", "2.9.0"]
    print(sorted(vs, key=version_key))
    assert sorted(vs, key=version_key) == ["2.9", "2.9.0", "2.10.0-beta", "2.10.0-rc1", "2.10", "2.10.1", "10.0"]
    assert version_key("2.9") == version_key("2.9.0")
    assert newest({"pump-1": "2.9", "pump-2": "2.10.0-rc1", "monitor": "2.10"}) == "monitor"


@T.q(E, "Nested tuples and slicing", """
Represent a run-length encoded ECG rhythm strip as a tuple of `(label, count)` tuples, e.g.
`(("N", 3), ("V", 1), ("N", 2))` for `NNNVNN`. Write `rle_encode(beats)`, `rle_decode(rle)` and `rle_slice(rle, start,
stop)` that returns the RLE of `beats[start:stop]` **without decoding the whole strip** (walk the runs and cut the
first and last overlapping run). Negative indices need not be supported.

Acceptance checks:

```python
strip = "NNNVNNAAAN"
rle = rle_encode(strip)
assert rle == (("N", 3), ("V", 1), ("N", 2), ("A", 3), ("N", 1))
assert rle_decode(rle) == strip and rle_encode("") == ()
for a in range(len(strip) + 1):
    for b in range(a, len(strip) + 2):
        assert rle_decode(rle_slice(rle, a, b)) == strip[a:b], (a, b)
assert rle_slice(rle, 2, 7) == (("N", 1), ("V", 1), ("N", 2), ("A", 1))
```""")
def _():
    def rle_encode(beats):
        out = []
        for b in beats:
            if out and out[-1][0] == b:
                out[-1] = (b, out[-1][1] + 1)
            else:
                out.append((b, 1))
        return tuple(out)

    def rle_decode(rle):
        return "".join(label * n for label, n in rle)

    def rle_slice(rle, start, stop):
        out, pos = [], 0
        for label, n in rle:
            lo, hi = max(start, pos), min(stop, pos + n)
            if lo < hi:
                out.append((label, hi - lo))
            pos += n
            if pos >= stop:
                break
        return tuple(out)

    strip = "NNNVNNAAAN"
    rle = rle_encode(strip)
    assert rle == (("N", 3), ("V", 1), ("N", 2), ("A", 3), ("N", 1))
    assert rle_decode(rle) == strip and rle_encode("") == ()
    for a in range(len(strip) + 1):
        for b in range(a, len(strip) + 2):
            assert rle_decode(rle_slice(rle, a, b)) == strip[a:b], (a, b)
    assert rle_slice(rle, 2, 7) == (("N", 1), ("V", 1), ("N", 2), ("A", 1))
    print(rle, rle_slice(rle, 2, 7))
