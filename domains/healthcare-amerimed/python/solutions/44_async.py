import sys; sys.path.insert(0, __file__.rsplit("solutions", 1)[0])  # noqa: E702
from bank import Topic, B, I, A, E

T = Topic("ASYNC", "44 · asyncio (Asynchronous Programming)", "python-libraries/async",
          "Subtopics: coroutines, tasks, gather and wait, timeouts, async context managers, async iterators and generators, "
          "queues, synchronisation primitives (Lock, Semaphore, Event), running blocking code in executors, streams and "
          "async HTTP. Sleeps are tiny (milliseconds) so answers run fast; HTTP examples use a local asyncio server.")

# ---------------- Beginner ----------------
@T.q(B, "Coroutines", """
Write `async def greet(name)` that returns `"Hello <name>"` and run it with `asyncio.run`. Show that calling `greet("Maria")` without running it only
creates a coroutine object.""")
def _():
    import asyncio

    async def greet(name):
        return f"Hello {name}"

    coro = greet("Maria")
    print(type(coro).__name__)
    print(asyncio.run(coro))

@T.q(B, "await", """
Write `fetch_vitals(pid)` that awaits `asyncio.sleep(0.01)` (simulating I/O) and returns a reading; call it from `main()` for patient 101.""")
def _():
    import asyncio
    from amerimed import VITALS

    async def fetch_vitals(pid):
        await asyncio.sleep(0.01)
        return next(v for v in VITALS if v["patient_id"] == pid)

    async def main():
        v = await fetch_vitals(101)
        print(v["systolic"], v["diastolic"])

    asyncio.run(main())

@T.q(B, "Sequential vs concurrent", """
Fetch 3 lab results that each take 0.05 s: once sequentially (await one after another) and once concurrently with `asyncio.gather`. Show the
concurrent version takes about 0.05 s instead of 0.15 s.""")
def _():
    import asyncio
    import time

    async def lab(test):
        await asyncio.sleep(0.05)
        return test

    async def main():
        t = time.perf_counter()
        for test in ("CBC", "A1C", "BMP"):
            await lab(test)
        seq = time.perf_counter() - t
        t = time.perf_counter()
        await asyncio.gather(lab("CBC"), lab("A1C"), lab("BMP"))
        conc = time.perf_counter() - t
        print("concurrent much faster:", conc < seq * 0.6)

    asyncio.run(main())

@T.q(B, "gather results", """
Use `asyncio.gather` to fetch names for patients 101-104 concurrently (simulated I/O); results come back in the order of the arguments.""")
def _():
    import asyncio
    from amerimed import PATIENTS
    names = {p["patient_id"]: p["name"] for p in PATIENTS}

    async def get_name(pid):
        await asyncio.sleep(0.01 * (105 - pid))  # later ids finish first
        return names[pid]

    async def main():
        return await asyncio.gather(*(get_name(p) for p in range(101, 105)))

    print(asyncio.run(main()))

@T.q(B, "Tasks", """
Create tasks with `asyncio.create_task` for two background jobs (census and billing), do other work, then await both tasks.""")
def _():
    import asyncio

    async def job(name, seconds):
        await asyncio.sleep(seconds)
        return f"{name} done"

    async def main():
        census = asyncio.create_task(job("census", 0.02))
        billing = asyncio.create_task(job("billing", 0.01))
        print("tasks started, doing other work")
        print(await census, "|", await billing)

    asyncio.run(main())

@T.q(B, "Timeouts", """
Wrap a slow call (0.2 s) in `asyncio.wait_for(..., timeout=0.05)` and catch `TimeoutError`.""")
def _():
    import asyncio

    async def slow_payer():
        await asyncio.sleep(0.2)
        return "eligible"

    async def main():
        try:
            await asyncio.wait_for(slow_payer(), timeout=0.05)
        except TimeoutError:
            print("payer eligibility check timed out")

    asyncio.run(main())

@T.q(B, "asyncio.timeout", """
Use the `async with asyncio.timeout(0.05):` context manager (Python 3.11+) for the same timeout.""")
def _():
    import asyncio

    async def main():
        try:
            async with asyncio.timeout(0.05):
                await asyncio.sleep(0.2)
        except TimeoutError:
            print("timed out inside asyncio.timeout block")

    asyncio.run(main())

@T.q(B, "Exceptions in coroutines", """
Show that an exception raised inside a coroutine propagates to the `await`. Catch a `ValueError` from `parse_dose("abc")`.""")
def _():
    import asyncio

    async def parse_dose(text):
        await asyncio.sleep(0)
        return int(text)

    async def main():
        try:
            await parse_dose("abc")
        except ValueError as e:
            print("ValueError:", e)

    asyncio.run(main())

@T.q(B, "Async for", """
Write an async generator `stream_readings()` that yields 4 heart rates with a tiny sleep between them, and consume it with `async for`.""")
def _():
    import asyncio

    async def stream_readings():
        for hr in (72, 88, 104, 70):
            await asyncio.sleep(0.005)
            yield hr

    async def main():
        async for hr in stream_readings():
            print("HR", hr, "ALERT" if hr > 100 else "")

    asyncio.run(main())

@T.q(B, "Async comprehension", """
Use an async list comprehension to collect only readings above 80 from `stream_readings()`.""")
def _():
    import asyncio

    async def stream_readings():
        for hr in (72, 88, 104, 70):
            await asyncio.sleep(0)
            yield hr

    async def main():
        return [hr async for hr in stream_readings() if hr > 80]

    print(asyncio.run(main()))

@T.q(B, "Async context managers", """
Write a class with `__aenter__`/`__aexit__` (`ChartConnection`) that prints when it opens and closes, and use it with `async with`.""")
def _():
    import asyncio

    class ChartConnection:
        async def __aenter__(self):
            await asyncio.sleep(0)
            print("connection opened")
            return self

        async def __aexit__(self, *exc):
            await asyncio.sleep(0)
            print("connection closed")

        async def fetch(self, pid):
            return f"chart {pid}"

    async def main():
        async with ChartConnection() as conn:
            print(await conn.fetch(101))

    asyncio.run(main())

