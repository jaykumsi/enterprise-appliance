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
