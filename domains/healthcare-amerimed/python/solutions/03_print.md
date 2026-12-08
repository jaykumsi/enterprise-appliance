# 03 · Python Print — instructor solutions

[Instructor index](README.md) · [Student questions](../questions/03_print.md) · Source: [03_print.py](03_print.py)

Reference answers only: any answer that produces the same result is acceptable. Output shown is from an actual run against `amerimed.py`.

## Beginner

### PRINT-B01 · Basic variations

Print `Welcome to AmeriMed Healthcare` and, on the next line, `Patient check-in is open`.

```python
print("Welcome to AmeriMed Healthcare")
print("Patient check-in is open")
```

Output:

```text
Welcome to AmeriMed Healthcare
Patient check-in is open
```

### PRINT-B02 · Basic variations

Print the three wards `ICU`, `ER`, `Pediatrics` in one `print` call separated by ` | `.

```python
print("ICU", "ER", "Pediatrics", sep=" | ")
```

Output:

```text
ICU | ER | Pediatrics
```

### PRINT-B03 · Basic variations

Print `Loading patient records` followed by three dots on the same line, using `end=""` in a loop.

```python
print("Loading patient records", end="")
for _ in range(3):
    print(".", end="")
print()
```

Output:

```text
Loading patient records...
```

### PRINT-B04 · Basic variations

Print a blank line between two messages using an empty `print()`, then print a line with a tab (`\t`) between
`Name` and `Maria Lopez`.

```python
print("Shift report")
print()
print("Name\tMaria Lopez")
```

Output:

```text
Shift report

Name	Maria Lopez
```

### PRINT-B05 · Variables and numerics

Store `patient = "James Carter"` and `age = 65`. Print `James Carter is 65 years old` using commas in `print`.

```python
patient, age = "James Carter", 65
print(patient, "is", age, "years old")
```

Output:

```text
James Carter is 65 years old
```

### PRINT-B06 · String format

Print the same sentence as above using an f-string.

```python
patient, age = "James Carter", 65
print(f"{patient} is {age} years old")
```

Output:

```text
James Carter is 65 years old
```

### PRINT-B07 · String format

Print `Encounter 1002 charge: $5400.00` using `str.format()` with the charge formatted to 2 decimals.

```python
print("Encounter {} charge: ${:.2f}".format(1002, 5400))
```

Output:

```text
Encounter 1002 charge: $5400.00
```

### PRINT-B08 · C-language style

Print `Patient 101 has temperature 98.6F` using `%` formatting (`%d` and `%.1f`).

```python
print("Patient %d has temperature %.1fF" % (101, 98.6))
```

Output:

```text
Patient 101 has temperature 98.6F
```

### PRINT-B09 · Variables and numerics

Print `12_500_000` with comma separators and the average 4.6666 rounded to 2 decimals.

```python
print(f"{12_500_000:,}", f"{4.6666:.2f}")
```

Output:

```text
12,500,000 4.67
```

### PRINT-B10 · ASCII and Unicode

Print the Unicode heart `\u2764` and the degree sign `\u00b0` in the text `Temp: 98.6°F ❤`.

```python
print("Temp: 98.6°F ❤")
```

Output:

```text
Temp: 98.6°F ❤
```

### PRINT-B11 · ASCII and Unicode

Print the ASCII code of `"A"` with `ord()` and the character for code 77 with `chr()`.

```python
print(ord("A"), chr(77))
```

Output:

```text
65 M
```

### PRINT-B12 · Basic variations

Print a quote inside a string: `Dr. Reed said "rest for 2 days"` and `It's a follow-up visit`.

```python
print('Dr. Reed said "rest for 2 days"')
print("It's a follow-up visit")
```

Output:

```text
Dr. Reed said "rest for 2 days"
It's a follow-up visit
```

### PRINT-B13 · Basic variations

Print a multi-line discharge note using a triple-quoted string with three lines.

```python
print("""Discharge note:
- Take Lisinopril 10 mg daily
- Follow up in 2 weeks""")
```

Output:

```text
Discharge note:
- Take Lisinopril 10 mg daily
- Follow up in 2 weeks
```

### PRINT-B14 · Variables and numerics

Print every patient name from `PATIENTS`, one per line.

```python
from amerimed import PATIENTS
for p in PATIENTS:
    print(p["name"])
```

Output:

```text
Maria Lopez
James Carter
Aisha Khan
Robert Chen
Emily Davis
David Wilson
Sofia Rossi
Michael Brown
```

### PRINT-B15 · String format

Print a line of 40 `=` characters, then the title `DAILY CENSUS` centred in 40 characters, then another line of `=`.

```python
print("=" * 40)
print(f"{'DAILY CENSUS':^40}")
print("=" * 40)
```

Output:

```text
========================================
              DAILY CENSUS              
========================================
```