@T.q(B, "Don't block the loop", """
Show that `time.sleep` blocks the event loop (two tasks run back to back) while `asyncio.sleep` lets them overlap. Measure both.""")
def _():
    import asyncio
    import time

    async def blocking():
        time.sleep(0.05)

    async def nonblocking():
        await asyncio.sleep(0.05)

    async def measure(fn):
        t = time.perf_counter()
        await asyncio.gather(fn(), fn())
        return time.perf_counter() - t

    async def main():
        b, n = await measure(blocking), await measure(nonblocking)
        print("time.sleep blocked the loop:", b > n * 1.5)

    asyncio.run(main())

@T.q(B, "Running a coroutine function per item", """
Compute copays for all encounters concurrently with a coroutine `copay(e)` (simulated pricing service delay) and `gather`.""")
def _():
    import asyncio
    from amerimed import ENCOUNTERS

    async def copay(e):
        await asyncio.sleep(0.001)
        return e["encounter_id"], round((e["charge"] or 0) * 0.2, 2)

    async def main():
        return dict(await asyncio.gather(*(copay(e) for e in ENCOUNTERS)))

    print(asyncio.run(main()))

@T.q(B, "Task names and status", """
Create a named task (`name="nightly-census"`), check `task.done()` before and after awaiting, and print `task.get_name()`.""")
def _():
    import asyncio

    async def census():
        await asyncio.sleep(0.01)
        return 42

    async def main():
        t = asyncio.create_task(census(), name="nightly-census")
        print(t.get_name(), t.done())
        print(await t, t.done())

    asyncio.run(main())

@T.q(B, "Coroutine vs function", """
Use `inspect.iscoroutinefunction` to check two functions, and explain in a comment why you must `await` (or run) coroutines.""")
def _():
    import inspect

    async def fetch():
        return 1

    def compute():
        return 1

    print(inspect.iscoroutinefunction(fetch), inspect.iscoroutinefunction(compute))
    # a coroutine object does nothing until awaited; forgetting `await` silently skips the work (and Python warns)

# ---------------- Intermediate ----------------
@T.q(I, "gather with errors", """
Run 4 lookups where one raises. Use `gather(..., return_exceptions=True)` so you get all results and errors instead of losing the successful ones.""")
def _():
    import asyncio

    async def lookup(pid):
        await asyncio.sleep(0.001)
        if pid == 999:
            raise LookupError(f"patient {pid} not found")
        return pid

    async def main():
        results = await asyncio.gather(*(lookup(p) for p in (101, 999, 103, 104)), return_exceptions=True)
        print([r if not isinstance(r, Exception) else f"error: {r}" for r in results])

    asyncio.run(main())

@T.q(I, "TaskGroup", """
Use `asyncio.TaskGroup` (Python 3.11+) to run 3 tasks; when one fails, the others are cancelled and an `ExceptionGroup` is raised. Handle it with
`except*`.""")
def _():
    import asyncio
    cancelled = []

    async def work(name, delay, fail=False):
        try:
            await asyncio.sleep(delay)
            if fail:
                raise ConnectionError(f"{name} failed")
            return name
        except asyncio.CancelledError:
            cancelled.append(name)
            raise

    async def main():
        try:
            async with asyncio.TaskGroup() as tg:
                tg.create_task(work("labs", 0.05))
                tg.create_task(work("pharmacy", 0.01, fail=True))
                tg.create_task(work("imaging", 0.05))
        except* ConnectionError as eg:
            print("errors:", [str(e) for e in eg.exceptions])
        print("cancelled:", sorted(cancelled))

    asyncio.run(main())

@T.q(I, "asyncio.wait", """
Start 3 payer eligibility checks with different delays and use `asyncio.wait(..., return_when=FIRST_COMPLETED)` to act on the first answer, then
cancel the rest.""")
def _():
    import asyncio

    async def check(payer, delay):
        await asyncio.sleep(delay)
        return payer

    async def main():
        tasks = {asyncio.create_task(check(p, d)) for p, d in (("Aetna", 0.05), ("Cigna", 0.01), ("Medicare", 0.03))}
        done, pending = await asyncio.wait(tasks, return_when=asyncio.FIRST_COMPLETED)
        print("first:", [t.result() for t in done])
        for t in pending:
            t.cancel()
        await asyncio.gather(*pending, return_exceptions=True)
        print("cancelled:", sum(t.cancelled() for t in pending))

    asyncio.run(main())

@T.q(I, "as_completed", """
Process lab results as soon as each finishes with `asyncio.as_completed` and print them in completion order.""")
def _():
    import asyncio

    async def lab(test, delay):
        await asyncio.sleep(delay)
        return test

    async def main():
        for fut in asyncio.as_completed([lab("CBC", 0.03), lab("A1C", 0.01), lab("BMP", 0.02)]):
            print(await fut)

    asyncio.run(main())

@T.q(I, "Semaphore", """
Limit concurrency to 2 simultaneous "API calls" with `asyncio.Semaphore(2)` while fetching 6 patients; record the peak number running at once.""")
def _():
    import asyncio
    active = peak = 0

    async def fetch(pid, sem):
        nonlocal active, peak
        async with sem:
            active += 1
            peak = max(peak, active)
            await asyncio.sleep(0.01)
            active -= 1
            return pid

    async def main():
        sem = asyncio.Semaphore(2)
        return await asyncio.gather(*(fetch(p, sem) for p in range(101, 107)))

    print(asyncio.run(main()), "peak:", peak)

@T.q(I, "Queue (producer/consumer)", """
Use an `asyncio.Queue`: a producer puts ENCOUNTERS on the queue; 2 consumer workers process them (tiny sleep) and record which worker handled
each. Stop the workers with `queue.join()` and cancellation.""")
def _():
    import asyncio
    from amerimed import ENCOUNTERS

    async def main():
        q = asyncio.Queue()
        handled = {}

        async def worker(name):
            while True:
                e = await q.get()
                await asyncio.sleep(0.001)
                handled[e["encounter_id"]] = name
                q.task_done()

        workers = [asyncio.create_task(worker(f"w{i}")) for i in (1, 2)]
        for e in ENCOUNTERS:
            await q.put(e)
        await q.join()
        for w in workers:
            w.cancel()
        await asyncio.gather(*workers, return_exceptions=True)
        print(len(handled), sorted(set(handled.values())))

    asyncio.run(main())

