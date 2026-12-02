# 52 · MySQL with PyMySQL

[All topics](README.md) · [Practice data](DATA_GUIDE.md) · Study material: [python-libraries/pymysql](https://github.com/tinitiateprime/python/tree/main/python-libraries/pymysql)

Subtopics: connecting, cursors (tuple and DictCursor), parameterised queries (`%s`, `%(name)s`), fetching, inserts/updates/deletes, transactions (autocommit off by default), errors, bulk inserts, character sets, and streaming large results (SSCursor). Install: `pip install pymysql`.

**Setup:** a MySQL 8 database `amerimed` with these tables (InnoDB for transactions/foreign keys), loaded from `amerimed.py` (question MY-B05). Settings come from `MYSQL_HOST`, `MYSQL_PORT`, `MYSQL_DATABASE`, `MYSQL_USER`, `MYSQL_PASSWORD`.

```sql
CREATE TABLE IF NOT EXISTS patients (
        patient_id INT PRIMARY KEY, name VARCHAR(100) NOT NULL, dob DATE NOT NULL, gender CHAR(1), state CHAR(2),
        region VARCHAR(20), insurance VARCHAR(30), phone VARCHAR(20), email VARCHAR(100)
    ) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS encounters (
        encounter_id INT PRIMARY KEY, patient_id INT NOT NULL, provider_id INT NOT NULL, date DATE NOT NULL,
        type VARCHAR(20) NOT NULL, status VARCHAR(10) NOT NULL, charge DECIMAL(10, 2),
        FOREIGN KEY (patient_id) REFERENCES patients(patient_id)
    ) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS claims (
        claim_id VARCHAR(10) PRIMARY KEY, encounter_id INT NOT NULL, payer VARCHAR(30) NOT NULL,
        billed DECIMAL(10, 2) NOT NULL, paid DECIMAL(10, 2) NOT NULL DEFAULT 0, status VARCHAR(12) NOT NULL,
        FOREIGN KEY (encounter_id) REFERENCES encounters(encounter_id)
    ) ENGINE=InnoDB;
```

Answers that need a running server are shown but not executed in the instructor build; offline answers run.

Put `amerimed.py` in the same folder as your answer file and start with `from amerimed import *` whenever a question uses PATIENTS, ENCOUNTERS, CLAIMS or the other practice data.

Install first: `pip install pymysql`

## Beginner

### MY-B01 · Connecting

Connect with `pymysql.connect(...)` using environment variables and `charset="utf8mb4"`, print the server version (`conn.get_server_info()`) and close.

### MY-B02 · Connection errors

Try to connect to `127.0.0.1:1` with `connect_timeout=2` and catch `pymysql.err.OperationalError`; print its error code.

### MY-B03 · SELECT

Run `SELECT patient_id, name FROM patients ORDER BY patient_id` with a cursor in a `with` block and print all rows.

### MY-B04 · Create tables

Create the three tables by executing each statement of the setup DDL list (PyMySQL runs one statement per `execute`).

### MY-B05 · Loading the practice data

Insert PATIENTS, ENCOUNTERS and CLAIMS with `executemany` and named parameters, using `INSERT IGNORE` so re-running is safe; commit once.

### MY-B06 · Parameters

Query patients by insurance with `WHERE insurance = %s`. Show (offline) how PyMySQL escapes a dangerous value with `conn.escape`-like
`pymysql.converters.escape_string`.

### MY-B07 · DictCursor

Use `cursorclass=pymysql.cursors.DictCursor` to get rows as dicts and print the Denied claims.

### MY-B08 · Commit is required

PyMySQL does NOT autocommit by default. Insert a row without commit, reconnect, and show it isn't there; then insert with commit.

### MY-B09 · UPDATE / DELETE

Update the email of patient 104 and delete patient 120; print affected row counts (`cur.rowcount`).

### MY-B10 · lastrowid

Create a table with an AUTO_INCREMENT id (`appointments`) and use `cur.lastrowid` to get the id of an inserted appointment.

### MY-B11 · Aggregates

Print total billed and paid per payer with GROUP BY.

### MY-B12 · Python types (offline)

Show how PyMySQL converts Python values to SQL literals with `pymysql.converters.escape_item` for str, int, float, None, date and Decimal.

### MY-B13 · Error classes (offline)

Print the PyMySQL exception hierarchy for `IntegrityError` and show it follows the DB-API (`pymysql.err.DatabaseError`).

### MY-B14 · Context managers

Use `with connect() as conn:` (closes on exit) together with `with conn.cursor() as cur:` and commit explicitly.

### MY-B15 · Joins

List encounters with patient names using a JOIN, ordered by date.

## Intermediate

### MY-I01 · Transactions with rollback

Admit a patient: insert an encounter and its claim in one transaction; if the claim insert fails (duplicate claim id), roll back the encounter too.

### MY-I02 · Bulk inserts

Insert 10,000 vitals rows with `executemany` (PyMySQL batches INSERT ... VALUES into multi-row statements automatically) and time it.

### MY-I03 · Upserts

Use `INSERT ... ON DUPLICATE KEY UPDATE` to upsert patient contact details.

### MY-I04 · Streaming results

Read a large result with `pymysql.cursors.SSCursor` (unbuffered, server-side) so rows are fetched as you iterate instead of all at once.

### MY-I05 · Handling duplicates

Catch `pymysql.err.IntegrityError` for a duplicate primary key and print MySQL's error code 1062.

### MY-I06 · Pandas

Read a query into pandas and compute the denial rate per payer.

### MY-I07 · IN lists

Query several patient ids with an `IN (...)` clause safely by generating the right number of `%s` placeholders.

### MY-I08 · Dynamic identifiers (offline)

Column/table names can't be parameters. Validate a requested sort column against an allow-list and quote it with backticks; build the SQL string and show
a rejected value.

### MY-I09 · Unicode

Insert and read back a patient name with accents and an emoji note using `utf8mb4` (MySQL's real UTF-8). Explain in a comment why `utf8` (utf8mb3) isn't
enough.

### MY-I10 · Autocommit

Open a connection with `autocommit=True` for simple scripts and show each statement is committed immediately.

### MY-I11 · Reconnects

Long-running jobs may lose the connection (`server has gone away`). Use `conn.ping(reconnect=True)` before work, and wrap queries in a retry on
`OperationalError`.

### MY-I12 · Testing with mocks (offline)

Unit-test a `patient_name(conn, pid)` function with a `MagicMock` connection (no server) and assert the executed SQL/parameters.

### MY-I13 · Mogrify (offline-ish)

Use `cursor.mogrify(sql, params)` to see the exact SQL PyMySQL would send (requires a connection object for escaping); explain it is for debugging only.

### MY-I14 · Date handling

Query encounters in a date range with Python `date` parameters and show MySQL DATE comes back as `datetime.date`.

### MY-I15 · Stored procedures

Create a stored procedure `denied_claims_for(payer)` and call it with `cur.callproc`; read the result set.

## Advanced

### MY-A01 · Row locking for workers

Let several worker processes pick pending claims safely with `SELECT ... FOR UPDATE SKIP LOCKED` (MySQL 8) inside a transaction.

### MY-A02 · Isolation levels

Set the session isolation level to READ COMMITTED for a reporting connection and REPEATABLE READ (default) for another; print each with
`SELECT @@transaction_isolation`.

### MY-A03 · Deadlock retry

Wrap a transaction in a retry loop that retries on MySQL deadlock (error 1213) and lock wait timeout (1205) with backoff.

### MY-A04 · Batch loading from CSV

Load a large CSV of claims in batches of 1,000 rows (stream the file), committing per batch and reporting progress; rows failing conversion are written to a
reject file.

### MY-A05 · JSON columns

Store patient preferences in a MySQL `JSON` column and query a nested value with `JSON_EXTRACT` / `->>`.

### MY-A06 · Window functions

Use MySQL 8 window functions from Python: rank claims by billed within each payer and compute each claim's share of the payer total.

### MY-A07 · Repository with type mapping

Implement a `PatientRepository` returning dataclasses, with `find(**filters)` that builds a WHERE clause from allowed columns and parameters.

### MY-A08 · Testing against SQLite (offline)

Make data-access code portable between MySQL and SQLite for tests by abstracting the placeholder style; run the same `denied_total` function against an
in-memory SQLite database with converted placeholders.

### MY-A09 · Generated SQL (offline)

Write `insert_sql(table, row, upsert_keys=())` that generates a parameterised MySQL INSERT (optionally with ON DUPLICATE KEY UPDATE for non-key columns)
from a dict, quoting identifiers with backticks after validating them.

### MY-A10 · Connection settings

Configure a connection for a reporting job: read timeout, write timeout, `init_command` to set the session time zone to UTC and `sql_mode` to STRICT.
Verify with a query.

### MY-A11 · Strict mode errors

Show the effect of STRICT mode: inserting a too-long state code or an invalid date raises an error instead of silently truncating. Catch
`pymysql.err.DataError`.

### MY-A12 · Change audit with triggers

Create a MySQL trigger that writes old/new claim status to `claims_audit` on update, update a claim from Python, and read the audit rows.

### MY-A13 · Comparing MySQL drivers (offline)

Compare PyMySQL and mysql-connector-python at the API level without a server: print each module's `paramstyle`, `apilevel`, and whether both expose
`IntegrityError`, so code written to the DB-API works with either.

### MY-A14 · Data quality checks in SQL

Run a set of data-quality queries from Python (orphan encounters, claims where paid > billed, patients without contact info) and print a report with
counts; each check is a (name, sql) pair.

### MY-A15 · Exporting to CSV

Export a large query to CSV efficiently with an SSCursor and `csv.writer`, writing the header from `cur.description`; never hold all rows in memory.
