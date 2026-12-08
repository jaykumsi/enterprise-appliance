# 25 · collections Module — instructor solutions

[Instructor index](README.md) · [Student questions](../questions/25_collections.md) · Source: [25_collections.py](25_collections.py)

Reference answers only: any answer that produces the same result is acceptable. Output shown is from an actual run against `amerimed.py`.

## Beginner

### COLL-B01 · Counter

Use `Counter` to count encounter types in ENCOUNTERS and print the counts.

```python
from collections import Counter
from amerimed import ENCOUNTERS
print(Counter(e["type"] for e in ENCOUNTERS))
```

Output:

```text
Counter({'Outpatient': 5, 'Emergency': 3, 'Inpatient': 2})
```

### COLL-B02 · Counter

Use `Counter.most_common(2)` to find the two most common insurance plans among PATIENTS.

```python
from collections import Counter
from amerimed import PATIENTS
print(Counter(p["insurance"] for p in PATIENTS).most_common(2))
```

Output:

```text
[('Medicare', 2), ('Aetna', 2)]
```

### COLL-B03 · Counter

Count the letters in `"AMERIMED"` with Counter and print the count of `"M"` and of a missing letter `"Z"` (0, no error).

```python
from collections import Counter
c = Counter("AMERIMED")
print(c["M"], c["Z"])
```

Output:

```text
2 0
```

### COLL-B04 · defaultdict

Use `defaultdict(list)` to group encounter ids by patient id.

```python
from collections import defaultdict
from amerimed import ENCOUNTERS
groups = defaultdict(list)
for e in ENCOUNTERS:
    groups[e["patient_id"]].append(e["encounter_id"])
print(dict(groups))
```

Output:

```text
{101: [1001, 1004], 102: [1002, 1009], 103: [1003, 1010], 104: [1005], 105: [1006], 106: [1007], 107: [1008]}
```

### COLL-B05 · defaultdict

Use `defaultdict(int)` to count claims per status.

```python
from collections import defaultdict
from amerimed import CLAIMS
counts = defaultdict(int)
for c in CLAIMS:
    counts[c["status"]] += 1
print(dict(counts))
```

Output:

```text
{'Paid': 5, 'Denied': 2, 'Pending': 1}
```

### COLL-B06 · deque

Use a `deque` as a waiting-room queue: `append` three patients, `popleft` the first one, then `appendleft` an urgent patient.

```python
from collections import deque
q = deque()
for pid in (101, 102, 103):
    q.append(pid)
print("seen:", q.popleft())
q.appendleft(999)
print(q)
```

Output:

```text
seen: 101
deque([999, 102, 103])
```

### COLL-B07 · deque

Use `deque(maxlen=3)` to keep only the last 3 heart-rate readings while adding 5 readings.

```python
from collections import deque
last3 = deque(maxlen=3)
for hr in (72, 88, 104, 70, 79):
    last3.append(hr)
print(last3)
```

Output:

```text
deque([104, 70, 79], maxlen=3)
```

### COLL-B08 · namedtuple

Create `Patient = namedtuple("Patient", "patient_id name state")` and build one from PATIENTS[0]. Access fields by name and index.

```python
from collections import namedtuple
from amerimed import PATIENTS
Patient = namedtuple("Patient", "patient_id name state")
p = Patient(PATIENTS[0]["patient_id"], PATIENTS[0]["name"], PATIENTS[0]["state"])
print(p.name, p[2], p)
```

Output:

```text
Maria Lopez TX Patient(patient_id=101, name='Maria Lopez', state='TX')
```

### COLL-B09 · namedtuple

Use `namedtuple._make` to build a `Vital` from a tuple and `._asdict()` to convert it back to a dict.

```python
from collections import namedtuple
Vital = namedtuple("Vital", "pid systolic diastolic")
v = Vital._make((101, 128, 82))
print(v, v._asdict())
```

Output:

```text
Vital(pid=101, systolic=128, diastolic=82) {'pid': 101, 'systolic': 128, 'diastolic': 82}
```

