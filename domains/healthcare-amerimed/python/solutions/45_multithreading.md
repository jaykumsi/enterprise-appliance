# 45 · Multithreading and Parallelism — instructor solutions

[Instructor index](README.md) · [Student questions](../questions/45_multithreading.md) · Source: [45_multithreading.py](45_multithreading.py)

Reference answers only: any answer that produces the same result is acceptable. Output shown is from an actual run against `amerimed.py`.

## Beginner

### THR-B01 · Creating a thread

Start a thread that runs `print_census("ICU")` with `threading.Thread(target=..., args=...)`, then `join()` it.

```python
import threading

def print_census(ward):
    print(f"census for {ward}: 5 patients")

t = threading.Thread(target=print_census, args=("ICU",))
t.start()
t.join()
print("main thread continues")
```

Output:

```text
census for ICU: 5 patients
main thread continues
```

### THR-B02 · Multiple threads

Start one thread per ward (`ICU`, `ER`, `Ward`) that appends a message to a shared list; join all and print the sorted list.

```python
import threading
results = []

def census(ward):
    results.append(f"{ward} done")

threads = [threading.Thread(target=census, args=(w,)) for w in ("ICU", "ER", "Ward")]
for t in threads:
    t.start()
for t in threads:
    t.join()
print(sorted(results))
```

Output:

```text
['ER done', 'ICU done', 'Ward done']
```

### THR-B03 · Thread names

Give threads names (`name="worker-1"`) and print `threading.current_thread().name` inside each.

```python
import threading
names = []

def work():
    names.append(threading.current_thread().name)

threads = [threading.Thread(target=work, name=f"worker-{i}") for i in (1, 2, 3)]
for t in threads:
    t.start()
for t in threads:
    t.join()
print(sorted(names), threading.current_thread().name)
```

Output:

```text
['worker-1', 'worker-2', 'worker-3'] MainThread
```

### THR-B04 · Thread subclass

Subclass `threading.Thread` as `LabFetcher(test)` overriding `run()` to store a result in `self.result`. Start two and print their results.

```python
import threading
import time

class LabFetcher(threading.Thread):
    def __init__(self, test):
        super().__init__()
        self.test, self.result = test, None

    def run(self):
        time.sleep(0.01)
        self.result = f"{self.test}: normal"

fetchers = [LabFetcher(t) for t in ("CBC", "A1C")]
for f in fetchers:
    f.start()
for f in fetchers:
    f.join()
print([f.result for f in fetchers])
```

Output:

```text
['CBC: normal', 'A1C: normal']
```

### THR-B05 · I/O-bound speedup

Simulate 5 slow API calls (`time.sleep(0.05)` each). Time them sequentially and with 5 threads; show the threaded version is much faster.

```python
import threading
import time

def call():
    time.sleep(0.05)

t0 = time.perf_counter()
for _ in range(5):
    call()
seq = time.perf_counter() - t0
t0 = time.perf_counter()
threads = [threading.Thread(target=call) for _ in range(5)]
for t in threads:
    t.start()
for t in threads:
    t.join()
par = time.perf_counter() - t0
print("threads much faster for I/O:", par < seq / 2)
```

Output:

```text
threads much faster for I/O: True
```

### THR-B06 · is_alive and join timeout

Start a thread that sleeps 0.1 s; check `is_alive()` immediately, call `join(timeout=0.01)`, check again, then join fully.

```python
import threading
import time
t = threading.Thread(target=time.sleep, args=(0.1,))
t.start()
print(t.is_alive())
t.join(timeout=0.01)
print(t.is_alive())
t.join()
print(t.is_alive())
```

Output:

```text
True
True
False
```

### THR-B07 · Daemon threads

Create a daemon thread (`daemon=True`) for a background heartbeat and explain in a comment what happens to daemon threads when the program exits.

```python
import threading
import time
beats = []

def heartbeat():
    while True:
        beats.append(1)
        time.sleep(0.005)

t = threading.Thread(target=heartbeat, daemon=True)
t.start()
time.sleep(0.03)
print(t.daemon, len(beats) > 0)  # daemon threads are killed abruptly at exit: never use them for work that must finish
```

Output:

```text
True True
```

### THR-B08 · Passing arguments

Start threads with both positional `args` and keyword `kwargs` to "send reminders" to patients with different channels.

```python
import threading
sent = []

def remind(pid, *, channel="sms"):
    sent.append((pid, channel))

threads = [threading.Thread(target=remind, args=(101,), kwargs={"channel": "email"}),
           threading.Thread(target=remind, args=(102,))]
for t in threads:
    t.start()
for t in threads:
    t.join()
print(sorted(sent))
```

