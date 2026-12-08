import sys; sys.path.insert(0, __file__.rsplit("solutions", 1)[0])  # noqa: E702
from bank import Topic, B, I, A, E

T = Topic("POOL", "56 · MySQL Connection Pools (mysql-connector-python)", "python-libraries/mysql-connection-pool",
          "Subtopics: why connection pools, `mysql.connector.pooling.MySQLConnectionPool`, `get_connection()` and returning "
          "connections with `close()`, pool size and exhaustion, a pool module used by callers (connpool.py / pool_caller.py), "
          "threads sharing a pool, health checks and resetting sessions. Install: `pip install mysql-connector-python`.\n\n"
          "**Setup:** the MySQL `amerimed` database from the PyMySQL topic; settings from `MYSQL_HOST`, `MYSQL_PORT`, "
          "`MYSQL_DATABASE`, `MYSQL_USER`, `MYSQL_PASSWORD`. Answers that need the server are shown but not executed; many "
          "answers build and test pool logic with fake connections and run for real.")


def pool_config(**extra):
    """Connection settings for mysql.connector pools from MYSQL_* environment variables (helper used by the answers)."""
    import os
    return {"host": os.environ.get("MYSQL_HOST", "localhost"), "port": int(os.environ.get("MYSQL_PORT", "3306")),
            "database": os.environ.get("MYSQL_DATABASE", "amerimed"), "user": os.environ.get("MYSQL_USER", "root"),
            "password": os.environ.get("MYSQL_PASSWORD", ""), "connection_timeout": 5, **extra}


class FakeConnection:
    """A stand-in DB connection that counts queries; used to test pool logic without a server."""
    opened = 0

    def __init__(self):
        FakeConnection.opened += 1
        self.id, self.closed, self.queries, self.healthy = FakeConnection.opened, False, 0, True

    def execute(self, sql):
        if not self.healthy:
            raise ConnectionError("server has gone away")
        self.queries += 1
        return f"conn{self.id}: {sql}"

    def ping(self):
        return self.healthy

    def close(self):
        self.closed = True


# ---------------- Beginner ----------------
@T.q(B, "Why pools", """
Measure why pools help: simulate opening a connection that costs 20 ms (sleep) per request for 10 requests, vs reusing one already-open connection. Print
whether reuse was much faster.""")
def _():
    import time

    def open_connection():
        time.sleep(0.02)
        return object()

    t = time.perf_counter()
    for _ in range(10):
        open_connection()
    fresh = time.perf_counter() - t
    conn = open_connection()
    t = time.perf_counter()
    for _ in range(10):
        _ = conn
    reused = time.perf_counter() - t
    print("reuse much faster:", reused * 10 < fresh)

@T.q(B, "Creating a pool", """
Create a `MySQLConnectionPool(pool_name="amerimed", pool_size=3, **config)` and print its name and size.""", run=False)
def _():
    from mysql.connector import pooling
    pool = pooling.MySQLConnectionPool(pool_name="amerimed", pool_size=3, **pool_config())
    print(pool.pool_name, pool.pool_size)

@T.q(B, "Getting and returning connections", """
Get a connection with `pool.get_connection()`, run `SELECT COUNT(*) FROM patients`, and call `conn.close()` — which RETURNS it to the pool instead of
closing the socket.""", run=False)
def _():
    from mysql.connector import pooling
    pool = pooling.MySQLConnectionPool(pool_name="amerimed_b3", pool_size=2, **pool_config())
    conn = pool.get_connection()
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM patients")
    print(cur.fetchone()[0])
    cur.close()
    conn.close()  # back to the pool

@T.q(B, "Pool size limits", """
With `pool_size=2`, take 2 connections and try to take a third; catch `mysql.connector.errors.PoolError` ("pool exhausted").""", run=False)
def _():
    from mysql.connector import errors, pooling
    pool = pooling.MySQLConnectionPool(pool_name="amerimed_b4", pool_size=2, **pool_config())
    a, b = pool.get_connection(), pool.get_connection()
    try:
        pool.get_connection()
    except errors.PoolError as e:
        print("PoolError:", e)
    a.close()
    b.close()

@T.q(B, "Pool configuration errors (offline)", """
Show the validation errors for bad pool settings without a server: `pool_size=0` and a too-long `pool_name` raise errors before connecting.""")
def _():
    from mysql.connector import errors, pooling
    for kwargs in ({"pool_name": "ok", "pool_size": 0}, {"pool_name": "x" * 100, "pool_size": 2}):
        try:
            pooling.MySQLConnectionPool(**kwargs)
        except (errors.PoolError, AttributeError, ValueError) as e:
            print(type(e).__name__, str(e)[:50])

@T.q(B, "Context manager use", """
Use `with pool.get_connection() as conn:` and `with conn.cursor(dictionary=True) as cur:` so the connection is returned to the pool automatically.""",
     run=False)
def _():
    from mysql.connector import pooling
    pool = pooling.MySQLConnectionPool(pool_name="amerimed_b6", pool_size=2, **pool_config())
    with pool.get_connection() as conn, conn.cursor(dictionary=True) as cur:
        cur.execute("SELECT claim_id, status FROM claims WHERE status = %s", ("Denied",))
        print(cur.fetchall())

@T.q(B, "A minimal pool (offline)", """
Implement a minimal pool class with a `queue.Queue` of FakeConnections: `get()` takes one, `put(conn)` returns it. Show that the same connection objects are
reused across 5 requests with size 2.""")
def _():
    import queue
    FakeConnection.opened = 0

    class SimplePool:
        def __init__(self, size):
            self.q = queue.Queue()
            for _ in range(size):
                self.q.put(FakeConnection())

        def get(self):
            return self.q.get()

        def put(self, conn):
            self.q.put(conn)

    pool, used = SimplePool(2), []
    for i in range(5):
        c = pool.get()
        used.append(c.id)
        c.execute(f"SELECT {i}")
        pool.put(c)
    print(used, "connections opened:", FakeConnection.opened)

@T.q(B, "Module-level pool (connpool.py)", """
Create a module `connpool.py` that builds ONE pool at import time (lazily, on first use) and exposes `get_connection()`; a caller module imports it twice
and gets the same pool. Use FakeConnection-like objects so it runs offline.""")
def _():
    import sys
    import importlib
    import os
    with open("connpool.py", "w") as f:
        f.write("_POOL = None\nCREATED = 0\n\nclass _Pool:\n    def __init__(self, size):\n        self.size = size\n"
                "    def get_connection(self):\n        return object()\n\n"
                "def get_pool():\n    global _POOL, CREATED\n    if _POOL is None:\n        _POOL = _Pool(5)\n        CREATED += 1\n    return _POOL\n\n"
                "def get_connection():\n    return get_pool().get_connection()\n")
    sys.path.insert(0, os.getcwd())
    importlib.invalidate_caches()
    import connpool
    import connpool as again
    connpool.get_connection()
    again.get_connection()
    print(connpool.get_pool() is again.get_pool(), connpool.CREATED)

@T.q(B, "Caller script (pool_caller.py)", """
Write `pool_caller.py` style code: a function `patient_name(pid)` that gets a pooled connection, queries, and always returns the connection in `finally`.""",
     run=False)