@T.q(I, "Lock", """
Show a race on a shared counter when a coroutine awaits between read and write, then fix it with `asyncio.Lock`.""")
def _():
    import asyncio

    async def run(use_lock):
        beds = {"free": 10}
        lock = asyncio.Lock()

        async def admit():
            if use_lock:
                async with lock:
                    free = beds["free"]
                    await asyncio.sleep(0)
                    beds["free"] = free - 1
            else:
                free = beds["free"]
                await asyncio.sleep(0)
                beds["free"] = free - 1

        await asyncio.gather(*(admit() for _ in range(5)))
        return beds["free"]

    print("without lock:", asyncio.run(run(False)), "| with lock:", asyncio.run(run(True)))

@T.q(I, "Event", """
Use an `asyncio.Event` so 3 waiting nurse tasks start rounds only when the "shift started" event is set.""")
def _():
    import asyncio

    async def nurse(name, start, log):
        await start.wait()
        log.append(name)

    async def main():
        start, log = asyncio.Event(), []
        tasks = [asyncio.create_task(nurse(n, start, log)) for n in ("Ana", "Ben", "Cara")]
        await asyncio.sleep(0.01)
        print("before event:", log)
        start.set()
        await asyncio.gather(*tasks)
        print("after event:", sorted(log))

    asyncio.run(main())

@T.q(I, "Executor for blocking code", """
Run a blocking function (CSV parsing with `time.sleep`) in a thread with `asyncio.to_thread` so the event loop keeps running a heartbeat task.""")
def _():
    import asyncio
    import time
    from amerimed import CLAIMS

    def parse_claims_blocking():
        time.sleep(0.05)
        return len(CLAIMS)

    async def heartbeat(beats):
        for _ in range(3):
            beats.append("tick")
            await asyncio.sleep(0.01)

    async def main():
        beats = []
        result, _ = await asyncio.gather(asyncio.to_thread(parse_claims_blocking), heartbeat(beats))
        print(result, beats)

    asyncio.run(main())

@T.q(I, "Cancellation", """
Cancel a long-running task, handle `CancelledError` inside it to clean up (print "rollback"), and re-raise. Show `task.cancelled()`.""")
def _():
    import asyncio

    async def long_import():
        try:
            await asyncio.sleep(1)
        except asyncio.CancelledError:
            print("rollback partial import")
            raise

    async def main():
        t = asyncio.create_task(long_import())
        await asyncio.sleep(0.01)
        t.cancel()
        try:
            await t
        except asyncio.CancelledError:
            print("task cancelled:", t.cancelled())

    asyncio.run(main())

@T.q(I, "Async iterator class", """
Implement an async iterator class `PagedPatients(page_size)` with `__aiter__`/`__anext__` that "fetches" PATIENTS page by page (simulated delay) and
raises `StopAsyncIteration` at the end.""")
def _():
    import asyncio
    from amerimed import PATIENTS

    class PagedPatients:
        def __init__(self, page_size):
            self.page_size, self.offset = page_size, 0

        def __aiter__(self):
            return self

        async def __anext__(self):
            if self.offset >= len(PATIENTS):
                raise StopAsyncIteration
            await asyncio.sleep(0.001)
            page = PATIENTS[self.offset:self.offset + self.page_size]
            self.offset += self.page_size
            return [p["patient_id"] for p in page]

    async def main():
        async for page in PagedPatients(3):
            print(page)

    asyncio.run(main())

@T.q(I, "Retry with backoff", """
Write an async `retry(coro_fn, attempts, base_delay)` helper with exponential backoff and use it on a flaky coroutine that fails twice.""")
def _():
    import asyncio
    calls = 0

    async def flaky_payer():
        nonlocal calls
        calls += 1
        if calls < 3:
            raise ConnectionError("payer API unavailable")
        return "eligible"

    async def retry(fn, attempts=5, base_delay=0.001):
        for i in range(attempts):
            try:
                return await fn()
            except ConnectionError as e:
                if i == attempts - 1:
                    raise
                print(f"  attempt {i + 1} failed: {e}")
                await asyncio.sleep(base_delay * 2 ** i)

    print(asyncio.run(retry(flaky_payer)), "after", calls, "calls")

@T.q(I, "Periodic tasks", """
Run a periodic "bed census" every 10 ms for 5 iterations inside a task, while another task finishes earlier. Cancel the periodic task cleanly.""")
def _():
    import asyncio

    async def periodic(log):
        n = 0
        while True:
            n += 1
            log.append(f"census #{n}")
            await asyncio.sleep(0.01)

    async def main():
        log = []
        t = asyncio.create_task(periodic(log))
        await asyncio.sleep(0.045)
        t.cancel()
        await asyncio.gather(t, return_exceptions=True)
        print(len(log) >= 4, log[0])

    asyncio.run(main())

@T.q(I, "Streams (TCP)", """
Start an asyncio TCP echo server for a "vitals relay" with `asyncio.start_server`, connect a client with `asyncio.open_connection`, send a line and
read the reply.""")
def _():
    import asyncio

    async def handle(reader, writer):
        line = await reader.readline()
        writer.write(b"ACK " + line)
        await writer.drain()
        writer.close()
        await writer.wait_closed()

    async def main():
        server = await asyncio.start_server(handle, "127.0.0.1", 0)
        port = server.sockets[0].getsockname()[1]
        reader, writer = await asyncio.open_connection("127.0.0.1", port)
        writer.write(b"101 BP 128/82\n")
        await writer.drain()
        print((await reader.readline()).decode().strip())
        writer.close()
        await writer.wait_closed()
        server.close()
        await server.wait_closed()

    asyncio.run(main())

