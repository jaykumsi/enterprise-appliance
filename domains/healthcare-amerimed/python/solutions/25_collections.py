import sys; sys.path.insert(0, __file__.rsplit("solutions", 1)[0])  # noqa: E702
from bank import Topic, B, I, A, E

T = Topic("COLL", "25 · collections Module", "python-libraries/collections",
          "Subtopics: Counter, defaultdict, deque, namedtuple, OrderedDict and ChainMap.")

# ---------------- Beginner ----------------
@T.q(B, "Counter", """
Use `Counter` to count encounter types in ENCOUNTERS and print the counts.""")
def _():
    from collections import Counter
    from amerimed import ENCOUNTERS
    print(Counter(e["type"] for e in ENCOUNTERS))

@T.q(B, "Counter", """
Use `Counter.most_common(2)` to find the two most common insurance plans among PATIENTS.""")
def _():
    from collections import Counter
    from amerimed import PATIENTS
    print(Counter(p["insurance"] for p in PATIENTS).most_common(2))

@T.q(B, "Counter", """
Count the letters in `"AMERIMED"` with Counter and print the count of `"M"` and of a missing letter `"Z"` (0, no error).""")
def _():
    from collections import Counter
    c = Counter("AMERIMED")
    print(c["M"], c["Z"])

@T.q(B, "defaultdict", """
Use `defaultdict(list)` to group encounter ids by patient id.""")
def _():
    from collections import defaultdict
    from amerimed import ENCOUNTERS
    groups = defaultdict(list)
    for e in ENCOUNTERS:
        groups[e["patient_id"]].append(e["encounter_id"])
    print(dict(groups))

@T.q(B, "defaultdict", """
Use `defaultdict(int)` to count claims per status.""")
def _():
    from collections import defaultdict
    from amerimed import CLAIMS
    counts = defaultdict(int)
    for c in CLAIMS:
        counts[c["status"]] += 1
    print(dict(counts))

@T.q(B, "deque", """
Use a `deque` as a waiting-room queue: `append` three patients, `popleft` the first one, then `appendleft` an urgent patient.""")
def _():
    from collections import deque
    q = deque()
    for pid in (101, 102, 103):
        q.append(pid)
    print("seen:", q.popleft())
    q.appendleft(999)
    print(q)

@T.q(B, "deque", """
Use `deque(maxlen=3)` to keep only the last 3 heart-rate readings while adding 5 readings.""")
def _():
    from collections import deque
    last3 = deque(maxlen=3)
    for hr in (72, 88, 104, 70, 79):
        last3.append(hr)
    print(last3)

@T.q(B, "namedtuple", """
Create `Patient = namedtuple("Patient", "patient_id name state")` and build one from PATIENTS[0]. Access fields by name and index.""")
def _():
    from collections import namedtuple
    from amerimed import PATIENTS
    Patient = namedtuple("Patient", "patient_id name state")
    p = Patient(PATIENTS[0]["patient_id"], PATIENTS[0]["name"], PATIENTS[0]["state"])
    print(p.name, p[2], p)

@T.q(B, "namedtuple", """
Use `namedtuple._make` to build a `Vital` from a tuple and `._asdict()` to convert it back to a dict.""")
def _():
    from collections import namedtuple
    Vital = namedtuple("Vital", "pid systolic diastolic")
    v = Vital._make((101, 128, 82))
    print(v, v._asdict())

@T.q(B, "OrderedDict", """
Create an `OrderedDict` of shift order `Day`, `Evening`, `Night`, then move `Day` to the end with `move_to_end`.""")
def _():
    from collections import OrderedDict
    shifts = OrderedDict([("Day", "07-15"), ("Evening", "15-23"), ("Night", "23-07")])
    shifts.move_to_end("Day")
    print(list(shifts))

@T.q(B, "OrderedDict", """
Use `OrderedDict.popitem(last=False)` to remove the oldest entry of a recent-patients dict.""")
def _():
    from collections import OrderedDict
    recent = OrderedDict([(101, "Maria"), (102, "James"), (103, "Aisha")])
    print(recent.popitem(last=False), list(recent))

@T.q(B, "ChainMap", """
Combine `defaults = {"visitors": 2, "wifi": True}` and `icu_rules = {"visitors": 1}` with `ChainMap(icu_rules, defaults)`. Look up
`visitors` and `wifi`.""")
def _():
    from collections import ChainMap
    defaults = {"visitors": 2, "wifi": True}
    icu_rules = {"visitors": 1}
    rules = ChainMap(icu_rules, defaults)
    print(rules["visitors"], rules["wifi"])

@T.q(B, "Counter", """
Use `Counter` arithmetic: count drugs prescribed this month (`["Metformin", "Lisinopril", "Lisinopril"]`) and last month
(`["Lisinopril", "Warfarin"]`). Print the sum and the difference.""")
def _():
    from collections import Counter
    now = Counter(["Metformin", "Lisinopril", "Lisinopril"])
    last = Counter(["Lisinopril", "Warfarin"])
    print(now + last, now - last)

