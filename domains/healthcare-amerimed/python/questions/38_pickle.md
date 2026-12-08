# 38 · pickle (Object Serialization)

[All topics](README.md) · [Practice data](DATA_GUIDE.md) · Study material: [python-libraries/pickle](https://github.com/tinitiateprime/python/tree/main/python-libraries/pickle)

Subtopics: pickling and unpickling objects (dump/load, dumps/loads), protocols, custom classes, `__getstate__`/`__setstate__`, copying, and the security rule: never unpickle data you don't trust.

Note: classes must be importable at module level to be pickled. Instructor answers create small modules for their classes for this reason; in your own scripts, define classes at the top level of the file.

Put `amerimed.py` in the same folder as your answer file and start with `from amerimed import *` whenever a question uses PATIENTS, ENCOUNTERS, CLAIMS or the other practice data.

## Beginner

### PKL-B01 · dump and load

Pickle PATIENTS to `patients.pkl` with `pickle.dump` (binary mode `"wb"`) and load it back with `pickle.load`. Check equality.

### PKL-B02 · dumps and loads

Pickle CLAIMS to bytes with `pickle.dumps`, print the type and length of the bytes, and restore them with `pickle.loads`.

### PKL-B03 · Types preserved

Pickle a dict containing a tuple, a set, a `date`, a `Decimal` and None, and show all types come back unchanged (unlike JSON).

### PKL-B04 · Text vs binary mode

Show that opening the file in text mode (`"w"`) for `pickle.dump` raises a TypeError.

### PKL-B05 · Multiple objects

Dump three objects (PATIENTS, ENCOUNTERS, CLAIMS) one after another into the same file and load them back in the same order.

### PKL-B06 · Reading until EOF

Load an unknown number of pickled objects from a file until `EOFError`.

### PKL-B07 · Protocols

Print `pickle.HIGHEST_PROTOCOL` and `pickle.DEFAULT_PROTOCOL`, then compare the byte size of ENCOUNTERS pickled with protocol 0 and the highest.

### PKL-B08 · Custom class

Pickle an instance of a simple `Patient` class (defined in a module) and unpickle it; print its attributes.

### PKL-B09 · Unpicklable objects

Try to pickle a lambda and an open file object and catch the errors (lambdas and file handles can't be pickled).

### PKL-B10 · Shared references

Pickle a list containing the same dict twice and show that after unpickling both entries are still the SAME object (pickle preserves sharing).

### PKL-B11 · Deep copy via pickle

Use `pickle.loads(pickle.dumps(obj))` as a deep copy of a nested chart dict, modify the copy and show the original is untouched.

### PKL-B12 · Pickling with context managers

Write helper functions `save(obj, path)` and `load(path)` that use `with` blocks and highest protocol. Use them for PRESCRIPTIONS.

### PKL-B13 · File size

Compare the size of CLAIMS saved as pickle and as JSON.

### PKL-B14 · Security warning

In a comment, explain why `pickle.load` on a file from an unknown source is dangerous, and print the safe alternative you'd use for data exchange.

### PKL-B15 · Pickling builtin containers

Pickle a `collections.Counter` of encounter types and a `defaultdict(list)` of encounters per patient; load them back and use them.

## Intermediate

### PKL-I01 · __getstate__ / __setstate__

A `ChartSession` object holds an open file handle (not picklable). Implement `__getstate__` to drop the handle and `__setstate__` to reopen it
after unpickling.

### PKL-I02 · Dataclasses

Pickle a list of dataclass `Encounter` objects built from ENCOUNTERS and verify equality after loading.

### PKL-I03 · Caching results

Cache an expensive computation (provider statistics) to `stats.pkl`: compute and save on the first call, load from disk on later calls. Count how
many times the computation ran.

### PKL-I04 · Class changes

Show what happens when a class changes after pickling: pickle a `Patient` with fields (pid, name), then "upgrade" the module to a version whose
`__init__` sets a new attribute `mrn`. The unpickled object lacks `mrn` because `__init__` is not called. Fix with a `__setstate__` default.

### PKL-I05 · Pickling functions

Show that module-level functions are pickled BY REFERENCE (name only): pickle a reference to a function from a module, then load it and call it.
Explain why a lambda fails.

### PKL-I06 · Compression

Compress a pickle of 10,000 encounter records with `gzip` and compare sizes; load it back from the compressed file.

### PKL-I07 · shelve

Use the `shelve` module (a persistent dict backed by pickle) to store patients by id string, close it, reopen it and read one patient.

### PKL-I08 · Recursive structures

Pickle a self-referencing structure (a patient whose `family` list contains a relative that points back to the patient) and show the cycle is
preserved.

### PKL-I09 · pickletools

Use `pickletools.dis` to look inside a small pickle (a dict of one patient) and count the opcodes.

### PKL-I10 · Integrity check

Protect pickles you write yourself against tampering: store an HMAC-SHA256 signature next to the data and verify it before loading.
Show a tampered file is rejected.

### PKL-I11 · copyreg

Register a custom reducer with `copyreg.pickle` for a third-party-like class you can't modify, so it pickles as `(cls, (args...))`.

### PKL-I12 · Performance

Compare serialisation speed of pickle vs json for 50,000 small dicts (dump + load). Print which was faster (pickle usually is).

### PKL-I13 · Incremental appends

Build an append-only event store: each call appends one pickled event to `events.pkl`; a reader function yields events lazily. Append 5 events
in two batches and read them all.

### PKL-I14 · Pickling with slots

Pickle an object of a class with `__slots__` (no `__dict__`) and confirm it works with protocol 2+.

### PKL-I15 · Excluding sensitive data

Make a `PatientRecord` class exclude its `ssn` attribute from pickles (via `__getstate__`) so cached copies never contain it.

## Advanced

### PKL-A01 · Why unpickling is unsafe

Demonstrate (harmlessly) why untrusted pickles are dangerous: create a class whose `__reduce__` makes `pickle.loads` call `print` with a
message, showing that code runs during loading. Then show a restricted `Unpickler` that only allows a whitelist of safe classes.

### PKL-A02 · __reduce__

Implement `__reduce__` for an immutable `Money` class (cents + currency) so unpickling calls the constructor with validated arguments.

### PKL-A03 · Out-of-band buffers

Use pickle protocol 5 out-of-band buffers (`buffer_callback` / `buffers=`) to serialise a large `bytearray` (e.g. a 5 MB scan) without copying it
into the pickle stream. Compare the pickle size with and without OOB.

### PKL-A04 · Versioned pickles

Store a schema version inside your pickled payload (`{"version": 2, "data": ...}`) and write a loader that upgrades v1 payloads (list of tuples)
to v2 (list of dicts) automatically.

### PKL-A05 · Multiprocessing and pickle

Show that `multiprocessing`/`concurrent.futures` pickle function arguments: a top-level function works with a process pool, while sending a
lambda fails with a pickling error. (Use `ProcessPoolExecutor` with 2 workers.)

### PKL-A06 · Memoization to disk

Write a decorator `@disk_cache(path)` that pickles a dict of `args -> result` to disk so results survive restarts; demonstrate with two
"restarts" (re-decorating the function) and count real computations.

### PKL-A07 · Large object stores

Implement a simple key-value store where each value is pickled into a separate file under `store/` (file name = sha1 of key) with
`put/get/delete/keys`, and an index file for keys. Store and retrieve patient charts.

### PKL-A08 · Pickle vs alternatives

For a nested structure with dates and sets, compare pickle, JSON (with custom encoder/decoder) and `marshal` (built-in types only) in terms of:
which can represent it, output size and round-trip equality.

### PKL-A09 · Snapshot and restore

Snapshot the state of an in-memory `Hospital` object (wards, admitted patients, counters) to a pickle before a risky batch operation; if the
batch fails, restore the snapshot. Show the state before, after failure and after restore.

### PKL-A10 · Deterministic output

Show that pickling a dict with the same content but different insertion order produces different bytes (pickle is not canonical), and that sets
may also differ; explain why you must not hash pickles for change detection (use canonical JSON instead).

### PKL-A11 · Streaming large lists

Pickle 200,000 records as a stream of chunked pickles (1,000 records per `dump`) instead of one huge list, then process them chunk by chunk while
tracking peak memory with `tracemalloc` compared with loading the single big pickle.

### PKL-A12 · Pickling across versions

Write a migration-friendly class: store a `_version` in `__getstate__`, and in `__setstate__` upgrade old states (v1 had `fullname`, v2 has
`first`/`last`). Simulate an old pickle by building its state dict manually.

### PKL-A13 · Hybrid storage

Store metadata as JSON (readable, safe) and a large binary payload (a NumPy-free list of 100,000 floats packed with `array`) as pickle in one zip
file. Load both back and verify.

### PKL-A14 · Persistent IDs

Pickle objects that refer to database rows WITHOUT embedding them: use `Pickler.persistent_id` to store `("patient", 101)` references for patient
dicts and `Unpickler.persistent_load` to look them up again from PATIENTS when loading a care-plan object.

### PKL-A15 · Auditing a pickle

Before loading a pickle from a semi-trusted internal source, list every global it references (module.name) using `pickletools.genops` without
executing it, and refuse to load if anything outside an allowlist appears.

## Expert

Expert questions are job-ready challenges: each one combines several ideas, has traps in the data and ends with **acceptance checks**. Paste the checks under your answer and run it: if every `assert` passes, your answer is correct.

### PKL-E01 · Security (why unpickling untrusted data runs code)

Demonstrate **safely** why `pickle.loads` on untrusted bytes is dangerous: build a payload whose `__reduce__` makes
unpickling call a harmless **global** function (`print`, not a shell command), and show it runs during `loads`.
(A bound method such as `my_list.append` would not work: pickle would copy the list itself.) Then write a `RestrictedUnpickler` (override `find_class`) that only allows an allow-list of
`(module, name)` pairs (builtins `dict`, `list`, `set`, `datetime.date`) and raises `pickle.UnpicklingError` for
anything else. Finally sign pickles with HMAC so tampered bytes are rejected **before** unpickling.

Acceptance checks:

```python
import datetime as dt, pickle
import contextlib, io
evil = pickle.dumps(Evil())
out = io.StringIO()
with contextlib.redirect_stdout(out):
    pickle.loads(evil)
assert out.getvalue() == "code ran during loads!\n"
good = {"patient_id": 101, "dob": dt.date(1984, 3, 12), "codes": {"I10"}}
assert safe_loads(pickle.dumps(good)) == good
try:
    safe_loads(evil); raise AssertionError
except pickle.UnpicklingError:
    pass
blob = signed_dumps(good, b"k")
assert signed_loads(blob, b"k") == good
try:
    signed_loads(blob[:-1] + bytes([blob[-1] ^ 1]), b"k"); raise AssertionError
except ValueError:
    pass
```

### PKL-E02 · __getstate__/__setstate__ (versioned objects)

A `PatientCache` object is pickled to disk between runs. It holds an open file handle and a `threading.Lock` (neither
can be pickled) and its class changes over time. Write `__getstate__` that drops the unpicklable parts and stores a
`_version`, and `__setstate__` that recreates them and **migrates** old states: version 1 stored `names` as a list of
`(id, name)` tuples; version 2 stores a dict and adds `hits`. Load a hand-made version-1 state and a current one. Put the class in its own module `patient_cache.py`: pickle
stores classes by module and name, so a class defined inside a function cannot be pickled.

Acceptance checks:

```python
import pickle
from patient_cache import PatientCache
c = PatientCache("cache.log"); c.add(101, "Maria Lopez"); c.get(101)
c2 = pickle.loads(pickle.dumps(c))
assert c2.names == {101: "Maria Lopez"} and c2.hits == 1 and c2.lock is not c.lock and not c2.log.closed
old = PatientCache.__new__(PatientCache)
old.__setstate__({"_version": 1, "names": [(102, "James Carter")], "path": "cache.log"})
assert old.names == {102: "James Carter"} and old.hits == 0
```

### PKL-E03 · Protocols (size, speed and out-of-band buffers)

Compare pickle protocols 0 to `pickle.HIGHEST_PROTOCOL` on a realistic object (ENCOUNTERS repeated 2,000 times):
bytes produced and round-trip time. Then show protocol 5's **out-of-band buffers**: pickling a large `bytearray`
(an imaging blob) with `buffer_callback` produces a tiny pickle plus a `PickleBuffer` that is not copied. Return the
sizes and assert that higher protocols are smaller than protocol 0 and that the out-of-band pickle is under 200 bytes.

Acceptance checks:

```python
import pickle
from amerimed import ENCOUNTERS
sizes = protocol_sizes(ENCOUNTERS * 2000)
assert sizes[pickle.HIGHEST_PROTOCOL] < sizes[0] and len(sizes) == pickle.HIGHEST_PROTOCOL + 1
small, buffers = out_of_band(bytearray(5_000_000))
assert len(small) < 200 and buffers[0].raw().nbytes == 5_000_000
```

### PKL-E04 · Custom classes (pickling by reference and copyreg)

Pickle stores **classes by reference** (module + name), so pickling a class defined inside a function fails, and a
renamed class breaks old pickles. Show both problems. Fix the first by registering a reducer with `copyreg.pickle` for
a class you cannot change (a `Reading` from a "third-party" module defined with `__slots__` and no `__reduce__`), and the
second by mapping the old name to the new class in a custom `Unpickler.find_class`. Simulate the third-party module
with `types.ModuleType("vendor_monitor")` registered in `sys.modules`, and simulate a pickle written before the
rename with protocol 0 (where class names are plain text lines):

```python
OLD_PICKLE = pickle.dumps(Reading(102, "bp", 152), protocol=0).replace(b"\nReading\n", b"\nOldReading\n")
```

Acceptance checks:

```python
r = pickle.loads(pickle.dumps(Reading(101, "hr", 104)))
assert (r.pid, r.kind, r.value) == (101, "hr", 104)
assert renamed_load(OLD_PICKLE) == {"pid": 102, "kind": "bp", "value": 152}
```

### PKL-E05 · Copying (shallow vs deep, and __deepcopy__ with memo)

A `CarePlan` holds a patient dict, a list of `Task` objects, and a reference to a **shared** `Formulary` object that
must never be copied (it is a big read-only lookup). Implement `__deepcopy__(self, memo)` so `copy.deepcopy(plan)`
copies the tasks and patient but keeps the same formulary, and so that two references to the same task inside the plan
remain **one** object in the copy (use `memo`). Show what `copy.copy` shares.

Acceptance checks:

```python
import copy
plan = make_plan()
shallow, deep = copy.copy(plan), copy.deepcopy(plan)
assert shallow.tasks is plan.tasks and deep.tasks is not plan.tasks
assert deep.formulary is plan.formulary
assert deep.tasks[0] is deep.urgent and deep.tasks[0] is not plan.tasks[0]
deep.tasks[0].done = True; deep.patient["name"] = "X"
assert plan.tasks[0].done is False and plan.patient["name"] == "Maria Lopez"
```
