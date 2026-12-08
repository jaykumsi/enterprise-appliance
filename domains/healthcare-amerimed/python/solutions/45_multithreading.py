import sys; sys.path.insert(0, __file__.rsplit("solutions", 1)[0])  # noqa: E702
from bank import Topic, B, I, A, E

T = Topic("THR", "45 · Multithreading and Parallelism", "python-libraries/multithreading",
          "Subtopics: the threading module, creating threads (functions and Thread subclasses), dynamic numbers of threads, "
          "thread communication (Queue, Event), contention and race conditions, Locks and Semaphores, and the "
          "sequential vs parallel \"billion counter\" (the GIL: threads help I/O-bound work, processes help CPU-bound work).\n\n"
          "Sleeps are a few milliseconds so answers run quickly. Thread timing varies between runs, so answers print stable "
          "facts (counts, sorted results, comparisons) rather than exact interleavings.")

# ---------------- Beginner ----------------
@T.q(B, "Creating a thread", """
Start a thread that runs `print_census("ICU")` with `threading.Thread(target=..., args=...)`, then `join()` it.""")
def _():
    import threading

    def print_census(ward):
        print(f"census for {ward}: 5 patients")

    t = threading.Thread(target=print_census, args=("ICU",))
    t.start()
    t.join()
    print("main thread continues")

@T.q(B, "Multiple threads", """
Start one thread per ward (`ICU`, `ER`, `Ward`) that appends a message to a shared list; join all and print the sorted list.""")
def _():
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

@T.q(B, "Thread names", """
Give threads names (`name="worker-1"`) and print `threading.current_thread().name` inside each.""")
def _():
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

@T.q(B, "Thread subclass", """
Subclass `threading.Thread` as `LabFetcher(test)` overriding `run()` to store a result in `self.result`. Start two and print their results.""")
def _():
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

@T.q(B, "I/O-bound speedup", """
Simulate 5 slow API calls (`time.sleep(0.05)` each). Time them sequentially and with 5 threads; show the threaded version is much faster.""")
def _():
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

@T.q(B, "is_alive and join timeout", """
Start a thread that sleeps 0.1 s; check `is_alive()` immediately, call `join(timeout=0.01)`, check again, then join fully.""")
def _():
    import threading
    import time
    t = threading.Thread(target=time.sleep, args=(0.1,))
    t.start()
    print(t.is_alive())
    t.join(timeout=0.01)
    print(t.is_alive())
    t.join()
    print(t.is_alive())

@T.q(B, "Daemon threads", """
Create a daemon thread (`daemon=True`) for a background heartbeat and explain in a comment what happens to daemon threads when the program exits.""")
def _():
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

@T.q(B, "Passing arguments", """
Start threads with both positional `args` and keyword `kwargs` to "send reminders" to patients with different channels.""")
def _():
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

@T.q(B, "Thread count", """
Print `threading.active_count()` before, during (with 3 sleeping threads) and after the threads finish.""")
def _():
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

@T.q(B, "ThreadPoolExecutor", """
Use `concurrent.futures.ThreadPoolExecutor(max_workers=3)` with `map` to fetch the names of patients 101-106 (simulated delay); print in order.""")
def _():
    import time
    from concurrent.futures import ThreadPoolExecutor
    from amerimed import PATIENTS
    names = {p["patient_id"]: p["name"] for p in PATIENTS}

    def fetch(pid):
        time.sleep(0.01)
        return names[pid]

    with ThreadPoolExecutor(max_workers=3) as pool:
        print(list(pool.map(fetch, range(101, 107))))

@T.q(B, "submit and futures", """
Use `pool.submit` to start 3 tasks, keep the `Future` objects and print each result with `future.result()`.""")
def _():
    from concurrent.futures import ThreadPoolExecutor

    def copay(charge):
        return round(charge * 0.2, 2)

    with ThreadPoolExecutor(3) as pool:
        futures = [pool.submit(copay, c) for c in (180, 5400, 1250.5)]
        print([f.result() for f in futures])

@T.q(B, "Exceptions in threads", """
Show that an exception inside a plain `Thread` does not reach the main thread (it is printed by `threading.excepthook`); with a Future,
`result()` re-raises it. Use a custom excepthook to capture the message.""")
def _():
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

@T.q(B, "Shared data", """
Several threads each process a slice of ENCOUNTERS and write their partial totals into a list at their own index (no shared counter). Sum the parts.""")
def _():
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

