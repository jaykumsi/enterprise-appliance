# 55 · Oracle Database (cx_Oracle / python-oracledb) — instructor solutions

[Instructor index](README.md) · [Student questions](../questions/55_oracle.md) · Source: [55_oracle.py](55_oracle.py)

Reference answers only: any answer that produces the same result is acceptable. Output shown is from an actual run against `amerimed.py`.

## Helpers used in these answers

Some answers call these small helpers (sample files, setup). Define them first when running an answer on its own.

```python
DDL = [
    """CREATE TABLE patients (patient_id NUMBER(6) PRIMARY KEY, name VARCHAR2(100) NOT NULL, dob DATE NOT NULL, gender CHAR(1),
       state CHAR(2), region VARCHAR2(20), insurance VARCHAR2(30), phone VARCHAR2(20), email VARCHAR2(100))""",
    """CREATE TABLE encounters (encounter_id NUMBER(8) PRIMARY KEY, patient_id NUMBER(6) NOT NULL REFERENCES patients,
       provider_id NUMBER(4) NOT NULL, enc_date DATE NOT NULL, enc_type VARCHAR2(20) NOT NULL, status VARCHAR2(10) NOT NULL,
       charge NUMBER(10, 2))""",
    """CREATE TABLE claims (claim_id VARCHAR2(10) PRIMARY KEY, encounter_id NUMBER(8) NOT NULL REFERENCES encounters,
       payer VARCHAR2(30) NOT NULL, billed NUMBER(10, 2) NOT NULL, paid NUMBER(10, 2) DEFAULT 0 NOT NULL,
       status VARCHAR2(12) NOT NULL)""",
]


def connect():
    """Open a python-oracledb connection from ORACLE_* environment variables (helper used by the answers)."""
    import os
    import oracledb
    return oracledb.connect(user=os.environ.get("ORACLE_USER", "amerimed"), password=os.environ["ORACLE_PASSWORD"],
                            dsn=os.environ.get("ORACLE_DSN", "localhost:1521/FREEPDB1"))
```

## Beginner

### ORA-B01 · Connecting

Connect with `oracledb.connect(user=..., password=..., dsn="host:port/service")` from environment variables and print `conn.version`.

```python
import os
import oracledb
conn = oracledb.connect(user=os.environ.get("ORACLE_USER", "amerimed"), password=os.environ["ORACLE_PASSWORD"],
                        dsn=os.environ.get("ORACLE_DSN", "localhost:1521/FREEPDB1"))
print(conn.version)
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### ORA-B02 · Connection errors (offline)

Connect to `127.0.0.1:1/XEPDB1` and catch `oracledb.Error`; print the error's `full_code` (e.g. DPY-6005) from `e.args[0]`.

```python
import oracledb
try:
    oracledb.connect(user="x", password="x", dsn="127.0.0.1:1/XEPDB1", tcp_connect_timeout=2)
except oracledb.Error as e:
    print(type(e).__name__, e.args[0].full_code)
```

Output:

```text
OperationalError DPY-6005
```

### ORA-B03 · DSN building (offline)

Build a DSN with `oracledb.makedsn(host, port, service_name=...)` and an Easy Connect string; print both.

```python
import oracledb
print(oracledb.makedsn("db.amerimed.internal", 1521, service_name="AMRPDB"))
print("db.amerimed.internal:1521/AMRPDB")
```

Output:

```text
(DESCRIPTION=(ADDRESS=(PROTOCOL=TCP)(HOST=db.amerimed.internal)(PORT=1521))(CONNECT_DATA=(SERVICE_NAME=AMRPDB)))
db.amerimed.internal:1521/AMRPDB
```

### ORA-B04 · Create tables

Create the three tables (one `execute` per DDL statement — no trailing semicolons inside statements). DDL auto-commits in Oracle.

```python
conn = connect()
with conn.cursor() as cur:
    for stmt in DDL:
        cur.execute(stmt)
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### ORA-B05 · Loading the practice data

Insert PATIENTS, ENCOUNTERS and CLAIMS with `executemany` and named binds (`:patient_id`), converting ISO date strings to `datetime.date`; commit.

