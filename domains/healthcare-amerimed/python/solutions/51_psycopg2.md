# 51 · PostgreSQL with psycopg2 — instructor solutions

[Instructor index](README.md) · [Student questions](../questions/51_psycopg2.md) · Source: [51_psycopg2.py](51_psycopg2.py)

Reference answers only: any answer that produces the same result is acceptable. Output shown is from an actual run against `amerimed.py`.

## Helpers used in these answers

Some answers call these small helpers (sample files, setup). Define them first when running an answer on its own.

```python
DDL = """CREATE TABLE IF NOT EXISTS patients (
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
);"""


def connect():
    """Open a connection from PG* environment variables (helper used by the answers)."""
    import os
    import psycopg2
    return psycopg2.connect(host=os.environ.get("PGHOST", "localhost"), port=os.environ.get("PGPORT", "5432"),
                            dbname=os.environ.get("PGDATABASE", "amerimed"), user=os.environ.get("PGUSER", "postgres"),
                            password=os.environ["PGPASSWORD"], connect_timeout=5)
```

## Beginner

### PG-B01 · Connecting

Connect to PostgreSQL with `psycopg2.connect(...)` using values from environment variables (never hard-code the password), print the server version
(`conn.server_version`) and close the connection.

```python
import os
import psycopg2
conn = psycopg2.connect(host=os.environ.get("PGHOST", "localhost"), port=os.environ.get("PGPORT", "5432"),
                        dbname=os.environ.get("PGDATABASE", "amerimed"), user=os.environ.get("PGUSER", "postgres"),
                        password=os.environ["PGPASSWORD"], connect_timeout=5)
print(conn.server_version)
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### PG-B02 · Connection errors

Try to connect to a port where nothing is listening (`127.0.0.1:1`) with `connect_timeout=2` and catch `psycopg2.OperationalError`.

```python
import psycopg2
try:
    psycopg2.connect(host="127.0.0.1", port=1, dbname="amerimed", user="x", password="x", connect_timeout=2)
except psycopg2.OperationalError as e:
    print("OperationalError:", "connection" in str(e).lower() or "refused" in str(e).lower())
```

Output:

```text
OperationalError: True
```

### PG-B03 · Cursor and SELECT

Open a cursor with `with conn.cursor() as cur:`, run `SELECT patient_id, name FROM patients ORDER BY patient_id` and print every row.

```python
conn = connect()
with conn.cursor() as cur:
    cur.execute("SELECT patient_id, name FROM patients ORDER BY patient_id")
    for row in cur.fetchall():
        print(row)
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### PG-B04 · Create tables

Create the three tables from the setup DDL with one `cur.execute(DDL)` call and commit.

```python
conn = connect()
with conn, conn.cursor() as cur:  # `with conn` commits on success, rolls back on error
    cur.execute(DDL)
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### PG-B05 · Loading the practice data

Insert PATIENTS, ENCOUNTERS and CLAIMS from `amerimed.py` using `executemany` with named parameters (`%(patient_id)s`). Commit once at the end.

```python
from amerimed import CLAIMS, ENCOUNTERS, PATIENTS
conn = connect()
with conn, conn.cursor() as cur:
    cur.executemany("INSERT INTO patients VALUES (%(patient_id)s, %(name)s, %(dob)s, %(gender)s, %(state)s, %(region)s, "
                    "%(insurance)s, %(phone)s, %(email)s) ON CONFLICT DO NOTHING", PATIENTS)
    cur.executemany("INSERT INTO encounters VALUES (%(encounter_id)s, %(patient_id)s, %(provider_id)s, %(date)s, %(type)s, "
                    "%(status)s, %(charge)s) ON CONFLICT DO NOTHING", ENCOUNTERS)
    cur.executemany("INSERT INTO claims VALUES (%(claim_id)s, %(encounter_id)s, %(payer)s, %(billed)s, %(paid)s, %(status)s) "
                    "ON CONFLICT DO NOTHING", CLAIMS)
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### PG-B06 · Parameters

Query the patients of one state using a parameter (`WHERE state = %s`, passing `("TX",)`). Explain in a comment why you must never build SQL with
f-strings.