@T.q(B, "deque", """
Rotate the nurse rota `deque(["Ana", "Ben", "Cara"])` by one each day for 3 days, printing who is first each day.""")
def _():
    from collections import deque
    rota = deque(["Ana", "Ben", "Cara"])
    for day in ("Mon", "Tue", "Wed"):
        print(day, rota[0])
        rota.rotate(-1)

@T.q(B, "Counter", """
Count the states of PATIENTS and print `Counter.total()` and the elements expanded with `.elements()`.""")
def _():
    from collections import Counter
    from amerimed import PATIENTS
    c = Counter(p["state"] for p in PATIENTS)
    print(c.total(), sorted(c.elements()))

# ---------------- Intermediate ----------------
@T.q(I, "defaultdict", """
Build a nested `defaultdict(lambda: defaultdict(float))` of total charges by month and encounter type.""")
def _():
    from collections import defaultdict
    from amerimed import ENCOUNTERS
    totals = defaultdict(lambda: defaultdict(float))
    for e in ENCOUNTERS:
        totals[e["date"][:7]][e["type"]] += e["charge"] or 0
    print({m: dict(t) for m, t in totals.items()})

@T.q(I, "Counter", """
Find the diagnosis codes used more than once in DIAGNOSES with Counter, and their descriptions from ICD10_CODES.""")
def _():
    from collections import Counter
    from amerimed import DIAGNOSES, ICD10_CODES
    counts = Counter(code for _, code in DIAGNOSES)
    print({code: (n, ICD10_CODES[code]) for code, n in counts.items() if n > 1})

@T.q(I, "Counter", """
Compute word frequencies in a few clinical notes with Counter (lower-case, strip punctuation) and print the top 3 words that are
not stop words.""")
def _():
    import re
    from collections import Counter
    notes = ["Fever and cough for 3 days.", "Cough worse at night; fever spikes.", "Fever resolved, cough remains."]
    stop = {"and", "for", "at", "the"}
    words = Counter(w for n in notes for w in re.findall(r"[a-z]+", n.lower()) if w not in stop)
    print(words.most_common(3))

@T.q(I, "namedtuple", """
Create a namedtuple `Claim` with a default for `status` (`defaults=["Pending"]`), build all CLAIMS, use `_replace` to mark one paid,
and sort claims by `billed`.""")
def _():
    from collections import namedtuple
    from amerimed import CLAIMS
    Claim = namedtuple("Claim", "claim_id payer billed status", defaults=["Pending"])
    claims = [Claim(c["claim_id"], c["payer"], c["billed"], c["status"]) for c in CLAIMS]
    print(Claim("C-9001", "Aetna", 100.0), claims[4]._replace(status="Paid"))
    print([c.claim_id for c in sorted(claims, key=lambda c: c.billed)])

@T.q(I, "deque", """
Use a deque to compute a moving average of the last 3 charges for each new encounter (None = 0).""")
def _():
    from collections import deque
    from amerimed import ENCOUNTERS
    window = deque(maxlen=3)
    for e in ENCOUNTERS:
        window.append(e["charge"] or 0)
        print(e["encounter_id"], round(sum(window) / len(window), 2))

@T.q(I, "deque", """
Implement BFS over a referral graph `{101: [102, 103], 102: [104], 103: [104, 105], 104: [], 105: []}` with a deque to list patients
reachable from 101 in order.""")
def _():
    from collections import deque
    graph = {101: [102, 103], 102: [104], 103: [104, 105], 104: [], 105: []}
    seen, order, q = {101}, [], deque([101])
    while q:
        node = q.popleft()
        order.append(node)
        for nxt in graph[node]:
            if nxt not in seen:
                seen.add(nxt)
                q.append(nxt)
    print(order)

@T.q(I, "OrderedDict", """
Build a simple LRU cache class with `OrderedDict` (capacity 2): `get` moves the key to the end, `put` evicts the least recently used.""")
def _():
    from collections import OrderedDict

    class LRU:
        def __init__(self, capacity):
            self.capacity, self.data = capacity, OrderedDict()

        def get(self, key):
            if key not in self.data:
                return None
            self.data.move_to_end(key)
            return self.data[key]

        def put(self, key, value):
            self.data[key] = value
            self.data.move_to_end(key)
            if len(self.data) > self.capacity:
                print("evict", self.data.popitem(last=False))

    c = LRU(2)
    c.put(101, "Maria")
    c.put(102, "James")
    c.get(101)
    c.put(103, "Aisha")
    print(list(c.data))

@T.q(I, "ChainMap", """
Use ChainMap for layered configuration: command-line args > environment > site config > defaults. Show which layer each key comes
from, and that writes go to the first mapping only.""")
def _():
    from collections import ChainMap
    defaults = {"timeout": 30, "db": "localhost", "debug": False}
    site = {"db": "db.amerimed.local"}
    env = {"debug": True}
    cli = {"timeout": 5}
    cfg = ChainMap(cli, env, site, defaults)
    for key in defaults:
        source = next(name for name, m in zip(("cli", "env", "site", "defaults"), cfg.maps) if key in m)
        print(key, cfg[key], "from", source)
    cfg["retries"] = 3
    print(cli, "retries" in defaults)