def _():
    from mysql.connector import pooling
    pool = pooling.MySQLConnectionPool(pool_name="amerimed_b9", pool_size=3, **pool_config())

    def patient_name(pid):
        conn = pool.get_connection()
        try:
            cur = conn.cursor()
            cur.execute("SELECT name FROM patients WHERE patient_id = %s", (pid,))
            row = cur.fetchone()
            return row[0] if row else None
        finally:
            conn.close()

    print(patient_name(101), patient_name(999))

@T.q(B, "Pool vs single connection in threads (offline)", """
Explain with code why one shared connection is unsafe across threads: simulate a FakeConnection that records which thread is using it and detect overlapping
use from 3 threads; then give each thread its own pooled connection.""")
def _():
    import threading
    import time

    class TrackedConn:
        def __init__(self):
            self.in_use, self.overlaps, self.lock = 0, 0, threading.Lock()

        def query(self):
            with self.lock:
                self.in_use += 1
                self.overlaps += self.in_use > 1
            time.sleep(0.01)
            with self.lock:
                self.in_use -= 1

    shared = TrackedConn()
    ts = [threading.Thread(target=shared.query) for _ in range(3)]
    for t in ts:
        t.start()
    for t in ts:
        t.join()
    pooled = [TrackedConn() for _ in range(3)]
    ts = [threading.Thread(target=c.query) for c in pooled]
    for t in ts:
        t.start()
    for t in ts:
        t.join()
    print("shared overlaps:", shared.overlaps > 0, "| pooled overlaps:", sum(c.overlaps for c in pooled))

@T.q(B, "Pool settings from config (offline)", """
Read pool settings (name, size, reset_session) from an INI file with configparser and build the kwargs dict for `MySQLConnectionPool`, with types converted.""")
def _():
    import configparser
    cfg = configparser.ConfigParser()
    cfg.read_string("[pool]\nname = amerimed_api\nsize = 8\nreset_session = yes\n[mysql]\nhost = db.amerimed.local\nport = 3306\n")
    kwargs = {"pool_name": cfg["pool"]["name"], "pool_size": cfg.getint("pool", "size"),
              "pool_reset_session": cfg.getboolean("pool", "reset_session"),
              "host": cfg["mysql"]["host"], "port": cfg.getint("mysql", "port")}
    print(kwargs)

@T.q(B, "Pools by name", """
Create a named pool once with `MySQLConnectionPool(pool_name="amerimed_web", ...)`, then elsewhere get a connection from it by name with
`mysql.connector.connect(pool_name="amerimed_web")` (no credentials needed the second time). Print `is_connected()`.""", run=False)
def _():
    import mysql.connector
    from mysql.connector import pooling
    pooling.MySQLConnectionPool(pool_name="amerimed_web", pool_size=2, **pool_config())
    conn = mysql.connector.connect(pool_name="amerimed_web")
    print(conn.is_connected(), conn.pool_name)
    conn.close()

@T.q(B, "Queries through the pool", """
Run three different reports through the pool (patients per state, claims per status, open encounters), each with its own pooled connection.""", run=False)
def _():
    from mysql.connector import pooling
    pool = pooling.MySQLConnectionPool(pool_name="amerimed_b13", pool_size=3, **pool_config())
    reports = {"patients per state": "SELECT state, COUNT(*) FROM patients GROUP BY state",
               "claims per status": "SELECT status, COUNT(*) FROM claims GROUP BY status",
               "open encounters": "SELECT COUNT(*) FROM encounters WHERE status = 'Open'"}
    for name, sql in reports.items():
        with pool.get_connection() as conn, conn.cursor() as cur:
            cur.execute(sql)
            print(name, cur.fetchall())