### COLL-B10 · OrderedDict

Create an `OrderedDict` of shift order `Day`, `Evening`, `Night`, then move `Day` to the end with `move_to_end`.

```python
from collections import OrderedDict
shifts = OrderedDict([("Day", "07-15"), ("Evening", "15-23"), ("Night", "23-07")])
shifts.move_to_end("Day")
print(list(shifts))
```

Output:

```text
['Evening', 'Night', 'Day']
```

### COLL-B11 · OrderedDict

Use `OrderedDict.popitem(last=False)` to remove the oldest entry of a recent-patients dict.

```python
from collections import OrderedDict
recent = OrderedDict([(101, "Maria"), (102, "James"), (103, "Aisha")])
print(recent.popitem(last=False), list(recent))
```

Output:

```text
(101, 'Maria') [102, 103]
```

### COLL-B12 · ChainMap

Combine `defaults = {"visitors": 2, "wifi": True}` and `icu_rules = {"visitors": 1}` with `ChainMap(icu_rules, defaults)`. Look up
`visitors` and `wifi`.

```python
from collections import ChainMap
defaults = {"visitors": 2, "wifi": True}
icu_rules = {"visitors": 1}
rules = ChainMap(icu_rules, defaults)
print(rules["visitors"], rules["wifi"])
```

Output:

```text
1 True
```

### COLL-B13 · Counter

Use `Counter` arithmetic: count drugs prescribed this month (`["Metformin", "Lisinopril", "Lisinopril"]`) and last month
(`["Lisinopril", "Warfarin"]`). Print the sum and the difference.

```python
from collections import Counter
now = Counter(["Metformin", "Lisinopril", "Lisinopril"])
last = Counter(["Lisinopril", "Warfarin"])
print(now + last, now - last)
```

Output:

```text
Counter({'Lisinopril': 3, 'Metformin': 1, 'Warfarin': 1}) Counter({'Metformin': 1, 'Lisinopril': 1})
```

### COLL-B14 · deque

Rotate the nurse rota `deque(["Ana", "Ben", "Cara"])` by one each day for 3 days, printing who is first each day.

```python
from collections import deque
rota = deque(["Ana", "Ben", "Cara"])
for day in ("Mon", "Tue", "Wed"):
    print(day, rota[0])
    rota.rotate(-1)
```

Output:

```text
Mon Ana
Tue Ben
Wed Cara
```

### COLL-B15 · Counter

Count the states of PATIENTS and print `Counter.total()` and the elements expanded with `.elements()`.

```python
from collections import Counter
from amerimed import PATIENTS
c = Counter(p["state"] for p in PATIENTS)
print(c.total(), sorted(c.elements()))
```

Output:

```text
8 ['CA', 'CA', 'FL', 'IL', 'NY', 'NY', 'TX', 'TX']
```

## Intermediate

### COLL-I01 · defaultdict

Build a nested `defaultdict(lambda: defaultdict(float))` of total charges by month and encounter type.

```python
from collections import defaultdict
from amerimed import ENCOUNTERS
totals = defaultdict(lambda: defaultdict(float))
for e in ENCOUNTERS:
    totals[e["date"][:7]][e["type"]] += e["charge"] or 0
print({m: dict(t) for m, t in totals.items()})
```

Output:

```text
{'2024-01': {'Outpatient': 180.0, 'Inpatient': 5400.0, 'Emergency': 1250.5}, '2024-02': {'Outpatient': 470.0, 'Inpatient': 8900.0}, '2024-03': {'Emergency': 3080.0, 'Outpatient': 210.0}}
```

### COLL-I02 · Counter

Find the diagnosis codes used more than once in DIAGNOSES with Counter, and their descriptions from ICD10_CODES.

```python
from collections import Counter
from amerimed import DIAGNOSES, ICD10_CODES
counts = Counter(code for _, code in DIAGNOSES)
print({code: (n, ICD10_CODES[code]) for code, n in counts.items() if n > 1})
```

Output:

```text
{'E11.9': (2, 'Type 2 diabetes'), 'I10': (3, 'Hypertension'), 'R50.9': (2, 'Fever')}
```

