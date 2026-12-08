# 24 · Iterators and Generators — instructor solutions

[Instructor index](README.md) · [Student questions](../questions/24_iterators_generators.md) · Source: [24_iterators_generators.py](24_iterators_generators.py)

Reference answers only: any answer that produces the same result is acceptable. Output shown is from an actual run against `amerimed.py`.

## Beginner

### GEN-B01 · Iterator

Get an iterator over the ward list with `iter()` and call `next()` three times. Catch `StopIteration` on the fourth call.

```python
it = iter(["ICU", "ER", "Ward"])
print(next(it), next(it), next(it))
try:
    next(it)
except StopIteration:
    print("StopIteration: no more wards")
```

Output:

```text
ICU ER Ward
StopIteration: no more wards
```

### GEN-B02 · Iterator

Use `next(it, default)` to read the first Open encounter from an iterator without an exception if none exists.

```python
from amerimed import ENCOUNTERS
it = (e for e in ENCOUNTERS if e["status"] == "Open")
print(next(it)["encounter_id"], next(iter([]), "none open"))
```

Output:

```text
1005 none open
```

### GEN-B03 · Generator function

Write a generator `countdown(n)` that yields n down to 1. Loop over `countdown(5)`.

```python
def countdown(n):
    while n > 0:
        yield n
        n -= 1

print(list(countdown(5)))
```

Output:

```text
[5, 4, 3, 2, 1]
```

### GEN-B04 · Generator function

Write a generator `patient_names()` that yields each name from PATIENTS. Print the first two with `next()`.

```python
from amerimed import PATIENTS

def patient_names():
    for p in PATIENTS:
        yield p["name"]

g = patient_names()
print(next(g), next(g))
```

Output:

```text
Maria Lopez James Carter
```

### GEN-B05 · Generator expression

Create a generator expression for the squares of 1-5 and convert it to a list. Show its type before converting.

```python
g = (n * n for n in range(1, 6))
print(type(g).__name__, list(g))
```

Output:

```text
generator [1, 4, 9, 16, 25]
```

### GEN-B06 · Generators in a loop

Write a generator `open_encounters()` that yields only Open encounters and use it in a `for` loop.

```python
from amerimed import ENCOUNTERS

def open_encounters():
    for e in ENCOUNTERS:
        if e["status"] == "Open":
            yield e

for e in open_encounters():
    print(e["encounter_id"], e["type"])
```

Output:

```text
1005 Inpatient
1008 Outpatient
1010 Outpatient
```

### GEN-B07 · Generator exhaustion

Show that a generator can only be consumed once: `list()` it twice and print both results.

```python
g = (c for c in "ICU")
print(list(g), list(g))
```

Output:

```text
['I', 'C', 'U'] []
```

### GEN-B08 · Iterator

Show that lists, strings, dicts and files are iterable by calling `iter()` on each (create a small file first).

```python
with open("wards.txt", "w") as f:
    f.write("ICU\nER\n")
with open("wards.txt") as f:
    for obj in ([1, 2], "AB", {"a": 1}, f):
        it = iter(obj)
        print(type(obj).__name__, repr(next(it)))
```

Output:

```text
list 1
str 'A'
dict 'a'
TextIOWrapper 'ICU\n'
```

### GEN-B09 · Generator function

Write `even_ids(start, end)` that yields even patient ids in a range.

```python
def even_ids(start, end):
    for n in range(start, end + 1):
        if n % 2 == 0:
            yield n

print(list(even_ids(101, 108)))
```

Output:

```text
[102, 104, 106, 108]
```

### GEN-B10 · Iterator class

Write an iterator class `BedNumbers` that yields bed ids `"101A"`, `"101B"`, ... up to a given count using `__iter__` and
`__next__`.

```python
class BedNumbers:
    def __init__(self, count):
        self.count, self.i = count, 0

    def __iter__(self):
        return self

    def __next__(self):
        if self.i >= self.count:
            raise StopIteration
        bed = f"101{chr(ord('A') + self.i)}"
        self.i += 1
        return bed

print(list(BedNumbers(4)))
```

Output:

```text
['101A', '101B', '101C', '101D']
```

### GEN-B11 · enumerate and zip are iterators

Show that `enumerate` and `zip` return iterators: call `next()` on each.

```python
e = enumerate(["ICU", "ER"])
z = zip([101, 102], ["Maria", "James"])
print(next(e), next(z), iter(e) is e)
```

Output:

```text
(0, 'ICU') (101, 'Maria') True
```

### GEN-B12 · Generator function

Write `fahrenheit_to_celsius(temps)` as a generator and use it on the VITALS temperatures.

```python
from amerimed import VITALS

def fahrenheit_to_celsius(temps):
    for t in temps:
        yield round((t - 32) * 5 / 9, 1)

print(list(fahrenheit_to_celsius(v["temp_f"] for v in VITALS)))
```

Output:

```text
[37.0, 37.3, 38.5, 36.9, 37.2, 36.8, 37.7, 37.1]
```

### GEN-B13 · Generators and memory

Compare `sys.getsizeof` of a list of 100,000 ids vs a generator expression producing them.

```python
import sys
print(sys.getsizeof([n for n in range(100_000)]) > sys.getsizeof(n for n in range(100_000)))
```

Output:

```text
True
```

### GEN-B14 · Generators in a loop

Use a generator with `sum()` to total the paid amounts without building a list.

```python
from amerimed import CLAIMS
print(sum(c["paid"] for c in CLAIMS))
```

Output:

```text
7060.0
```