@T.q(B, "Pool sizing (offline)", """
Estimate a pool size with Little's law: requests per second × average query time (s) × safety factor 1.5, at least 2 and at most the DB's
`max_connections / app_instances`. Compute for 3 scenarios.""")
def _():
    import math

    def pool_size(rps, query_s, instances, max_connections=151, safety=1.5):
        needed = math.ceil(rps * query_s * safety)
        return max(2, min(needed, max_connections // instances))

    for rps, q, inst in ((50, 0.02, 2), (400, 0.05, 4), (2000, 0.1, 4)):
        print(f"{rps} req/s, {q * 1000:.0f} ms, {inst} instances -> pool_size {pool_size(rps, q, inst)}")

@T.q(B, "Closing a pool", """
At shutdown, all pooled connections should be closed. mysql-connector's pool has no public "close all" method, so explain the options in a comment and
demonstrate the idea with a queue-based pool of FakeConnections: drain the queue and close each connection.""")
def _():
    import queue
    FakeConnection.opened = 0
    q = queue.Queue()
    conns = [FakeConnection() for _ in range(3)]
    for c in conns:
        q.put(c)
    while not q.empty():
        q.get().close()
    print(all(c.closed for c in conns))
    # mysql.connector pools have no close-all API; connections close when the process exits (or call conn._cnx.close() per connection)

# ---------------- Intermediate ----------------
@T.q(I, "Blocking pool with timeout (offline)", """
mysql.connector raises immediately when the pool is exhausted. Implement a pool whose `get(timeout)` waits up to `timeout` seconds for a free connection and
raises `TimeoutError` otherwise. Test with size 1 and two concurrent users.""")
def _():
    import queue
    import threading
    import time
    FakeConnection.opened = 0

    class BlockingPool:
        def __init__(self, size):
            self.q = queue.Queue()
            for _ in range(size):
                self.q.put(FakeConnection())

        def get(self, timeout):
            try:
                return self.q.get(timeout=timeout)
            except queue.Empty:
                raise TimeoutError("no free connection") from None

        def put(self, c):
            self.q.put(c)

    pool, results = BlockingPool(1), []

    def user(hold, timeout, name):
        try:
            c = pool.get(timeout)
            time.sleep(hold)
            pool.put(c)
            results.append(f"{name} ok")
        except TimeoutError:
            results.append(f"{name} timed out")

    a = threading.Thread(target=user, args=(0.05, 1, "A"))
    a.start()
    time.sleep(0.01)
    b = threading.Thread(target=user, args=(0, 0.01, "B"))
    b.start()
    a.join()
    b.join()
    print(sorted(results))

@T.q(I, "Context manager for pooled connections (offline)", """
Write a `@contextmanager pooled(pool)` that gets a connection, yields it, commits/rolls back (FakeConnection has no transactions — just record the outcome)
and ALWAYS returns it, even when the block raises.""")
def _():
    import queue
    from contextlib import contextmanager
    FakeConnection.opened = 0
    q = queue.Queue()
    q.put(FakeConnection())
    outcomes = []

    @contextmanager
    def pooled(pool):
        conn = pool.get()
        try:
            yield conn
            outcomes.append("commit")
        except Exception:
            outcomes.append("rollback")
            raise
        finally:
            pool.put(conn)

    with pooled(q) as c:
        c.execute("SELECT 1")
    try:
        with pooled(q) as c:
            raise ValueError("bad claim")
    except ValueError:
        pass
    print(outcomes, q.qsize())

@T.q(I, "Threads sharing a pool", """
Use a real `MySQLConnectionPool(pool_size=4)` from 8 threads that each fetch a patient name; threads that find the pool exhausted retry after a short sleep.""",
     run=False)
def _():
    import threading
    import time
    from mysql.connector import errors, pooling
    pool = pooling.MySQLConnectionPool(pool_name="amerimed_i3", pool_size=4, **pool_config())
    names, lock = [], threading.Lock()

    def worker(pid):
        for _ in range(50):
            try:
                conn = pool.get_connection()
                break
            except errors.PoolError:
                time.sleep(0.02)
        try:
            cur = conn.cursor()
            cur.execute("SELECT name FROM patients WHERE patient_id = %s", (pid,))
            with lock:
                names.append(cur.fetchone()[0])
        finally:
            conn.close()

    threads = [threading.Thread(target=worker, args=(100 + i % 8 + 1,)) for i in range(8)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    print(len(names))

@T.q(I, "Health checks (offline)", """
Before handing out a connection, the pool pings it; broken connections are replaced with fresh ones. Implement `get()` doing this with FakeConnection and
show a broken connection being replaced.""")
def _():
    import queue
    FakeConnection.opened = 0

    class HealthyPool:
        def __init__(self, size):
            self.q = queue.Queue()
            for _ in range(size):
                self.q.put(FakeConnection())
            self.replaced = 0

        def get(self):
            c = self.q.get()
            if not c.ping():
                c.close()
                c = FakeConnection()
                self.replaced += 1
            return c

        def put(self, c):
            self.q.put(c)

    pool = HealthyPool(2)
    c = pool.get()
    c.healthy = False  # the server dropped this connection while it was idle
    pool.put(c)
    seen = []
    for _ in range(2):
        conn = pool.get()
        seen.append(conn.execute("SELECT 1"))
        pool.put(conn)
    print(seen, "replaced:", pool.replaced)

@T.q(I, "Session reset", """
Show why `pool_reset_session=True` (default) matters: a session variable set by one user (`SET @clinic = 'TX'`) must not leak to the next user of the same
pooled connection. Query it before and after returning the connection.""", run=False)
def _():
    from mysql.connector import pooling
    pool = pooling.MySQLConnectionPool(pool_name="amerimed_i5", pool_size=1, pool_reset_session=True, **pool_config())
    conn = pool.get_connection()
    cur = conn.cursor()
    cur.execute("SET @clinic = 'TX'")
    cur.execute("SELECT @clinic")
    print("first user:", cur.fetchone()[0])
    conn.close()
    conn = pool.get_connection()
    cur = conn.cursor()
    cur.execute("SELECT @clinic")
    print("next user:", cur.fetchone()[0])
    conn.close()

@T.q(I, "Leak detection (offline)", """
Add leak detection to a pool: track checked-out connections with timestamps; a `report(now)` method lists connections held longer than N seconds. Simulate
one leaked connection with a fake clock.""")
def _():
    FakeConnection.opened = 0

    class TrackingPool:
        def __init__(self, size, clock):
            self.free = [FakeConnection() for _ in range(size)]
            self.out, self.clock = {}, clock

        def get(self, who):
            c = self.free.pop()
            self.out[c.id] = (who, self.clock())
            return c

        def put(self, c):
            self.out.pop(c.id)
            self.free.append(c)

        def report(self, max_age):
            now = self.clock()
            return [(cid, who, now - t) for cid, (who, t) in self.out.items() if now - t > max_age]

    now = [0]
    pool = TrackingPool(3, lambda: now[0])
    a = pool.get("census_report")
    b = pool.get("claims_api")
    now[0] = 5
    pool.put(b)
    now[0] = 120
    print(pool.report(max_age=60))

@T.q(I, "Pool metrics (offline)", """
Instrument a pool to record wait times and utilisation (max checked out at once) across 20 simulated requests with random hold times from 3 threads; print the
peak utilisation and whether it ever exceeded the pool size.""")
def _():
    import queue
    import random
    import threading
    import time
    FakeConnection.opened = 0
    size, q = 2, queue.Queue()
    for _ in range(size):
        q.put(FakeConnection())
    stats = {"out": 0, "peak": 0, "waits": []}
    lock = threading.Lock()
    rng = random.Random(3)

    def request():
        start = time.perf_counter()
        c = q.get()
        with lock:
            stats["waits"].append(time.perf_counter() - start)
            stats["out"] += 1
            stats["peak"] = max(stats["peak"], stats["out"])
        time.sleep(rng.uniform(0.001, 0.005))
        with lock:
            stats["out"] -= 1
        q.put(c)

    threads = [threading.Thread(target=lambda: [request() for _ in range(7)]) for _ in range(3)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    print("peak:", stats["peak"], "exceeded size:", stats["peak"] > size, "requests:", len(stats["waits"]))

@T.q(I, "Pooled transactions", """
Run a transaction on a pooled connection (`conn.start_transaction()`), roll back on error, and make sure the connection goes back to the pool either way.""",
     run=False)
def _():
    from mysql.connector import Error, pooling
    pool = pooling.MySQLConnectionPool(pool_name="amerimed_i8", pool_size=2, **pool_config())
    conn = pool.get_connection()
    try:
        conn.start_transaction()
        cur = conn.cursor()
        cur.execute("UPDATE claims SET paid = paid - 10 WHERE claim_id = %s", ("C-5002",))
        cur.execute("UPDATE claims SET paid = paid + 10 WHERE claim_id = %s", ("C-NOPE",))
        if cur.rowcount != 1:
            raise Error("target claim missing")
        conn.commit()
    except Error as e:
        conn.rollback()
        print("rolled back:", e)
    finally:
        conn.close()

@T.q(I, "Multiple pools", """
Keep separate pools for read traffic (replica host) and write traffic (primary host) and route queries by type with a helper `run(sql, params, write=False)`.""",
     run=False)
def _():
    import os
    from mysql.connector import pooling
    write_pool = pooling.MySQLConnectionPool(pool_name="amerimed_write", pool_size=3, **pool_config())
    read_pool = pooling.MySQLConnectionPool(pool_name="amerimed_read", pool_size=6,
                                            **pool_config(host=os.environ.get("MYSQL_REPLICA_HOST", "localhost")))

    def run(sql, params=(), write=False):
        pool = write_pool if write else read_pool
        with pool.get_connection() as conn, conn.cursor() as cur:
            cur.execute(sql, params)
            if write:
                conn.commit()
                return cur.rowcount
            return cur.fetchall()

    print(run("SELECT COUNT(*) FROM claims"))
    print(run("UPDATE claims SET status = status WHERE claim_id = %s", ("C-5001",), write=True))

@T.q(I, "Retry when the pool is exhausted (offline)", """
Write `get_with_retry(get_fn, attempts, delay, sleep)` that retries a `get_connection` function raising `PoolError` and test it with a fake that fails twice.""")
def _():
    from mysql.connector import errors
    calls = []

    def fake_get():
        calls.append(1)
        if len(calls) < 3:
            raise errors.PoolError("Failed getting connection; pool exhausted")
        return "connection"

    def get_with_retry(get_fn, attempts=5, delay=0.05, sleep=lambda s: None):
        for i in range(attempts):
            try:
                return get_fn()
            except errors.PoolError:
                if i == attempts - 1:
                    raise
                sleep(delay * (i + 1))

    print(get_with_retry(fake_get), len(calls))

@T.q(I, "Connection lifetime (offline)", """
Recycle pooled connections older than `max_lifetime` seconds (servers and proxies drop long-lived connections). Implement `get()` that replaces expired
FakeConnections using a fake clock, and show recycling.""")
def _():
    FakeConnection.opened = 0

    class RecyclingPool:
        def __init__(self, size, max_lifetime, clock):
            self.clock, self.max_lifetime = clock, max_lifetime
            self.free = [(FakeConnection(), clock()) for _ in range(size)]

        def get(self):
            conn, born = self.free.pop(0)
            if self.clock() - born > self.max_lifetime:
                conn.close()
                conn, born = FakeConnection(), self.clock()
            return conn, born

        def put(self, item):
            self.free.append(item)

    now = [0]
    pool = RecyclingPool(1, max_lifetime=300, clock=lambda: now[0])
    ids = []
    for t in (0, 100, 400, 450):
        now[0] = t
        item = pool.get()
        ids.append(item[0].id)
        pool.put(item)
    print(ids)

@T.q(I, "Pooled data access class", """
Write a `PatientDAO` class that receives a pool in its constructor and implements `get(pid)` and `search(state)` using pooled connections and dictionary
cursors.""", run=False)
def _():
    from mysql.connector import pooling

    class PatientDAO:
        def __init__(self, pool):
            self.pool = pool

        def _query(self, sql, params):
            with self.pool.get_connection() as conn, conn.cursor(dictionary=True) as cur:
                cur.execute(sql, params)
                return cur.fetchall()

        def get(self, pid):
            rows = self._query("SELECT * FROM patients WHERE patient_id = %s", (pid,))
            return rows[0] if rows else None

        def search(self, state):
            return self._query("SELECT patient_id, name FROM patients WHERE state = %s ORDER BY name", (state,))

    dao = PatientDAO(pooling.MySQLConnectionPool(pool_name="amerimed_i12", pool_size=2, **pool_config()))
    print(dao.get(101)["name"], dao.search("TX"))

@T.q(I, "Testing code that uses a pool (offline)", """
Unit-test `PatientDAO.search` from the previous question by passing a fake pool whose `get_connection()` returns a MagicMock connection with a canned cursor
result; assert the SQL parameters.""")
def _():
    from unittest.mock import MagicMock

    class PatientDAO:
        def __init__(self, pool):
            self.pool = pool

        def search(self, state):
            with self.pool.get_connection() as conn, conn.cursor(dictionary=True) as cur:
                cur.execute("SELECT patient_id, name FROM patients WHERE state = %s ORDER BY name", (state,))
                return cur.fetchall()

    pool = MagicMock()
    conn = pool.get_connection.return_value.__enter__.return_value
    cur = conn.cursor.return_value.__enter__.return_value
    cur.fetchall.return_value = [{"patient_id": 105, "name": "Emily Davis"}]
    print(PatientDAO(pool).search("TX"), cur.execute.call_args.args[1])

@T.q(I, "SQLAlchemy engine pools (concept)", """
Show the SQLAlchemy equivalent: `create_engine("mysql+pymysql://...", pool_size=5, max_overflow=10, pool_pre_ping=True, pool_recycle=1800)` and use it for a
query. Explain each setting in comments.""", run=False)
def _():
    import os
    from sqlalchemy import create_engine, text
    engine = create_engine(
        f"mysql+pymysql://{os.environ.get('MYSQL_USER', 'root')}:{os.environ['MYSQL_PASSWORD']}@"
        f"{os.environ.get('MYSQL_HOST', 'localhost')}/{os.environ.get('MYSQL_DATABASE', 'amerimed')}",
        pool_size=5,        # connections kept open
        max_overflow=10,    # extra temporary connections under load
        pool_pre_ping=True,  # test each connection before use (replaces dead ones)
        pool_recycle=1800,  # recycle connections older than 30 min
    )
    with engine.connect() as conn:
        print(conn.execute(text("SELECT COUNT(*) FROM claims")).scalar())

@T.q(I, "Fair queueing (offline)", """
When many threads wait for a pool, show that `queue.Queue` hands out connections in FIFO order of `get()` calls: record the order in which 5 waiting threads
obtained the single connection.""")
def _():
    import queue
    import threading
    import time
    q, order = queue.Queue(), []
    q.put("conn")
    holder = q.get()
    threads = []
    for i in range(5):
        t = threading.Thread(target=lambda i=i: (order.append(i), q.put(q.get())))
        threads.append(t)
        t.start()
        time.sleep(0.01)  # make the waiting order deterministic
    q.put(holder)
    for t in threads:
        t.join()
    print(order)

# ---------------- Advanced ----------------
@T.q(A, "A production-style pool (offline)", """
Implement a thread-safe pool with: min/max size, lazy growth up to max, blocking get with timeout, health check on borrow, max lifetime, and `close()` that
drains everything. Exercise it from 6 threads with FakeConnections and print the stats.""")
def _():
    import threading
    import time
    FakeConnection.opened = 0

    class Pool:
        def __init__(self, factory, min_size=1, max_size=3, max_lifetime=60, clock=time.monotonic):
            self.factory, self.max_size, self.max_lifetime, self.clock = factory, max_size, max_lifetime, clock
            self.cond = threading.Condition()
            self.idle, self.total, self.closed = [], 0, False
            for _ in range(min_size):
                self.idle.append((factory(), clock()))
                self.total += 1

        def get(self, timeout=1.0):
            deadline = time.monotonic() + timeout
            with self.cond:
                while True:
                    if self.closed:
                        raise RuntimeError("pool closed")
                    if self.idle:
                        conn, born = self.idle.pop()
                        if conn.ping() and self.clock() - born <= self.max_lifetime:
                            return conn, born
                        conn.close()
                        self.total -= 1
                        continue
                    if self.total < self.max_size:
                        self.total += 1
                        return self.factory(), self.clock()
                    remaining = deadline - time.monotonic()
                    if remaining <= 0 or not self.cond.wait(remaining):
                        raise TimeoutError("pool exhausted")

        def put(self, item):
            with self.cond:
                self.idle.append(item)
                self.cond.notify()

        def close(self):
            with self.cond:
                self.closed = True
                for conn, _ in self.idle:
                    conn.close()
                self.idle.clear()

    pool, done, lock = Pool(FakeConnection), [], threading.Lock()

    def worker():
        for _ in range(5):
            item = pool.get(timeout=2)
            item[0].execute("SELECT 1")
            time.sleep(0.002)
            pool.put(item)
            with lock:
                done.append(1)

    threads = [threading.Thread(target=worker) for _ in range(6)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    print(len(done), "opened:", FakeConnection.opened, "<= max 3:", FakeConnection.opened <= 3)
    pool.close()

@T.q(A, "Load testing a pool (offline)", """
Simulate traffic (200 requests from 10 threads, each holding a connection 1-3 ms) against pools of size 1, 3 and 10 and measure total time; show the point of
diminishing returns.""")
def _():
    import queue
    import random
    import threading
    import time

    def run(size):
        q = queue.Queue()
        for _ in range(size):
            q.put(object())
        rng = random.Random(1)
        holds = [rng.uniform(0.001, 0.003) for _ in range(200)]
        it = iter(holds)
        lock = threading.Lock()

        def worker():
            while True:
                with lock:
                    hold = next(it, None)
                if hold is None:
                    return
                c = q.get()
                time.sleep(hold)
                q.put(c)

        start = time.perf_counter()
        ts = [threading.Thread(target=worker) for _ in range(10)]
        for t in ts:
            t.start()
        for t in ts:
            t.join()
        return time.perf_counter() - start

    times = {size: run(size) for size in (1, 3, 10)}
    print("size 3 much faster than 1:", times[3] < times[1] / 2, "| 10 vs 3 gain smaller:", times[1] / times[3] > times[3] / times[10])

@T.q(A, "Async pools (concept)", """
Show the asyncio equivalent with `aiomysql.create_pool(minsize=1, maxsize=5, ...)` and `async with pool.acquire() as conn` for concurrent requests in an
async web API.""", run=False)
def _():
    import asyncio
    import os
    import aiomysql

    async def main():
        pool = await aiomysql.create_pool(host=os.environ.get("MYSQL_HOST", "localhost"), user=os.environ.get("MYSQL_USER", "root"),
                                          password=os.environ["MYSQL_PASSWORD"], db=os.environ.get("MYSQL_DATABASE", "amerimed"),
                                          minsize=1, maxsize=5)

        async def name(pid):
            async with pool.acquire() as conn, conn.cursor() as cur:
                await cur.execute("SELECT name FROM patients WHERE patient_id = %s", (pid,))
                return (await cur.fetchone())[0]

        names = await asyncio.gather(*(name(p) for p in range(101, 106)))
        pool.close()
        await pool.wait_closed()
        return names

    print(asyncio.run(main()))

@T.q(A, "Async pool from scratch (offline)", """
Implement a tiny async pool with `asyncio.Queue` of fake connections and an `acquire()` async context manager; run 10 concurrent "queries" with size 3 and
print the peak concurrency.""")
def _():
    import asyncio
    from contextlib import asynccontextmanager

    class AsyncPool:
        def __init__(self, size):
            self.q = asyncio.Queue()
            for i in range(size):
                self.q.put_nowait(f"conn{i}")

        @asynccontextmanager
        async def acquire(self):
            conn = await self.q.get()
            try:
                yield conn
            finally:
                self.q.put_nowait(conn)

    async def main():
        pool, state = AsyncPool(3), {"active": 0, "peak": 0}

        async def query(i):
            async with pool.acquire():
                state["active"] += 1
                state["peak"] = max(state["peak"], state["active"])
                await asyncio.sleep(0.005)
                state["active"] -= 1

        await asyncio.gather(*(query(i) for i in range(10)))
        return state["peak"]

    print("peak concurrency:", asyncio.run(main()))

@T.q(A, "Graceful shutdown (offline)", """
On shutdown, stop handing out connections, wait (with a deadline) for borrowed ones to come back, then close everything; report connections that were not
returned in time. Simulate with threads and FakeConnections.""")
def _():
    import threading
    import time
    FakeConnection.opened = 0

    class ShutdownPool:
        def __init__(self, size):
            self.idle = [FakeConnection() for _ in range(size)]
            self.borrowed, self.lock, self.closing = set(), threading.Lock(), False

        def get(self):
            with self.lock:
                if self.closing:
                    raise RuntimeError("shutting down")
                c = self.idle.pop()
                self.borrowed.add(c)
                return c

        def put(self, c):
            with self.lock:
                self.borrowed.discard(c)
                self.idle.append(c)

        def shutdown(self, deadline):
            self.closing = True
            end = time.monotonic() + deadline
            while self.borrowed and time.monotonic() < end:
                time.sleep(0.005)
            for c in self.idle:
                c.close()
            return [c.id for c in self.borrowed]

    pool = ShutdownPool(3)
    quick, slow = pool.get(), pool.get()
    threading.Timer(0.01, pool.put, args=(quick,)).start()
    threading.Timer(0.5, pool.put, args=(slow,)).start()
    print("not returned in time:", pool.shutdown(deadline=0.05))

@T.q(A, "Per-tenant pools (offline)", """
AmeriMed hosts several clinics with separate databases. Build a `PoolRegistry` that lazily creates one pool per clinic (thread-safe), with a global cap on
total connections; show pools created on demand and the cap enforced.""")
def _():
    import threading

    class PoolRegistry:
        def __init__(self, per_pool, total_cap):
            self.per_pool, self.total_cap, self.pools, self.lock = per_pool, total_cap, {}, threading.Lock()

        def get_pool(self, clinic):
            with self.lock:
                if clinic not in self.pools:
                    if (len(self.pools) + 1) * self.per_pool > self.total_cap:
                        raise RuntimeError(f"cannot create pool for {clinic}: connection cap {self.total_cap} reached")
                    self.pools[clinic] = {"clinic": clinic, "size": self.per_pool}
                return self.pools[clinic]

    reg = PoolRegistry(per_pool=4, total_cap=10)
    for clinic in ("austin", "houston", "austin", "dallas"):
        try:
            print(clinic, reg.get_pool(clinic)["size"], sorted(reg.pools))
        except RuntimeError as e:
            print(e)

@T.q(A, "Circuit breaker around a pool (offline)", """
When the database is down, every request waiting on the pool makes things worse. Add a circuit breaker: after 3 consecutive connection failures, fail fast
for a cooldown (fake clock) before trying again.""")
def _():
    class Breaker:
        def __init__(self, threshold, cooldown, clock):
            self.threshold, self.cooldown, self.clock, self.failures, self.open_until = threshold, cooldown, clock, 0, None

        def call(self, fn):
            if self.open_until is not None and self.clock() < self.open_until:
                return "fail fast"
            try:
                result = fn()
                self.failures, self.open_until = 0, None
                return result
            except ConnectionError:
                self.failures += 1
                if self.failures >= self.threshold:
                    self.open_until = self.clock() + self.cooldown
                return "connection failed"

    now, db_up = [0], [False]

    def get_conn():
        if not db_up[0]:
            raise ConnectionError("db down")
        return "got connection"

    b = Breaker(3, 30, lambda: now[0])
    results = [b.call(get_conn) for _ in range(5)]
    now[0], db_up[0] = 31, True
    results.append(b.call(get_conn))
    print(results)

@T.q(A, "Comparing pool implementations (offline)", """
Compare mysql.connector's pool, SQLAlchemy's QueuePool and a custom pool on features (blocking wait, overflow, pre-ping, recycle, async) by printing a
feature matrix table.""")
def _():
    rows = [("feature", "mysql.connector", "SQLAlchemy QueuePool", "custom pool"),
            ("blocks when exhausted", "no (PoolError)", "yes (pool_timeout)", "yes"),
            ("overflow connections", "no", "yes (max_overflow)", "optional"),
            ("health check", "reset only", "pool_pre_ping", "ping on borrow"),
            ("recycle old connections", "no", "pool_recycle", "max_lifetime"),
            ("async support", "no", "AsyncEngine", "asyncio.Queue version")]
    for r in rows:
        print(" | ".join(f"{c:<24}" for c in r))

@T.q(A, "Monitoring endpoint (offline)", """
Expose pool statistics (size, idle, borrowed, waits, timeouts) as a JSON dict suitable for a `/health` endpoint, computed from a simulated pool state, and
mark the service degraded when utilisation > 90% or any timeouts occurred.""")
def _():
    import json

    def health(stats):
        util = stats["borrowed"] / stats["size"]
        status = "degraded" if util > 0.9 or stats["timeouts"] > 0 else "ok"
        return json.dumps({**stats, "utilisation": round(util, 2), "status": status})

    print(health({"size": 10, "idle": 4, "borrowed": 6, "waits": 12, "timeouts": 0}))
    print(health({"size": 10, "idle": 0, "borrowed": 10, "waits": 340, "timeouts": 3}))

@T.q(A, "Testing pool behaviour under failure (offline)", """
Write tests (plain asserts) for the BlockingPool/HealthyPool ideas: exhausted pool times out, broken connections are replaced, and a connection is returned
even when the user's code raises.""")
def _():
    import queue
    from contextlib import contextmanager
    FakeConnection.opened = 0

    class Pool:
        def __init__(self, size):
            self.q = queue.Queue()
            for _ in range(size):
                self.q.put(FakeConnection())

        @contextmanager
        def connection(self, timeout=0.01):
            try:
                c = self.q.get(timeout=timeout)
            except queue.Empty:
                raise TimeoutError from None
            if not c.ping():
                c = FakeConnection()
            try:
                yield c
            finally:
                self.q.put(c)

    p = Pool(1)
    with p.connection():
        try:
            with p.connection():
                raise AssertionError("should have timed out")
        except TimeoutError:
            pass
    try:
        with p.connection() as c:
            c.healthy = False
            raise ValueError("user error")
    except ValueError:
        pass
    assert p.q.qsize() == 1
    with p.connection() as c:
        assert c.ping()
    print("pool tests passed, connections opened:", FakeConnection.opened)

@T.q(A, "Connection storms (offline)", """
After a database restart, all app instances reconnect at once ("thundering herd"). Show how adding jittered backoff spreads reconnect attempts: simulate 50
clients' first retry times with and without jitter and compare how many land in the same 100 ms bucket.""")
def _():
    import random
    from collections import Counter
    rng = random.Random(42)
    no_jitter = [1.0 for _ in range(50)]
    with_jitter = [rng.uniform(0, 2.0) for _ in range(50)]

    def worst_bucket(times):
        return max(Counter(int(t * 10) for t in times).values())

    print("max clients in one 100 ms bucket: without jitter", worst_bucket(no_jitter), "| with jitter", worst_bucket(with_jitter))

@T.q(A, "Pool in a web app (concept)", """
Show where the pool lives in a small Flask-style app: created once at startup (module level or app factory), borrowed per request, returned in a teardown
handler. Write it as plain functions simulating requests with FakeConnections.""")
def _():
    import queue
    FakeConnection.opened = 0
    APP = {"pool": None}
    request_ctx = {}

    def create_app(pool_size=2):
        q = queue.Queue()
        for _ in range(pool_size):
            q.put(FakeConnection())
        APP["pool"] = q

    def before_request():
        request_ctx["db"] = APP["pool"].get(timeout=1)

    def teardown_request():
        conn = request_ctx.pop("db", None)
        if conn is not None:
            APP["pool"].put(conn)

    def handle(path):
        before_request()
        try:
            return request_ctx["db"].execute(f"SELECT for {path}")
        finally:
            teardown_request()

    create_app()
    print([handle(p) for p in ("/patients/101", "/claims", "/patients/102")], "opened:", FakeConnection.opened)

@T.q(A, "Read-your-writes routing (offline)", """
With a primary pool and a replica pool, a user who just wrote data may read stale data from the replica (replication lag). Implement a router that sends a
user's reads to the primary for N seconds after their last write (fake clock), otherwise to the replica.""")
def _():
    class Router:
        def __init__(self, stickiness_s, clock):
            self.stickiness, self.clock, self.last_write = stickiness_s, clock, {}

        def route(self, user, is_write):
            if is_write:
                self.last_write[user] = self.clock()
                return "primary"
            recent = self.clock() - self.last_write.get(user, -10**9) < self.stickiness
            return "primary" if recent else "replica"

    now = [0]
    r = Router(5, lambda: now[0])
    events = [(0, "nurse01", False), (1, "nurse01", True), (2, "nurse01", False), (3, "dr_reed", False), (7, "nurse01", False)]
    out = []
    for t, user, write in events:
        now[0] = t
        out.append((t, user, "write" if write else "read", r.route(user, write)))
    print(out)

@T.q(A, "Statement timeouts per checkout (offline)", """
Protect the pool from slow queries that hold connections: wrap each borrowed connection so queries longer than a limit are reported (simulated durations),
and the connection is still returned. Count slow queries per caller.""")
def _():
    import queue
    from collections import Counter
    from contextlib import contextmanager
    q = queue.Queue()
    q.put("conn1")
    slow = Counter()

    @contextmanager
    def borrow(caller, limit_s=0.5):
        conn = q.get()
        timings = []
        try:
            yield lambda sql, simulated_s: timings.append((sql, simulated_s))
        finally:
            for sql, dur in timings:
                if dur > limit_s:
                    slow[caller] += 1
            q.put(conn)

    with borrow("census_report") as run:
        run("SELECT ... big join", 2.4)
        run("SELECT 1", 0.01)
    with borrow("claims_api") as run:
        run("SELECT claim", 0.02)
    print(dict(slow), q.qsize())

@T.q(A, "Choosing pool settings (offline)", """
Write a function that recommends pool settings from workload numbers (peak RPS, p95 query time, app instances, DB max_connections): pool_size, overflow, get
timeout (2 × p95 query time, min 1 s) and recycle (below the server's wait_timeout). Print for two workloads.""")
def _():
    import math

    def recommend(peak_rps, p95_s, instances, max_connections, server_wait_timeout=28800):
        per_instance_cap = max_connections // instances
        size = max(2, min(math.ceil(peak_rps * p95_s * 1.5 / instances), per_instance_cap))
        overflow = max(0, min(size // 2, per_instance_cap - size))
        return {"pool_size": size, "max_overflow": overflow, "pool_timeout_s": max(1, round(2 * p95_s, 1)),
                "pool_recycle_s": min(1800, server_wait_timeout - 60)}

    print(recommend(peak_rps=300, p95_s=0.05, instances=3, max_connections=151))
    print(recommend(peak_rps=3000, p95_s=0.2, instances=6, max_connections=500, server_wait_timeout=600))


# ---------------- Expert ----------------
def _sqlite_pool_factory(path):
    """Helper used by the Expert answers: returns a function that opens a new SQLite connection to `path`
    (thread-safe enough for the demos). It stands in for `mysql.connector.connect(**config)`."""
    import sqlite3

    def connect():
        return sqlite3.connect(path, check_same_thread=False, timeout=5)
    return connect


@T.q(E, "Why connection pools (build a thread-safe pool from scratch)", """
To understand what `MySQLConnectionPool` does, build your own `Pool(factory, size, timeout)` with a `queue.Queue`:
connections are created lazily up to `size`; `get()` waits at most `timeout` seconds and then raises `PoolExhausted`;
connections are returned with a context manager (`with pool.connection() as conn:`), even when the block raises; a
**health check** (`SELECT 1`) on checkout replaces broken connections; and `stats()` reports created, in use, idle and
total waits. Run 20 threads doing short queries against a pool of 3.

Acceptance checks:

```python
pool = Pool(_sqlite_pool_factory("pool.db"), size=3, timeout=2)
results = run_threads(pool, 20)
assert results == list(range(20)) and pool.stats()["created"] == 3 and pool.stats()["in_use"] == 0
with pool.connection() as c1, pool.connection() as c2, pool.connection() as c3:
    try:
        Pool.get(pool, timeout=0.1); raise AssertionError
    except PoolExhausted:
        pass
broken = pool._idle.get(); broken.close(); pool._idle.put(broken)          # simulate a dropped connection
with pool.connection() as conn:
    assert conn.execute("SELECT 1").fetchone() == (1,)
assert pool.stats()["replaced"] >= 1
```""")
def _():
    import contextlib
    import queue
    import threading

    class PoolExhausted(Exception):
        pass

    class Pool:
        def __init__(self, factory, size, timeout=5):
            self.factory, self.size, self.timeout = factory, size, timeout
            self._idle, self._lock = queue.LifoQueue(), threading.Lock()
            self._created = self._in_use = self._waits = self._replaced = 0

        def _healthy(self, conn):
            try:
                conn.execute("SELECT 1")
                return True
            except Exception:
                return False

        def get(self, timeout=None):
            with self._lock:
                if self._idle.empty() and self._created < self.size:
                    self._created += 1
                    self._in_use += 1
                    return self.factory()
            try:
                conn = self._idle.get(timeout=self.timeout if timeout is None else timeout)
            except queue.Empty:
                raise PoolExhausted(f"no connection free after {timeout or self.timeout}s") from None
            with self._lock:
                self._waits += 1
                self._in_use += 1
            if not self._healthy(conn):
                with self._lock:
                    self._replaced += 1
                conn = self.factory()
            return conn

        def put(self, conn):
            with self._lock:
                self._in_use -= 1
            self._idle.put(conn)

        @contextlib.contextmanager
        def connection(self):
            conn = self.get()
            try:
                yield conn
            finally:
                self.put(conn)  # returned even if the block raised

        def stats(self):
            return {"created": self._created, "in_use": self._in_use, "idle": self._idle.qsize(),
                    "waits": self._waits, "replaced": self._replaced}

    def run_threads(pool, n):
        results, lock = [], threading.Lock()

        def work(i):
            with pool.connection() as conn:
                value = conn.execute("SELECT ?", (i,)).fetchone()[0]
            with lock:
                results.append(value)

        threads = [threading.Thread(target=work, args=(i,)) for i in range(n)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        return sorted(results)

    pool = Pool(_sqlite_pool_factory("pool.db"), size=3, timeout=2)
    results = run_threads(pool, 20)
    print(pool.stats())
    assert results == list(range(20)) and pool.stats()["created"] == 3 and pool.stats()["in_use"] == 0
    with pool.connection() as c1, pool.connection() as c2, pool.connection() as c3:
        try:
            Pool.get(pool, timeout=0.1)
            raise AssertionError
        except PoolExhausted as e:
            print("PoolExhausted:", e)
    broken = pool._idle.get()
    broken.close()
    pool._idle.put(broken)
    with pool.connection() as conn:
        assert conn.execute("SELECT 1").fetchone() == (1,)
    assert pool.stats()["replaced"] >= 1


@T.q(E, "Returning connections (session state must be reset)", """
A pooled connection keeps its **session state**: an uncommitted transaction, temporary tables, session variables. If a
request forgets to commit, the next borrower inherits its open transaction (and its locks). Demonstrate this with a
minimal pool on SQLite: borrower A inserts without committing and returns the connection; borrower B on the same
connection sees the uncommitted row and its own commit accidentally commits A's work. Then add `reset_session(conn)`
on return (`rollback()` plus dropping temp tables, like `pool_reset_session=True` in mysql-connector) and show the
problem is gone.

Acceptance checks:

```python
assert leaky_demo(reset=False) == {"b_sees_a_row": True, "a_row_committed": True}
assert leaky_demo(reset=True) == {"b_sees_a_row": False, "a_row_committed": False}
```""")
def _():
    import queue
    import sqlite3

    def reset_session(conn):
        conn.rollback()
        temps = [r[0] for r in conn.execute("SELECT name FROM sqlite_temp_master WHERE type = 'table'")]
        for name in temps:
            conn.execute(f'DROP TABLE temp."{name}"')

    def leaky_demo(reset):
        path = f"leaky_{reset}.db"
        setup = sqlite3.connect(path)
        setup.execute("DROP TABLE IF EXISTS notes")
        setup.execute("CREATE TABLE notes (txt TEXT)")
        setup.commit()
        setup.close()
        pool = queue.Queue()
        pool.put(sqlite3.connect(path))

        def give_back(conn):
            if reset:
                reset_session(conn)
            pool.put(conn)

        a = pool.get()  # request A forgets to commit
        a.execute("INSERT INTO notes VALUES ('draft from A')")
        a.execute("CREATE TEMP TABLE scratch (x)")
        give_back(a)

        b = pool.get()  # request B gets the same connection
        sees = b.execute("SELECT COUNT(*) FROM notes").fetchone()[0] == 1
        b.execute("INSERT INTO notes VALUES ('note from B')")
        b.commit()
        give_back(b)

        check = sqlite3.connect(path)
        committed = check.execute("SELECT COUNT(*) FROM notes WHERE txt LIKE '%A'").fetchone()[0] == 1
        check.close()
        pool.get().close()
        return {"b_sees_a_row": sees, "a_row_committed": committed}

    print("without reset:", leaky_demo(reset=False))
    print("with reset:   ", leaky_demo(reset=True))
    assert leaky_demo(reset=False) == {"b_sees_a_row": True, "a_row_committed": True}
    assert leaky_demo(reset=True) == {"b_sees_a_row": False, "a_row_committed": False}


@T.q(E, "Pool size and exhaustion (finding leaks)", """
A connection leak (code that never returns a connection) slowly exhausts the pool. Add **leak detection** to a pool:
record the stack (`traceback.extract_stack`) and checkout time of every borrowed connection, and `leaks(older_than)`
returns the file/line/function that borrowed each connection held longer than the limit. Use `weakref.finalize` so a
connection object that is garbage-collected without being returned is reported too. Show both kinds of leak.

Acceptance checks:

```python
import gc
pool = TrackingPool(_sqlite_pool_factory("leak.db"), size=2, clock=lambda: now[0])
now = [0.0]
good_request(pool); leaky_request(pool)
now[0] = 31
report = pool.leaks(older_than=30)
assert len(report) == 1 and report[0]["function"] == "leaky_request" and report[0]["held"] == 31
forgotten_request(pool); gc.collect()
assert pool.gc_leaks == ["forgotten_request"]
```""")
def _():
    import gc
    import traceback
    import weakref

    class Handle:
        """What the pool hands out: wraps the real connection so we can see when it is garbage collected."""
        def __init__(self, conn):
            self.conn = conn

        def execute(self, *args):
            return self.conn.execute(*args)

    class TrackingPool:
        def __init__(self, factory, size, clock):
            self.factory, self.size, self.clock = factory, size, clock
            self.out, self.gc_leaks = {}, []

        def get(self):
            if len(self.out) >= self.size:
                raise RuntimeError("pool exhausted: " + ", ".join(v["function"] for v in self.out.values()))
            handle = Handle(self.factory())
            caller = traceback.extract_stack(limit=2)[0]  # the function that called get()
            info = {"file": caller.filename.rsplit("/", 1)[-1], "line": caller.lineno, "function": caller.name,
                    "since": self.clock()}
            key = id(handle)
            self.out[key] = info
            weakref.finalize(handle, self._collected, key)
            return handle

        def put(self, handle):
            self.out.pop(id(handle), None)
            handle.conn.close()

        def _collected(self, key):
            info = self.out.pop(key, None)
            if info:  # garbage-collected while still checked out: a leak
                self.gc_leaks.append(info["function"])

        def leaks(self, older_than):
            now = self.clock()
            return [{**info, "held": now - info["since"]} for info in self.out.values()
                    if now - info["since"] > older_than]

    keep = []

    def good_request(pool):
        conn = pool.get()
        conn.execute("SELECT 1")
        pool.put(conn)

    def leaky_request(pool):
        conn = pool.get()
        keep.append(conn)  # stored somewhere, never returned

    def forgotten_request(pool):
        conn = pool.get()
        conn.execute("SELECT 1")  # forgot pool.put(conn); conn goes out of scope

    now = [0.0]
    pool = TrackingPool(_sqlite_pool_factory("leak.db"), size=2, clock=lambda: now[0])
    good_request(pool)
    leaky_request(pool)
    now[0] = 31
    report = pool.leaks(older_than=30)
    print(report)
    assert len(report) == 1 and report[0]["function"] == "leaky_request" and report[0]["held"] == 31
    forgotten_request(pool)
    gc.collect()
    print("garbage-collected while checked out:", pool.gc_leaks)
    assert pool.gc_leaks == ["forgotten_request"]
    keep[0].conn.close()


@T.q(E, "A pool module used by callers (sizing with a load simulation)", """
How big should the pool be? Simulate 40 requests arriving at once, each holding a connection for 50 ms of "query time",
against pool sizes 1, 2, 4, 8 and 16 (use a `threading.BoundedSemaphore` as the pool and `time.sleep` for the query).
Measure total time and the average **wait** for a connection. Show that time drops as the pool grows but stops
improving once the pool is larger than the database can serve (simulate a database that runs at most 4 queries at
once with a second semaphore). Return the table and the smallest size within 10% of the best time.

Acceptance checks:

```python
table, best = sizing()
assert [row["size"] for row in table] == [1, 2, 4, 8, 16]
assert table[0]["seconds"] > table[2]["seconds"] * 3
assert abs(table[3]["seconds"] - table[2]["seconds"]) < table[2]["seconds"] * 0.35
assert best == 4
```""")
def _():
    import threading
    import time

    def run(size, requests=40, query=0.05, db_limit=4):
        pool, db = threading.BoundedSemaphore(size), threading.BoundedSemaphore(db_limit)
        waits, lock = [], threading.Lock()

        def request():
            t0 = time.perf_counter()
            with pool:
                waited = time.perf_counter() - t0
                with db:  # the database itself can only run db_limit queries at a time
                    time.sleep(query)
            with lock:
                waits.append(waited)

        start = time.perf_counter()
        threads = [threading.Thread(target=request) for _ in range(requests)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        return {"size": size, "seconds": round(time.perf_counter() - start, 3),
                "avg_wait_ms": round(1000 * sum(waits) / len(waits), 1)}

    def sizing():
        table = [run(size) for size in (1, 2, 4, 8, 16)]
        fastest = min(r["seconds"] for r in table)
        best = next(r["size"] for r in table if r["seconds"] <= fastest * 1.10)
        return table, best

    table, best = sizing()
    for row in table:
        print(row)
    print("smallest good size:", best)
    assert [row["size"] for row in table] == [1, 2, 4, 8, 16]
    assert table[0]["seconds"] > table[2]["seconds"] * 3
    assert abs(table[3]["seconds"] - table[2]["seconds"]) < table[2]["seconds"] * 0.35
    assert best == 4


@T.q(E, "Getting connections (configuration, retries and a mysql-connector pool wrapper)", """
Write a `connpool.py`-style module function `make_pool(env)` that builds a `mysql.connector.pooling.MySQLConnectionPool`
from environment variables (`AMERIMED_DB_HOST`, `..._PORT` int, `..._USER`, `..._PASSWORD`, `..._NAME`,
`..._POOL_SIZE` default 5, max 32), validating everything **before** connecting and never logging the password. Add
`get_connection_with_retry(pool, attempts=3)` that retries `mysql.connector.errors.PoolError` (pool exhausted) with a
short backoff. Test with `unittest.mock.patch` on `MySQLConnectionPool` so no server is needed.

Acceptance checks:

```python
from unittest import mock
import mysql.connector
env = {"AMERIMED_DB_HOST": "db.local", "AMERIMED_DB_PORT": "3306", "AMERIMED_DB_USER": "app",
       "AMERIMED_DB_PASSWORD": "s3cret", "AMERIMED_DB_NAME": "amerimed"}
with mock.patch("mysql.connector.pooling.MySQLConnectionPool") as P:
    make_pool(env)
    kwargs = P.call_args.kwargs
assert kwargs["pool_size"] == 5 and kwargs["port"] == 3306 and kwargs["pool_reset_session"] is True
for bad in ({**env, "AMERIMED_DB_PORT": "x"}, {**env, "AMERIMED_DB_POOL_SIZE": "64"}, {k: v for k, v in env.items() if k != "AMERIMED_DB_HOST"}):
    try:
        make_pool(bad); raise AssertionError
    except ValueError as e:
        assert "s3cret" not in str(e)
pool = mock.Mock(); pool.get_connection.side_effect = [mysql.connector.errors.PoolError("exhausted"), "conn"]
assert get_connection_with_retry(pool, sleep=lambda s: None) == "conn"
```""")
def _():
    from unittest import mock
    import mysql.connector
    import mysql.connector.pooling

    def make_pool(env, name="amerimed"):
        p = "AMERIMED_DB_"
        problems = []
        required = ["HOST", "USER", "PASSWORD", "NAME"]
        for key in required:
            if not env.get(p + key):
                problems.append(f"{p}{key} is not set")
        try:
            port = int(env.get(p + "PORT", "3306"))
        except ValueError:
            problems.append(f"{p}PORT must be an integer")
            port = None
        try:
            size = int(env.get(p + "POOL_SIZE", "5"))
            if not 1 <= size <= 32:
                problems.append(f"{p}POOL_SIZE must be 1-32 (MySQL Connector's limit)")
        except ValueError:
            problems.append(f"{p}POOL_SIZE must be an integer")
            size = None
        if problems:
            raise ValueError("; ".join(problems))  # never include the password
        return mysql.connector.pooling.MySQLConnectionPool(
            pool_name=name, pool_size=size, pool_reset_session=True, host=env[p + "HOST"], port=port,
            user=env[p + "USER"], password=env[p + "PASSWORD"], database=env[p + "NAME"], charset="utf8mb4")

    def get_connection_with_retry(pool, attempts=3, sleep=None):
        import time
        sleep = sleep or time.sleep
        for attempt in range(1, attempts + 1):
            try:
                return pool.get_connection()
            except mysql.connector.errors.PoolError:
                if attempt == attempts:
                    raise
                sleep(0.05 * attempt)

    env = {"AMERIMED_DB_HOST": "db.local", "AMERIMED_DB_PORT": "3306", "AMERIMED_DB_USER": "app",
           "AMERIMED_DB_PASSWORD": "s3cret", "AMERIMED_DB_NAME": "amerimed"}
    with mock.patch("mysql.connector.pooling.MySQLConnectionPool") as P:
        make_pool(env)
        kwargs = P.call_args.kwargs
    print({k: v for k, v in kwargs.items() if k != "password"})
    assert kwargs["pool_size"] == 5 and kwargs["port"] == 3306 and kwargs["pool_reset_session"] is True
    for bad in ({**env, "AMERIMED_DB_PORT": "x"}, {**env, "AMERIMED_DB_POOL_SIZE": "64"},
                {k: v for k, v in env.items() if k != "AMERIMED_DB_HOST"}):
        try:
            make_pool(bad)
            raise AssertionError
        except ValueError as e:
            print("ValueError:", e)
            assert "s3cret" not in str(e)
    pool = mock.Mock()
    pool.get_connection.side_effect = [mysql.connector.errors.PoolError("exhausted"), "conn"]
    assert get_connection_with_retry(pool, sleep=lambda s: None) == "conn"