## Intermediate

### PRINT-I01 · String format

Print a table of `PATIENTS` with columns ID (width 4), Name (left, width 16), State (centre, width 5) and Insurance (right,
width 10). Include a header row.

```python
from amerimed import PATIENTS
print(f"{'ID':<4} {'Name':<16} {'State':^5} {'Insurance':>10}")
for p in PATIENTS:
    print(f"{p['patient_id']:<4} {p['name']:<16} {p['state']:^5} {p['insurance']:>10}")
```

Output:

```text
ID   Name             State  Insurance
101  Maria Lopez       TX     Medicare
102  James Carter      NY        Aetna
103  Aisha Khan        IL        Cigna
104  Robert Chen       CA     Medicaid
105  Emily Davis       TX        Aetna
106  David Wilson      FL     Medicare
107  Sofia Rossi       CA        Cigna
108  Michael Brown     NY     Self-Pay
```

### PRINT-I02 · C-language style

Print the claims table (`claim_id`, `billed`, `paid`) with `%` formatting: `%-8s %10.2f %10.2f`.

```python
from amerimed import CLAIMS
for c in CLAIMS:
    print("%-8s %10.2f %10.2f" % (c["claim_id"], c["billed"], c["paid"]))
```

Output:

```text
C-5001       180.00     144.00
C-5002      5400.00    4860.00
C-5003      1250.50       0.00
C-5004       320.00     256.00
C-5005      8900.00       0.00
C-5006       150.00     120.00
C-5007      2100.00    1680.00
C-5008       980.00       0.00
```

### PRINT-I03 · String format

Use named placeholders in `str.format` with a dict: print `Maria Lopez (TX) - Medicare` from `PATIENTS[0]` using
`"{name} ({state}) - {insurance}".format(**p)`.

```python
from amerimed import PATIENTS
print("{name} ({state}) - {insurance}".format(**PATIENTS[0]))
```

Output:

```text
Maria Lopez (TX) - Medicare
```

### PRINT-I04 · Basic variations

Print an error message to standard error using `file=sys.stderr`, and a normal message to standard output.

```python
import sys
print("Patient 999 not found", file=sys.stderr)
print("Lookup finished")
```

Output:

```text
Patient 999 not found
Lookup finished
```

### PRINT-I05 · Basic variations

Write the list of drug names from `PRESCRIPTIONS` to a file `drugs.txt` using `print(..., file=f)`, then read the file
back and print its content.

```python
from amerimed import PRESCRIPTIONS
with open("drugs.txt", "w") as f:
    for rx in PRESCRIPTIONS:
        print(rx["drug"], file=f)
print(open("drugs.txt").read(), end="")
```

Output:

```text
Metformin
Atorvastatin
Lisinopril
Ibuprofen
Warfarin
Amoxicillin
Lisinopril
```

### PRINT-I06 · Variables and numerics

Print the collection rate for each claim (`paid / billed`) as a percentage with 1 decimal, e.g. `C-5001 80.0%`.

```python
from amerimed import CLAIMS
for c in CLAIMS:
    print(f"{c['claim_id']} {c['paid'] / c['billed']:.1%}")
```

Output:

```text
C-5001 80.0%
C-5002 90.0%
C-5003 0.0%
C-5004 80.0%
C-5005 0.0%
C-5006 80.0%
C-5007 80.0%
C-5008 0.0%
```

### PRINT-I07 · String format

Pad patient ids with zeros to 6 digits (`000101`) and print them in hex with the `0x` prefix.

```python
from amerimed import PATIENTS
for p in PATIENTS:
    print(f"{p['patient_id']:06d} {p['patient_id']:#x}")
```

Output:

```text
000101 0x65
000102 0x66
000103 0x67
000104 0x68
000105 0x69
000106 0x6a
000107 0x6b
000108 0x6c
```

### PRINT-I08 · Basic variations

Unpack a list into `print` with `*`: print all ward names from `["ICU", "ER", "Ortho"]` separated by commas, and print
the sorted states of all patients (unique) the same way.

```python
from amerimed import PATIENTS
print(*["ICU", "ER", "Ortho"], sep=", ")
print(*sorted({p["state"] for p in PATIENTS}), sep=", ")
```

Output:

```text
ICU, ER, Ortho
CA, FL, IL, NY, TX
```

### PRINT-I09 · ASCII and Unicode

Print the characters for Unicode code points 9877 to 9879 (`\u2695` is the medical staff symbol), and print the name of
each with `unicodedata.name`.

```python
import unicodedata
for cp in range(9877, 9880):
    ch = chr(cp)
    print(cp, ch, unicodedata.name(ch, "?"))
```

Output:

```text
9877 ⚕ STAFF OF AESCULAPIUS
9878 ⚖ SCALES
9879 ⚗ ALEMBIC
```