Output:

```text
[(101, 'email'), (102, 'sms')]
```

### THR-B09 · Thread count

Print `threading.active_count()` before, during (with 3 sleeping threads) and after the threads finish.

```python
import threading
import time
before = threading.active_count()
threads = [threading.Thread(target=time.sleep, args=(0.05,)) for _ in range(3)]
for t in threads:
    t.start()
during = threading.active_count()
for t in threads:
    t.join()
print(during - before, threading.active_count() - before)
```

Output:

```text
3 0
```

### THR-B10 · ThreadPoolExecutor

Use `concurrent.futures.ThreadPoolExecutor(max_workers=3)` with `map` to fetch the names of patients 101-106 (simulated delay); print in order.

```python
import time
from concurrent.futures import ThreadPoolExecutor
from amerimed import PATIENTS
names = {p["patient_id"]: p["name"] for p in PATIENTS}

def fetch(pid):
    time.sleep(0.01)
    return names[pid]

with ThreadPoolExecutor(max_workers=3) as pool:
    print(list(pool.map(fetch, range(101, 107))))
```

Output:

```text
['Maria Lopez', 'James Carter', 'Aisha Khan', 'Robert Chen', 'Emily Davis', 'David Wilson']
```

### THR-B11 · submit and futures

Use `pool.submit` to start 3 tasks, keep the `Future` objects and print each result with `future.result()`.

```python
from concurrent.futures import ThreadPoolExecutor

def copay(charge):
    return round(charge * 0.2, 2)

with ThreadPoolExecutor(3) as pool:
    futures = [pool.submit(copay, c) for c in (180, 5400, 1250.5)]
    print([f.result() for f in futures])
```

Output:

```text
[36.0, 1080.0, 250.1]
```

### THR-B12 · Exceptions in threads

Show that an exception inside a plain `Thread` does not reach the main thread (it is printed by `threading.excepthook`); with a Future,
`result()` re-raises it. Use a custom excepthook to capture the message.

```python
import threading
from concurrent.futures import ThreadPoolExecutor
captured = []
old = threading.excepthook
threading.excepthook = lambda args: captured.append(str(args.exc_value))

def bad():
    raise ValueError("bad lab value")

t = threading.Thread(target=bad)
t.start()
t.join()
threading.excepthook = old
print("thread:", captured)
with ThreadPoolExecutor(1) as pool:
    try:
        pool.submit(bad).result()
    except ValueError as e:
        print("future:", e)
```

Output:

```text
thread: ['bad lab value']
future: bad lab value
```

### THR-B13 · Shared data

Several threads each process a slice of ENCOUNTERS and write their partial totals into a list at their own index (no shared counter). Sum the parts.

```python
import threading
from amerimed import ENCOUNTERS
parts = [0.0] * 3

def work(i):
    parts[i] = sum(e["charge"] or 0 for e in ENCOUNTERS[i::3])

threads = [threading.Thread(target=work, args=(i,)) for i in range(3)]
for t in threads:
    t.start()
for t in threads:
    t.join()
print(round(sum(parts), 2), round(sum(e["charge"] or 0 for e in ENCOUNTERS), 2))
```

Output:

```text
19490.5 19490.5
```

### THR-B14 · Thread identity

Print `threading.get_ident()` / `threading.get_native_id()` inside two threads and show they differ from the main thread's.

```python
import threading
ids = []
t = [threading.Thread(target=lambda: ids.append(threading.get_ident())) for _ in range(2)]
for x in t:
    x.start()
for x in t:
    x.join()
print(len(set(ids)) == 2, threading.get_ident() not in ids)
```

Output:

```text
True True
```

### THR-B15 · Timer

Use `threading.Timer(0.02, fn)` to schedule a medication reminder, and cancel a second timer before it fires.

```python
import threading
import time
fired = []
t1 = threading.Timer(0.02, lambda: fired.append("reminder 101"))
t2 = threading.Timer(0.02, lambda: fired.append("reminder 102"))
t1.start()
t2.start()
t2.cancel()
time.sleep(0.05)
print(fired)
```

Output:

```text
['reminder 101']
```

## Intermediate

### THR-I01 · Race condition

Show a race: 4 threads each increment a shared counter 100,000 times with `counter += 1` using a deliberately slow read-modify-write
(read, `time.sleep(0)`, write) for 200 iterations. Show lost updates, then fix with a `Lock`.

```python
import threading
import time

def run(use_lock):
    state = {"n": 0}
    lock = threading.Lock()

    def work():
        for _ in range(200):
            if use_lock:
                with lock:
                    v = state["n"]
                    time.sleep(0)
                    state["n"] = v + 1
            else:
                v = state["n"]
                time.sleep(0)
                state["n"] = v + 1

    threads = [threading.Thread(target=work) for _ in range(4)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    return state["n"]

print("without lock lost updates:", run(False) < 800, "| with lock:", run(True))
```