```python
conn = connect()
with conn.cursor() as cur:
    cur.execute("SELECT name FROM patients WHERE state = %s ORDER BY name", ("TX",))
    print([r[0] for r in cur.fetchall()])
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### PG-B07 · fetchone and fetchmany

Run a query on encounters and read results with `fetchone()` (first row) and `fetchmany(3)`.

```python
conn = connect()
with conn.cursor() as cur:
    cur.execute("SELECT encounter_id, date, type FROM encounters ORDER BY date")
    print(cur.fetchone())
    print(cur.fetchmany(3))
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### PG-B08 · INSERT one row

Insert a new patient (109, "Liam Patel", "1990-06-01", ...) with a parameterised INSERT and commit; print `cur.rowcount`.

```python
conn = connect()
with conn, conn.cursor() as cur:
    cur.execute("INSERT INTO patients (patient_id, name, dob, state, insurance) VALUES (%s, %s, %s, %s, %s)",
                (109, "Liam Patel", "1990-06-01", "TX", "Cigna"))
    print(cur.rowcount)
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### PG-B09 · UPDATE and DELETE

Update patient 104's email, then delete patient 109; print the rowcount of each statement.

```python
conn = connect()
with conn, conn.cursor() as cur:
    cur.execute("UPDATE patients SET email = %s WHERE patient_id = %s", ("rchen@example.com", 104))
    print("updated", cur.rowcount)
    cur.execute("DELETE FROM patients WHERE patient_id = %s", (109,))
    print("deleted", cur.rowcount)
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### PG-B10 · Column names

Print the column names of a query result from `cur.description` and build a list of dicts from the rows.

```python
conn = connect()
with conn.cursor() as cur:
    cur.execute("SELECT claim_id, payer, billed, status FROM claims ORDER BY claim_id LIMIT 3")
    cols = [d.name for d in cur.description]
    print(cols, [dict(zip(cols, row)) for row in cur.fetchall()])
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### PG-B11 · Type conversion

Show which Python types psycopg2 returns for DATE, NUMERIC and NULL columns (print `type(value).__name__` for dob, charge and a NULL email).

```python
conn = connect()
with conn.cursor() as cur:
    cur.execute("SELECT p.dob, e.charge, p.email FROM patients p JOIN encounters e USING (patient_id) WHERE p.patient_id = 104")
    print([type(v).__name__ for v in cur.fetchone()])  # date, Decimal, NoneType
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### PG-B12 · Aggregates

Run `SELECT type, COUNT(*), SUM(charge) FROM encounters GROUP BY type` and print the results.

```python
conn = connect()
with conn.cursor() as cur:
    cur.execute("SELECT type, COUNT(*), SUM(charge) FROM encounters GROUP BY type ORDER BY type")
    for row in cur:
        print(row)
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### PG-B13 · Quoting values (offline)

See how psycopg2 turns Python values into SQL literals with `psycopg2.extensions.adapt(...).getquoted()` for a string with a quote, a number, None
and a date. (This is what parameters do for you safely.)

```python
from datetime import date
from psycopg2.extensions import adapt
for value in ("O'Brien", 1250.5, None, date(1984, 3, 12), True):
    print(repr(value), "->", adapt(value).getquoted().decode())
```

Output:

```text
"O'Brien" -> 'O''Brien'
1250.5 -> 1250.5
None -> NULL
datetime.date(1984, 3, 12) -> '1984-03-12'::date
True -> true
```

### PG-B14 · Closing resources

Show the safe pattern: `try/finally` (or `with`) so the connection is closed even when a query fails. Use `contextlib.closing`.

```python
from contextlib import closing
with closing(connect()) as conn:
    with conn.cursor() as cur:
        cur.execute("SELECT COUNT(*) FROM patients")
        print(cur.fetchone()[0])
print("closed:", conn.closed == 1)
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### PG-B15 · Error classes (offline)

Print the psycopg2 exception hierarchy for `IntegrityError` and look up the class for SQLSTATE `23505` (unique violation) with
`psycopg2.errors.lookup`.

```python
import psycopg2
import psycopg2.errors
print([c.__name__ for c in psycopg2.IntegrityError.__mro__[:4]])
print(psycopg2.errors.lookup("23505").__name__, issubclass(psycopg2.errors.UniqueViolation, psycopg2.IntegrityError))
```

Output:

```text
['IntegrityError', 'DatabaseError', 'Error', 'Exception']
UniqueViolation True
```

## Intermediate

### PG-I01 · Transactions

