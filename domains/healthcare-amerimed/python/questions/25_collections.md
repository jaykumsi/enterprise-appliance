# 25 · collections Module

[All topics](README.md) · [Practice data](DATA_GUIDE.md) · Study material: [python-libraries/collections](https://github.com/tinitiateprime/python/tree/main/python-libraries/collections)

Subtopics: Counter, defaultdict, deque, namedtuple, OrderedDict and ChainMap.

Put `amerimed.py` in the same folder as your answer file and start with `from amerimed import *` whenever a question uses PATIENTS, ENCOUNTERS, CLAIMS or the other practice data.

## Beginner

### COLL-B01 · Counter

Use `Counter` to count encounter types in ENCOUNTERS and print the counts.

### COLL-B02 · Counter

Use `Counter.most_common(2)` to find the two most common insurance plans among PATIENTS.

### COLL-B03 · Counter

Count the letters in `"AMERIMED"` with Counter and print the count of `"M"` and of a missing letter `"Z"` (0, no error).

### COLL-B04 · defaultdict

Use `defaultdict(list)` to group encounter ids by patient id.

### COLL-B05 · defaultdict

Use `defaultdict(int)` to count claims per status.

### COLL-B06 · deque

Use a `deque` as a waiting-room queue: `append` three patients, `popleft` the first one, then `appendleft` an urgent patient.

### COLL-B07 · deque

Use `deque(maxlen=3)` to keep only the last 3 heart-rate readings while adding 5 readings.

### COLL-B08 · namedtuple

Create `Patient = namedtuple("Patient", "patient_id name state")` and build one from PATIENTS[0]. Access fields by name and index.

### COLL-B09 · namedtuple

Use `namedtuple._make` to build a `Vital` from a tuple and `._asdict()` to convert it back to a dict.

### COLL-B10 · OrderedDict

Create an `OrderedDict` of shift order `Day`, `Evening`, `Night`, then move `Day` to the end with `move_to_end`.

### COLL-B11 · OrderedDict

Use `OrderedDict.popitem(last=False)` to remove the oldest entry of a recent-patients dict.

### COLL-B12 · ChainMap

Combine `defaults = {"visitors": 2, "wifi": True}` and `icu_rules = {"visitors": 1}` with `ChainMap(icu_rules, defaults)`. Look up
`visitors` and `wifi`.

### COLL-B13 · Counter

Use `Counter` arithmetic: count drugs prescribed this month (`["Metformin", "Lisinopril", "Lisinopril"]`) and last month
(`["Lisinopril", "Warfarin"]`). Print the sum and the difference.

### COLL-B14 · deque

Rotate the nurse rota `deque(["Ana", "Ben", "Cara"])` by one each day for 3 days, printing who is first each day.

### COLL-B15 · Counter

Count the states of PATIENTS and print `Counter.total()` and the elements expanded with `.elements()`.

## Intermediate

### COLL-I01 · defaultdict

Build a nested `defaultdict(lambda: defaultdict(float))` of total charges by month and encounter type.

### COLL-I02 · Counter

Find the diagnosis codes used more than once in DIAGNOSES with Counter, and their descriptions from ICD10_CODES.

### COLL-I03 · Counter

Compute word frequencies in a few clinical notes with Counter (lower-case, strip punctuation) and print the top 3 words that are
not stop words.

### COLL-I04 · namedtuple

Create a namedtuple `Claim` with a default for `status` (`defaults=["Pending"]`), build all CLAIMS, use `_replace` to mark one paid,
and sort claims by `billed`.

### COLL-I05 · deque

Use a deque to compute a moving average of the last 3 charges for each new encounter (None = 0).

### COLL-I06 · deque

Implement BFS over a referral graph `{101: [102, 103], 102: [104], 103: [104, 105], 104: [], 105: []}` with a deque to list patients
reachable from 101 in order.

### COLL-I07 · OrderedDict

Build a simple LRU cache class with `OrderedDict` (capacity 2): `get` moves the key to the end, `put` evicts the least recently used.

### COLL-I08 · ChainMap

Use ChainMap for layered configuration: command-line args > environment > site config > defaults. Show which layer each key comes
from, and that writes go to the first mapping only.

### COLL-I09 · ChainMap

Use `ChainMap.new_child()` to model nested variable scopes (global -> function -> block) for a mini rule engine; look up names
and show shadowing.

### COLL-I10 · Counter

Use `Counter.update` and `subtract` to manage pharmacy stock: start with stock, receive a delivery, dispense PRESCRIPTIONS (1 unit
each), and print drugs that are out of stock or negative.

### COLL-I11 · defaultdict

Use `defaultdict(set)` to build an inverted index from drug -> patient ids, and find drugs taken by more than one patient.

### COLL-I12 · namedtuple

Subclass a namedtuple to add a computed property: `class Reading(namedtuple("Reading", "sys dia"))` with `@property category`. Use
`__slots__ = ()` to keep it lightweight.

### COLL-I13 · deque

Use `deque` as a stack AND a queue: undo history for chart edits (stack: `append`/`pop`) and print queue (queue: `append`/`popleft`).

### COLL-I14 · Counter

Compare two Counters with `==`, `<=` (subset, Python 3.10+) and find the intersection `&` / union `|` of required vs available
supplies.

### COLL-I15 · defaultdict

Use `defaultdict` with a custom factory (a function returning a dict template) to accumulate per-provider statistics
(`visits`, `total`, `types`).

## Advanced

### COLL-A01 · Counter

Detect anomalies with Counter: compare this week's diagnosis code counts with a baseline and flag codes whose count at least doubled
(ignoring codes with baseline < 1, treat them as "new"). Print increases sorted by ratio.

### COLL-A02 · deque

Implement a sliding-window rate monitor with a deque of timestamps: given ER arrival minutes, report every minute where more than 3
patients arrived in the previous 10 minutes.

### COLL-A03 · OrderedDict

Use `OrderedDict` equality semantics (order-sensitive) to detect whether a clinical checklist was completed in the required order:
compare the recorded order of steps with the required order.

### COLL-A04 · ChainMap

Build a scoped symbol table for a tiny formula evaluator: global constants, then per-patient values, then per-encounter overrides;
evaluate `"charge * rate"` with `eval` restricted to the ChainMap (no builtins).

### COLL-A05 · namedtuple

Generate namedtuple classes dynamically from CSV headers (sanitising names with `rename=True`), parse a CSV with bad headers
(`"patient id"`, `"class"`, `"2nd_dx"`) and show the resulting field names.

### COLL-A06 · defaultdict

Build a trie (prefix tree) of drug names with a recursive `defaultdict`, then implement autocomplete for prefixes "L", "Me", "W".

### COLL-A07 · Counter

Implement a bag-of-words similarity between two notes using Counter (cosine similarity) and find the most similar pair among
four notes.

### COLL-A08 · deque

Simulate an ER with two doctors using deques: one queue per ESI level (1-3), always serve the highest-priority non-empty queue;
process arrivals and print the service order.

### COLL-A09 · UserDict / UserList

Subclass `collections.UserList` to make an `AuditedList` that records every append/remove in a history list, and
`collections.UserDict` for a dict that lower-cases string keys.

### COLL-A10 · Counter

Compute the "mode" visit type per provider and detect ties: for each provider use `Counter.most_common()` and report all types
that share the top count.

### COLL-A11 · namedtuple vs dataclass

Compare namedtuple and dataclass for a `Vital` record: memory (`sys.getsizeof`), immutability, attribute access speed (`timeit`),
and unpacking. Print the findings.

### COLL-A12 · deque

Use `deque.rotate` and indexing to implement a circular bed-assignment allocator: beds in a ring, each new patient gets the next free
bed after the last assigned one; discharged beds become free again.

### COLL-A13 · OrderedDict

Implement a time-ordered event log with `OrderedDict` keyed by event id that supports "get the last N events", "expire events older
than T" (pop from the front) efficiently. Simulate 8 events.

### COLL-A14 · ChainMap

Write `merged_view(*dicts)` returning a ChainMap and show it is a live view (changes to underlying dicts are visible), unlike
`{**a, **b}` which copies. Measure that building a ChainMap of 3 large dicts is much faster than merging them.

### COLL-A15 · Combining collections

Build a daily census report using several collections together: `defaultdict(Counter)` for type counts per month, `deque` for the
last 3 encounters seen, `namedtuple` for report rows, and `OrderedDict` sorted by month. Print the report.

## Expert

Expert questions are job-ready challenges: each one combines several ideas, has traps in the data and ends with **acceptance checks**. Paste the checks under your answer and run it: if every `assert` passes, your answer is correct.

### COLL-E01 · Counter (arithmetic and most_common)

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
```

### COLL-E02 · defaultdict (graphs)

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
```

### COLL-E03 · deque (sliding-window rate monitor)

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
```

### COLL-E04 · namedtuple and OrderedDict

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
```

### COLL-E05 · ChainMap (layered configuration)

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
```
