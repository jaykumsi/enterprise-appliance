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