Transfer a payment between two claims atomically: subtract from one, add to another, and roll back if either update affects 0 rows. Show the rollback
path.

```python
conn = connect()
try:
    with conn.cursor() as cur:
        cur.execute("UPDATE claims SET paid = paid - %s WHERE claim_id = %s", (50, "C-5002"))
        if cur.rowcount != 1:
            raise LookupError("source claim missing")
        cur.execute("UPDATE claims SET paid = paid + %s WHERE claim_id = %s", (50, "C-9999"))
        if cur.rowcount != 1:
            raise LookupError("target claim missing")
    conn.commit()
except LookupError as e:
    conn.rollback()
    print("rolled back:", e)
finally:
    conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### PG-I02 · Handling IntegrityError

Insert a duplicate patient id and catch `psycopg2.errors.UniqueViolation`; roll back so the connection is usable again, then run another query.

```python
import psycopg2.errors
conn = connect()
with conn.cursor() as cur:
    try:
        cur.execute("INSERT INTO patients (patient_id, name, dob) VALUES (%s, %s, %s)", (101, "Dup", "2000-01-01"))
        conn.commit()
    except psycopg2.errors.UniqueViolation as e:
        conn.rollback()
        print("duplicate:", e.pgcode)
    cur.execute("SELECT COUNT(*) FROM patients")
    print(cur.fetchone()[0])
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### PG-I03 · Dict cursors

Use `psycopg2.extras.RealDictCursor` to get rows as dicts, and `NamedTupleCursor` for attribute access.

```python
import psycopg2.extras
conn = connect()
with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
    cur.execute("SELECT claim_id, payer, status FROM claims WHERE status = %s", ("Denied",))
    print(cur.fetchall())
with conn.cursor(cursor_factory=psycopg2.extras.NamedTupleCursor) as cur:
    cur.execute("SELECT name, insurance FROM patients WHERE patient_id = %s", (101,))
    row = cur.fetchone()
    print(row.name, row.insurance)
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### PG-I04 · execute_values

Bulk insert 10,000 generated vitals rows with `psycopg2.extras.execute_values` (much faster than executemany). Create a `vitals_bulk` table first.

```python
import random
import psycopg2.extras
random.seed(1)
rows = [(100 + i % 8, f"2024-03-{i % 28 + 1:02d}", random.randint(100, 170), random.randint(60, 100)) for i in range(10_000)]
conn = connect()
with conn, conn.cursor() as cur:
    cur.execute("CREATE TABLE IF NOT EXISTS vitals_bulk (patient_id INT, date DATE, systolic INT, diastolic INT)")
    psycopg2.extras.execute_values(cur, "INSERT INTO vitals_bulk VALUES %s", rows, page_size=1000)
    cur.execute("SELECT COUNT(*) FROM vitals_bulk")
    print(cur.fetchone()[0])
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### PG-I05 · JOIN queries

List each encounter with the patient name, provider id and claim status (LEFT JOIN so encounters without claims show NULL).

```python
conn = connect()
with conn.cursor() as cur:
    cur.execute("""
        SELECT e.encounter_id, p.name, e.provider_id, c.status
        FROM encounters e
        JOIN patients p ON p.patient_id = e.patient_id
        LEFT JOIN claims c ON c.encounter_id = e.encounter_id
        ORDER BY e.encounter_id""")
    for row in cur:
        print(row)
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### PG-I06 · RETURNING

Insert a new encounter and use `RETURNING encounter_id, charge` to get the inserted values back in the same statement.

```python
conn = connect()
with conn, conn.cursor() as cur:
    cur.execute("INSERT INTO encounters VALUES (%s, %s, %s, %s, %s, %s, %s) RETURNING encounter_id, charge",
                (1011, 105, 2, "2024-04-02", "Outpatient", "Open", 140.00))
    print(cur.fetchone())
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### PG-I07 · Safe dynamic SQL

Build a query whose table and column names come from variables using `psycopg2.sql.SQL`, `sql.Identifier` and `sql.Placeholder` (never string
formatting), e.g. sort by a user-chosen column from an allowed list.