### GEN-B15 · Infinite generators

Write an infinite generator `ticket_numbers()` (1, 2, 3, ...) and take the first five tickets with a loop and `break`.

```python
def ticket_numbers():
    n = 1
    while True:
        yield n
        n += 1

tickets = []
for t in ticket_numbers():
    tickets.append(f"T-{t:03d}")
    if len(tickets) == 5:
        break
print(tickets)
```

Output:

```text
['T-001', 'T-002', 'T-003', 'T-004', 'T-005']
```

## Intermediate

### GEN-I01 · Generator pipelines

Build a generator pipeline over INTAKE_LINES: `read(lines)` -> `parse(rows)` (split on `|`, skip bad lines) -> `clean(records)`
(title-case names). Print the results.

```python
from amerimed import INTAKE_LINES

def read(lines):
    for line in lines:
        yield line.strip()

def parse(rows):
    for r in rows:
        parts = [p.strip() for p in r.split("|")]
        if len(parts) == 4:
            yield parts

def clean(records):
    for pid, name, dob, state in records:
        yield {"id": int(pid), "name": name.title(), "dob": dob, "state": state.upper()}

for rec in clean(parse(read(INTAKE_LINES))):
    print(rec)
```

Output:

```text
{'id': 101, 'name': 'Maria Lopez', 'dob': '1984-03-12', 'state': 'TX'}
{'id': 102, 'name': 'James Carter', 'dob': '1959-11-02', 'state': 'NY'}
{'id': 103, 'name': 'Aisha Khan', 'dob': '1992-07-25', 'state': 'IL'}
{'id': 104, 'name': 'Robert Chen', 'dob': '1975-01-30', 'state': 'CA'}
```

### GEN-I02 · Iterator class

Write an iterable `Schedule` class (NOT an iterator itself) whose `__iter__` returns a new generator each time, so it can be
looped over twice. Compare with an iterator class that can only be used once.

```python
class Schedule:
    def __init__(self, slots):
        self.slots = slots

    def __iter__(self):
        yield from self.slots

class OneShot:
    def __init__(self, slots):
        self.it = iter(slots)

    def __iter__(self):
        return self

    def __next__(self):
        return next(self.it)

s, o = Schedule(["09:00", "09:30"]), OneShot(["09:00", "09:30"])
print(list(s), list(s), "|", list(o), list(o))
```

Output:

```text
['09:00', '09:30'] ['09:00', '09:30'] | ['09:00', '09:30'] []
```

### GEN-I03 · yield from

Use `yield from` to write `all_items()` that yields every encounter id, then every claim id, then every rx id.

```python
from amerimed import CLAIMS, ENCOUNTERS, PRESCRIPTIONS

def all_items():
    yield from (e["encounter_id"] for e in ENCOUNTERS)
    yield from (c["claim_id"] for c in CLAIMS)
    yield from (r["rx_id"] for r in PRESCRIPTIONS)

items = list(all_items())
print(len(items), items[:2], items[10:12], items[-1])
```

Output:

```text
25 [1001, 1002] ['C-5001', 'C-5002'] 9007
```

### GEN-I04 · Dynamic generators

Write `batches(items, size)` that yields lists of `size` items (last one may be smaller). Batch the encounter ids in 4s.

```python
from amerimed import ENCOUNTERS

def batches(items, size):
    batch = []
    for item in items:
        batch.append(item)
        if len(batch) == size:
            yield batch
            batch = []
    if batch:
        yield batch

print(list(batches((e["encounter_id"] for e in ENCOUNTERS), 4)))
```

Output:

```text
[[1001, 1002, 1003, 1004], [1005, 1006, 1007, 1008], [1009, 1010]]
```

### GEN-I05 · itertools

Use `itertools.islice` to take encounters 3-6 from a generator, `itertools.count` to number them from 1001, and
`itertools.cycle` to assign nurses Ana/Ben round-robin.

```python
from itertools import count, cycle, islice
from amerimed import ENCOUNTERS
window = islice((e["encounter_id"] for e in ENCOUNTERS), 2, 6)
print(list(zip(count(1), window, cycle(["Ana", "Ben"]))))
```

Output:

```text
[(1, 1003, 'Ana'), (2, 1004, 'Ben'), (3, 1005, 'Ana'), (4, 1006, 'Ben')]
```

### GEN-I06 · Generator with state

Write a generator `running_total(values)` that yields the cumulative sum after each value. Apply to encounter charges (None = 0).
Compare with `itertools.accumulate`.

```python
from itertools import accumulate
from amerimed import ENCOUNTERS

def running_total(values):
    total = 0
    for v in values:
        total += v
        yield round(total, 2)

charges = [e["charge"] or 0 for e in ENCOUNTERS]
print(list(running_total(charges)) == [round(x, 2) for x in accumulate(charges)], list(running_total(charges))[-1])
```

Output:

```text
True 19490.5
```

### GEN-I07 · Generator send

Write a coroutine-style generator `monitor()` that receives heart rates with `send()` and yields `"ALERT"` when a value is above
100, else `"ok"`. Prime it with `next()` first.

```python
def monitor():
    status = None
    while True:
        hr = yield status
        status = "ALERT" if hr > 100 else "ok"

m = monitor()
next(m)
print([m.send(hr) for hr in (72, 104, 88, 130)])
```

Output:

```text
['ok', 'ALERT', 'ok', 'ALERT']
```

### GEN-I08 · Iterator class

Write a `DateRange(start, end)` iterator class yielding each `date` between two ISO dates (inclusive). Count the days in Q1 2024.

