# 54 · pyodbc (ODBC for SQL Server, PostgreSQL and MySQL) — instructor solutions

[Instructor index](README.md) · [Student questions](../questions/54_pyodbc.md) · Source: [54_pyodbc.py](54_pyodbc.py)

Reference answers only: any answer that produces the same result is acceptable. Output shown is from an actual run against `amerimed.py`.

## Helpers used in these answers

Some answers call these small helpers (sample files, setup). Define them first when running an answer on its own.

```python
def connect(**kwargs):
    """Open a pyodbc connection from the AMERIMED_ODBC connection string (helper used by the answers)."""
    import os
    import pyodbc
    return pyodbc.connect(os.environ["AMERIMED_ODBC"], timeout=5, **kwargs)
```

## Beginner

### ODBC-B01 · Installed drivers (offline)

List the ODBC drivers installed on this machine with `pyodbc.drivers()` and print whether a SQL Server driver is available.

```python
import pyodbc
drivers = pyodbc.drivers()
print(isinstance(drivers, list), any("SQL Server" in d for d in drivers) or "no SQL Server driver installed")
```

Output:

```text
True True
```

### ODBC-B02 · Connection strings (offline)

Build ODBC connection strings for SQL Server, PostgreSQL and MySQL from dicts (`key=value;` pairs), wrapping values containing `;` in braces. Never print
the password.

```python
def conn_str(parts):
    def val(v):
        v = str(v)
        if v.startswith("{") and v.endswith("}"):
            return v  # already braced, e.g. {ODBC Driver 18 for SQL Server}
        return "{" + v.replace("}", "}}") + "}" if any(c in v for c in ";{}") else v
    return ";".join(f"{k}={val(v)}" for k, v in parts.items())

sqlserver = {"DRIVER": "{ODBC Driver 18 for SQL Server}", "SERVER": "localhost,1433", "DATABASE": "amerimed", "UID": "sa",
             "PWD": "p;ss", "TrustServerCertificate": "yes"}
postgres = {"DRIVER": "{PostgreSQL Unicode}", "SERVER": "localhost", "PORT": 5432, "DATABASE": "amerimed", "UID": "postgres", "PWD": "x"}
mysql = {"DRIVER": "{MySQL ODBC 8.0 Unicode Driver}", "SERVER": "localhost", "PORT": 3306, "DATABASE": "amerimed", "UID": "root", "PWD": "x"}
for name, parts in (("sqlserver", sqlserver), ("postgres", postgres), ("mysql", mysql)):
    print(name, conn_str({k: ("***" if k == "PWD" else v) for k, v in parts.items()}))
print("braced:", conn_str({"PWD": "p;ss"}))
```

Output:

```text
sqlserver DRIVER={ODBC Driver 18 for SQL Server};SERVER=localhost,1433;DATABASE=amerimed;UID=sa;PWD=***;TrustServerCertificate=yes
postgres DRIVER={PostgreSQL Unicode};SERVER=localhost;PORT=5432;DATABASE=amerimed;UID=postgres;PWD=***
mysql DRIVER={MySQL ODBC 8.0 Unicode Driver};SERVER=localhost;PORT=3306;DATABASE=amerimed;UID=root;PWD=***
braced: PWD={p;ss}
```

### ODBC-B03 · Connecting

Connect with `pyodbc.connect(os.environ["AMERIMED_ODBC"], timeout=5)` and print the DBMS name and version with `conn.getinfo`.

```python
import pyodbc
conn = connect()
print(conn.getinfo(pyodbc.SQL_DBMS_NAME), conn.getinfo(pyodbc.SQL_DBMS_VER))
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### ODBC-B04 · Connection errors (offline)

Connect with a driver name that doesn't exist and catch `pyodbc.InterfaceError` (or `pyodbc.Error`); print the SQLSTATE code from `e.args[0]`.

```python
import pyodbc
try:
    pyodbc.connect("DRIVER={No Such Driver};SERVER=localhost;DATABASE=x", timeout=2)
except pyodbc.Error as e:
    print(type(e).__name__, e.args[0])
```

Output:

```text
InterfaceError IM002
```

### ODBC-B05 · SELECT with ? parameters

Query patients by state with `?` placeholders (pyodbc's paramstyle) and print the names.

```python
conn = connect()
cur = conn.cursor()
cur.execute("SELECT name FROM dbo.patients WHERE state = ? ORDER BY name", "TX")
print([row.name for row in cur.fetchall()])
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### ODBC-B06 · Row objects

Show that pyodbc rows support index access, attribute access by column name and conversion to tuple.

```python
conn = connect()
cur = conn.cursor()
row = cur.execute("SELECT claim_id, payer, billed FROM dbo.claims WHERE claim_id = ?", "C-5001").fetchone()
print(row[0], row.payer, tuple(row))
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### ODBC-B07 · fetchval

Use `cursor.execute(...).fetchval()` to get a single value (count of open encounters).

```python
conn = connect()
print(conn.cursor().execute("SELECT COUNT(*) FROM dbo.encounters WHERE status = ?", "Open").fetchval())
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### ODBC-B08 · INSERT and commit

Insert a patient and commit (`autocommit` is False by default); print `cur.rowcount`.

```python
conn = connect()
cur = conn.cursor()
cur.execute("INSERT INTO dbo.patients (patient_id, name, dob, state) VALUES (?, ?, ?, ?)", 150, "Ava Brooks", "1991-08-08", "TX")
print(cur.rowcount)
conn.commit()
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### ODBC-B09 · UPDATE / DELETE

Update a patient's insurance and delete patient 150; commit and print rowcounts.

```python
conn = connect()
cur = conn.cursor()
print(cur.execute("UPDATE dbo.patients SET insurance = ? WHERE patient_id = ?", "Cigna", 108).rowcount)
print(cur.execute("DELETE FROM dbo.patients WHERE patient_id = ?", 150).rowcount)
conn.commit()
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### ODBC-B10 · Column names

Build dicts from rows using `cursor.description` column names.