@T.q(B, "Thread identity", """
Print `threading.get_ident()` / `threading.get_native_id()` inside two threads and show they differ from the main thread's.""")
def _():
    import threading
    ids = []
    t = [threading.Thread(target=lambda: ids.append(threading.get_ident())) for _ in range(2)]
    for x in t:
        x.start()
    for x in t:
        x.join()
    print(len(set(ids)) == 2, threading.get_ident() not in ids)

@T.q(B, "Timer", """
Use `threading.Timer(0.02, fn)` to schedule a medication reminder, and cancel a second timer before it fires.""")
def _():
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

# ---------------- Intermediate ----------------
@T.q(I, "Race condition", """
Show a race: 4 threads each increment a shared counter 100,000 times with `counter += 1` using a deliberately slow read-modify-write
(read, `time.sleep(0)`, write) for 200 iterations. Show lost updates, then fix with a `Lock`.""")
def _():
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

@T.q(I, "Lock as context manager", """
Protect a shared bed allocation dict with a Lock so two threads can never assign the same bed. Assign 6 patients to 6 beds from 3 threads.""")
def _():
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

@T.q(I, "Semaphore", """
Allow at most 2 threads to use the "MRI scanner" at a time with `threading.Semaphore(2)`; record the peak concurrent usage with 6 patients.""")
def _():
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

@T.q(I, "Queue communication", """
Producer/consumer with `queue.Queue`: one producer puts ENCOUNTERS, two consumers take them and record handled ids. Use `None` sentinels to stop
consumers.""")
def _():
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

@T.q(I, "Event", """
Use `threading.Event` to start 3 nurse threads at the same moment ("shift start"), and another Event to tell them to stop rounds.""")
def _():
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

@T.q(I, "Dynamic threads", """
Decide the number of threads at runtime from the amount of work (one thread per 3 encounters, at least 1, at most 4) and split the work evenly.""")
def _():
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

@T.q(I, "as_completed", """
Use `concurrent.futures.as_completed` to handle results as soon as each simulated lab finishes (different delays), mapping futures back to tests.""")
def _():
    import time
    from concurrent.futures import ThreadPoolExecutor, as_completed

    def lab(test, delay):
        time.sleep(delay)
        return test

    with ThreadPoolExecutor(3) as pool:
        futures = {pool.submit(lab, t, d): t for t, d in (("CBC", 0.03), ("A1C", 0.01), ("BMP", 0.02))}
        print([futures[f] for f in as_completed(futures)])

@T.q(I, "Thread-safe counters", """
Implement a `SafeCounter` class with a Lock and `increment(key)`, `snapshot()` methods; count encounter types from 3 threads.""")
def _():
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

@T.q(I, "RLock", """
Show why a re-entrant lock is needed when a locked method calls another locked method on the same object: use `RLock` for `Ward.admit` that calls
`Ward.has_space`.""")
def _():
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

@T.q(I, "Condition", """
Use `threading.Condition` so a "pharmacist" thread waits until at least 3 prescriptions are queued, then processes them as a batch.""")
def _():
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

@T.q(I, "Thread-local data", """
Use `threading.local()` to give each worker thread its own "current user" so a shared audit function logs the right user.""")
def _():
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

@T.q(I, "Barrier", """
Use `threading.Barrier(3)` so 3 data-loading threads (patients, encounters, claims) all finish loading before any starts the join step.""")
def _():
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

@T.q(I, "Timeouts on locks", """
Try to acquire a lock that another thread holds with `lock.acquire(timeout=0.01)`; report that the chart is busy instead of waiting forever.""")
def _():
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

@T.q(I, "Queue with timeout", """
Consumers poll a Queue with `get(timeout=0.01)`, handling `queue.Empty` to check a stop flag, so they can shut down even when no work arrives.""")
def _():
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

@T.q(I, "Threads and the GIL", """
Show that threads don't speed up CPU-bound work in CPython: count to 2,000,000 in one thread vs split across 4 threads. Print whether threading was
NOT significantly faster.""")
def _():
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

# ---------------- Advanced ----------------
@T.q(A, "Processes for CPU-bound work", """
Use `ProcessPoolExecutor` to split a CPU-bound task (sum of squares up to 4,000,000) into 4 chunks across processes and compare with a single process.
The worker function must be importable (define it in a module file).""")
def _():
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

@T.q(A, "Deadlock", """
Create a deadlock-prone scenario (two threads locking `chart_lock` and `billing_lock` in opposite order) but detect it with `acquire(timeout=...)`, then
fix it with a consistent lock ordering.""")
def _():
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

@T.q(A, "Bounded worker pool", """
Implement your own worker pool class with N threads and a bounded queue (`maxsize`), a `submit(fn, *args)` returning a simple future-like object
(Event + result/exception), and `shutdown()`. Use it to price all encounters.""")
def _():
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

