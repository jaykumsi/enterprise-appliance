# 24 · Iterators and Generators

[All topics](README.md) · [Practice data](DATA_GUIDE.md) · Study material: [python-libraries/iterators-and-generators](https://github.com/tinitiateprime/python/tree/main/python-libraries/iterators-and-generators)

Subtopics: iterators (iter/next), iterator classes (__iter__/__next__), generator functions (yield), dynamic generators and generators in loops.

Put `amerimed.py` in the same folder as your answer file and start with `from amerimed import *` whenever a question uses PATIENTS, ENCOUNTERS, CLAIMS or the other practice data.

## Beginner

### GEN-B01 · Iterator

Get an iterator over the ward list with `iter()` and call `next()` three times. Catch `StopIteration` on the fourth call.

### GEN-B02 · Iterator

Use `next(it, default)` to read the first Open encounter from an iterator without an exception if none exists.

### GEN-B03 · Generator function

Write a generator `countdown(n)` that yields n down to 1. Loop over `countdown(5)`.

### GEN-B04 · Generator function

Write a generator `patient_names()` that yields each name from PATIENTS. Print the first two with `next()`.

### GEN-B05 · Generator expression

Create a generator expression for the squares of 1-5 and convert it to a list. Show its type before converting.

### GEN-B06 · Generators in a loop

Write a generator `open_encounters()` that yields only Open encounters and use it in a `for` loop.

### GEN-B07 · Generator exhaustion

Show that a generator can only be consumed once: `list()` it twice and print both results.

### GEN-B08 · Iterator

Show that lists, strings, dicts and files are iterable by calling `iter()` on each (create a small file first).

### GEN-B09 · Generator function

Write `even_ids(start, end)` that yields even patient ids in a range.

### GEN-B10 · Iterator class

Write an iterator class `BedNumbers` that yields bed ids `"101A"`, `"101B"`, ... up to a given count using `__iter__` and
`__next__`.

### GEN-B11 · enumerate and zip are iterators

Show that `enumerate` and `zip` return iterators: call `next()` on each.

### GEN-B12 · Generator function

Write `fahrenheit_to_celsius(temps)` as a generator and use it on the VITALS temperatures.

### GEN-B13 · Generators and memory

Compare `sys.getsizeof` of a list of 100,000 ids vs a generator expression producing them.

### GEN-B14 · Generators in a loop

Use a generator with `sum()` to total the paid amounts without building a list.

### GEN-B15 · Infinite generators

Write an infinite generator `ticket_numbers()` (1, 2, 3, ...) and take the first five tickets with a loop and `break`.

## Intermediate

### GEN-I01 · Generator pipelines

Build a generator pipeline over INTAKE_LINES: `read(lines)` -> `parse(rows)` (split on `|`, skip bad lines) -> `clean(records)`
(title-case names). Print the results.

### GEN-I02 · Iterator class

Write an iterable `Schedule` class (NOT an iterator itself) whose `__iter__` returns a new generator each time, so it can be
looped over twice. Compare with an iterator class that can only be used once.

### GEN-I03 · yield from

Use `yield from` to write `all_items()` that yields every encounter id, then every claim id, then every rx id.

### GEN-I04 · Dynamic generators

Write `batches(items, size)` that yields lists of `size` items (last one may be smaller). Batch the encounter ids in 4s.

### GEN-I05 · itertools

Use `itertools.islice` to take encounters 3-6 from a generator, `itertools.count` to number them from 1001, and
`itertools.cycle` to assign nurses Ana/Ben round-robin.

### GEN-I06 · Generator with state

Write a generator `running_total(values)` that yields the cumulative sum after each value. Apply to encounter charges (None = 0).
Compare with `itertools.accumulate`.

### GEN-I07 · Generator send

Write a coroutine-style generator `monitor()` that receives heart rates with `send()` and yields `"ALERT"` when a value is above
100, else `"ok"`. Prime it with `next()` first.

### GEN-I08 · Iterator class

Write a `DateRange(start, end)` iterator class yielding each `date` between two ISO dates (inclusive). Count the days in Q1 2024.

### GEN-I09 · Generator expressions

Use generator expressions with `any`, `all`, `max`, `min` (with default) to answer: any denied claim? all patients have a dob?
max charge? min charge of Inpatient Open encounters (default None)?

### GEN-I10 · Generators reading files

Write a file with 1,000 log lines, then write a generator `error_lines(path)` that yields only lines containing `ERROR` without
reading the whole file into memory. Count them.

### GEN-I11 · Generator return values

A generator can `return` a value, which appears in `StopIteration.value` and is the result of `yield from`. Write `validate(rows)`
that yields bad rows and returns the count of good ones; capture both with a delegating generator.

### GEN-I12 · itertools

Use `itertools.groupby` on encounters sorted by month to yield `(month, count)`, `itertools.chain.from_iterable` to flatten
drug lists, and `itertools.takewhile` to read charges until the first one above 2000.

### GEN-I13 · Lazy evaluation

Show lazy evaluation: write a generator that prints `producing <n>` before each yield, build `map`/`filter` on top, and show
nothing is produced until you iterate.

### GEN-I14 · Generators in a loop

Write `sliding_window(seq, n)` as a generator using `collections.deque(maxlen=n)` and print 3-reading windows of systolic
values with their averages.

### GEN-I15 · Generator close and cleanup

Use `try/finally` inside a generator to print `closing chart stream` when the consumer stops early (`break`) — the generator's
`close()` triggers `GeneratorExit`.

## Advanced

### GEN-A01 · Generator pipelines

Process a large synthetic CSV of 50,000 claims as a stream: write it to disk, then a pipeline of generators (read -> parse with
csv -> filter Denied -> aggregate by payer) that never holds all rows in memory. Print the totals.

### GEN-A02 · Coroutines with send

Build a push-based pipeline of coroutines: `source -> filter_high(target) -> alert_sink()`. The source sends VITALS rows into
the filter coroutine, which forwards systolic >= 140 rows to the sink; the sink collects alerts. Close the chain at the end.

### GEN-A03 · Iterator protocol

Implement a `PeekableIterator` wrapper with `peek()` (look at the next item without consuming it) and use it to merge
consecutive vitals readings of the same patient (VITALS sorted by patient) into groups.

### GEN-A04 · Infinite generators

Generate an infinite stream of appointment slots (every 30 minutes, 08:00-16:30, Mon-Fri, skipping weekends) starting Monday
2024-03-04 with `datetime`, and take the first 20 slots that are not in a set of already-booked slots.

### GEN-A05 · Generator-based state machine

Write a generator that parses a stream of HL7-like lines (`MSH`, `PID`, `OBX`, ... ) into messages: a new message starts at
`MSH`; yield each complete message as a dict `{"pid": ..., "obx": [...]}`.

### GEN-A06 · Merging sorted streams

Merge three already-sorted generators of event times (lab results, vitals, notes) into one sorted stream with `heapq.merge`, and
implement the same merge manually with a heap of `(value, source_index, iterator)`.

### GEN-A07 · Generator-based recursion

Write a recursive generator `walk(tree, path=())` that yields `(path, beds)` for every node of a nested department tree using
`yield from`, and compute the total beds per top-level department from the stream.

### GEN-A08 · Throttling iterators

Write `dedupe_consecutive(stream)` and `changes_only(stream, key)` generators for a monitor feed that repeats readings; only emit
when the value changes. Apply to a feed of heart rates.

### GEN-A09 · Generator throw

Use `generator.throw()` to inject an error into a running import generator: on `ValueError` it skips the current row and
continues; anything else ends it. Demonstrate both.

### GEN-A10 · Itertools recipes

Implement `chunked`, `pairwise`-style `unique_everseen` and `roundrobin` (from the itertools recipes) as generators and use them to
schedule patients from three wards fairly.

### GEN-A11 · Async generators

Write an async generator `poll_lab_results(ids)` that yields results with `await asyncio.sleep(0)` between them, and consume it
with `async for` and an async comprehension inside `asyncio.run`.

### GEN-A12 · Memory profiling

Use `tracemalloc` to compare peak memory of summing 500,000 generated charges with a list comprehension vs a generator
expression. Print which used less (should be the generator).

### GEN-A13 · Resumable iteration

Make a resumable claims processor: an iterator class with a `position` attribute; process 3 claims, "save" the position, create a
new iterator from the saved position and continue. Show no claim is processed twice.

### GEN-A14 · tee and caching iterators

Use `itertools.tee` to compute two statistics (average and max of charges) from ONE generator pass, and explain in a comment the
memory cost when one copy runs far ahead.

### GEN-A15 · Generator-based scheduler

Write a tiny cooperative scheduler: each "task" is a generator that yields to give up control (e.g. a nurse doing rounds on
patients). The scheduler runs tasks round-robin until all are finished. Print the interleaved log.

## Expert

Expert questions are job-ready challenges: each one combines several ideas, has traps in the data and ends with **acceptance checks**. Paste the checks under your answer and run it: if every `assert` passes, your answer is correct.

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