```python
conn = connect()
cur = conn.cursor()
cur.execute("SELECT TOP 3 encounter_id, [type], charge FROM dbo.encounters ORDER BY encounter_id")
cols = [d[0] for d in cur.description]
print([dict(zip(cols, r)) for r in cur.fetchall()])
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### ODBC-B11 · DB-API facts (offline)

Print pyodbc's `paramstyle`, `apilevel`, `version` (major part only) and whether `pyodbc.IntegrityError` subclasses `pyodbc.DatabaseError`.

```python
import pyodbc
print(pyodbc.paramstyle, pyodbc.apilevel, pyodbc.version.split(".")[0].isdigit(), issubclass(pyodbc.IntegrityError, pyodbc.DatabaseError))
```

Output:

```text
qmark 2.0 True True
```

### ODBC-B12 · Context manager

Use `with connect() as conn:` — in pyodbc this commits on success and rolls back on error, but does NOT close the connection; close it explicitly.

```python
conn = connect()
with conn:
    conn.execute("UPDATE dbo.encounters SET status = ? WHERE encounter_id = ?", "Closed", 1008)
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### ODBC-B13 · Iterating a cursor

Iterate over a cursor directly (`for row in cur.execute(...)`) to print each claim id and status.

```python
conn = connect()
for row in conn.cursor().execute("SELECT claim_id, status FROM dbo.claims ORDER BY claim_id"):
    print(row.claim_id, row.status)
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### ODBC-B14 · Multiple parameters

Query encounters with several parameters at once (type and minimum charge) passing them as a tuple.

```python
conn = connect()
rows = conn.cursor().execute("SELECT encounter_id FROM dbo.encounters WHERE [type] = ? AND charge >= ?", ("Emergency", 1000)).fetchall()
print([r.encounter_id for r in rows])
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### ODBC-B15 · Mocked cursor (offline)

Test a `claim_status(conn, claim_id)` function using a `MagicMock` connection where `cursor().execute().fetchval()` returns `"Denied"`.

```python
from unittest.mock import MagicMock

def claim_status(conn, claim_id):
    return conn.cursor().execute("SELECT status FROM dbo.claims WHERE claim_id = ?", claim_id).fetchval()

conn = MagicMock()
conn.cursor.return_value.execute.return_value.fetchval.return_value = "Denied"
print(claim_status(conn, "C-5003"), conn.cursor.return_value.execute.call_args.args)
```

Output:

```text
Denied ('SELECT status FROM dbo.claims WHERE claim_id = ?', 'C-5003')
```

## Intermediate

### ODBC-I01 · fast_executemany

Insert 20,000 rows with `cursor.fast_executemany = True` (sends parameter arrays) vs normal executemany; compare timings.

```python
import time
rows = [(i, f"name {i}") for i in range(20_000)]
conn = connect()
cur = conn.cursor()
cur.execute("IF OBJECT_ID('dbo.perf') IS NOT NULL DROP TABLE dbo.perf; CREATE TABLE dbo.perf (id INT, name NVARCHAR(50))")
t = time.perf_counter()
cur.executemany("INSERT INTO dbo.perf VALUES (?, ?)", rows[:2000])
slow = (time.perf_counter() - t) * 10
cur.execute("TRUNCATE TABLE dbo.perf")
cur.fast_executemany = True
t = time.perf_counter()
cur.executemany("INSERT INTO dbo.perf VALUES (?, ?)", rows)
fast = time.perf_counter() - t
conn.commit()
conn.close()
print("fast_executemany faster:", fast < slow)
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### ODBC-I02 · Transactions

Move a payment between claims in one transaction; roll back if either update affects no rows.

```python
conn = connect()
cur = conn.cursor()
try:
    if cur.execute("UPDATE dbo.claims SET paid = paid - ? WHERE claim_id = ?", 50, "C-5002").rowcount != 1:
        raise LookupError("source missing")
    if cur.execute("UPDATE dbo.claims SET paid = paid + ? WHERE claim_id = ?", 50, "C-9999").rowcount != 1:
        raise LookupError("target missing")
    conn.commit()
except LookupError as e:
    conn.rollback()
    print("rolled back:", e)
finally:
    conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### ODBC-I03 · Metadata

List tables with `cursor.tables(tableType="TABLE")` and the columns of `claims` with `cursor.columns(table="claims")`.

```python
conn = connect()
cur = conn.cursor()
print([t.table_name for t in cur.tables(schema="dbo", tableType="TABLE")])
print([(c.column_name, c.type_name) for c in cur.columns(table="claims", schema="dbo")])
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### ODBC-I04 · Same code, three databases

Write `count_open(conn, placeholder_sql)` that runs on SQL Server, PostgreSQL and MySQL via ODBC (pyodbc always uses `?`), showing only identifier quoting
changes (`[type]` vs `"type"` vs `` `type` ``). Build the three SQL strings.

```python
quote = {"sqlserver": ("[", "]"), "postgres": ('"', '"'), "mysql": ("`", "`")}
for db, (l, r) in quote.items():
    print(db, f"SELECT COUNT(*) FROM encounters WHERE {l}type{r} = ? AND status = ?")
```

Output:

```text
sqlserver SELECT COUNT(*) FROM encounters WHERE [type] = ? AND status = ?
postgres SELECT COUNT(*) FROM encounters WHERE "type" = ? AND status = ?
mysql SELECT COUNT(*) FROM encounters WHERE `type` = ? AND status = ?
```

### ODBC-I05 · Output converters

Register an output converter so SQL Server `DECIMAL` values come back as `float` instead of `Decimal` (e.g. for quick charts), using
`conn.add_output_converter(pyodbc.SQL_DECIMAL, ...)`.

```python
import pyodbc
conn = connect()
conn.add_output_converter(pyodbc.SQL_DECIMAL, lambda raw: float(raw.decode()) if raw is not None else None)
print(type(conn.cursor().execute("SELECT billed FROM dbo.claims WHERE claim_id = ?", "C-5001").fetchval()).__name__)
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### ODBC-I06 · Unicode settings

For drivers that mishandle Unicode (some MySQL/PostgreSQL ODBC setups), configure `conn.setdecoding` / `setencoding` to UTF-8.

```python
import pyodbc
conn = connect()
conn.setdecoding(pyodbc.SQL_CHAR, encoding="utf-8")
conn.setdecoding(pyodbc.SQL_WCHAR, encoding="utf-8")
conn.setencoding(encoding="utf-8")
print(conn.cursor().execute("SELECT ?", "José Müller").fetchval())
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### ODBC-I07 · Error handling

Catch `pyodbc.IntegrityError` for a duplicate key and read the SQLSTATE (`e.args[0]`, e.g. 23000) and driver message.

```python
import pyodbc
conn = connect()
try:
    conn.cursor().execute("INSERT INTO dbo.claims VALUES (?, ?, ?, ?, ?, ?)", "C-5001", 1001, "Medicare", 1, 0, "Paid")
    conn.commit()
except pyodbc.IntegrityError as e:
    conn.rollback()
    print(e.args[0], "duplicate" in e.args[1].lower() or "PRIMARY KEY" in e.args[1])
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### ODBC-I08 · Pandas