Output:

```text
without lock lost updates: True | with lock: 800
```

### THR-I02 · Lock as context manager

Protect a shared bed allocation dict with a Lock so two threads can never assign the same bed. Assign 6 patients to 6 beds from 3 threads.

```python
import threading
beds = {f"B{i}": None for i in range(1, 7)}
lock = threading.Lock()

def assign(pid):
    with lock:
        bed = next(b for b, p in beds.items() if p is None)
        beds[bed] = pid

threads = [threading.Thread(target=assign, args=(p,)) for p in range(101, 107)]
for t in threads:
    t.start()
for t in threads:
    t.join()
print(sorted(beds.values()), len(set(beds.values())) == 6)
```

Output:

```text
[101, 102, 103, 104, 105, 106] True
```

### THR-I03 · Semaphore

Allow at most 2 threads to use the "MRI scanner" at a time with `threading.Semaphore(2)`; record the peak concurrent usage with 6 patients.

```python
import threading
import time
sem, lock = threading.Semaphore(2), threading.Lock()
state = {"active": 0, "peak": 0}

def scan(pid):
    with sem:
        with lock:
            state["active"] += 1
            state["peak"] = max(state["peak"], state["active"])
        time.sleep(0.01)
        with lock:
            state["active"] -= 1

threads = [threading.Thread(target=scan, args=(p,)) for p in range(6)]
for t in threads:
    t.start()
for t in threads:
    t.join()
print("peak:", state["peak"])
```

Output:

```text
peak: 2
```

### THR-I04 · Queue communication

Producer/consumer with `queue.Queue`: one producer puts ENCOUNTERS, two consumers take them and record handled ids. Use `None` sentinels to stop
consumers.

```python
import queue
import threading
from amerimed import ENCOUNTERS
q, handled, lock = queue.Queue(), [], threading.Lock()

def consumer():
    while (e := q.get()) is not None:
        with lock:
            handled.append(e["encounter_id"])
        q.task_done()
    q.task_done()

workers = [threading.Thread(target=consumer) for _ in range(2)]
for w in workers:
    w.start()
for e in ENCOUNTERS:
    q.put(e)
for _ in workers:
    q.put(None)
q.join()
for w in workers:
    w.join()
print(sorted(handled) == [e["encounter_id"] for e in ENCOUNTERS])
```

Output:

```text
True
```

### THR-I05 · Event

Use `threading.Event` to start 3 nurse threads at the same moment ("shift start"), and another Event to tell them to stop rounds.

```python
import threading
import time
start, stop = threading.Event(), threading.Event()
rounds = {}

def nurse(name):
    start.wait()
    n = 0
    while not stop.is_set():
        n += 1
        time.sleep(0.005)
    rounds[name] = n

ts = [threading.Thread(target=nurse, args=(n,)) for n in ("Ana", "Ben", "Cara")]
for t in ts:
    t.start()
start.set()
time.sleep(0.03)
stop.set()
for t in ts:
    t.join()
print(sorted(rounds), all(v > 0 for v in rounds.values()))
```

Output:

```text
['Ana', 'Ben', 'Cara'] True
```

### THR-I06 · Dynamic threads

Decide the number of threads at runtime from the amount of work (one thread per 3 encounters, at least 1, at most 4) and split the work evenly.

```python
import math
import threading
from amerimed import ENCOUNTERS
n = max(1, min(4, math.ceil(len(ENCOUNTERS) / 3)))
chunks = [ENCOUNTERS[i::n] for i in range(n)]
out = [None] * n

def work(i):
    out[i] = len(chunks[i])

threads = [threading.Thread(target=work, args=(i,)) for i in range(n)]
for t in threads:
    t.start()
for t in threads:
    t.join()
print(n, out, sum(out))
```

Output:

```text
4 [3, 3, 2, 2] 10
```

### THR-I07 · as_completed

Use `concurrent.futures.as_completed` to handle results as soon as each simulated lab finishes (different delays), mapping futures back to tests.

```python
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

def lab(test, delay):
    time.sleep(delay)
    return test

with ThreadPoolExecutor(3) as pool:
    futures = {pool.submit(lab, t, d): t for t, d in (("CBC", 0.03), ("A1C", 0.01), ("BMP", 0.02))}
    print([futures[f] for f in as_completed(futures)])
```

Output:

```text
['A1C', 'BMP', 'CBC']
```

### THR-I08 · Thread-safe counters

