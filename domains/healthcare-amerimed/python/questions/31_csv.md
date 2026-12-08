# 31 · csv Module

[All topics](README.md) · [Practice data](DATA_GUIDE.md) · Study material: [python-libraries/csv](https://github.com/tinitiateprime/python/tree/main/python-libraries/csv)

Subtopics: csv.reader, csv.writer, csv.DictReader, csv.DictWriter and writing specific columns. Always open CSV files with `newline=""`.

Put `amerimed.py` in the same folder as your answer file and start with `from amerimed import *` whenever a question uses PATIENTS, ENCOUNTERS, CLAIMS or the other practice data.

## Beginner

### CSV-B01 · csv.writer

Write PATIENTS to `patients.csv` with `csv.writer`: a header row (`patient_id,name,state`) and one row per patient. Print the file.

### CSV-B02 · csv.reader

Read `patients.csv` (create it first) with `csv.reader`, skip the header with `next()`, and print each row as a list.

### CSV-B03 · csv.writer

Use `writerows` to write all CLAIMS as rows of `[claim_id, payer, billed, paid, status]` in one call.

### CSV-B04 · csv.DictWriter

Write CLAIMS with `csv.DictWriter` using `fieldnames=list(CLAIMS[0])` and `writeheader()`.

### CSV-B05 · csv.DictReader

Read the claims CSV with `csv.DictReader` and print `claim_id` and `status` from each row.

### CSV-B06 · Values are strings

Show that every value read by `csv` is a string: read the `billed` column and print its type, then convert to float and sum.

### CSV-B07 · Writing specific columns

Write only `name` and `insurance` from PATIENTS using DictWriter with `extrasaction="ignore"`.

### CSV-B08 · Quoting

Write a row containing a comma and a quote (`'Lopez, Maria'`, `'said "ok"'`) and show how csv quotes it automatically.

### CSV-B09 · Delimiters

Write and read a pipe-delimited file (`delimiter="|"`) of encounters (id, date, type).

### CSV-B10 · csv.reader

Count the rows (excluding the header) of the claims CSV with `sum(1 for _ in reader)`.

### CSV-B11 · None values

Write PATIENTS with DictWriter and show how `None` emails are written (empty strings). Read them back and convert `""` to None.

### CSV-B12 · Tab-separated

Write VITALS to a TSV file using `csv.writer(f, dialect="excel-tab")` and print the first two lines.

### CSV-B13 · csv.DictReader

Read the patients CSV into a dict keyed by patient_id (as int).

### CSV-B14 · Header handling

Read a CSV without a header by giving `fieldnames` to DictReader.

### CSV-B15 · Writing specific columns

Write the encounter ids and charges only for Closed encounters to `closed.csv`.

## Intermediate

### CSV-I01 · Type conversion

Read the claims CSV back into dicts with correct types (`billed`/`paid` float) using a converter dict `{column: function}`.

### CSV-I02 · Aggregation

Read the encounters CSV and compute total charge per encounter type (treat empty charge as 0); write the summary to `summary.csv`.

### CSV-I03 · Joining CSV files

Write patients.csv and encounters.csv, then read both and write `visits.csv` with columns encounter_id, date, patient name.

### CSV-I04 · Filtering

Copy only Denied and Pending claims from `claims.csv` to `followup.csv` streaming row by row (never loading the whole file).

### CSV-I05 · Dialects and sniffing

Use `csv.Sniffer` to detect the delimiter and header of an unknown file (`;`-separated), then read it.

### CSV-I06 · Bad rows

Read a CSV with some bad rows (wrong column count, non-numeric amounts). Collect good rows and report errors with line numbers
(`reader.line_num`).

### CSV-I07 · Writing specific columns

Export a "billing view" of CLAIMS with renamed and computed columns: `Claim`, `Payer`, `Balance` (billed - paid), using DictWriter.

### CSV-I08 · Quoting options

Write the same rows with `QUOTE_MINIMAL`, `QUOTE_ALL` and `QUOTE_NONNUMERIC` and compare the output. Read the NONNUMERIC file back and
show numbers become floats automatically.

### CSV-I09 · Multi-line fields

Write a clinical note containing newlines into a CSV cell and read it back intact (show the raw file has quotes around the cell).

### CSV-I10 · In-memory CSV

Build a CSV string in memory with `io.StringIO` (e.g. for an HTTP response) and parse a CSV string from an API without files.

### CSV-I11 · Excel compatibility

Write a CSV that Excel opens correctly with accented names by using `encoding="utf-8-sig"` (BOM). Show the first bytes of the file.

### CSV-I12 · Sorting CSV

Read encounters CSV, sort rows by charge descending (empty last) and write `sorted.csv`.

### CSV-I13 · Custom dialect

Register a custom dialect `"hl7ish"` (delimiter `|`, quotechar `'`, line terminator `\n`) and use it for writing and reading.

### CSV-I14 · Pivot to CSV

Write a pivot CSV with patients as rows and encounter types as columns (count of encounters), filling 0 where none.

### CSV-I15 · Appending rows

Append new rows to an existing CSV without duplicating the header: write the header only if the file is new/empty.

## Advanced

### CSV-A01 · Large file processing

Generate a 100,000-row encounters CSV, then compute per-month totals in one streaming pass with constant memory, and the top 3 most
expensive encounters with `heapq.nlargest` on the stream.

### CSV-A02 · Schema-driven parsing

Write `read_typed(path, schema)` where schema maps columns to `(type, required)`; return typed rows and a list of errors
`(line, column, message)`. Handle missing required values, bad numbers, bad ISO dates and unexpected columns.

### CSV-A03 · Deduplication and merge

Merge two CSV exports of patients from different systems keyed by (normalised name, dob): prefer non-empty values from the newer system,
report conflicts where both have different non-empty values. Write `merged.csv`.

### CSV-A04 · Splitting files

Split a large CSV into chunks of N rows each (`part_001.csv`, ...), every chunk with the header. Then verify that concatenating the
parts reproduces the original rows.

### CSV-A05 · CSV injection

Protect exports against CSV/formula injection: cells starting with `=`, `+`, `-`, `@` can execute in spreadsheets. Write
`safe_cell(value)` that prefixes such strings with `'` (but leaves negative NUMBERS alone) and export a malicious note safely.

### CSV-A06 · Streaming transform

Write a reusable streaming transform `transform_csv(src, dst, mapping)` where mapping is `{out_col: function(row) -> value}`; use it to
produce an anonymised patient file (hashed id, birth year only, state). Use `hashlib.sha256` with a salt.

### CSV-A07 · Reconciliation

Reconcile a payer remittance CSV against our CLAIMS: report claims paid with a different amount, claims missing from the remittance,
and unknown claim ids in the remittance. Write a reconciliation report CSV.

### CSV-A08 · Wide to long

Convert a wide CSV (one row per patient, columns `bp_jan, bp_feb, bp_mar`) to a long CSV (`patient, month, bp`) and back again, checking
the round trip.

### CSV-A09 · Performance

Compare reading 100,000 rows with `csv.reader` vs `csv.DictReader` vs naive `line.split(",")` (which breaks on quoted commas). Time them
and show the naive split gives wrong column counts on a quoted row.

### CSV-A10 · Validation report

Validate an uploaded claims CSV and produce an Excel-friendly error report CSV listing row number, column, value and rule broken for
rules: claim_id format `C-dddd`, payer in known list, billed > 0, paid <= billed, status in known statuses.

### CSV-A11 · Generic writer

Write `write_csv(path, records)` that accepts a list of dicts with DIFFERENT keys (union of all keys, first-seen order), formats dates
and floats consistently (`YYYY-MM-DD`, 2 decimals) and writes None as empty. Test with mixed records.

### CSV-A12 · Compressed CSV

Write and read a gzip-compressed CSV (`gzip.open(..., "wt", newline="")`) of 10,000 vitals rows and compare file sizes with the
uncompressed version.

### CSV-A13 · Change detection

Compare yesterday's and today's patient export CSVs (keyed by patient_id) and write a change log CSV with `added`, `removed`, and
`changed` rows listing which columns changed.

### CSV-A14 · Loading into a database

Bulk-load the encounters CSV into an in-memory SQLite table with `executemany` (empty charge -> NULL), then query total charge per type
with SQL and compare with the Python totals.

### CSV-A15 · Report generation

Generate a monthly billing report CSV with a header block (title and generated date as comment lines starting with `#`), the data rows,
and a totals row. Then read it back while skipping comment lines (filter the file iterator before giving it to csv).

## Expert

Expert questions are job-ready challenges: each one combines several ideas, has traps in the data and ends with **acceptance checks**. Paste the checks under your answer and run it: if every `assert` passes, your answer is correct.

### CSV-E01 · csv.reader (dialects, quoting and embedded newlines)

A partner sends a semicolon-separated file with a UTF-8 BOM, quoted fields that contain `;`, doubled quotes and a
**newline inside a quoted note**. Write the file exactly as below, then read it with `csv.Sniffer` to detect the
dialect, `encoding="utf-8-sig"` to drop the BOM and `newline=""` so the embedded newline survives. Return a list of
dicts with `billed` as float (comma decimal separator!).

```python
raw = ('\ufeffclaim_id;payer;billed;note\r\n'
       'C-5001;Medicare;180,00;"ok"\r\n'
       'C-5003;Cigna;1250,50;"denied; resubmit ""code 97"""\r\n'
       'C-5005;Medicaid;8900,00;"line one\r\nline two"\r\n')
Path("partner.csv").write_bytes(raw.encode("utf-8"))
```

Acceptance checks:

```python
rows = read_partner("partner.csv")
assert list(rows[0]) == ["claim_id", "payer", "billed", "note"]
assert rows[1] == {"claim_id": "C-5003", "payer": "Cigna", "billed": 1250.5, "note": 'denied; resubmit "code 97"'}
assert rows[2]["note"] == "line one\r\nline two" and len(rows) == 3
```

### CSV-E02 · csv.DictWriter (CSV injection and Excel safety)

Values that start with `=`, `+`, `-`, `@`, tab or carriage return are executed as formulas when a CSV is opened in
Excel ("CSV injection"). Write `safe_export(rows, path, fields)` with `csv.DictWriter` that prefixes such **text**
values with a single quote, leaves real numbers (including negative numbers) alone, writes `None` as an empty cell,
quotes every non-numeric field (`QUOTE_NONNUMERIC`) and uses `utf-8-sig` so Excel shows accents correctly.

Acceptance checks:

```python
from pathlib import Path
rows = [{"name": "=HYPERLINK(\"http://x\")", "balance": -20.5, "note": "@SUM(A1)", "city": "São Paulo"},
        {"name": "Maria Lopez", "balance": None, "note": "-ok", "city": "Austin"}]
safe_export(rows, "out.csv", ["name", "balance", "note", "city"])
text = Path("out.csv").read_text(encoding="utf-8-sig")
assert text.splitlines()[1] == '"\'=HYPERLINK(""http://x"")",-20.5,"\'@SUM(A1)","São Paulo"'
assert text.splitlines()[2] == '"Maria Lopez","","\'-ok","Austin"'
assert Path("out.csv").read_bytes()[:3] == b"\xef\xbb\xbf"
```

### CSV-E03 · csv.DictReader (joining two files and streaming aggregation)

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
```

### CSV-E04 · csv.writer (splitting a file by key and size)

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
```

### CSV-E05 · Writing specific columns (schema mapping)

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
```