@T.q(I, "Async HTTP (standard library)", """
Write a minimal async HTTP GET using streams (`open_connection`, send `GET /patients/101 HTTP/1.1`) against a tiny asyncio HTTP server you start,
parse the status line and JSON body. (Real projects use aiohttp/httpx.)""")
def _():
    import asyncio
    import json
    from amerimed import PATIENTS

    async def handle(reader, writer):
        request_line = (await reader.readline()).decode()
        while (await reader.readline()) not in (b"\r\n", b""):
            pass
        pid = int(request_line.split()[1].rsplit("/", 1)[1])
        body = json.dumps(next((p for p in PATIENTS if p["patient_id"] == pid), {})).encode()
        writer.write(b"HTTP/1.1 200 OK\r\nContent-Type: application/json\r\nContent-Length: " + str(len(body)).encode()
                     + b"\r\nConnection: close\r\n\r\n" + body)
        await writer.drain()
        writer.close()

    async def get(port, path):
        reader, writer = await asyncio.open_connection("127.0.0.1", port)
        writer.write(f"GET {path} HTTP/1.1\r\nHost: localhost\r\nConnection: close\r\n\r\n".encode())
        await writer.drain()
        raw = await reader.read()
        writer.close()
        head, _, body = raw.partition(b"\r\n\r\n")
        return head.split(b"\r\n")[0].decode(), json.loads(body)

    async def main():
        server = await asyncio.start_server(handle, "127.0.0.1", 0)
        port = server.sockets[0].getsockname()[1]
        status, data = await get(port, "/patients/101")
        print(status, data["name"])
        server.close()
        await server.wait_closed()

    asyncio.run(main())

# ---------------- Advanced ----------------
@T.q(A, "Concurrent API fan-out", """
Fetch details for all PATIENTS from 3 simulated services (demographics, encounters, claims) concurrently per patient, with a global concurrency limit
of 4 and a per-call timeout of 50 ms (one service is slow for one patient). Build a summary per patient, marking timed-out parts.""")
def _():
    import asyncio
    from amerimed import CLAIMS, ENCOUNTERS, PATIENTS

    async def service(name, pid):
        await asyncio.sleep(0.2 if (name, pid) == ("claims", 104) else 0.005)
        if name == "demographics":
            return next(p["name"] for p in PATIENTS if p["patient_id"] == pid)
        encs = [e["encounter_id"] for e in ENCOUNTERS if e["patient_id"] == pid]
        return encs if name == "encounters" else [c["claim_id"] for c in CLAIMS if c["encounter_id"] in encs]

    async def main():
        sem = asyncio.Semaphore(4)

        async def call(name, pid):
            async with sem:
                try:
                    return await asyncio.wait_for(service(name, pid), 0.05)
                except TimeoutError:
                    return "TIMEOUT"

        async def summary(pid):
            demo, encs, claims = await asyncio.gather(*(call(s, pid) for s in ("demographics", "encounters", "claims")))
            return pid, demo, len(encs) if isinstance(encs, list) else encs, claims if claims == "TIMEOUT" else len(claims)

        for row in await asyncio.gather(*(summary(p["patient_id"]) for p in PATIENTS[:5])):
            print(row)

    asyncio.run(main())

@T.q(A, "Pipeline with queues", """
Build a 3-stage async pipeline with bounded queues (maxsize 2): reader -> validator (drops encounters with None charge) -> writer (collects). Use
sentinels to shut down each stage in order, and show back-pressure kept queue sizes <= 2.""")
def _():
    import asyncio
    from amerimed import ENCOUNTERS
    SENTINEL = object()

    async def main():
        q1, q2 = asyncio.Queue(maxsize=2), asyncio.Queue(maxsize=2)
        out, max_sizes = [], [0, 0]

        async def reader():
            for e in ENCOUNTERS:
                await q1.put(e)
                max_sizes[0] = max(max_sizes[0], q1.qsize())
            await q1.put(SENTINEL)

        async def validator():
            while (e := await q1.get()) is not SENTINEL:
                await asyncio.sleep(0.001)
                if e["charge"] is not None:
                    await q2.put(e)
                    max_sizes[1] = max(max_sizes[1], q2.qsize())
            await q2.put(SENTINEL)

        async def writer():
            while (e := await q2.get()) is not SENTINEL:
                await asyncio.sleep(0.002)
                out.append(e["encounter_id"])

        await asyncio.gather(reader(), validator(), writer())
        print(len(out), max_sizes)

    asyncio.run(main())

@T.q(A, "Rate limiter", """
Implement an async token-bucket rate limiter (5 calls per 50 ms) as an async context manager and use it to throttle 12 calls; show calls are
spread across at least 3 windows.""")
def _():
    import asyncio
    import time

    class RateLimiter:
        def __init__(self, calls, period):
            self.calls, self.period, self.times = calls, period, []
            self.lock = asyncio.Lock()

        async def __aenter__(self):
            async with self.lock:
                while True:
                    now = time.monotonic()
                    self.times = [t for t in self.times if now - t < self.period]
                    if len(self.times) < self.calls:
                        self.times.append(now)
                        return self
                    await asyncio.sleep(self.period - (now - self.times[0]))

        async def __aexit__(self, *exc):
            return False

    async def main():
        limiter, start, stamps = RateLimiter(5, 0.05), time.monotonic(), []

        async def call(i):
            async with limiter:
                stamps.append(time.monotonic() - start)

        await asyncio.gather(*(call(i) for i in range(12)))
        windows = {int(s / 0.05) for s in stamps}
        print(len(stamps), len(windows) >= 3)

    asyncio.run(main())

@T.q(A, "Graceful shutdown", """
Run several worker tasks consuming a queue; on a shutdown signal (an Event set after 30 ms) stop accepting new work, let in-flight items finish, then
cancel idle workers. Report processed vs remaining items.""")
def _():
    import asyncio

    async def main():
        q, stop, processed = asyncio.Queue(), asyncio.Event(), []
        for i in range(100):
            q.put_nowait(i)

        async def worker():
            while not stop.is_set():
                try:
                    item = await asyncio.wait_for(q.get(), 0.01)
                except TimeoutError:
                    continue
                await asyncio.sleep(0.002)  # in-flight work always completes
                processed.append(item)

        workers = [asyncio.create_task(worker()) for _ in range(3)]
        await asyncio.sleep(0.03)
        stop.set()
        await asyncio.gather(*workers)
        print(len(processed) + q.qsize() == 100, 0 < len(processed) < 100)

    asyncio.run(main())