```python
from psycopg2 import sql
allowed = {"billed", "paid", "claim_id"}
sort_col = "billed"
if sort_col not in allowed:
    raise ValueError("bad sort column")
query = sql.SQL("SELECT {cols} FROM {table} WHERE status = {status} ORDER BY {sort} DESC").format(
    cols=sql.SQL(", ").join(map(sql.Identifier, ["claim_id", "payer", sort_col])),
    table=sql.Identifier("claims"), status=sql.Placeholder(), sort=sql.Identifier(sort_col))
conn = connect()
with conn.cursor() as cur:
    print(query.as_string(conn))
    cur.execute(query, ("Paid",))
    print(cur.fetchall())
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### PG-I08 · SQL injection demo (offline)

Show what an attacker's input `"TX' OR '1'='1"` does to an f-string query vs how psycopg2 quotes the same value as a parameter (use `adapt` to show
the literal).

```python
from psycopg2.extensions import adapt
evil = "TX' OR '1'='1"
print("f-string:", f"SELECT * FROM patients WHERE state = '{evil}'")
print("parameter:", "SELECT * FROM patients WHERE state = " + adapt(evil).getquoted().decode())
```

Output:

```text
f-string: SELECT * FROM patients WHERE state = 'TX' OR '1'='1'
parameter: SELECT * FROM patients WHERE state = 'TX'' OR ''1''=''1'
```

### PG-I09 · Pandas integration

Load a query result into a pandas DataFrame (`pd.read_sql_query` with a SQLAlchemy engine is preferred; with a raw connection, build the frame from
`cursor.fetchall()` and `description`).

```python
import pandas as pd
conn = connect()
with conn.cursor() as cur:
    cur.execute("SELECT payer, status, billed, paid FROM claims")
    df = pd.DataFrame(cur.fetchall(), columns=[d.name for d in cur.description])
conn.close()
print(df.groupby("payer")[["billed", "paid"]].sum())
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### PG-I10 · COPY for fast export/import

Export the claims table to CSV with `cur.copy_expert("COPY claims TO STDOUT WITH CSV HEADER", file)` and import a CSV into a staging table with
`COPY ... FROM STDIN`.

```python
import io
conn = connect()
with conn, conn.cursor() as cur:
    buf = io.StringIO()
    cur.copy_expert("COPY claims TO STDOUT WITH CSV HEADER", buf)
    print(buf.getvalue().splitlines()[:2])
    cur.execute("CREATE TEMP TABLE claims_stage (LIKE claims)")
    buf.seek(0)
    cur.copy_expert("COPY claims_stage FROM STDIN WITH CSV HEADER", buf)
    cur.execute("SELECT COUNT(*) FROM claims_stage")
    print(cur.fetchone()[0])
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### PG-I11 · Upserts

Upsert patient contact updates with `INSERT ... ON CONFLICT (patient_id) DO UPDATE SET phone = EXCLUDED.phone, email = EXCLUDED.email`.

```python
updates = [(104, "Robert Chen", "1975-01-30", "415-555-0104", "rchen@example.com"),
           (110, "Zoe Hart", "1999-02-14", "512-555-0110", "zoe@example.com")]
conn = connect()
with conn, conn.cursor() as cur:
    cur.executemany("""
        INSERT INTO patients (patient_id, name, dob, phone, email) VALUES (%s, %s, %s, %s, %s)
        ON CONFLICT (patient_id) DO UPDATE SET phone = EXCLUDED.phone, email = EXCLUDED.email""", updates)
    cur.execute("SELECT patient_id, email FROM patients WHERE patient_id IN (104, 110) ORDER BY 1")
    print(cur.fetchall())
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### PG-I12 · Autocommit and isolation

Set `conn.autocommit = True` for DDL that can't run in a transaction (e.g. `CREATE DATABASE`), and set the isolation level to SERIALIZABLE for a
reporting transaction.

```python
import psycopg2.extensions as ext
conn = connect()
conn.autocommit = True
with conn.cursor() as cur:
    cur.execute("SELECT 1")  # e.g. CREATE DATABASE amerimed_test would go here
conn.autocommit = False
conn.set_isolation_level(ext.ISOLATION_LEVEL_SERIALIZABLE)
with conn.cursor() as cur:
    cur.execute("SHOW transaction_isolation")
    print(cur.fetchone()[0])
conn.rollback()
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### PG-I13 · Query helper

Write `query(sql, params=None)` and `execute(sql, params=None)` helpers that open a connection, use a RealDictCursor, commit/rollback properly and always
close. Use them for two operations.

```python
import psycopg2.extras