### COLL-I03 · Counter

Compute word frequencies in a few clinical notes with Counter (lower-case, strip punctuation) and print the top 3 words that are
not stop words.

```python
import re
from collections import Counter
notes = ["Fever and cough for 3 days.", "Cough worse at night; fever spikes.", "Fever resolved, cough remains."]
stop = {"and", "for", "at", "the"}
words = Counter(w for n in notes for w in re.findall(r"[a-z]+", n.lower()) if w not in stop)
print(words.most_common(3))
```

Output:

```text
[('fever', 3), ('cough', 3), ('days', 1)]
```

### COLL-I04 · namedtuple

Create a namedtuple `Claim` with a default for `status` (`defaults=["Pending"]`), build all CLAIMS, use `_replace` to mark one paid,
and sort claims by `billed`.

```python
from collections import namedtuple
from amerimed import CLAIMS
Claim = namedtuple("Claim", "claim_id payer billed status", defaults=["Pending"])
claims = [Claim(c["claim_id"], c["payer"], c["billed"], c["status"]) for c in CLAIMS]
print(Claim("C-9001", "Aetna", 100.0), claims[4]._replace(status="Paid"))
print([c.claim_id for c in sorted(claims, key=lambda c: c.billed)])
```

Output:

```text
Claim(claim_id='C-9001', payer='Aetna', billed=100.0, status='Pending') Claim(claim_id='C-5005', payer='Medicaid', billed=8900.0, status='Paid')
['C-5006', 'C-5001', 'C-5004', 'C-5008', 'C-5003', 'C-5007', 'C-5002', 'C-5005']
```

### COLL-I05 · deque

Use a deque to compute a moving average of the last 3 charges for each new encounter (None = 0).

```python
from collections import deque
from amerimed import ENCOUNTERS
window = deque(maxlen=3)
for e in ENCOUNTERS:
    window.append(e["charge"] or 0)
    print(e["encounter_id"], round(sum(window) / len(window), 2))
```

Output:

```text
1001 180.0
1002 2790.0
1003 2276.83
1004 2323.5
1005 3490.17
1006 3123.33
1007 3716.67
1008 820.0
1009 1096.67
1010 396.67
```

### COLL-I06 · deque

Implement BFS over a referral graph `{101: [102, 103], 102: [104], 103: [104, 105], 104: [], 105: []}` with a deque to list patients
reachable from 101 in order.

```python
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
```

Output:

```text
[101, 102, 103, 104, 105]
```

### COLL-I07 · OrderedDict

Build a simple LRU cache class with `OrderedDict` (capacity 2): `get` moves the key to the end, `put` evicts the least recently used.

```python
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
```

Output:

```text
evict (102, 'James')
[101, 103]
```

### COLL-I08 · ChainMap

Use ChainMap for layered configuration: command-line args > environment > site config > defaults. Show which layer each key comes
from, and that writes go to the first mapping only.

```python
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
```

Output:

```text
timeout 5 from cli
db db.amerimed.local from site
debug True from env
{'timeout': 5, 'retries': 3} False
```

### COLL-I09 · ChainMap

Use `ChainMap.new_child()` to model nested variable scopes (global -> function -> block) for a mini rule engine; look up names
and show shadowing.

```python
from collections import ChainMap
scope = ChainMap({"limit": 140, "unit": "mmHg"})
fn_scope = scope.new_child({"limit": 130})
block = fn_scope.new_child({"patient": 101})
print(block["limit"], block["unit"], block["patient"], len(block.maps), block.parents["limit"])
```

Output:

```text
130 mmHg 101 3 130
```

### COLL-I10 · Counter

Use `Counter.update` and `subtract` to manage pharmacy stock: start with stock, receive a delivery, dispense PRESCRIPTIONS (1 unit
each), and print drugs that are out of stock or negative.