@T.q(I, "ChainMap", """
Use `ChainMap.new_child()` to model nested variable scopes (global -> function -> block) for a mini rule engine; look up names
and show shadowing.""")
def _():
    from collections import ChainMap
    scope = ChainMap({"limit": 140, "unit": "mmHg"})
    fn_scope = scope.new_child({"limit": 130})
    block = fn_scope.new_child({"patient": 101})
    print(block["limit"], block["unit"], block["patient"], len(block.maps), block.parents["limit"])

@T.q(I, "Counter", """
Use `Counter.update` and `subtract` to manage pharmacy stock: start with stock, receive a delivery, dispense PRESCRIPTIONS (1 unit
each), and print drugs that are out of stock or negative.""")
def _():
    from collections import Counter
    from amerimed import PRESCRIPTIONS
    stock = Counter({"Metformin": 2, "Lisinopril": 1, "Warfarin": 1})
    stock.update({"Amoxicillin": 5, "Lisinopril": 1})
    stock.subtract(r["drug"] for r in PRESCRIPTIONS)
    print({d: n for d, n in stock.items() if n <= 0})

@T.q(I, "defaultdict", """
Use `defaultdict(set)` to build an inverted index from drug -> patient ids, and find drugs taken by more than one patient.""")
def _():
    from collections import defaultdict
    from amerimed import PRESCRIPTIONS
    index = defaultdict(set)
    for r in PRESCRIPTIONS:
        index[r["drug"]].add(r["patient_id"])
    print({d: sorted(p) for d, p in index.items() if len(p) > 1})

@T.q(I, "namedtuple", """
Subclass a namedtuple to add a computed property: `class Reading(namedtuple("Reading", "sys dia"))` with `@property category`. Use
`__slots__ = ()` to keep it lightweight.""")
def _():
    from collections import namedtuple
    from amerimed import VITALS

    class Reading(namedtuple("Reading", "sys dia")):
        __slots__ = ()

        @property
        def category(self):
            return "high" if self.sys >= 140 or self.dia >= 90 else "ok"

    print([(r, r.category) for r in (Reading(v["systolic"], v["diastolic"]) for v in VITALS[:4])])

@T.q(I, "deque", """
Use `deque` as a stack AND a queue: undo history for chart edits (stack: `append`/`pop`) and print queue (queue: `append`/`popleft`).""")
def _():
    from collections import deque
    undo = deque()
    for edit in ("set BP", "add allergy", "set weight"):
        undo.append(edit)
    print("undo", undo.pop())
    printer = deque(["chart 101", "chart 102"])
    printer.append("chart 103")
    print("printing", printer.popleft(), "| remaining", list(printer))

@T.q(I, "Counter", """
Compare two Counters with `==`, `<=` (subset, Python 3.10+) and find the intersection `&` / union `|` of required vs available
supplies.""")
def _():
    from collections import Counter
    required = Counter(gloves=10, masks=5, gowns=2)
    available = Counter(gloves=20, masks=3, gowns=2)
    print(required <= available, required & available, required | available, required - available)

@T.q(I, "defaultdict", """
Use `defaultdict` with a custom factory (a function returning a dict template) to accumulate per-provider statistics
(`visits`, `total`, `types`).""")
def _():
    from collections import defaultdict
    from amerimed import ENCOUNTERS

    def template():
        return {"visits": 0, "total": 0.0, "types": set()}

    stats = defaultdict(template)
    for e in ENCOUNTERS:
        s = stats[e["provider_id"]]
        s["visits"] += 1
        s["total"] += e["charge"] or 0
        s["types"].add(e["type"])
    for pid, s in sorted(stats.items()):
        print(pid, s["visits"], s["total"], sorted(s["types"]))

# ---------------- Advanced ----------------
@T.q(A, "Counter", """
Detect anomalies with Counter: compare this week's diagnosis code counts with a baseline and flag codes whose count at least doubled
(ignoring codes with baseline < 1, treat them as "new"). Print increases sorted by ratio.""")
def _():
    from collections import Counter
    baseline = Counter({"I10": 4, "E11.9": 3, "R50.9": 1, "J45.909": 2})
    this_week = Counter({"I10": 5, "E11.9": 3, "R50.9": 4, "J45.909": 1, "S52.501A": 2})
    flags = []
    for code, n in this_week.items():
        base = baseline[code]
        if base == 0:
            flags.append((code, "new", n))
        elif n / base >= 2:
            flags.append((code, round(n / base, 1), n))
    print(sorted(flags, key=lambda f: (f[1] != "new", f[1] if f[1] != "new" else 0), reverse=True))