```python
from datetime import date
from amerimed import CLAIMS, ENCOUNTERS, PATIENTS
conn = connect()
with conn.cursor() as cur:
    cur.executemany("INSERT INTO patients VALUES (:patient_id, :name, :dob, :gender, :state, :region, :insurance, :phone, :email)",
                    [{**p, "dob": date.fromisoformat(p["dob"])} for p in PATIENTS])
    cur.executemany("INSERT INTO encounters VALUES (:encounter_id, :patient_id, :provider_id, :d, :t, :status, :charge)",
                    [{"encounter_id": e["encounter_id"], "patient_id": e["patient_id"], "provider_id": e["provider_id"],
                      "d": date.fromisoformat(e["date"]), "t": e["type"], "status": e["status"], "charge": e["charge"]}
                     for e in ENCOUNTERS])
    cur.executemany("INSERT INTO claims VALUES (:claim_id, :encounter_id, :payer, :billed, :paid, :status)", CLAIMS)
conn.commit()
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### ORA-B06 · SELECT with binds

Query patients by state with a positional bind `:1` and with a named bind `:state`; print names.

```python
conn = connect()
with conn.cursor() as cur:
    cur.execute("SELECT name FROM patients WHERE state = :1 ORDER BY name", ["TX"])
    print([r[0] for r in cur])
    cur.execute("SELECT name FROM patients WHERE state = :state ORDER BY name", state="NY")
    print([r[0] for r in cur])
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### ORA-B07 · FETCH FIRST

Get the 3 most expensive encounters with `ORDER BY charge DESC NULLS LAST FETCH FIRST 3 ROWS ONLY`.

```python
conn = connect()
with conn.cursor() as cur:
    cur.execute("SELECT encounter_id, charge FROM encounters ORDER BY charge DESC NULLS LAST FETCH FIRST 3 ROWS ONLY")
    print(cur.fetchall())
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### ORA-B08 · DML and commit

Update patient 104's email, insert a new patient and delete them; commit and print `cur.rowcount` after each statement.

```python
from datetime import date
conn = connect()
with conn.cursor() as cur:
    cur.execute("UPDATE patients SET email = :e WHERE patient_id = :p", e="rchen@example.com", p=104)
    print(cur.rowcount)
    cur.execute("INSERT INTO patients (patient_id, name, dob) VALUES (:1, :2, :3)", [160, "Mia Grant", date(1995, 2, 2)])
    print(cur.rowcount)
    cur.execute("DELETE FROM patients WHERE patient_id = :1", [160])
    print(cur.rowcount)
conn.commit()
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### ORA-B09 · Rows as dicts

Set `cur.rowfactory` to build dicts from `cur.description` column names, and print the Denied claims as dicts.

```python
conn = connect()
with conn.cursor() as cur:
    cur.execute("SELECT claim_id, payer, billed FROM claims WHERE status = :1", ["Denied"])
    cols = [d[0].lower() for d in cur.description]
    cur.rowfactory = lambda *row: dict(zip(cols, row))
    print(cur.fetchall())
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### ORA-B10 · Dates

Query encounters between two Python dates; Oracle DATE values come back as `datetime.datetime`. Print the type.

```python
from datetime import date
conn = connect()
with conn.cursor() as cur:
    cur.execute("SELECT encounter_id, enc_date FROM encounters WHERE enc_date BETWEEN :a AND :b ORDER BY enc_date",
                a=date(2024, 2, 1), b=date(2024, 2, 29))
    rows = cur.fetchall()
conn.close()
print(rows, type(rows[0][1]).__name__)
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### ORA-B11 · Aggregates

Total billed per payer using GROUP BY; print the rows.

```python
conn = connect()
with conn.cursor() as cur:
    for row in cur.execute("SELECT payer, COUNT(*), SUM(billed) FROM claims GROUP BY payer ORDER BY payer"):
        print(row)
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### ORA-B12 · DB-API facts (offline)

Print python-oracledb's `paramstyle`, `apilevel`, the major version, and whether `oracledb.IntegrityError` is a `DatabaseError`.

```python
import oracledb
print(oracledb.paramstyle, oracledb.apilevel, oracledb.__version__.split(".")[0].isdigit(),
      issubclass(oracledb.IntegrityError, oracledb.DatabaseError))