Implement a `SafeCounter` class with a Lock and `increment(key)`, `snapshot()` methods; count encounter types from 3 threads.

```python
import threading
from amerimed import ENCOUNTERS

class SafeCounter:
    def __init__(self):
        self._lock, self._counts = threading.Lock(), {}

    def increment(self, key):
        with self._lock:
            self._counts[key] = self._counts.get(key, 0) + 1

    def snapshot(self):
        with self._lock:
            return dict(self._counts)

c = SafeCounter()
threads = [threading.Thread(target=lambda part=ENCOUNTERS[i::3]: [c.increment(e["type"]) for e in part]) for i in range(3)]
for t in threads:
    t.start()
for t in threads:
    t.join()
print(c.snapshot())
```

Output:

```text
{'Outpatient': 5, 'Emergency': 3, 'Inpatient': 2}
```

### THR-I09 · RLock

Show why a re-entrant lock is needed when a locked method calls another locked method on the same object: use `RLock` for `Ward.admit` that calls
`Ward.has_space`.

```python
import threading

class Ward:
    def __init__(self, capacity):
        self.capacity, self.patients, self.lock = capacity, [], threading.RLock()

    def has_space(self):
        with self.lock:
            return len(self.patients) < self.capacity

    def admit(self, pid):
        with self.lock:  # with a plain Lock this nested acquire in has_space() would deadlock
            if self.has_space():
                self.patients.append(pid)
                return True
            return False

w = Ward(2)
print([w.admit(p) for p in (101, 102, 103)])
```

Output:

```text
[True, True, False]
```

### THR-I10 · Condition

Use `threading.Condition` so a "pharmacist" thread waits until at least 3 prescriptions are queued, then processes them as a batch.

```python
import threading
cond, queue_, batches = threading.Condition(), [], []

def pharmacist():
    with cond:
        cond.wait_for(lambda: len(queue_) >= 3)
        batches.append(list(queue_))
        queue_.clear()

t = threading.Thread(target=pharmacist)
t.start()
for rx in (9001, 9002, 9003):
    with cond:
        queue_.append(rx)
        cond.notify()
t.join()
print(batches)
```

Output:

```text
[[9001, 9002, 9003]]
```

### THR-I11 · Thread-local data

Use `threading.local()` to give each worker thread its own "current user" so a shared audit function logs the right user.

```python
import threading
ctx, log, lock = threading.local(), [], threading.Lock()

def audit(action):
    with lock:
        log.append(f"{ctx.user}: {action}")

def session(user, actions):
    ctx.user = user
    for a in actions:
        audit(a)

ts = [threading.Thread(target=session, args=("nurse01", ["view 101"])),
      threading.Thread(target=session, args=("dr_reed", ["sign 102", "view 103"]))]
for t in ts:
    t.start()
for t in ts:
    t.join()
print(sorted(log))
```

Output:

```text
['dr_reed: sign 102', 'dr_reed: view 103', 'nurse01: view 101']
```

### THR-I12 · Barrier

Use `threading.Barrier(3)` so 3 data-loading threads (patients, encounters, claims) all finish loading before any starts the join step.

```python
import threading
import time
barrier, phases, lock = threading.Barrier(3), [], threading.Lock()

def loader(name, delay):
    time.sleep(delay)
    with lock:
        phases.append(f"loaded {name}")
    barrier.wait()
    with lock:
        phases.append(f"joining {name}")

ts = [threading.Thread(target=loader, args=(n, d)) for n, d in (("patients", 0.01), ("encounters", 0.03), ("claims", 0.02))]
for t in ts:
    t.start()
for t in ts:
    t.join()
print(all(p.startswith("loaded") for p in phases[:3]), all(p.startswith("joining") for p in phases[3:]))
```

Output:

```text
True True
```

### THR-I13 · Timeouts on locks

Try to acquire a lock that another thread holds with `lock.acquire(timeout=0.01)`; report that the chart is busy instead of waiting forever.

```python
import threading
import time
chart_lock = threading.Lock()

def editor():
    with chart_lock:
        time.sleep(0.05)

t = threading.Thread(target=editor)
t.start()
time.sleep(0.01)
if chart_lock.acquire(timeout=0.01):
    chart_lock.release()
    print("got the lock")
else:
    print("chart 101 is being edited, try again later")
t.join()
```

Output:

```text
chart 101 is being edited, try again later
```

### THR-I14 · Queue with timeout

Consumers poll a Queue with `get(timeout=0.01)`, handling `queue.Empty` to check a stop flag, so they can shut down even when no work arrives.