```python
from datetime import date, timedelta

class DateRange:
    def __init__(self, start, end):
        self.current, self.end = date.fromisoformat(start), date.fromisoformat(end)

    def __iter__(self):
        return self

    def __next__(self):
        if self.current > self.end:
            raise StopIteration
        d = self.current
        self.current += timedelta(days=1)
        return d

days = list(DateRange("2024-01-01", "2024-03-31"))
print(len(days), days[0], days[-1])
```

Output:

```text
91 2024-01-01 2024-03-31
```

### GEN-I09 · Generator expressions

Use generator expressions with `any`, `all`, `max`, `min` (with default) to answer: any denied claim? all patients have a dob?
max charge? min charge of Inpatient Open encounters (default None)?

```python
from amerimed import CLAIMS, ENCOUNTERS, PATIENTS
print(any(c["status"] == "Denied" for c in CLAIMS), all(p["dob"] for p in PATIENTS),
      max(e["charge"] for e in ENCOUNTERS if e["charge"] is not None),
      min((e["charge"] for e in ENCOUNTERS if e["type"] == "Telehealth"), default=None))
```

Output:

```text
True True 8900.0 None
```

### GEN-I10 · Generators reading files

Write a file with 1,000 log lines, then write a generator `error_lines(path)` that yields only lines containing `ERROR` without
reading the whole file into memory. Count them.

```python
with open("app.log", "w") as f:
    for i in range(1000):
        f.write(f"{i} {'ERROR' if i % 50 == 0 else 'INFO'} claim processed\n")

def error_lines(path):
    with open(path) as f:
        for line in f:
            if "ERROR" in line:
                yield line.rstrip()

errs = error_lines("app.log")
print(next(errs), sum(1 for _ in errs) + 1)
```

Output:

```text
0 ERROR claim processed 20
```

### GEN-I11 · Generator return values

A generator can `return` a value, which appears in `StopIteration.value` and is the result of `yield from`. Write `validate(rows)`
that yields bad rows and returns the count of good ones; capture both with a delegating generator.

```python
from amerimed import PATIENTS

def validate(rows):
    good = 0
    for r in rows:
        if r["email"] is None or r["phone"] is None:
            yield r["patient_id"]
        else:
            good += 1
    return good

def report(rows):
    good = yield from validate(rows)
    print("good rows:", good)

print("bad rows:", list(report(PATIENTS)))
```

Output:

```text
good rows: 6
bad rows: [104, 106]
```

### GEN-I12 · itertools

Use `itertools.groupby` on encounters sorted by month to yield `(month, count)`, `itertools.chain.from_iterable` to flatten
drug lists, and `itertools.takewhile` to read charges until the first one above 2000.

```python
from itertools import chain, groupby, takewhile
from amerimed import ENCOUNTERS
print([(m, len(list(g))) for m, g in groupby(sorted(ENCOUNTERS, key=lambda e: e["date"]), key=lambda e: e["date"][:7])])
print(list(chain.from_iterable([["Metformin"], ["Atorvastatin", "Lisinopril"]])))
print(list(takewhile(lambda c: c <= 2000, (e["charge"] or 0 for e in ENCOUNTERS))))
```

Output:

```text
[('2024-01', 3), ('2024-02', 3), ('2024-03', 4)]
['Metformin', 'Atorvastatin', 'Lisinopril']
[180.0]
```

### GEN-I13 · Lazy evaluation

Show lazy evaluation: write a generator that prints `producing <n>` before each yield, build `map`/`filter` on top, and show
nothing is produced until you iterate.

```python
def produce():
    for n in range(1, 5):
        print("producing", n)
        yield n

pipeline = map(lambda x: x * 10, filter(lambda x: x % 2 == 0, produce()))
print("pipeline created")
print(list(pipeline))
```

Output:

```text
pipeline created
producing 1
producing 2
producing 3
producing 4
[20, 40]
```

### GEN-I14 · Generators in a loop

Write `sliding_window(seq, n)` as a generator using `collections.deque(maxlen=n)` and print 3-reading windows of systolic
values with their averages.

```python
from collections import deque
from amerimed import VITALS

def sliding_window(seq, n):
    win = deque(maxlen=n)
    for x in seq:
        win.append(x)
        if len(win) == n:
            yield tuple(win)

for w in sliding_window((v["systolic"] for v in VITALS), 3):
    print(w, round(sum(w) / 3, 1))
```

Output:

```text
(128, 152, 118) 132.7
(152, 118, 135) 135.0
(118, 135, 141) 131.3
(135, 141, 110) 128.7
(141, 110, 165) 138.7
(110, 165, 122) 132.3
```

### GEN-I15 · Generator close and cleanup

Use `try/finally` inside a generator to print `closing chart stream` when the consumer stops early (`break`) — the generator's
`close()` triggers `GeneratorExit`.

```python
def chart_stream():
    try:
        for pid in range(101, 109):
            yield pid
    finally:
        print("closing chart stream")

g = chart_stream()
for pid in g:
    if pid == 103:
        break
g.close()
print("consumer done at", pid)
```

Output:

```text
closing chart stream
consumer done at 103
```

## Advanced

### GEN-A01 · Generator pipelines

Process a large synthetic CSV of 50,000 claims as a stream: write it to disk, then a pipeline of generators (read -> parse with
csv -> filter Denied -> aggregate by payer) that never holds all rows in memory. Print the totals.