### PRINT-I10 · String format

Use f-string `=` and `!r` to debug-print `name`, `email` and `charge` for patient 104 (whose email is None).

```python
from amerimed import PATIENTS
p = next(x for x in PATIENTS if x["patient_id"] == 104)
name, email = p["name"], p["email"]
print(f"{name=!r}, {email=}")
```

Output:

```text
name='Robert Chen', email=None
```

### PRINT-I11 · Variables and numerics

Print a simple progress bar for beds used: `used = 187`, `total = 250`. Show `[#######...] 74.8%` using 20 characters.

```python
used, total = 187, 250
filled = round(used / total * 20)
print(f"[{'#' * filled}{'.' * (20 - filled)}] {used / total:.1%}")
```

Output:

```text
[###############.....] 74.8%
```

### PRINT-I12 · String format

Use a nested format spec: the column width is stored in `w = 18`. Print each provider name right-aligned to width `w`
using `f"{name:>{w}}"`.

```python
from amerimed import PROVIDERS
w = 18
for p in PROVIDERS:
    print(f"|{p['name']:>{w}}|")
```

Output:

```text
|    Dr. Priya Nair|
|   Dr. Thomas Reed|
|     Dr. Laura Kim|
|  Dr. Samuel Ortiz|
```

### PRINT-I13 · Basic variations

Print the same output with `flush=True`, and explain in a comment when flushing matters (long jobs, logs piped to a file).

```python
print("Nightly billing job started", flush=True)
```

Output:

```text
Nightly billing job started
```

### PRINT-I14 · C-language style

Use `%` formatting with a dict: `"%(name)s is insured by %(insurance)s" % patient` for every patient.

```python
from amerimed import PATIENTS
for p in PATIENTS:
    print("%(name)s is insured by %(insurance)s" % p)
```

Output:

```text
Maria Lopez is insured by Medicare
James Carter is insured by Aetna
Aisha Khan is insured by Cigna
Robert Chen is insured by Medicaid
Emily Davis is insured by Aetna
David Wilson is insured by Medicare
Sofia Rossi is insured by Cigna
Michael Brown is insured by Self-Pay
```

### PRINT-I15 · Variables and numerics

Print the total, minimum and maximum charges of `ENCOUNTERS` (ignore None) with thousands separators and 2 decimals,
aligned in a labelled block.

```python
from amerimed import ENCOUNTERS
charges = [e["charge"] for e in ENCOUNTERS if e["charge"] is not None]
for label, v in (("Total", sum(charges)), ("Min", min(charges)), ("Max", max(charges))):
    print(f"{label:<6}{v:>12,.2f}")
```

Output:

```text
Total    19,490.50
Min         150.00
Max       8,900.00
```

## Advanced

### PRINT-A01 · String format

Write `print_table(rows, columns)` that computes each column's width from the data, right-aligns numbers and left-aligns
text, and draws a header separator. Use it to print `CLAIMS` (claim_id, payer, billed, paid, status).

```python
from amerimed import CLAIMS

def print_table(rows, columns):
    def fmt(v):
        return f"{v:,.2f}" if isinstance(v, float) else str(v)
    width = {c: max(len(c), *(len(fmt(r[c])) for r in rows)) for c in columns}
    num = {c: all(isinstance(r[c], (int, float)) for r in rows) for c in columns}
    print("  ".join(f"{c:>{width[c]}}" if num[c] else f"{c:<{width[c]}}" for c in columns))
    print("  ".join("-" * width[c] for c in columns))
    for r in rows:
        print("  ".join(f"{fmt(r[c]):>{width[c]}}" if num[c] else f"{fmt(r[c]):<{width[c]}}" for c in columns))

print_table(CLAIMS, ["claim_id", "payer", "billed", "paid", "status"])
```

Output:

```text
claim_id  payer       billed      paid  status 
--------  --------  --------  --------  -------
C-5001    Medicare    180.00    144.00  Paid   
C-5002    Aetna     5,400.00  4,860.00  Paid   
C-5003    Cigna     1,250.50      0.00  Denied 
C-5004    Medicare    320.00    256.00  Paid   
C-5005    Medicaid  8,900.00      0.00  Pending
C-5006    Aetna       150.00    120.00  Paid   
C-5007    Medicare  2,100.00  1,680.00  Paid   
C-5008    Aetna       980.00      0.00  Denied
```

### PRINT-A02 · Basic variations

Capture what a function prints using `contextlib.redirect_stdout` and `io.StringIO`, then count the lines it printed.
Use a function that prints every Open encounter.

```python
import contextlib
import io
from amerimed import ENCOUNTERS

def report():
    for e in ENCOUNTERS:
        if e["status"] == "Open":
            print(e["encounter_id"], e["type"])

buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    report()
print("captured lines:", len(buf.getvalue().splitlines()))
print(buf.getvalue(), end="")
```