@T.q(A, "deque", """
Implement a sliding-window rate monitor with a deque of timestamps: given ER arrival minutes, report every minute where more than 3
patients arrived in the previous 10 minutes.""")
def _():
    from collections import deque
    arrivals = [1, 2, 4, 5, 7, 20, 21, 22, 23, 24, 40]
    window, alerts = deque(), []
    for t in arrivals:
        window.append(t)
        while window[0] <= t - 10:
            window.popleft()
        if len(window) > 3:
            alerts.append((t, len(window)))
    print(alerts)

@T.q(A, "OrderedDict", """
Use `OrderedDict` equality semantics (order-sensitive) to detect whether a clinical checklist was completed in the required order:
compare the recorded order of steps with the required order.""")
def _():
    from collections import OrderedDict
    required = OrderedDict.fromkeys(["identify patient", "verify allergy", "give medication", "document"])
    good = OrderedDict.fromkeys(["identify patient", "verify allergy", "give medication", "document"])
    bad = OrderedDict.fromkeys(["identify patient", "give medication", "verify allergy", "document"])
    print(good == required, bad == required, dict(bad) == dict(required))

@T.q(A, "ChainMap", """
Build a scoped symbol table for a tiny formula evaluator: global constants, then per-patient values, then per-encounter overrides;
evaluate `"charge * rate"` with `eval` restricted to the ChainMap (no builtins).""")
def _():
    from collections import ChainMap
    from amerimed import ENCOUNTERS
    constants = {"rate": 0.2, "cap": 500}
    for e in ENCOUNTERS[:4]:
        scope = ChainMap({"rate": 0.1} if e["type"] == "Emergency" else {}, {"charge": e["charge"] or 0}, constants)
        print(e["encounter_id"], e["type"], eval("min(charge * rate, cap)", {"__builtins__": {"min": min}}, scope))

@T.q(A, "namedtuple", """
Generate namedtuple classes dynamically from CSV headers (sanitising names with `rename=True`), parse a CSV with bad headers
(`"patient id"`, `"class"`, `"2nd_dx"`) and show the resulting field names.""")
def _():
    import csv
    import io
    from collections import namedtuple
    text = "patient id,class,2nd_dx\n101,A,I10\n102,B,E11.9\n"
    reader = csv.reader(io.StringIO(text))
    headers = next(reader)
    Row = namedtuple("Row", headers, rename=True)
    rows = [Row(*r) for r in reader]
    print(Row._fields, rows[0])

@T.q(A, "defaultdict", """
Build a trie (prefix tree) of drug names with a recursive `defaultdict`, then implement autocomplete for prefixes "L", "Me", "W".""")
def _():
    from collections import defaultdict
    from amerimed import PRESCRIPTIONS

    def trie():
        return defaultdict(trie)

    root = trie()
    END = "$"
    for drug in {r["drug"] for r in PRESCRIPTIONS}:
        node = root
        for ch in drug.lower():
            node = node[ch]
        node[END] = drug

    def complete(prefix):
        node = root
        for ch in prefix.lower():
            if ch not in node:
                return []
            node = node[ch]
        out, stack = [], [node]
        while stack:
            n = stack.pop()
            for k, v in n.items():
                if k == END:
                    out.append(v)
                else:
                    stack.append(v)
        return sorted(out)

    print({p: complete(p) for p in ("L", "Me", "W", "Z")})

@T.q(A, "Counter", """
Implement a bag-of-words similarity between two notes using Counter (cosine similarity) and find the most similar pair among
four notes.""")
def _():
    import math
    import re
    from collections import Counter
    from itertools import combinations
    notes = {1: "fever and cough for three days", 2: "cough and fever spikes at night",
             3: "fracture of the left wrist after fall", 4: "wrist pain after a fall"}
    vecs = {k: Counter(re.findall(r"\w+", v)) for k, v in notes.items()}

    def cosine(a, b):
        dot = sum(a[w] * b[w] for w in a)
        return dot / (math.sqrt(sum(x * x for x in a.values())) * math.sqrt(sum(x * x for x in b.values())))

    best = max(combinations(notes, 2), key=lambda p: cosine(vecs[p[0]], vecs[p[1]]))
    print(best, round(cosine(vecs[best[0]], vecs[best[1]]), 3))

@T.q(A, "deque", """
Simulate an ER with two doctors using deques: one queue per ESI level (1-3), always serve the highest-priority non-empty queue;
process arrivals and print the service order.""")
def _():
    from collections import deque
    queues = {1: deque(), 2: deque(), 3: deque()}
    arrivals = [(101, 3), (102, 2), (103, 3), (104, 1), (105, 2), (106, 3)]
    for pid, esi in arrivals:
        queues[esi].append(pid)
    order = []
    while any(queues.values()):
        for _ in range(2):  # two doctors take a patient each round
            level = next((lvl for lvl in sorted(queues) if queues[lvl]), None)
            if level is not None:
                order.append(queues[level].popleft())
    print(order)