@T.q(A, "Async generators pipeline", """
Chain async generators: `source()` yields vitals, `smooth(src, n)` yields moving averages of systolic, `alerts(src, limit)` yields only values above
the limit. Consume the chain with `async for`.""")
def _():
    import asyncio
    from collections import deque
    from amerimed import VITALS

    async def source():
        for v in VITALS:
            await asyncio.sleep(0)
            yield v["systolic"]

    async def smooth(src, n):
        win = deque(maxlen=n)
        async for x in src:
            win.append(x)
            if len(win) == n:
                yield round(sum(win) / n, 1)

    async def alerts(src, limit):
        async for x in src:
            if x > limit:
                yield x

    async def main():
        return [a async for a in alerts(smooth(source(), 3), 135)]

    print(asyncio.run(main()))

@T.q(A, "Structured concurrency with timeouts", """
Use a TaskGroup with an overall deadline (`asyncio.timeout`) for a discharge workflow (pharmacy, billing, transport): if the whole workflow exceeds
the deadline, all child tasks are cancelled. Show both a success and a timeout run.""")
def _():
    import asyncio

    async def step(name, delay, log):
        try:
            await asyncio.sleep(delay)
            log.append(f"{name} ok")
        except asyncio.CancelledError:
            log.append(f"{name} cancelled")
            raise

    async def discharge(delays, deadline):
        log = []
        try:
            async with asyncio.timeout(deadline):
                async with asyncio.TaskGroup() as tg:
                    for name, d in delays.items():
                        tg.create_task(step(name, d, log))
            return "completed", sorted(log)
        except TimeoutError:
            return "deadline exceeded", sorted(log)

    print(asyncio.run(discharge({"pharmacy": 0.01, "billing": 0.02, "transport": 0.01}, 0.1)))
    print(asyncio.run(discharge({"pharmacy": 0.01, "billing": 0.2, "transport": 0.01}, 0.05)))

@T.q(A, "Async caching", """
Build an async cache that de-duplicates concurrent requests for the same key ("single flight"): if 5 coroutines ask for patient 101 at once, the
backend is called once. Use a dict of in-flight futures.""")
def _():
    import asyncio
    backend_calls = []

    async def backend(pid):
        backend_calls.append(pid)
        await asyncio.sleep(0.01)
        return {"patient_id": pid}

    class SingleFlight:
        def __init__(self):
            self.inflight, self.cache = {}, {}

        async def get(self, key):
            if key in self.cache:
                return self.cache[key]
            if key not in self.inflight:
                self.inflight[key] = asyncio.ensure_future(backend(key))
            try:
                value = await self.inflight[key]
            finally:
                self.inflight.pop(key, None)
            self.cache[key] = value
            return value

    async def main():
        sf = SingleFlight()
        await asyncio.gather(*(sf.get(101) for _ in range(5)), sf.get(102))
        await sf.get(101)
        print(backend_calls)

    asyncio.run(main())

@T.q(A, "Mixing threads and asyncio", """
Call into asyncio from a regular thread with `asyncio.run_coroutine_threadsafe(coro, loop)`: a background "device" thread submits readings to a
coroutine running on the main event loop, which stores them.""")
def _():
    import asyncio
    import threading

    async def main():
        loop = asyncio.get_running_loop()
        stored = []

        async def store(reading):
            await asyncio.sleep(0)
            stored.append(reading)
            return len(stored)

        def device_thread():
            for hr in (72, 75, 104):
                fut = asyncio.run_coroutine_threadsafe(store({"hr": hr}), loop)
                fut.result(timeout=1)

        t = threading.Thread(target=device_thread)
        t.start()
        while t.is_alive():
            await asyncio.sleep(0.005)
        t.join()
        print(stored)

    asyncio.run(main())

@T.q(A, "Debugging slow callbacks", """
Enable asyncio debug mode (`asyncio.run(main(), debug=True)` with `loop.slow_callback_duration = 0.01`) and capture the warning logged when a
coroutine blocks the loop with `time.sleep(0.05)`.""")
def _():
    import asyncio
    import io
    import logging
    import time
    buf = io.StringIO()
    log = logging.getLogger("asyncio")
    handler = logging.StreamHandler(buf)
    log.addHandler(handler)
    old_level = log.level
    log.setLevel(logging.WARNING)

    async def main():
        asyncio.get_running_loop().slow_callback_duration = 0.01
        time.sleep(0.05)  # blocks the event loop

    asyncio.run(main(), debug=True)
    log.removeHandler(handler)
    log.setLevel(old_level)
    print("Executing" in buf.getvalue() and "took" in buf.getvalue())

@T.q(A, "Async state machine", """
Model ER patient flow with coroutines: each patient goes triage -> wait for one of 2 doctors (Semaphore) -> treatment (duration by ESI) ->
discharge. Run 5 patients and print the event log with simulated timestamps (use a shared virtual clock incremented by each sleep).""")
def _():
    import asyncio
    import time

    async def main():
        start, log = time.monotonic(), []
        doctors = asyncio.Semaphore(2)

        def stamp(msg):
            log.append((round((time.monotonic() - start) * 100), msg))

        async def patient(pid, esi):
            stamp(f"{pid} triaged ESI {esi}")
            async with doctors:
                stamp(f"{pid} with doctor")
                await asyncio.sleep(0.01 * esi)
            stamp(f"{pid} discharged")

        await asyncio.gather(*(patient(p, e) for p, e in ((101, 3), (102, 1), (103, 2), (104, 4), (105, 1))))
        order = [m for _, m in sorted(log) if "discharged" in m]
        print(order)

    asyncio.run(main())