```python
import queue
import threading
import time
q, stop, done = queue.Queue(), threading.Event(), []

def worker():
    while not stop.is_set():
        try:
            item = q.get(timeout=0.01)
        except queue.Empty:
            continue
        done.append(item)

t = threading.Thread(target=worker)
t.start()
for i in range(3):
    q.put(i)
time.sleep(0.05)
stop.set()
t.join()
print(done)
```

Output:

```text
[0, 1, 2]
```

### THR-I15 · Threads and the GIL

Show that threads don't speed up CPU-bound work in CPython: count to 2,000,000 in one thread vs split across 4 threads. Print whether threading was
NOT significantly faster.

```python
import threading
import time

def count(n):
    x = 0
    for _ in range(n):
        x += 1
    return x

t0 = time.perf_counter()
count(2_000_000)
single = time.perf_counter() - t0
t0 = time.perf_counter()
ts = [threading.Thread(target=count, args=(500_000,)) for _ in range(4)]
for t in ts:
    t.start()
for t in ts:
    t.join()
multi = time.perf_counter() - t0
print("threads gave less than 2x speedup on CPU work:", multi > single / 2)
```

Output:

```text
threads gave less than 2x speedup on CPU work: True
```

## Advanced

### THR-A01 · Processes for CPU-bound work

Use `ProcessPoolExecutor` to split a CPU-bound task (sum of squares up to 4,000,000) into 4 chunks across processes and compare with a single process.
The worker function must be importable (define it in a module file).

```python
import sys
import importlib
import os
import time
from concurrent.futures import ProcessPoolExecutor
with open("cpu_work.py", "w") as f:
    f.write("def sum_squares(rng):\n    a, b = rng\n    return sum(i * i for i in range(a, b))\n")
sys.path.insert(0, os.getcwd())
importlib.invalidate_caches()
import cpu_work
n = 4_000_000
t0 = time.perf_counter()
single = cpu_work.sum_squares((0, n))
t_single = time.perf_counter() - t0
chunks = [(i * n // 4, (i + 1) * n // 4) for i in range(4)]
t0 = time.perf_counter()
with ProcessPoolExecutor(4) as pool:
    parallel = sum(pool.map(cpu_work.sum_squares, chunks))
t_multi = time.perf_counter() - t0
print(single == parallel, "timed:", t_single > 0 and t_multi > 0)
```

Output:

```text
True timed: True
```

### THR-A02 · Deadlock

Create a deadlock-prone scenario (two threads locking `chart_lock` and `billing_lock` in opposite order) but detect it with `acquire(timeout=...)`, then
fix it with a consistent lock ordering.

```python
import threading
import time
chart_lock, billing_lock = threading.Lock(), threading.Lock()
outcomes = []

def worker(first, second, name):
    with first:
        time.sleep(0.01)
        if second.acquire(timeout=0.05):
            second.release()
            outcomes.append(f"{name} ok")
        else:
            outcomes.append(f"{name} would deadlock")

a = threading.Thread(target=worker, args=(chart_lock, billing_lock, "A"))
b = threading.Thread(target=worker, args=(billing_lock, chart_lock, "B"))
for t in (a, b):
    t.start()
for t in (a, b):
    t.join()
print(sorted(outcomes))
outcomes.clear()
ordered = sorted([chart_lock, billing_lock], key=id)
ts = [threading.Thread(target=worker, args=(*ordered, n)) for n in ("A", "B")]
for t in ts:
    t.start()
for t in ts:
    t.join()
print(sorted(outcomes))
```

Output:

```text
['A would deadlock', 'B ok']
['A ok', 'B ok']
```

### THR-A03 · Bounded worker pool

Implement your own worker pool class with N threads and a bounded queue (`maxsize`), a `submit(fn, *args)` returning a simple future-like object
(Event + result/exception), and `shutdown()`. Use it to price all encounters.

```python
import queue
import threading
from amerimed import ENCOUNTERS

class SimpleFuture:
    def __init__(self):
        self._done, self._result, self._exc = threading.Event(), None, None

    def set(self, result=None, exc=None):
        self._result, self._exc = result, exc
        self._done.set()

    def result(self, timeout=None):
        self._done.wait(timeout)
        if self._exc:
            raise self._exc
        return self._result

class Pool:
    def __init__(self, n, maxsize=4):
        self.q = queue.Queue(maxsize=maxsize)
        self.threads = [threading.Thread(target=self._loop, daemon=True) for _ in range(n)]
        for t in self.threads:
            t.start()

    def _loop(self):
        while (job := self.q.get()) is not None:
            fut, fn, args = job
            try:
                fut.set(fn(*args))
            except Exception as e:
                fut.set(exc=e)

    def submit(self, fn, *args):
        fut = SimpleFuture()
        self.q.put((fut, fn, args))
        return fut

    def shutdown(self):
        for _ in self.threads:
            self.q.put(None)
        for t in self.threads:
            t.join()

def price(e):
    if e["charge"] is None:
        raise ValueError(f"{e['encounter_id']} has no charge")
    return round(e["charge"] * 1.0825, 2)

pool = Pool(3)
futures = [(e["encounter_id"], pool.submit(price, e)) for e in ENCOUNTERS]
results = {}
for eid, f in futures:
    try:
        results[eid] = f.result()
    except ValueError as err:
        results[eid] = str(err)
pool.shutdown()
print(results[1001], results[1010])
```