def query(sql, params=None):
    conn = connect()
    try:
        with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
            cur.execute(sql, params)
            return cur.fetchall()
    finally:
        conn.close()

def execute(sql, params=None):
    conn = connect()
    try:
        with conn, conn.cursor() as cur:
            cur.execute(sql, params)
            return cur.rowcount
    finally:
        conn.close()

print(query("SELECT claim_id FROM claims WHERE payer = %(payer)s", {"payer": "Aetna"}))
print(execute("UPDATE claims SET status = 'Pending' WHERE claim_id = %s AND status = 'Denied'", ("C-5008",)))
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### PG-I14 · Dates and time zones

Query encounters between two Python `date` objects (parameters), and insert a `timestamptz` check-in time using a timezone-aware datetime; read it back
in UTC.

```python
from datetime import date, datetime, timezone
conn = connect()
with conn, conn.cursor() as cur:
    cur.execute("SELECT encounter_id FROM encounters WHERE date BETWEEN %s AND %s ORDER BY 1", (date(2024, 2, 1), date(2024, 2, 29)))
    print([r[0] for r in cur.fetchall()])
    cur.execute("CREATE TEMP TABLE checkins (pid INT, at TIMESTAMPTZ)")
    cur.execute("INSERT INTO checkins VALUES (%s, %s)", (101, datetime(2024, 3, 1, 14, 30, tzinfo=timezone.utc)))
    cur.execute("SET TIME ZONE 'UTC'; SELECT at FROM checkins")
    print(cur.fetchone()[0])
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### PG-I15 · Connection string (offline)

Build a libpq connection string (DSN) from a dict with `psycopg2.extensions.make_dsn` and parse it back with `parse_dsn`; show the password can be
masked for logging.

```python
from psycopg2.extensions import make_dsn, parse_dsn
dsn = make_dsn(host="localhost", port=5432, dbname="amerimed", user="app_user", password="s3cr3t", connect_timeout=5)
parsed = parse_dsn(dsn)
print(sorted(parsed), {k: ("***" if k == "password" else v) for k, v in parsed.items()})
```

Output:

```text
['connect_timeout', 'dbname', 'host', 'password', 'port', 'user'] {'user': 'app_user', 'password': '***', 'connect_timeout': '5', 'dbname': 'amerimed', 'host': 'localhost', 'port': '5432'}
```

## Advanced

### PG-A01 · Connection pooling

Use `psycopg2.pool.ThreadedConnectionPool(minconn=1, maxconn=5, ...)` in a small context manager `pooled()` that gets and returns connections, and run
queries from 4 threads.

```python
import os
import threading
from contextlib import contextmanager
from psycopg2.pool import ThreadedConnectionPool
pool = ThreadedConnectionPool(1, 5, host=os.environ.get("PGHOST", "localhost"), dbname=os.environ.get("PGDATABASE", "amerimed"),
                              user=os.environ.get("PGUSER", "postgres"), password=os.environ["PGPASSWORD"])

@contextmanager
def pooled():
    conn = pool.getconn()
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        pool.putconn(conn)

results = []

def worker(pid):
    with pooled() as conn, conn.cursor() as cur:
        cur.execute("SELECT name FROM patients WHERE patient_id = %s", (pid,))
        results.append(cur.fetchone()[0])

threads = [threading.Thread(target=worker, args=(p,)) for p in (101, 102, 103, 104)]
for t in threads:
    t.start()
for t in threads:
    t.join()
pool.closeall()
print(sorted(results))
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### PG-A02 · Server-side cursors

Stream a large result (e.g. 1 million generated rows with `generate_series`) using a named (server-side) cursor with `itersize`, so memory stays flat.

```python
conn = connect()
with conn.cursor(name="big_stream") as cur:
    cur.itersize = 10_000
    cur.execute("SELECT g, g % 7 FROM generate_series(1, 1000000) AS g")
    total = sum(row[1] for row in cur)
conn.close()
print(total)
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### PG-A03 · Retry on serialization failures

Wrap a SERIALIZABLE transaction in a retry loop that retries on `psycopg2.errors.SerializationFailure` / `DeadlockDetected` up to 3 times with backoff.

```python
import time
import psycopg2.errors
import psycopg2.extensions as ext