@T.q(A, "Testing async code", """
Write unit tests for async functions using `unittest.IsolatedAsyncioTestCase`: test a `fetch_with_timeout` coroutine for success and timeout, and run
the tests programmatically.""")
def _():
    import asyncio
    import io
    import unittest

    async def fetch_with_timeout(delay, timeout):
        try:
            async with asyncio.timeout(timeout):
                await asyncio.sleep(delay)
                return "ok"
        except TimeoutError:
            return "timeout"

    class FetchTests(unittest.IsolatedAsyncioTestCase):
        async def test_success(self):
            self.assertEqual(await fetch_with_timeout(0.001, 0.05), "ok")

        async def test_timeout(self):
            self.assertEqual(await fetch_with_timeout(0.1, 0.01), "timeout")

    result = unittest.TextTestRunner(stream=io.StringIO()).run(unittest.defaultTestLoader.loadTestsFromTestCase(FetchTests))
    print(result.testsRun, result.wasSuccessful())

@T.q(A, "Async context variables", """
Use `contextvars` with asyncio so each request task has its own `current_user`, even when tasks interleave. Show two concurrent requests logging their
own user.""")
def _():
    import asyncio
    import contextvars
    current_user = contextvars.ContextVar("current_user")

    async def audit(action, log):
        await asyncio.sleep(0.001)
        log.append(f"{current_user.get()} {action}")

    async def request(user, actions, log):
        current_user.set(user)
        for a in actions:
            await audit(a, log)

    async def main():
        log = []
        await asyncio.gather(request("nurse01", ["view 101", "edit 101"], log), request("dr_reed", ["sign 102"], log))
        print(sorted(log))

    asyncio.run(main())

@T.q(A, "Bounded parallel map", """
Write a reusable `async def bounded_map(fn, items, limit)` that runs `fn` on all items with at most `limit` running at once, returns results in input
order, and propagates the first exception after cancelling the remaining work.""")
def _():
    import asyncio

    async def bounded_map(fn, items, limit):
        sem = asyncio.Semaphore(limit)

        async def run(x):
            async with sem:
                return await fn(x)

        async with asyncio.TaskGroup() as tg:
            tasks = [tg.create_task(run(x)) for x in items]
        return [t.result() for t in tasks]

    async def price(eid):
        await asyncio.sleep(0.001)
        if eid == 1010:
            raise ValueError("encounter 1010 has no charge")
        return eid

    print(asyncio.run(bounded_map(price, range(1001, 1006), 2)))
    try:
        asyncio.run(bounded_map(price, range(1006, 1011), 2))
    except* ValueError as eg:
        print([str(e) for e in eg.exceptions])

@T.q(A, "Async vs threads vs sync", """
Compare three ways of making 20 simulated 10 ms I/O calls: sequential sync, ThreadPoolExecutor(10) and asyncio.gather. Print the ranking (asyncio and
threads should both be much faster than sync).""")
def _():
    import asyncio
    import time
    from concurrent.futures import ThreadPoolExecutor

    def sync_call(i):
        time.sleep(0.01)
        return i

    async def async_call(i):
        await asyncio.sleep(0.01)
        return i

    t0 = time.perf_counter()
    [sync_call(i) for i in range(20)]
    t_sync = time.perf_counter() - t0
    t0 = time.perf_counter()
    with ThreadPoolExecutor(10) as pool:
        list(pool.map(sync_call, range(20)))
    t_threads = time.perf_counter() - t0
    async def run_all():
        return await asyncio.gather(*(async_call(i) for i in range(20)))

    t0 = time.perf_counter()
    asyncio.run(run_all())
    t_async = time.perf_counter() - t0
    print("both concurrent approaches much faster than sync:", t_threads < t_sync / 3 and t_async < t_sync / 3)

@T.q(A, "Async server with protocol", """
Build a tiny line-based asyncio server for a "bed board": commands `ADMIT <pid> <ward>`, `DISCHARGE <pid>`, `CENSUS`. Handle several clients
concurrently with shared state protected by a Lock, and test it with two client coroutines.""")
def _():
    import asyncio

    async def main():
        beds, lock = {}, asyncio.Lock()

        async def handle(reader, writer):
            while line := (await reader.readline()).decode().strip():
                cmd, *args = line.split()
                async with lock:
                    if cmd == "ADMIT":
                        beds[args[0]] = args[1]
                        reply = "OK"
                    elif cmd == "DISCHARGE":
                        reply = "OK" if beds.pop(args[0], None) else "UNKNOWN"
                    elif cmd == "CENSUS":
                        counts = {}
                        for w in beds.values():
                            counts[w] = counts.get(w, 0) + 1
                        reply = " ".join(f"{w}={n}" for w, n in sorted(counts.items())) or "empty"
                    else:
                        reply = "ERR"
                writer.write((reply + "\n").encode())
                await writer.drain()
            writer.close()

        server = await asyncio.start_server(handle, "127.0.0.1", 0)
        port = server.sockets[0].getsockname()[1]

        async def client(commands):
            r, w = await asyncio.open_connection("127.0.0.1", port)
            replies = []
            for c in commands:
                w.write((c + "\n").encode())
                await w.drain()
                replies.append((await r.readline()).decode().strip())
            w.write(b"\n")
            w.close()
            return replies

        a, b = await asyncio.gather(client(["ADMIT 101 ICU", "ADMIT 102 ER"]), client(["ADMIT 103 ICU", "DISCHARGE 999"]))
        census = await client(["CENSUS"])
        print(a, b, census)
        server.close()
        await server.wait_closed()

    asyncio.run(main())