@T.q(A, "UserDict / UserList", """
Subclass `collections.UserList` to make an `AuditedList` that records every append/remove in a history list, and
`collections.UserDict` for a dict that lower-cases string keys.""")
def _():
    from collections import UserDict, UserList

    class AuditedList(UserList):
        def __init__(self, *a):
            super().__init__(*a)
            self.history = []

        def append(self, item):
            self.history.append(("append", item))
            super().append(item)

        def remove(self, item):
            self.history.append(("remove", item))
            super().remove(item)

    class LowerKeys(UserDict):
        def __setitem__(self, key, value):
            super().__setitem__(key.lower() if isinstance(key, str) else key, value)

        def __getitem__(self, key):
            return super().__getitem__(key.lower() if isinstance(key, str) else key)

    al = AuditedList([101])
    al.append(102)
    al.remove(101)
    d = LowerKeys({"ICU": 5})
    print(al, al.history, d["icu"], dict(d))

@T.q(A, "Counter", """
Compute the "mode" visit type per provider and detect ties: for each provider use `Counter.most_common()` and report all types
that share the top count.""")
def _():
    from collections import Counter, defaultdict
    from amerimed import ENCOUNTERS
    per = defaultdict(Counter)
    for e in ENCOUNTERS:
        per[e["provider_id"]][e["type"]] += 1
    for pid, c in sorted(per.items()):
        top = c.most_common()
        best = top[0][1]
        print(pid, [t for t, n in top if n == best], "(tie)" if sum(n == best for _, n in top) > 1 else "")

@T.q(A, "namedtuple vs dataclass", """
Compare namedtuple and dataclass for a `Vital` record: memory (`sys.getsizeof`), immutability, attribute access speed (`timeit`),
and unpacking. Print the findings.""")
def _():
    import sys
    import timeit
    from collections import namedtuple
    from dataclasses import dataclass
    VitalNT = namedtuple("VitalNT", "pid sys dia")

    @dataclass(slots=True)
    class VitalDC:
        pid: int
        sys: int
        dia: int

    nt, dc = VitalNT(101, 128, 82), VitalDC(101, 128, 82)
    pid, s, d = nt
    print("sizes", sys.getsizeof(nt), sys.getsizeof(dc), "| unpack nt ok:", (pid, s, d) == (101, 128, 82))
    try:
        nt.sys = 1
    except AttributeError:
        print("namedtuple is immutable; dataclass (non-frozen) is mutable:", setattr(dc, "sys", 130) is None)
    print("timed:", timeit.timeit(lambda: nt.sys, number=10000) > 0, timeit.timeit(lambda: dc.sys, number=10000) > 0)

@T.q(A, "deque", """
Use `deque.rotate` and indexing to implement a circular bed-assignment allocator: beds in a ring, each new patient gets the next free
bed after the last assigned one; discharged beds become free again.""")
def _():
    from collections import deque

    class Allocator:
        def __init__(self, beds):
            self.ring = deque(beds)
            self.occupied = {}

        def assign(self, pid):
            for _ in range(len(self.ring)):
                bed = self.ring[0]
                self.ring.rotate(-1)
                if bed not in self.occupied:
                    self.occupied[bed] = pid
                    return bed
            raise RuntimeError("no free beds")

        def discharge(self, bed):
            del self.occupied[bed]

    a = Allocator(["A", "B", "C"])
    print(a.assign(101), a.assign(102))
    a.discharge("A")
    print(a.assign(103), a.assign(104))

@T.q(A, "OrderedDict", """
Implement a time-ordered event log with `OrderedDict` keyed by event id that supports "get the last N events", "expire events older
than T" (pop from the front) efficiently. Simulate 8 events.""")
def _():
    from collections import OrderedDict
    log = OrderedDict()
    for i, t in enumerate([1, 3, 4, 8, 12, 15, 16, 20], 1):
        log[f"E{i}"] = t

    def last_n(n):
        return list(log.items())[-n:]

    def expire(before):
        while log and next(iter(log.values())) < before:
            log.popitem(last=False)

    print(last_n(3))
    expire(10)
    print(list(log))

@T.q(A, "ChainMap", """
Write `merged_view(*dicts)` returning a ChainMap and show it is a live view (changes to underlying dicts are visible), unlike
`{**a, **b}` which copies. Measure that building a ChainMap of 3 large dicts is much faster than merging them.""")
def _():
    import timeit
    from collections import ChainMap
    a = {f"k{i}": i for i in range(50_000)}
    b = {f"j{i}": i for i in range(50_000)}
    view, copy_ = ChainMap(a, b), {**b, **a}
    a["new"] = 1
    print("new" in view, "new" in copy_)
    print("ChainMap faster:", timeit.timeit(lambda: ChainMap(a, b), number=20) < timeit.timeit(lambda: {**b, **a}, number=20))

@T.q(A, "Combining collections", """
Build a daily census report using several collections together: `defaultdict(Counter)` for type counts per month, `deque` for the
last 3 encounters seen, `namedtuple` for report rows, and `OrderedDict` sorted by month. Print the report.""")
def _():
    from collections import Counter, OrderedDict, defaultdict, deque, namedtuple
    from amerimed import ENCOUNTERS
    Row = namedtuple("Row", "month total by_type")
    by_month = defaultdict(Counter)
    recent = deque(maxlen=3)
    for e in ENCOUNTERS:
        by_month[e["date"][:7]][e["type"]] += 1
        recent.append(e["encounter_id"])
    report = OrderedDict((m, Row(m, c.total(), dict(c))) for m, c in sorted(by_month.items()))
    for row in report.values():
        print(row)
    print("recent:", list(recent))