```python
from collections import Counter
from amerimed import PRESCRIPTIONS
stock = Counter({"Metformin": 2, "Lisinopril": 1, "Warfarin": 1})
stock.update({"Amoxicillin": 5, "Lisinopril": 1})
stock.subtract(r["drug"] for r in PRESCRIPTIONS)
print({d: n for d, n in stock.items() if n <= 0})
```

Output:

```text
{'Lisinopril': 0, 'Warfarin': 0, 'Atorvastatin': -1, 'Ibuprofen': -1}
```

### COLL-I11 · defaultdict

Use `defaultdict(set)` to build an inverted index from drug -> patient ids, and find drugs taken by more than one patient.

```python
from collections import defaultdict
from amerimed import PRESCRIPTIONS
index = defaultdict(set)
for r in PRESCRIPTIONS:
    index[r["drug"]].add(r["patient_id"])
print({d: sorted(p) for d, p in index.items() if len(p) > 1})
```

Output:

```text
{'Lisinopril': [101, 102]}
```

### COLL-I12 · namedtuple

Subclass a namedtuple to add a computed property: `class Reading(namedtuple("Reading", "sys dia"))` with `@property category`. Use
`__slots__ = ()` to keep it lightweight.

```python
from collections import namedtuple
from amerimed import VITALS

class Reading(namedtuple("Reading", "sys dia")):
    __slots__ = ()

    @property
    def category(self):
        return "high" if self.sys >= 140 or self.dia >= 90 else "ok"

print([(r, r.category) for r in (Reading(v["systolic"], v["diastolic"]) for v in VITALS[:4])])
```

Output:

```text
[(Reading(sys=128, dia=82), 'ok'), (Reading(sys=152, dia=95), 'high'), (Reading(sys=118, dia=76), 'ok'), (Reading(sys=135, dia=85), 'ok')]
```

### COLL-I13 · deque

Use `deque` as a stack AND a queue: undo history for chart edits (stack: `append`/`pop`) and print queue (queue: `append`/`popleft`).

```python
from collections import deque
undo = deque()
for edit in ("set BP", "add allergy", "set weight"):
    undo.append(edit)
print("undo", undo.pop())
printer = deque(["chart 101", "chart 102"])
printer.append("chart 103")
print("printing", printer.popleft(), "| remaining", list(printer))
```

Output:

```text
undo set weight
printing chart 101 | remaining ['chart 102', 'chart 103']
```

### COLL-I14 · Counter

Compare two Counters with `==`, `<=` (subset, Python 3.10+) and find the intersection `&` / union `|` of required vs available
supplies.

```python
from collections import Counter
required = Counter(gloves=10, masks=5, gowns=2)
available = Counter(gloves=20, masks=3, gowns=2)
print(required <= available, required & available, required | available, required - available)
```

Output:

```text
False Counter({'gloves': 10, 'masks': 3, 'gowns': 2}) Counter({'gloves': 20, 'masks': 5, 'gowns': 2}) Counter({'masks': 2})
```

### COLL-I15 · defaultdict

Use `defaultdict` with a custom factory (a function returning a dict template) to accumulate per-provider statistics
(`visits`, `total`, `types`).

```python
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
```

Output:

```text
1 3 7820.0 ['Emergency', 'Inpatient', 'Outpatient']
2 4 540.0 ['Outpatient']
3 2 2230.5 ['Emergency']
4 1 8900.0 ['Inpatient']
```

## Advanced

### COLL-A01 · Counter

Detect anomalies with Counter: compare this week's diagnosis code counts with a baseline and flag codes whose count at least doubled
(ignoring codes with baseline < 1, treat them as "new"). Print increases sorted by ratio.

```python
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
```

Output:

```text
[('R50.9', 4.0, 4), ('S52.501A', 'new', 2)]
```

### COLL-A02 · deque

Implement a sliding-window rate monitor with a deque of timestamps: given ER arrival minutes, report every minute where more than 3
patients arrived in the previous 10 minutes.

```python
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
```

Output:

```text
[(5, 4), (7, 5), (23, 4), (24, 5)]
```

### COLL-A03 · OrderedDict