Load a query into a DataFrame from a pyodbc connection by building it from rows and `description` (pandas warns when given a raw DBAPI connection other
than sqlite3; SQLAlchemy with `mssql+pyodbc` is the supported route).

```python
import pandas as pd
conn = connect()
cur = conn.cursor().execute("SELECT payer, status, billed FROM dbo.claims")
df = pd.DataFrame.from_records([tuple(r) for r in cur.fetchall()], columns=[d[0] for d in cur.description])
conn.close()
print(df.pivot_table(index="payer", columns="status", values="billed", aggfunc="sum", fill_value=0))
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### ODBC-I09 · Autocommit mode

Use `pyodbc.connect(..., autocommit=True)` for DDL statements like `CREATE DATABASE` that can't run inside a transaction.

```python
conn = connect(autocommit=True)
conn.execute("IF DB_ID('amerimed_test') IS NULL CREATE DATABASE amerimed_test")
print(conn.autocommit)
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### ODBC-I10 · IN lists

Build a `?, ?, ?` placeholder list for a variable number of claim ids and execute it.

```python
ids = ["C-5001", "C-5003", "C-5008"]
conn = connect()
rows = conn.cursor().execute(f"SELECT claim_id, status FROM dbo.claims WHERE claim_id IN ({', '.join('?' * len(ids))})", ids).fetchall()
print([tuple(r) for r in rows])
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### ODBC-I11 · Stored procedures

Call a stored procedure with ODBC call syntax `{CALL dbo.denied_claims (?)}` and fetch its result set.

```python
conn = connect()
rows = conn.cursor().execute("{CALL dbo.denied_claims (?)}", "Aetna").fetchall()
print([tuple(r) for r in rows])
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### ODBC-I12 · Getting identity values

Insert into a table with an IDENTITY column and get the new id with `SELECT SCOPE_IDENTITY()` in the same batch (`SET NOCOUNT ON`).

```python
conn = connect()
cur = conn.cursor()
new_id = cur.execute("SET NOCOUNT ON; INSERT INTO dbo.appointments (patient_id, slot) VALUES (?, ?); SELECT CAST(SCOPE_IDENTITY() AS INT);",
                     101, "2024-03-07 09:30").fetchval()
conn.commit()
conn.close()
print(new_id)
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### ODBC-I13 · Pooling (offline)

Show pyodbc's ODBC connection pooling flag `pyodbc.pooling` (must be set before the first connection) and explain in a comment what driver-manager pooling
does.

```python
import pyodbc
print(pyodbc.pooling)
```

Output:

```text
True
```

### ODBC-I14 · Reading in batches

Fetch a large result in batches with `fetchmany(1000)` in a loop to keep memory bounded, counting rows.

```python
conn = connect()
cur = conn.cursor()
cur.execute("SELECT id FROM dbo.perf")
total = 0
while batch := cur.fetchmany(1000):
    total += len(batch)
conn.close()
print(total)
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### ODBC-I15 · Timeouts

Set a query timeout with `conn.timeout = 2` and catch the operational error for a long `WAITFOR DELAY`.

```python
import pyodbc
conn = connect()
conn.timeout = 2
try:
    conn.cursor().execute("WAITFOR DELAY '00:00:05'")
except pyodbc.OperationalError as e:
    print("timed out:", e.args[0])
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

## Advanced

### ODBC-A01 · Table-valued parameters

Pass many rows in one call with a SQL Server table-valued parameter: create a table type `dbo.ClaimIdList`, a procedure accepting it, and pass a list of
tuples from pyodbc.

```python
conn = connect()
cur = conn.cursor()
cur.execute("IF TYPE_ID('dbo.ClaimIdList') IS NULL CREATE TYPE dbo.ClaimIdList AS TABLE (claim_id VARCHAR(10))")
cur.execute("CREATE OR ALTER PROCEDURE dbo.claims_by_ids @ids dbo.ClaimIdList READONLY AS "
            "SELECT c.claim_id, c.status FROM dbo.claims c JOIN @ids i ON i.claim_id = c.claim_id")
conn.commit()
rows = cur.execute("{CALL dbo.claims_by_ids (?)}", [[("C-5001",), ("C-5003",), ("C-5007",)]]).fetchall()
print([tuple(r) for r in rows])
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### ODBC-A02 · Cross-database ETL

Copy the claims table from SQL Server to PostgreSQL through two ODBC connections (source and target strings from env vars) in batches of 500 with
`fast_executemany` on the target, verifying counts at the end.

```python
import os
import pyodbc
src = pyodbc.connect(os.environ["AMERIMED_ODBC"], timeout=5)
dst = pyodbc.connect(os.environ["AMERIMED_PG_ODBC"], timeout=5)
dcur = dst.cursor()
dcur.fast_executemany = True
dcur.execute("CREATE TABLE IF NOT EXISTS claims_copy (claim_id TEXT PRIMARY KEY, payer TEXT, billed NUMERIC, status TEXT)")
scur = src.cursor().execute("SELECT claim_id, payer, billed, status FROM dbo.claims")
copied = 0
while batch := scur.fetchmany(500):
    dcur.executemany("INSERT INTO claims_copy VALUES (?, ?, ?, ?) ON CONFLICT DO NOTHING", [tuple(r) for r in batch])
    copied += len(batch)
dst.commit()
print(copied, dcur.execute("SELECT COUNT(*) FROM claims_copy").fetchval())
src.close()
dst.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### ODBC-A03 · Retry on transient errors

Write a decorator that retries a database function on transient SQLSTATEs (`08S01` communication link failure, `40001` deadlock/serialization, `HYT00`
timeout) and test it offline with fake `pyodbc.OperationalError` instances.

```python
import functools
import pyodbc
TRANSIENT = {"08S01", "40001", "HYT00"}

def retry_transient(attempts=3):
    def deco(fn):
        @functools.wraps(fn)
        def wrapper(*a, **k):
            for i in range(attempts):
                try:
                    return fn(*a, **k)
                except pyodbc.Error as e:
                    if e.args[0] not in TRANSIENT or i == attempts - 1:
                        raise
        return wrapper
    return deco

script = iter([pyodbc.OperationalError("08S01", "link failure"), pyodbc.OperationalError("40001", "deadlock"), "ok"])

@retry_transient()
def query():
    r = next(script)
    if isinstance(r, Exception):
        raise r
    return r

print(query())

@retry_transient()
def bad():
    raise pyodbc.ProgrammingError("42S02", "invalid object name")