def run_transaction(fn, attempts=3):
    for i in range(1, attempts + 1):
        conn = connect()
        conn.set_isolation_level(ext.ISOLATION_LEVEL_SERIALIZABLE)
        try:
            with conn.cursor() as cur:
                result = fn(cur)
            conn.commit()
            return result
        except (psycopg2.errors.SerializationFailure, psycopg2.errors.DeadlockDetected):
            conn.rollback()
            time.sleep(0.05 * 2 ** i)
        finally:
            conn.close()
    raise RuntimeError("transaction failed after retries")

def admit(cur):
    cur.execute("UPDATE encounters SET status = 'Closed' WHERE encounter_id = %s RETURNING encounter_id", (1008,))
    return cur.fetchone()

print(run_transaction(admit))
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### PG-A04 · Row locking

Implement "claim the next pending claim" for multiple workers safely with `SELECT ... FOR UPDATE SKIP LOCKED LIMIT 1`, update it to `Processing`, and
commit.

```python
conn = connect()
with conn, conn.cursor() as cur:
    cur.execute("""
        SELECT claim_id FROM claims WHERE status = 'Pending'
        ORDER BY claim_id FOR UPDATE SKIP LOCKED LIMIT 1""")
    row = cur.fetchone()
    if row:
        cur.execute("UPDATE claims SET status = 'Processing' WHERE claim_id = %s", row)
    print("claimed:", row)
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### PG-A05 · LISTEN/NOTIFY

Use PostgreSQL LISTEN/NOTIFY: one connection listens on channel `claims`, another sends `NOTIFY claims, 'C-5005 paid'`; poll with `select.select` and
read `conn.notifies`.

```python
import select
listener, sender = connect(), connect()
listener.autocommit = sender.autocommit = True
with listener.cursor() as cur:
    cur.execute("LISTEN claims")
with sender.cursor() as cur:
    cur.execute("NOTIFY claims, 'C-5005 paid'")
if select.select([listener], [], [], 5) != ([], [], []):
    listener.poll()
    while listener.notifies:
        n = listener.notifies.pop(0)
        print(n.channel, n.payload)
listener.close()
sender.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### PG-A06 · JSON columns

Store FHIR-like patient documents in a `jsonb` column using `psycopg2.extras.Json`, query a nested field with `->>`, and register automatic dict
conversion.

```python
from psycopg2.extras import Json
conn = connect()
with conn, conn.cursor() as cur:
    cur.execute("CREATE TEMP TABLE fhir (id INT, doc JSONB)")
    cur.execute("INSERT INTO fhir VALUES (%s, %s)", (101, Json({"resourceType": "Patient", "name": [{"family": "Lopez"}],
                                                                 "telecom": [{"system": "phone", "value": "512-555-0101"}]})))
    cur.execute("SELECT doc->'name'->0->>'family', doc FROM fhir WHERE doc->>'resourceType' = %s", ("Patient",))
    family, doc = cur.fetchone()
    print(family, type(doc).__name__)
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### PG-A07 · Migrations

Write a tiny migration runner: a `schema_migrations` table records applied versions; apply numbered SQL migrations (dict of version -> SQL) in order, each
in its own transaction, skipping already-applied ones.

```python
migrations = {
    1: "ALTER TABLE patients ADD COLUMN IF NOT EXISTS preferred_language TEXT DEFAULT 'en'",
    2: "CREATE INDEX IF NOT EXISTS ix_encounters_patient ON encounters(patient_id)",
    3: "ALTER TABLE claims ADD COLUMN IF NOT EXISTS denial_reason TEXT",
}
conn = connect()
with conn, conn.cursor() as cur:
    cur.execute("CREATE TABLE IF NOT EXISTS schema_migrations (version INT PRIMARY KEY, applied_at TIMESTAMPTZ DEFAULT now())")
    cur.execute("SELECT version FROM schema_migrations")
    done = {r[0] for r in cur.fetchall()}
for version in sorted(migrations):
    if version in done:
        continue
    with conn, conn.cursor() as cur:
        cur.execute(migrations[version])
        cur.execute("INSERT INTO schema_migrations (version) VALUES (%s)", (version,))
    print("applied", version)
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### PG-A08 · Repository class

Write a `ClaimsRepository` with methods `get(claim_id)`, `by_status(status)`, `mark_paid(claim_id, amount)` (in a transaction, validating amount <=
billed with a `CHECK`-like guard in SQL) using an injected connection, returning dataclasses.