Output:

```text
194.85 1010 has no charge
```

### THR-A04 · Billion counter, scaled down

Reproduce the course's "billion counter" idea at a safe scale (40 million split into chunks): sequential, threaded (4 threads) and multiprocessing
(4 processes) implementations. Print which approaches beat sequential.

```python
import sys
import importlib
import os
import threading
import time
from concurrent.futures import ProcessPoolExecutor
with open("counter_work.py", "w") as f:
    f.write("def count_range(n):\n    x = 0\n    for _ in range(n):\n        x += 1\n    return x\n")
sys.path.insert(0, os.getcwd())
importlib.invalidate_caches()
import counter_work
N, P = 8_000_000, 4
t0 = time.perf_counter()
counter_work.count_range(N)
seq = time.perf_counter() - t0
t0 = time.perf_counter()
ts = [threading.Thread(target=counter_work.count_range, args=(N // P,)) for _ in range(P)]
for t in ts:
    t.start()
for t in ts:
    t.join()
thr = time.perf_counter() - t0
t0 = time.perf_counter()
with ProcessPoolExecutor(P) as pool:
    total = sum(pool.map(counter_work.count_range, [N // P] * P))
proc = time.perf_counter() - t0
print(total == N, "threads ~ sequential (GIL):", thr > seq * 0.5, "| timed processes:", proc > 0)
```

Output:

```text
True threads ~ sequential (GIL): True | timed processes: True
```

### THR-A05 · Contention scenario

Simulate the "contention" scenario from the course: 5 threads each update a shared dict of bed counts 1,000 times with check-then-act logic
(`if free > 0: free -= 1`). Without a lock beds can go negative; with a lock they never do. Use `sys.setswitchinterval(1e-6)` to provoke switches.

```python
import sys
import threading
import time

def run(use_lock):
    old = sys.getswitchinterval()
    sys.setswitchinterval(1e-6)
    state, lock, admitted = {"free": 100}, threading.Lock(), [0]

    def admit():
        for _ in range(60):
            if use_lock:
                with lock:
                    if state["free"] > 0:
                        state["free"] -= 1
                        admitted[0] += 1
            else:
                if state["free"] > 0:
                    time.sleep(0)
                    state["free"] -= 1
                    admitted[0] += 1

    ts = [threading.Thread(target=admit) for _ in range(5)]
    for t in ts:
        t.start()
    for t in ts:
        t.join()
    sys.setswitchinterval(old)
    return state["free"], admitted[0]

unsafe, safe = run(False), run(True)
print("unsafe over-admitted:", unsafe[1] > 100 or unsafe[0] < 0, "| safe:", safe)
```

Output:

```text
unsafe over-admitted: False | safe: (0, 100)
```

### THR-A06 · Read-write lock

Implement a readers-writer lock (many concurrent readers OR one writer) with a Condition, and use it for a patient registry where reads are frequent
and writes rare. Show readers overlap but writers are exclusive.

```python
import threading
import time

class RWLock:
    def __init__(self):
        self.cond, self.readers, self.writer = threading.Condition(), 0, False

    def acquire_read(self):
        with self.cond:
            self.cond.wait_for(lambda: not self.writer)
            self.readers += 1

    def release_read(self):
        with self.cond:
            self.readers -= 1
            self.cond.notify_all()

    def acquire_write(self):
        with self.cond:
            self.cond.wait_for(lambda: not self.writer and self.readers == 0)
            self.writer = True

    def release_write(self):
        with self.cond:
            self.writer = False
            self.cond.notify_all()

rw, stats, lock = RWLock(), {"max_readers": 0, "readers": 0, "writer_overlap": False}, threading.Lock()

def reader():
    rw.acquire_read()
    with lock:
        stats["readers"] += 1
        stats["max_readers"] = max(stats["max_readers"], stats["readers"])
    time.sleep(0.01)
    with lock:
        stats["readers"] -= 1
    rw.release_read()

def writer():
    rw.acquire_write()
    with lock:
        stats["writer_overlap"] |= stats["readers"] > 0
    time.sleep(0.005)
    rw.release_write()

ts = [threading.Thread(target=reader) for _ in range(4)] + [threading.Thread(target=writer)]
for t in ts:
    t.start()
for t in ts:
    t.join()
print("readers overlapped:", stats["max_readers"] > 1, "| writer exclusive:", not stats["writer_overlap"])
```