try:
    bad()
except pyodbc.ProgrammingError as e:
    print("not retried:", e.args[0])
```

Output:

```text
ok
not retried: 42S02
```

### ODBC-A04 · Generic data access layer

Write a small DAL class that hides dialect differences behind methods (`quote`, `limit_clause`) for `sqlserver`, `postgres` and `mysql`, and generates the
"top N claims by billed" query for each.

```python
class Dialect:
    def __init__(self, name):
        self.name = name

    def quote(self, ident):
        l, r = {"sqlserver": ("[", "]"), "postgres": ('"', '"'), "mysql": ("`", "`")}[self.name]
        return f"{l}{ident}{r}"

    def top_n(self, table, cols, order_by, n):
        col_sql = ", ".join(map(self.quote, cols))
        if self.name == "sqlserver":
            return f"SELECT TOP ({n}) {col_sql} FROM {self.quote(table)} ORDER BY {self.quote(order_by)} DESC"
        return f"SELECT {col_sql} FROM {self.quote(table)} ORDER BY {self.quote(order_by)} DESC LIMIT {n}"

for name in ("sqlserver", "postgres", "mysql"):
    print(name, Dialect(name).top_n("claims", ["claim_id", "billed"], "billed", 3))
```

Output:

```text
sqlserver SELECT TOP (3) [claim_id], [billed] FROM [claims] ORDER BY [billed] DESC
postgres SELECT "claim_id", "billed" FROM "claims" ORDER BY "billed" DESC LIMIT 3
mysql SELECT `claim_id`, `billed` FROM `claims` ORDER BY `billed` DESC LIMIT 3
```

### ODBC-A05 · Schema comparison

Compare the column definitions of `claims` in two databases (e.g. dev and prod) using `cursor.columns()` from each connection, reporting missing columns and
type differences.

```python
import os
import pyodbc

def columns(conn_str):
    conn = pyodbc.connect(conn_str, timeout=5)
    cols = {c.column_name: (c.type_name, c.column_size) for c in conn.cursor().columns(table="claims", schema="dbo")}
    conn.close()
    return cols

dev, prod = columns(os.environ["AMERIMED_ODBC"]), columns(os.environ["AMERIMED_ODBC_PROD"])
print("only dev:", sorted(dev.keys() - prod.keys()), "only prod:", sorted(prod.keys() - dev.keys()))
print("type differences:", {c: (dev[c], prod[c]) for c in dev.keys() & prod.keys() if dev[c] != prod[c]})
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### ODBC-A06 · Streaming export

Stream a large query into a gzip-compressed CSV file with `fetchmany` batches and `csv.writer`, writing the header from `cursor.description`.

```python
import csv
import gzip
conn = connect()
cur = conn.cursor().execute("SELECT * FROM dbo.encounters ORDER BY encounter_id")
with gzip.open("encounters.csv.gz", "wt", newline="") as f:
    w = csv.writer(f)
    w.writerow([d[0] for d in cur.description])
    while batch := cur.fetchmany(1000):
        w.writerows(tuple(r) for r in batch)
conn.close()
print(gzip.open("encounters.csv.gz", "rt").readline().strip())
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### ODBC-A07 · Parameter types

Some drivers guess parameter types badly (e.g. NVARCHAR(4000) for every string). Use `cursor.setinputsizes([(pyodbc.SQL_VARCHAR, 10, 0), ...])` before
`executemany` to declare exact types.

```python
import pyodbc
conn = connect()
cur = conn.cursor()
cur.fast_executemany = True
cur.setinputsizes([(pyodbc.SQL_VARCHAR, 10, 0), (pyodbc.SQL_INTEGER, 0, 0), (pyodbc.SQL_WVARCHAR, 30, 0),
                   (pyodbc.SQL_DECIMAL, 10, 2), (pyodbc.SQL_DECIMAL, 10, 2), (pyodbc.SQL_WVARCHAR, 12, 0)])
cur.executemany("INSERT INTO dbo.claims VALUES (?, ?, ?, ?, ?, ?)", [("C-7001", 1008, "Cigna", 210.0, 0.0, "Pending")])
conn.commit()
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### ODBC-A08 · Testing with sqlite via adapters (offline)

Because pyodbc uses `?` like sqlite3, you can test SQL logic with sqlite3 directly: write `denied_totals(conn)` once, run it with an in-memory sqlite3
connection loaded with CLAIMS, and show the same function would accept a pyodbc connection.

```python
import sqlite3
from amerimed import CLAIMS

def denied_totals(conn):
    cur = conn.cursor()
    cur.execute("SELECT payer, SUM(billed) FROM claims WHERE status = ? GROUP BY payer ORDER BY payer", ("Denied",))
    return [tuple(r) for r in cur.fetchall()]

con = sqlite3.connect(":memory:")
con.execute("CREATE TABLE claims (claim_id TEXT, encounter_id INT, payer TEXT, billed REAL, paid REAL, status TEXT)")
con.executemany("INSERT INTO claims VALUES (?, ?, ?, ?, ?, ?)", [tuple(c.values()) for c in CLAIMS])
print(denied_totals(con), sqlite3.paramstyle)
```

Output:

```text
[('Aetna', 980.0), ('Cigna', 1250.5)] qmark
```

### ODBC-A09 · Connection health checks

Write `healthcheck(conn_str)` that connects with a short timeout, runs `SELECT 1`, measures latency and returns a status dict (`ok`, `latency_ms`, `error`).
Run it against an invalid driver string (offline) to show the error path.

```python
import time
import pyodbc

def healthcheck(conn_str, timeout=2):
    start = time.perf_counter()
    try:
        conn = pyodbc.connect(conn_str, timeout=timeout)
        conn.cursor().execute("SELECT 1").fetchval()
        conn.close()
        return {"ok": True, "latency_ms": round((time.perf_counter() - start) * 1000), "error": None}
    except pyodbc.Error as e:
        return {"ok": False, "latency_ms": None, "error": e.args[0]}

print(healthcheck("DRIVER={Not Installed};SERVER=localhost"))
```

Output:

```text
{'ok': False, 'latency_ms': None, 'error': 'IM002'}
```

### ODBC-A10 · Bulk upsert via staging

Upsert 10,000 rows efficiently: fast_executemany into a temp staging table, then a single set-based MERGE into the target, all in one transaction.

