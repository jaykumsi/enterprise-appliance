# 45 · Multithreading and Parallelism

[All topics](README.md) · [Practice data](DATA_GUIDE.md) · Study material: [python-libraries/multithreading](https://github.com/tinitiateprime/python/tree/main/python-libraries/multithreading)

Subtopics: the threading module, creating threads (functions and Thread subclasses), dynamic numbers of threads, thread communication (Queue, Event), contention and race conditions, Locks and Semaphores, and the sequential vs parallel "billion counter" (the GIL: threads help I/O-bound work, processes help CPU-bound work).

Sleeps are a few milliseconds so answers run quickly. Thread timing varies between runs, so answers print stable facts (counts, sorted results, comparisons) rather than exact interleavings.

Put `amerimed.py` in the same folder as your answer file and start with `from amerimed import *` whenever a question uses PATIENTS, ENCOUNTERS, CLAIMS or the other practice data.

## Beginner

### THR-B01 · Creating a thread

Start a thread that runs `print_census("ICU")` with `threading.Thread(target=..., args=...)`, then `join()` it.

### THR-B02 · Multiple threads

Start one thread per ward (`ICU`, `ER`, `Ward`) that appends a message to a shared list; join all and print the sorted list.

### THR-B03 · Thread names

Give threads names (`name="worker-1"`) and print `threading.current_thread().name` inside each.

### THR-B04 · Thread subclass

Subclass `threading.Thread` as `LabFetcher(test)` overriding `run()` to store a result in `self.result`. Start two and print their results.

### THR-B05 · I/O-bound speedup

Simulate 5 slow API calls (`time.sleep(0.05)` each). Time them sequentially and with 5 threads; show the threaded version is much faster.

### THR-B06 · is_alive and join timeout

Start a thread that sleeps 0.1 s; check `is_alive()` immediately, call `join(timeout=0.01)`, check again, then join fully.

### THR-B07 · Daemon threads

Create a daemon thread (`daemon=True`) for a background heartbeat and explain in a comment what happens to daemon threads when the program exits.

### THR-B08 · Passing arguments

Start threads with both positional `args` and keyword `kwargs` to "send reminders" to patients with different channels.

### THR-B09 · Thread count

Print `threading.active_count()` before, during (with 3 sleeping threads) and after the threads finish.

### THR-B10 · ThreadPoolExecutor

Use `concurrent.futures.ThreadPoolExecutor(max_workers=3)` with `map` to fetch the names of patients 101-106 (simulated delay); print in order.

### THR-B11 · submit and futures

Use `pool.submit` to start 3 tasks, keep the `Future` objects and print each result with `future.result()`.

### THR-B12 · Exceptions in threads

Show that an exception inside a plain `Thread` does not reach the main thread (it is printed by `threading.excepthook`); with a Future,
`result()` re-raises it. Use a custom excepthook to capture the message.

### THR-B13 · Shared data

Several threads each process a slice of ENCOUNTERS and write their partial totals into a list at their own index (no shared counter). Sum the parts.

### THR-B14 · Thread identity

Print `threading.get_ident()` / `threading.get_native_id()` inside two threads and show they differ from the main thread's.

### THR-B15 · Timer

Use `threading.Timer(0.02, fn)` to schedule a medication reminder, and cancel a second timer before it fires.

## Intermediate

### THR-I01 · Race condition

Show a race: 4 threads each increment a shared counter 100,000 times with `counter += 1` using a deliberately slow read-modify-write
(read, `time.sleep(0)`, write) for 200 iterations. Show lost updates, then fix with a `Lock`.

### THR-I02 · Lock as context manager

Protect a shared bed allocation dict with a Lock so two threads can never assign the same bed. Assign 6 patients to 6 beds from 3 threads.

### THR-I03 · Semaphore

Allow at most 2 threads to use the "MRI scanner" at a time with `threading.Semaphore(2)`; record the peak concurrent usage with 6 patients.

### THR-I04 · Queue communication

Producer/consumer with `queue.Queue`: one producer puts ENCOUNTERS, two consumers take them and record handled ids. Use `None` sentinels to stop
consumers.

### THR-I05 · Event

Use `threading.Event` to start 3 nurse threads at the same moment ("shift start"), and another Event to tell them to stop rounds.

### THR-I06 · Dynamic threads

Decide the number of threads at runtime from the amount of work (one thread per 3 encounters, at least 1, at most 4) and split the work evenly.

### THR-I07 · as_completed

Use `concurrent.futures.as_completed` to handle results as soon as each simulated lab finishes (different delays), mapping futures back to tests.

### THR-I08 · Thread-safe counters

Implement a `SafeCounter` class with a Lock and `increment(key)`, `snapshot()` methods; count encounter types from 3 threads.

### THR-I09 · RLock

Show why a re-entrant lock is needed when a locked method calls another locked method on the same object: use `RLock` for `Ward.admit` that calls
`Ward.has_space`.

### THR-I10 · Condition

Use `threading.Condition` so a "pharmacist" thread waits until at least 3 prescriptions are queued, then processes them as a batch.

### THR-I11 · Thread-local data

Use `threading.local()` to give each worker thread its own "current user" so a shared audit function logs the right user.

### THR-I12 · Barrier

Use `threading.Barrier(3)` so 3 data-loading threads (patients, encounters, claims) all finish loading before any starts the join step.

### THR-I13 · Timeouts on locks

Try to acquire a lock that another thread holds with `lock.acquire(timeout=0.01)`; report that the chart is busy instead of waiting forever.

### THR-I14 · Queue with timeout

Consumers poll a Queue with `get(timeout=0.01)`, handling `queue.Empty` to check a stop flag, so they can shut down even when no work arrives.

### THR-I15 · Threads and the GIL

Show that threads don't speed up CPU-bound work in CPython: count to 2,000,000 in one thread vs split across 4 threads. Print whether threading was
NOT significantly faster.

## Advanced

### THR-A01 · Processes for CPU-bound work

Use `ProcessPoolExecutor` to split a CPU-bound task (sum of squares up to 4,000,000) into 4 chunks across processes and compare with a single process.
The worker function must be importable (define it in a module file).

### THR-A02 · Deadlock

Create a deadlock-prone scenario (two threads locking `chart_lock` and `billing_lock` in opposite order) but detect it with `acquire(timeout=...)`, then
fix it with a consistent lock ordering.

### THR-A03 · Bounded worker pool

Implement your own worker pool class with N threads and a bounded queue (`maxsize`), a `submit(fn, *args)` returning a simple future-like object
(Event + result/exception), and `shutdown()`. Use it to price all encounters.

### THR-A04 · Billion counter, scaled down

Reproduce the course's "billion counter" idea at a safe scale (40 million split into chunks): sequential, threaded (4 threads) and multiprocessing
(4 processes) implementations. Print which approaches beat sequential.

### THR-A05 · Contention scenario

Simulate the "contention" scenario from the course: 5 threads each update a shared dict of bed counts 1,000 times with check-then-act logic
(`if free > 0: free -= 1`). Without a lock beds can go negative; with a lock they never do. Use `sys.setswitchinterval(1e-6)` to provoke switches.

### THR-A06 · Read-write lock

Implement a readers-writer lock (many concurrent readers OR one writer) with a Condition, and use it for a patient registry where reads are frequent
and writes rare. Show readers overlap but writers are exclusive.

### THR-A07 · Pipeline with threads

Build a 3-stage threaded pipeline (parse -> enrich with provider name -> write) connected by queues, one thread per stage, with sentinels for shutdown.
Verify all encounters arrive enriched and in order.

### THR-A08 · Cancellation and timeouts

Run several slow tasks in a ThreadPoolExecutor, wait at most 0.05 s with `concurrent.futures.wait(timeout=...)`, cancel those not started, and signal
running ones to stop via an Event. Report done/cancelled/stopped counts.

### THR-A09 · Thread-safe cache

Implement a thread-safe memoizing cache that computes each key only once even if many threads request it simultaneously (per-key locks / futures).
Request patient risk scores from 10 threads.

### THR-A10 · Rate-limited workers

Run 4 worker threads that call a fake payer API limited to 10 calls per 0.1 s (shared token bucket protected by a lock). Process 25 claims and show the
total time is at least ~0.2 s, proving the limit was respected.

### THR-A11 · Testing threaded code

Write a deterministic test for a thread-safe `Ledger.post(amount)` by hammering it from 8 threads with known amounts and asserting the final balance;
run it 5 times to catch flakiness.

### THR-A12 · Choosing the right tool

For three workloads — (a) downloading 20 lab PDFs (I/O), (b) computing risk scores with heavy math (CPU), (c) 10,000 small DB lookups (I/O, many
small) — write a function `recommend(workload)` returning threads / processes / asyncio with a one-line reason, and print the table.

### THR-A13 · Shared memory between processes

Share a counter between processes safely with `multiprocessing.Value` + its lock, incrementing from 4 processes (worker defined in a module file).

### THR-A14 · Graceful shutdown

Run worker threads consuming a queue of claims; on "shutdown" stop accepting new items, finish the ones in progress, and report processed vs left in
queue. Use an Event and `queue.get(timeout=...)`.

### THR-A15 · Thread-safe singleton

Implement a lazily-initialised, thread-safe singleton `ConfigRegistry.instance()` with double-checked locking; create it from 10 threads at once and
show `__init__` ran exactly once.

## Expert

Expert questions are job-ready challenges: each one combines several ideas, has traps in the data and ends with **acceptance checks**. Paste the checks under your answer and run it: if every `assert` passes, your answer is correct.

### THR-E01 · Contention and race conditions (prove the race, then fix it)

A ward bed counter is updated by many threads with `beds -= 1`. Make the race **visible and reproducible**: write
`unsafe_admit()` that reads the count, calls `time.sleep(0)` (forcing a thread switch) and writes it back, run 8 threads x
200 admissions and show beds go missing. Then fix it three ways and prove each is correct: a `threading.Lock`, a
`queue.Queue` of bed tokens, and `itertools.count` (atomic `next()` in CPython). Report the final counts.

Acceptance checks:

```python
r = race_demo(threads=8, per_thread=200, beds=5000)
assert r["unsafe"] > 5000 - 8 * 200          # some decrements were lost
assert r["lock"] == r["queue"] == r["counter"] == 5000 - 8 * 200
```

### THR-E02 · Thread communication (worker pool with Queue, results and errors)

Without `concurrent.futures`, build a `WorkerPool(n)` from `threading.Thread` + `queue.Queue`: `submit(fn, *args)`
returns a ticket number, workers put `(ticket, result)` or `(ticket, exception)` on a results queue, `shutdown()` sends
one sentinel per worker and joins them, and `results()` returns results ordered by ticket, re-raising nothing but
returning exceptions as values. Price every claim with 4 workers, where `price(claim)` returns `(claim_id, billed - paid)` rounded to cents and
raises `ValueError` when `billed` is missing.

Acceptance checks:

```python
from amerimed import CLAIMS
pool = WorkerPool(4)
tickets = [pool.submit(price, c) for c in CLAIMS + [{"claim_id": "BAD"}]]
pool.shutdown()
res = pool.results()
assert len(res) == 9 and res[0] == ("C-5001", 36.0) and isinstance(res[-1], ValueError)
assert pool.alive() == 0
```

### THR-E03 · Locks and semaphores (deadlock and lock ordering)

Two threads transfer patients between wards, each locking the source ward then the destination. Thread A moves ICU->ER
while thread B moves ER->ICU at the same time: a classic **deadlock**. Reproduce it safely (use
`lock.acquire(timeout=0.5)` so the demo cannot hang, and report that a deadlock was detected), then fix it by always
acquiring locks in a global order (sorted by ward name) and show 1,000 random transfers finish with the total patient
count unchanged.

Acceptance checks:

```python
assert deadlock_demo() == "deadlock detected"
totals = ordered_transfers(1000)
assert totals["before"] == totals["after"] == 30 and totals["errors"] == 0
```

### THR-E04 · The GIL (threads vs processes for CPU and I/O work)

Measure the GIL's effect. CPU task: count primes below 60,000 (pure Python) 4 times. I/O task: 4 simulated network
calls (`time.sleep(0.2)`). Run each sequentially, with 4 threads and with 4 processes (`ProcessPoolExecutor`), and
report the times. Assert what the GIL predicts: threads speed up I/O but **not** CPU work; processes speed up CPU work.
(Process start-up costs time, so use a CPU task big enough. If Python runs free-threaded, report it with
`sys._is_gil_enabled()` and skip the CPU-thread assertion.)

Acceptance checks:

```python
t = gil_benchmark()
assert t["io"]["threads"] < t["io"]["sequential"] / 2
assert t["cpu"]["processes"] < t["cpu"]["sequential"] * 0.8
assert not t["gil"] or t["cpu"]["threads"] > t["cpu"]["sequential"] * 0.7
```

### THR-E05 · Thread-safe caching (double-checked loading and thread-local state)

Many request threads ask for the same payer fee schedule. Loading it is slow (0.1 s) and must happen **once per payer**
even if 10 threads ask at the same moment. Write `FeeScheduleCache.get(payer)` with a per-key lock (a dict of locks
guarded by one lock) and double-checked loading, so different payers load in parallel but the same payer loads once.
Also keep a per-thread request id in `threading.local()` and prove threads never see each other's id.
`slow_load(payer)` sleeps 0.1 s and counts calls in a `Counter` named `loads`; `hammer(cache, payers, threads)` starts
`threads` threads per payer behind a `Barrier` and returns the elapsed seconds and whether every thread kept its id.

Acceptance checks:

```python
cache = FeeScheduleCache(load=slow_load)
r = hammer(cache, payers=["Medicare", "Aetna"], threads=10)
assert loads == {"Medicare": 1, "Aetna": 1} and r["seconds"] < 0.35 and r["ids_ok"]
```