Output:

```text
captured lines: 3
1005 Inpatient
1008 Outpatient
1010 Outpatient
```

### PRINT-A03 · String format

Create a custom class `Money` with `__format__` so that `f"{Money(5400):usd}"` prints `$5,400.00` and
`f"{Money(5400):k}"` prints `$5.4K`. Print the paid amount for every Paid claim with both formats.

```python
from amerimed import CLAIMS

class Money:
    def __init__(self, amount):
        self.amount = amount

    def __format__(self, spec):
        if spec == "k":
            return f"${self.amount / 1000:.1f}K"
        return f"${self.amount:,.2f}"

for c in CLAIMS:
    if c["status"] == "Paid":
        m = Money(c["paid"])
        print(f"{c['claim_id']}: {m:usd} ({m:k})")
```

Output:

```text
C-5001: $144.00 ($0.1K)
C-5002: $4,860.00 ($4.9K)
C-5004: $256.00 ($0.3K)
C-5006: $120.00 ($0.1K)
C-5007: $1,680.00 ($1.7K)
```

### PRINT-A04 · ASCII and Unicode

Names with accents have different lengths depending on normalisation. Show that `"José"` written with a combining accent
(`"Jose\u0301"`) prints the same as `"Jos\u00e9"` but is not equal; fix it with `unicodedata.normalize("NFC", ...)`.

```python
import unicodedata
a, b = "José", "José"
print(a, b, a == b, len(a), len(b))
print(unicodedata.normalize("NFC", a) == b)
```

Output:

```text
José José False 5 4
True
```

### PRINT-A05 · Variables and numerics

Print a text histogram of encounter counts per type (Outpatient, Inpatient, Emergency) using `█` blocks, with the labels
aligned and the counts at the end of each bar.

```python
from collections import Counter
from amerimed import ENCOUNTERS
counts = Counter(e["type"] for e in ENCOUNTERS)
width = max(map(len, counts))
for kind, n in counts.most_common():
    print(f"{kind:<{width}} {'█' * n} {n}")
```

Output:

```text
Outpatient █████ 5
Emergency  ███ 3
Inpatient  ██ 2
```

### PRINT-A06 · Basic variations

Write a `tee_print(*args, **kwargs)` helper that prints to the console AND appends the same line to `audit.log`. Use it
three times, then print the log file's content.

```python
def tee_print(*args, **kwargs):
    print(*args, **kwargs)
    with open("audit.log", "a", encoding="utf-8") as f:
        print(*args, **kwargs, file=f)

tee_print("User nurse01 opened chart", 101)
tee_print("User nurse01 updated vitals", 101)
tee_print("User dr_reed signed note", 101, sep=" | ")
print("--- audit.log ---")
print(open("audit.log", encoding="utf-8").read(), end="")
```

Output:

```text
User nurse01 opened chart 101
User nurse01 updated vitals 101
User dr_reed signed note | 101
--- audit.log ---
User nurse01 opened chart 101
User nurse01 updated vitals 101
User dr_reed signed note | 101
```

### PRINT-A07 · String format

Mask sensitive data when printing: show phone numbers as `***-***-0101` and emails as `m***@example.com`. Print a masked
contact line for every patient, handling None values.

```python
from amerimed import PATIENTS

def mask_phone(p):
    return "***-***-" + p[-4:] if p else "(none)"

def mask_email(e):
    if not e:
        return "(none)"
    user, domain = e.split("@")
    return f"{user[0]}***@{domain}"

for p in PATIENTS:
    print(f"{p['patient_id']} {mask_phone(p['phone']):14} {mask_email(p['email'])}")
```

Output:

```text
101 ***-***-0101   m***@example.com
102 ***-***-0102   j***@example.com
103 ***-***-0103   a***@example.com
104 ***-***-0104   (none)
105 ***-***-0105   e***@example.com
106 (none)         d***@example.com
107 ***-***-0107   s***@example.com
108 ***-***-0108   m***@example.com
```

### PRINT-A08 · C-language style

Compare the three formatting styles (`%`, `str.format`, f-string) on the same claim line, and time each with `timeit`
(10,000 runs). Print the results and which one was fastest.

```python
import timeit
cid, billed = "C-5002", 5400.0
styles = {
    "%": lambda: "%s %.2f" % (cid, billed),
    "format": lambda: "{} {:.2f}".format(cid, billed),
    "f-string": lambda: f"{cid} {billed:.2f}",
}
print({k: f() for k, f in styles.items()})
times = {k: timeit.timeit(f, number=10_000) for k, f in styles.items()}
print("fastest:", min(times, key=times.get))
```

Output:

```text
{'%': 'C-5002 5400.00', 'format': 'C-5002 5400.00', 'f-string': 'C-5002 5400.00'}
fastest: f-string
```

### PRINT-A09 · Variables and numerics

Print a monthly revenue report from `ENCOUNTERS`: one row per month (`2024-01`...), the number of encounters and the
total charge, plus a TOTAL row. Treat None charges as 0 and align all numbers.

```python
from amerimed import ENCOUNTERS
months = {}
for e in ENCOUNTERS:
    m = months.setdefault(e["date"][:7], [0, 0.0])
    m[0] += 1
    m[1] += e["charge"] or 0
print(f"{'Month':<8}{'Visits':>7}{'Charges':>12}")
for month, (n, total) in sorted(months.items()):
    print(f"{month:<8}{n:>7}{total:>12,.2f}")
print(f"{'TOTAL':<8}{sum(v[0] for v in months.values()):>7}{sum(v[1] for v in months.values()):>12,.2f}")
```

Output:

```text
Month    Visits     Charges
2024-01       3    6,830.50
2024-02       3    9,370.00
2024-03       4    3,290.00
TOTAL        10   19,490.50
```

### PRINT-A10 · ASCII and Unicode

Write `box(text)` that prints `text` inside a box drawn with Unicode box characters (`┌ ─ ┐ │ └ ┘`), supporting multiple
lines. Use it for a 3-line patient banner.

```python
def box(text):
    lines = text.splitlines()
    w = max(map(len, lines))
    print("┌" + "─" * (w + 2) + "┐")
    for line in lines:
        print(f"│ {line:<{w}} │")
    print("└" + "─" * (w + 2) + "┘")

box("Maria Lopez (101)\nDOB 1984-03-12\nAllergies: Latex")
```

Output:

```text
┌───────────────────┐
│ Maria Lopez (101) │
│ DOB 1984-03-12    │
│ Allergies: Latex  │
└───────────────────┘
```

### PRINT-A11 · Basic variations

Use `pprint.pprint` with `width=60` and `sort_dicts=False` to print the first two `PATIENTS` records, and compare with a
`json.dumps(..., indent=2)` print.

```python
import json
from pprint import pprint
from amerimed import PATIENTS
pprint(PATIENTS[:1], width=60, sort_dicts=False)
print(json.dumps(PATIENTS[1], indent=2))
```

Output:

```text
[{'patient_id': 101,
  'name': 'Maria Lopez',
  'dob': '1984-03-12',
  'gender': 'F',
  'state': 'TX',
  'region': 'South',
  'insurance': 'Medicare',
  'phone': '512-555-0101',
  'email': 'maria.lopez@example.com'}]
{
  "patient_id": 102,
  "name": "James Carter",
  "dob": "1959-11-02",
  "gender": "M",
  "state": "NY",
  "region": "North",
  "insurance": "Aetna",
  "phone": "212-555-0102",
  "email": "jcarter@example.com"
}
```

### PRINT-A12 · String format

Use `string.Template` to fill an appointment reminder for each Open encounter:
`"Hello $name, your $type visit on $date is still open."` Use `safe_substitute` so a missing key does not crash.

```python
from string import Template
from amerimed import ENCOUNTERS, PATIENTS
names = {p["patient_id"]: p["name"] for p in PATIENTS}
tpl = Template("Hello $name, your $type visit on $date is still open. Ref $ref")
for e in ENCOUNTERS:
    if e["status"] == "Open":
        print(tpl.safe_substitute(e, name=names[e["patient_id"]]))
```

Output:

```text
Hello Robert Chen, your Inpatient visit on 2024-02-11 is still open. Ref $ref
Hello Sofia Rossi, your Outpatient visit on 2024-03-07 is still open. Ref $ref
Hello Aisha Khan, your Outpatient visit on 2024-03-25 is still open. Ref $ref
```

### PRINT-A13 · Basic variations

Write a `Spinner`-like status line that rewrites itself in place using `\r` (carriage return) for 5 steps
("Processing claim 1/5" ... "5/5"), then prints "done" on a new line. (`end=""` and `flush=True`.)

```python
total = 5
for i in range(1, total + 1):
    print(f"\rProcessing claim {i}/{total}", end="", flush=True)
print("\ndone")
```

Output:

```text

Processing claim 1/5
Processing claim 2/5
Processing claim 3/5
Processing claim 4/5
Processing claim 5/5
done
```

### PRINT-A14 · ASCII and Unicode

Print the patient names with `ascii()` and with `repr()` for `["Zoë", "José", "Maria"]`, then strip accents to plain
ASCII with `unicodedata.normalize("NFKD")` and `encode("ascii", "ignore")`.

```python
import unicodedata
for n in ["Zoë", "José", "Maria"]:
    plain = unicodedata.normalize("NFKD", n).encode("ascii", "ignore").decode()
    print(repr(n), ascii(n), plain)
```