```python
from dataclasses import dataclass
from decimal import Decimal

@dataclass
class Claim:
    claim_id: str
    payer: str
    billed: Decimal
    paid: Decimal
    status: str

class ClaimsRepository:
    COLS = "claim_id, payer, billed, paid, status"

    def __init__(self, conn):
        self.conn = conn

    def get(self, claim_id):
        with self.conn.cursor() as cur:
            cur.execute(f"SELECT {self.COLS} FROM claims WHERE claim_id = %s", (claim_id,))
            row = cur.fetchone()
            return Claim(*row) if row else None

    def by_status(self, status):
        with self.conn.cursor() as cur:
            cur.execute(f"SELECT {self.COLS} FROM claims WHERE status = %s ORDER BY claim_id", (status,))
            return [Claim(*r) for r in cur.fetchall()]

    def mark_paid(self, claim_id, amount):
        with self.conn, self.conn.cursor() as cur:
            cur.execute("UPDATE claims SET paid = %s, status = 'Paid' WHERE claim_id = %s AND %s <= billed",
                        (amount, claim_id, amount))
            if cur.rowcount != 1:
                raise ValueError("claim not found or amount exceeds billed")

conn = connect()
repo = ClaimsRepository(conn)
print(repo.get("C-5001"), len(repo.by_status("Denied")))
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### PG-A09 · Testing database code without a server

Unit-test a function that uses a psycopg2 connection by passing a `unittest.mock.MagicMock` connection whose cursor returns canned rows; assert on the SQL
and parameters that were executed.

```python
from unittest.mock import MagicMock

def denied_total(conn, payer):
    with conn.cursor() as cur:
        cur.execute("SELECT COALESCE(SUM(billed), 0) FROM claims WHERE status = 'Denied' AND payer = %s", (payer,))
        return cur.fetchone()[0]

conn = MagicMock()
cur = conn.cursor.return_value.__enter__.return_value
cur.fetchone.return_value = (1250.5,)
print(denied_total(conn, "Cigna"))
sql, params = cur.execute.call_args.args
print("payer = %s" in sql, params)
```

Output:

```text
1250.5
True ('Cigna',)
```

### PG-A10 · Performance comparison

Compare inserting 20,000 rows with `executemany`, `execute_values` and `COPY FROM STDIN` (StringIO). Time each in a temp table and print the ranking.

```python
import io
import time
import psycopg2.extras
rows = [(i, f"name {i}", i % 100) for i in range(20_000)]
conn = connect()
timings = {}
with conn, conn.cursor() as cur:
    cur.execute("CREATE TEMP TABLE perf (id INT, name TEXT, score INT)")
    t = time.perf_counter()
    cur.executemany("INSERT INTO perf VALUES (%s, %s, %s)", rows)
    timings["executemany"] = time.perf_counter() - t
    cur.execute("TRUNCATE perf")
    t = time.perf_counter()
    psycopg2.extras.execute_values(cur, "INSERT INTO perf VALUES %s", rows, page_size=5000)
    timings["execute_values"] = time.perf_counter() - t
    cur.execute("TRUNCATE perf")
    buf = io.StringIO("".join(f"{a}\t{b}\t{c}\n" for a, b, c in rows))
    t = time.perf_counter()
    cur.copy_from(buf, "perf", columns=("id", "name", "score"))
    timings["copy"] = time.perf_counter() - t
conn.close()
print(sorted(timings, key=timings.get))
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### PG-A11 · Statement timeouts

Protect the database from runaway reports: set `statement_timeout` for a session (or with `options='-c statement_timeout=2000'` at connect) and catch
`psycopg2.errors.QueryCanceled` for `SELECT pg_sleep(5)`.

