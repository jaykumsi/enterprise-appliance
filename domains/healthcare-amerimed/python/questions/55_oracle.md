# 55 · Oracle Database (cx_Oracle / python-oracledb)

[All topics](README.md) · [Practice data](DATA_GUIDE.md) · Study material: [python-libraries/cx_oracle](https://github.com/tinitiateprime/python/tree/main/python-libraries/cx_oracle)

Subtopics: connecting (DSN, Easy Connect), cursors, bind variables (`:1` / `:name`), fetching, DML and commit, `executemany` with batch errors, PL/SQL calls (`callproc`, `callfunc`, OUT variables), RETURNING INTO, sequences and identity columns, LOBs, connection pools and errors. `cx_Oracle` was renamed to **python-oracledb** (`pip install oracledb`); the API is the same (`import oracledb`) and it works without an Oracle client in thin mode.

**Setup:** an Oracle schema with these tables (Oracle reserves `DATE`/`TYPE`, so the columns are `enc_date`/`enc_type`), loaded from `amerimed.py` (question ORA-B05). Settings come from `ORACLE_DSN` (e.g. `localhost:1521/FREEPDB1`), `ORACLE_USER`, `ORACLE_PASSWORD`.

```sql
CREATE TABLE patients (patient_id NUMBER(6) PRIMARY KEY, name VARCHAR2(100) NOT NULL, dob DATE NOT NULL, gender CHAR(1),
       state CHAR(2), region VARCHAR2(20), insurance VARCHAR2(30), phone VARCHAR2(20), email VARCHAR2(100));

CREATE TABLE encounters (encounter_id NUMBER(8) PRIMARY KEY, patient_id NUMBER(6) NOT NULL REFERENCES patients,
       provider_id NUMBER(4) NOT NULL, enc_date DATE NOT NULL, enc_type VARCHAR2(20) NOT NULL, status VARCHAR2(10) NOT NULL,
       charge NUMBER(10, 2));

CREATE TABLE claims (claim_id VARCHAR2(10) PRIMARY KEY, encounter_id NUMBER(8) NOT NULL REFERENCES encounters,
       payer VARCHAR2(30) NOT NULL, billed NUMBER(10, 2) NOT NULL, paid NUMBER(10, 2) DEFAULT 0 NOT NULL,
       status VARCHAR2(12) NOT NULL);
```

Answers that need a running database are shown but not executed in the instructor build; offline answers run.

Put `amerimed.py` in the same folder as your answer file and start with `from amerimed import *` whenever a question uses PATIENTS, ENCOUNTERS, CLAIMS or the other practice data.

Install first: `pip install oracledb`

## Beginner

### ORA-B01 · Connecting

Connect with `oracledb.connect(user=..., password=..., dsn="host:port/service")` from environment variables and print `conn.version`.

### ORA-B02 · Connection errors (offline)

Connect to `127.0.0.1:1/XEPDB1` and catch `oracledb.Error`; print the error's `full_code` (e.g. DPY-6005) from `e.args[0]`.

### ORA-B03 · DSN building (offline)

Build a DSN with `oracledb.makedsn(host, port, service_name=...)` and an Easy Connect string; print both.

### ORA-B04 · Create tables

Create the three tables (one `execute` per DDL statement — no trailing semicolons inside statements). DDL auto-commits in Oracle.

### ORA-B05 · Loading the practice data

Insert PATIENTS, ENCOUNTERS and CLAIMS with `executemany` and named binds (`:patient_id`), converting ISO date strings to `datetime.date`; commit.

### ORA-B06 · SELECT with binds

Query patients by state with a positional bind `:1` and with a named bind `:state`; print names.

### ORA-B07 · FETCH FIRST

Get the 3 most expensive encounters with `ORDER BY charge DESC NULLS LAST FETCH FIRST 3 ROWS ONLY`.

### ORA-B08 · DML and commit

Update patient 104's email, insert a new patient and delete them; commit and print `cur.rowcount` after each statement.

### ORA-B09 · Rows as dicts

Set `cur.rowfactory` to build dicts from `cur.description` column names, and print the Denied claims as dicts.

### ORA-B10 · Dates

Query encounters between two Python dates; Oracle DATE values come back as `datetime.datetime`. Print the type.

### ORA-B11 · Aggregates

Total billed per payer using GROUP BY; print the rows.

### ORA-B12 · DB-API facts (offline)

Print python-oracledb's `paramstyle`, `apilevel`, the major version, and whether `oracledb.IntegrityError` is a `DatabaseError`.

### ORA-B13 · Thin vs thick mode (offline)

Print whether python-oracledb is running in thin mode (`oracledb.is_thin_mode()`), and explain in a comment when you'd call `init_oracle_client()` for thick
mode.

### ORA-B14 · Context managers

Use `with oracledb.connect(...) as conn, conn.cursor() as cur:` so both close automatically.

### ORA-B15 · Mocked connection (offline)

Test `count_denied(conn)` with a `MagicMock` connection; assert the SQL used the bind `:1` and the parameter list.

## Intermediate

### ORA-I01 · RETURNING INTO

Insert a claim and get a computed value back with `RETURNING paid INTO :out`, using `cur.var(oracledb.NUMBER)` as the OUT bind.

### ORA-I02 · Identity columns

Create an `appointments` table with `id NUMBER GENERATED ALWAYS AS IDENTITY` and get the new id with RETURNING INTO.

### ORA-I03 · Batch errors

Insert several claims with `executemany(..., batcherrors=True)` where one row violates the primary key; print the failing row offsets and error messages,
and commit the good rows.

### ORA-I04 · Calling PL/SQL

Create a PL/SQL function `denied_total(p_payer)` returning the denied billed amount, and call it with `cur.callfunc(name, oracledb.NUMBER, [payer])`.

### ORA-I05 · Procedures with OUT parameters

Create a procedure `claim_summary(p_payer IN, p_count OUT, p_total OUT)` and call it with `callproc`, using `cur.var` for OUT parameters.

### ORA-I06 · Sequences

Create a sequence `claim_seq`, use `claim_seq.NEXTVAL` to build new claim ids like `C-7000`, and insert two claims.

### ORA-I07 · MERGE upsert

Upsert patient contacts with Oracle's `MERGE INTO patients USING dual ON (...)`.

### ORA-I08 · Arraysize and prefetch

Tune fetching for a large query by setting `cur.arraysize = 1000` and `cur.prefetchrows = 1000`; iterate and count rows.

### ORA-I09 · Errors

Catch a unique-constraint violation (`ORA-00001`) and print the Oracle error code from `e.args[0].code` and `.full_code`.

### ORA-I10 · LOBs

Store a long clinical note in a CLOB column and read it back as a string (`fetch_lobs=False` or `lob.read()`).

### ORA-I11 · Pandas

Load claims into pandas with oracledb (build the DataFrame from fetchall + description, lower-casing Oracle's upper-case column names).

### ORA-I12 · IN lists with binds

Bind a variable-length IN list by generating `:1, :2, :3` placeholders (or use a collection type for very large lists).

### ORA-I13 · Bind variable reuse (offline)

Explain bind variables and the shared SQL cache: generate 3 queries with literal values vs 1 query with a bind and show how many distinct SQL texts the
database would have to parse in each case.

### ORA-I14 · Transactions and savepoints

Use a SAVEPOINT inside a transaction: insert an encounter, set a savepoint, try a bad claim insert, roll back to the savepoint, insert a correct claim and
commit.

### ORA-I15 · Testing SQL with SQLite (offline)

Oracle uses `:name` binds, which SQLite also supports. Run a named-bind query written for Oracle against an in-memory SQLite table of CLAIMS to unit-test the
logic.

## Advanced

### ORA-A01 · Connection pools

Create a pool with `oracledb.create_pool(min=1, max=4, increment=1, ...)`, acquire connections in 4 threads to run queries, and close the pool.

### ORA-A02 · Bulk DML with array binds

Update the status of 5,000 claims in one round trip by `executemany` with a list of (status, id) tuples, then check `cur.getarraydmlrowcounts()` with
`arraydmlrowcounts=True`.

### ORA-A03 · Ref cursors

Return a result set from PL/SQL through a REF CURSOR OUT parameter (`SYS_REFCURSOR`) and iterate it in Python.

### ORA-A04 · Implicit results

Use Oracle 12c+ implicit results: a PL/SQL block calls `DBMS_SQL.RETURN_RESULT` twice; read both result sets with `cur.getimplicitresults()`.

### ORA-A05 · JSON in Oracle

Store FHIR-like JSON in a `JSON` (21c+) or `CLOB CHECK (doc IS JSON)` column and query a nested value with `JSON_VALUE(doc, '$.name[0].family')`.

### ORA-A06 · Output type handlers

Use an `outputtypehandler` on the connection so all NUMBER columns with a scale are fetched as `decimal.Decimal` (exact money) instead of float.

### ORA-A07 · Retry on transient errors (offline)

Write `is_transient(error)` for Oracle error codes that are worth retrying (ORA-03113 end-of-file, ORA-03114 not connected, ORA-12541 no listener, ORA-00060
deadlock) and test it with fake error objects having `.code`.

### ORA-A08 · Generating DDL (offline)

Generate Oracle `CREATE TABLE` DDL from a Python column spec (name, type, nullable, primary key) with validated identifiers, mapping Python types (int, str,
float, date) to NUMBER/VARCHAR2/NUMBER(p,s)/DATE.

### ORA-A09 · Paging with keyset

Implement keyset pagination (`WHERE encounter_id > :last ORDER BY encounter_id FETCH FIRST :n ROWS ONLY`) which stays fast on huge tables, unlike OFFSET.
Page through all encounters 4 at a time.

### ORA-A10 · Simulating keyset paging (offline)

Implement the same keyset pagination logic in pure Python over ENCOUNTERS (sorted by id) and compare it with OFFSET paging when a new row is inserted
between page requests (keyset doesn't skip or repeat rows).

### ORA-A11 · Auditing with triggers

Create a trigger on `claims` that writes old/new status and the session user (`SYS_CONTEXT('USERENV','SESSION_USER')`) to `claims_audit`; update from Python
and read the audit row.

### ORA-A12 · Migrating cx_Oracle code (offline)

Show the minimal migration from cx_Oracle to python-oracledb: write a compatibility import (`import oracledb as cx_Oracle` fallback) and print which names
the old code used that still exist on the new module (`connect`, `makedsn`, `SessionPool` vs `create_pool`).

### ORA-A13 · Exporting large tables

Export a large table to CSV with a high `arraysize`, writing in batches with `fetchmany`, and include a header from `cursor.description`.

### ORA-A14 · Session settings

Set session-level settings after connecting (`ALTER SESSION SET TIME_ZONE = 'UTC'`, `NLS_DATE_FORMAT`) using the connection's `callTimeout` to limit a
slow query to 2 seconds; catch the timeout error.

### ORA-A15 · Comparing date semantics (offline)

Oracle `DATE` includes a time part and comes back as `datetime`. Show the bug of comparing `enc_date = DATE '2024-01-05'` when rows have times, and the fix
`enc_date >= :d AND enc_date < :d + 1`, by simulating rows in Python.

## Expert

Expert questions are job-ready challenges: each one combines several ideas, has traps in the data and ends with **acceptance checks**. Paste the checks under your answer and run it: if every `assert` passes, your answer is correct.

### ORA-E01 · executemany with batch errors (load what you can, report the rest)

`cursor.executemany(sql, rows, batcherrors=True)` lets Oracle insert every good row and collect the bad ones instead of
failing the whole batch; `cursor.getbatcherrors()` returns error objects with `.offset` (row index) and `.message`.
Write `load_claims(conn, rows, max_errors=10)` that uses it, commits only if the number of errors is within
`max_errors` (otherwise rolls back), and returns `{"loaded": n, "errors": [(claim_id, message)], "committed": bool}`.
Unit-test it with `fake_conn(errors)` (a `MagicMock` connection whose cursor's `getbatcherrors` returns the
given list) and a small `FakeErr(offset, message)` dataclass.

Acceptance checks:

```python
from amerimed import CLAIMS
rows = [(c["claim_id"], c["billed"]) for c in CLAIMS]
conn = fake_conn([FakeErr(2, "ORA-00001: unique constraint violated"), FakeErr(5, "ORA-01400: cannot insert NULL")])
r = load_claims(conn, rows)
assert r == {"loaded": 6, "errors": [("C-5003", "ORA-00001: unique constraint violated"), ("C-5006", "ORA-01400: cannot insert NULL")], "committed": True}
cur = conn.cursor.return_value
assert cur.executemany.call_args.kwargs == {"batcherrors": True} and cur.executemany.call_args.args[0].count(":") == 2
conn2 = fake_conn([FakeErr(i, "ORA-00001") for i in range(3)])
assert load_claims(conn2, rows, max_errors=2)["committed"] is False and conn2.rollback.called
```

### ORA-E02 · Bind variables (the 1,000-item IN-list limit)

Oracle raises `ORA-01795` when an `IN (...)` list has more than **1,000** expressions. Write `in_list_query(column, ids,
chunk=1000)` returning `(sql, binds)` that splits the ids into `(col IN (:1, ..., :1000) OR col IN (:1001, ...))`
groups with **numbered** binds, deduplicates the ids while keeping their order, and returns `1 = 0` for an empty list
(never invalid SQL). Prove the generated SQL on SQLite by translating `:n` to `?n` (SQLite's numbered placeholder).

Acceptance checks:

```python
sql, binds = in_list_query("encounter_id", list(range(1000, 3500)) + [1001])
assert sql.count(" IN (") == 3 and ":1000)" in sql and "(:1001" in sql and len(binds) == 2500
assert in_list_query("encounter_id", []) == ("1 = 0", [])
assert run_on_sqlite(*in_list_query("encounter_id", [1010, 1003, 1003, 9999])) == [1003, 1010]
assert len(run_on_sqlite(sql, binds)) == 10
```

### ORA-E03 · PL/SQL calls (callfunc, callproc and OUT variables)

Write a small data-access layer for an Oracle billing package: `balance(conn, pid)` uses
`cursor.callfunc("billing_pkg.patient_balance", oracledb.DB_TYPE_NUMBER, [pid])`; `close_encounter(conn, eid, charge)`
uses `cursor.callproc("billing_pkg.close_encounter", [eid, charge, status_var])` where `status_var =
cursor.var(oracledb.DB_TYPE_VARCHAR)` is an OUT parameter read with `.getvalue()`; a non-`OK` status raises
`BillingError`. Include the PL/SQL package spec as text. Test with mocks: the right names, types and arguments.

Acceptance checks:

```python
from unittest import mock
import oracledb
conn = mock.MagicMock()
cur = conn.cursor.return_value.__enter__.return_value
cur.callfunc.return_value = 100.0
assert balance(conn, 101) == 100.0
cur.callfunc.assert_called_once_with("billing_pkg.patient_balance", oracledb.DB_TYPE_NUMBER, [101])
cur.var.return_value.getvalue.return_value = "OK"
close_encounter(conn, 1010, 95.0)
assert cur.callproc.call_args.args[0] == "billing_pkg.close_encounter" and cur.callproc.call_args.args[1][:2] == [1010, 95.0]
cur.var.assert_called_with(oracledb.DB_TYPE_VARCHAR)
cur.var.return_value.getvalue.return_value = "ALREADY_CLOSED"
try:
    close_encounter(conn, 1001, 1.0); raise AssertionError
except BillingError as e:
    assert "ALREADY_CLOSED" in str(e)
assert "FUNCTION patient_balance" in PACKAGE_SPEC
```

### ORA-E04 · Dates (index-friendly date ranges instead of TRUNC)

Oracle `DATE` columns include a time. `WHERE TRUNC(visit_time) = :d` is correct but cannot use a normal index on
`visit_time`; the index-friendly form is a **half-open range** `visit_time >= :d AND visit_time < :d + 1`. Write
`day_range(day)`, `month_range(year, month)` (handling December) and `range_sql(column, start, end)` that returns the
Oracle SQL with binds. Prove the range logic with SQLite on timestamps at 00:00:00, 23:59:59 and the next midnight
(the next midnight must be **excluded**). `count_on_sqlite(day)` and `count_month_on_sqlite(year, month)` count rows
of a `visits(visit_time)` table holding `2024-02-29 23:59:59`, `2024-03-01 00:00:00`, `2024-03-01 23:59:59`,
`2024-03-02 00:00:00`, `2024-02-01 00:00:00`, `2024-02-15 12:00:00` and `2024-02-28 08:30:00`.

Acceptance checks:

```python
import datetime as dt
assert month_range(2024, 12) == (dt.datetime(2024, 12, 1), dt.datetime(2025, 1, 1))
assert range_sql("visit_time", *day_range(dt.date(2024, 3, 1))) == ("visit_time >= :start_ts AND visit_time < :end_ts",
    {"start_ts": dt.datetime(2024, 3, 1), "end_ts": dt.datetime(2024, 3, 2)})
assert count_on_sqlite(dt.date(2024, 3, 1)) == 2
assert count_month_on_sqlite(2024, 2) == 4
```

### ORA-E05 · Hierarchical queries (CONNECT BY and recursive CTEs)

Providers refer patients to other providers; the `referrals` table has `(provider_id, referred_by)`. Write the Oracle
query with `START WITH referred_by IS NULL CONNECT BY PRIOR provider_id = referred_by` returning each provider's
`LEVEL` and `SYS_CONNECT_BY_PATH(name, '/')`. Then write the **portable** recursive CTE (`WITH RECURSIVE` in SQLite /
PostgreSQL, plain `WITH` in Oracle 11gR2+) and run it on SQLite: it must return the same levels and paths, ordered
depth-first like `CONNECT BY` (use the path as the sort key). Test data: the 4 PROVIDERS plus provider 5
`Dr. Ana Silva`; referrals `(1, None), (2, 1), (3, 2), (4, 2), (5, 1)`; write `referral_tree()` returning the rows.

Acceptance checks:

```python
rows = referral_tree()
assert rows[0] == (1, 1, "/Dr. Priya Nair")
assert (3, 3, "/Dr. Priya Nair/Dr. Thomas Reed/Dr. Laura Kim") in rows
assert [r[0] for r in rows] == [1, 5, 2, 3, 4]
assert "CONNECT BY PRIOR r.provider_id = r.referred_by" in ORACLE_SQL
```
