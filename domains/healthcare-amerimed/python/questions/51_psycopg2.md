# 51 · PostgreSQL with psycopg2

[All topics](README.md) · [Practice data](DATA_GUIDE.md) · Study material: [python-libraries/psycopg2](https://github.com/tinitiateprime/python/tree/main/python-libraries/psycopg2)

Subtopics: connecting, cursors, executing queries with parameters (`%s` / `%(name)s`), fetching, inserting/updating/deleting, transactions and rollback, error classes, dict cursors, bulk loading (`execute_values`, `COPY`), safe SQL composition (`psycopg2.sql`), server-side cursors and connection pools. Install: `pip install psycopg2-binary`.

**Setup:** a PostgreSQL database (local or Docker) with these tables, loaded from `amerimed.py` (see question PG-B05). Connection settings come from environment variables `PGHOST`, `PGPORT`, `PGDATABASE`, `PGUSER`, `PGPASSWORD`.

```sql
CREATE TABLE IF NOT EXISTS patients (
    patient_id  INTEGER PRIMARY KEY,
    name        TEXT NOT NULL,
    dob         DATE NOT NULL,
    gender      CHAR(1),
    state       CHAR(2),
    region      TEXT,
    insurance   TEXT,
    phone       TEXT,
    email       TEXT
);
CREATE TABLE IF NOT EXISTS encounters (
    encounter_id INTEGER PRIMARY KEY,
    patient_id   INTEGER NOT NULL REFERENCES patients(patient_id),
    provider_id  INTEGER NOT NULL,
    date         DATE NOT NULL,
    type         TEXT NOT NULL,
    status       TEXT NOT NULL,
    charge       NUMERIC(10, 2)
);
CREATE TABLE IF NOT EXISTS claims (
    claim_id     TEXT PRIMARY KEY,
    encounter_id INTEGER NOT NULL REFERENCES encounters(encounter_id),
    payer        TEXT NOT NULL,
    billed       NUMERIC(10, 2) NOT NULL,
    paid         NUMERIC(10, 2) NOT NULL DEFAULT 0,
    status       TEXT NOT NULL CHECK (status IN ('Paid', 'Denied', 'Pending', 'Processing'))
);
```

Answers that need a running database are shown but not executed in the instructor build; offline answers run for real.

Put `amerimed.py` in the same folder as your answer file and start with `from amerimed import *` whenever a question uses PATIENTS, ENCOUNTERS, CLAIMS or the other practice data.

Install first: `pip install psycopg2-binary`

## Beginner

### PG-B01 · Connecting

Connect to PostgreSQL with `psycopg2.connect(...)` using values from environment variables (never hard-code the password), print the server version
(`conn.server_version`) and close the connection.

### PG-B02 · Connection errors

Try to connect to a port where nothing is listening (`127.0.0.1:1`) with `connect_timeout=2` and catch `psycopg2.OperationalError`.

### PG-B03 · Cursor and SELECT

Open a cursor with `with conn.cursor() as cur:`, run `SELECT patient_id, name FROM patients ORDER BY patient_id` and print every row.

### PG-B04 · Create tables

Create the three tables from the setup DDL with one `cur.execute(DDL)` call and commit.

### PG-B05 · Loading the practice data

Insert PATIENTS, ENCOUNTERS and CLAIMS from `amerimed.py` using `executemany` with named parameters (`%(patient_id)s`). Commit once at the end.

### PG-B06 · Parameters

Query the patients of one state using a parameter (`WHERE state = %s`, passing `("TX",)`). Explain in a comment why you must never build SQL with
f-strings.

### PG-B07 · fetchone and fetchmany

Run a query on encounters and read results with `fetchone()` (first row) and `fetchmany(3)`.

### PG-B08 · INSERT one row

Insert a new patient (109, "Liam Patel", "1990-06-01", ...) with a parameterised INSERT and commit; print `cur.rowcount`.

### PG-B09 · UPDATE and DELETE

Update patient 104's email, then delete patient 109; print the rowcount of each statement.

### PG-B10 · Column names

Print the column names of a query result from `cur.description` and build a list of dicts from the rows.

### PG-B11 · Type conversion

Show which Python types psycopg2 returns for DATE, NUMERIC and NULL columns (print `type(value).__name__` for dob, charge and a NULL email).

### PG-B12 · Aggregates

Run `SELECT type, COUNT(*), SUM(charge) FROM encounters GROUP BY type` and print the results.

### PG-B13 · Quoting values (offline)

See how psycopg2 turns Python values into SQL literals with `psycopg2.extensions.adapt(...).getquoted()` for a string with a quote, a number, None
and a date. (This is what parameters do for you safely.)

### PG-B14 · Closing resources

Show the safe pattern: `try/finally` (or `with`) so the connection is closed even when a query fails. Use `contextlib.closing`.

### PG-B15 · Error classes (offline)

Print the psycopg2 exception hierarchy for `IntegrityError` and look up the class for SQLSTATE `23505` (unique violation) with
`psycopg2.errors.lookup`.

## Intermediate

### PG-I01 · Transactions

Transfer a payment between two claims atomically: subtract from one, add to another, and roll back if either update affects 0 rows. Show the rollback
path.

### PG-I02 · Handling IntegrityError

Insert a duplicate patient id and catch `psycopg2.errors.UniqueViolation`; roll back so the connection is usable again, then run another query.

### PG-I03 · Dict cursors

Use `psycopg2.extras.RealDictCursor` to get rows as dicts, and `NamedTupleCursor` for attribute access.

### PG-I04 · execute_values

Bulk insert 10,000 generated vitals rows with `psycopg2.extras.execute_values` (much faster than executemany). Create a `vitals_bulk` table first.

### PG-I05 · JOIN queries

List each encounter with the patient name, provider id and claim status (LEFT JOIN so encounters without claims show NULL).

### PG-I06 · RETURNING

Insert a new encounter and use `RETURNING encounter_id, charge` to get the inserted values back in the same statement.

### PG-I07 · Safe dynamic SQL

Build a query whose table and column names come from variables using `psycopg2.sql.SQL`, `sql.Identifier` and `sql.Placeholder` (never string
formatting), e.g. sort by a user-chosen column from an allowed list.

### PG-I08 · SQL injection demo (offline)

Show what an attacker's input `"TX' OR '1'='1"` does to an f-string query vs how psycopg2 quotes the same value as a parameter (use `adapt` to show
the literal).

