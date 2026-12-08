# 56 · MySQL Connection Pools (mysql-connector-python)

[All topics](README.md) · [Practice data](DATA_GUIDE.md) · Study material: [python-libraries/mysql-connection-pool](https://github.com/tinitiateprime/python/tree/main/python-libraries/mysql-connection-pool)

Subtopics: why connection pools, `mysql.connector.pooling.MySQLConnectionPool`, `get_connection()` and returning connections with `close()`, pool size and exhaustion, a pool module used by callers (connpool.py / pool_caller.py), threads sharing a pool, health checks and resetting sessions. Install: `pip install mysql-connector-python`.

**Setup:** the MySQL `amerimed` database from the PyMySQL topic; settings from `MYSQL_HOST`, `MYSQL_PORT`, `MYSQL_DATABASE`, `MYSQL_USER`, `MYSQL_PASSWORD`. Answers that need the server are shown but not executed; many answers build and test pool logic with fake connections and run for real.

Put `amerimed.py` in the same folder as your answer file and start with `from amerimed import *` whenever a question uses PATIENTS, ENCOUNTERS, CLAIMS or the other practice data.

## Beginner

### POOL-B01 · Why pools

Measure why pools help: simulate opening a connection that costs 20 ms (sleep) per request for 10 requests, vs reusing one already-open connection. Print
whether reuse was much faster.

### POOL-B02 · Creating a pool

Create a `MySQLConnectionPool(pool_name="amerimed", pool_size=3, **config)` and print its name and size.

### POOL-B03 · Getting and returning connections

Get a connection with `pool.get_connection()`, run `SELECT COUNT(*) FROM patients`, and call `conn.close()` — which RETURNS it to the pool instead of
closing the socket.

### POOL-B04 · Pool size limits

With `pool_size=2`, take 2 connections and try to take a third; catch `mysql.connector.errors.PoolError` ("pool exhausted").

### POOL-B05 · Pool configuration errors (offline)

Show the validation errors for bad pool settings without a server: `pool_size=0` and a too-long `pool_name` raise errors before connecting.

### POOL-B06 · Context manager use

Use `with pool.get_connection() as conn:` and `with conn.cursor(dictionary=True) as cur:` so the connection is returned to the pool automatically.

### POOL-B07 · A minimal pool (offline)

Implement a minimal pool class with a `queue.Queue` of FakeConnections: `get()` takes one, `put(conn)` returns it. Show that the same connection objects are
reused across 5 requests with size 2.

### POOL-B08 · Module-level pool (connpool.py)

Create a module `connpool.py` that builds ONE pool at import time (lazily, on first use) and exposes `get_connection()`; a caller module imports it twice
and gets the same pool. Use FakeConnection-like objects so it runs offline.

### POOL-B09 · Caller script (pool_caller.py)

Write `pool_caller.py` style code: a function `patient_name(pid)` that gets a pooled connection, queries, and always returns the connection in `finally`.

### POOL-B10 · Pool vs single connection in threads (offline)

Explain with code why one shared connection is unsafe across threads: simulate a FakeConnection that records which thread is using it and detect overlapping
use from 3 threads; then give each thread its own pooled connection.

### POOL-B11 · Pool settings from config (offline)

Read pool settings (name, size, reset_session) from an INI file with configparser and build the kwargs dict for `MySQLConnectionPool`, with types converted.

### POOL-B12 · Pools by name

Create a named pool once with `MySQLConnectionPool(pool_name="amerimed_web", ...)`, then elsewhere get a connection from it by name with
`mysql.connector.connect(pool_name="amerimed_web")` (no credentials needed the second time). Print `is_connected()`.

### POOL-B13 · Queries through the pool

Run three different reports through the pool (patients per state, claims per status, open encounters), each with its own pooled connection.

### POOL-B14 · Pool sizing (offline)

Estimate a pool size with Little's law: requests per second × average query time (s) × safety factor 1.5, at least 2 and at most the DB's
`max_connections / app_instances`. Compute for 3 scenarios.

### POOL-B15 · Closing a pool

At shutdown, all pooled connections should be closed. mysql-connector's pool has no public "close all" method, so explain the options in a comment and
demonstrate the idea with a queue-based pool of FakeConnections: drain the queue and close each connection.

## Intermediate

### POOL-I01 · Blocking pool with timeout (offline)

mysql.connector raises immediately when the pool is exhausted. Implement a pool whose `get(timeout)` waits up to `timeout` seconds for a free connection and
raises `TimeoutError` otherwise. Test with size 1 and two concurrent users.

### POOL-I02 · Context manager for pooled connections (offline)

Write a `@contextmanager pooled(pool)` that gets a connection, yields it, commits/rolls back (FakeConnection has no transactions — just record the outcome)
and ALWAYS returns it, even when the block raises.

### POOL-I03 · Threads sharing a pool

Use a real `MySQLConnectionPool(pool_size=4)` from 8 threads that each fetch a patient name; threads that find the pool exhausted retry after a short sleep.

### POOL-I04 · Health checks (offline)

Before handing out a connection, the pool pings it; broken connections are replaced with fresh ones. Implement `get()` doing this with FakeConnection and
show a broken connection being replaced.

### POOL-I05 · Session reset

Show why `pool_reset_session=True` (default) matters: a session variable set by one user (`SET @clinic = 'TX'`) must not leak to the next user of the same
pooled connection. Query it before and after returning the connection.

### POOL-I06 · Leak detection (offline)

Add leak detection to a pool: track checked-out connections with timestamps; a `report(now)` method lists connections held longer than N seconds. Simulate
one leaked connection with a fake clock.

### POOL-I07 · Pool metrics (offline)

Instrument a pool to record wait times and utilisation (max checked out at once) across 20 simulated requests with random hold times from 3 threads; print the
peak utilisation and whether it ever exceeded the pool size.

### POOL-I08 · Pooled transactions

Run a transaction on a pooled connection (`conn.start_transaction()`), roll back on error, and make sure the connection goes back to the pool either way.

### POOL-I09 · Multiple pools

Keep separate pools for read traffic (replica host) and write traffic (primary host) and route queries by type with a helper `run(sql, params, write=False)`.

### POOL-I10 · Retry when the pool is exhausted (offline)

Write `get_with_retry(get_fn, attempts, delay, sleep)` that retries a `get_connection` function raising `PoolError` and test it with a fake that fails twice.

### POOL-I11 · Connection lifetime (offline)

Recycle pooled connections older than `max_lifetime` seconds (servers and proxies drop long-lived connections). Implement `get()` that replaces expired
FakeConnections using a fake clock, and show recycling.

### POOL-I12 · Pooled data access class

Write a `PatientDAO` class that receives a pool in its constructor and implements `get(pid)` and `search(state)` using pooled connections and dictionary
cursors.

### POOL-I13 · Testing code that uses a pool (offline)

Unit-test `PatientDAO.search` from the previous question by passing a fake pool whose `get_connection()` returns a MagicMock connection with a canned cursor
result; assert the SQL parameters.

### POOL-I14 · SQLAlchemy engine pools (concept)

Show the SQLAlchemy equivalent: `create_engine("mysql+pymysql://...", pool_size=5, max_overflow=10, pool_pre_ping=True, pool_recycle=1800)` and use it for a
query. Explain each setting in comments.

### POOL-I15 · Fair queueing (offline)

When many threads wait for a pool, show that `queue.Queue` hands out connections in FIFO order of `get()` calls: record the order in which 5 waiting threads
obtained the single connection.

## Advanced

### POOL-A01 · A production-style pool (offline)

Implement a thread-safe pool with: min/max size, lazy growth up to max, blocking get with timeout, health check on borrow, max lifetime, and `close()` that
drains everything. Exercise it from 6 threads with FakeConnections and print the stats.

### POOL-A02 · Load testing a pool (offline)

Simulate traffic (200 requests from 10 threads, each holding a connection 1-3 ms) against pools of size 1, 3 and 10 and measure total time; show the point of
diminishing returns.

### POOL-A03 · Async pools (concept)

Show the asyncio equivalent with `aiomysql.create_pool(minsize=1, maxsize=5, ...)` and `async with pool.acquire() as conn` for concurrent requests in an
async web API.

### POOL-A04 · Async pool from scratch (offline)

Implement a tiny async pool with `asyncio.Queue` of fake connections and an `acquire()` async context manager; run 10 concurrent "queries" with size 3 and
print the peak concurrency.

### POOL-A05 · Graceful shutdown (offline)

On shutdown, stop handing out connections, wait (with a deadline) for borrowed ones to come back, then close everything; report connections that were not
returned in time. Simulate with threads and FakeConnections.

### POOL-A06 · Per-tenant pools (offline)

AmeriMed hosts several clinics with separate databases. Build a `PoolRegistry` that lazily creates one pool per clinic (thread-safe), with a global cap on
total connections; show pools created on demand and the cap enforced.

### POOL-A07 · Circuit breaker around a pool (offline)

When the database is down, every request waiting on the pool makes things worse. Add a circuit breaker: after 3 consecutive connection failures, fail fast
for a cooldown (fake clock) before trying again.

### POOL-A08 · Comparing pool implementations (offline)

Compare mysql.connector's pool, SQLAlchemy's QueuePool and a custom pool on features (blocking wait, overflow, pre-ping, recycle, async) by printing a
feature matrix table.

### POOL-A09 · Monitoring endpoint (offline)

Expose pool statistics (size, idle, borrowed, waits, timeouts) as a JSON dict suitable for a `/health` endpoint, computed from a simulated pool state, and
mark the service degraded when utilisation > 90% or any timeouts occurred.

### POOL-A10 · Testing pool behaviour under failure (offline)

Write tests (plain asserts) for the BlockingPool/HealthyPool ideas: exhausted pool times out, broken connections are replaced, and a connection is returned
even when the user's code raises.

### POOL-A11 · Connection storms (offline)

After a database restart, all app instances reconnect at once ("thundering herd"). Show how adding jittered backoff spreads reconnect attempts: simulate 50
clients' first retry times with and without jitter and compare how many land in the same 100 ms bucket.

### POOL-A12 · Pool in a web app (concept)

Show where the pool lives in a small Flask-style app: created once at startup (module level or app factory), borrowed per request, returned in a teardown
handler. Write it as plain functions simulating requests with FakeConnections.

### POOL-A13 · Read-your-writes routing (offline)

With a primary pool and a replica pool, a user who just wrote data may read stale data from the replica (replication lag). Implement a router that sends a
user's reads to the primary for N seconds after their last write (fake clock), otherwise to the replica.

### POOL-A14 · Statement timeouts per checkout (offline)

Protect the pool from slow queries that hold connections: wrap each borrowed connection so queries longer than a limit are reported (simulated durations),
and the connection is still returned. Count slow queries per caller.

### POOL-A15 · Choosing pool settings (offline)

Write a function that recommends pool settings from workload numbers (peak RPS, p95 query time, app instances, DB max_connections): pool_size, overflow, get
timeout (2 × p95 query time, min 1 s) and recycle (below the server's wait_timeout). Print for two workloads.

## Expert

Expert questions are job-ready challenges: each one combines several ideas, has traps in the data and ends with **acceptance checks**. Paste the checks under your answer and run it: if every `assert` passes, your answer is correct.

### POOL-E01 · Why connection pools (build a thread-safe pool from scratch)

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
```

### POOL-E02 · Returning connections (session state must be reset)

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
```

### POOL-E03 · Pool size and exhaustion (finding leaks)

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
```

### POOL-E04 · A pool module used by callers (sizing with a load simulation)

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
```

### POOL-E05 · Getting connections (configuration, retries and a mysql-connector pool wrapper)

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
```
