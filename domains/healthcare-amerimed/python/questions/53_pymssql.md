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