@T.q(A, "Billion counter, scaled down", """
Reproduce the course's "billion counter" idea at a safe scale (40 million split into chunks): sequential, threaded (4 threads) and multiprocessing
(4 processes) implementations. Print which approaches beat sequential.""")
def _():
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

@T.q(A, "Contention scenario", """
Simulate the "contention" scenario from the course: 5 threads each update a shared dict of bed counts 1,000 times with check-then-act logic
(`if free > 0: free -= 1`). Without a lock beds can go negative; with a lock they never do. Use `sys.setswitchinterval(1e-6)` to provoke switches.""")
def _():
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

@T.q(A, "Read-write lock", """
Implement a readers-writer lock (many concurrent readers OR one writer) with a Condition, and use it for a patient registry where reads are frequent
and writes rare. Show readers overlap but writers are exclusive.""")
def _():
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

@T.q(A, "Pipeline with threads", """
Build a 3-stage threaded pipeline (parse -> enrich with provider name -> write) connected by queues, one thread per stage, with sentinels for shutdown.
Verify all encounters arrive enriched and in order.""")
def _():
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

@T.q(A, "Cancellation and timeouts", """
Run several slow tasks in a ThreadPoolExecutor, wait at most 0.05 s with `concurrent.futures.wait(timeout=...)`, cancel those not started, and signal
running ones to stop via an Event. Report done/cancelled/stopped counts.""")
def _():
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

@T.q(A, "Thread-safe cache", """
Implement a thread-safe memoizing cache that computes each key only once even if many threads request it simultaneously (per-key locks / futures).
Request patient risk scores from 10 threads.""")
def _():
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

@T.q(A, "Rate-limited workers", """
Run 4 worker threads that call a fake payer API limited to 10 calls per 0.1 s (shared token bucket protected by a lock). Process 25 claims and show the
total time is at least ~0.2 s, proving the limit was respected.""")
def _():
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

@T.q(A, "Testing threaded code", """
Write a deterministic test for a thread-safe `Ledger.post(amount)` by hammering it from 8 threads with known amounts and asserting the final balance;
run it 5 times to catch flakiness.""")
def _():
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

@T.q(A, "Choosing the right tool", """
For three workloads — (a) downloading 20 lab PDFs (I/O), (b) computing risk scores with heavy math (CPU), (c) 10,000 small DB lookups (I/O, many
small) — write a function `recommend(workload)` returning threads / processes / asyncio with a one-line reason, and print the table.""")
def _():
    def recommend(kind, count):
        if kind == "cpu":
            return "processes", "CPU-bound work needs multiple cores; the GIL blocks threads"
        if count > 1000:
            return "asyncio", "very many small I/O waits are cheapest as coroutines"
        return "threads", "a modest number of blocking I/O calls overlaps well in threads"

    for name, kind, count in (("download lab PDFs", "io", 20), ("risk score math", "cpu", 8), ("DB lookups", "io", 10_000)):
        print(f"{name:18}", *recommend(kind, count), sep=" | ")

@T.q(A, "Shared memory between processes", """
Share a counter between processes safely with `multiprocessing.Value` + its lock, incrementing from 4 processes (worker defined in a module file).""")
def _():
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

@T.q(A, "Graceful shutdown", """
Run worker threads consuming a queue of claims; on "shutdown" stop accepting new items, finish the ones in progress, and report processed vs left in
queue. Use an Event and `queue.get(timeout=...)`.""")
def _():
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

@T.q(A, "Thread-safe singleton", """
Implement a lazily-initialised, thread-safe singleton `ConfigRegistry.instance()` with double-checked locking; create it from 10 threads at once and
show `__init__` ran exactly once.""")
def _():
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