# ---------------- Expert ----------------
@T.q(E, "Counter (arithmetic and most_common)", """
Use `Counter` arithmetic to compare drug usage between two months. January prescriptions:
`{"Metformin": 40, "Lisinopril": 25, "Atorvastatin": 18, "Warfarin": 5}`, February:
`{"Metformin": 38, "Lisinopril": 31, "Amoxicillin": 12, "Warfarin": 5}`. Compute: growth (`feb - jan`, only increases),
decline (`jan - feb`), the total (`+`), the per-drug minimum (`&`) and maximum (`|`), the top 2 by total, and drugs
that appear in only one month. Also show the trap: `Counter` subtraction drops zero and negative counts, so use
`.subtract()` when you need them.

Acceptance checks:

```python
from collections import Counter
JAN = Counter({"Metformin": 40, "Lisinopril": 25, "Atorvastatin": 18, "Warfarin": 5})
FEB = Counter({"Metformin": 38, "Lisinopril": 31, "Amoxicillin": 12, "Warfarin": 5})
r = compare_months(JAN, FEB)
assert r["growth"] == {"Lisinopril": 6, "Amoxicillin": 12}
assert r["decline"] == {"Metformin": 2, "Atorvastatin": 18}
assert r["top2"] == [("Metformin", 78), ("Lisinopril", 56)]
assert r["min"] == {"Metformin": 38, "Lisinopril": 25, "Warfarin": 5}
assert r["only_one_month"] == {"Atorvastatin", "Amoxicillin"}
assert r["signed_change"]["Metformin"] == -2 and r["signed_change"]["Warfarin"] == 0
```""")
def _():
    from collections import Counter

    JAN = Counter({"Metformin": 40, "Lisinopril": 25, "Atorvastatin": 18, "Warfarin": 5})
    FEB = Counter({"Metformin": 38, "Lisinopril": 31, "Amoxicillin": 12, "Warfarin": 5})

    def compare_months(jan, feb):
        signed = Counter(feb)
        signed.subtract(jan)  # keeps zero and negative counts
        return {"growth": feb - jan, "decline": jan - feb, "total": jan + feb, "min": jan & feb, "max": jan | feb,
                "top2": (jan + feb).most_common(2), "only_one_month": set(jan) ^ set(feb),
                "signed_change": signed}

    r = compare_months(JAN, FEB)
    for k, v in r.items():
        print(k, dict(v) if isinstance(v, Counter) else v)
    assert r["growth"] == {"Lisinopril": 6, "Amoxicillin": 12}
    assert r["decline"] == {"Metformin": 2, "Atorvastatin": 18}
    assert r["top2"] == [("Metformin", 78), ("Lisinopril", 56)]
    assert r["min"] == {"Metformin": 38, "Lisinopril": 25, "Warfarin": 5}
    assert r["only_one_month"] == {"Atorvastatin", "Amoxicillin"}
    assert r["signed_change"]["Metformin"] == -2 and r["signed_change"]["Warfarin"] == 0


@T.q(E, "defaultdict (graphs)", """
Model patient referrals as a directed graph with `defaultdict(set)`: `refer(from_provider, to_provider)`. Write
`reachable(graph, start)` (every provider reachable from `start`, breadth-first with a `deque`), `shortest_path(graph,
a, b)` (fewest hops, or `None`), and `in_degree(graph)` (how many providers refer to each one) using `defaultdict(int)`.
**Trap:** reading `graph[x]` on a `defaultdict` inserts `x`; your functions must not grow the graph.

Acceptance checks:

```python
g = build_graph([("Reed", "Nair"), ("Reed", "Kim"), ("Kim", "Ortiz"), ("Nair", "Ortiz"), ("Ortiz", "Rehab")])
size = len(g)
assert reachable(g, "Reed") == {"Nair", "Kim", "Ortiz", "Rehab"}
assert shortest_path(g, "Reed", "Rehab") in (["Reed", "Nair", "Ortiz", "Rehab"], ["Reed", "Kim", "Ortiz", "Rehab"])
assert shortest_path(g, "Rehab", "Reed") is None and shortest_path(g, "Nobody", "Reed") is None
assert in_degree(g) == {"Nair": 1, "Kim": 1, "Ortiz": 2, "Rehab": 1}
assert len(g) == size
```""")
def _():
    from collections import defaultdict, deque

    def build_graph(edges):
        g = defaultdict(set)
        for a, b in edges:
            g[a].add(b)
        return g

    def neighbours(graph, node):
        return graph.get(node, set())  # .get never inserts

    def reachable(graph, start):
        seen, queue = set(), deque([start])
        while queue:
            for nxt in sorted(neighbours(graph, queue.popleft())):
                if nxt not in seen and nxt != start:
                    seen.add(nxt)
                    queue.append(nxt)
        return seen

    def shortest_path(graph, a, b):
        prev, queue = {a: None}, deque([a])
        while queue:
            node = queue.popleft()
            if node == b:
                path = []
                while node is not None:
                    path.append(node)
                    node = prev[node]
                return path[::-1]
            for nxt in sorted(neighbours(graph, node)):
                if nxt not in prev:
                    prev[nxt] = node
                    queue.append(nxt)
        return None

    def in_degree(graph):
        deg = defaultdict(int)
        for targets in list(graph.values()):
            for t in targets:
                deg[t] += 1
        return dict(deg)

    g = build_graph([("Reed", "Nair"), ("Reed", "Kim"), ("Kim", "Ortiz"), ("Nair", "Ortiz"), ("Ortiz", "Rehab")])
    size = len(g)
    assert reachable(g, "Reed") == {"Nair", "Kim", "Ortiz", "Rehab"}
    print(shortest_path(g, "Reed", "Rehab"))
    assert shortest_path(g, "Reed", "Rehab") in (["Reed", "Nair", "Ortiz", "Rehab"], ["Reed", "Kim", "Ortiz", "Rehab"])
    assert shortest_path(g, "Rehab", "Reed") is None and shortest_path(g, "Nobody", "Reed") is None
    assert in_degree(g) == {"Nair": 1, "Kim": 1, "Ortiz": 2, "Rehab": 1}
    assert len(g) == size
    print(in_degree(g))