```

Output:

```text
named 2.0 True True
```

### ORA-B13 · Thin vs thick mode (offline)

Print whether python-oracledb is running in thin mode (`oracledb.is_thin_mode()`), and explain in a comment when you'd call `init_oracle_client()` for thick
mode.

```python
import oracledb
print("thin mode:", oracledb.is_thin_mode())
```

Output:

```text
thin mode: True
```

### ORA-B14 · Context managers

Use `with oracledb.connect(...) as conn, conn.cursor() as cur:` so both close automatically.

```python
with connect() as conn, conn.cursor() as cur:
    cur.execute("SELECT COUNT(*) FROM encounters WHERE status = :1", ["Open"])
    print(cur.fetchone()[0])
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### ORA-B15 · Mocked connection (offline)

Test `count_denied(conn)` with a `MagicMock` connection; assert the SQL used the bind `:1` and the parameter list.

```python
from unittest.mock import MagicMock

def count_denied(conn):
    with conn.cursor() as cur:
        cur.execute("SELECT COUNT(*) FROM claims WHERE status = :1", ["Denied"])
        return cur.fetchone()[0]

conn = MagicMock()
cur = conn.cursor.return_value.__enter__.return_value
cur.fetchone.return_value = (2,)
print(count_denied(conn), cur.execute.call_args.args)
```

Output:

```text
2 ('SELECT COUNT(*) FROM claims WHERE status = :1', ['Denied'])
```

## Intermediate

### ORA-I01 · RETURNING INTO

Insert a claim and get a computed value back with `RETURNING paid INTO :out`, using `cur.var(oracledb.NUMBER)` as the OUT bind.

```python
import oracledb
conn = connect()
with conn.cursor() as cur:
    out = cur.var(oracledb.NUMBER)
    cur.execute("INSERT INTO claims (claim_id, encounter_id, payer, billed, status) VALUES (:1, :2, :3, :4, :5) RETURNING paid INTO :6",
                ["C-6201", 1008, "Cigna", 210, "Pending", out])
    print(out.getvalue())
conn.commit()
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### ORA-I02 · Identity columns

Create an `appointments` table with `id NUMBER GENERATED ALWAYS AS IDENTITY` and get the new id with RETURNING INTO.

```python
import oracledb
conn = connect()
with conn.cursor() as cur:
    cur.execute("""BEGIN EXECUTE IMMEDIATE 'CREATE TABLE appointments (id NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                   patient_id NUMBER, slot TIMESTAMP)'; EXCEPTION WHEN OTHERS THEN IF SQLCODE != -955 THEN RAISE; END IF; END;""")
    new_id = cur.var(oracledb.NUMBER)
    cur.execute("INSERT INTO appointments (patient_id, slot) VALUES (:1, TIMESTAMP '2024-03-07 09:00:00') RETURNING id INTO :2", [101, new_id])
    print(int(new_id.getvalue()[0]))
conn.commit()
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### ORA-I03 · Batch errors

Insert several claims with `executemany(..., batcherrors=True)` where one row violates the primary key; print the failing row offsets and error messages,
and commit the good rows.

```python
rows = [("C-6301", 1008, "Cigna", 100, 0, "Pending"), ("C-5001", 1001, "Medicare", 1, 0, "Paid"), ("C-6302", 1006, "Aetna", 50, 0, "Pending")]
conn = connect()
with conn.cursor() as cur:
    cur.executemany("INSERT INTO claims VALUES (:1, :2, :3, :4, :5, :6)", rows, batcherrors=True)
    for err in cur.getbatcherrors():
        print("row", err.offset, err.message.split(":")[0])
conn.commit()
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### ORA-I04 · Calling PL/SQL

Create a PL/SQL function `denied_total(p_payer)` returning the denied billed amount, and call it with `cur.callfunc(name, oracledb.NUMBER, [payer])`.

```python
import oracledb
conn = connect()
with conn.cursor() as cur:
    cur.execute("""CREATE OR REPLACE FUNCTION denied_total(p_payer VARCHAR2) RETURN NUMBER IS v NUMBER;
                   BEGIN SELECT NVL(SUM(billed), 0) INTO v FROM claims WHERE payer = p_payer AND status = 'Denied'; RETURN v; END;""")
    print(cur.callfunc("denied_total", oracledb.NUMBER, ["Cigna"]))
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### ORA-I05 · Procedures with OUT parameters