Output:

```text
'Zoë' 'Zo\xeb' Zoe
'José' 'Jos\xe9' Jose
'Maria' 'Maria' Maria
```

### PRINT-A15 · Variables and numerics

Print a vitals card for every patient in `VITALS`, flagging values: systolic >= 140 -> `HIGH`, heart_rate > 100 -> `TACHY`,
temp >= 100.4 -> `FEVER`, None -> `n/a`. Align columns and show flags at the end of the row.

```python
from amerimed import VITALS
print(f"{'PID':<5}{'Date':<12}{'BP':>8}{'HR':>5}{'Temp':>7}  Flags")
for v in VITALS:
    flags = []
    if v["systolic"] >= 140:
        flags.append("HIGH")
    if v["heart_rate"] is not None and v["heart_rate"] > 100:
        flags.append("TACHY")
    if v["temp_f"] >= 100.4:
        flags.append("FEVER")
    hr = "n/a" if v["heart_rate"] is None else v["heart_rate"]
    bp = f"{v['systolic']}/{v['diastolic']}"
    print(f"{v['patient_id']:<5}{v['date']:<12}{bp:>8}{hr:>5}{v['temp_f']:>7.1f}  {' '.join(flags)}")
```

Output:

```text
PID  Date              BP   HR   Temp  Flags
101  2024-01-05    128/82   72   98.6  
102  2024-01-09    152/95   88   99.1  HIGH
103  2024-01-15    118/76  104  101.3  TACHY FEVER
101  2024-02-02    135/85   70   98.4  
104  2024-02-11    141/90   79   98.9  HIGH
105  2024-02-20    110/70  n/a   98.2  
106  2024-03-01   165/100   96   99.8  HIGH
107  2024-03-07    122/80   66   98.7
```

## Expert

### PRINT-E01 · Printing variables and numerics

Write `print_table(rows, columns, file)` that prints a fixed-width text table: each column is as wide as its longest
value or header, text is left-aligned, numbers are right-aligned with 2 decimals for floats and thousands separators,
`None` prints as `-`, and a dashed rule sits under the header. Columns are separated by two spaces and lines have no
trailing spaces. Print the encounter id, type and charge of all ENCOUNTERS into an `io.StringIO`.

Acceptance checks:

```python
import io
from amerimed import ENCOUNTERS
buf = io.StringIO()
print_table(ENCOUNTERS, ["encounter_id", "type", "charge"], buf)
lines = buf.getvalue().splitlines()
assert lines[0] == "encounter_id  type          charge"
assert lines[1] == "------------  ----------  --------"
assert lines[3] == "        1002  Inpatient   5,400.00"
assert lines[-1] == "        1010  Outpatient         -"
assert len(lines) == 12 and all(not l.endswith(" ") for l in lines)
```

```python
import io
from amerimed import ENCOUNTERS

def cell(v):
    if v is None:
        return "-"
    if isinstance(v, float):
        return f"{v:,.2f}"
    if isinstance(v, int):
        return f"{v:,}" if abs(v) >= 10_000 else str(v)
    return str(v)

def print_table(rows, columns, file):
    cells = [[cell(r.get(c)) for c in columns] for r in rows]
    numeric = [all(isinstance(r.get(c), (int, float)) or r.get(c) is None for r in rows) for c in columns]
    widths = [max(len(c), *(len(row[i]) for row in cells)) for i, c in enumerate(columns)]

    def line(values):
        parts = [v.rjust(w) if num else v.ljust(w) for v, w, num in zip(values, widths, numeric)]
        print("  ".join(parts).rstrip(), file=file)

    line(columns)
    print("  ".join("-" * w for w in widths), file=file)
    for row in cells:
        line(row)

buf = io.StringIO()
print_table(ENCOUNTERS, ["encounter_id", "type", "charge"], buf)
lines = buf.getvalue().splitlines()
assert lines[0] == "encounter_id  type          charge"
assert lines[1] == "------------  ----------  --------"
assert lines[3] == "        1002  Inpatient   5,400.00"
assert lines[-1] == "        1010  Outpatient         -"
assert len(lines) == 12 and all(not l.endswith(" ") for l in lines)
print(buf.getvalue(), end="")
```

Output:

```text
encounter_id  type          charge
------------  ----------  --------
        1001  Outpatient    180.00
        1002  Inpatient   5,400.00
        1003  Emergency   1,250.50
        1004  Outpatient    320.00
        1005  Inpatient   8,900.00
        1006  Outpatient    150.00
        1007  Emergency   2,100.00
        1008  Outpatient    210.00
        1009  Emergency     980.00
        1010  Outpatient         -
```

### PRINT-E02 · ASCII and Unicode