```python
import csv
import random
random.seed(3)
with open("claims_big.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["claim_id", "payer", "billed", "status"])
    for i in range(50_000):
        w.writerow([f"C-{i}", random.choice(["Aetna", "Cigna", "Medicare"]), round(random.uniform(50, 5000), 2),
                    random.choice(["Paid", "Paid", "Denied", "Pending"])])

def rows(path):
    with open(path, newline="") as f:
        yield from csv.DictReader(f)

def denied(rs):
    return (r for r in rs if r["status"] == "Denied")

totals = {}
for r in denied(rows("claims_big.csv")):
    totals[r["payer"]] = totals.get(r["payer"], 0) + float(r["billed"])
print({k: round(v, 2) for k, v in sorted(totals.items())})
```

Output:

```text
{'Aetna': 10678344.19, 'Cigna': 10598243.66, 'Medicare': 10533208.9}
```

### GEN-A02 · Coroutines with send

Build a push-based pipeline of coroutines: `source -> filter_high(target) -> alert_sink()`. The source sends VITALS rows into
the filter coroutine, which forwards systolic >= 140 rows to the sink; the sink collects alerts. Close the chain at the end.

```python
from amerimed import VITALS

def coroutine(fn):
    def start(*a, **k):
        g = fn(*a, **k)
        next(g)
        return g
    return start

@coroutine
def alert_sink(store):
    try:
        while True:
            row = yield
            store.append(f"ALERT {row['patient_id']} {row['systolic']}/{row['diastolic']}")
    except GeneratorExit:
        store.append("sink closed")

@coroutine
def filter_high(target):
    try:
        while True:
            row = yield
            if row["systolic"] >= 140:
                target.send(row)
    except GeneratorExit:
        target.close()

alerts = []
pipe = filter_high(alert_sink(alerts))
for v in VITALS:
    pipe.send(v)
pipe.close()
print(alerts)
```

Output:

```text
['ALERT 102 152/95', 'ALERT 104 141/90', 'ALERT 106 165/100', 'sink closed']
```

### GEN-A03 · Iterator protocol

Implement a `PeekableIterator` wrapper with `peek()` (look at the next item without consuming it) and use it to merge
consecutive vitals readings of the same patient (VITALS sorted by patient) into groups.

```python
from amerimed import VITALS
_end = object()

class PeekableIterator:
    def __init__(self, iterable):
        self._it, self._buf = iter(iterable), []

    def __iter__(self):
        return self

    def __next__(self):
        return self._buf.pop() if self._buf else next(self._it)

    def peek(self, default=_end):
        if not self._buf:
            try:
                self._buf.append(next(self._it))
            except StopIteration:
                return default
        return self._buf[-1]

it = PeekableIterator(sorted(VITALS, key=lambda v: v["patient_id"]))
groups = []
for v in it:
    group = [v["systolic"]]
    while (nxt := it.peek()) is not _end and nxt["patient_id"] == v["patient_id"]:
        group.append(next(it)["systolic"])
    groups.append((v["patient_id"], group))
print(groups)
```

Output:

```text
[(101, [128, 135]), (102, [152]), (103, [118]), (104, [141]), (105, [110]), (106, [165]), (107, [122])]
```

### GEN-A04 · Infinite generators

Generate an infinite stream of appointment slots (every 30 minutes, 08:00-16:30, Mon-Fri, skipping weekends) starting Monday
2024-03-04 with `datetime`, and take the first 20 slots that are not in a set of already-booked slots.

```python
from datetime import datetime, timedelta
from itertools import islice

def slots(start):
    day = start
    while True:
        if day.weekday() < 5:
            t = day.replace(hour=8, minute=0)
            while t.hour < 17:
                yield t
                t += timedelta(minutes=30)
        day += timedelta(days=1)

booked = {datetime(2024, 3, 4, 8, 0), datetime(2024, 3, 4, 8, 30)}
free = (s for s in slots(datetime(2024, 3, 4)) if s not in booked)
picked = list(islice(free, 20))
print(picked[0], picked[-1], len(picked))
```

Output:

```text
2024-03-04 09:00:00 2024-03-05 09:30:00 20
```

### GEN-A05 · Generator-based state machine

Write a generator that parses a stream of HL7-like lines (`MSH`, `PID`, `OBX`, ... ) into messages: a new message starts at
`MSH`; yield each complete message as a dict `{"pid": ..., "obx": [...]}`.

```python
lines = ["MSH|^~\\&|LAB", "PID|1||101", "OBX|1|NM|GLU||105", "OBX|2|NM|A1C||6.1",
         "MSH|^~\\&|LAB", "PID|1||102", "OBX|1|NM|GLU||220"]

def messages(stream):
    current = None
    for line in stream:
        seg = line.split("|")
        if seg[0] == "MSH":
            if current:
                yield current
            current = {"pid": None, "obx": []}
        elif seg[0] == "PID":
            current["pid"] = int(seg[3])
        elif seg[0] == "OBX":
            current["obx"].append((seg[3], float(seg[5])))
    if current:
        yield current

for m in messages(lines):
    print(m)
```

Output:

```text
{'pid': 101, 'obx': [('GLU', 105.0), ('A1C', 6.1)]}
{'pid': 102, 'obx': [('GLU', 220.0)]}
```

### GEN-A06 · Merging sorted streams

Merge three already-sorted generators of event times (lab results, vitals, notes) into one sorted stream with `heapq.merge`, and
implement the same merge manually with a heap of `(value, source_index, iterator)`.

