import sys; sys.path.insert(0, __file__.rsplit("solutions", 1)[0])  # noqa: E702
from bank import Topic, B, I, A, E

T = Topic("CSV", "31 · csv Module", "python-libraries/csv",
          "Subtopics: csv.reader, csv.writer, csv.DictReader, csv.DictWriter and writing specific columns. Always open CSV "
          "files with `newline=\"\"`.")

# ---------------- Beginner ----------------
@T.q(B, "csv.writer", """
Write PATIENTS to `patients.csv` with `csv.writer`: a header row (`patient_id,name,state`) and one row per patient. Print the file.""")
def _():
    import csv
    from amerimed import PATIENTS
    with open("patients.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["patient_id", "name", "state"])
        for p in PATIENTS:
            w.writerow([p["patient_id"], p["name"], p["state"]])
    print(open("patients.csv").read(), end="")

@T.q(B, "csv.reader", """
Read `patients.csv` (create it first) with `csv.reader`, skip the header with `next()`, and print each row as a list.""")
def _():
    import csv
    with open("patients.csv", "w", newline="") as f:
        csv.writer(f).writerows([["patient_id", "name"], [101, "Maria Lopez"], [102, "James Carter"]])
    with open("patients.csv", newline="") as f:
        r = csv.reader(f)
        header = next(r)
        print(header)
        for row in r:
            print(row)

@T.q(B, "csv.writer", """
Use `writerows` to write all CLAIMS as rows of `[claim_id, payer, billed, paid, status]` in one call.""")
def _():
    import csv
    from amerimed import CLAIMS
    with open("claims.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["claim_id", "payer", "billed", "paid", "status"])
        w.writerows([c["claim_id"], c["payer"], c["billed"], c["paid"], c["status"]] for c in CLAIMS)
    print(len(open("claims.csv").read().splitlines()))

@T.q(B, "csv.DictWriter", """
Write CLAIMS with `csv.DictWriter` using `fieldnames=list(CLAIMS[0])` and `writeheader()`.""")
def _():
    import csv
    from amerimed import CLAIMS
    with open("claims.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(CLAIMS[0]))
        w.writeheader()
        w.writerows(CLAIMS)
    print(open("claims.csv").read().splitlines()[:2])

@T.q(B, "csv.DictReader", """
Read the claims CSV with `csv.DictReader` and print `claim_id` and `status` from each row.""")
def _():
    import csv
    from amerimed import CLAIMS
    with open("claims.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(CLAIMS[0]))
        w.writeheader()
        w.writerows(CLAIMS)
    with open("claims.csv", newline="") as f:
        for row in csv.DictReader(f):
            print(row["claim_id"], row["status"])

@T.q(B, "Values are strings", """
Show that every value read by `csv` is a string: read the `billed` column and print its type, then convert to float and sum.""")
def _():
    import csv
    from amerimed import CLAIMS
    with open("claims.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(CLAIMS[0]))
        w.writeheader()
        w.writerows(CLAIMS)
    with open("claims.csv", newline="") as f:
        rows = list(csv.DictReader(f))
    print(type(rows[0]["billed"]).__name__, sum(float(r["billed"]) for r in rows))

@T.q(B, "Writing specific columns", """
Write only `name` and `insurance` from PATIENTS using DictWriter with `extrasaction="ignore"`.""")
def _():
    import csv
    from amerimed import PATIENTS
    with open("contacts.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["name", "insurance"], extrasaction="ignore")
        w.writeheader()
        w.writerows(PATIENTS)
    print(open("contacts.csv").read().splitlines()[:3])

@T.q(B, "Quoting", """
Write a row containing a comma and a quote (`'Lopez, Maria'`, `'said "ok"'`) and show how csv quotes it automatically.""")
def _():
    import csv
    with open("q.csv", "w", newline="") as f:
        csv.writer(f).writerow([101, "Lopez, Maria", 'said "ok"'])
    print(open("q.csv").read().strip())

@T.q(B, "Delimiters", """
Write and read a pipe-delimited file (`delimiter="|"`) of encounters (id, date, type).""")
def _():
    import csv
    from amerimed import ENCOUNTERS
    with open("enc.psv", "w", newline="") as f:
        csv.writer(f, delimiter="|").writerows([e["encounter_id"], e["date"], e["type"]] for e in ENCOUNTERS[:3])
    with open("enc.psv", newline="") as f:
        print(list(csv.reader(f, delimiter="|")))

@T.q(B, "csv.reader", """
Count the rows (excluding the header) of the claims CSV with `sum(1 for _ in reader)`.""")
def _():
    import csv
    from amerimed import CLAIMS
    with open("claims.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(list(CLAIMS[0]))
        w.writerows(c.values() for c in CLAIMS)
    with open("claims.csv", newline="") as f:
        r = csv.reader(f)
        next(r)
        print(sum(1 for _ in r))

@T.q(B, "None values", """
Write PATIENTS with DictWriter and show how `None` emails are written (empty strings). Read them back and convert `""` to None.""")
def _():
    import csv
    from amerimed import PATIENTS
    with open("p.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["patient_id", "email"], extrasaction="ignore")
        w.writeheader()
        w.writerows(PATIENTS)
    with open("p.csv", newline="") as f:
        rows = [{k: (v or None) for k, v in r.items()} for r in csv.DictReader(f)]
    print([r for r in rows if r["email"] is None])

@T.q(B, "Tab-separated", """
Write VITALS to a TSV file using `csv.writer(f, dialect="excel-tab")` and print the first two lines.""")
def _():
    import csv
    from amerimed import VITALS
    with open("vitals.tsv", "w", newline="") as f:
        w = csv.writer(f, dialect="excel-tab")
        w.writerow(list(VITALS[0]))
        w.writerows(v.values() for v in VITALS)
    print(open("vitals.tsv").read().splitlines()[:2])

@T.q(B, "csv.DictReader", """
Read the patients CSV into a dict keyed by patient_id (as int).""")
def _():
    import csv
    from amerimed import PATIENTS
    with open("patients.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["patient_id", "name"], extrasaction="ignore")
        w.writeheader()
        w.writerows(PATIENTS)
    with open("patients.csv", newline="") as f:
        by_id = {int(r["patient_id"]): r["name"] for r in csv.DictReader(f)}
    print(by_id)

@T.q(B, "Header handling", """
Read a CSV without a header by giving `fieldnames` to DictReader.""")
def _():
    import csv
    with open("raw.csv", "w", newline="") as f:
        f.write("101,ICU,5\n102,ER,2\n")
    with open("raw.csv", newline="") as f:
        print(list(csv.DictReader(f, fieldnames=["patient_id", "ward", "days"])))

@T.q(B, "Writing specific columns", """
Write the encounter ids and charges only for Closed encounters to `closed.csv`.""")
def _():
    import csv
    from amerimed import ENCOUNTERS
    with open("closed.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["encounter_id", "charge"], extrasaction="ignore")
        w.writeheader()
        w.writerows(e for e in ENCOUNTERS if e["status"] == "Closed")
    print(open("closed.csv").read().splitlines())

# ---------------- Intermediate ----------------
@T.q(I, "Type conversion", """
Read the claims CSV back into dicts with correct types (`billed`/`paid` float) using a converter dict `{column: function}`.""")
def _():
    import csv
    from amerimed import CLAIMS
    with open("claims.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(CLAIMS[0]))
        w.writeheader()
        w.writerows(CLAIMS)
    convert = {"encounter_id": int, "billed": float, "paid": float}
    with open("claims.csv", newline="") as f:
        rows = [{k: convert.get(k, str)(v) for k, v in r.items()} for r in csv.DictReader(f)]
    print(rows[0], rows == CLAIMS)

@T.q(I, "Aggregation", """
Read the encounters CSV and compute total charge per encounter type (treat empty charge as 0); write the summary to `summary.csv`.""")
def _():
    import csv
    from collections import defaultdict
    from amerimed import ENCOUNTERS
    with open("enc.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(ENCOUNTERS[0]))
        w.writeheader()
        w.writerows(ENCOUNTERS)
    totals = defaultdict(float)
    with open("enc.csv", newline="") as f:
        for r in csv.DictReader(f):
            totals[r["type"]] += float(r["charge"] or 0)
    with open("summary.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["type", "total_charge"])
        w.writerows(sorted(totals.items()))
    print(open("summary.csv").read().splitlines())

@T.q(I, "Joining CSV files", """
Write patients.csv and encounters.csv, then read both and write `visits.csv` with columns encounter_id, date, patient name.""")
def _():
    import csv
    from amerimed import ENCOUNTERS, PATIENTS
    for name, rows in (("patients.csv", PATIENTS), ("encounters.csv", ENCOUNTERS)):
        with open(name, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
    with open("patients.csv", newline="") as f:
        names = {r["patient_id"]: r["name"] for r in csv.DictReader(f)}
    with open("encounters.csv", newline="") as f, open("visits.csv", "w", newline="") as out:
        w = csv.writer(out)
        w.writerow(["encounter_id", "date", "patient"])
        for r in csv.DictReader(f):
            w.writerow([r["encounter_id"], r["date"], names[r["patient_id"]]])
    print(open("visits.csv").read().splitlines()[:3])

@T.q(I, "Filtering", """
Copy only Denied and Pending claims from `claims.csv` to `followup.csv` streaming row by row (never loading the whole file).""")
def _():
    import csv
    from amerimed import CLAIMS
    with open("claims.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(CLAIMS[0]))
        w.writeheader()
        w.writerows(CLAIMS)
    with open("claims.csv", newline="") as src, open("followup.csv", "w", newline="") as dst:
        r = csv.DictReader(src)
        w = csv.DictWriter(dst, fieldnames=r.fieldnames)
        w.writeheader()
        for row in r:
            if row["status"] in ("Denied", "Pending"):
                w.writerow(row)
    print(open("followup.csv").read().splitlines())

@T.q(I, "Dialects and sniffing", """
Use `csv.Sniffer` to detect the delimiter and header of an unknown file (`;`-separated), then read it.""")
def _():
    import csv
    with open("unknown.csv", "w", newline="") as f:
        f.write("id;name;state\n101;Maria Lopez;TX\n102;James Carter;NY\n")
    with open("unknown.csv", newline="") as f:
        sample = f.read(1024)
        dialect = csv.Sniffer().sniff(sample)
        has_header = csv.Sniffer().has_header(sample)
        f.seek(0)
        print(repr(dialect.delimiter), has_header, list(csv.DictReader(f, dialect=dialect)))

@T.q(I, "Bad rows", """
Read a CSV with some bad rows (wrong column count, non-numeric amounts). Collect good rows and report errors with line numbers
(`reader.line_num`).""")
def _():
    import csv
    with open("payments.csv", "w", newline="") as f:
        f.write("claim_id,amount\nC-5001,144.00\nC-5002\nC-5003,abc\nC-5004,256.00,extra\nC-5006,120\n")
    good, errors = [], []
    with open("payments.csv", newline="") as f:
        r = csv.reader(f)
        next(r)
        for row in r:
            if len(row) != 2:
                errors.append((r.line_num, "wrong column count"))
                continue
            try:
                good.append((row[0], float(row[1])))
            except ValueError:
                errors.append((r.line_num, f"bad amount {row[1]!r}"))
    print(good, errors)

@T.q(I, "Writing specific columns", """
Export a "billing view" of CLAIMS with renamed and computed columns: `Claim`, `Payer`, `Balance` (billed - paid), using DictWriter.""")
def _():
    import csv
    from amerimed import CLAIMS
    with open("billing.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["Claim", "Payer", "Balance"])
        w.writeheader()
        w.writerows({"Claim": c["claim_id"], "Payer": c["payer"], "Balance": f"{c['billed'] - c['paid']:.2f}"} for c in CLAIMS)
    print(open("billing.csv").read().splitlines()[:4])

@T.q(I, "Quoting options", """
Write the same rows with `QUOTE_MINIMAL`, `QUOTE_ALL` and `QUOTE_NONNUMERIC` and compare the output. Read the NONNUMERIC file back and
show numbers become floats automatically.""")
def _():
    import csv
    rows = [["C-5001", "Medicare", 180.0], ["C-5002", "Aetna, Inc.", 5400.0]]
    for mode in ("QUOTE_MINIMAL", "QUOTE_ALL", "QUOTE_NONNUMERIC"):
        with open(f"{mode}.csv", "w", newline="") as f:
            csv.writer(f, quoting=getattr(csv, mode)).writerows(rows)
        print(mode, open(f"{mode}.csv").read().splitlines()[1])
    with open("QUOTE_NONNUMERIC.csv", newline="") as f:
        print(list(csv.reader(f, quoting=csv.QUOTE_NONNUMERIC)))

@T.q(I, "Multi-line fields", """
Write a clinical note containing newlines into a CSV cell and read it back intact (show the raw file has quotes around the cell).""")
def _():
    import csv
    note = "Fever 101.3F\nCough x3 days\nPlan: rest"
    with open("notes.csv", "w", newline="") as f:
        csv.writer(f).writerows([["pid", "note"], [101, note]])
    with open("notes.csv", newline="") as f:
        rows = list(csv.reader(f))
    print(rows[1][1] == note, open("notes.csv").read().count('"'))

@T.q(I, "In-memory CSV", """
Build a CSV string in memory with `io.StringIO` (e.g. for an HTTP response) and parse a CSV string from an API without files.""")
def _():
    import csv
    import io
    from amerimed import PROVIDERS
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=list(PROVIDERS[0]))
    w.writeheader()
    w.writerows(PROVIDERS)
    text = buf.getvalue()
    print(text.splitlines()[0], "|", list(csv.DictReader(io.StringIO(text)))[1]["name"])

@T.q(I, "Excel compatibility", """
Write a CSV that Excel opens correctly with accented names by using `encoding="utf-8-sig"` (BOM). Show the first bytes of the file.""")
def _():
    import csv
    with open("excel.csv", "w", newline="", encoding="utf-8-sig") as f:
        csv.writer(f).writerows([["name"], ["José Müller"]])
    print(open("excel.csv", "rb").read()[:3], open("excel.csv", encoding="utf-8-sig").read().splitlines())

@T.q(I, "Sorting CSV", """
Read encounters CSV, sort rows by charge descending (empty last) and write `sorted.csv`.""")
def _():
    import csv
    from amerimed import ENCOUNTERS
    with open("enc.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(ENCOUNTERS[0]))
        w.writeheader()
        w.writerows(ENCOUNTERS)
    with open("enc.csv", newline="") as f:
        r = csv.DictReader(f)
        rows, fields = list(r), r.fieldnames
    rows.sort(key=lambda row: (row["charge"] == "", -float(row["charge"] or 0)))
    with open("sorted.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    print([r["encounter_id"] for r in rows])

@T.q(I, "Custom dialect", """
Register a custom dialect `"hl7ish"` (delimiter `|`, quotechar `'`, line terminator `\\n`) and use it for writing and reading.""")
def _():
    import csv
    csv.register_dialect("hl7ish", delimiter="|", quotechar="'", lineterminator="\n")
    with open("x.txt", "w", newline="") as f:
        csv.writer(f, dialect="hl7ish").writerows([["PID", "101", "Lopez|Maria"], ["PID", "102", "Carter"]])
    print(open("x.txt").read().splitlines())
    with open("x.txt", newline="") as f:
        print(list(csv.reader(f, dialect="hl7ish")))
    csv.unregister_dialect("hl7ish")

@T.q(I, "Pivot to CSV", """
Write a pivot CSV with patients as rows and encounter types as columns (count of encounters), filling 0 where none.""")
def _():
    import csv
    from collections import Counter
    from amerimed import ENCOUNTERS
    types = sorted({e["type"] for e in ENCOUNTERS})
    counts = Counter((e["patient_id"], e["type"]) for e in ENCOUNTERS)
    pids = sorted({e["patient_id"] for e in ENCOUNTERS})
    with open("pivot.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["patient_id", *types])
        w.writerows([pid, *(counts[(pid, t)] for t in types)] for pid in pids)
    print(open("pivot.csv").read().splitlines())

@T.q(I, "Appending rows", """
Append new rows to an existing CSV without duplicating the header: write the header only if the file is new/empty.""")
def _():
    import csv
    import os

    def append_rows(path, fieldnames, rows):
        new = not os.path.exists(path) or os.path.getsize(path) == 0
        with open(path, "a", newline="") as f:
            w = csv.DictWriter(f, fieldnames=fieldnames)
            if new:
                w.writeheader()
            w.writerows(rows)

    for batch in ([{"pid": 101, "event": "admit"}], [{"pid": 101, "event": "discharge"}]):
        append_rows("events.csv", ["pid", "event"], batch)
    print(open("events.csv").read().splitlines())

# ---------------- Advanced ----------------
@T.q(A, "Large file processing", """
Generate a 100,000-row encounters CSV, then compute per-month totals in one streaming pass with constant memory, and the top 3 most
expensive encounters with `heapq.nlargest` on the stream.""")
def _():
    import csv
    import heapq
    import random
    from collections import defaultdict
    random.seed(5)
    with open("big.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["encounter_id", "date", "charge"])
        for i in range(100_000):
            w.writerow([i, f"2024-{random.randint(1, 12):02d}-{random.randint(1, 28):02d}", round(random.uniform(50, 9000), 2)])

    def rows():
        with open("big.csv", newline="") as f:
            yield from csv.DictReader(f)

    monthly = defaultdict(float)
    for r in rows():
        monthly[r["date"][:7]] += float(r["charge"])
    top = heapq.nlargest(3, rows(), key=lambda r: float(r["charge"]))
    print(len(monthly), round(monthly["2024-01"], 2) > 0, [r["encounter_id"] for r in top])

@T.q(A, "Schema-driven parsing", """
Write `read_typed(path, schema)` where schema maps columns to `(type, required)`; return typed rows and a list of errors
`(line, column, message)`. Handle missing required values, bad numbers, bad ISO dates and unexpected columns.""")
def _():
    import csv
    from datetime import date
    with open("enc.csv", "w", newline="") as f:
        f.write("encounter_id,date,charge,extra\n1001,2024-01-05,180.0,x\n,2024-01-06,10\n1003,2024-13-01,5\n1004,2024-02-02,abc\n")
    schema = {"encounter_id": (int, True), "date": (date.fromisoformat, True), "charge": (float, False)}

    def read_typed(path, schema):
        rows, errors = [], []
        with open(path, newline="") as f:
            r = csv.DictReader(f)
            for col in set(r.fieldnames) - schema.keys():
                errors.append((1, col, "unexpected column"))
            for row in r:
                out, ok = {}, True
                for col, (cast, required) in schema.items():
                    raw = (row.get(col) or "").strip()
                    if not raw:
                        if required:
                            errors.append((r.line_num, col, "required"))
                            ok = False
                        out[col] = None
                        continue
                    try:
                        out[col] = cast(raw)
                    except ValueError:
                        errors.append((r.line_num, col, f"bad value {raw!r}"))
                        ok = False
                if ok:
                    rows.append(out)
        return rows, errors

    rows, errors = read_typed("enc.csv", schema)
    print(rows)
    print(errors)

@T.q(A, "Deduplication and merge", """
Merge two CSV exports of patients from different systems keyed by (normalised name, dob): prefer non-empty values from the newer system,
report conflicts where both have different non-empty values. Write `merged.csv`.""")
def _():
    import csv
    old = [{"name": "Maria Lopez", "dob": "1984-03-12", "phone": "512-555-0101", "email": ""},
           {"name": "James Carter", "dob": "1959-11-02", "phone": "212-555-0102", "email": "jcarter@example.com"}]
    new = [{"name": "MARIA LOPEZ ", "dob": "1984-03-12", "phone": "512-555-9999", "email": "maria.lopez@example.com"},
           {"name": "Aisha Khan", "dob": "1992-07-25", "phone": "", "email": "aisha.khan@example.com"}]
    for name, rows in (("old.csv", old), ("new.csv", new)):
        with open(name, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)

    def load(path):
        with open(path, newline="") as f:
            return {(r["name"].strip().title(), r["dob"]): r for r in csv.DictReader(f)}

    a, b = load("old.csv"), load("new.csv")
    merged, conflicts = {}, []
    for key in a.keys() | b.keys():
        ra, rb = a.get(key, {}), b.get(key, {})
        row = {"name": key[0], "dob": key[1]}
        for col in ("phone", "email"):
            va, vb = ra.get(col, ""), rb.get(col, "")
            if va and vb and va != vb:
                conflicts.append((key[0], col, va, vb))
            row[col] = vb or va
        merged[key] = row
    with open("merged.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["name", "dob", "phone", "email"])
        w.writeheader()
        w.writerows(sorted(merged.values(), key=lambda r: r["name"]))
    print(open("merged.csv").read().splitlines())
    print(conflicts)

@T.q(A, "Splitting files", """
Split a large CSV into chunks of N rows each (`part_001.csv`, ...), every chunk with the header. Then verify that concatenating the
parts reproduces the original rows.""")
def _():
    import csv
    from pathlib import Path
    with open("all.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["id", "value"])
        w.writerows([i, i * i] for i in range(25))

    def split(path, n):
        parts = []
        with open(path, newline="") as f:
            r = csv.reader(f)
            header = next(r)
            chunk = []
            for row in r:
                chunk.append(row)
                if len(chunk) == n:
                    parts.append(chunk)
                    chunk = []
            if chunk:
                parts.append(chunk)
        for i, rows in enumerate(parts, 1):
            with open(f"part_{i:03d}.csv", "w", newline="") as out:
                w = csv.writer(out)
                w.writerow(header)
                w.writerows(rows)
        return len(parts)

    print(split("all.csv", 10))
    combined = []
    for p in sorted(Path(".").glob("part_*.csv")):
        with open(p, newline="") as f:
            combined += list(csv.reader(f))[1:]
    with open("all.csv", newline="") as f:
        print(combined == list(csv.reader(f))[1:])

@T.q(A, "CSV injection", """
Protect exports against CSV/formula injection: cells starting with `=`, `+`, `-`, `@` can execute in spreadsheets. Write
`safe_cell(value)` that prefixes such strings with `'` (but leaves negative NUMBERS alone) and export a malicious note safely.""")
def _():
    import csv

    def safe_cell(value):
        if isinstance(value, str) and value[:1] in ("=", "+", "-", "@", "\t", "\r"):
            try:
                float(value)
                return value
            except ValueError:
                return "'" + value
        return value

    rows = [[101, "=HYPERLINK(\"http://evil\",\"click\")"], [102, "-5"], [103, "@SUM(A1)"], [104, "normal note"]]
    with open("export.csv", "w", newline="") as f:
        csv.writer(f).writerows([[safe_cell(c) for c in r] for r in rows])
    print(open("export.csv").read().splitlines())

@T.q(A, "Streaming transform", """
Write a reusable streaming transform `transform_csv(src, dst, mapping)` where mapping is `{out_col: function(row) -> value}`; use it to
produce an anonymised patient file (hashed id, birth year only, state). Use `hashlib.sha256` with a salt.""")
def _():
    import csv
    import hashlib
    from amerimed import PATIENTS
    with open("patients.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(PATIENTS[0]))
        w.writeheader()
        w.writerows(PATIENTS)

    def transform_csv(src, dst, mapping):
        with open(src, newline="") as fi, open(dst, "w", newline="") as fo:
            w = csv.DictWriter(fo, fieldnames=list(mapping))
            w.writeheader()
            for row in csv.DictReader(fi):
                w.writerow({col: fn(row) for col, fn in mapping.items()})

    salt = b"amerimed-research"
    transform_csv("patients.csv", "anon.csv", {
        "pid_hash": lambda r: hashlib.sha256(salt + r["patient_id"].encode()).hexdigest()[:12],
        "birth_year": lambda r: r["dob"][:4],
        "state": lambda r: r["state"],
    })
    print(open("anon.csv").read().splitlines()[:3])

@T.q(A, "Reconciliation", """
Reconcile a payer remittance CSV against our CLAIMS: report claims paid with a different amount, claims missing from the remittance,
and unknown claim ids in the remittance. Write a reconciliation report CSV.""")
def _():
    import csv
    from amerimed import CLAIMS
    with open("remit.csv", "w", newline="") as f:
        f.write("claim_id,paid\nC-5001,144.00\nC-5002,4800.00\nC-5004,256.00\nC-9999,50.00\nC-5007,1680.00\n")
    ours = {c["claim_id"]: c["paid"] for c in CLAIMS if c["status"] == "Paid"}
    with open("remit.csv", newline="") as f:
        theirs = {r["claim_id"]: float(r["paid"]) for r in csv.DictReader(f)}
    report = []
    for cid in sorted(ours.keys() | theirs.keys()):
        if cid not in theirs:
            report.append((cid, "missing in remittance", ours[cid], ""))
        elif cid not in ours:
            report.append((cid, "unknown claim", "", theirs[cid]))
        elif abs(ours[cid] - theirs[cid]) > 0.005:
            report.append((cid, "amount mismatch", ours[cid], theirs[cid]))
    with open("recon.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["claim_id", "issue", "ours", "theirs"])
        w.writerows(report)
    print(open("recon.csv").read().splitlines())

@T.q(A, "Wide to long", """
Convert a wide CSV (one row per patient, columns `bp_jan, bp_feb, bp_mar`) to a long CSV (`patient, month, bp`) and back again, checking
the round trip.""")
def _():
    import csv
    wide = [{"patient": "101", "bp_jan": "128", "bp_feb": "135", "bp_mar": ""},
            {"patient": "102", "bp_jan": "152", "bp_feb": "", "bp_mar": "148"}]
    with open("wide.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(wide[0]))
        w.writeheader()
        w.writerows(wide)
    with open("wide.csv", newline="") as f, open("long.csv", "w", newline="") as out:
        r = csv.DictReader(f)
        months = [c for c in r.fieldnames if c.startswith("bp_")]
        w = csv.writer(out)
        w.writerow(["patient", "month", "bp"])
        for row in r:
            w.writerows([row["patient"], m[3:], row[m]] for m in months if row[m])
    print(open("long.csv").read().splitlines())
    back = {}
    with open("long.csv", newline="") as f:
        for row in csv.DictReader(f):
            back.setdefault(row["patient"], {"patient": row["patient"]})[f"bp_{row['month']}"] = row["bp"]
    rebuilt = [{**{f"bp_{m}": "" for m in ("jan", "feb", "mar")}, **v} for v in back.values()]
    print(all(rebuilt[i][k] == wide[i][k] for i in range(2) for k in wide[0]))

@T.q(A, "Performance", """
Compare reading 100,000 rows with `csv.reader` vs `csv.DictReader` vs naive `line.split(",")` (which breaks on quoted commas). Time them
and show the naive split gives wrong column counts on a quoted row.""")
def _():
    import csv
    import timeit
    with open("perf.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["id", "name", "note"])
        w.writerows([i, f"Patient {i}", "stable, eating well" if i % 10 == 0 else "ok"] for i in range(100_000))

    def with_reader():
        with open("perf.csv", newline="") as f:
            return sum(1 for _ in csv.reader(f))

    def with_dictreader():
        with open("perf.csv", newline="") as f:
            return sum(1 for _ in csv.DictReader(f))

    def naive():
        with open("perf.csv") as f:
            return sum(1 for line in f if len(line.rstrip("\n").split(",")) != 3)

    print("rows:", with_reader(), "| naive wrong rows:", naive())
    print("reader faster than DictReader:", timeit.timeit(with_reader, number=1) < timeit.timeit(with_dictreader, number=1))

@T.q(A, "Validation report", """
Validate an uploaded claims CSV and produce an Excel-friendly error report CSV listing row number, column, value and rule broken for
rules: claim_id format `C-dddd`, payer in known list, billed > 0, paid <= billed, status in known statuses.""")
def _():
    import csv
    import re
    with open("upload.csv", "w", newline="") as f:
        f.write("claim_id,payer,billed,paid,status\nC-5001,Medicare,180,144,Paid\nX-1,Acme,0,10,Paid\n"
                "C-5002,Aetna,100,150,Unknown\n")
    payers, statuses = {"Medicare", "Medicaid", "Aetna", "Cigna"}, {"Paid", "Denied", "Pending"}
    rules = [
        ("claim_id", lambda r: re.fullmatch(r"C-\d{4}", r["claim_id"]), "format C-dddd"),
        ("payer", lambda r: r["payer"] in payers, "known payer"),
        ("billed", lambda r: float(r["billed"]) > 0, "billed > 0"),
        ("paid", lambda r: float(r["paid"]) <= float(r["billed"]), "paid <= billed"),
        ("status", lambda r: r["status"] in statuses, "known status"),
    ]
    errors = []
    with open("upload.csv", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            for col, check, name in rules:
                if not check(row):
                    errors.append([reader.line_num, col, row[col], name])
    with open("errors.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["row", "column", "value", "rule"])
        w.writerows(errors)
    print(open("errors.csv").read().splitlines())

@T.q(A, "Generic writer", """
Write `write_csv(path, records)` that accepts a list of dicts with DIFFERENT keys (union of all keys, first-seen order), formats dates
and floats consistently (`YYYY-MM-DD`, 2 decimals) and writes None as empty. Test with mixed records.""")
def _():
    import csv
    from datetime import date

    def fmt(v):
        if v is None:
            return ""
        if isinstance(v, float):
            return f"{v:.2f}"
        if isinstance(v, date):
            return v.isoformat()
        return v

    def write_csv(path, records):
        fields = list(dict.fromkeys(k for r in records for k in r))
        with open(path, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=fields, restval="")
            w.writeheader()
            w.writerows({k: fmt(v) for k, v in r.items()} for r in records)

    write_csv("mixed.csv", [{"id": 1, "charge": 180.0, "date": date(2024, 1, 5)}, {"id": 2, "note": "follow up", "charge": None},
                            {"id": 3, "date": date(2024, 3, 1), "charge": 1250.5}])
    print(open("mixed.csv").read().splitlines())

@T.q(A, "Compressed CSV", """
Write and read a gzip-compressed CSV (`gzip.open(..., "wt", newline="")`) of 10,000 vitals rows and compare file sizes with the
uncompressed version.""")
def _():
    import csv
    import gzip
    import os
    import random
    random.seed(9)
    rows = [[i, random.randint(100, 170), random.randint(60, 100)] for i in range(10_000)]
    with open("vitals.csv", "w", newline="") as f:
        csv.writer(f).writerows(rows)
    with gzip.open("vitals.csv.gz", "wt", newline="") as f:
        csv.writer(f).writerows(rows)
    with gzip.open("vitals.csv.gz", "rt", newline="") as f:
        back = [[int(x) for x in r] for r in csv.reader(f)]
    print(back == rows, os.path.getsize("vitals.csv.gz") < os.path.getsize("vitals.csv") / 2)

@T.q(A, "Change detection", """
Compare yesterday's and today's patient export CSVs (keyed by patient_id) and write a change log CSV with `added`, `removed`, and
`changed` rows listing which columns changed.""")
def _():
    import copy
    import csv
    from amerimed import PATIENTS
    today = copy.deepcopy(PATIENTS)
    today[0]["insurance"] = "Aetna"
    today[3]["email"] = "rchen@example.com"
    del today[7]
    today.append({**PATIENTS[0], "patient_id": 109, "name": "Liam Patel"})
    for name, rows in (("yesterday.csv", PATIENTS), ("today.csv", today)):
        with open(name, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(PATIENTS[0]))
            w.writeheader()
            w.writerows(rows)

    def load(path):
        with open(path, newline="") as f:
            return {r["patient_id"]: r for r in csv.DictReader(f)}

    old, new = load("yesterday.csv"), load("today.csv")
    changes = [(pid, "added", "") for pid in new.keys() - old.keys()]
    changes += [(pid, "removed", "") for pid in old.keys() - new.keys()]
    changes += [(pid, "changed", ";".join(c for c in new[pid] if new[pid][c] != old[pid][c]))
                for pid in old.keys() & new.keys() if new[pid] != old[pid]]
    with open("changes.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["patient_id", "change", "columns"])
        w.writerows(sorted(changes))
    print(open("changes.csv").read().splitlines())

@T.q(A, "Loading into a database", """
Bulk-load the encounters CSV into an in-memory SQLite table with `executemany` (empty charge -> NULL), then query total charge per type
with SQL and compare with the Python totals.""")
def _():
    import csv
    import sqlite3
    from amerimed import ENCOUNTERS
    with open("enc.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(ENCOUNTERS[0]))
        w.writeheader()
        w.writerows(ENCOUNTERS)
    con = sqlite3.connect(":memory:")
    con.execute("CREATE TABLE enc (encounter_id INT PRIMARY KEY, patient_id INT, type TEXT, status TEXT, charge REAL)")
    with open("enc.csv", newline="") as f:
        con.executemany("INSERT INTO enc VALUES (:encounter_id, :patient_id, :type, :status, :charge)",
                        ({**r, "charge": r["charge"] or None} for r in csv.DictReader(f)))
    sql = dict(con.execute("SELECT type, ROUND(SUM(COALESCE(charge, 0)), 2) FROM enc GROUP BY type"))
    py = {}
    for e in ENCOUNTERS:
        py[e["type"]] = round(py.get(e["type"], 0) + (e["charge"] or 0), 2)
    print(sql, sql == py, con.execute("SELECT COUNT(*) FROM enc WHERE charge IS NULL").fetchone()[0])

@T.q(A, "Report generation", """
Generate a monthly billing report CSV with a header block (title and generated date as comment lines starting with `#`), the data rows,
and a totals row. Then read it back while skipping comment lines (filter the file iterator before giving it to csv).""")
def _():
    import csv
    from amerimed import CLAIMS, ENCOUNTERS
    month_of = {e["encounter_id"]: e["date"][:7] for e in ENCOUNTERS}
    totals = {}
    for c in CLAIMS:
        t = totals.setdefault(month_of[c["encounter_id"]], [0.0, 0.0])
        t[0] += c["billed"]
        t[1] += c["paid"]
    with open("report.csv", "w", newline="") as f:
        f.write("# AmeriMed monthly billing report\n# generated 2024-04-01\n")
        w = csv.writer(f)
        w.writerow(["month", "billed", "paid"])
        for m, (b, p) in sorted(totals.items()):
            w.writerow([m, f"{b:.2f}", f"{p:.2f}"])
        w.writerow(["TOTAL", f"{sum(t[0] for t in totals.values()):.2f}", f"{sum(t[1] for t in totals.values()):.2f}"])
    with open("report.csv", newline="") as f:
        print(list(csv.DictReader(line for line in f if not line.startswith("#"))))


# ---------------- Expert ----------------
@T.q(E, "csv.reader (dialects, quoting and embedded newlines)", '''
A partner sends a semicolon-separated file with a UTF-8 BOM, quoted fields that contain `;`, doubled quotes and a
**newline inside a quoted note**. Write the file exactly as below, then read it with `csv.Sniffer` to detect the
dialect, `encoding="utf-8-sig"` to drop the BOM and `newline=""` so the embedded newline survives. Return a list of
dicts with `billed` as float (comma decimal separator!).

```python
raw = ('\\ufeffclaim_id;payer;billed;note\\r\\n'
       'C-5001;Medicare;180,00;"ok"\\r\\n'
       'C-5003;Cigna;1250,50;"denied; resubmit ""code 97"""\\r\\n'
       'C-5005;Medicaid;8900,00;"line one\\r\\nline two"\\r\\n')
Path("partner.csv").write_bytes(raw.encode("utf-8"))
```

Acceptance checks:

```python
rows = read_partner("partner.csv")
assert list(rows[0]) == ["claim_id", "payer", "billed", "note"]
assert rows[1] == {"claim_id": "C-5003", "payer": "Cigna", "billed": 1250.5, "note": 'denied; resubmit "code 97"'}
assert rows[2]["note"] == "line one\\r\\nline two" and len(rows) == 3
```''')
def _():
    import csv
    from pathlib import Path

    raw = ('\ufeffclaim_id;payer;billed;note\r\n'
           'C-5001;Medicare;180,00;"ok"\r\n'
           'C-5003;Cigna;1250,50;"denied; resubmit ""code 97"""\r\n'
           'C-5005;Medicaid;8900,00;"line one\r\nline two"\r\n')
    Path("partner.csv").write_bytes(raw.encode("utf-8"))

    def read_partner(path):
        with open(path, encoding="utf-8-sig", newline="") as f:
            sample = f.read(2048)
            f.seek(0)
            dialect = csv.Sniffer().sniff(sample, delimiters=";,\t|")
            rows = []
            for row in csv.DictReader(f, dialect=dialect):
                row["billed"] = float(row["billed"].replace(".", "").replace(",", "."))
                rows.append(row)
        return rows

    rows = read_partner("partner.csv")
    for r in rows:
        print(r)
    assert list(rows[0]) == ["claim_id", "payer", "billed", "note"]
    assert rows[1] == {"claim_id": "C-5003", "payer": "Cigna", "billed": 1250.5, "note": 'denied; resubmit "code 97"'}
    assert rows[2]["note"] == "line one\r\nline two" and len(rows) == 3


@T.q(E, "csv.DictWriter (CSV injection and Excel safety)", """
Values that start with `=`, `+`, `-`, `@`, tab or carriage return are executed as formulas when a CSV is opened in
Excel ("CSV injection"). Write `safe_export(rows, path, fields)` with `csv.DictWriter` that prefixes such **text**
values with a single quote, leaves real numbers (including negative numbers) alone, writes `None` as an empty cell,
quotes every non-numeric field (`QUOTE_NONNUMERIC`) and uses `utf-8-sig` so Excel shows accents correctly.

Acceptance checks:

```python
from pathlib import Path
rows = [{"name": "=HYPERLINK(\\"http://x\\")", "balance": -20.5, "note": "@SUM(A1)", "city": "São Paulo"},
        {"name": "Maria Lopez", "balance": None, "note": "-ok", "city": "Austin"}]
safe_export(rows, "out.csv", ["name", "balance", "note", "city"])
text = Path("out.csv").read_text(encoding="utf-8-sig")
assert text.splitlines()[1] == '"\\'=HYPERLINK(""http://x"")",-20.5,"\\'@SUM(A1)","São Paulo"'
assert text.splitlines()[2] == '"Maria Lopez","","\\'-ok","Austin"'
assert Path("out.csv").read_bytes()[:3] == b"\\xef\\xbb\\xbf"
```""")
def _():
    import csv
    from pathlib import Path

    DANGEROUS = ("=", "+", "-", "@", "\t", "\r")

    def clean(value):
        if value is None:
            return ""
        if isinstance(value, str) and value.startswith(DANGEROUS):
            return "'" + value
        return value

    def safe_export(rows, path, fields):
        with open(path, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=fields, quoting=csv.QUOTE_NONNUMERIC, extrasaction="ignore")
            w.writeheader()
            for r in rows:
                w.writerow({k: clean(r.get(k)) for k in fields})

    rows = [{"name": '=HYPERLINK("http://x")', "balance": -20.5, "note": "@SUM(A1)", "city": "São Paulo"},
            {"name": "Maria Lopez", "balance": None, "note": "-ok", "city": "Austin"}]
    safe_export(rows, "out.csv", ["name", "balance", "note", "city"])
    text = Path("out.csv").read_text(encoding="utf-8-sig")
    print(text)
    assert text.splitlines()[1] == '"\'=HYPERLINK(""http://x"")",-20.5,"\'@SUM(A1)","São Paulo"'
    assert text.splitlines()[2] == '"Maria Lopez","","\'-ok","Austin"'
    assert Path("out.csv").read_bytes()[:3] == b"\xef\xbb\xbf"


@T.q(E, "csv.DictReader (joining two files and streaming aggregation)", """
Export ENCOUNTERS and CLAIMS to two CSV files, then, reading them back **only with `csv.DictReader`** (no pandas),
produce `provider_month.csv` with one row per provider and month: `provider_id, month, encounters, charged, paid,
denied`. Load the smaller file (claims) into a dict for the join and stream the larger one. Empty charge cells count as
0. Rows are sorted by provider then month; money has 2 decimals.

Acceptance checks:

```python
import csv
build_inputs()
summarize("encounters.csv", "claims.csv", "provider_month.csv")
rows = list(csv.DictReader(open("provider_month.csv", newline="")))
assert rows[0] == {"provider_id": "1", "month": "2024-01", "encounters": "1", "charged": "5400.00", "paid": "4860.00", "denied": "0"}
assert {"provider_id": "3", "month": "2024-03", "encounters": "1", "charged": "980.00", "paid": "0.00", "denied": "1"} in rows
assert len(rows) == 9 and sum(float(r["charged"]) for r in rows) == 19490.5
```""")
def _():
    import csv
    from collections import defaultdict
    from amerimed import ENCOUNTERS, CLAIMS

    def write(path, rows):
        with open(path, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)

    def build_inputs():
        write("encounters.csv", ENCOUNTERS)
        write("claims.csv", CLAIMS)

    def summarize(enc_path, claims_path, out_path):
        with open(claims_path, newline="") as f:
            claims = {row["encounter_id"]: row for row in csv.DictReader(f)}
        totals = defaultdict(lambda: {"encounters": 0, "charged": 0.0, "paid": 0.0, "denied": 0})
        with open(enc_path, newline="") as f:
            for e in csv.DictReader(f):  # streamed, one row at a time
                t = totals[(int(e["provider_id"]), e["date"][:7])]
                t["encounters"] += 1
                t["charged"] += float(e["charge"] or 0)
                c = claims.get(e["encounter_id"])
                if c:
                    t["paid"] += float(c["paid"])
                    t["denied"] += c["status"] == "Denied"
        with open(out_path, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["provider_id", "month", "encounters", "charged", "paid", "denied"])
            for (pid, month), t in sorted(totals.items()):
                w.writerow([pid, month, t["encounters"], f"{t['charged']:.2f}", f"{t['paid']:.2f}", t["denied"]])

    build_inputs()
    summarize("encounters.csv", "claims.csv", "provider_month.csv")
    with open("provider_month.csv", newline="") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        print(r)
    assert rows[0] == {"provider_id": "1", "month": "2024-01", "encounters": "1", "charged": "5400.00",
                       "paid": "4860.00", "denied": "0"}
    assert {"provider_id": "3", "month": "2024-03", "encounters": "1", "charged": "980.00", "paid": "0.00",
            "denied": "1"} in rows
    assert len(rows) == 9 and sum(float(r["charged"]) for r in rows) == 19490.5


@T.q(E, "csv.writer (splitting a file by key and size)", """
Write `split_csv(path, by, max_rows, out_dir)` that splits a large CSV into one file per value of the `by` column
(e.g. per payer), and further into numbered parts when a file would exceed `max_rows` data rows
(`Aetna_001.csv`, `Aetna_002.csv`). Every part repeats the header. Keep at most one open file per key (close a part
before opening the next) and return `{file_name: row_count}`. Test with CLAIMS repeated 5 times (40 rows) written to `claims_x5.csv` with a header.

Acceptance checks:

```python
from pathlib import Path
parts = split_csv("claims_x5.csv", "payer", 6, "parts")
assert parts == {"Aetna_001.csv": 6, "Aetna_002.csv": 6, "Aetna_003.csv": 3, "Cigna_001.csv": 5,
                 "Medicaid_001.csv": 5, "Medicare_001.csv": 6, "Medicare_002.csv": 6, "Medicare_003.csv": 3}
assert Path("parts/Aetna_003.csv").read_text().splitlines()[0] == "claim_id,encounter_id,payer,billed,paid,status"
```""")
def _():
    import csv
    from pathlib import Path
    from amerimed import CLAIMS

    with open("claims_x5.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(CLAIMS[0]))
        w.writeheader()
        w.writerows(CLAIMS * 5)

    def split_csv(path, by, max_rows, out_dir):
        out = Path(out_dir)
        out.mkdir(exist_ok=True)
        open_files, counts = {}, {}  # key -> (file, writer, part_no, rows_in_part)
        with open(path, newline="") as f:
            reader = csv.reader(f)
            header = next(reader)
            col = header.index(by)
            for row in reader:
                key = row[col]
                state = open_files.get(key)
                if state is None or state[3] == max_rows:
                    part = 1 if state is None else state[2] + 1
                    if state:
                        state[0].close()
                    fh = open(out / f"{key}_{part:03d}.csv", "w", newline="")
                    writer = csv.writer(fh)
                    writer.writerow(header)
                    state = [fh, writer, part, 0]
                    open_files[key] = state
                state[1].writerow(row)
                state[3] += 1
                counts[f"{key}_{state[2]:03d}.csv"] = state[3]
        for fh, *_ in open_files.values():
            fh.close()
        return dict(sorted(counts.items()))

    parts = split_csv("claims_x5.csv", "payer", 6, "parts")
    print(parts)
    assert parts == {"Aetna_001.csv": 6, "Aetna_002.csv": 6, "Aetna_003.csv": 3, "Cigna_001.csv": 5,
                     "Medicaid_001.csv": 5, "Medicare_001.csv": 6, "Medicare_002.csv": 6, "Medicare_003.csv": 3}
    assert Path("parts/Aetna_003.csv").read_text().splitlines()[0] == "claim_id,encounter_id,payer,billed,paid,status"


@T.q(E, "Writing specific columns (schema mapping)", """
A payer requires a different layout. Write `remap(rows, mapping)` where `mapping` is a list of
`(output_column, source)` and `source` is either a column name, a constant `("const", value)`, or a function
`(row) -> value`. Write the result with `csv.writer` so that column **order** follows the mapping. Map CLAIMS to:
`ClaimNumber` (claim_id without `C-`), `PayerCode` (first 3 letters upper-case), `Billed` (2 decimals), `Balance`
(billed - paid, 2 decimals), `Submitter` (`"AMERIMED"`), `Status` (as is).

Acceptance checks:

```python
from pathlib import Path
from amerimed import CLAIMS
mapping = [("ClaimNumber", lambda r: r["claim_id"].removeprefix("C-")), ("PayerCode", lambda r: r["payer"][:3].upper()),
           ("Billed", lambda r: f"{r['billed']:.2f}"), ("Balance", lambda r: f"{r['billed'] - r['paid']:.2f}"),
           ("Submitter", ("const", "AMERIMED")), ("Status", "status")]
write_mapped(CLAIMS, mapping, "payer_feed.csv")
lines = Path("payer_feed.csv").read_text().splitlines()
assert lines[0] == "ClaimNumber,PayerCode,Billed,Balance,Submitter,Status"
assert lines[3] == "5003,CIG,1250.50,1250.50,AMERIMED,Denied"
assert len(lines) == 9
```""")
def _():
    import csv
    from pathlib import Path
    from amerimed import CLAIMS

    def resolve(source, row):
        if callable(source):
            return source(row)
        if isinstance(source, tuple) and source[0] == "const":
            return source[1]
        return row[source]

    def remap(rows, mapping):
        for row in rows:
            yield [resolve(src, row) for _, src in mapping]

    def write_mapped(rows, mapping, path):
        with open(path, "w", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow([name for name, _ in mapping])
            w.writerows(remap(rows, mapping))

    mapping = [("ClaimNumber", lambda r: r["claim_id"].removeprefix("C-")),
               ("PayerCode", lambda r: r["payer"][:3].upper()),
               ("Billed", lambda r: f"{r['billed']:.2f}"), ("Balance", lambda r: f"{r['billed'] - r['paid']:.2f}"),
               ("Submitter", ("const", "AMERIMED")), ("Status", "status")]
    write_mapped(CLAIMS, mapping, "payer_feed.csv")
    lines = Path("payer_feed.csv").read_text().splitlines()
    print("\n".join(lines))
    assert lines[0] == "ClaimNumber,PayerCode,Billed,Balance,Submitter,Status"
    assert lines[3] == "5003,CIG,1250.50,1250.50,AMERIMED,Denied"
    assert len(lines) == 9
