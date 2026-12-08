# 53 · SQL Server with pymssql

[All topics](README.md) · [Practice data](DATA_GUIDE.md) · Study material: [python-libraries/pymssql](https://github.com/tinitiateprime/python/tree/main/python-libraries/pymssql)

Subtopics: connecting to Microsoft SQL Server, cursors (tuple and `as_dict=True`), parameters (`%s`, `%(name)s`), fetching, inserts/updates/deletes, transactions, identity values, `OUTPUT` clauses, MERGE upserts, stored procedures, errors and T-SQL specifics (TOP, square-bracket identifiers, NVARCHAR). Install: `pip install pymssql`.

**Setup:** a SQL Server database `amerimed` with these tables, loaded from `amerimed.py` (question MS-B05). Settings come from `MSSQL_SERVER`, `MSSQL_PORT`, `MSSQL_DATABASE`, `MSSQL_USER`, `MSSQL_PASSWORD`.

```sql
IF OBJECT_ID('dbo.patients') IS NULL
CREATE TABLE dbo.patients (
    patient_id INT PRIMARY KEY, name NVARCHAR(100) NOT NULL, dob DATE NOT NULL, gender CHAR(1), state CHAR(2),
    region NVARCHAR(20), insurance NVARCHAR(30), phone VARCHAR(20), email NVARCHAR(100));
IF OBJECT_ID('dbo.encounters') IS NULL
CREATE TABLE dbo.encounters (
    encounter_id INT PRIMARY KEY, patient_id INT NOT NULL REFERENCES dbo.patients(patient_id), provider_id INT NOT NULL,
    [date] DATE NOT NULL, [type] NVARCHAR(20) NOT NULL, status NVARCHAR(10) NOT NULL, charge DECIMAL(10, 2));
IF OBJECT_ID('dbo.claims') IS NULL
CREATE TABLE dbo.claims (
    claim_id VARCHAR(10) PRIMARY KEY, encounter_id INT NOT NULL REFERENCES dbo.encounters(encounter_id),
    payer NVARCHAR(30) NOT NULL, billed DECIMAL(10, 2) NOT NULL, paid DECIMAL(10, 2) NOT NULL DEFAULT 0, status NVARCHAR(12) NOT NULL);
```

Answers that need a running server are shown but not executed in the instructor build; offline answers run.

Put `amerimed.py` in the same folder as your answer file and start with `from amerimed import *` whenever a question uses PATIENTS, ENCOUNTERS, CLAIMS or the other practice data.

Install first: `pip install pymssql`

## Beginner

### MS-B01 · Connecting

Connect with `pymssql.connect(server=..., user=..., password=..., database=...)` from environment variables and print `SELECT @@VERSION` (first line).

### MS-B02 · Connection errors

Connect to a closed port (`127.0.0.1:1`) with `login_timeout=2` and catch `pymssql.OperationalError` (also a `pymssql.Error`).

### MS-B03 · SELECT with TOP

Get the 3 most expensive encounters with `SELECT TOP 3 ... ORDER BY charge DESC`.

### MS-B04 · Create tables

Create the tables with the setup DDL (one `execute` can run a T-SQL batch) and commit.

### MS-B05 · Loading the practice data

Insert PATIENTS, ENCOUNTERS and CLAIMS with `executemany` and named parameters (`%(patient_id)s`); commit.

### MS-B06 · Parameters

Query patients of one state with `WHERE state = %s` (tuple parameter) and print their names.

### MS-B07 · Dict rows

Use `conn.cursor(as_dict=True)` to get rows as dicts for Denied claims.

### MS-B08 · Square brackets

`date` and `type` are reserved-ish words in T-SQL. Query them with square brackets (`[date]`, `[type]`) and filter Emergency encounters.

### MS-B09 · INSERT and commit

Insert a new patient with NVARCHAR text containing accents (`José Müller`) and commit; read it back.

### MS-B10 · UPDATE / DELETE

Update patient 104's email and delete patient 140; print `cur.rowcount` for each.

### MS-B11 · Aggregates

Total billed and paid per payer with GROUP BY; also COUNT the claims.

### MS-B12 · DB-API facts (offline)

Print pymssql's `paramstyle`, `apilevel` and the MRO of `pymssql.IntegrityError`.

### MS-B13 · Identity columns

Create an `appointments` table with `id INT IDENTITY(1,1)` and get the new id after an insert with `SELECT SCOPE_IDENTITY()` (or `cur.lastrowid`).

### MS-B14 · Closing safely

Use `with connect() as conn:` and `with conn.cursor() as cur:` so both are closed even when a query fails.

### MS-B15 · Mocked connection (offline)

Unit-test `open_encounters(conn)` with a `MagicMock` connection returning canned rows, and assert the SQL contained `status = %s`.

## Intermediate

### MS-I01 · Transactions

Create an encounter and its claim in one transaction; on error roll back both. Trigger the error with a duplicate claim id.

### MS-I02 · OUTPUT clause

Use `INSERT ... OUTPUT inserted.*` to get the inserted row back, and `UPDATE ... OUTPUT deleted.status, inserted.status` to see old and new values.

### MS-I03 · MERGE upsert

Upsert patient contacts with a T-SQL `MERGE` using a parameterised source row.

### MS-I04 · Stored procedures

Create a stored procedure `dbo.denied_claims @payer` and call it with `cur.callproc("dbo.denied_claims", ("Aetna",))`; print the result rows.

### MS-I05 · Pagination

Page through encounters with `ORDER BY ... OFFSET %s ROWS FETCH NEXT %s ROWS ONLY` (3 per page) until no rows come back.

### MS-I06 · Duplicate keys

Catch the duplicate-key error for an existing claim id and print SQL Server's message number (2627 for PK violations) from the exception args.

### MS-I07 · Dates and DATETIME2

Insert and read a check-in time into a `DATETIME2` column from a Python `datetime`, and query encounters between two `date` parameters.

### MS-I08 · Pandas

Read claims into a DataFrame and compute paid/billed per payer.

### MS-I09 · IN lists

Query an arbitrary list of claim ids with a generated list of `%s` placeholders.

### MS-I10 · Bulk insert performance

Insert 5,000 rows with `executemany` vs a single multi-row `INSERT ... VALUES (...), (...)` statement per 500 rows (SQL Server allows 1000 rows per VALUES
list); compare timings.

### MS-I11 · Isolation levels

Set `SET TRANSACTION ISOLATION LEVEL SNAPSHOT` (if enabled) or READ COMMITTED for a report and print the session's level from `sys.dm_exec_sessions`.

### MS-I12 · Safe identifiers (offline)

Write `quote_ident(name)` that validates an identifier and returns it in square brackets (escaping `]` as `]]`), and use it to build a sort clause.

### MS-I13 · Schema inspection

List the columns and data types of `dbo.claims` from `INFORMATION_SCHEMA.COLUMNS`.

### MS-I14 · Window functions

Rank encounters by charge within each type with `ROW_NUMBER() OVER (PARTITION BY [type] ORDER BY charge DESC)` and keep the top one per type.

### MS-I15 · Generating T-SQL (offline)

Generate a parameterised T-SQL MERGE statement for any table from a key column list and a row dict (identifiers validated and bracketed), and print it.

## Advanced

### MS-A01 · Queue processing with locking hints

Let multiple workers claim pending claims safely with `UPDATE TOP (1) ... WITH (ROWLOCK, READPAST, UPDLOCK) ... OUTPUT inserted.claim_id`.

### MS-A02 · Deadlock retry

Retry a transaction when SQL Server chooses it as a deadlock victim (error 1205), up to 3 times with backoff.

### MS-A03 · Table-valued data via JSON

Send many rows in ONE round trip by passing a JSON array as a parameter and expanding it on the server with `OPENJSON`, inserting vitals rows.

### MS-A04 · Temporal history

Create a system-versioned temporal table for claims status history and query the status of a claim AS OF an earlier time from Python.

### MS-A05 · Error mapping

Map SQL Server error numbers to friendly application errors (2627/2601 duplicate, 547 foreign key, 8152/2628 truncation, 1205 deadlock) in a function and
test it offline with fake exception args.

### MS-A06 · Change tracking export

Export only changed claims since the last run using a `rowversion` column: store the last exported rowversion in a state file and query rows greater than
it.

### MS-A07 · Repository and unit of work

Implement a `UnitOfWork` context manager that opens a connection, exposes repositories (`patients`, `claims`), commits on success and rolls back on any
exception.

### MS-A08 · Testing SQL generation (offline)

Test a function that builds a WHERE clause from optional filters (payer, status, min_billed) with pytest-style asserts on the SQL text and the parameter
tuple, for several filter combinations.

### MS-A09 · Long-running query timeouts

Protect reports with a query timeout: connect with `timeout=5` (seconds per query in pymssql) and catch the timeout error for `WAITFOR DELAY '00:00:10'`.

### MS-A10 · Comparing pymssql and pyodbc (offline)

Print the DB-API differences between pymssql and pyodbc relevant when porting code: paramstyle (`%s` vs `?`), dict rows, and how to get column names.

### MS-A11 · Data quality report

Run several data-quality checks as T-SQL queries from a list and produce a report; flag the run as failed if any check exceeds its threshold.

### MS-A12 · Multiple result sets

Execute a batch that returns two result sets (patients count, encounters count) and read both with `cur.nextset()`.

### MS-A13 · Row-level security idea

Use `SESSION_CONTEXT` to tell SQL Server which clinic the app user belongs to (`EXEC sp_set_session_context 'clinic', 'TX'`), and a view filtering by it;
query the view from Python.

### MS-A14 · Resilient connecting (offline)

Cloud SQL Server can drop or refuse connections briefly (failovers). Write `connect_with_retry(connect_fn, attempts, base_delay, sleep)` that retries on
`pymssql.OperationalError` with exponential backoff and jitter, and test it with a fake connect function that fails twice (inject a fake `sleep`).

### MS-A15 · Simulating with SQLite (offline)

Prototype the claims-aging query logic with SQLite in memory (load CLAIMS and ENCOUNTERS), using CASE buckets like you'd write in T-SQL, and print the
aging buckets as of 2024-04-30.

## Expert

Expert questions are job-ready challenges: each one combines several ideas, has traps in the data and ends with **acceptance checks**. Paste the checks under your answer and run it: if every `assert` passes, your answer is correct.

### MS-E01 · MERGE upserts (generating T-SQL safely)

Write `merge_sql(table, key_cols, update_cols, n_rows)` that generates a T-SQL `MERGE` statement for **many** rows in one
call: the source is a `VALUES` list with `%s` placeholders (`(%s, %s, ...), (...)`) aliased `AS src (cols...)`,
`WHEN MATCHED AND (any column differs) THEN UPDATE`, `WHEN NOT MATCHED BY TARGET THEN INSERT`, an
`OUTPUT $action, inserted.<key>` clause, and the mandatory terminating `;`. Identifiers are bracket-quoted and must be
plain names (validate). Return `(sql, flatten(rows))`-ready text. Then check the logic by applying the same rows on the
SQLite stand-in with `ON CONFLICT`.

Acceptance checks:

```python
sql = merge_sql("claims", ["claim_id"], ["paid", "status"], 2)
assert sql.startswith("MERGE [claims] AS tgt USING (VALUES (%s, %s, %s), (%s, %s, %s)) AS src ([claim_id], [paid], [status])")
assert "WHEN MATCHED AND (tgt.[paid] <> src.[paid] OR tgt.[status] <> src.[status])" in sql
assert sql.rstrip().endswith("OUTPUT $action, inserted.[claim_id];") and sql.count("%s") == 6
try:
    merge_sql("claims; DROP TABLE x", ["claim_id"], ["paid"], 1); raise AssertionError
except ValueError:
    pass
assert apply_on_sqlite([("C-5005", 8010.0, "Paid"), ("C-5010", 0.0, "Pending")]) == {"C-5005": "Paid", "C-5010": "Pending"}
```

### MS-E02 · Parameters (the 2,100-parameter limit and OPENJSON)

SQL Server allows at most **2,100 parameters** per statement, so `WHERE encounter_id IN (%s, %s, ...)` breaks for large
id lists. Write `ids_query(ids)` returning `(sql, params)`: up to 2,000 ids use a normal `IN` list; more ids are sent as
**one** JSON parameter and unpacked with `OPENJSON(%s) WITH (id int '$')`. Prove the strategy on the SQLite stand-in by
translating `OPENJSON(?)` to SQLite's equivalent `json_each(?)` (`value` column), and show both paths return the same
encounters.

Acceptance checks:

```python
import json
small_sql, small_params = ids_query([1001, 1003])
assert small_sql.endswith("IN (%s, %s)") and small_params == [1001, 1003]
big = list(range(1000, 6000))
big_sql, big_params = ids_query(big)
assert "OPENJSON(%s)" in big_sql and len(big_params) == 1 and json.loads(big_params[0])[:2] == [1000, 1001]
assert run_on_sqlite(small_sql, small_params) == [1001, 1003]
assert run_on_sqlite(big_sql, big_params) == list(range(1001, 1011))
```

### MS-E03 · Stored procedures (output parameters, tested with a mock)

Write `patient_balance(conn, pid)` that calls the stored procedure `dbo.usp_PatientBalance @PatientId, @Balance OUTPUT`
with pymssql: `cursor.callproc("dbo.usp_PatientBalance", (pid, pymssql.output(float)))` returns the parameter tuple with
the output value filled in. Convert a `None` balance to `0.0`, raise `LookupError` when the procedure signals an unknown
patient (balance `-1`), and always close the cursor. Unit-test it **without SQL Server** using `unittest.mock`: check the
exact procedure name and that the second argument is a `pymssql.output` object. Include the T-SQL for the procedure in `PROC_SQL`, and write `fake_conn(result)` returning a
`MagicMock` connection whose cursor's `callproc` returns `result`.

Acceptance checks:

```python
import pymssql
conn = fake_conn(result=(101, 100.0))
assert patient_balance(conn, 101) == 100.0
args = conn.cursor.return_value.callproc.call_args.args
assert args[0] == "dbo.usp_PatientBalance" and args[1][0] == 101 and isinstance(args[1][1], pymssql.output)
assert patient_balance(fake_conn(result=(102, None)), 102) == 0.0
try:
    patient_balance(fake_conn(result=(999, -1.0)), 999); raise AssertionError
except LookupError:
    pass
assert conn.cursor.return_value.close.called and "CREATE OR ALTER PROCEDURE dbo.usp_PatientBalance" in PROC_SQL
```

### MS-E04 · Identity values and OUTPUT (mapping client rows to new ids)

When inserting many new encounters, the app needs each new `encounter_id` **matched to the row it came from**.
`SCOPE_IDENTITY()` only returns the last id, and `OUTPUT inserted.encounter_id` does not guarantee row order. The
reliable pattern: send a client-side `ref` column, and `OUTPUT inserted.encounter_id, inserted.ref`. Write the T-SQL text,
then implement `insert_with_refs(conn, rows)` on the SQLite stand-in (`RETURNING encounter_id, ref`), returning
`{ref: new_id}`, and prove it is correct even if the returned order were shuffled.

Acceptance checks:

```python
conn = _sqlite_amerimed(); conn.execute("ALTER TABLE encounters ADD COLUMN ref TEXT")
rows = [{"ref": "tmp-a", "patient_id": 108, "type": "Outpatient"}, {"ref": "tmp-b", "patient_id": 104, "type": "Emergency"}]
ids = insert_with_refs(conn, rows, shuffle=True)
assert ids == {"tmp-a": 1011, "tmp-b": 1012}
assert conn.execute("SELECT patient_id FROM encounters WHERE encounter_id = ?", (ids["tmp-b"],)).fetchone()[0] == 104
assert "OUTPUT inserted.encounter_id, inserted.ref" in TSQL
```

### MS-E05 · Testing T-SQL locally (a small dialect translator)

Developers want to unit-test reporting queries written for SQL Server without a server. Write `to_sqlite(tsql)` that
translates a safe subset: `SELECT TOP n ...` -> `... LIMIT n`, `[identifier]` -> `"identifier"`, `ISNULL(` ->
`COALESCE(`, `GETDATE()` -> `CURRENT_TIMESTAMP`, `LEN(` -> `LENGTH(`, `+` string concatenation between quoted literals
and columns is **not** supported (raise `NotImplementedError` if `N'` literals appear). Run three translated reports on
the SQLite stand-in and check the results.

Acceptance checks:

```python
q1 = "SELECT TOP 3 [encounter_id], ISNULL([charge], 0) AS charge FROM [encounters] ORDER BY ISNULL([charge], 0) DESC"
assert to_sqlite(q1) == 'SELECT "encounter_id", COALESCE("charge", 0) AS charge FROM "encounters" ORDER BY COALESCE("charge", 0) DESC LIMIT 3'
conn = _sqlite_amerimed()
assert [r[0] for r in conn.execute(to_sqlite(q1))] == [1005, 1002, 1007]
q2 = "SELECT TOP 1 [name], LEN([name]) AS n FROM [patients] ORDER BY LEN([name]) DESC, [name]"
assert conn.execute(to_sqlite(q2)).fetchone() == ("Michael Brown", 13)
try:
    to_sqlite("SELECT N'x'"); raise AssertionError
except NotImplementedError:
    pass
```