Print the provider -> patient tree below using box-drawing characters (`├── `, `└── `, `│   `). Build it from
ENCOUNTERS and PROVIDERS: providers sorted by id, under each the distinct patient names it saw (sorted), and under each
patient the encounter dates. Write `render_tree(tree)` for any nested dict whose leaves are lists, returning the text.
Also return an ASCII-safe copy where non-ASCII characters are replaced (`str.encode(..., "replace")`).

Acceptance checks:

```python
text, safe = render_tree(build_tree())
lines = text.splitlines()
assert lines[0] == "AmeriMed Healthcare"
assert lines[1] == "├── Dr. Priya Nair"
assert lines[2] == "│   ├── David Wilson"
assert lines[3] == "│   │   └── 2024-03-01"
assert lines[-1] == "        └── 2024-02-11"
assert safe.splitlines()[1] == "??? Dr. Priya Nair"
assert len(lines) == 1 + 4 + 10 + 10
```

```python
from amerimed import ENCOUNTERS, PATIENTS, PROVIDERS, HOSPITAL

def build_tree():
    names = {p["patient_id"]: p["name"] for p in PATIENTS}
    tree = {}
    for prov in sorted(PROVIDERS, key=lambda p: p["provider_id"]):
        seen = {}
        for e in ENCOUNTERS:
            if e["provider_id"] == prov["provider_id"]:
                seen.setdefault(names[e["patient_id"]], []).append(e["date"])
        tree[prov["name"]] = {n: sorted(seen[n]) for n in sorted(seen)}
    return {HOSPITAL: tree}

def render_tree(tree):
    out = []

    def walk(node, prefix):
        items = list(node.items()) if isinstance(node, dict) else [(leaf, None) for leaf in node]
        for i, (label, child) in enumerate(items):
            last = i == len(items) - 1
            out.append(prefix + ("└── " if last else "├── ") + str(label))
            if child is not None:
                walk(child, prefix + ("    " if last else "│   "))

    (root, children), = tree.items()
    out.append(root)
    walk(children, "")
    text = "\n".join(out)
    return text, text.encode("ascii", "replace").decode("ascii")

text, safe = render_tree(build_tree())
lines = text.splitlines()
assert lines[0] == "AmeriMed Healthcare"
assert lines[1] == "├── Dr. Priya Nair"
assert lines[2] == "│   ├── David Wilson"
assert lines[3] == "│   │   └── 2024-03-01"
assert lines[-1] == "        └── 2024-02-11"
assert safe.splitlines()[1] == "??? Dr. Priya Nair"
assert len(lines) == 1 + 4 + 10 + 10
print(text)
```

Output:

```text
AmeriMed Healthcare
├── Dr. Priya Nair
│   ├── David Wilson
│   │   └── 2024-03-01
│   ├── James Carter
│   │   └── 2024-01-09
│   └── Maria Lopez
│       └── 2024-02-02
├── Dr. Thomas Reed
│   ├── Aisha Khan
│   │   └── 2024-03-25
│   ├── Emily Davis
│   │   └── 2024-02-20
│   ├── Maria Lopez
│   │   └── 2024-01-05
│   └── Sofia Rossi
│       └── 2024-03-07
├── Dr. Laura Kim
│   ├── Aisha Khan
│   │   └── 2024-01-15
│   └── James Carter
│       └── 2024-03-18
└── Dr. Samuel Ortiz
    └── Robert Chen
        └── 2024-02-11
```

### PRINT-E03 · C-style % formatting and str.format

Claim letters are produced from a template stored in the database, so the format string is **data**. Write
`render(template, **values)` that supports `str.format` fields with format specs (`{paid:,.2f}`), and raises a
`KeyError` naming *all* missing fields at once (not just the first). Then write `render_percent(template, values)` doing
the same for a C-style template with named fields (`%(name)s`). Produce the letter for claim C-5002.

Acceptance checks:

```python
from amerimed import CLAIMS
t = "Claim {claim_id}: billed ${billed:,.2f}, paid ${paid:,.2f} ({rate:.0%})."
c = CLAIMS[1]
assert render(t, **c, rate=c["paid"] / c["billed"]) == "Claim C-5002: billed $5,400.00, paid $4,860.00 (90%)."
try:
    render("{a} {b} {c}", a=1); raise AssertionError
except KeyError as e:
    assert "b" in str(e) and "c" in str(e)
assert render_percent("%(payer)s: %(paid)08.2f", c) == "Aetna: 04860.00"
```

