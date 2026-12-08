# 09 · Python Tuples

[All topics](README.md) · [Practice data](DATA_GUIDE.md) · Study material: [python-core-language/python-tuples](https://github.com/tinitiateprime/python/tree/main/python-core-language/python-tuples)

Subtopics: creation, accessing elements, nested tuples, packing and unpacking, methods, slicing, update and delete, comprehensions (generator to tuple), membership testing, immutability, tuples in lists and use cases.

Put `amerimed.py` in the same folder as your answer file and start with `from amerimed import *` whenever a question uses PATIENTS, ENCOUNTERS, CLAIMS or the other practice data.

## Beginner

### TUP-B01 · Creation

Create a tuple `bp = (128, 82)`, a single-item tuple `("ICU",)` and an empty tuple. Print each with `type()`. Show that
`("ICU")` without the comma is just a string.

### TUP-B02 · Accessing elements

`visit = (1001, 101, "2024-01-05", "Outpatient")`. Print the encounter id, the date and the last element.

### TUP-B03 · Packing and unpacking

Pack a patient's name, age and state into a tuple, then unpack it into three variables and print them.

### TUP-B04 · Slicing

`hours = (6, 8, 10, 12, 14, 16, 18)`. Print the first three, the last two and the reversed tuple.

### TUP-B05 · Methods

`statuses = ("Closed", "Closed", "Open", "Closed", "Open")`. Use `.count("Open")` and `.index("Open")`.

### TUP-B06 · Membership testing

Check if `"E11.9"` is in the tuple of codes `("I10", "E11.9", "R50.9")` and if `"J45.909"` is not in it.

### TUP-B07 · Immutability

Try to change `bp[0] = 130` for `bp = (128, 82)` and catch the TypeError. Print the message.

### TUP-B08 · Update and delete

"Update" a tuple by creating a new one: replace the systolic in `bp = (128, 82)` with 130 using slicing and concatenation.

### TUP-B09 · Update and delete

Delete a whole tuple variable with `del` and show (with try/except) that it no longer exists.

### TUP-B10 · Nested tuples

`schedule = (("Mon", "09:00"), ("Tue", "11:00"), ("Wed", "14:00"))`. Print Tuesday's time and loop through all pairs.

### TUP-B11 · Creation

Convert the list of drugs from `PRESCRIPTIONS` into a tuple with `tuple()` and print its length.

### TUP-B12 · Accessing elements

Loop through `DIAGNOSES` (a list of tuples) and print `encounter_id -> code`.

### TUP-B13 · Operations

Concatenate `("ICU", "ER")` and `("Ward",)`, repeat `("--",)` 3 times, and print `len`, `min` and `max` of `(72, 88, 104)`.

### TUP-B14 · Packing and unpacking

Write a function `min_max(values)` that returns the minimum and maximum as a tuple; unpack the result for the systolic
values in `VITALS`.

### TUP-B15 · Comprehensions

Tuples have no comprehension syntax. Build a tuple of all patient ids with `tuple(... for ...)` and show that
`(x for x in ...)` alone is a generator.

## Intermediate

### TUP-I01 · Packing and unpacking

Use extended unpacking on `visit = (1002, 102, 1, "2024-01-09", "Inpatient", "Closed", 5400.0)` to get the id, the charge
(last) and everything in between as a list.

### TUP-I02 · Use cases

Use tuples as dictionary keys: build `{(patient_id, date): (systolic, diastolic)}` from VITALS and look up patient 101 on
2024-02-02.

### TUP-I03 · Tuples in lists

Convert ENCOUNTERS into a list of tuples `(encounter_id, patient_id, date, charge)` and sort it by charge descending
(None last).

### TUP-I04 · Comparison

Tuples compare element by element. Sort appointment tuples `(date, time, patient)` and show `("2024-01-05", "09:00") <
("2024-01-05", "10:30")`.

### TUP-I05 · Immutability

A tuple can contain a mutable list. Show that `t = (101, ["Latex"])` lets you append to `t[1]`, and that such a tuple
cannot be hashed (try `hash(t)`).

### TUP-I06 · Packing and unpacking

Swap the first and last nurse in `rota = ["Ana", "Ben", "Cara"]` using tuple unpacking in one line.

### TUP-I07 · Use cases

Return multiple values from a function: `claim_summary(claims)` returns `(count, total_billed, total_paid, rate)`.
Unpack and print the result for CLAIMS.

### TUP-I08 · Use cases

Use `zip` to build a tuple of `(drug, dose_mg)` pairs, then "unzip" it back into two tuples with `zip(*pairs)`.

### TUP-I09 · Named tuples

Create a `namedtuple` `Vital(patient_id, date, systolic, diastolic)` and build a list of them from VITALS. Access fields by
name and print the readings with systolic >= 140.

### TUP-I10 · Membership testing

For each encounter, check whether it has a diabetes code (`"E11.9"`) using `(eid, "E11.9") in DIAGNOSES`.

### TUP-I11 · Nested tuples

Build a nested tuple of `(provider_name, ((encounter_id, date), ...))` for every provider and print it.

### TUP-I12 · Use cases

Use `enumerate` (which yields tuples) to find the positions of Denied claims, and `divmod` (returns a tuple) to show a
stay of 130 hours as days and hours.

### TUP-I13 · Slicing

Given `week = ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")`, slice out weekdays and weekend, and rotate the tuple so it
starts on Sunday.

### TUP-I14 · Tuples in lists

Count diagnoses per code from `DIAGNOSES` and return a list of `(code, count)` tuples sorted by count desc, then code.

### TUP-I15 · Immutability

Show that a function cannot change a tuple argument but can change a list argument: write `add_flag(x)` that does
`x += ("VIP",)` / `x += ["VIP"]` and compare the caller's objects after the call.

## Advanced

### TUP-A01 · Named tuples

Define `class Claim(typing.NamedTuple)` with fields and types, a default `status="Pending"`, and a method/property
`balance` (billed - paid). Build Claims from CLAIMS, use `._replace` to mark C-5005 as Paid with paid=8900, and `._asdict()`.

### TUP-A02 · Use cases

Compare memory and speed of tuples vs lists: `sys.getsizeof` for 1,000 ids, and `timeit` for creating `(1, 2, 3, 4, 5)` vs
`[1, 2, 3, 4, 5]` (1,000,000 runs). Explain the constant-folding result in a comment.

### TUP-A03 · Use cases

Use tuples as composite keys for memoisation: write a cached function `copay(insurance, encounter_type, charge)` with
`functools.lru_cache`, call it for all encounters and print the cache statistics.

### TUP-A04 · Packing and unpacking

Write `parse(record)` using nested unpacking and `match` to handle three record shapes: `(pid, name)`,
`(pid, name, (sys, dia))` and `(pid, name, (sys, dia), [meds...])`. Return a dict for each shape; reject others.

### TUP-A05 · Immutability

Build an immutable, hashable "snapshot" of a patient record (a dict containing a list of allergies) by recursively
converting dicts to tuples of sorted items and lists to tuples. Use it to detect whether two records are identical with a set.

### TUP-A06 · Tuples in lists

Use `heapq` with tuples `(priority, arrival_seq, patient)` to run a triage queue. Show why the arrival sequence number is
needed when two patients have the same priority and the third element is not comparable (use dicts as patients).

### TUP-A07 · Use cases

Represent date ranges of admissions as tuples `(start, end)` and merge overlapping ranges for the same patient:
`[("2024-01-01","2024-01-05"),("2024-01-04","2024-01-10"),("2024-02-01","2024-02-03")]`.

### TUP-A08 · Comprehensions

Build a tuple-based "relational" join: from ENCOUNTERS and CLAIMS create tuples `(encounter_id, type, billed, paid)` for
encounters that have claims (inner join) and `(encounter_id, type, None, None)` for those without (left join). Use
generator expressions and `tuple()`.

### TUP-A09 · Named tuples

Show why namedtuples are memory-light: compare `sys.getsizeof` of a namedtuple instance, a dict and a class instance
(with `__dict__`) and a class with `__slots__` holding the same 4 vital fields.

### TUP-A10 · Use cases

Implement a sparse matrix of patient × drug (1 if prescribed) as a dict keyed by `(row, col)` tuples. Write
`get(r, c)` that defaults to 0 and print the dense matrix.

### TUP-A11 · Packing and unpacking

Write a function `call_with(fn, args_tuple, kwargs_dict)` that unpacks both into the call, and use it to call
`schedule(patient, provider, *, day="Mon", time="09:00")` with several argument tuples.

### TUP-A12 · Immutability

Explain tuple identity and interning: show `t1 = (1, 2)`, `t2 = (1, 2)` may be the same object in a module, but
`tuple([1, 2])` creates a new one each time. Print `==` and `is` comparisons and explain why `is` must not be used for
value equality.

### TUP-A13 · Tuples in lists

Write `top_n_per_group(rows, group, value, n)` that returns `{group: [(value, id), ...]}` with the n highest values per
group using `heapq.nlargest` on tuples. Get the top 2 charges per encounter type.

### TUP-A14 · Slicing

Write `sliding_pairs(seq)` and `windows(seq, n)` that return tuples of consecutive items using slicing and `zip`
(e.g. `zip(seq, seq[1:])`). Use them on the systolic readings of patient 101 and all VITALS to print the change between
consecutive readings and 3-reading windows. Compare with `itertools.pairwise`.

### TUP-A15 · Use cases

Make an enum of encounter types whose values are tuples `(code, follow_up_days)` and use it to annotate each encounter.
Use `Enum` members' `.value` unpacking.

## Expert

Expert questions are job-ready challenges: each one combines several ideas, has traps in the data and ends with **acceptance checks**. Paste the checks under your answer and run it: if every `assert` passes, your answer is correct.

### TUP-E01 · Immutability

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
```

### TUP-E02 · Packing and unpacking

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
```

### TUP-E03 · Tuples in lists and use cases (named records)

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
```

### TUP-E04 · Comparison and sorting of tuples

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
```

### TUP-E05 · Nested tuples and slicing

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
```