```python
import psycopg2.errors
conn = connect()
with conn.cursor() as cur:
    cur.execute("SET statement_timeout = '1s'")
    try:
        cur.execute("SELECT pg_sleep(5)")
    except psycopg2.errors.QueryCanceled:
        conn.rollback()
        print("query cancelled by statement_timeout")
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### PG-A12 · Auditing changes

Record every claim status change in an `claims_audit` table from Python: in one transaction, read the old status `FOR UPDATE`, update it, and insert the
audit row (old, new, user, timestamp).

```python
conn = connect()
with conn, conn.cursor() as cur:
    cur.execute("""CREATE TABLE IF NOT EXISTS claims_audit (claim_id TEXT, old_status TEXT, new_status TEXT,
                   changed_by TEXT, changed_at TIMESTAMPTZ DEFAULT now())""")
    cur.execute("SELECT status FROM claims WHERE claim_id = %s FOR UPDATE", ("C-5005",))
    old = cur.fetchone()[0]
    cur.execute("UPDATE claims SET status = %s WHERE claim_id = %s", ("Paid", "C-5005"))
    cur.execute("INSERT INTO claims_audit (claim_id, old_status, new_status, changed_by) VALUES (%s, %s, %s, %s)",
                ("C-5005", old, "Paid", "billing_job"))
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### PG-A13 · Comparing with sqlite3 (offline)

Run the same parameterised logic against SQLite (stdlib) to prototype: create the claims table, insert CLAIMS with `?` placeholders, and query denied
totals. Note the paramstyle difference (`?` vs psycopg2's `%s`) printed from each module's `paramstyle`.

```python
import sqlite3
import psycopg2
from amerimed import CLAIMS
con = sqlite3.connect(":memory:")
con.execute("CREATE TABLE claims (claim_id TEXT PRIMARY KEY, encounter_id INT, payer TEXT, billed REAL, paid REAL, status TEXT)")
con.executemany("INSERT INTO claims VALUES (:claim_id, :encounter_id, :payer, :billed, :paid, :status)", CLAIMS)
print(con.execute("SELECT payer, SUM(billed) FROM claims WHERE status = ? GROUP BY payer", ("Denied",)).fetchall())
print("sqlite3:", sqlite3.paramstyle, "| psycopg2:", psycopg2.paramstyle)
```

Output:

```text
[('Aetna', 980.0), ('Cigna', 1250.5)]
sqlite3: qmark | psycopg2: pyformat
```

### PG-A14 · Loading a CSV safely

Load an external claims CSV into PostgreSQL through a staging table: COPY into a TEMP table, validate (unknown payers, paid > billed, duplicate ids) with
SQL, insert only valid rows into `claims` with `INSERT ... SELECT ... ON CONFLICT DO NOTHING`, and report rejected rows — all in one transaction.

```python
import io
csv_text = ("claim_id,encounter_id,payer,billed,paid,status\nC-6001,1008,Cigna,210.00,0,Pending\n"
            "C-6002,1008,Acme,100.00,0,Pending\nC-6003,1006,Aetna,150.00,200.00,Paid\n")
conn = connect()
with conn, conn.cursor() as cur:
    cur.execute("CREATE TEMP TABLE claims_stage (LIKE claims INCLUDING DEFAULTS) ON COMMIT DROP")
    cur.copy_expert("COPY claims_stage FROM STDIN WITH CSV HEADER", io.StringIO(csv_text))
    cur.execute("""SELECT claim_id, CASE WHEN payer NOT IN ('Medicare','Medicaid','Aetna','Cigna') THEN 'unknown payer'
                                          WHEN paid > billed THEN 'paid exceeds billed' END AS problem
                   FROM claims_stage
                   WHERE payer NOT IN ('Medicare','Medicaid','Aetna','Cigna') OR paid > billed""")
    rejected = cur.fetchall()
    cur.execute("""INSERT INTO claims SELECT * FROM claims_stage
                   WHERE payer IN ('Medicare','Medicaid','Aetna','Cigna') AND paid <= billed
                   ON CONFLICT (claim_id) DO NOTHING""")
    print("loaded", cur.rowcount, "rejected", rejected)
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### PG-A15 · Async alternative

Show how the same query looks with the async driver `asyncpg` (or psycopg 3's async API): connect, `fetch` with `$1` placeholders, and close — and explain
when async drivers help.

```python
import asyncio
import os
import asyncpg

async def main():
    conn = await asyncpg.connect(host=os.environ.get("PGHOST", "localhost"), database=os.environ.get("PGDATABASE", "amerimed"),
                                 user=os.environ.get("PGUSER", "postgres"), password=os.environ["PGPASSWORD"])
    rows = await conn.fetch("SELECT name FROM patients WHERE state = $1 ORDER BY name", "TX")
    await conn.close()
    return [r["name"] for r in rows]

print(asyncio.run(main()))  # async drivers help when one process serves many concurrent requests (web APIs)
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*