```python
rows = [(f"C-8{i:03d}", 1008, "Cigna", 100.0 + i, 0.0, "Pending") for i in range(1000)]
conn = connect()
cur = conn.cursor()
cur.execute("CREATE TABLE #stage (claim_id VARCHAR(10), encounter_id INT, payer NVARCHAR(30), billed DECIMAL(10,2), "
            "paid DECIMAL(10,2), status NVARCHAR(12))")
cur.fast_executemany = True
cur.executemany("INSERT INTO #stage VALUES (?, ?, ?, ?, ?, ?)", rows)
cur.execute("""MERGE dbo.claims AS t USING #stage AS s ON t.claim_id = s.claim_id
               WHEN MATCHED THEN UPDATE SET billed = s.billed, status = s.status
               WHEN NOT MATCHED THEN INSERT VALUES (s.claim_id, s.encounter_id, s.payer, s.billed, s.paid, s.status);""")
print(cur.rowcount)
conn.commit()
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### ODBC-A11 · Secrets for connection strings (offline)

Build the connection string at runtime from non-secret settings plus a password read from an environment variable (or a secrets file), and make sure logs
show a redacted version. Write `redact(conn_str)`.

```python
import os
import re
os.environ["AMERIMED_DB_PASSWORD"] = "S3cr3t;Pass"
settings = {"DRIVER": "{ODBC Driver 18 for SQL Server}", "SERVER": "db.amerimed.internal,1433", "DATABASE": "amerimed",
            "UID": "app_user", "Encrypt": "yes"}
conn_str = ";".join(f"{k}={v}" for k, v in settings.items()) + ";PWD={" + os.environ["AMERIMED_DB_PASSWORD"] + "}"

def redact(s):
    return re.sub(r"(PWD|Password)=(\{[^}]*\}|[^;]*)", r"\1=***", s, flags=re.I)

print(redact(conn_str))
del os.environ["AMERIMED_DB_PASSWORD"]
```

Output:

```text
DRIVER={ODBC Driver 18 for SQL Server};SERVER=db.amerimed.internal,1433;DATABASE=amerimed;UID=app_user;Encrypt=yes;PWD=***
```

### ODBC-A12 · Migrating pymssql code to pyodbc (offline)

Write `convert_placeholders(sql)` that converts pymssql/psycopg2-style `%s` and `%(name)s` placeholders to `?` and returns the ordered parameter names, so
named-parameter dicts can be passed to pyodbc. Test it.

```python
import re

def convert_placeholders(sql):
    names = []

    def repl(m):
        if m.group(1):
            names.append(m.group(1))
        return "?"

    converted = re.sub(r"%\((\w+)\)s|%s", repl, sql)
    return converted, names

sql, names = convert_placeholders("SELECT * FROM dbo.claims WHERE payer = %(payer)s AND billed > %(min)s AND status = %(payer)s")
params = {"payer": "Aetna", "min": 100}
print(sql, [params[n] for n in names])
print(convert_placeholders("UPDATE t SET a = %s WHERE id = %s"))
```

Output:

```text
SELECT * FROM dbo.claims WHERE payer = ? AND billed > ? AND status = ? ['Aetna', 100, 'Aetna']
('UPDATE t SET a = ? WHERE id = ?', [])
```

### ODBC-A13 · Data lineage logging

Wrap a connection so every executed statement is logged with a hash of the SQL text, row count and duration (useful for audit/lineage), without logging
parameter values. Demonstrate with a fake cursor object.

```python
import hashlib
import time

class AuditedCursor:
    def __init__(self, cursor, log):
        self._cur, self._log = cursor, log

    def execute(self, sql, *params):
        start = time.perf_counter()
        result = self._cur.execute(sql, *params)
        self._log.append({"sql_hash": hashlib.sha1(sql.encode()).hexdigest()[:10], "rows": self._cur.rowcount,
                          "ms": "<10" if (time.perf_counter() - start) < 0.01 else ">=10", "n_params": len(params)})
        return result

    def __getattr__(self, name):
        return getattr(self._cur, name)

class FakeCursor:
    rowcount = 0

    def execute(self, sql, *params):
        self.rowcount = 3 if sql.startswith("UPDATE") else -1
        return self

log = []
cur = AuditedCursor(FakeCursor(), log)
cur.execute("UPDATE dbo.claims SET status = ? WHERE payer = ?", "Pending", "Aetna")
cur.execute("SELECT * FROM dbo.claims")
print(log)
```

Output:

```text
[{'sql_hash': 'a9fbbe8f7e', 'rows': 3, 'ms': '<10', 'n_params': 2}, {'sql_hash': '36ad52dc5e', 'rows': -1, 'ms': '<10', 'n_params': 0}]
```

### ODBC-A14 · Parsing connection strings (offline)

Parse an ODBC connection string back into a dict, handling braced values that contain `;` and doubled `}}` escapes, case-insensitive keys, and trailing
semicolons. Test with a tricky string.

```python
def parse(conn_str):
    out, i, n = {}, 0, len(conn_str)
    while i < n:
        eq = conn_str.index("=", i)
        key = conn_str[i:eq].strip().upper()
        i = eq + 1
        if i < n and conn_str[i] == "{":
            j, buf = i + 1, []
            while True:
                if conn_str[j] == "}":
                    if j + 1 < n and conn_str[j + 1] == "}":
                        buf.append("}")
                        j += 2
                        continue
                    break
                buf.append(conn_str[j])
                j += 1
            value, i = "".join(buf), j + 1
        else:
            j = conn_str.find(";", i)
            j = n if j == -1 else j
            value, i = conn_str[i:j].strip(), j
        out[key] = value
        while i < n and conn_str[i] == ";":
            i += 1
    return out

s = "Driver={ODBC Driver 18 for SQL Server};Server=db,1433;Database=amerimed;Uid=app;Pwd={a;b}}c};TrustServerCertificate=yes;"
parsed = parse(s)
print({k: ("***" if k == "PWD" else v) for k, v in parsed.items()}, parsed["PWD"] == "a;b}c")
```

Output:

```text
{'DRIVER': 'ODBC Driver 18 for SQL Server', 'SERVER': 'db,1433', 'DATABASE': 'amerimed', 'UID': 'app', 'PWD': '***', 'TRUSTSERVERCERTIFICATE': 'yes'} True
```

### ODBC-A15 · Choosing an access layer

Write a decision helper `recommend_driver(db, needs)` that returns the recommended Python library (pyodbc, pymssql, psycopg2, PyMySQL, oracledb) and why,
given the database and needs like "windows auth", "async" or "bulk load". Print recommendations for 4 scenarios.

```python
def recommend_driver(db, needs=()):
    if db == "sqlserver":
        if "windows auth" in needs or "bulk load" in needs:
            return "pyodbc + ODBC Driver 18", "best SQL Server support (integrated auth, fast_executemany, TVPs)"
        return "pymssql or pyodbc", "pymssql is simple to install; pyodbc is Microsoft-supported"
    if db == "postgres":
        return ("asyncpg / psycopg 3", "native async") if "async" in needs else ("psycopg2 / psycopg 3", "native, fastest, COPY support")
    if db == "mysql":
        return "PyMySQL or mysql-connector-python", "pure Python, easy installs"
    if db == "oracle":
        return "oracledb (thin mode)", "no Oracle client install needed"
    return "pyodbc", "generic ODBC fallback"