```python
import heapq
labs = iter(["08:05", "09:40", "13:10"])
vitals = iter(["08:00", "12:00"])
notes = iter(["08:30", "09:45", "16:00"])
streams = [["08:05", "09:40", "13:10"], ["08:00", "12:00"], ["08:30", "09:45", "16:00"]]
print(list(heapq.merge(labs, vitals, notes)))

def my_merge(*iterables):
    heap = []
    for i, it in enumerate(map(iter, iterables)):
        first = next(it, None)
        if first is not None:
            heap.append((first, i, it))
    heapq.heapify(heap)
    while heap:
        value, i, it = heapq.heappop(heap)
        yield value
        nxt = next(it, None)
        if nxt is not None:
            heapq.heappush(heap, (nxt, i, it))

print(list(my_merge(*streams)) == sorted(sum(streams, [])))
```

Output:

```text
['08:00', '08:05', '08:30', '09:40', '09:45', '12:00', '13:10', '16:00']
True
```

### GEN-A07 · Generator-based recursion

Write a recursive generator `walk(tree, path=())` that yields `(path, beds)` for every node of a nested department tree using
`yield from`, and compute the total beds per top-level department from the stream.

```python
tree = {"Surgery": {"beds": 4, "children": {"Ortho": {"beds": 10, "children": {}},
                                             "General": {"beds": 14, "children": {"Bariatric": {"beds": 6, "children": {}}}}}},
        "Medicine": {"beds": 6, "children": {"Cardio": {"beds": 8, "children": {}}}}}

def walk(nodes, path=()):
    for name, node in nodes.items():
        yield path + (name,), node["beds"]
        yield from walk(node["children"], path + (name,))

totals = {}
for path, beds in walk(tree):
    totals[path[0]] = totals.get(path[0], 0) + beds
print(list(walk(tree))[:3])
print(totals)
```

Output:

```text
[(('Surgery',), 4), (('Surgery', 'Ortho'), 10), (('Surgery', 'General'), 14)]
{'Surgery': 34, 'Medicine': 14}
```

### GEN-A08 · Throttling iterators

Write `dedupe_consecutive(stream)` and `changes_only(stream, key)` generators for a monitor feed that repeats readings; only emit
when the value changes. Apply to a feed of heart rates.

```python
feed = [72, 72, 72, 75, 75, 104, 104, 104, 88, 88, 72]

def dedupe_consecutive(stream):
    sentinel = object()
    last = sentinel
    for x in stream:
        if x != last:
            yield x
            last = x

def changes_only(stream, key):
    last = None
    for x in stream:
        k = key(x)
        if k != last:
            yield x
            last = k

print(list(dedupe_consecutive(feed)))
print(list(changes_only(feed, key=lambda hr: "high" if hr > 100 else "normal")))
```

Output:

```text
[72, 75, 104, 88, 72]
[72, 104, 88]
```

### GEN-A09 · Generator throw

Use `generator.throw()` to inject an error into a running import generator: on `ValueError` it skips the current row and
continues; anything else ends it. Demonstrate both.

```python
from amerimed import PATIENTS

def importer(rows):
    i = 0
    while i < len(rows):
        try:
            yield rows[i]["patient_id"]
        except ValueError as e:
            print(f"  skipping row {i}: {e}")
        i += 1

g = importer(PATIENTS)
print(next(g))
print(g.throw(ValueError("bad dob")))
print(next(g))
try:
    g.throw(RuntimeError("disk full"))
except RuntimeError as e:
    print("generator ended:", e)
```

Output:

```text
101
  skipping row 0: bad dob
102
103
generator ended: disk full
```

### GEN-A10 · Itertools recipes

Implement `chunked`, `pairwise`-style `unique_everseen` and `roundrobin` (from the itertools recipes) as generators and use them to
schedule patients from three wards fairly.

```python
from itertools import cycle, islice

def unique_everseen(iterable):
    seen = set()
    for x in iterable:
        if x not in seen:
            seen.add(x)
            yield x

def roundrobin(*iterables):
    iterators = cycle(iter(it) for it in iterables)
    active = len(iterables)
    while active:
        try:
            for it in iterators:
                yield next(it)
        except StopIteration:
            active -= 1
            iterators = cycle(islice(iterators, active))

def chunked(iterable, n):
    it = iter(iterable)
    while chunk := list(islice(it, n)):
        yield chunk

icu, er, ward = [101, 102], [103, 101, 104, 105], [106]
order = list(unique_everseen(roundrobin(icu, er, ward)))
print(order, list(chunked(order, 2)))
```

Output:

```text
[101, 103, 106, 102, 104, 105] [[101, 103], [106, 102], [104, 105]]
```

### GEN-A11 · Async generators

Write an async generator `poll_lab_results(ids)` that yields results with `await asyncio.sleep(0)` between them, and consume it
with `async for` and an async comprehension inside `asyncio.run`.

```python
import asyncio

async def poll_lab_results(ids):
    for pid in ids:
        await asyncio.sleep(0)
        yield {"pid": pid, "glucose": 90 + pid % 7 * 10}

async def main():
    async for r in poll_lab_results([101, 102]):
        print(r)
    return [r["glucose"] async for r in poll_lab_results([103, 104, 105])]

print(asyncio.run(main()))
```

Output:

```text
{'pid': 101, 'glucose': 120}
{'pid': 102, 'glucose': 130}
[140, 150, 90]
```

### GEN-A12 · Memory profiling

Use `tracemalloc` to compare peak memory of summing 500,000 generated charges with a list comprehension vs a generator
expression. Print which used less (should be the generator).