# ---------------- Expert ----------------
@T.q(E, "Semaphores and gather (bounded concurrency with partial failures)", """
Check eligibility for every patient against a fake async payer API (`await asyncio.sleep(0.05)` per call) with **at most
3 calls in flight** (`asyncio.Semaphore`), a per-call timeout of 0.2 s (`asyncio.timeout` / `wait_for`), and
`gather(..., return_exceptions=True)` so one failure does not cancel the rest. Patient 104's call hangs (1 s) and
patient 107's call raises `ConnectionError`. Return `{pid: "active" | "timeout" | "error"}` and the peak concurrency
you measured.

Acceptance checks:

```python
import asyncio
from amerimed import PATIENTS
results, peak = asyncio.run(check_all([p["patient_id"] for p in PATIENTS]))
assert results[101] == "active" and results[104] == "timeout" and results[107] == "error"
assert sum(v == "active" for v in results.values()) == 6 and peak == 3
```""")
def _():
    import asyncio
    from amerimed import PATIENTS

    async def check_all(pids, limit=3, per_call=0.2):
        sem = asyncio.Semaphore(limit)
        in_flight, peak = 0, 0

        async def fake_payer(pid):
            if pid == 104:
                await asyncio.sleep(1)
            if pid == 107:
                raise ConnectionError("payer reset the connection")
            await asyncio.sleep(0.05)
            return "active"

        async def one(pid):
            nonlocal in_flight, peak
            async with sem:
                in_flight += 1
                peak = max(peak, in_flight)
                try:
                    async with asyncio.timeout(per_call):
                        return await fake_payer(pid)
                finally:
                    in_flight -= 1

        outcomes = await asyncio.gather(*(one(p) for p in pids), return_exceptions=True)
        labels = {}
        for pid, out in zip(pids, outcomes):
            labels[pid] = ("timeout" if isinstance(out, TimeoutError) else
                           "error" if isinstance(out, Exception) else out)
        return labels, peak

    results, peak = asyncio.run(check_all([p["patient_id"] for p in PATIENTS]))
    print(results, "peak:", peak)
    assert results[101] == "active" and results[104] == "timeout" and results[107] == "error"
    assert sum(v == "active" for v in results.values()) == 6 and peak == 3


@T.q(E, "Queues (producer/consumer pipeline with backpressure and shutdown)", """
Build an async pipeline: a producer reads CLAIMS into an `asyncio.Queue(maxsize=2)` (backpressure), 3 workers price each
claim (sleep 0.01 s) and push results into a second queue, and one writer collects them. Shut down cleanly with
`queue.join()` and **sentinel** values (or task cancellation), with no task left pending. Record the maximum size the
first queue ever reached and prove every claim was processed exactly once.

Acceptance checks:

```python
import asyncio
from amerimed import CLAIMS
out, max_seen, pending = asyncio.run(pipeline(CLAIMS))
assert sorted(c["claim_id"] for c in out) == sorted(c["claim_id"] for c in CLAIMS)
assert max_seen <= 2 and pending == 0
assert next(c for c in out if c["claim_id"] == "C-5002")["patient_share"] == 540.0
```""")
def _():
    import asyncio
    from amerimed import CLAIMS

    STOP = object()

    async def pipeline(claims, workers=3):
        todo, done = asyncio.Queue(maxsize=2), asyncio.Queue()
        results, max_seen = [], 0

        async def producer():
            nonlocal max_seen
            for c in claims:
                await todo.put(c)  # waits while the queue is full: backpressure
                max_seen = max(max_seen, todo.qsize())
            for _ in range(workers):
                await todo.put(STOP)

        async def worker():
            while (c := await todo.get()) is not STOP:
                await asyncio.sleep(0.01)
                await done.put({**c, "patient_share": round(c["billed"] - c["paid"], 2)})
                todo.task_done()
            todo.task_done()

        async def writer():
            while (item := await done.get()) is not STOP:
                results.append(item)

        tasks = [asyncio.create_task(producer()), asyncio.create_task(writer())]
        tasks += [asyncio.create_task(worker()) for _ in range(workers)]
        await tasks[0]      # the producer has queued everything (join() on an empty queue returns at once)
        await todo.join()   # every queued item, including the STOPs, has been processed
        await done.put(STOP)
        await asyncio.gather(*tasks)
        pending = sum(not t.done() for t in tasks)
        return results, max_seen, pending

    out, max_seen, pending = asyncio.run(pipeline(CLAIMS))
    print(len(out), "processed, max queue size", max_seen, "pending tasks", pending)
    assert sorted(c["claim_id"] for c in out) == sorted(c["claim_id"] for c in CLAIMS)
    assert max_seen <= 2 and pending == 0
    assert next(c for c in out if c["claim_id"] == "C-5002")["patient_share"] == 540.0


@T.q(E, "Tasks and cancellation (TaskGroup, shielding and cleanup)", """
Use `asyncio.TaskGroup` (Python 3.11+) to load a patient dashboard from three async sources (demographics 0.05 s,
claims 0.1 s, vitals 0.15 s). If **any** source fails, the TaskGroup cancels the others: prove the cancelled tasks ran
their `finally` cleanup. Also show `asyncio.shield` protecting an audit-log write from an outer timeout, so the audit
entry is still written even though the caller gives up.

Acceptance checks:

```python
import asyncio
data = asyncio.run(dashboard(101))
assert set(data) == {"demographics", "claims", "vitals"} and data["demographics"]["name"] == "Maria Lopez"
log = []
try:
    asyncio.run(dashboard(101, fail="claims", log=log)); raise AssertionError
except* ConnectionError:
    pass
assert "vitals cleaned up" in log and "demographics done" in log
audit = asyncio.run(audited_with_timeout())
assert audit == ["audit written"]
```""")
def _():
    import asyncio
    from amerimed import PATIENTS, CLAIMS, ENCOUNTERS, VITALS

    async def source(name, delay, value, fail, log):
        try:
            await asyncio.sleep(delay)
            if name == fail:
                raise ConnectionError(f"{name} service unavailable")
            log.append(f"{name} done")
            return value
        finally:
            if name != fail and f"{name} done" not in log:
                log.append(f"{name} cleaned up")  # ran because the TaskGroup cancelled us

    async def dashboard(pid, fail=None, log=None):
        log = [] if log is None else log
        encs = {e["encounter_id"] for e in ENCOUNTERS if e["patient_id"] == pid}
        async with asyncio.TaskGroup() as tg:
            demo = tg.create_task(source("demographics", 0.05,
                                         next(p for p in PATIENTS if p["patient_id"] == pid), fail, log))
            claims = tg.create_task(source("claims", 0.1, [c for c in CLAIMS if c["encounter_id"] in encs], fail, log))
            vitals = tg.create_task(source("vitals", 0.15, [v for v in VITALS if v["patient_id"] == pid], fail, log))
        return {"demographics": demo.result(), "claims": claims.result(), "vitals": vitals.result()}

    async def audited_with_timeout():
        audit = []

        async def write_audit():
            await asyncio.sleep(0.1)
            audit.append("audit written")

        task = asyncio.ensure_future(write_audit())
        try:
            await asyncio.wait_for(asyncio.shield(task), timeout=0.02)
        except TimeoutError:
            pass  # the caller gave up ...
        await task  # ... but the shielded write still finishes
        return audit

    data = asyncio.run(dashboard(101))
    assert set(data) == {"demographics", "claims", "vitals"} and data["demographics"]["name"] == "Maria Lopez"
    log = []
    try:
        asyncio.run(dashboard(101, fail="claims", log=log))
        raise AssertionError
    except* ConnectionError as eg:
        print("TaskGroup raised:", eg.exceptions)
    print(log)
    assert "vitals cleaned up" in log and "demographics done" in log
    audit = asyncio.run(audited_with_timeout())
    assert audit == ["audit written"]