for scenario in (("sqlserver", ("windows auth",)), ("postgres", ("async",)), ("mysql", ()), ("oracle", ())):
    print(scenario[0], "->", *recommend_driver(*scenario))
```

Output:

```text
sqlserver -> pyodbc + ODBC Driver 18 best SQL Server support (integrated auth, fast_executemany, TVPs)
postgres -> asyncpg / psycopg 3 native async
mysql -> PyMySQL or mysql-connector-python pure Python, easy installs
oracle -> oracledb (thin mode) no Oracle client install needed
```

## Expert

### ODBC-E01 · Connection strings (building, escaping and masking)

ODBC connection strings are `key=value;` pairs, and a value containing `;`, `{` or `}` or leading spaces must be wrapped
in braces with every `}` doubled (`PWD={p;a}}ss}`). Write `build_conn_str(**parts)` (keys in a stable order: DRIVER,
SERVER, DATABASE, UID, PWD, then the rest sorted), `parse_conn_str(s)` that reverses it exactly (including braced
values), and `mask(s)` that replaces the password with `***` for logging.

Acceptance checks:

```python
s = build_conn_str(DRIVER="ODBC Driver 18 for SQL Server", SERVER="db.amerimed.example,1433", DATABASE="amerimed",
                   UID="etl", PWD="p;a}ss", Encrypt="yes", TrustServerCertificate="no")
assert s == "DRIVER={ODBC Driver 18 for SQL Server};SERVER=db.amerimed.example,1433;DATABASE=amerimed;UID=etl;PWD={p;a}}ss};Encrypt=yes;TrustServerCertificate=no"
assert parse_conn_str(s)["PWD"] == "p;a}ss" and parse_conn_str(s)["DRIVER"] == "ODBC Driver 18 for SQL Server"
assert "p;a" not in mask(s) and "PWD=***" in mask(s)
```

```python
ORDER = ["DRIVER", "SERVER", "DATABASE", "UID", "PWD"]

def quote(value):
    value = str(value)
    if any(ch in value for ch in ";{}") or value != value.strip() or " " in value:
        return "{" + value.replace("}", "}}") + "}"
    return value

def build_conn_str(**parts):
    keys = [k for k in ORDER if k in parts] + sorted(k for k in parts if k not in ORDER)
    return ";".join(f"{k}={quote(parts[k])}" for k in keys)

def parse_conn_str(s):
    out, i = {}, 0
    while i < len(s):
        eq = s.index("=", i)
        key = s[i:eq].strip()
        i = eq + 1
        if i < len(s) and s[i] == "{":
            i += 1
            value = []
            while True:
                if s[i] == "}":
                    if s[i + 1:i + 2] == "}":
                        value.append("}")
                        i += 2
                        continue
                    i += 1
                    break
                value.append(s[i])
                i += 1
            out[key] = "".join(value)
            i += 1  # skip ;
        else:
            end = s.find(";", i)
            end = len(s) if end == -1 else end
            out[key] = s[i:end]
            i = end + 1
    return out

def mask(s):
    parts = parse_conn_str(s)
    if "PWD" in parts:
        parts["PWD"] = "***"
    return ";".join(f"{k}={v if k == 'PWD' else quote(v)}" for k, v in parts.items())

s = build_conn_str(DRIVER="ODBC Driver 18 for SQL Server", SERVER="db.amerimed.example,1433", DATABASE="amerimed",
                   UID="etl", PWD="p;a}ss", Encrypt="yes", TrustServerCertificate="no")
print(mask(s))
assert s == ("DRIVER={ODBC Driver 18 for SQL Server};SERVER=db.amerimed.example,1433;DATABASE=amerimed;UID=etl;"
             "PWD={p;a}}ss};Encrypt=yes;TrustServerCertificate=no")
assert parse_conn_str(s)["PWD"] == "p;a}ss" and parse_conn_str(s)["DRIVER"] == "ODBC Driver 18 for SQL Server"
assert "p;a" not in mask(s) and "PWD=***" in mask(s)
```

Output:

```text
DRIVER={ODBC Driver 18 for SQL Server};SERVER=db.amerimed.example,1433;DATABASE=amerimed;UID=etl;PWD=***;Encrypt=yes;TrustServerCertificate=no
```

### ODBC-E02 · ODBC drivers (choosing the best installed driver)

Deployment machines have different ODBC drivers installed. Write `pick_driver(dbms, installed)` that chooses the best
driver from `pyodbc.drivers()` (passed in, so it is testable): for SQL Server prefer `ODBC Driver 18` > `17` > `13` >
the ancient `SQL Server`; for PostgreSQL prefer `PostgreSQL Unicode(x64)` / `PostgreSQL Unicode` over ANSI; for MySQL
the highest `MySQL ODBC N.N Unicode Driver`. Return the name plus extra settings (Driver 18 defaults to
`Encrypt=yes`, so add `TrustServerCertificate=yes` only when `dev=True`). Raise `LookupError` listing what *is*
installed when nothing fits.

Acceptance checks:

```python
inst = ["SQL Server", "ODBC Driver 17 for SQL Server", "ODBC Driver 18 for SQL Server", "PostgreSQL ANSI(x64)",
        "PostgreSQL Unicode(x64)", "MySQL ODBC 8.0 Unicode Driver", "MySQL ODBC 8.3 Unicode Driver"]
assert pick_driver("mssql", inst, dev=True) == ("ODBC Driver 18 for SQL Server", {"Encrypt": "yes", "TrustServerCertificate": "yes"})
assert pick_driver("mssql", ["SQL Server", "ODBC Driver 17 for SQL Server"]) == ("ODBC Driver 17 for SQL Server", {})
assert pick_driver("postgresql", inst)[0] == "PostgreSQL Unicode(x64)" and pick_driver("mysql", inst)[0] == "MySQL ODBC 8.3 Unicode Driver"
try:
    pick_driver("mysql", ["SQL Server"]); raise AssertionError