```python
import tracemalloc

def peak(fn):
    tracemalloc.start()
    fn()
    _, p = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return p

as_list = peak(lambda: sum([i * 0.5 for i in range(500_000)]))
as_gen = peak(lambda: sum(i * 0.5 for i in range(500_000)))
print("generator used less memory:", as_gen < as_list)
```

Output:

```text
generator used less memory: True
```

### GEN-A13 · Resumable iteration

Make a resumable claims processor: an iterator class with a `position` attribute; process 3 claims, "save" the position, create a
new iterator from the saved position and continue. Show no claim is processed twice.

```python
from amerimed import CLAIMS

class ClaimCursor:
    def __init__(self, claims, position=0):
        self.claims, self.position = claims, position

    def __iter__(self):
        return self

    def __next__(self):
        if self.position >= len(self.claims):
            raise StopIteration
        c = self.claims[self.position]
        self.position += 1
        return c["claim_id"]

first = ClaimCursor(CLAIMS)
done = [next(first) for _ in range(3)]
saved = first.position
rest = list(ClaimCursor(CLAIMS, saved))
print(done, saved, rest, len(set(done + rest)) == len(CLAIMS))
```

Output:

```text
['C-5001', 'C-5002', 'C-5003'] 3 ['C-5004', 'C-5005', 'C-5006', 'C-5007', 'C-5008'] True
```

### GEN-A14 · tee and caching iterators

Use `itertools.tee` to compute two statistics (average and max of charges) from ONE generator pass, and explain in a comment the
memory cost when one copy runs far ahead.

```python
from itertools import tee
from amerimed import ENCOUNTERS
charges = (e["charge"] for e in ENCOUNTERS if e["charge"] is not None)
a, b = tee(charges)
values = list(a)
print(round(sum(values) / len(values), 2), max(b))
```

Output:

```text
2165.61 8900.0
```

### GEN-A15 · Generator-based scheduler

Write a tiny cooperative scheduler: each "task" is a generator that yields to give up control (e.g. a nurse doing rounds on
patients). The scheduler runs tasks round-robin until all are finished. Print the interleaved log.

```python
from collections import deque

def rounds(nurse, patients):
    for pid in patients:
        print(f"{nurse} checks {pid}")
        yield

def run(tasks):
    queue = deque(tasks)
    while queue:
        task = queue.popleft()
        try:
            next(task)
            queue.append(task)
        except StopIteration:
            pass

run([rounds("Ana", [101, 102, 103]), rounds("Ben", [104, 105])])
```

Output:

```text
Ana checks 101
Ben checks 104
Ana checks 102
Ben checks 105
Ana checks 103
```

## Expert

### GEN-E01 · Generator functions (streaming a large file)

A claims export is too big to load into memory. Write a generator pipeline that processes it **lazily**:
`read_lines(path)` yields stripped lines; `parse(lines)` yields dicts from `claim_id,payer,billed,paid` lines (skipping
the header and blank lines, and yielding an `("error", line_no, text)` tuple for bad lines instead of crashing);
`only_valid(items, errors)` passes dicts through and appends errors to a list; `running_totals(rows)` yields
`(payer, cumulative_paid_for_that_payer)`. Create the test file with the code below, then prove peak memory stays
small with `tracemalloc` (under 2 MB) while you process it.

```python
payers = [("Medicare", 160.0), ("Aetna", 80.0), ("Cigna", 0.0)]
with open("claims_big.csv", "w") as f:
    f.write("claim_id,payer,billed,paid\n")
    for i in range(100_000):
        if i in (500, 70_000):
            f.write("garbage line\n")
            continue
        payer, paid = payers[i % 3]
        f.write(f"C-{i},{payer},200.0,{paid}\n")
        if i % 10_000 == 0:
            f.write("\n")
```

Acceptance checks:

```python
errors = []
last = {}
for payer, total in running_totals(only_valid(parse(read_lines("claims_big.csv")), errors)):
    last[payer] = total
assert last == {"Medicare": 5333440.0, "Aetna": 2666560.0, "Cigna": 0.0} and len(errors) == 2
assert peak_mb < 2
```

```python
import tracemalloc
from pathlib import Path

payers = [("Medicare", 160.0), ("Aetna", 80.0), ("Cigna", 0.0)]
with open("claims_big.csv", "w") as f:
    f.write("claim_id,payer,billed,paid\n")
    for i in range(100_000):
        if i in (500, 70_000):
            f.write("garbage line\n")
            continue
        payer, paid = payers[i % 3]
        f.write(f"C-{i},{payer},200.0,{paid}\n")
        if i % 10_000 == 0:
            f.write("\n")

def read_lines(path):
    with open(path) as f:
        for line in f:  # the file object is itself a lazy iterator
            yield line.strip()

def parse(lines):
    for n, line in enumerate(lines, 1):
        if n == 1 or not line:
            continue
        parts = line.split(",")
        if len(parts) != 4:
            yield ("error", n, line)
            continue
        cid, payer, billed, paid = parts
        yield {"claim_id": cid, "payer": payer, "billed": float(billed), "paid": float(paid)}

def only_valid(items, errors):
    for item in items:
        if isinstance(item, tuple):
            errors.append(item)
        else:
            yield item

def running_totals(rows):
    totals = {}
    for r in rows:
        totals[r["payer"]] = totals.get(r["payer"], 0.0) + r["paid"]
        yield r["payer"], totals[r["payer"]]

tracemalloc.start()
errors, last = [], {}
for payer, total in running_totals(only_valid(parse(read_lines("claims_big.csv")), errors)):
    last[payer] = total
peak_mb = tracemalloc.get_traced_memory()[1] / 1_000_000
tracemalloc.stop()
print(last, errors, f"peak {peak_mb:.2f} MB for a {Path('claims_big.csv').stat().st_size / 1e6:.1f} MB file")
assert last == {"Medicare": 5333440.0, "Aetna": 2666560.0, "Cigna": 0.0} and len(errors) == 2
assert peak_mb < 2
```