@T.q(E, "Running blocking code in executors (mixing sync libraries)", """
A legacy PDF generator is a **blocking** function (`time.sleep(0.2)`). Calling it directly inside a coroutine freezes
the event loop: prove it by running a "heartbeat" coroutine that ticks every 0.05 s and counting ticks while 4 PDFs are
generated (a) directly (almost no ticks) and (b) with `asyncio.to_thread` (ticks keep flowing and the PDFs run in
parallel). Return both tick counts and durations.

Acceptance checks:

```python
import asyncio
r = asyncio.run(compare())
assert r["direct"]["ticks"] <= 2 and r["direct"]["seconds"] >= 0.8
assert r["threaded"]["ticks"] >= 3 and r["threaded"]["seconds"] < 0.5
```""")
def _():
    import asyncio
    import time

    def make_pdf(pid):
        time.sleep(0.2)  # blocking library call
        return f"statement_{pid}.pdf"

    async def heartbeat(ticks, stop):
        while not stop.is_set():
            await asyncio.sleep(0.05)
            ticks.append(1)

    async def run(mode):
        ticks, stop = [], asyncio.Event()
        hb = asyncio.create_task(heartbeat(ticks, stop))
        await asyncio.sleep(0)  # let the heartbeat start
        start = time.perf_counter()
        if mode == "direct":
            files = [make_pdf(p) for p in (101, 102, 103, 104)]  # blocks the loop
        else:
            files = await asyncio.gather(*(asyncio.to_thread(make_pdf, p) for p in (101, 102, 103, 104)))
        seconds = time.perf_counter() - start
        stop.set()
        await hb
        return {"ticks": len(ticks) - 1, "seconds": round(seconds, 2), "files": files}

    async def compare():
        return {"direct": await run("direct"), "threaded": await run("threaded")}

    r = asyncio.run(compare())
    print(r)
    assert r["direct"]["ticks"] <= 2 and r["direct"]["seconds"] >= 0.8
    assert r["threaded"]["ticks"] >= 3 and r["threaded"]["seconds"] < 0.5


@T.q(E, "Streams (a tiny async TCP service and client)", """
Write an async TCP "vitals gateway" with `asyncio.start_server`: each line a client sends is a JSON vital reading;
the server validates it and replies one JSON line `{"ok": true, "flag": "HIGH"|"NORMAL"}` or `{"ok": false, "error":
...}` for bad input, keeps per-connection counts, and handles many clients concurrently. Write a client with
`asyncio.open_connection` that sends several readings and reads the replies. Run server and 3 clients in one
`asyncio.run` (`demo()`, returning each client's replies) and shut the server down cleanly. Client 1 sends
systolic 128 then 152, client 2 sends 165, client 3 sends `"n/a"`.

Acceptance checks:

```python
import asyncio
replies = asyncio.run(demo())
assert replies[0] == [{"ok": True, "flag": "NORMAL"}, {"ok": True, "flag": "HIGH"}]
assert replies[2][0]["ok"] is False and "systolic" in replies[2][0]["error"]
assert len(replies) == 3
```""")
def _():
    import asyncio
    import json

    async def handle(reader, writer):
        count = 0
        while line := await reader.readline():
            count += 1
            try:
                v = json.loads(line)
                s = int(v["systolic"])
                reply = {"ok": True, "flag": "HIGH" if s >= 140 else "NORMAL"}
            except (ValueError, KeyError, TypeError) as e:
                reply = {"ok": False, "error": f"bad reading: {e!r} (need integer systolic)"}
            writer.write((json.dumps(reply) + "\n").encode())
            await writer.drain()
        writer.close()
        await writer.wait_closed()

    async def client(port, readings):
        reader, writer = await asyncio.open_connection("127.0.0.1", port)
        replies = []
        for r in readings:
            writer.write((json.dumps(r) + "\n").encode())
            await writer.drain()
            replies.append(json.loads(await reader.readline()))
        writer.close()
        await writer.wait_closed()
        return replies

    async def demo():
        server = await asyncio.start_server(handle, "127.0.0.1", 0)
        port = server.sockets[0].getsockname()[1]
        async with server:
            replies = await asyncio.gather(
                client(port, [{"patient_id": 101, "systolic": 128}, {"patient_id": 102, "systolic": 152}]),
                client(port, [{"patient_id": 106, "systolic": 165}]),
                client(port, [{"patient_id": 105, "systolic": "n/a"}]))
        return replies

    replies = asyncio.run(demo())
    print(replies)
    assert replies[0] == [{"ok": True, "flag": "NORMAL"}, {"ok": True, "flag": "HIGH"}]
    assert replies[2][0]["ok"] is False and "systolic" in replies[2][0]["error"]
    assert len(replies) == 3