except LookupError as e:
    assert "SQL Server" in str(e)
```

```python
import re

def pick_driver(dbms, installed, dev=False):
    if dbms == "mssql":
        ranked = [(int(m[1]), d) for d in installed if (m := re.fullmatch(r"ODBC Driver (\d+) for SQL Server", d))]
        ranked += [(0, d) for d in installed if d == "SQL Server"]
    elif dbms == "postgresql":
        ranked = [(2 if "Unicode" in d else 1, d) for d in installed if d.startswith("PostgreSQL")]
    elif dbms == "mysql":
        ranked = [(tuple(map(int, m[1].split("."))), d) for d in installed
                  if (m := re.fullmatch(r"MySQL ODBC ([\d.]+) Unicode Driver", d))]
    else:
        raise ValueError(f"unknown dbms {dbms!r}")
    if not ranked:
        raise LookupError(f"no {dbms} ODBC driver; installed: {', '.join(installed) or 'none'}")
    best = max(ranked)[1]
    extra = {}
    if best == "ODBC Driver 18 for SQL Server":
        extra["Encrypt"] = "yes"
        if dev:
            extra["TrustServerCertificate"] = "yes"  # dev only: accept a self-signed certificate
    return best, extra

inst = ["SQL Server", "ODBC Driver 17 for SQL Server", "ODBC Driver 18 for SQL Server", "PostgreSQL ANSI(x64)",
        "PostgreSQL Unicode(x64)", "MySQL ODBC 8.0 Unicode Driver", "MySQL ODBC 8.3 Unicode Driver"]
assert pick_driver("mssql", inst, dev=True) == ("ODBC Driver 18 for SQL Server",
                                                {"Encrypt": "yes", "TrustServerCertificate": "yes"})
assert pick_driver("mssql", ["SQL Server", "ODBC Driver 17 for SQL Server"]) == ("ODBC Driver 17 for SQL Server", {})
assert pick_driver("postgresql", inst)[0] == "PostgreSQL Unicode(x64)"
assert pick_driver("mysql", inst)[0] == "MySQL ODBC 8.3 Unicode Driver"
try:
    pick_driver("mysql", ["SQL Server"])
    raise AssertionError
except LookupError as e:
    print("LookupError:", e)
    assert "SQL Server" in str(e)
import pyodbc
print("drivers on this machine:", len(pyodbc.drivers()))
```

Output:

```text
LookupError: no mysql ODBC driver; installed: SQL Server
drivers on this machine: 8
```

### ODBC-E03 · Parameters (converting between paramstyles safely)

`pyodbc` uses `?` placeholders, psycopg2/PyMySQL use `%s` (and `%(name)s`), Oracle uses `:1` / `:name`. Write
`convert(sql, target)` that converts a `?` query to `"format"` (`%s`), `"numeric"` (`:1`, `:2`, ...) or `"named"`
(`:p1`, `:p2`, ... returning a params-dict builder). It must **not** touch `?` inside string literals (`'Is it ok?'`) or
comments, and must escape literal `%` as `%%` for the `format` style (otherwise `LIKE 'A%'` breaks psycopg2).

Acceptance checks:

```python
sql = "SELECT * FROM claims WHERE payer = ? AND note <> 'why?' AND claim_id LIKE 'C-5%' AND paid > ? -- really?"
assert convert(sql, "format")[0] == "SELECT * FROM claims WHERE payer = %s AND note <> 'why?' AND claim_id LIKE 'C-5%%' AND paid > %s -- really?"
assert convert(sql, "numeric")[0].count(":") == 2 and ":1" in convert(sql, "numeric")[0] and ":2" in convert(sql, "numeric")[0]
named_sql, to_params = convert("UPDATE t SET a = ? WHERE b = ?", "named")
assert named_sql == "UPDATE t SET a = :p1 WHERE b = :p2" and to_params(("x", 2)) == {"p1": "x", "p2": 2}
```

```python
import re

TOKEN = re.compile(r"'(?:[^']|'')*'|--[^\n]*|/\*.*?\*/|\?|%", re.S)

def convert(sql, target):
    count = 0

    def repl(m):
        nonlocal count
        tok = m.group(0)
        if tok == "?":
            count += 1
            return {"format": "%s", "numeric": f":{count}", "named": f":p{count}"}[target]
        # a literal, a comment or a bare %: psycopg2/PyMySQL interpolate the WHOLE string, so % must become %%
        return tok.replace("%", "%%") if target == "format" else tok

    out = TOKEN.sub(repl, sql)
    n = count

    def to_params(values):
        if len(values) != n:
            raise ValueError(f"expected {n} parameters, got {len(values)}")
        return {f"p{i}": v for i, v in enumerate(values, 1)}

    return out, to_params

sql = "SELECT * FROM claims WHERE payer = ? AND note <> 'why?' AND claim_id LIKE 'C-5%' AND paid > ? -- really?"
print(convert(sql, "format")[0])
print(convert(sql, "numeric")[0])
assert convert(sql, "format")[0] == ("SELECT * FROM claims WHERE payer = %s AND note <> 'why?' "
                                     "AND claim_id LIKE 'C-5%%' AND paid > %s -- really?")
numeric = convert(sql, "numeric")[0]
assert numeric.count(":") == 2 and ":1" in numeric and ":2" in numeric
named_sql, to_params = convert("UPDATE t SET a = ? WHERE b = ?", "named")
assert named_sql == "UPDATE t SET a = :p1 WHERE b = :p2" and to_params(("x", 2)) == {"p1": "x", "p2": 2}
```

Output:

```text
SELECT * FROM claims WHERE payer = %s AND note <> 'why?' AND claim_id LIKE 'C-5%%' AND paid > %s -- really?
SELECT * FROM claims WHERE payer = :1 AND note <> 'why?' AND claim_id LIKE 'C-5%' AND paid > :2 -- really?
```

### ODBC-E04 · Fetching rows (generic dict rows and duplicate column names)

A `pyodbc.Row` supports `row[0]` and `row.column_name`, but a join like `SELECT p.name, pr.name ...` returns two columns
called `name`, so attribute access and naive dicts lose data. Write `rows_as_dicts(cursor)` that works with **any**
DB-API cursor (it only uses `cursor.description` and `fetchall`), renaming duplicates to `name`, `name_2`, ... and
optionally converting `Decimal` to float. Test it with an SQLite cursor on an encounters-patients-providers join (`_sqlite_conn()` creates `patients`,
`providers` and `encounters` tables from the practice data).

Acceptance checks:

```python
cur = _sqlite_conn().execute("SELECT e.encounter_id, p.name, pr.name, e.charge FROM encounters e "
                             "JOIN patients p USING (patient_id) JOIN providers pr USING (provider_id) ORDER BY e.encounter_id")