Output:

```text
{'Medicare': 5333440.0, 'Aetna': 2666560.0, 'Cigna': 0.0} [('error', 503, 'garbage line'), ('error', 70009, 'garbage line')] peak 0.16 MB for a 2.7 MB file
```

### GEN-E02 · Iterator classes (__iter__/__next__ with reset and peek)

Write an iterator class `PeekableQueue(iterable)` for a triage queue with `__iter__`/`__next__`, plus `peek(default)`
(look at the next item without consuming it), `push_back(item)` (return an item to the front) and `has_next()`.
It must work on a one-shot source such as a generator. Then use it to merge two **sorted** encounter streams by date
without building lists (`merge_sorted(a, b, key)`).

Acceptance checks:

```python
from amerimed import ENCOUNTERS
q = PeekableQueue(x for x in [3, 1, 2])
assert q.peek() == 3 and next(q) == 3 and q.peek() == 1
q.push_back(9); assert list(q) == [9, 1, 2] and q.peek("empty") == "empty" and not q.has_next()
odd = (e for e in ENCOUNTERS if e["encounter_id"] % 2)
even = (e for e in ENCOUNTERS if not e["encounter_id"] % 2)
merged = list(merge_sorted(odd, even, key=lambda e: e["date"]))
assert [e["encounter_id"] for e in merged] == [e["encounter_id"] for e in ENCOUNTERS]
```

```python
from amerimed import ENCOUNTERS

class PeekableQueue:
    _EMPTY = object()

    def __init__(self, iterable):
        self._it = iter(iterable)
        self._buffer = []  # items peeked or pushed back, next one at the end

    def __iter__(self):
        return self

    def __next__(self):
        if self._buffer:
            return self._buffer.pop()
        return next(self._it)  # StopIteration ends the loop

    def peek(self, default=_EMPTY):
        if not self._buffer:
            try:
                self._buffer.append(next(self._it))
            except StopIteration:
                if default is self._EMPTY:
                    raise
                return default
        return self._buffer[-1]

    def push_back(self, item):
        self._buffer.append(item)

    def has_next(self):
        return self.peek(self._EMPTY_SENTINEL) is not self._EMPTY_SENTINEL

    _EMPTY_SENTINEL = object()

def merge_sorted(a, b, key):
    a, b = PeekableQueue(a), PeekableQueue(b)
    while a.has_next() and b.has_next():
        yield next(a) if key(a.peek()) <= key(b.peek()) else next(b)
    yield from a
    yield from b

q = PeekableQueue(x for x in [3, 1, 2])
assert q.peek() == 3 and next(q) == 3 and q.peek() == 1
q.push_back(9)
assert list(q) == [9, 1, 2] and q.peek("empty") == "empty" and not q.has_next()
odd = (e for e in ENCOUNTERS if e["encounter_id"] % 2)
even = (e for e in ENCOUNTERS if not e["encounter_id"] % 2)
merged = list(merge_sorted(odd, even, key=lambda e: e["date"]))
print([e["encounter_id"] for e in merged])
assert [e["encounter_id"] for e in merged] == [e["encounter_id"] for e in ENCOUNTERS]
```

Output:

```text
[1001, 1002, 1003, 1004, 1005, 1006, 1007, 1008, 1009, 1010]
```

### GEN-E03 · Dynamic generators (send, throw and close)

Write a **coroutine-style** generator `vitals_monitor(limit)` that receives readings with `.send(value)` and yields a
status after each one: `"ok"`, `"alert"` when the value exceeds `limit`, and `"sustained"` when the last 3 readings
all exceeded it. `gen.throw(ValueError)` must reset the window and yield `"reset"`; `gen.close()` must run cleanup
that appends `"closed"` to a log. Prime it with `next()`. Drive it with heart rates.

Acceptance checks:

```python
log = []
mon = vitals_monitor(100, log)
assert next(mon) == "ready"
assert [mon.send(v) for v in (88, 104, 110, 120, 90)] == ["ok", "alert", "alert", "sustained", "ok"]
mon.send(130); mon.send(140)
assert mon.throw(ValueError("sensor swapped")) == "reset"
assert mon.send(150) == "alert"
mon.close()
assert log == ["closed"]
```

```python
from collections import deque

def vitals_monitor(limit, log):
    window = deque(maxlen=3)
    status = "ready"
    try:
        while True:
            try:
                value = yield status
            except ValueError:
                window.clear()
                status = "reset"
                continue
            window.append(value > limit)
            status = "sustained" if len(window) == 3 and all(window) else "alert" if value > limit else "ok"
    finally:  # GeneratorExit from close() lands here
        log.append("closed")

log = []
mon = vitals_monitor(100, log)
assert next(mon) == "ready"
statuses = [mon.send(v) for v in (88, 104, 110, 120, 90)]
print(statuses)
assert statuses == ["ok", "alert", "alert", "sustained", "ok"]
mon.send(130)
mon.send(140)
assert mon.throw(ValueError("sensor swapped")) == "reset"
assert mon.send(150) == "alert"
mon.close()
assert log == ["closed"]
print(log)
```