Use `OrderedDict` equality semantics (order-sensitive) to detect whether a clinical checklist was completed in the required order:
compare the recorded order of steps with the required order.

```python
from collections import OrderedDict
required = OrderedDict.fromkeys(["identify patient", "verify allergy", "give medication", "document"])
good = OrderedDict.fromkeys(["identify patient", "verify allergy", "give medication", "document"])
bad = OrderedDict.fromkeys(["identify patient", "give medication", "verify allergy", "document"])
print(good == required, bad == required, dict(bad) == dict(required))
```

Output:

```text
True False True
```

### COLL-A04 · ChainMap

Build a scoped symbol table for a tiny formula evaluator: global constants, then per-patient values, then per-encounter overrides;
evaluate `"charge * rate"` with `eval` restricted to the ChainMap (no builtins).

```python
from collections import ChainMap
from amerimed import ENCOUNTERS
constants = {"rate": 0.2, "cap": 500}
for e in ENCOUNTERS[:4]:
    scope = ChainMap({"rate": 0.1} if e["type"] == "Emergency" else {}, {"charge": e["charge"] or 0}, constants)
    print(e["encounter_id"], e["type"], eval("min(charge * rate, cap)", {"__builtins__": {"min": min}}, scope))
```

Output:

```text
1001 Outpatient 36.0
1002 Inpatient 500
1003 Emergency 125.05000000000001
1004 Outpatient 64.0
```

### COLL-A05 · namedtuple

Generate namedtuple classes dynamically from CSV headers (sanitising names with `rename=True`), parse a CSV with bad headers
(`"patient id"`, `"class"`, `"2nd_dx"`) and show the resulting field names.

```python
import csv
import io
from collections import namedtuple
text = "patient id,class,2nd_dx\n101,A,I10\n102,B,E11.9\n"
reader = csv.reader(io.StringIO(text))
headers = next(reader)
Row = namedtuple("Row", headers, rename=True)
rows = [Row(*r) for r in reader]
print(Row._fields, rows[0])
```

Output:

```text
('_0', '_1', '_2') Row(_0='101', _1='A', _2='I10')
```

### COLL-A06 · defaultdict

Build a trie (prefix tree) of drug names with a recursive `defaultdict`, then implement autocomplete for prefixes "L", "Me", "W".

```python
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
```

Output:

```text
{'L': ['Lisinopril'], 'Me': ['Metformin'], 'W': ['Warfarin'], 'Z': []}
```

### COLL-A07 · Counter

Implement a bag-of-words similarity between two notes using Counter (cosine similarity) and find the most similar pair among
four notes.

```python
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
```

Output:

```text
(3, 4) 0.507
```

### COLL-A08 · deque

Simulate an ER with two doctors using deques: one queue per ESI level (1-3), always serve the highest-priority non-empty queue;
process arrivals and print the service order.

```python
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
```

Output:

```text
[104, 102, 105, 101, 103, 106]
```

### COLL-A09 · UserDict / UserList

Subclass `collections.UserList` to make an `AuditedList` that records every append/remove in a history list, and
`collections.UserDict` for a dict that lower-cases string keys.

```python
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
```

Output:

```text
[102] [('append', 102), ('remove', 101)] 5 {'icu': 5}
```

### COLL-A10 · Counter

Compute the "mode" visit type per provider and detect ties: for each provider use `Counter.most_common()` and report all types
that share the top count.

```python
from collections import Counter, defaultdict
from amerimed import ENCOUNTERS
per = defaultdict(Counter)
for e in ENCOUNTERS:
    per[e["provider_id"]][e["type"]] += 1
for pid, c in sorted(per.items()):
    top = c.most_common()
    best = top[0][1]
    print(pid, [t for t, n in top if n == best], "(tie)" if sum(n == best for _, n in top) > 1 else "")
```

Output:

```text
1 ['Inpatient', 'Outpatient', 'Emergency'] (tie)
2 ['Outpatient'] 
3 ['Emergency'] 
4 ['Inpatient']
```

### COLL-A11 · namedtuple vs dataclass