# ---------------- Expert ----------------
@T.q(E, "Contention and race conditions (prove the race, then fix it)", """
A ward bed counter is updated by many threads with `beds -= 1`. Make the race **visible and reproducible**: write
`unsafe_admit()` that reads the count, calls `time.sleep(0)` (forcing a thread switch) and writes it back, run 8 threads x
200 admissions and show beds go missing. Then fix it three ways and prove each is correct: a `threading.Lock`, a
`queue.Queue` of bed tokens, and `itertools.count` (atomic `next()` in CPython). Report the final counts.

Acceptance checks:

```python
r = race_demo(threads=8, per_thread=200, beds=5000)
assert r["unsafe"] > 5000 - 8 * 200          # some decrements were lost
assert r["lock"] == r["queue"] == r["counter"] == 5000 - 8 * 200
```""")
def _():
    import itertools
    import queue
    import threading
    import time

    def run_threads(target, threads, per_thread):
        ts = [threading.Thread(target=lambda: [target() for _ in range(per_thread)]) for _ in range(threads)]
        for t in ts:
            t.start()
        for t in ts:
            t.join()

    def race_demo(threads, per_thread, beds):
        state = {"beds": beds}

        def unsafe_admit():
            current = state["beds"]
            time.sleep(0)  # a thread switch here loses updates
            state["beds"] = current - 1

        run_threads(unsafe_admit, threads, per_thread)
        unsafe = state["beds"]

        state["beds"], lock = beds, threading.Lock()

        def locked_admit():
            with lock:
                current = state["beds"]
                time.sleep(0)
                state["beds"] = current - 1

        run_threads(locked_admit, threads, per_thread)
        locked = state["beds"]

        tokens = queue.Queue()
        for i in range(beds):
            tokens.put(i)
        run_threads(lambda: tokens.get_nowait(), threads, per_thread)

        taken = itertools.count()
        run_threads(lambda: next(taken), threads, per_thread)
        return {"unsafe": unsafe, "lock": locked, "queue": tokens.qsize(), "counter": beds - next(taken)}

    r = race_demo(threads=8, per_thread=200, beds=5000)
    print(r)
    assert r["unsafe"] > 5000 - 8 * 200
    assert r["lock"] == r["queue"] == r["counter"] == 5000 - 8 * 200


@T.q(E, "Thread communication (worker pool with Queue, results and errors)", """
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
```""")
def _():
    import queue
    import threading
    from amerimed import CLAIMS

    class WorkerPool:
        _STOP = object()

        def __init__(self, n):
            self.tasks, self.out = queue.Queue(), queue.Queue()
            self.next_ticket = 0
            self.threads = [threading.Thread(target=self._work, daemon=True) for _ in range(n)]
            for t in self.threads:
                t.start()

        def _work(self):
            while (item := self.tasks.get()) is not self._STOP:
                ticket, fn, args = item
                try:
                    self.out.put((ticket, fn(*args)))
                except Exception as e:  # report, don't kill the worker
                    self.out.put((ticket, e))

        def submit(self, fn, *args):
            ticket = self.next_ticket
            self.next_ticket += 1
            self.tasks.put((ticket, fn, args))
            return ticket

        def shutdown(self):
            for _ in self.threads:
                self.tasks.put(self._STOP)
            for t in self.threads:
                t.join()

        def alive(self):
            return sum(t.is_alive() for t in self.threads)

        def results(self):
            items = []
            while not self.out.empty():
                items.append(self.out.get())
            return [value for _, value in sorted(items, key=lambda x: x[0])]

    def price(claim):
        if "billed" not in claim:
            raise ValueError(f"claim {claim['claim_id']} has no amount")
        return claim["claim_id"], round(claim["billed"] - claim["paid"], 2)

    pool = WorkerPool(4)
    tickets = [pool.submit(price, c) for c in CLAIMS + [{"claim_id": "BAD"}]]
    pool.shutdown()
    res = pool.results()
    print(res)
    assert len(res) == 9 and res[0] == ("C-5001", 36.0) and isinstance(res[-1], ValueError)
    assert pool.alive() == 0 and tickets == list(range(9))


@T.q(E, "Locks and semaphores (deadlock and lock ordering)", """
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
```""")
def _():
    import random
    import threading
    import time

    class Ward:
        def __init__(self, name, patients):
            self.name, self.patients, self.lock = name, patients, threading.Lock()

    def deadlock_demo():
        icu, er = Ward("ICU", 10), Ward("ER", 10)
        barrier, outcome = threading.Barrier(2), []

        def move(src, dst):
            with src.lock:
                barrier.wait()  # both threads now hold their first lock
                if dst.lock.acquire(timeout=0.5):
                    dst.lock.release()
                else:
                    outcome.append("timeout")

        a = threading.Thread(target=move, args=(icu, er))
        b = threading.Thread(target=move, args=(er, icu))
        a.start(), b.start(), a.join(), b.join()
        return "deadlock detected" if outcome else "no deadlock"

    def ordered_transfers(n, seed=1):
        wards = [Ward(name, 10) for name in ("ER", "ICU", "Peds")]
        before, errors, rnd = sum(w.patients for w in wards), [], random.Random(seed)
        jobs = [rnd.sample(wards, 2) for _ in range(n)]

        def transfer(src, dst):
            first, second = sorted((src, dst), key=lambda w: w.name)  # one global order: no cycles
            with first.lock, second.lock:
                if src.patients > 0:
                    src.patients -= 1
                    time.sleep(0)
                    dst.patients += 1

        def worker(chunk):
            try:
                for src, dst in chunk:
                    transfer(src, dst)
            except Exception as e:
                errors.append(e)

        threads = [threading.Thread(target=worker, args=(jobs[i::4],)) for i in range(4)]
        for t in threads:
            t.start()
        for t in threads:
            t.join(timeout=10)
        return {"before": before, "after": sum(w.patients for w in wards), "errors": len(errors)}

    print(deadlock_demo())
    assert deadlock_demo() == "deadlock detected"
    totals = ordered_transfers(1000)
    print(totals)
    assert totals["before"] == totals["after"] == 30 and totals["errors"] == 0