Output:

```text
['ok', 'alert', 'alert', 'sustained', 'ok']
['closed']
```

### GEN-E04 · Generators in loops (itertools recipes)

Implement these with generators and `itertools` (no lists of the whole input): `batched(iterable, n)` (tuples of n,
last one shorter), `sliding(iterable, n)` (overlapping windows with `collections.deque`), `chunk_by_key(rows, key)`
(consecutive rows with the same key, like `itertools.groupby` but yielding `(key, list)`), and `roundrobin(*iterables)`.
Use them to: send CLAIMS to a payer API in batches of 3; compute 3-visit rolling systolic averages; group consecutive
encounters by month; and interleave each provider's encounter list.

Acceptance checks:

```python
from amerimed import CLAIMS, VITALS, ENCOUNTERS
assert [len(b) for b in batched(CLAIMS, 3)] == [3, 3, 2]
assert [round(sum(w) / 3, 1) for w in sliding((v["systolic"] for v in VITALS), 3)][:2] == [132.7, 135.0]
assert [(m, len(rows)) for m, rows in chunk_by_key(ENCOUNTERS, lambda e: e["date"][:7])] == [("2024-01", 3), ("2024-02", 3), ("2024-03", 4)]
assert list(roundrobin("AB", "1234", "x")) == ["A", "1", "x", "B", "2", "3", "4"]
```

```python
from collections import deque
from itertools import groupby, islice
from amerimed import CLAIMS, VITALS, ENCOUNTERS

def batched(iterable, n):
    it = iter(iterable)
    while batch := tuple(islice(it, n)):
        yield batch

def sliding(iterable, n):
    window = deque(maxlen=n)
    for item in iterable:
        window.append(item)
        if len(window) == n:
            yield tuple(window)

def chunk_by_key(rows, key):
    for k, group in groupby(rows, key=key):
        yield k, list(group)

def roundrobin(*iterables):
    iterators = deque(iter(it) for it in iterables)
    while iterators:
        it = iterators.popleft()
        try:
            yield next(it)
        except StopIteration:
            continue
        iterators.append(it)

assert [len(b) for b in batched(CLAIMS, 3)] == [3, 3, 2]
assert [round(sum(w) / 3, 1) for w in sliding((v["systolic"] for v in VITALS), 3)][:2] == [132.7, 135.0]
assert [(m, len(rows)) for m, rows in chunk_by_key(ENCOUNTERS, lambda e: e["date"][:7])] == [
    ("2024-01", 3), ("2024-02", 3), ("2024-03", 4)]
assert list(roundrobin("AB", "1234", "x")) == ["A", "1", "x", "B", "2", "3", "4"]
by_provider = [[e["encounter_id"] for e in ENCOUNTERS if e["provider_id"] == p] for p in (1, 2, 3, 4)]
print(list(roundrobin(*by_provider)))
```

Output:

```text
[1002, 1001, 1003, 1005, 1004, 1006, 1009, 1007, 1008, 1010]
```

### GEN-E05 · Generator functions (yield from and recursive trees)

Write recursive generators with `yield from`: `walk(tree, path=())` yields `(path_tuple, value)` for every leaf of a
nested dict/list structure (lists index by position); `find(tree, predicate)` yields only matching paths;
and `flatten_codes(hierarchy)` yields ICD-10 codes depth-first from a nested category tree. Use `walk` to find every
`None` in a nested patient document, and show that the generator is lazy (it stops after the first match with `next`).

Acceptance checks:

```python
doc = {"patient": {"id": 104, "email": None, "phones": ["415-555-0104", None]},
       "encounters": [{"id": 1005, "charge": 8900.0, "notes": None}]}
assert list(find(doc, lambda v: v is None)) == [("patient", "email"), ("patient", "phones", 1), ("encounters", 0, "notes")]
assert next(find(doc, lambda v: v is None)) == ("patient", "email")
h = {"Endocrine": {"Diabetes": ["E11.9"]}, "Circulatory": ["I10"], "Injury": {"Arm": {"Wrist": ["S52.501A"]}}}
assert list(flatten_codes(h)) == ["E11.9", "I10", "S52.501A"]
```

```python
visited = []

def walk(tree, path=()):
    if isinstance(tree, dict):
        for k, v in tree.items():
            yield from walk(v, path + (k,))
    elif isinstance(tree, list):
        for i, v in enumerate(tree):
            yield from walk(v, path + (i,))
    else:
        visited.append(path)
        yield path, tree

def find(tree, predicate):
    return (path for path, value in walk(tree) if predicate(value))

def flatten_codes(hierarchy):
    for _, code in walk(hierarchy):
        yield code

doc = {"patient": {"id": 104, "email": None, "phones": ["415-555-0104", None]},
       "encounters": [{"id": 1005, "charge": 8900.0, "notes": None}]}
assert list(find(doc, lambda v: v is None)) == [("patient", "email"), ("patient", "phones", 1),
                                                ("encounters", 0, "notes")]
visited.clear()
assert next(find(doc, lambda v: v is None)) == ("patient", "email")
print("leaves visited before the first match:", visited)
assert len(visited) == 2
h = {"Endocrine": {"Diabetes": ["E11.9"]}, "Circulatory": ["I10"], "Injury": {"Arm": {"Wrist": ["S52.501A"]}}}
assert list(flatten_codes(h)) == ["E11.9", "I10", "S52.501A"]
```

Output:

```text
leaves visited before the first match: [('patient', 'id'), ('patient', 'email')]
```