Create a procedure `claim_summary(p_payer IN, p_count OUT, p_total OUT)` and call it with `callproc`, using `cur.var` for OUT parameters.

```python
import oracledb
conn = connect()
with conn.cursor() as cur:
    cur.execute("""CREATE OR REPLACE PROCEDURE claim_summary(p_payer IN VARCHAR2, p_count OUT NUMBER, p_total OUT NUMBER) IS
                   BEGIN SELECT COUNT(*), NVL(SUM(billed), 0) INTO p_count, p_total FROM claims WHERE payer = p_payer; END;""")
    count, total = cur.var(oracledb.NUMBER), cur.var(oracledb.NUMBER)
    cur.callproc("claim_summary", ["Aetna", count, total])
    print(count.getvalue(), total.getvalue())
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### ORA-I06 · Sequences

Create a sequence `claim_seq`, use `claim_seq.NEXTVAL` to build new claim ids like `C-7000`, and insert two claims.

```python
conn = connect()
with conn.cursor() as cur:
    cur.execute("""BEGIN EXECUTE IMMEDIATE 'CREATE SEQUENCE claim_seq START WITH 7000';
                   EXCEPTION WHEN OTHERS THEN IF SQLCODE != -955 THEN RAISE; END IF; END;""")
    for enc in (1008, 1010):
        cur.execute("SELECT 'C-' || claim_seq.NEXTVAL FROM dual")
        cid = cur.fetchone()[0]
        cur.execute("INSERT INTO claims (claim_id, encounter_id, payer, billed, status) VALUES (:1, :2, 'Cigna', 0, 'Pending')", [cid, enc])
        print(cid)
conn.commit()
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### ORA-I07 · MERGE upsert

Upsert patient contacts with Oracle's `MERGE INTO patients USING dual ON (...)`.

```python
from datetime import date
conn = connect()
with conn.cursor() as cur:
    cur.execute("""MERGE INTO patients p USING dual ON (p.patient_id = :pid)
                   WHEN MATCHED THEN UPDATE SET p.email = :email
                   WHEN NOT MATCHED THEN INSERT (patient_id, name, dob, email) VALUES (:pid, :name, :dob, :email)""",
                pid=104, name="Robert Chen", dob=date(1975, 1, 30), email="rchen@example.com")
conn.commit()
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### ORA-I08 · Arraysize and prefetch

Tune fetching for a large query by setting `cur.arraysize = 1000` and `cur.prefetchrows = 1000`; iterate and count rows.

```python
conn = connect()
with conn.cursor() as cur:
    cur.arraysize = 1000
    cur.prefetchrows = 1000
    cur.execute("SELECT level FROM dual CONNECT BY level <= 100000")
    print(sum(1 for _ in cur))
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### ORA-I09 · Errors

Catch a unique-constraint violation (`ORA-00001`) and print the Oracle error code from `e.args[0].code` and `.full_code`.

```python
import oracledb
conn = connect()
with conn.cursor() as cur:
    try:
        cur.execute("INSERT INTO claims VALUES (:1, :2, :3, :4, :5, :6)", ["C-5001", 1001, "Medicare", 1, 0, "Paid"])
    except oracledb.IntegrityError as e:
        err = e.args[0]
        print(err.code, err.full_code)
conn.rollback()
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### ORA-I10 · LOBs

Store a long clinical note in a CLOB column and read it back as a string (`fetch_lobs=False` or `lob.read()`).

```python
import oracledb
conn = connect()
with conn.cursor() as cur:
    cur.execute("""BEGIN EXECUTE IMMEDIATE 'CREATE TABLE notes (pid NUMBER, note CLOB)';
                   EXCEPTION WHEN OTHERS THEN IF SQLCODE != -955 THEN RAISE; END IF; END;""")
    cur.setinputsizes(None, oracledb.DB_TYPE_CLOB)
    cur.execute("INSERT INTO notes VALUES (:1, :2)", [101, "Patient stable. " * 5000])
    conn.commit()
    cur.execute("SELECT note FROM notes WHERE pid = :1", [101])
    lob = cur.fetchone()[0]
    print(len(lob.read()))
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### ORA-I11 · Pandas