@T.q(E, "The GIL (threads vs processes for CPU and I/O work)", """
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
```""", note="The CPU-bound process timing depends on the machine having at least 2 free cores.")
def _():
    import os
    import subprocess
    import sys
    import textwrap
    from pathlib import Path

    # ProcessPoolExecutor needs importable functions, so the benchmark runs as its own script
    Path("gil_bench.py").write_text(textwrap.dedent('''
        import json, sys, time
        from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor

        def count_primes(n):
            return sum(all(k % d for d in range(2, int(k ** 0.5) + 1)) for k in range(2, n))

        def io_call(_):
            time.sleep(0.2)

        def timed(fn):
            start = time.perf_counter(); fn(); return round(time.perf_counter() - start, 3)

        if __name__ == "__main__":
            gil = getattr(sys, "_is_gil_enabled", lambda: True)()
            work = [60_000] * 4
            out = {"gil": gil, "cpu": {}, "io": {}}
            out["cpu"]["sequential"] = timed(lambda: [count_primes(n) for n in work])
            with ThreadPoolExecutor(4) as ex:
                out["cpu"]["threads"] = timed(lambda: list(ex.map(count_primes, work)))
            with ProcessPoolExecutor(4) as ex:
                list(ex.map(count_primes, [10] * 4))  # warm up the workers
                out["cpu"]["processes"] = timed(lambda: list(ex.map(count_primes, work)))
            out["io"]["sequential"] = timed(lambda: [io_call(i) for i in range(4)])
            with ThreadPoolExecutor(4) as ex:
                out["io"]["threads"] = timed(lambda: list(ex.map(io_call, range(4))))
            print(json.dumps(out))
    '''))

    def gil_benchmark():
        import json
        r = subprocess.run([sys.executable, "gil_bench.py"], capture_output=True, text=True, timeout=300)
        return json.loads(r.stdout)

    t = gil_benchmark()
    print(t, "cores:", os.cpu_count())
    assert t["io"]["threads"] < t["io"]["sequential"] / 2
    assert t["cpu"]["processes"] < t["cpu"]["sequential"] * 0.8
    assert not t["gil"] or t["cpu"]["threads"] > t["cpu"]["sequential"] * 0.7


@T.q(E, "Thread-safe caching (double-checked loading and thread-local state)", """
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
```""")
def _():
    import threading
    import time
    from collections import Counter

    loads = Counter()

    def slow_load(payer):
        loads[payer] += 1
        time.sleep(0.1)
        return {"payer": payer, "rate": {"Medicare": 0.8, "Aetna": 0.9}.get(payer, 0.85)}

    class FeeScheduleCache:
        def __init__(self, load):
            self.load, self.data, self.locks, self.guard = load, {}, {}, threading.Lock()

        def get(self, payer):
            if payer in self.data:  # fast path, no locking
                return self.data[payer]
            with self.guard:
                lock = self.locks.setdefault(payer, threading.Lock())
            with lock:
                if payer not in self.data:  # second check: someone may have loaded it while we waited
                    self.data[payer] = self.load(payer)
            return self.data[payer]

    context = threading.local()

    def hammer(cache, payers, threads):
        start, barrier, ok = time.perf_counter(), threading.Barrier(threads * len(payers)), []

        def worker(payer, n):
            context.request_id = f"{payer}-{n}"
            barrier.wait()  # everyone asks at the same moment
            cache.get(payer)
            time.sleep(0.01)
            ok.append(context.request_id == f"{payer}-{n}")

        ts = [threading.Thread(target=worker, args=(p, n)) for p in payers for n in range(threads)]
        for t in ts:
            t.start()
        for t in ts:
            t.join()
        return {"seconds": time.perf_counter() - start, "ids_ok": all(ok) and len(ok) == len(ts)}

    cache = FeeScheduleCache(load=slow_load)
    r = hammer(cache, payers=["Medicare", "Aetna"], threads=10)
    print(dict(loads), r)
    assert loads == {"Medicare": 1, "Aetna": 1} and r["seconds"] < 0.35 and r["ids_ok"]
