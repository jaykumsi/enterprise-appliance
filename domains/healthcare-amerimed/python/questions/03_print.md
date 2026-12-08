# 03 · Python Print

[All topics](README.md) · [Practice data](DATA_GUIDE.md) · Study material: [python-core-language/python-print](https://github.com/tinitiateprime/python/tree/main/python-core-language/python-print)

Subtopics: basic print variations (sep, end, file), C-style % formatting, str.format, printing variables and numerics, ASCII and Unicode.

Put `amerimed.py` in the same folder as your answer file and start with `from amerimed import *` whenever a question uses PATIENTS, ENCOUNTERS, CLAIMS or the other practice data.

## Beginner

### PRINT-B01 · Basic variations

Print `Welcome to AmeriMed Healthcare` and, on the next line, `Patient check-in is open`.

### PRINT-B02 · Basic variations

Print the three wards `ICU`, `ER`, `Pediatrics` in one `print` call separated by ` | `.

### PRINT-B03 · Basic variations

Print `Loading patient records` followed by three dots on the same line, using `end=""` in a loop.

### PRINT-B04 · Basic variations

Print a blank line between two messages using an empty `print()`, then print a line with a tab (`\t`) between
`Name` and `Maria Lopez`.

### PRINT-B05 · Variables and numerics

Store `patient = "James Carter"` and `age = 65`. Print `James Carter is 65 years old` using commas in `print`.

### PRINT-B06 · String format

Print the same sentence as above using an f-string.

### PRINT-B07 · String format

Print `Encounter 1002 charge: $5400.00` using `str.format()` with the charge formatted to 2 decimals.

### PRINT-B08 · C-language style

Print `Patient 101 has temperature 98.6F` using `%` formatting (`%d` and `%.1f`).

### PRINT-B09 · Variables and numerics

Print `12_500_000` with comma separators and the average 4.6666 rounded to 2 decimals.

### PRINT-B10 · ASCII and Unicode

Print the Unicode heart `\u2764` and the degree sign `\u00b0` in the text `Temp: 98.6°F ❤`.

### PRINT-B11 · ASCII and Unicode

Print the ASCII code of `"A"` with `ord()` and the character for code 77 with `chr()`.

### PRINT-B12 · Basic variations

Print a quote inside a string: `Dr. Reed said "rest for 2 days"` and `It's a follow-up visit`.

### PRINT-B13 · Basic variations

Print a multi-line discharge note using a triple-quoted string with three lines.

### PRINT-B14 · Variables and numerics

Print every patient name from `PATIENTS`, one per line.

### PRINT-B15 · String format

Print a line of 40 `=` characters, then the title `DAILY CENSUS` centred in 40 characters, then another line of `=`.

## Intermediate

### PRINT-I01 · String format

Print a table of `PATIENTS` with columns ID (width 4), Name (left, width 16), State (centre, width 5) and Insurance (right,
width 10). Include a header row.

### PRINT-I02 · C-language style

Print the claims table (`claim_id`, `billed`, `paid`) with `%` formatting: `%-8s %10.2f %10.2f`.

### PRINT-I03 · String format

Use named placeholders in `str.format` with a dict: print `Maria Lopez (TX) - Medicare` from `PATIENTS[0]` using
`"{name} ({state}) - {insurance}".format(**p)`.

### PRINT-I04 · Basic variations

Print an error message to standard error using `file=sys.stderr`, and a normal message to standard output.

### PRINT-I05 · Basic variations

Write the list of drug names from `PRESCRIPTIONS` to a file `drugs.txt` using `print(..., file=f)`, then read the file
back and print its content.

### PRINT-I06 · Variables and numerics

Print the collection rate for each claim (`paid / billed`) as a percentage with 1 decimal, e.g. `C-5001 80.0%`.

### PRINT-I07 · String format

Pad patient ids with zeros to 6 digits (`000101`) and print them in hex with the `0x` prefix.

### PRINT-I08 · Basic variations

Unpack a list into `print` with `*`: print all ward names from `["ICU", "ER", "Ortho"]` separated by commas, and print
the sorted states of all patients (unique) the same way.

### PRINT-I09 · ASCII and Unicode

Print the characters for Unicode code points 9877 to 9879 (`\u2695` is the medical staff symbol), and print the name of
each with `unicodedata.name`.

### PRINT-I10 · String format

Use f-string `=` and `!r` to debug-print `name`, `email` and `charge` for patient 104 (whose email is None).

### PRINT-I11 · Variables and numerics

Print a simple progress bar for beds used: `used = 187`, `total = 250`. Show `[#######...] 74.8%` using 20 characters.

### PRINT-I12 · String format

Use a nested format spec: the column width is stored in `w = 18`. Print each provider name right-aligned to width `w`
using `f"{name:>{w}}"`.

### PRINT-I13 · Basic variations

Print the same output with `flush=True`, and explain in a comment when flushing matters (long jobs, logs piped to a file).

### PRINT-I14 · C-language style

Use `%` formatting with a dict: `"%(name)s is insured by %(insurance)s" % patient` for every patient.

### PRINT-I15 · Variables and numerics

Print the total, minimum and maximum charges of `ENCOUNTERS` (ignore None) with thousands separators and 2 decimals,
aligned in a labelled block.

## Advanced

### PRINT-A01 · String format

Write `print_table(rows, columns)` that computes each column's width from the data, right-aligns numbers and left-aligns
text, and draws a header separator. Use it to print `CLAIMS` (claim_id, payer, billed, paid, status).

### PRINT-A02 · Basic variations

Capture what a function prints using `contextlib.redirect_stdout` and `io.StringIO`, then count the lines it printed.
Use a function that prints every Open encounter.

### PRINT-A03 · String format

Create a custom class `Money` with `__format__` so that `f"{Money(5400):usd}"` prints `$5,400.00` and
`f"{Money(5400):k}"` prints `$5.4K`. Print the paid amount for every Paid claim with both formats.

### PRINT-A04 · ASCII and Unicode

Names with accents have different lengths depending on normalisation. Show that `"José"` written with a combining accent
(`"Jose\u0301"`) prints the same as `"Jos\u00e9"` but is not equal; fix it with `unicodedata.normalize("NFC", ...)`.

### PRINT-A05 · Variables and numerics

Print a text histogram of encounter counts per type (Outpatient, Inpatient, Emergency) using `█` blocks, with the labels
aligned and the counts at the end of each bar.

### PRINT-A06 · Basic variations

Write a `tee_print(*args, **kwargs)` helper that prints to the console AND appends the same line to `audit.log`. Use it
three times, then print the log file's content.

### PRINT-A07 · String format

Mask sensitive data when printing: show phone numbers as `***-***-0101` and emails as `m***@example.com`. Print a masked
contact line for every patient, handling None values.

### PRINT-A08 · C-language style

Compare the three formatting styles (`%`, `str.format`, f-string) on the same claim line, and time each with `timeit`
(10,000 runs). Print the results and which one was fastest.

### PRINT-A09 · Variables and numerics

Print a monthly revenue report from `ENCOUNTERS`: one row per month (`2024-01`...), the number of encounters and the
total charge, plus a TOTAL row. Treat None charges as 0 and align all numbers.

### PRINT-A10 · ASCII and Unicode

Write `box(text)` that prints `text` inside a box drawn with Unicode box characters (`┌ ─ ┐ │ └ ┘`), supporting multiple
lines. Use it for a 3-line patient banner.

### PRINT-A11 · Basic variations

Use `pprint.pprint` with `width=60` and `sort_dicts=False` to print the first two `PATIENTS` records, and compare with a
`json.dumps(..., indent=2)` print.

### PRINT-A12 · String format

Use `string.Template` to fill an appointment reminder for each Open encounter:
`"Hello $name, your $type visit on $date is still open."` Use `safe_substitute` so a missing key does not crash.

### PRINT-A13 · Basic variations

Write a `Spinner`-like status line that rewrites itself in place using `\r` (carriage return) for 5 steps
("Processing claim 1/5" ... "5/5"), then prints "done" on a new line. (`end=""` and `flush=True`.)

### PRINT-A14 · ASCII and Unicode

Print the patient names with `ascii()` and with `repr()` for `["Zoë", "José", "Maria"]`, then strip accents to plain
ASCII with `unicodedata.normalize("NFKD")` and `encode("ascii", "ignore")`.

### PRINT-A15 · Variables and numerics

Print a vitals card for every patient in `VITALS`, flagging values: systolic >= 140 -> `HIGH`, heart_rate > 100 -> `TACHY`,
temp >= 100.4 -> `FEVER`, None -> `n/a`. Align columns and show flags at the end of the row.

## Expert

Expert questions are job-ready challenges: each one combines several ideas, has traps in the data and ends with **acceptance checks**. Paste the checks under your answer and run it: if every `assert` passes, your answer is correct.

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