Load claims into pandas with oracledb (build the DataFrame from fetchall + description, lower-casing Oracle's upper-case column names).

```python
import pandas as pd
conn = connect()
with conn.cursor() as cur:
    cur.execute("SELECT payer, status, billed, paid FROM claims")
    df = pd.DataFrame(cur.fetchall(), columns=[d[0].lower() for d in cur.description])
conn.close()
print(df.groupby("payer")[["billed", "paid"]].sum())
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### ORA-I12 · IN lists with binds

Bind a variable-length IN list by generating `:1, :2, :3` placeholders (or use a collection type for very large lists).

```python
ids = [101, 103, 105]
conn = connect()
with conn.cursor() as cur:
    cur.execute(f"SELECT name FROM patients WHERE patient_id IN ({', '.join(f':{i + 1}' for i in range(len(ids)))})", ids)
    print([r[0] for r in cur])
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### ORA-I13 · Bind variable reuse (offline)

Explain bind variables and the shared SQL cache: generate 3 queries with literal values vs 1 query with a bind and show how many distinct SQL texts the
database would have to parse in each case.

```python
literal = {f"SELECT name FROM patients WHERE patient_id = {pid}" for pid in (101, 102, 103)}
bound = {"SELECT name FROM patients WHERE patient_id = :pid" for _ in (101, 102, 103)}
print(len(literal), len(bound))  # binds let Oracle reuse one parsed statement (and prevent injection)
```

Output:

```text
3 1
```

### ORA-I14 · Transactions and savepoints

Use a SAVEPOINT inside a transaction: insert an encounter, set a savepoint, try a bad claim insert, roll back to the savepoint, insert a correct claim and
commit.

```python
import oracledb
from datetime import date
conn = connect()
with conn.cursor() as cur:
    cur.execute("INSERT INTO encounters VALUES (:1, :2, :3, :4, :5, :6, :7)", [1014, 105, 2, date(2024, 4, 5), "Outpatient", "Open", 130])
    cur.execute("SAVEPOINT before_claim")
    try:
        cur.execute("INSERT INTO claims VALUES (:1, :2, :3, :4, :5, :6)", ["C-5001", 1014, "Aetna", 130, 0, "Pending"])
    except oracledb.IntegrityError:
        cur.execute("ROLLBACK TO SAVEPOINT before_claim")
        cur.execute("INSERT INTO claims VALUES (:1, :2, :3, :4, :5, :6)", ["C-6401", 1014, "Aetna", 130, 0, "Pending"])
conn.commit()
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### ORA-I15 · Testing SQL with SQLite (offline)

Oracle uses `:name` binds, which SQLite also supports. Run a named-bind query written for Oracle against an in-memory SQLite table of CLAIMS to unit-test the
logic.

```python
import sqlite3
from amerimed import CLAIMS
sql = "SELECT claim_id FROM claims WHERE payer = :payer AND status = :status ORDER BY claim_id"
con = sqlite3.connect(":memory:")
con.execute("CREATE TABLE claims (claim_id TEXT, encounter_id INT, payer TEXT, billed REAL, paid REAL, status TEXT)")
con.executemany("INSERT INTO claims VALUES (:claim_id, :encounter_id, :payer, :billed, :paid, :status)", CLAIMS)
print([r[0] for r in con.execute(sql, {"payer": "Aetna", "status": "Paid"})])
```

Output:

```text
['C-5002', 'C-5006']
```

## Advanced

### ORA-A01 · Connection pools

Create a pool with `oracledb.create_pool(min=1, max=4, increment=1, ...)`, acquire connections in 4 threads to run queries, and close the pool.

```python
import os
import threading
import oracledb
pool = oracledb.create_pool(user=os.environ.get("ORACLE_USER", "amerimed"), password=os.environ["ORACLE_PASSWORD"],
                            dsn=os.environ.get("ORACLE_DSN", "localhost:1521/FREEPDB1"), min=1, max=4, increment=1)
names = []

def work(pid):
    with pool.acquire() as conn, conn.cursor() as cur:
        cur.execute("SELECT name FROM patients WHERE patient_id = :1", [pid])
        names.append(cur.fetchone()[0])

threads = [threading.Thread(target=work, args=(p,)) for p in (101, 102, 103, 104)]
for t in threads:
    t.start()
for t in threads:
    t.join()
print(sorted(names), pool.opened <= 4)
pool.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### ORA-A02 · Bulk DML with array binds

Update the status of 5,000 claims in one round trip by `executemany` with a list of (status, id) tuples, then check `cur.getarraydmlrowcounts()` with
`arraydmlrowcounts=True`.

```python
conn = connect()
with conn.cursor() as cur:
    params = [("Pending", f"C-{i}") for i in range(5000)]
    cur.executemany("UPDATE claims SET status = :1 WHERE claim_id = :2", params, arraydmlrowcounts=True)
    counts = cur.getarraydmlrowcounts()
    print(len(counts), sum(counts))
conn.rollback()
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### ORA-A03 · Ref cursors

Return a result set from PL/SQL through a REF CURSOR OUT parameter (`SYS_REFCURSOR`) and iterate it in Python.

```python
import oracledb
conn = connect()
with conn.cursor() as cur:
    cur.execute("""CREATE OR REPLACE PROCEDURE open_encounters(p_rc OUT SYS_REFCURSOR) IS
                   BEGIN OPEN p_rc FOR SELECT encounter_id, enc_type FROM encounters WHERE status = 'Open'; END;""")
    rc = cur.var(oracledb.CURSOR)
    cur.callproc("open_encounters", [rc])
    print(rc.getvalue().fetchall())
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### ORA-A04 · Implicit results

Use Oracle 12c+ implicit results: a PL/SQL block calls `DBMS_SQL.RETURN_RESULT` twice; read both result sets with `cur.getimplicitresults()`.

```python
conn = connect()
with conn.cursor() as cur:
    cur.execute("""DECLARE c1 SYS_REFCURSOR; c2 SYS_REFCURSOR;
                   BEGIN
                     OPEN c1 FOR SELECT COUNT(*) FROM patients; DBMS_SQL.RETURN_RESULT(c1);
                     OPEN c2 FOR SELECT COUNT(*) FROM claims; DBMS_SQL.RETURN_RESULT(c2);
                   END;""")
    for rs in cur.getimplicitresults():
        print(rs.fetchall())
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### ORA-A05 · JSON in Oracle

Store FHIR-like JSON in a `JSON` (21c+) or `CLOB CHECK (doc IS JSON)` column and query a nested value with `JSON_VALUE(doc, '$.name[0].family')`.

```python
import json
conn = connect()
with conn.cursor() as cur:
    cur.execute("""BEGIN EXECUTE IMMEDIATE 'CREATE TABLE fhir (id NUMBER, doc CLOB CHECK (doc IS JSON))';
                   EXCEPTION WHEN OTHERS THEN IF SQLCODE != -955 THEN RAISE; END IF; END;""")
    cur.execute("INSERT INTO fhir VALUES (:1, :2)", [101, json.dumps({"resourceType": "Patient", "name": [{"family": "Lopez"}]})])
    cur.execute("SELECT JSON_VALUE(doc, '$.name[0].family') FROM fhir WHERE id = :1", [101])
    print(cur.fetchone()[0])
conn.commit()
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### ORA-A06 · Output type handlers

Use an `outputtypehandler` on the connection so all NUMBER columns with a scale are fetched as `decimal.Decimal` (exact money) instead of float.

```python
import decimal
import oracledb
conn = connect()

def handler(cursor, metadata):
    if metadata.type_code is oracledb.DB_TYPE_NUMBER and metadata.scale and metadata.scale > 0:
        return cursor.var(decimal.Decimal, arraysize=cursor.arraysize)

conn.outputtypehandler = handler
with conn.cursor() as cur:
    cur.execute("SELECT billed FROM claims WHERE claim_id = :1", ["C-5003"])
    v = cur.fetchone()[0]
conn.close()
print(v, type(v).__name__)
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### ORA-A07 · Retry on transient errors (offline)

Write `is_transient(error)` for Oracle error codes that are worth retrying (ORA-03113 end-of-file, ORA-03114 not connected, ORA-12541 no listener, ORA-00060
deadlock) and test it with fake error objects having `.code`.

```python
from types import SimpleNamespace
TRANSIENT = {3113, 3114, 12541, 60}

def is_transient(error):
    return getattr(error, "code", None) in TRANSIENT

for code in (3113, 1, 60, 942, 12541):
    print(f"ORA-{code:05d}", is_transient(SimpleNamespace(code=code)))
```

Output:

```text
ORA-03113 True
ORA-00001 False
ORA-00060 True
ORA-00942 False
ORA-12541 True
```

### ORA-A08 · Generating DDL (offline)

Generate Oracle `CREATE TABLE` DDL from a Python column spec (name, type, nullable, primary key) with validated identifiers, mapping Python types (int, str,
float, date) to NUMBER/VARCHAR2/NUMBER(p,s)/DATE.

```python
import re
from datetime import date

def ddl(table, columns):
    type_map = {int: "NUMBER(10)", str: "VARCHAR2({size})", float: "NUMBER(12, 2)", date: "DATE"}
    lines = []
    for name, typ, size, nullable, pk in columns:
        if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]{0,29}", name):
            raise ValueError(name)
        col = f"  {name} {type_map[typ].format(size=size)}"
        col += " PRIMARY KEY" if pk else ("" if nullable else " NOT NULL")
        lines.append(col)
    return f"CREATE TABLE {table} (\n" + ",\n".join(lines) + "\n)"