Compare namedtuple and dataclass for a `Vital` record: memory (`sys.getsizeof`), immutability, attribute access speed (`timeit`),
and unpacking. Print the findings.

```python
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
```

Output:

```text
sizes 72 56 | unpack nt ok: True
namedtuple is immutable; dataclass (non-frozen) is mutable: True
timed: True True
```

### COLL-A12 · deque

Use `deque.rotate` and indexing to implement a circular bed-assignment allocator: beds in a ring, each new patient gets the next free
bed after the last assigned one; discharged beds become free again.

```python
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
```

Output:

```text
A B
C A
```

### COLL-A13 · OrderedDict

Implement a time-ordered event log with `OrderedDict` keyed by event id that supports "get the last N events", "expire events older
than T" (pop from the front) efficiently. Simulate 8 events.

```python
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
```

Output:

```text
[('E6', 15), ('E7', 16), ('E8', 20)]
['E5', 'E6', 'E7', 'E8']
```

### COLL-A14 · ChainMap

Write `merged_view(*dicts)` returning a ChainMap and show it is a live view (changes to underlying dicts are visible), unlike
`{**a, **b}` which copies. Measure that building a ChainMap of 3 large dicts is much faster than merging them.

```python
import timeit
from collections import ChainMap
a = {f"k{i}": i for i in range(50_000)}
b = {f"j{i}": i for i in range(50_000)}
view, copy_ = ChainMap(a, b), {**b, **a}
a["new"] = 1
print("new" in view, "new" in copy_)
print("ChainMap faster:", timeit.timeit(lambda: ChainMap(a, b), number=20) < timeit.timeit(lambda: {**b, **a}, number=20))
```

Output:

```text
True False
ChainMap faster: True
```

### COLL-A15 · Combining collections

Build a daily census report using several collections together: `defaultdict(Counter)` for type counts per month, `deque` for the
last 3 encounters seen, `namedtuple` for report rows, and `OrderedDict` sorted by month. Print the report.

```python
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
```

Output:

```text
Row(month='2024-01', total=3, by_type={'Outpatient': 1, 'Inpatient': 1, 'Emergency': 1})
Row(month='2024-02', total=3, by_type={'Outpatient': 2, 'Inpatient': 1})
Row(month='2024-03', total=4, by_type={'Emergency': 2, 'Outpatient': 2})
recent: [1008, 1009, 1010]
```

## Expert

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

```python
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
```

Output:

```text
growth {'Lisinopril': 6, 'Amoxicillin': 12}
decline {'Metformin': 2, 'Atorvastatin': 18}
total {'Metformin': 78, 'Lisinopril': 56, 'Atorvastatin': 18, 'Warfarin': 10, 'Amoxicillin': 12}
min {'Metformin': 38, 'Lisinopril': 25, 'Warfarin': 5}
max {'Metformin': 40, 'Lisinopril': 31, 'Atorvastatin': 18, 'Warfarin': 5, 'Amoxicillin': 12}
top2 [('Metformin', 78), ('Lisinopril', 56)]
only_one_month {'Amoxicillin', 'Atorvastatin'}
signed_change {'Metformin': -2, 'Lisinopril': 6, 'Amoxicillin': 12, 'Warfarin': 0, 'Atorvastatin': -18}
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

```python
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
```

Output:

```text
['Reed', 'Kim', 'Ortiz', 'Rehab']
{'Nair': 1, 'Kim': 1, 'Ortiz': 2, 'Rehab': 1}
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

```python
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
```

Output:

```text
{'count': 2, 'mean': 77.5, 'max': 85}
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

```python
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
```

Output:

```text
ValueError: unknown fields: ['colour']
Claim(claim_id='C-5003', encounter_id=1003, payer='Cigna', billed=1250.5, paid=1000.0, status='Paid') ['C-5003', 'C-5002']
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

```python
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
```

Output:

```text
{'timeout': 10, 'retries': 5, 'debug': True, 'region': 'us-west-2'}
{'timeout': 10, 'region': 'eu-west-1'} {'timeout': 45, 'region': 'us-west-2'}
```