rows = rows_as_dicts(cur)
assert rows[0] == {"encounter_id": 1001, "name": "Maria Lopez", "name_2": "Dr. Thomas Reed", "charge": 180.0}
assert len(rows) == 10 and rows[-1]["charge"] is None
assert dedupe_names(["id", "name", "name", "NAME"]) == ["id", "name", "name_2", "NAME_3"]
```

```python
import sqlite3
from decimal import Decimal
from amerimed import ENCOUNTERS, PATIENTS, PROVIDERS

def _sqlite_conn():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE patients (patient_id INT, name TEXT)")
    conn.execute("CREATE TABLE providers (provider_id INT, name TEXT)")
    conn.execute("CREATE TABLE encounters (encounter_id INT, patient_id INT, provider_id INT, charge REAL)")
    conn.executemany("INSERT INTO patients VALUES (?, ?)", [(p["patient_id"], p["name"]) for p in PATIENTS])
    conn.executemany("INSERT INTO providers VALUES (?, ?)", [(p["provider_id"], p["name"]) for p in PROVIDERS])
    conn.executemany("INSERT INTO encounters VALUES (?, ?, ?, ?)",
                     [(e["encounter_id"], e["patient_id"], e["provider_id"], e["charge"]) for e in ENCOUNTERS])
    return conn

def dedupe_names(names):
    seen, out = {}, []
    for n in names:
        key = n.lower()
        seen[key] = seen.get(key, 0) + 1
        out.append(n if seen[key] == 1 else f"{n}_{seen[key]}")
    return out

def rows_as_dicts(cursor, decimals_to_float=True):
    names = dedupe_names([d[0] for d in cursor.description])
    out = []
    for row in cursor.fetchall():
        values = [float(v) if decimals_to_float and isinstance(v, Decimal) else v for v in row]
        out.append(dict(zip(names, values)))
    return out

cur = _sqlite_conn().execute("SELECT e.encounter_id, p.name, pr.name, e.charge FROM encounters e "
                             "JOIN patients p USING (patient_id) JOIN providers pr USING (provider_id) "
                             "ORDER BY e.encounter_id")
rows = rows_as_dicts(cur)
print(rows[0])
assert rows[0] == {"encounter_id": 1001, "name": "Maria Lopez", "name_2": "Dr. Thomas Reed", "charge": 180.0}
assert len(rows) == 10 and rows[-1]["charge"] is None
assert dedupe_names(["id", "name", "name", "NAME"]) == ["id", "name", "name_2", "NAME_3"]
```

Output:

```text
{'encounter_id': 1001, 'name': 'Maria Lopez', 'name_2': 'Dr. Thomas Reed', 'charge': 180.0}
```

### ODBC-E05 · fast_executemany (bulk loading with input sizes, tested with a mock)

`cursor.fast_executemany = True` makes pyodbc send parameter arrays in one round trip, but it needs correct
`setinputsizes` for strings longer than the first row's value and it buffers the whole batch in memory. Write
`bulk_insert(conn, table, columns, rows, batch=10_000, sizes=None)` that validates identifiers, turns on
`fast_executemany`, calls `setinputsizes` when given, inserts in batches inside **one** transaction (commit at the end,
rollback on any error) and returns the batch count. Unit-test it with `unittest.mock.MagicMock`, checking the exact SQL,
the number of `executemany` calls and that a failure in batch 2 triggers rollback and no commit.

Acceptance checks:

```python
from unittest import mock
conn = mock.MagicMock()
rows = [(i, f"name {i}") for i in range(25_000)]
assert bulk_insert(conn, "patients_stage", ["patient_id", "name"], rows, sizes=[(None, 0, 0), (100, 0, 0)]) == 3
cur = conn.cursor.return_value
assert cur.fast_executemany is True and cur.executemany.call_count == 3
assert cur.executemany.call_args_list[0].args[0] == "INSERT INTO [patients_stage] ([patient_id], [name]) VALUES (?, ?)"
cur.setinputsizes.assert_called_once_with([(None, 0, 0), (100, 0, 0)]) ; conn.commit.assert_called_once()
bad = mock.MagicMock(); bad.cursor.return_value.executemany.side_effect = [None, RuntimeError("truncation")]
try:
    bulk_insert(bad, "patients_stage", ["patient_id", "name"], rows); raise AssertionError
except RuntimeError:
    bad.rollback.assert_called_once(); bad.commit.assert_not_called()
```

```python
import re
from unittest import mock

def ident(name):
    if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", name):
        raise ValueError(f"bad identifier {name!r}")
    return f"[{name}]"

def bulk_insert(conn, table, columns, rows, batch=10_000, sizes=None):
    sql = (f"INSERT INTO {ident(table)} ({', '.join(ident(c) for c in columns)}) "
           f"VALUES ({', '.join('?' for _ in columns)})")
    cur = conn.cursor()
    cur.fast_executemany = True
    if sizes:
        cur.setinputsizes(sizes)
    batches = 0
    try:
        for start in range(0, len(rows), batch):
            cur.executemany(sql, rows[start:start + batch])
            batches += 1
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cur.close()
    return batches

conn = mock.MagicMock()
rows = [(i, f"name {i}") for i in range(25_000)]
assert bulk_insert(conn, "patients_stage", ["patient_id", "name"], rows, sizes=[(None, 0, 0), (100, 0, 0)]) == 3
cur = conn.cursor.return_value
assert cur.fast_executemany is True and cur.executemany.call_count == 3
print(cur.executemany.call_args_list[0].args[0])
assert cur.executemany.call_args_list[0].args[0] == ("INSERT INTO [patients_stage] ([patient_id], [name]) "
                                                     "VALUES (?, ?)")
cur.setinputsizes.assert_called_once_with([(None, 0, 0), (100, 0, 0)])
conn.commit.assert_called_once()
bad = mock.MagicMock()
bad.cursor.return_value.executemany.side_effect = [None, RuntimeError("truncation")]
try:
    bulk_insert(bad, "patients_stage", ["patient_id", "name"], rows)
    raise AssertionError
except RuntimeError as e:
    bad.rollback.assert_called_once()
    bad.commit.assert_not_called()
    print("rolled back after:", e)
```

Output:

```text
INSERT INTO [patients_stage] ([patient_id], [name]) VALUES (?, ?)
rolled back after: truncation
```