Output:

```text
readers overlapped: True | writer exclusive: True
```

### THR-A07 · Pipeline with threads

Build a 3-stage threaded pipeline (parse -> enrich with provider name -> write) connected by queues, one thread per stage, with sentinels for shutdown.
Verify all encounters arrive enriched and in order.

```python
import queue
import threading
from amerimed import ENCOUNTERS, PROVIDERS
prov = {p["provider_id"]: p["name"] for p in PROVIDERS}
q1, q2, out = queue.Queue(), queue.Queue(), []
STOP = object()

def parse():
    for e in ENCOUNTERS:
        q1.put({"id": e["encounter_id"], "provider_id": e["provider_id"]})
    q1.put(STOP)

def enrich():
    while (item := q1.get()) is not STOP:
        q2.put({**item, "provider": prov[item["provider_id"]]})
    q2.put(STOP)

def write():
    while (item := q2.get()) is not STOP:
        out.append((item["id"], item["provider"]))

ts = [threading.Thread(target=f) for f in (parse, enrich, write)]
for t in ts:
    t.start()
for t in ts:
    t.join()
print(len(out), [i for i, _ in out] == [e["encounter_id"] for e in ENCOUNTERS], out[0])
```

Output:

```text
10 True (1001, 'Dr. Thomas Reed')
```

### THR-A08 · Cancellation and timeouts

Run several slow tasks in a ThreadPoolExecutor, wait at most 0.05 s with `concurrent.futures.wait(timeout=...)`, cancel those not started, and signal
running ones to stop via an Event. Report done/cancelled/stopped counts.

```python
import threading
import time
from concurrent.futures import ThreadPoolExecutor, wait
stop = threading.Event()
stopped = []

def task(i):
    for _ in range(20):
        if stop.is_set():
            stopped.append(i)
            return "stopped"
        time.sleep(0.01)
    return "done"

pool = ThreadPoolExecutor(2)
futures = [pool.submit(task, i) for i in range(6)]
done, not_done = wait(futures, timeout=0.05)
cancelled = sum(f.cancel() for f in not_done)
stop.set()
pool.shutdown(wait=True)
print(len(done), cancelled, len(stopped))
```

Output:

```text
0 4 2
```

### THR-A09 · Thread-safe cache

Implement a thread-safe memoizing cache that computes each key only once even if many threads request it simultaneously (per-key locks / futures).
Request patient risk scores from 10 threads.

```python
import threading
import time
from concurrent.futures import Future, ThreadPoolExecutor
computations = []

class OnceCache:
    def __init__(self, fn):
        self.fn, self.lock, self.futures = fn, threading.Lock(), {}

    def get(self, key):
        with self.lock:
            fut = self.futures.get(key)
            owner = fut is None
            if owner:
                fut = self.futures[key] = Future()
        if owner:
            try:
                fut.set_result(self.fn(key))
            except Exception as e:
                fut.set_exception(e)
        return fut.result()

def risk(pid):
    computations.append(pid)
    time.sleep(0.01)
    return pid % 7

cache = OnceCache(risk)
with ThreadPoolExecutor(10) as pool:
    results = list(pool.map(cache.get, [101] * 5 + [102] * 5))
print(results, sorted(computations))
```

Output:

```text
[3, 3, 3, 3, 3, 4, 4, 4, 4, 4] [101, 102]
```

### THR-A10 · Rate-limited workers

Run 4 worker threads that call a fake payer API limited to 10 calls per 0.1 s (shared token bucket protected by a lock). Process 25 claims and show the
total time is at least ~0.2 s, proving the limit was respected.

```python
import threading
import time
from concurrent.futures import ThreadPoolExecutor

class Limiter:
    def __init__(self, rate, period):
        self.rate, self.period, self.lock, self.calls = rate, period, threading.Lock(), []

    def wait(self):
        while True:
            with self.lock:
                now = time.monotonic()
                self.calls = [t for t in self.calls if now - t < self.period]
                if len(self.calls) < self.rate:
                    self.calls.append(now)
                    return
                sleep = self.period - (now - self.calls[0])
            time.sleep(sleep)

limiter = Limiter(10, 0.1)

def submit(claim_id):
    limiter.wait()
    return claim_id

t0 = time.perf_counter()
with ThreadPoolExecutor(4) as pool:
    out = list(pool.map(submit, range(25)))
print(len(out), time.perf_counter() - t0 >= 0.19)
```

