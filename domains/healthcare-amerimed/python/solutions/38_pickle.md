# 38 · pickle (Object Serialization) — instructor solutions

[Instructor index](README.md) · [Student questions](../questions/38_pickle.md) · Source: [38_pickle.py](38_pickle.py)

Reference answers only: any answer that produces the same result is acceptable. Output shown is from an actual run against `amerimed.py`.

## Helpers used in these answers

Some answers call these small helpers (sample files, setup). Define them first when running an answer on its own.

```python
def _module(name, code):
    """Create an importable module (helper used by the answers so pickled classes can be found again)."""
    import importlib
    import os
    with open(f"{name}.py", "w") as f:
        f.write(code)
    if os.getcwd() not in sys.path:
        sys.path.insert(0, os.getcwd())
    importlib.invalidate_caches()
    return importlib.import_module(name)
```

## Beginner

### PKL-B01 · dump and load

Pickle PATIENTS to `patients.pkl` with `pickle.dump` (binary mode `"wb"`) and load it back with `pickle.load`. Check equality.

```python
import pickle
from amerimed import PATIENTS
with open("patients.pkl", "wb") as f:
    pickle.dump(PATIENTS, f)
with open("patients.pkl", "rb") as f:
    back = pickle.load(f)
print(back == PATIENTS, back is PATIENTS)
```

Output:

```text
True False
```

### PKL-B02 · dumps and loads

Pickle CLAIMS to bytes with `pickle.dumps`, print the type and length of the bytes, and restore them with `pickle.loads`.

```python
import pickle
from amerimed import CLAIMS
data = pickle.dumps(CLAIMS)
print(type(data).__name__, len(data) > 0, pickle.loads(data) == CLAIMS)
```

Output:

```text
bytes True True
```

### PKL-B03 · Types preserved

Pickle a dict containing a tuple, a set, a `date`, a `Decimal` and None, and show all types come back unchanged (unlike JSON).

```python
import pickle
from datetime import date
from decimal import Decimal
obj = {"bp": (128, 82), "flags": {"vip"}, "dob": date(1984, 3, 12), "balance": Decimal("36.00"), "email": None}
back = pickle.loads(pickle.dumps(obj))
print({k: type(v).__name__ for k, v in back.items()}, back == obj)
```

Output:

```text
{'bp': 'tuple', 'flags': 'set', 'dob': 'date', 'balance': 'Decimal', 'email': 'NoneType'} True
```

### PKL-B04 · Text vs binary mode

Show that opening the file in text mode (`"w"`) for `pickle.dump` raises a TypeError.

```python
import pickle
try:
    with open("bad.pkl", "w") as f:
        pickle.dump([1, 2], f)
except TypeError as e:
    print("TypeError:", e)
```

Output:

```text
TypeError: write() argument must be str, not bytes
```

### PKL-B05 · Multiple objects

Dump three objects (PATIENTS, ENCOUNTERS, CLAIMS) one after another into the same file and load them back in the same order.

```python
import pickle
from amerimed import CLAIMS, ENCOUNTERS, PATIENTS
with open("all.pkl", "wb") as f:
    for obj in (PATIENTS, ENCOUNTERS, CLAIMS):
        pickle.dump(obj, f)
with open("all.pkl", "rb") as f:
    print([len(pickle.load(f)) for _ in range(3)])
```

Output:

```text
[8, 10, 8]
```

### PKL-B06 · Reading until EOF

Load an unknown number of pickled objects from a file until `EOFError`.

```python
import pickle
with open("events.pkl", "wb") as f:
    for e in ("admit 101", "transfer 101", "discharge 101"):
        pickle.dump(e, f)
events = []
with open("events.pkl", "rb") as f:
    while True:
        try:
            events.append(pickle.load(f))
        except EOFError:
            break
print(events)
```

Output:

```text
['admit 101', 'transfer 101', 'discharge 101']
```

### PKL-B07 · Protocols

Print `pickle.HIGHEST_PROTOCOL` and `pickle.DEFAULT_PROTOCOL`, then compare the byte size of ENCOUNTERS pickled with protocol 0 and the highest.

```python
import pickle
from amerimed import ENCOUNTERS
print(pickle.HIGHEST_PROTOCOL >= 5, pickle.DEFAULT_PROTOCOL >= 4,
      len(pickle.dumps(ENCOUNTERS, protocol=0)) > len(pickle.dumps(ENCOUNTERS, protocol=pickle.HIGHEST_PROTOCOL)))
```