### PG-I09 · Pandas integration

Load a query result into a pandas DataFrame (`pd.read_sql_query` with a SQLAlchemy engine is preferred; with a raw connection, build the frame from
`cursor.fetchall()` and `description`).

### PG-I10 · COPY for fast export/import

Export the claims table to CSV with `cur.copy_expert("COPY claims TO STDOUT WITH CSV HEADER", file)` and import a CSV into a staging table with
`COPY ... FROM STDIN`.

### PG-I11 · Upserts

Upsert patient contact updates with `INSERT ... ON CONFLICT (patient_id) DO UPDATE SET phone = EXCLUDED.phone, email = EXCLUDED.email`.

### PG-I12 · Autocommit and isolation

Set `conn.autocommit = True` for DDL that can't run in a transaction (e.g. `CREATE DATABASE`), and set the isolation level to SERIALIZABLE for a
reporting transaction.

### PG-I13 · Query helper

Write `query(sql, params=None)` and `execute(sql, params=None)` helpers that open a connection, use a RealDictCursor, commit/rollback properly and always
close. Use them for two operations.

### PG-I14 · Dates and time zones

Query encounters between two Python `date` objects (parameters), and insert a `timestamptz` check-in time using a timezone-aware datetime; read it back
in UTC.

### PG-I15 · Connection string (offline)

Build a libpq connection string (DSN) from a dict with `psycopg2.extensions.make_dsn` and parse it back with `parse_dsn`; show the password can be
masked for logging.

## Advanced

### PG-A01 · Connection pooling

Use `psycopg2.pool.ThreadedConnectionPool(minconn=1, maxconn=5, ...)` in a small context manager `pooled()` that gets and returns connections, and run
queries from 4 threads.

### PG-A02 · Server-side cursors

Stream a large result (e.g. 1 million generated rows with `generate_series`) using a named (server-side) cursor with `itersize`, so memory stays flat.

### PG-A03 · Retry on serialization failures

Wrap a SERIALIZABLE transaction in a retry loop that retries on `psycopg2.errors.SerializationFailure` / `DeadlockDetected` up to 3 times with backoff.

### PG-A04 · Row locking

Implement "claim the next pending claim" for multiple workers safely with `SELECT ... FOR UPDATE SKIP LOCKED LIMIT 1`, update it to `Processing`, and
commit.

### PG-A05 · LISTEN/NOTIFY

Use PostgreSQL LISTEN/NOTIFY: one connection listens on channel `claims`, another sends `NOTIFY claims, 'C-5005 paid'`; poll with `select.select` and
read `conn.notifies`.

### PG-A06 · JSON columns

Store FHIR-like patient documents in a `jsonb` column using `psycopg2.extras.Json`, query a nested field with `->>`, and register automatic dict
conversion.

### PG-A07 · Migrations

Write a tiny migration runner: a `schema_migrations` table records applied versions; apply numbered SQL migrations (dict of version -> SQL) in order, each
in its own transaction, skipping already-applied ones.

### PG-A08 · Repository class

Write a `ClaimsRepository` with methods `get(claim_id)`, `by_status(status)`, `mark_paid(claim_id, amount)` (in a transaction, validating amount <=
billed with a `CHECK`-like guard in SQL) using an injected connection, returning dataclasses.

### PG-A09 · Testing database code without a server

Unit-test a function that uses a psycopg2 connection by passing a `unittest.mock.MagicMock` connection whose cursor returns canned rows; assert on the SQL
and parameters that were executed.

### PG-A10 · Performance comparison

Compare inserting 20,000 rows with `executemany`, `execute_values` and `COPY FROM STDIN` (StringIO). Time each in a temp table and print the ranking.

### PG-A11 · Statement timeouts

Protect the database from runaway reports: set `statement_timeout` for a session (or with `options='-c statement_timeout=2000'` at connect) and catch
`psycopg2.errors.QueryCanceled` for `SELECT pg_sleep(5)`.

### PG-A12 · Auditing changes

Record every claim status change in an `claims_audit` table from Python: in one transaction, read the old status `FOR UPDATE`, update it, and insert the
audit row (old, new, user, timestamp).

### PG-A13 · Comparing with sqlite3 (offline)

Run the same parameterised logic against SQLite (stdlib) to prototype: create the claims table, insert CLAIMS with `?` placeholders, and query denied
totals. Note the paramstyle difference (`?` vs psycopg2's `%s`) printed from each module's `paramstyle`.

### PG-A14 · Loading a CSV safely

Load an external claims CSV into PostgreSQL through a staging table: COPY into a TEMP table, validate (unknown payers, paid > billed, duplicate ids) with
SQL, insert only valid rows into `claims` with `INSERT ... SELECT ... ON CONFLICT DO NOTHING`, and report rejected rows — all in one transaction.

### PG-A15 · Async alternative

Show how the same query looks with the async driver `asyncpg` (or psycopg 3's async API): connect, `fetch` with `$1` placeholders, and close — and explain
when async drivers help.