Output:

```text
25 True
```

### THR-A11 · Testing threaded code

Write a deterministic test for a thread-safe `Ledger.post(amount)` by hammering it from 8 threads with known amounts and asserting the final balance;
run it 5 times to catch flakiness.

```python
import threading

class Ledger:
    def __init__(self):
        self.balance, self.lock = 0, threading.Lock()

    def post(self, cents):
        with self.lock:
            self.balance += cents

def test_once():
    ledger = Ledger()
    amounts = [i % 50 + 1 for i in range(2000)]
    ts = [threading.Thread(target=lambda part=amounts[k::8]: [ledger.post(a) for a in part]) for k in range(8)]
    for t in ts:
        t.start()
    for t in ts:
        t.join()
    return ledger.balance == sum(amounts)

print([test_once() for _ in range(5)])
```

Output:

```text
[True, True, True, True, True]
```

### THR-A12 · Choosing the right tool

For three workloads — (a) downloading 20 lab PDFs (I/O), (b) computing risk scores with heavy math (CPU), (c) 10,000 small DB lookups (I/O, many
small) — write a function `recommend(workload)` returning threads / processes / asyncio with a one-line reason, and print the table.

```python
def recommend(kind, count):
    if kind == "cpu":
        return "processes", "CPU-bound work needs multiple cores; the GIL blocks threads"
    if count > 1000:
        return "asyncio", "very many small I/O waits are cheapest as coroutines"
    return "threads", "a modest number of blocking I/O calls overlaps well in threads"

for name, kind, count in (("download lab PDFs", "io", 20), ("risk score math", "cpu", 8), ("DB lookups", "io", 10_000)):
    print(f"{name:18}", *recommend(kind, count), sep=" | ")
```

Output:

```text
download lab PDFs  | threads | a modest number of blocking I/O calls overlaps well in threads
risk score math    | processes | CPU-bound work needs multiple cores; the GIL blocks threads
DB lookups         | asyncio | very many small I/O waits are cheapest as coroutines
```

### THR-A13 · Shared memory between processes

Share a counter between processes safely with `multiprocessing.Value` + its lock, incrementing from 4 processes (worker defined in a module file).

```python
import sys
import importlib
import multiprocessing as mp
import os
with open("mp_work.py", "w") as f:
    f.write("def add(counter, n):\n    for _ in range(n):\n        with counter.get_lock():\n            counter.value += 1\n")
sys.path.insert(0, os.getcwd())
importlib.invalidate_caches()
import mp_work
counter = mp.Value("i", 0)
procs = [mp.Process(target=mp_work.add, args=(counter, 1000)) for _ in range(4)]
for p in procs:
    p.start()
for p in procs:
    p.join()
print(counter.value)
```

Output:

```text
4000
```

### THR-A14 · Graceful shutdown

Run worker threads consuming a queue of claims; on "shutdown" stop accepting new items, finish the ones in progress, and report processed vs left in
queue. Use an Event and `queue.get(timeout=...)`.

```python
import queue
import threading
import time
q, accepting, stop, processed, lock = queue.Queue(), threading.Event(), threading.Event(), [], threading.Lock()
accepting.set()
for i in range(200):
    q.put(i)

def worker():
    while not stop.is_set():
        try:
            item = q.get(timeout=0.005)
        except queue.Empty:
            continue
        time.sleep(0.001)
        with lock:
            processed.append(item)

ts = [threading.Thread(target=worker) for _ in range(3)]
for t in ts:
    t.start()
time.sleep(0.02)
accepting.clear()
stop.set()
for t in ts:
    t.join()
print(len(processed) + q.qsize() == 200, 0 < len(processed) < 200)
```

Output:

```text
True True
```

### THR-A15 · Thread-safe singleton

Implement a lazily-initialised, thread-safe singleton `ConfigRegistry.instance()` with double-checked locking; create it from 10 threads at once and
show `__init__` ran exactly once.

```python
import threading
import time
inits = []

class ConfigRegistry:
    _instance, _lock = None, threading.Lock()

    def __init__(self):
        inits.append(1)
        time.sleep(0.01)
        self.settings = {"er_wait_limit": 45}

    @classmethod
    def instance(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = cls()
        return cls._instance

got = []
ts = [threading.Thread(target=lambda: got.append(ConfigRegistry.instance())) for _ in range(10)]
for t in ts:
    t.start()
for t in ts:
    t.join()
print(len(inits), len({id(x) for x in got}))
```

Output:

```text
1 1
```