@T.q(E, "deque (sliding-window rate monitor)", """
Write a `WindowStats(seconds)` class using a `deque` of `(timestamp, value)` that supports `add(ts, value)` and
`stats(now)` returning `count`, `mean`, `max` over the window `(now - seconds, now]` **in O(1) amortised time per call** for count and
mean (keep a running sum; pop expired items from the left), and the max using a second monotonic deque. Use it for
heart-rate readings arriving every few seconds.

Acceptance checks:

```python
w = WindowStats(60)
for ts, hr in [(0, 72), (20, 90), (40, 130), (70, 80), (95, 85), (130, 70)]:
    w.add(ts, hr)
assert w.stats(130) == {"count": 2, "mean": 77.5, "max": 85}
w2 = WindowStats(60)
for ts, hr in [(0, 72), (20, 90), (40, 130), (70, 80)]:
    w2.add(ts, hr)
assert w2.stats(70) == {"count": 3, "mean": 100.0, "max": 130}
assert WindowStats(10).stats(0) == {"count": 0, "mean": None, "max": None}
```""")
def _():
    from collections import deque

    class WindowStats:
        def __init__(self, seconds):
            self.seconds = seconds
            self.items = deque()     # (ts, value)
            self.maxq = deque()      # (ts, value) with decreasing values
            self.total = 0

        def _expire(self, now):
            while self.items and self.items[0][0] <= now - self.seconds:
                _, v = self.items.popleft()
                self.total -= v
            while self.maxq and self.maxq[0][0] <= now - self.seconds:
                self.maxq.popleft()

        def add(self, ts, value):
            self._expire(ts)
            self.items.append((ts, value))
            self.total += value
            while self.maxq and self.maxq[-1][1] <= value:
                self.maxq.pop()  # can never be the max again
            self.maxq.append((ts, value))

        def stats(self, now):
            self._expire(now)
            n = len(self.items)
            return {"count": n, "mean": round(self.total / n, 2) if n else None,
                    "max": self.maxq[0][1] if self.maxq else None}

    w = WindowStats(60)
    for ts, hr in [(0, 72), (20, 90), (40, 130), (70, 80), (95, 85), (130, 70)]:
        w.add(ts, hr)
    print(w.stats(130))
    assert w.stats(130) == {"count": 2, "mean": 77.5, "max": 85}
    w2 = WindowStats(60)
    for ts, hr in [(0, 72), (20, 90), (40, 130), (70, 80)]:
        w2.add(ts, hr)
    assert w2.stats(70) == {"count": 3, "mean": 100.0, "max": 130}
    assert WindowStats(10).stats(0) == {"count": 0, "mean": None, "max": None}