print(ddl("vitals", [("reading_id", int, None, False, True), ("patient_id", int, None, False, False),
                     ("taken_on", date, None, False, False), ("systolic", int, None, True, False), ("note", str, 200, True, False)]))
```

Output:

```text
CREATE TABLE vitals (
  reading_id NUMBER(10) PRIMARY KEY,
  patient_id NUMBER(10) NOT NULL,
  taken_on DATE NOT NULL,
  systolic NUMBER(10),
  note VARCHAR2(200)
)
```

### ORA-A09 · Paging with keyset

Implement keyset pagination (`WHERE encounter_id > :last ORDER BY encounter_id FETCH FIRST :n ROWS ONLY`) which stays fast on huge tables, unlike OFFSET.
Page through all encounters 4 at a time.

```python
conn = connect()
last, page = 0, 1
with conn.cursor() as cur:
    while True:
        cur.execute("SELECT encounter_id FROM encounters WHERE encounter_id > :last ORDER BY encounter_id FETCH FIRST :n ROWS ONLY",
                    last=last, n=4)
        rows = [r[0] for r in cur]
        if not rows:
            break
        print("page", page, rows)
        last, page = rows[-1], page + 1
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### ORA-A10 · Simulating keyset paging (offline)

Implement the same keyset pagination logic in pure Python over ENCOUNTERS (sorted by id) and compare it with OFFSET paging when a new row is inserted
between page requests (keyset doesn't skip or repeat rows).

```python
from amerimed import ENCOUNTERS
rows = sorted(e["encounter_id"] for e in ENCOUNTERS)

def keyset(data, last, n):
    return [r for r in data if r > last][:n]

def offset(data, page, n):
    return data[page * n:(page + 1) * n]

first_k, first_o = keyset(rows, 0, 4), offset(rows, 0, 4)
rows_after_insert = sorted(rows + [1000])  # a new low id arrives between requests
second_k, second_o = keyset(rows_after_insert, first_k[-1], 4), offset(rows_after_insert, 1, 4)
print(first_k, second_k)
print(first_o, second_o, "<- offset repeats", set(first_o) & set(second_o))
```

Output:

```text
[1001, 1002, 1003, 1004] [1005, 1006, 1007, 1008]
[1001, 1002, 1003, 1004] [1004, 1005, 1006, 1007] <- offset repeats {1004}
```

### ORA-A11 · Auditing with triggers

Create a trigger on `claims` that writes old/new status and the session user (`SYS_CONTEXT('USERENV','SESSION_USER')`) to `claims_audit`; update from Python
and read the audit row.

```python
conn = connect()
with conn.cursor() as cur:
    cur.execute("""BEGIN EXECUTE IMMEDIATE 'CREATE TABLE claims_audit (claim_id VARCHAR2(10), old_status VARCHAR2(12),
                   new_status VARCHAR2(12), changed_by VARCHAR2(128), changed_at TIMESTAMP DEFAULT SYSTIMESTAMP)';
                   EXCEPTION WHEN OTHERS THEN IF SQLCODE != -955 THEN RAISE; END IF; END;""")
    cur.execute("""CREATE OR REPLACE TRIGGER trg_claims_audit AFTER UPDATE OF status ON claims FOR EACH ROW
                   BEGIN INSERT INTO claims_audit (claim_id, old_status, new_status, changed_by)
                   VALUES (:OLD.claim_id, :OLD.status, :NEW.status, SYS_CONTEXT('USERENV', 'SESSION_USER')); END;""")
    cur.execute("UPDATE claims SET status = 'Paid', paid = billed WHERE claim_id = :1", ["C-5005"])
    conn.commit()
    cur.execute("SELECT claim_id, old_status, new_status, changed_by FROM claims_audit ORDER BY changed_at DESC FETCH FIRST 1 ROWS ONLY")
    print(cur.fetchone())
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### ORA-A12 · Migrating cx_Oracle code (offline)

Show the minimal migration from cx_Oracle to python-oracledb: write a compatibility import (`import oracledb as cx_Oracle` fallback) and print which names
the old code used that still exist on the new module (`connect`, `makedsn`, `SessionPool` vs `create_pool`).

```python
try:
    import cx_Oracle  # noqa: F401
    mod = cx_Oracle
except ImportError:
    import oracledb as mod
for name in ("connect", "makedsn", "create_pool", "SessionPool", "Cursor", "DatabaseError"):
    print(name, hasattr(mod, name))
```

Output:

```text
connect True
makedsn True
create_pool True
SessionPool True
Cursor True
DatabaseError True
```

### ORA-A13 · Exporting large tables

Export a large table to CSV with a high `arraysize`, writing in batches with `fetchmany`, and include a header from `cursor.description`.

```python
import csv
conn = connect()
with conn.cursor() as cur, open("claims_export.csv", "w", newline="") as f:
    cur.arraysize = 5000
    cur.execute("SELECT * FROM claims ORDER BY claim_id")
    w = csv.writer(f)
    w.writerow([d[0].lower() for d in cur.description])
    while rows := cur.fetchmany():
        w.writerows(rows)
conn.close()
print(open("claims_export.csv").readline().strip())
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### ORA-A14 · Session settings

Set session-level settings after connecting (`ALTER SESSION SET TIME_ZONE = 'UTC'`, `NLS_DATE_FORMAT`) using the connection's `callTimeout` to limit a
slow query to 2 seconds; catch the timeout error.

```python
import oracledb
conn = connect()
conn.call_timeout = 2000  # milliseconds
with conn.cursor() as cur:
    cur.execute("ALTER SESSION SET TIME_ZONE = 'UTC'")
    cur.execute("ALTER SESSION SET NLS_DATE_FORMAT = 'YYYY-MM-DD'")
    try:
        cur.execute("BEGIN DBMS_SESSION.SLEEP(5); END;")
    except oracledb.Error as e:
        print("timed out:", e.args[0].full_code)
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### ORA-A15 · Comparing date semantics (offline)

Oracle `DATE` includes a time part and comes back as `datetime`. Show the bug of comparing `enc_date = DATE '2024-01-05'` when rows have times, and the fix
`enc_date >= :d AND enc_date < :d + 1`, by simulating rows in Python.

```python
from datetime import datetime, timedelta
rows = [datetime(2024, 1, 5, 0, 0), datetime(2024, 1, 5, 14, 30), datetime(2024, 1, 6, 9, 0)]
day = datetime(2024, 1, 5)
print("equality matches:", sum(r == day for r in rows))
print("range matches:", sum(day <= r < day + timedelta(days=1) for r in rows))
```

Output:

```text
equality matches: 1
range matches: 2
```