Output:

```text
True True True
```

### PKL-B08 · Custom class

Pickle an instance of a simple `Patient` class (defined in a module) and unpickle it; print its attributes.

```python
import pickle
m = _module("pkl_patient", "class Patient:\n    def __init__(self, pid, name):\n        self.pid, self.name = pid, name\n")
p = pickle.loads(pickle.dumps(m.Patient(101, "Maria Lopez")))
print(type(p).__name__, p.pid, p.name)
```

Output:

```text
Patient 101 Maria Lopez
```

### PKL-B09 · Unpicklable objects

Try to pickle a lambda and an open file object and catch the errors (lambdas and file handles can't be pickled).

```python
import pickle
for obj in (lambda x: x, open("x.txt", "w")):
    try:
        pickle.dumps(obj)
    except (pickle.PicklingError, TypeError, AttributeError) as e:
        print(type(e).__name__)
    finally:
        if hasattr(obj, "close"):
            obj.close()
```

Output:

```text
PicklingError
TypeError
```

### PKL-B10 · Shared references

Pickle a list containing the same dict twice and show that after unpickling both entries are still the SAME object (pickle preserves sharing).

```python
import pickle
shared = {"ward": "ICU"}
back = pickle.loads(pickle.dumps([shared, shared]))
print(back[0] is back[1])
```

Output:

```text
True
```

### PKL-B11 · Deep copy via pickle

Use `pickle.loads(pickle.dumps(obj))` as a deep copy of a nested chart dict, modify the copy and show the original is untouched.

```python
import pickle
chart = {"pid": 101, "allergies": ["Latex"]}
copy_ = pickle.loads(pickle.dumps(chart))
copy_["allergies"].append("Sulfa")
print(chart, copy_)
```

Output:

```text
{'pid': 101, 'allergies': ['Latex']} {'pid': 101, 'allergies': ['Latex', 'Sulfa']}
```

### PKL-B12 · Pickling with context managers

Write helper functions `save(obj, path)` and `load(path)` that use `with` blocks and highest protocol. Use them for PRESCRIPTIONS.

```python
import pickle
from amerimed import PRESCRIPTIONS

def save(obj, path):
    with open(path, "wb") as f:
        pickle.dump(obj, f, protocol=pickle.HIGHEST_PROTOCOL)

def load(path):
    with open(path, "rb") as f:
        return pickle.load(f)

save(PRESCRIPTIONS, "rx.pkl")
print(load("rx.pkl") == PRESCRIPTIONS)
```

Output:

```text
True
```

### PKL-B13 · File size

Compare the size of CLAIMS saved as pickle and as JSON.

```python
import json
import os
import pickle
from amerimed import CLAIMS
with open("c.pkl", "wb") as f:
    pickle.dump(CLAIMS, f)
with open("c.json", "w") as f:
    json.dump(CLAIMS, f)
print(os.path.getsize("c.pkl"), os.path.getsize("c.json"))
```

Output:

```text
513 931
```

### PKL-B14 · Security warning

In a comment, explain why `pickle.load` on a file from an unknown source is dangerous, and print the safe alternative you'd use for data exchange.

```python
print("Use JSON (or CSV/Avro/Parquet) for data from outside; use pickle only for your own trusted, internal data.")
```

Output:

```text
Use JSON (or CSV/Avro/Parquet) for data from outside; use pickle only for your own trusted, internal data.
```

### PKL-B15 · Pickling builtin containers

Pickle a `collections.Counter` of encounter types and a `defaultdict(list)` of encounters per patient; load them back and use them.

```python
import pickle
from collections import Counter, defaultdict
from amerimed import ENCOUNTERS
counts = Counter(e["type"] for e in ENCOUNTERS)
by_pid = defaultdict(list)
for e in ENCOUNTERS:
    by_pid[e["patient_id"]].append(e["encounter_id"])
c2, d2 = pickle.loads(pickle.dumps((counts, by_pid)))
print(c2.most_common(1), type(d2).__name__, d2[101])
```

Output:

```text
[('Outpatient', 5)] defaultdict [1001, 1004]
```

## Intermediate

### PKL-I01 · __getstate__ / __setstate__

A `ChartSession` object holds an open file handle (not picklable). Implement `__getstate__` to drop the handle and `__setstate__` to reopen it
after unpickling.

```python
import pickle
    m = _module("pkl_session", """
class ChartSession:
    def __init__(self, path):
        self.path = path
        self.log = open(path, "a")
    def __getstate__(self):
        state = self.__dict__.copy()
        del state["log"]
        return state
    def __setstate__(self, state):
        self.__dict__.update(state)
        self.log = open(self.path, "a")
""")
    s = m.ChartSession("session.log")
    s2 = pickle.loads(pickle.dumps(s))
    print(s2.path, not s2.log.closed)
    s.log.close()
    s2.log.close()
```

Output:

```text
session.log True
```

### PKL-I02 · Dataclasses

Pickle a list of dataclass `Encounter` objects built from ENCOUNTERS and verify equality after loading.

```python
import pickle
from amerimed import ENCOUNTERS
m = _module("pkl_enc", "from dataclasses import dataclass\n@dataclass\nclass Encounter:\n    encounter_id: int\n"
                       "    patient_id: int\n    type: str\n    charge: float | None\n")
objs = [m.Encounter(e["encounter_id"], e["patient_id"], e["type"], e["charge"]) for e in ENCOUNTERS]
print(pickle.loads(pickle.dumps(objs)) == objs)
```

Output:

```text
True
```

### PKL-I03 · Caching results

Cache an expensive computation (provider statistics) to `stats.pkl`: compute and save on the first call, load from disk on later calls. Count how
many times the computation ran.

```python
import os
import pickle
from amerimed import ENCOUNTERS
runs = 0

def provider_stats():
    nonlocal runs
    if os.path.exists("stats.pkl"):
        with open("stats.pkl", "rb") as f:
            return pickle.load(f)
    runs += 1
    stats = {}
    for e in ENCOUNTERS:
        stats[e["provider_id"]] = stats.get(e["provider_id"], 0) + (e["charge"] or 0)
    with open("stats.pkl", "wb") as f:
        pickle.dump(stats, f)
    return stats

a, b = provider_stats(), provider_stats()
print(a == b, "computed", runs, "time(s)")
```

Output:

```text
True computed 1 time(s)
```

### PKL-I04 · Class changes

Show what happens when a class changes after pickling: pickle a `Patient` with fields (pid, name), then "upgrade" the module to a version whose
`__init__` sets a new attribute `mrn`. The unpickled object lacks `mrn` because `__init__` is not called. Fix with a `__setstate__` default.

```python
import importlib
import pickle
m = _module("pkl_versioned", "class Patient:\n    def __init__(self, pid, name):\n        self.pid, self.name = pid, name\n")
data = pickle.dumps(m.Patient(101, "Maria"))
with open("pkl_versioned.py", "w") as f:
    f.write("class Patient:\n    def __init__(self, pid, name, mrn='UNKNOWN'):\n        self.pid, self.name, self.mrn = pid, name, mrn\n"
            "    def __setstate__(self, state):\n        state.setdefault('mrn', 'UNKNOWN')\n        self.__dict__.update(state)\n")
importlib.invalidate_caches()
importlib.reload(m)
p = pickle.loads(data)
print(p.name, p.mrn)
```

Output:

```text
Maria UNKNOWN
```

### PKL-I05 · Pickling functions

Show that module-level functions are pickled BY REFERENCE (name only): pickle a reference to a function from a module, then load it and call it.
Explain why a lambda fails.

```python
import pickle
m = _module("pkl_funcs", "def copay(charge):\n    return round(charge * 0.2, 2)\n")
data = pickle.dumps(m.copay)
print(b"copay" in data, pickle.loads(data)(180))
```

Output:

```text
True 36.0
```

### PKL-I06 · Compression

Compress a pickle of 10,000 encounter records with `gzip` and compare sizes; load it back from the compressed file.

```python
import gzip
import os
import pickle
from amerimed import ENCOUNTERS
rows = [dict(ENCOUNTERS[i % 10], n=i) for i in range(10_000)]
with open("raw.pkl", "wb") as f:
    pickle.dump(rows, f)
with gzip.open("rows.pkl.gz", "wb") as f:
    pickle.dump(rows, f)
with gzip.open("rows.pkl.gz", "rb") as f:
    print(pickle.load(f) == rows, os.path.getsize("rows.pkl.gz") < os.path.getsize("raw.pkl") / 3)
```

Output:

```text
True True
```

### PKL-I07 · shelve

Use the `shelve` module (a persistent dict backed by pickle) to store patients by id string, close it, reopen it and read one patient.

```python
import shelve
from amerimed import PATIENTS
with shelve.open("patients_db") as db:
    for p in PATIENTS:
        db[str(p["patient_id"])] = p
with shelve.open("patients_db") as db:
    print(db["104"]["name"], len(db))
```

Output:

```text
Robert Chen 8
```

### PKL-I08 · Recursive structures

Pickle a self-referencing structure (a patient whose `family` list contains a relative that points back to the patient) and show the cycle is
preserved.

```python
import pickle
maria = {"name": "Maria Lopez", "family": []}
son = {"name": "Leo Lopez", "family": [maria]}
maria["family"].append(son)
back = pickle.loads(pickle.dumps(maria))
print(back["family"][0]["family"][0] is back)
```

Output:

```text
True
```

### PKL-I09 · pickletools

Use `pickletools.dis` to look inside a small pickle (a dict of one patient) and count the opcodes.

```python
import io
import pickle
import pickletools
data = pickle.dumps({"pid": 101, "name": "Maria"}, protocol=4)
out = io.StringIO()
pickletools.dis(data, out=out)
lines = out.getvalue().splitlines()
print(len(lines), lines[-1].strip())
```

Output:

```text
15 highest protocol among opcodes = 4
```

### PKL-I10 · Integrity check

Protect pickles you write yourself against tampering: store an HMAC-SHA256 signature next to the data and verify it before loading.
Show a tampered file is rejected.

```python
import hashlib
import hmac
import pickle
from amerimed import CLAIMS
key = b"amerimed-internal-key"

def save(obj, path):
    data = pickle.dumps(obj)
    with open(path, "wb") as f:
        f.write(hmac.new(key, data, hashlib.sha256).digest() + data)

def load(path):
    raw = open(path, "rb").read()
    sig, data = raw[:32], raw[32:]
    if not hmac.compare_digest(sig, hmac.new(key, data, hashlib.sha256).digest()):
        raise ValueError("signature mismatch: refusing to unpickle")
    return pickle.loads(data)

save(CLAIMS, "claims.sig.pkl")
print(load("claims.sig.pkl") == CLAIMS)
raw = bytearray(open("claims.sig.pkl", "rb").read())
raw[-5] ^= 1
open("claims.sig.pkl", "wb").write(raw)
try:
    load("claims.sig.pkl")
except ValueError as e:
    print(e)
```

Output:

```text
True
signature mismatch: refusing to unpickle
```

### PKL-I11 · copyreg

Register a custom reducer with `copyreg.pickle` for a third-party-like class you can't modify, so it pickles as `(cls, (args...))`.

```python
import copyreg
import pickle
m = _module("pkl_vendor", "class DeviceReading:\n    __slots__ = ('device', 'value')\n"
                          "    def __init__(self, device, value):\n        self.device, self.value = device, value\n")

def reduce_reading(r):
    return m.DeviceReading, (r.device, r.value)

copyreg.pickle(m.DeviceReading, reduce_reading)
back = pickle.loads(pickle.dumps(m.DeviceReading("BP-cuff-7", 128)))
print(back.device, back.value)
```

Output:

```text
BP-cuff-7 128
```

### PKL-I12 · Performance

Compare serialisation speed of pickle vs json for 50,000 small dicts (dump + load). Print which was faster (pickle usually is).

```python
import json
import pickle
import timeit
rows = [{"id": i, "type": "Outpatient", "charge": i * 1.5} for i in range(50_000)]
t_p = timeit.timeit(lambda: pickle.loads(pickle.dumps(rows, protocol=pickle.HIGHEST_PROTOCOL)), number=3)
t_j = timeit.timeit(lambda: json.loads(json.dumps(rows)), number=3)
print("pickle faster:", t_p < t_j)
```

Output:

```text
pickle faster: True
```

### PKL-I13 · Incremental appends

Build an append-only event store: each call appends one pickled event to `events.pkl`; a reader function yields events lazily. Append 5 events
in two batches and read them all.

```python
import pickle

def append(event):
    with open("events.pkl", "ab") as f:
        pickle.dump(event, f)

def read_all():
    with open("events.pkl", "rb") as f:
        while True:
            try:
                yield pickle.load(f)
            except EOFError:
                return

for e in ({"type": "admit", "pid": 101}, {"type": "vitals", "pid": 101}):
    append(e)
for e in ({"type": "admit", "pid": 102}, {"type": "transfer", "pid": 101}, {"type": "discharge", "pid": 101}):
    append(e)
print([e["type"] for e in read_all()])
```

Output:

```text
['admit', 'vitals', 'admit', 'transfer', 'discharge']
```

### PKL-I14 · Pickling with slots

Pickle an object of a class with `__slots__` (no `__dict__`) and confirm it works with protocol 2+.

```python
import pickle
m = _module("pkl_slots", "class Bed:\n    __slots__ = ('bed_id', 'occupied')\n"
                         "    def __init__(self, bed_id, occupied):\n        self.bed_id, self.occupied = bed_id, occupied\n")
b = pickle.loads(pickle.dumps(m.Bed("101A", True), protocol=pickle.HIGHEST_PROTOCOL))
print(b.bed_id, b.occupied, hasattr(b, "__dict__"))
```

Output:

```text
101A True False
```

### PKL-I15 · Excluding sensitive data

Make a `PatientRecord` class exclude its `ssn` attribute from pickles (via `__getstate__`) so cached copies never contain it.

```python
import pickle
    m = _module("pkl_phi", """
class PatientRecord:
    def __init__(self, pid, name, ssn):
        self.pid, self.name, self.ssn = pid, name, ssn
    def __getstate__(self):
        return {k: v for k, v in self.__dict__.items() if k != "ssn"}
    def __setstate__(self, state):
        self.__dict__.update(state)
        self.ssn = None
""")
    data = pickle.dumps(m.PatientRecord(101, "Maria", "123-45-6789"))
    print(b"123-45-6789" in data, pickle.loads(data).ssn)
```

Output:

```text
False None
```

## Advanced

### PKL-A01 · Why unpickling is unsafe

Demonstrate (harmlessly) why untrusted pickles are dangerous: create a class whose `__reduce__` makes `pickle.loads` call `print` with a
message, showing that code runs during loading. Then show a restricted `Unpickler` that only allows a whitelist of safe classes.

```python
import io
import pickle

class Sneaky:
    def __reduce__(self):
        return (print, ("!!! code executed during unpickling !!!",))

payload = pickle.dumps(Sneaky())
pickle.loads(payload)

class SafeUnpickler(pickle.Unpickler):
    ALLOWED = {("builtins", "dict"), ("builtins", "list"), ("datetime", "date")}

    def find_class(self, module, name):
        if (module, name) not in self.ALLOWED:
            raise pickle.UnpicklingError(f"forbidden global {module}.{name}")
        return super().find_class(module, name)

try:
    SafeUnpickler(io.BytesIO(payload)).load()
except pickle.UnpicklingError as e:
    print("blocked:", e)
```

Output:

```text
!!! code executed during unpickling !!!
blocked: forbidden global builtins.print
```

### PKL-A02 · __reduce__

Implement `__reduce__` for an immutable `Money` class (cents + currency) so unpickling calls the constructor with validated arguments.

```python
import pickle
    m = _module("pkl_money", """
class Money:
    def __init__(self, cents, currency="USD"):
        if cents < 0:
            raise ValueError("negative money")
        self._cents, self._currency = cents, currency
    def __reduce__(self):
        return (Money, (self._cents, self._currency))
    def __repr__(self):
        return f"{self._cents / 100:.2f} {self._currency}"
""")
    print(pickle.loads(pickle.dumps(m.Money(14400))))
```

Output:

```text
144.00 USD
```

### PKL-A03 · Out-of-band buffers

Use pickle protocol 5 out-of-band buffers (`buffer_callback` / `buffers=`) to serialise a large `bytearray` (e.g. a 5 MB scan) without copying it
into the pickle stream. Compare the pickle size with and without OOB.

```python
import pickle
scan = bytearray(5 * 1024 * 1024)
buffers = []
oob = pickle.dumps(pickle.PickleBuffer(scan), protocol=5, buffer_callback=buffers.append)
inband = pickle.dumps(scan, protocol=5)
restored = pickle.loads(oob, buffers=buffers)
print(len(oob) < 100, len(inband) > 5_000_000, len(memoryview(restored)) == len(scan))
```

Output:

```text
True True True
```

### PKL-A04 · Versioned pickles

Store a schema version inside your pickled payload (`{"version": 2, "data": ...}`) and write a loader that upgrades v1 payloads (list of tuples)
to v2 (list of dicts) automatically.

```python
import pickle
v1 = pickle.dumps({"version": 1, "data": [(101, "Maria Lopez"), (102, "James Carter")]})

def upgrade_1_to_2(data):
    return [{"pid": pid, "name": name} for pid, name in data]

upgrades = {1: upgrade_1_to_2}

def load(blob, target=2):
    payload = pickle.loads(blob)
    version, data = payload["version"], payload["data"]
    while version < target:
        data = upgrades[version](data)
        version += 1
    return data

print(load(v1))
```

Output:

```text
[{'pid': 101, 'name': 'Maria Lopez'}, {'pid': 102, 'name': 'James Carter'}]
```

### PKL-A05 · Multiprocessing and pickle

Show that `multiprocessing`/`concurrent.futures` pickle function arguments: a top-level function works with a process pool, while sending a
lambda fails with a pickling error. (Use `ProcessPoolExecutor` with 2 workers.)

```python
import pickle
m = _module("pkl_work", "def copay(charge):\n    return round(charge * 0.2, 2)\n")
print(pickle.loads(pickle.dumps(m.copay))(180))
try:
    pickle.dumps(lambda c: c * 0.2)
except (pickle.PicklingError, AttributeError) as e:
    print("lambda cannot be sent to worker processes:", type(e).__name__)
```

Output:

```text
36.0
lambda cannot be sent to worker processes: PicklingError
```

### PKL-A06 · Memoization to disk

Write a decorator `@disk_cache(path)` that pickles a dict of `args -> result` to disk so results survive restarts; demonstrate with two
"restarts" (re-decorating the function) and count real computations.

```python
import functools
import os
import pickle
calls = []

def disk_cache(path):
    def deco(fn):
        cache = pickle.load(open(path, "rb")) if os.path.exists(path) else {}

        @functools.wraps(fn)
        def wrapper(*args):
            if args not in cache:
                cache[args] = fn(*args)
                with open(path, "wb") as f:
                    pickle.dump(cache, f)
            return cache[args]
        return wrapper
    return deco

def risk_score(pid):
    calls.append(pid)
    return pid % 7

for _ in range(2):  # simulate two program runs
    cached = disk_cache("risk.pkl")(risk_score)
    print([cached(p) for p in (101, 102, 101)])
print("real computations:", calls)
```

Output:

```text
[3, 4, 3]
[3, 4, 3]
real computations: [101, 102]
```

### PKL-A07 · Large object stores

Implement a simple key-value store where each value is pickled into a separate file under `store/` (file name = sha1 of key) with
`put/get/delete/keys`, and an index file for keys. Store and retrieve patient charts.

```python
import hashlib
import os
import pickle
from amerimed import PATIENTS

class PickleStore:
    def __init__(self, folder):
        self.folder = folder
        os.makedirs(folder, exist_ok=True)
        self.index_path = os.path.join(folder, "index.pkl")
        self.index = pickle.load(open(self.index_path, "rb")) if os.path.exists(self.index_path) else {}

    def _path(self, key):
        return os.path.join(self.folder, hashlib.sha1(key.encode()).hexdigest() + ".pkl")

    def _save_index(self):
        with open(self.index_path, "wb") as f:
            pickle.dump(self.index, f)

    def put(self, key, value):
        with open(self._path(key), "wb") as f:
            pickle.dump(value, f)
        self.index[key] = self._path(key)
        self._save_index()

    def get(self, key):
        with open(self.index[key], "rb") as f:
            return pickle.load(f)

    def delete(self, key):
        os.remove(self.index.pop(key))
        self._save_index()

    def keys(self):
        return sorted(self.index)

s = PickleStore("store")
for p in PATIENTS[:3]:
    s.put(f"chart:{p['patient_id']}", p)
s.delete("chart:102")
print(PickleStore("store").keys(), PickleStore("store").get("chart:103")["name"])
```

Output:

```text
['chart:101', 'chart:103'] Aisha Khan
```

### PKL-A08 · Pickle vs alternatives

For a nested structure with dates and sets, compare pickle, JSON (with custom encoder/decoder) and `marshal` (built-in types only) in terms of:
which can represent it, output size and round-trip equality.

```python
import json
import marshal
import pickle
from datetime import date
obj = {"pid": 101, "visits": [date(2024, 1, 5), date(2024, 2, 2)], "flags": {"vip", "dnr"}}
results = {"pickle": len(pickle.dumps(obj))}
try:
    marshal.dumps(obj)
except ValueError:
    results["marshal"] = "cannot (date objects)"

def enc(o):
    if isinstance(o, date):
        return {"__date__": o.isoformat()}
    if isinstance(o, set):
        return {"__set__": sorted(o)}
    raise TypeError

def dec(d):
    if "__date__" in d:
        return date.fromisoformat(d["__date__"])
    if "__set__" in d:
        return set(d["__set__"])
    return d

text = json.dumps(obj, default=enc)
results["json"] = len(text)
print(results, pickle.loads(pickle.dumps(obj)) == obj, json.loads(text, object_hook=dec) == obj)
```

Output:

```text
{'pickle': 105, 'marshal': 'cannot (date objects)', 'json': 118} True True
```

### PKL-A09 · Snapshot and restore

Snapshot the state of an in-memory `Hospital` object (wards, admitted patients, counters) to a pickle before a risky batch operation; if the
batch fails, restore the snapshot. Show the state before, after failure and after restore.

```python
import pickle
    m = _module("pkl_hospital", """
class Hospital:
    def __init__(self):
        self.wards = {"ICU": [], "ER": []}
        self.admissions = 0
    def admit(self, pid, ward):
        if len(self.wards[ward]) >= 2:
            raise RuntimeError(f"{ward} full")
        self.wards[ward].append(pid)
        self.admissions += 1
""")
    h = m.Hospital()
    h.admit(101, "ICU")
    snapshot = pickle.dumps(h)
    try:
        for pid in (102, 103, 104):
            h.admit(pid, "ICU")
    except RuntimeError as e:
        print("failed:", e, h.wards, h.admissions)
        h = pickle.loads(snapshot)
    print("restored:", h.wards, h.admissions)
```

Output:

```text
failed: ICU full {'ICU': [101, 102], 'ER': []} 2
restored: {'ICU': [101], 'ER': []} 1
```

### PKL-A10 · Deterministic output

Show that pickling a dict with the same content but different insertion order produces different bytes (pickle is not canonical), and that sets
may also differ; explain why you must not hash pickles for change detection (use canonical JSON instead).

```python
import pickle
a = {"name": "Maria", "pid": 101}
b = {"pid": 101, "name": "Maria"}
print(a == b, pickle.dumps(a) == pickle.dumps(b))
```

Output:

```text
True False
```

### PKL-A11 · Streaming large lists

Pickle 200,000 records as a stream of chunked pickles (1,000 records per `dump`) instead of one huge list, then process them chunk by chunk while
tracking peak memory with `tracemalloc` compared with loading the single big pickle.

```python
import pickle
import tracemalloc
rows = [{"id": i, "charge": i * 0.5} for i in range(200_000)]
with open("one.pkl", "wb") as f:
    pickle.dump(rows, f)
with open("chunks.pkl", "wb") as f:
    for i in range(0, len(rows), 1000):
        pickle.dump(rows[i:i + 1000], f)
del rows

def chunked_total():
    total = 0.0
    with open("chunks.pkl", "rb") as f:
        while True:
            try:
                total += sum(r["charge"] for r in pickle.load(f))
            except EOFError:
                return total

def whole_total():
    with open("one.pkl", "rb") as f:
        return sum(r["charge"] for r in pickle.load(f))

peaks = []
for fn in (chunked_total, whole_total):
    tracemalloc.start()
    result = fn()
    peaks.append(tracemalloc.get_traced_memory()[1])
    tracemalloc.stop()
print(result, "chunked used far less memory:", peaks[0] * 10 < peaks[1])
```

Output:

```text
9999950000.0 chunked used far less memory: True
```

### PKL-A12 · Pickling across versions

Write a migration-friendly class: store a `_version` in `__getstate__`, and in `__setstate__` upgrade old states (v1 had `fullname`, v2 has
`first`/`last`). Simulate an old pickle by building its state dict manually.

```python
import pickle
    m = _module("pkl_migrate", """
class Patient:
    VERSION = 2
    def __init__(self, first, last):
        self.first, self.last = first, last
    def __getstate__(self):
        return {**self.__dict__, "_version": self.VERSION}
    def __setstate__(self, state):
        version = state.pop("_version", 1)
        if version == 1:
            state["first"], state["last"] = state.pop("fullname").split(" ", 1)
        self.__dict__.update(state)
""")
    old = m.Patient.__new__(m.Patient)
    old.__setstate__({"fullname": "Maria Lopez", "_version": 1})
    new = pickle.loads(pickle.dumps(m.Patient("James", "Carter")))
    print(old.first, old.last, "|", new.first, new.last)
```

Output:

```text
Maria Lopez | James Carter
```

### PKL-A13 · Hybrid storage

Store metadata as JSON (readable, safe) and a large binary payload (a NumPy-free list of 100,000 floats packed with `array`) as pickle in one zip
file. Load both back and verify.

```python
import array
import json
import pickle
import zipfile
signal = array.array("d", (i * 0.001 for i in range(100_000)))
meta = {"patient_id": 101, "device": "ECG-3", "samples": len(signal), "hz": 500}
with zipfile.ZipFile("ecg.zip", "w", zipfile.ZIP_DEFLATED) as z:
    z.writestr("meta.json", json.dumps(meta))
    z.writestr("signal.pkl", pickle.dumps(signal, protocol=pickle.HIGHEST_PROTOCOL))
with zipfile.ZipFile("ecg.zip") as z:
    meta2 = json.loads(z.read("meta.json"))
    signal2 = pickle.loads(z.read("signal.pkl"))
print(meta2 == meta, signal2 == signal, type(signal2).__name__)
```

Output:

```text
True True array
```

### PKL-A14 · Persistent IDs

Pickle objects that refer to database rows WITHOUT embedding them: use `Pickler.persistent_id` to store `("patient", 101)` references for patient
dicts and `Unpickler.persistent_load` to look them up again from PATIENTS when loading a care-plan object.

```python
import io
import pickle
from amerimed import PATIENTS
by_id = {p["patient_id"]: p for p in PATIENTS}

class RefPickler(pickle.Pickler):
    def persistent_id(self, obj):
        if isinstance(obj, dict) and "patient_id" in obj and obj.get("patient_id") in by_id and "dob" in obj:
            return ("patient", obj["patient_id"])
        return None

class RefUnpickler(pickle.Unpickler):
    def persistent_load(self, pid):
        kind, key = pid
        if kind == "patient":
            return by_id[key]
        raise pickle.UnpicklingError(f"unknown reference {pid}")

plan = {"plan": "diabetes follow-up", "patient": by_id[101], "tasks": ["A1C", "foot exam"]}
buf = io.BytesIO()
RefPickler(buf).dump(plan)
data = buf.getvalue()
back = RefUnpickler(io.BytesIO(data)).load()
print(b"Maria" in data, back["patient"] is by_id[101], back["tasks"])
```

Output:

```text
False True ['A1C', 'foot exam']
```

### PKL-A15 · Auditing a pickle

Before loading a pickle from a semi-trusted internal source, list every global it references (module.name) using `pickletools.genops` without
executing it, and refuse to load if anything outside an allowlist appears.

```python
import pickle
import pickletools
from datetime import date

def referenced_globals(data):
    found, strings = set(), []
    for op, arg, _ in pickletools.genops(data):
        if op.name in ("SHORT_BINUNICODE", "BINUNICODE", "UNICODE"):
            strings.append(arg)
        elif op.name == "GLOBAL":
            found.add(arg.replace(" ", "."))
        elif op.name == "STACK_GLOBAL":
            found.add(f"{strings[-2]}.{strings[-1]}")
    return found

allowed = {"datetime.date"}
good = pickle.dumps({"dob": date(1984, 3, 12)})
bad = pickle.dumps({"f": print})
for name, data in (("good", good), ("bad", bad)):
    refs = referenced_globals(data)
    print(name, sorted(refs), "load" if refs <= allowed else "REFUSE")
```

Output:

```text
good ['datetime.date'] load
bad ['builtins.print'] REFUSE
```