@T.q(E, "namedtuple and OrderedDict", """
Read the CLAIMS into `Claim = namedtuple("Claim", [...], defaults=...)` records where `status` defaults to
`"Submitted"`. Write `adjust(claim, **changes)` with `_replace` that refuses unknown fields; `as_csv_row` using
`_fields`; and a fixed-capacity `RecentClaims(n)` built on `OrderedDict` that keeps the `n` most recently **touched**
claims (`move_to_end`, `popitem(last=False)`).

Acceptance checks:

```python
from amerimed import CLAIMS
claims = [Claim(**c) for c in CLAIMS]
assert claims[0].payer == "Medicare" and Claim("C-1", 1, "Aetna", 1.0, 0.0).status == "Submitted"
paid = adjust(claims[2], status="Paid", paid=1000.0)
assert paid.status == "Paid" and claims[2].status == "Denied"
try:
    adjust(claims[0], colour="red"); raise AssertionError
except ValueError:
    pass
assert as_csv_row(claims[0]) == "C-5001,1001,Medicare,180.0,144.0,Paid"
recent = RecentClaims(2)
for c in claims[:3]:
    recent.touch(c)
recent.touch(claims[1])
assert list(recent.ids()) == ["C-5003", "C-5002"]
```""")
def _():
    from collections import OrderedDict, namedtuple
    from amerimed import CLAIMS

    Claim = namedtuple("Claim", ["claim_id", "encounter_id", "payer", "billed", "paid", "status"],
                       defaults=["Submitted"])

    def adjust(claim, **changes):
        unknown = set(changes) - set(claim._fields)
        if unknown:
            raise ValueError(f"unknown fields: {sorted(unknown)}")
        return claim._replace(**changes)

    def as_csv_row(claim):
        return ",".join(str(getattr(claim, f)) for f in claim._fields)

    class RecentClaims:
        def __init__(self, n):
            self.n, self.data = n, OrderedDict()

        def touch(self, claim):
            self.data[claim.claim_id] = claim
            self.data.move_to_end(claim.claim_id)
            if len(self.data) > self.n:
                self.data.popitem(last=False)

        def ids(self):
            return self.data.keys()

    claims = [Claim(**c) for c in CLAIMS]
    assert claims[0].payer == "Medicare" and Claim("C-1", 1, "Aetna", 1.0, 0.0).status == "Submitted"
    paid = adjust(claims[2], status="Paid", paid=1000.0)
    assert paid.status == "Paid" and claims[2].status == "Denied"
    try:
        adjust(claims[0], colour="red")
        raise AssertionError
    except ValueError as e:
        print("ValueError:", e)
    assert as_csv_row(claims[0]) == "C-5001,1001,Medicare,180.0,144.0,Paid"
    recent = RecentClaims(2)
    for c in claims[:3]:
        recent.touch(c)
    recent.touch(claims[1])
    assert list(recent.ids()) == ["C-5003", "C-5002"]
    print(paid, list(recent.ids()))


@T.q(E, "ChainMap (layered configuration)", """
AmeriMed settings come from four layers, highest priority first: command-line overrides, environment variables
(`AMERIMED_` prefix, lower-cased, with `"true"/"false"` and digits converted), a site config dict and built-in defaults.
Build them into a `ChainMap`, write `explain(cm, key)` that returns which layer a value came from, and show that
writing to the ChainMap only changes the first layer. Use `new_child()` for a temporary override inside a block.

Acceptance checks:

```python
defaults = {"timeout": 30, "retries": 3, "debug": False, "region": "us-east-1"}
site = {"timeout": 45, "region": "us-west-2"}
env = {"AMERIMED_RETRIES": "5", "AMERIMED_DEBUG": "true", "PATH": "/usr/bin"}
cli = {"timeout": 10}
cm = build_config(cli, env, site, defaults)
assert dict(cm) == {"timeout": 10, "retries": 5, "debug": True, "region": "us-west-2"}
assert [explain(cm, k) for k in ("timeout", "retries", "region", "debug")] == ["cli", "env", "site", "env"]
cm["region"] = "eu-west-1"
assert cli["region"] == "eu-west-1" and site["region"] == "us-west-2"
tmp = cm.new_child({"timeout": 1})
assert tmp["timeout"] == 1 and cm["timeout"] == 10 and explain(cm, "missing") is None
```""")
def _():
    from collections import ChainMap

    LAYERS = ("cli", "env", "site", "defaults")

    def from_env(env, prefix="AMERIMED_"):
        def convert(v):
            if v.lower() in ("true", "false"):
                return v.lower() == "true"
            return int(v) if v.isdigit() else v
        return {k[len(prefix):].lower(): convert(v) for k, v in env.items() if k.startswith(prefix)}

    def build_config(cli, env, site, defaults):
        return ChainMap(cli, from_env(env), site, defaults)

    def explain(cm, key):
        for name, layer in zip(LAYERS, cm.maps):
            if key in layer:
                return name
        return None

    defaults = {"timeout": 30, "retries": 3, "debug": False, "region": "us-east-1"}
    site = {"timeout": 45, "region": "us-west-2"}
    env = {"AMERIMED_RETRIES": "5", "AMERIMED_DEBUG": "true", "PATH": "/usr/bin"}
    cli = {"timeout": 10}
    cm = build_config(cli, env, site, defaults)
    print(dict(cm))
    assert dict(cm) == {"timeout": 10, "retries": 5, "debug": True, "region": "us-west-2"}
    assert [explain(cm, k) for k in ("timeout", "retries", "region", "debug")] == ["cli", "env", "site", "env"]
    cm["region"] = "eu-west-1"
    assert cli["region"] == "eu-west-1" and site["region"] == "us-west-2"
    tmp = cm.new_child({"timeout": 1})
    assert tmp["timeout"] == 1 and cm["timeout"] == 10 and explain(cm, "missing") is None
    print(cli, site)