```python
import string
from amerimed import CLAIMS

def fields(template):
    return {name.split(".")[0].split("[")[0] for _, name, _, _ in string.Formatter().parse(template) if name}

def render(template, **values):
    missing = sorted(fields(template) - values.keys())
    if missing:
        raise KeyError(f"missing fields: {', '.join(missing)}")
    return template.format(**values)

def render_percent(template, values):
    import re
    missing = sorted(set(re.findall(r"%\((\w+)\)", template)) - values.keys())
    if missing:
        raise KeyError(f"missing fields: {', '.join(missing)}")
    return template % values

t = "Claim {claim_id}: billed ${billed:,.2f}, paid ${paid:,.2f} ({rate:.0%})."
c = CLAIMS[1]
assert render(t, **c, rate=c["paid"] / c["billed"]) == "Claim C-5002: billed $5,400.00, paid $4,860.00 (90%)."
try:
    render("{a} {b} {c}", a=1)
    raise AssertionError
except KeyError as e:
    assert "b" in str(e) and "c" in str(e)
    print(e)
assert render_percent("%(payer)s: %(paid)08.2f", c) == "Aetna: 04860.00"
print(render(t, **c, rate=c["paid"] / c["billed"]))
```

Output:

```text
'missing fields: b, c'
Claim C-5002: billed $5,400.00, paid $4,860.00 (90%).
```

### PRINT-E04 · Basic print variations (sep, end, file)

Write `progress(done, total, width=20, file=sys.stdout)` that prints a one-line progress bar like
`[########------------]  40% (4/10)` **without** a newline, starting with a carriage return (`\r`) so the next call
overwrites it, and prints the final newline only when `done == total`. Use only `print` with `end`, `sep`, `file`
and `flush=True`. Drive it over the 10 ENCOUNTERS into an `io.StringIO` and check what was written.

Acceptance checks:

```python
import io
buf = io.StringIO()
for i in range(1, 11):
    progress(i, 10, file=buf)
out = buf.getvalue()
assert out.count("\r") == 10 and out.endswith("[####################] 100% (10/10)\n")
assert "\r[########------------]  40% (4/10)\r" in out
assert out.count("\n") == 1
```

```python
import io
import sys

def progress(done, total, width=20, file=sys.stdout):
    filled = width * done // total
    bar = "#" * filled + "-" * (width - filled)
    print("\r[", bar, "] ", f"{done / total:>4.0%}", f" ({done}/{total})",
          sep="", end="\n" if done == total else "", file=file, flush=True)

buf = io.StringIO()
for i in range(1, 11):
    progress(i, 10, file=buf)
out = buf.getvalue()
assert out.count("\r") == 10 and out.endswith("[####################] 100% (10/10)\n")
assert "\r[########------------]  40% (4/10)\r" in out
assert out.count("\n") == 1
print(repr(out[:80]) + " ...")
```

Output:

```text
'\r[##------------------]  10% (1/10)\r[####----------------]  20% (2/10)\r[######--' ...
```

### PRINT-E05 · Printing variables and numerics

Write `fmt_value(v)` used by every AmeriMed report: `None` -> `"n/a"`; `bool` -> `"Yes"`/`"No"`; ints with thousands
separators; floats with 2 decimals and separators, negatives in accounting style `(1,234.50)`; very large floats
(>= 1 million) as `1.2M`; and anything else via `str`. Then print one CLAIMS row as `field: value` lines aligned on
the colon with `str.rjust`/`ljust`.

Acceptance checks:

```python
assert fmt_value(None) == "n/a" and fmt_value(True) == "Yes" and fmt_value(0) == "0"
assert fmt_value(12345) == "12,345" and fmt_value(-1234.5) == "(1,234.50)"
assert fmt_value(1250.5) == "1,250.50" and fmt_value(2_345_678.0) == "2.3M"
assert fmt_value(0.0) == "0.00" and fmt_value("Paid") == "Paid"
```

```python
from amerimed import CLAIMS

def fmt_value(v):
    if v is None:
        return "n/a"
    if isinstance(v, bool):  # check bool before int
        return "Yes" if v else "No"
    if isinstance(v, int):
        return f"{v:,}"
    if isinstance(v, float):
        if abs(v) >= 1_000_000:
            return f"{v / 1_000_000:.1f}M"
        return f"({-v:,.2f})" if v < 0 else f"{v:,.2f}"
    return str(v)

assert fmt_value(None) == "n/a" and fmt_value(True) == "Yes" and fmt_value(0) == "0"
assert fmt_value(12345) == "12,345" and fmt_value(-1234.5) == "(1,234.50)"
assert fmt_value(1250.5) == "1,250.50" and fmt_value(2_345_678.0) == "2.3M"
assert fmt_value(0.0) == "0.00" and fmt_value("Paid") == "Paid"
row = CLAIMS[2]
width = max(map(len, row))
for k, v in row.items():
    print(k.rjust(width) + ":", fmt_value(v))
```

Output:

```text
    claim_id: C-5003
encounter_id: 1,003
       payer: Cigna
      billed: 1,250.50
        paid: 0.00
      status: Denied
```
