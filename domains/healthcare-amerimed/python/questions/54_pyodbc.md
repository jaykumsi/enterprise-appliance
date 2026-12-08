# 54 · pyodbc (ODBC for SQL Server, PostgreSQL and MySQL)

[All topics](README.md) · [Practice data](DATA_GUIDE.md) · Study material: [python-libraries/pyodbc](https://github.com/tinitiateprime/python/tree/main/python-libraries/pyodbc)

Subtopics: ODBC drivers and connection strings for SQL Server, PostgreSQL and MySQL, `?` parameters, fetching rows (Row objects), inserts/updates, transactions (autocommit off), `fast_executemany`, metadata (tables/columns), output converters and errors. Install: `pip install pyodbc` plus the ODBC driver for your database (e.g. "ODBC Driver 18 for SQL Server", psqlODBC, MySQL Connector/ODBC).

**Setup:** the AmeriMed tables from the SQL Server topic (`dbo.patients`, `dbo.encounters`, `dbo.claims`). The connection string comes from the environment variable `AMERIMED_ODBC`, e.g. `DRIVER={ODBC Driver 18 for SQL Server};SERVER=localhost,1433;DATABASE=amerimed;UID=sa;PWD=...;TrustServerCertificate=yes`.

Answers that need a database are shown but not executed in the instructor build; offline answers run.

Put `amerimed.py` in the same folder as your answer file and start with `from amerimed import *` whenever a question uses PATIENTS, ENCOUNTERS, CLAIMS or the other practice data.

Install first: `pip install pyodbc`

## Beginner

### ODBC-B01 · Installed drivers (offline)

List the ODBC drivers installed on this machine with `pyodbc.drivers()` and print whether a SQL Server driver is available.

### ODBC-B02 · Connection strings (offline)

Build ODBC connection strings for SQL Server, PostgreSQL and MySQL from dicts (`key=value;` pairs), wrapping values containing `;` in braces. Never print
the password.

### ODBC-B03 · Connecting

Connect with `pyodbc.connect(os.environ["AMERIMED_ODBC"], timeout=5)` and print the DBMS name and version with `conn.getinfo`.

### ODBC-B04 · Connection errors (offline)

Connect with a driver name that doesn't exist and catch `pyodbc.InterfaceError` (or `pyodbc.Error`); print the SQLSTATE code from `e.args[0]`.

### ODBC-B05 · SELECT with ? parameters

Query patients by state with `?` placeholders (pyodbc's paramstyle) and print the names.

### ODBC-B06 · Row objects

Show that pyodbc rows support index access, attribute access by column name and conversion to tuple.

### ODBC-B07 · fetchval

Use `cursor.execute(...).fetchval()` to get a single value (count of open encounters).

### ODBC-B08 · INSERT and commit

Insert a patient and commit (`autocommit` is False by default); print `cur.rowcount`.

### ODBC-B09 · UPDATE / DELETE

Update a patient's insurance and delete patient 150; commit and print rowcounts.

### ODBC-B10 · Column names

Build dicts from rows using `cursor.description` column names.

### ODBC-B11 · DB-API facts (offline)

Print pyodbc's `paramstyle`, `apilevel`, `version` (major part only) and whether `pyodbc.IntegrityError` subclasses `pyodbc.DatabaseError`.

### ODBC-B12 · Context manager

Use `with connect() as conn:` — in pyodbc this commits on success and rolls back on error, but does NOT close the connection; close it explicitly.

### ODBC-B13 · Iterating a cursor

Iterate over a cursor directly (`for row in cur.execute(...)`) to print each claim id and status.

### ODBC-B14 · Multiple parameters

Query encounters with several parameters at once (type and minimum charge) passing them as a tuple.

### ODBC-B15 · Mocked cursor (offline)

Test a `claim_status(conn, claim_id)` function using a `MagicMock` connection where `cursor().execute().fetchval()` returns `"Denied"`.

## Intermediate

### ODBC-I01 · fast_executemany

Insert 20,000 rows with `cursor.fast_executemany = True` (sends parameter arrays) vs normal executemany; compare timings.

### ODBC-I02 · Transactions

Move a payment between claims in one transaction; roll back if either update affects no rows.

### ODBC-I03 · Metadata

List tables with `cursor.tables(tableType="TABLE")` and the columns of `claims` with `cursor.columns(table="claims")`.

### ODBC-I04 · Same code, three databases

Write `count_open(conn, placeholder_sql)` that runs on SQL Server, PostgreSQL and MySQL via ODBC (pyodbc always uses `?`), showing only identifier quoting
changes (`[type]` vs `"type"` vs `` `type` ``). Build the three SQL strings.

### ODBC-I05 · Output converters

Register an output converter so SQL Server `DECIMAL` values come back as `float` instead of `Decimal` (e.g. for quick charts), using
`conn.add_output_converter(pyodbc.SQL_DECIMAL, ...)`.

### ODBC-I06 · Unicode settings

For drivers that mishandle Unicode (some MySQL/PostgreSQL ODBC setups), configure `conn.setdecoding` / `setencoding` to UTF-8.

### ODBC-I07 · Error handling

Catch `pyodbc.IntegrityError` for a duplicate key and read the SQLSTATE (`e.args[0]`, e.g. 23000) and driver message.

### ODBC-I08 · Pandas

Load a query into a DataFrame from a pyodbc connection by building it from rows and `description` (pandas warns when given a raw DBAPI connection other
than sqlite3; SQLAlchemy with `mssql+pyodbc` is the supported route).

### ODBC-I09 · Autocommit mode

Use `pyodbc.connect(..., autocommit=True)` for DDL statements like `CREATE DATABASE` that can't run inside a transaction.

### ODBC-I10 · IN lists

Build a `?, ?, ?` placeholder list for a variable number of claim ids and execute it.

### ODBC-I11 · Stored procedures

Call a stored procedure with ODBC call syntax `{CALL dbo.denied_claims (?)}` and fetch its result set.

### ODBC-I12 · Getting identity values

Insert into a table with an IDENTITY column and get the new id with `SELECT SCOPE_IDENTITY()` in the same batch (`SET NOCOUNT ON`).

### ODBC-I13 · Pooling (offline)

Show pyodbc's ODBC connection pooling flag `pyodbc.pooling` (must be set before the first connection) and explain in a comment what driver-manager pooling
does.

### ODBC-I14 · Reading in batches

Fetch a large result in batches with `fetchmany(1000)` in a loop to keep memory bounded, counting rows.

### ODBC-I15 · Timeouts

Set a query timeout with `conn.timeout = 2` and catch the operational error for a long `WAITFOR DELAY`.

## Advanced

### ODBC-A01 · Table-valued parameters

Pass many rows in one call with a SQL Server table-valued parameter: create a table type `dbo.ClaimIdList`, a procedure accepting it, and pass a list of
tuples from pyodbc.

### ODBC-A02 · Cross-database ETL

Copy the claims table from SQL Server to PostgreSQL through two ODBC connections (source and target strings from env vars) in batches of 500 with
`fast_executemany` on the target, verifying counts at the end.

### ODBC-A03 · Retry on transient errors

Write a decorator that retries a database function on transient SQLSTATEs (`08S01` communication link failure, `40001` deadlock/serialization, `HYT00`
timeout) and test it offline with fake `pyodbc.OperationalError` instances.

### ODBC-A04 · Generic data access layer

Write a small DAL class that hides dialect differences behind methods (`quote`, `limit_clause`) for `sqlserver`, `postgres` and `mysql`, and generates the
"top N claims by billed" query for each.

### ODBC-A05 · Schema comparison

Compare the column definitions of `claims` in two databases (e.g. dev and prod) using `cursor.columns()` from each connection, reporting missing columns and
type differences.

### ODBC-A06 · Streaming export

Stream a large query into a gzip-compressed CSV file with `fetchmany` batches and `csv.writer`, writing the header from `cursor.description`.

### ODBC-A07 · Parameter types

Some drivers guess parameter types badly (e.g. NVARCHAR(4000) for every string). Use `cursor.setinputsizes([(pyodbc.SQL_VARCHAR, 10, 0), ...])` before
`executemany` to declare exact types.

### ODBC-A08 · Testing with sqlite via adapters (offline)

Because pyodbc uses `?` like sqlite3, you can test SQL logic with sqlite3 directly: write `denied_totals(conn)` once, run it with an in-memory sqlite3
connection loaded with CLAIMS, and show the same function would accept a pyodbc connection.

### ODBC-A09 · Connection health checks

Write `healthcheck(conn_str)` that connects with a short timeout, runs `SELECT 1`, measures latency and returns a status dict (`ok`, `latency_ms`, `error`).
Run it against an invalid driver string (offline) to show the error path.

### ODBC-A10 · Bulk upsert via staging

Upsert 10,000 rows efficiently: fast_executemany into a temp staging table, then a single set-based MERGE into the target, all in one transaction.

### ODBC-A11 · Secrets for connection strings (offline)

Build the connection string at runtime from non-secret settings plus a password read from an environment variable (or a secrets file), and make sure logs
show a redacted version. Write `redact(conn_str)`.

### ODBC-A12 · Migrating pymssql code to pyodbc (offline)

Write `convert_placeholders(sql)` that converts pymssql/psycopg2-style `%s` and `%(name)s` placeholders to `?` and returns the ordered parameter names, so
named-parameter dicts can be passed to pyodbc. Test it.

### ODBC-A13 · Data lineage logging

Wrap a connection so every executed statement is logged with a hash of the SQL text, row count and duration (useful for audit/lineage), without logging
parameter values. Demonstrate with a fake cursor object.

### ODBC-A14 · Parsing connection strings (offline)

Parse an ODBC connection string back into a dict, handling braced values that contain `;` and doubled `}}` escapes, case-insensitive keys, and trailing
semicolons. Test with a tricky string.

### ODBC-A15 · Choosing an access layer

Write a decision helper `recommend_driver(db, needs)` that returns the recommended Python library (pyodbc, pymssql, psycopg2, PyMySQL, oracledb) and why,
given the database and needs like "windows auth", "async" or "bulk load". Print recommendations for 4 scenarios.

## Expert

Expert questions are job-ready challenges: each one combines several ideas, has traps in the data and ends with **acceptance checks**. Paste the checks under your answer and run it: if every `assert` passes, your answer is correct.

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
