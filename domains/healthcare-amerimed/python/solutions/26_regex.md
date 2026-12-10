# 26 · Regular Expressions — instructor solutions

[Instructor index](README.md) · [Student questions](../questions/26_regex.md) · Source: [26_regex.py](26_regex.py)

Reference answers only: any answer that produces the same result is acceptable. Output shown is from an actual run against `amerimed.py`.

## Beginner

### RE-B01 · re.search

Use `re.search` to check whether the note `"Patient reports chest pain"` contains the word `pain`. Print the match position.

```python
import re
m = re.search(r"pain", "Patient reports chest pain")
print(bool(m), m.start(), m.group())
```

Output:

```text
True 22 pain
```

### RE-B02 · re.match

Use `re.match` to check whether claim ids `"C-5001"` and `"X-5001"` start with `C-`. Explain the difference between `match` and
`search` in a comment.

```python
import re
print(bool(re.match(r"C-", "C-5001")), bool(re.match(r"C-", "X-5001")))
```

Output:

```text
True False
```

### RE-B03 · re.findall

Find all numbers in `"BP 128/82, HR 72, Temp 98.6"` with `re.findall(r"\d+")`.

```python
import re
print(re.findall(r"\d+", "BP 128/82, HR 72, Temp 98.6"))
```

Output:

```text
['128', '82', '72', '98', '6']
```

### RE-B04 · re.findall

Find all decimal or whole numbers (`\d+(?:\.\d+)?`) in the same text so `98.6` stays together.

```python
import re
print(re.findall(r"\d+(?:\.\d+)?", "BP 128/82, HR 72, Temp 98.6"))
```

Output:

```text
['128', '82', '72', '98.6']
```

### RE-B05 · re.split

Split `"Metformin, Lisinopril;Warfarin |Ibuprofen"` on commas, semicolons or pipes with optional spaces.

```python
import re
print(re.split(r"\s*[,;|]\s*", "Metformin, Lisinopril;Warfarin |Ibuprofen"))
```

Output:

```text
['Metformin', 'Lisinopril', 'Warfarin', 'Ibuprofen']
```

### RE-B06 · re.sub

Replace every digit in a phone number `"512-555-0101"` with `#` using `re.sub`.

```python
import re
print(re.sub(r"\d", "#", "512-555-0101"))
```

Output:

```text
###-###-####
```

### RE-B07 · re.sub

Collapse multiple spaces in `"maria    lopez   TX"` into a single space with `re.sub(r"\s+", " ", ...)`.

```python
import re
print(re.sub(r"\s+", " ", "maria    lopez   TX"))
```

Output:

```text
maria lopez TX
```

### RE-B08 · Metacharacters

Test the pattern `^\d{3}-\d{3}-\d{4}$` with `re.fullmatch` on each phone in PATIENTS (skip None).

```python
import re
from amerimed import PATIENTS
print([(p["phone"], bool(re.fullmatch(r"\d{3}-\d{3}-\d{4}", p["phone"]))) for p in PATIENTS if p["phone"]])
```

Output:

```text
[('512-555-0101', True), ('212-555-0102', True), ('312-555-0103', True), ('415-555-0104', True), ('713-555-0105', True), ('619-555-0107', True), ('718-555-0108', True)]
```

### RE-B09 · Metacharacters

Use the dot `.` and `*` to match any text between `"BP"` and `"HR"` in `"BP 128/82 sitting HR 72"`.

```python
import re
print(re.search(r"BP(.*)HR", "BP 128/82 sitting HR 72").group(1).strip())
```

Output:

```text
128/82 sitting
```

### RE-B10 · Metacharacters

Use a character class to find all upper-case words (2+ letters) like `ICU`, `ER` in `"Moved from ER to ICU, then Ward"`.

```python
import re
print(re.findall(r"\b[A-Z]{2,}\b", "Moved from ER to ICU, then Ward"))
```

Output:

```text
['ER', 'ICU']
```

### RE-B11 · Regex in words of string

Find all words starting with `"hyper"` (case-insensitive) in `"Hypertension and hyperlipidemia, no hypoglycemia"`.

```python
import re
print(re.findall(r"\bhyper\w*", "Hypertension and hyperlipidemia, no hypoglycemia", flags=re.IGNORECASE))
```

Output:

```text
['Hypertension', 'hyperlipidemia']
```

### RE-B12 · Groups

Use groups to extract systolic and diastolic from `"BP 152/95"` with `re.search(r"(\d+)/(\d+)", ...)`.

```python
import re
m = re.search(r"(\d+)/(\d+)", "BP 152/95")
print(int(m.group(1)), int(m.group(2)), m.groups())
```

Output:

```text
152 95 ('152', '95')
```

### RE-B13 · Regex in string

Check which claim ids in CLAIMS match the pattern `C-\d{4}`.

```python
import re
from amerimed import CLAIMS
print(all(re.fullmatch(r"C-\d{4}", c["claim_id"]) for c in CLAIMS))
```

Output:

```text
True
```

### RE-B14 · re.findall

Extract all email domains from the patient emails (skip None) with a group: `@([\w.]+)`.

```python
import re
from amerimed import PATIENTS
print(sorted({re.search(r"@([\w.]+)", p["email"]).group(1) for p in PATIENTS if p["email"]}))
```

Output:

```text
['example.com']
```

### RE-B15 · Raw strings

Explain raw strings: print `len("\\d")` vs `len(r"\d")` and show that `re.findall("\\d", "a1")` and `re.findall(r"\d", "a1")` match.

```python
import re
print(len("\\d"), len(r"\d"), re.findall("\\d", "a1") == re.findall(r"\d", "a1"))
```

Output:

```text
2 2 True
```

## Intermediate

### RE-I01 · Named groups

Parse `"PID|101|Lopez^Maria|19840312|F"` with named groups `(?P<id>...)`, `(?P<last>...)`, `(?P<first>...)` and print `groupdict()`.

```python
import re
m = re.match(r"PID\|(?P<id>\d+)\|(?P<last>\w+)\^(?P<first>\w+)\|(?P<dob>\d{8})\|(?P<sex>[MF])", "PID|101|Lopez^Maria|19840312|F")
print(m.groupdict())
```

Output:

```text
{'id': '101', 'last': 'Lopez', 'first': 'Maria', 'dob': '19840312', 'sex': 'F'}
```

### RE-I02 · re.sub with groups

Convert dates from `MM/DD/YYYY` to ISO `YYYY-MM-DD` in `"Seen 01/05/2024 and 02/02/2024"` using backreferences in `re.sub`.

```python
import re
print(re.sub(r"(\d{2})/(\d{2})/(\d{4})", r"\3-\1-\2", "Seen 01/05/2024 and 02/02/2024"))
```

Output:

```text
Seen 2024-01-05 and 2024-02-02
```

### RE-I03 · re.sub with function

Mask all but the last 4 digits of any phone number found in free text using `re.sub` with a function.

```python
import re
note = "Call 512-555-0101 or backup 713-555-0105 after 5pm"
print(re.sub(r"\d{3}-\d{3}-(\d{4})", lambda m: f"***-***-{m.group(1)}", note))
```

Output:

```text
Call ***-***-0101 or backup ***-***-0105 after 5pm
```

### RE-I04 · Compiled patterns

Compile a pattern for ICD-10 codes (`[A-Z]\d{2}(?:\.\d{1,4}[A-Z]?)?`) and use it to find codes in a note and to validate the
keys of ICD10_CODES.

```python
import re
from amerimed import ICD10_CODES
icd = re.compile(r"\b[A-Z]\d{2}(?:\.\d{1,4}[A-Z]?)?\b")
print(icd.findall("Dx: I10, E11.9; r/o S52.501A and J45.909"))
print(all(icd.fullmatch(code) for code in ICD10_CODES))
```

Output:

```text
['I10', 'E11.9', 'S52.501A', 'J45.909']
True
```

### RE-I05 · re.finditer

Use `re.finditer` to print every vital sign mentioned in a note with its position: patterns like `HR 72`, `RR 18`, `SpO2 97`.

```python
import re
note = "HR 104, RR 22, SpO2 93 on room air; recheck HR 98"
for m in re.finditer(r"\b(HR|RR|SpO2)\s+(\d+)", note):
    print(m.group(1), m.group(2), m.span())
```

Output:

```text
HR 104 (0, 6)
RR 22 (8, 13)
SpO2 93 (15, 22)
HR 98 (44, 49)
```

### RE-I06 · Flags

Use `re.IGNORECASE | re.MULTILINE` to find lines that start with `allergy:` in a multi-line note, regardless of case.

```python
import re
note = "Chief complaint: rash\nALLERGY: penicillin\nallergy: latex\nMeds: none"
print(re.findall(r"^allergy:\s*(.+)$", note, flags=re.IGNORECASE | re.MULTILINE))
```

Output:

```text
['penicillin', 'latex']
```

### RE-I07 · Validation

Validate emails with a reasonable pattern and print which patient emails are valid, plus test `"bad@"`, `"a@b"`, `"x.y@z.org"`.

```python
import re
from amerimed import PATIENTS
email = re.compile(r"[\w.+-]+@[\w-]+(\.[\w-]+)+")
tests = [p["email"] for p in PATIENTS if p["email"]] + ["bad@", "a@b", "x.y@z.org"]
print([(e, bool(email.fullmatch(e))) for e in tests][-4:])
```

Output:

```text
[('mbrown@example.com', True), ('bad@', False), ('a@b', False), ('x.y@z.org', True)]
```

### RE-I08 · re.split with groups

Split a note into sentences with `re.split(r"(?<=[.!?])\s+", text)` (lookbehind keeps the punctuation).

```python
import re
print(re.split(r"(?<=[.!?])\s+", "Fever since Monday. Cough worse at night! Any travel? None reported."))
```

Output:

```text
['Fever since Monday.', 'Cough worse at night!', 'Any travel?', 'None reported.']
```

### RE-I09 · Greedy vs lazy

Show greedy vs lazy matching: extract the first `<b>...</b>` tag content from `"<b>BP</b> and <b>HR</b>"` with `.*` and `.*?`.

```python
import re
text = "<b>BP</b> and <b>HR</b>"
print(re.search(r"<b>(.*)</b>", text).group(1), "|", re.search(r"<b>(.*?)</b>", text).group(1))
```

Output:

```text
BP</b> and <b>HR | BP
```

### RE-I10 · Parsing INTAKE_LINES

Parse INTAKE_LINES with one regex that tolerates spaces around `|` and any case: capture id, name, dob, state. Skip non-matching
lines.

```python
import re
from amerimed import INTAKE_LINES
pat = re.compile(r"\s*(\d+)\s*\|\s*([A-Za-z ]+?)\s*\|\s*(\d{4}-\d{2}-\d{2})\s*\|\s*([A-Za-z]{2})\s*")
for line in INTAKE_LINES:
    if m := pat.fullmatch(line):
        pid, name, dob, state = m.groups()
        print(int(pid), name.title(), dob, state.upper())
```

Output:

```text
101 Maria Lopez 1984-03-12 TX
102 James Carter 1959-11-02 NY
103 Aisha Khan 1992-07-25 IL
104 Robert Chen 1975-01-30 CA
```

### RE-I11 · Anchors and boundaries

Count whole-word occurrences of `"ER"` in `"ER visit; transferred from ER to ICU; FERTILITY clinic"` (not inside FERTILITY) using
`\b`.

```python
import re
text = "ER visit; transferred from ER to ICU; FERTILITY clinic"
print(len(re.findall(r"\bER\b", text)), len(re.findall(r"ER", text)))
```

Output:

```text
2 3
```

### RE-I12 · Alternation

Normalise medication frequency abbreviations with alternation and a dict: `BID` -> twice daily, `TID` -> three times daily,
`QD|daily` -> once daily, `PRN` -> as needed.

```python
import re
mapping = {"BID": "twice daily", "TID": "three times daily", "QD": "once daily", "DAILY": "once daily", "PRN": "as needed"}
text = "Metformin 500mg BID; Lisinopril 10mg qd; Ibuprofen 400mg PRN; Amoxicillin TID"
print(re.sub(r"\b(BID|TID|QD|daily|PRN)\b", lambda m: mapping[m.group(1).upper()], text, flags=re.IGNORECASE))
```

Output:

```text
Metformin 500mg twice daily; Lisinopril 10mg once daily; Ibuprofen 400mg as needed; Amoxicillin three times daily
```

### RE-I13 · Extract structured data

Extract `(drug, dose, unit)` triples from `"Metformin 500 mg, Warfarin 5mg and Insulin 10 units"` with one regex.

```python
import re
print(re.findall(r"([A-Z][a-z]+)\s+(\d+)\s*(mg|units?)", "Metformin 500 mg, Warfarin 5mg and Insulin 10 units"))
```

Output:

```text
[('Metformin', '500', 'mg'), ('Warfarin', '5', 'mg'), ('Insulin', '10', 'units')]
```

### RE-I14 · re.subn

Use `re.subn` to redact SSN-like numbers (`ddd-dd-dddd`) and report how many were redacted.

```python
import re
text = "SSN 123-45-6789 on file; spouse 987-65-4321; phone 512-555-0101"
print(re.subn(r"\b\d{3}-\d{2}-\d{4}\b", "[SSN]", text))
```

Output:

```text
('SSN [SSN] on file; spouse [SSN]; phone 512-555-0101', 2)
```

### RE-I15 · Verbose patterns

Write a US phone pattern in `re.VERBOSE` mode with comments that accepts `(512) 555-0101`, `512.555.0101`, `512-555-0101` and
`5125550101`. Test all four plus an invalid one.

```python
import re
phone = re.compile(r"""
    \(?(\d{3})\)?   # area code, optional parentheses
    [\s.-]?         # optional separator
    (\d{3})         # exchange
    [\s.-]?         # optional separator
    (\d{4})         # line number
""", re.VERBOSE)
for t in ["(512) 555-0101", "512.555.0101", "512-555-0101", "5125550101", "55-0101"]:
    m = phone.fullmatch(t)
    print(t, "-".join(m.groups()) if m else "invalid")
```

Output:

```text
(512) 555-0101 512-555-0101
512.555.0101 512-555-0101
512-555-0101 512-555-0101
5125550101 512-555-0101
55-0101 invalid
```

## Advanced

### RE-A01 · Lookarounds

Use lookahead/lookbehind: (a) find numbers followed by `mg` without including `mg`; (b) find prices preceded by `$`; (c) a password
check requiring a digit, upper, lower and 10+ chars in one pattern with lookaheads.

```python
import re
print(re.findall(r"\d+(?=\s*mg)", "Metformin 500 mg, Warfarin 5mg, 10 units"))
print(re.findall(r"(?<=\$)\d+(?:\.\d{2})?", "copay $25.00, deductible $500"))
strong = re.compile(r"(?=.*\d)(?=.*[A-Z])(?=.*[a-z]).{10,}")
print([bool(strong.fullmatch(p)) for p in ("AmeriMed2024", "amerimed2024", "Short1A")])
```

Output:

```text
['500', '5']
['25.00', '500']
[True, False, False]
```

### RE-A02 · Tokenizer

Write a tokenizer for simple clinical formulas like `"weight * 0.4536 + (dose_mg / 2)"` using `re.finditer` with named alternatives
(NUMBER, NAME, OP, LPAREN, RPAREN, SKIP) and raise an error on unknown characters.

```python
import re
spec = [("NUMBER", r"\d+(?:\.\d+)?"), ("NAME", r"[A-Za-z_]\w*"), ("OP", r"[+\-*/]"), ("LPAREN", r"\("),
        ("RPAREN", r"\)"), ("SKIP", r"\s+"), ("BAD", r".")]
master = re.compile("|".join(f"(?P<{n}>{p})" for n, p in spec))

def tokenize(text):
    for m in master.finditer(text):
        kind = m.lastgroup
        if kind == "SKIP":
            continue
        if kind == "BAD":
            raise SyntaxError(f"unexpected {m.group()!r} at {m.start()}")
        yield kind, m.group()

print(list(tokenize("weight * 0.4536 + (dose_mg / 2)")))
try:
    list(tokenize("dose # 2"))
except SyntaxError as e:
    print("SyntaxError:", e)
```

Output:

```text
[('NAME', 'weight'), ('OP', '*'), ('NUMBER', '0.4536'), ('OP', '+'), ('LPAREN', '('), ('NAME', 'dose_mg'), ('OP', '/'), ('NUMBER', '2'), ('RPAREN', ')')]
SyntaxError: unexpected '#' at 5
```

### RE-A03 · PHI redaction

Build a PHI redactor that replaces names from PATIENTS (case-insensitive, whole words), dates (`YYYY-MM-DD` and `MM/DD/YYYY`),
phone numbers and emails in a note with tags like `[NAME]`, `[DATE]`, `[PHONE]`, `[EMAIL]`. Use one combined pattern with named
groups.

```python
import re
from amerimed import PATIENTS
names = "|".join(sorted((re.escape(p["name"]) for p in PATIENTS), key=len, reverse=True))
pattern = re.compile(
    rf"(?P<NAME>\b(?:{names})\b)|(?P<DATE>\b\d{{4}}-\d{{2}}-\d{{2}}\b|\b\d{{2}}/\d{{2}}/\d{{4}}\b)"
    r"|(?P<PHONE>\b\d{3}-\d{3}-\d{4}\b)|(?P<EMAIL>[\w.+-]+@[\w-]+(?:\.[\w-]+)+)", re.IGNORECASE)
note = ("maria lopez (DOB 1984-03-12) called 512-555-0101 on 03/07/2024; "
        "email maria.lopez@example.com. James Carter is her emergency contact.")
print(pattern.sub(lambda m: f"[{m.lastgroup}]", note))
```

Output:

```text
[NAME] (DOB [DATE]) called [PHONE] on [DATE]; email [EMAIL]. [NAME] is her emergency contact.
```

### RE-A04 · Log parsing

Parse web-server style access log lines for the patient portal into dicts (ip, time, method, path, status, bytes) with a verbose
named-group regex, then count 4xx/5xx errors per path.

```python
import re
from collections import Counter
lines = [
    '10.0.0.5 - - [05/Mar/2024:10:01:22 +0000] "GET /portal/labs/101 HTTP/1.1" 200 5120',
    '10.0.0.9 - - [05/Mar/2024:10:02:01 +0000] "POST /portal/login HTTP/1.1" 401 312',
    '10.0.0.9 - - [05/Mar/2024:10:02:09 +0000] "POST /portal/login HTTP/1.1" 401 312',
    '10.0.0.7 - - [05/Mar/2024:10:05:44 +0000] "GET /portal/bills/104 HTTP/1.1" 500 0',
    'garbage line',
]
pat = re.compile(r'''(?P<ip>\d+(?:\.\d+){3})\s-\s-\s\[(?P<time>[^\]]+)\]\s
                     "(?P<method>[A-Z]+)\s(?P<path>\S+)\s[^"]+"\s(?P<status>\d{3})\s(?P<bytes>\d+)''', re.VERBOSE)
rows = [m.groupdict() for line in lines if (m := pat.match(line))]
print(len(rows), rows[0]["path"])
print(Counter(r["path"] for r in rows if r["status"][0] in "45"))
```

Output:

```text
4 /portal/labs/101
Counter({'/portal/login': 2, '/portal/bills/104': 1})
```

### RE-A05 · Catastrophic backtracking

Demonstrate catastrophic backtracking with `(a+)+$` on `"a" * 22 + "!"` (time it) and fix it with a simpler equivalent pattern. Print
whether the fixed version is much faster.

```python
import re
import time
text = "a" * 22 + "!"
start = time.perf_counter()
re.match(r"(a+)+$", text)
slow = time.perf_counter() - start
start = time.perf_counter()
re.match(r"a+$", text)
fast = time.perf_counter() - start
print("fixed pattern much faster:", slow > fast * 10)
```

Output:

```text
fixed pattern much faster: True
```

### RE-A06 · Template filling

Implement a mini template engine with regex: placeholders `{{ name }}`, `{{ dob | date }}` (filter converts to MM/DD/YYYY),
`{{ name | upper }}`. Unknown fields raise KeyError. Render a letter for PATIENTS[0].

```python
import re
from amerimed import PATIENTS
filters = {"upper": str.upper, "date": lambda d: f"{d[5:7]}/{d[8:10]}/{d[:4]}", None: str}

def render(template, ctx):
    def repl(m):
        field, filt = m.group(1), m.group(2)
        return filters[filt](str(ctx[field]))
    return re.sub(r"\{\{\s*(\w+)\s*(?:\|\s*(\w+)\s*)?\}\}", repl, template)

print(render("Dear {{ name | upper }}, born {{ dob | date }}, plan: {{insurance}}.", PATIENTS[0]))
```

Output:

```text
Dear MARIA LOPEZ, born 03/12/1984, plan: Medicare.
```

### RE-A07 · Validation suite

Write validators (compiled regexes) for NPI (10 digits), US ZIP (`12345` or `12345-6789`), MRN (`MRN-` + 6 digits) and ISO date,
then validate a list of mixed records and report every failing field.

```python
import re
rules = {"npi": re.compile(r"\d{10}"), "zip": re.compile(r"\d{5}(?:-\d{4})?"),
         "mrn": re.compile(r"MRN-\d{6}"), "date": re.compile(r"\d{4}-(0[1-9]|1[0-2])-(0[1-9]|[12]\d|3[01])")}
records = [{"npi": "1234567893", "zip": "78701", "mrn": "MRN-000101", "date": "2024-03-01"},
           {"npi": "12345", "zip": "78701-12", "mrn": "MRN-101", "date": "2024-13-01"}]
for i, rec in enumerate(records):
    bad = [f for f, pat in rules.items() if not pat.fullmatch(rec[f])]
    print(i, bad or "ok")
```

Output:

```text
0 ok
1 ['npi', 'zip', 'mrn', 'date']
```

### RE-A08 · Nested structures

Regex cannot match arbitrarily nested parentheses. Show a pattern that handles only one level, then write a small stack-based
checker for balanced parentheses in formulas, and combine: use regex to tokenise, stack to validate.

```python
import re
one_level = re.compile(r"\([^()]*\)")
print(one_level.findall("(a + (b * c)) + (d)"))

def balanced(text):
    depth = 0
    for tok in re.findall(r"[()]", text):
        depth += 1 if tok == "(" else -1
        if depth < 0:
            return False
    return depth == 0

print([balanced(t) for t in ("(a + (b * c)) + (d)", "(a + b))", "((a)")])
```

Output:

```text
['(b * c)', '(d)']
[True, False, False]
```

### RE-A09 · Search and highlight

Write `highlight(text, terms)` that wraps every occurrence of any search term (case-insensitive, whole word, longest match first) in
`**...**` while preserving the original casing. Use `re.escape` for safety. Test with terms containing special characters like `"C++"`.

```python
import re

def highlight(text, terms):
    pattern = "|".join(re.escape(t) for t in sorted(terms, key=len, reverse=True))
    return re.sub(rf"(?<!\w)(?:{pattern})(?!\w)", lambda m: f"**{m.group()}**", text, flags=re.IGNORECASE)

print(highlight("Chest pain and chest tightness; knows C++ and c", ["chest pain", "chest", "C++"]))
```

Output:

```text
**Chest pain** and **chest** tightness; knows **C++** and c
```

### RE-A10 · Performance

Compare `str` methods with regex for simple tasks on 100,000 strings: checking `startswith("C-")` vs `re.match(r"C-")` vs a
pre-compiled pattern. Print whether the str method was fastest (it usually is).

```python
import re
import timeit
ids = [f"C-{i}" if i % 2 else f"X-{i}" for i in range(100_000)]
pat = re.compile(r"C-")
t_str = timeit.timeit(lambda: sum(s.startswith("C-") for s in ids), number=3)
t_re = timeit.timeit(lambda: sum(bool(re.match(r"C-", s)) for s in ids), number=3)
t_comp = timeit.timeit(lambda: sum(bool(pat.match(s)) for s in ids), number=3)
print("str method fastest:", t_str < t_comp < t_re or t_str < min(t_re, t_comp))
```

Output:

```text
str method fastest: True
```

### RE-A11 · Unicode

Show how `\w` behaves with Unicode names (`"José Müller"`, `"Zoë"`) by default vs with `re.ASCII`, and write a pattern that
matches names with letters, spaces, hyphens and apostrophes (`"O'Brien-Smith"`).

```python
import re
for name in ("José Müller", "Zoë", "O'Brien-Smith"):
    print(name, re.findall(r"\w+", name), re.findall(r"\w+", name, re.ASCII))
name_pat = re.compile(r"[^\W\d_]+(?:[ '\-][^\W\d_]+)*")
print([bool(name_pat.fullmatch(n)) for n in ("José Müller", "O'Brien-Smith", "R2D2")])
```

Output:

```text
José Müller ['José', 'Müller'] ['Jos', 'M', 'ller']
Zoë ['Zoë'] ['Zo']
O'Brien-Smith ['O', 'Brien', 'Smith'] ['O', 'Brien', 'Smith']
[True, True, False]
```

### RE-A12 · Conditional extraction

Extract lab results from free text in mixed formats: `"Glucose: 105 mg/dL"`, `"A1C 6.1%"`, `"K+ = 4.2 mmol/L"`. Return
`(test, value, unit)` with value as float, using one regex with optional separators and an optional unit.

```python
import re
text = "Labs today - Glucose: 105 mg/dL; A1C 6.1%; K+ = 4.2 mmol/L; Hgb 13"
pat = re.compile(r"(?P<test>[A-Za-z][A-Za-z0-9+]*)\s*[:=]?\s*(?P<value>\d+(?:\.\d+)?)\s*(?P<unit>%|[a-zA-Z]+/[a-zA-Z]+)?")
print([(m["test"], float(m["value"]), m["unit"]) for m in pat.finditer(text) if m["test"] not in ("Labs",)])
```

Output:

```text
[('Glucose', 105.0, 'mg/dL'), ('A1C', 6.1, '%'), ('K+', 4.2, 'mmol/L'), ('Hgb', 13.0, None)]
```

### RE-A13 · Line-oriented processing

Convert a key-value note format into a dict where keys can repeat (collect lists) and values can continue on indented lines:
```
Allergy: penicillin
Allergy: latex
Plan: start metformin
  recheck A1C in 3 months
```

```python
import re
from collections import defaultdict
text = "Allergy: penicillin\nAllergy: latex\nPlan: start metformin\n  recheck A1C in 3 months\n"
out = defaultdict(list)
for m in re.finditer(r"^(\w+):\s*(.*(?:\n[ \t]+.*)*)", text, re.MULTILINE):
    out[m.group(1)].append(" ".join(part.strip() for part in m.group(2).splitlines()))
print(dict(out))
```

Output:

```text
{'Allergy': ['penicillin', 'latex'], 'Plan': ['start metformin recheck A1C in 3 months']}
```

### RE-A14 · Regex-based router

Build a URL router for a patient API: routes like `/patients/<int:pid>`, `/patients/<int:pid>/encounters/<int:eid>` and
`/claims/<str:cid>` are converted to regexes with named groups and typed conversion. Dispatch several paths.

```python
import re
converters = {"int": (r"\d+", int), "str": (r"[^/]+", str)}

def compile_route(route):
    types = {}

    def repl(m):
        kind, name = m.group(1), m.group(2)
        types[name] = converters[kind][1]
        return f"(?P<{name}>{converters[kind][0]})"
    return re.compile("^" + re.sub(r"<(\w+):(\w+)>", repl, route) + "$"), types

routes = {r: compile_route(r) for r in ["/patients/<int:pid>", "/patients/<int:pid>/encounters/<int:eid>",
                                        "/claims/<str:cid>"]}

def dispatch(path):
    for route, (pat, types) in routes.items():
        if m := pat.match(path):
            return route, {k: types[k](v) for k, v in m.groupdict().items()}
    return None, {}

for p in ["/patients/101", "/patients/101/encounters/1004", "/claims/C-5003", "/patients/abc"]:
    print(p, dispatch(p))
```

Output:

```text
/patients/101 ('/patients/<int:pid>', {'pid': 101})
/patients/101/encounters/1004 ('/patients/<int:pid>/encounters/<int:eid>', {'pid': 101, 'eid': 1004})
/claims/C-5003 ('/claims/<str:cid>', {'cid': 'C-5003'})
/patients/abc (None, {})
```

### RE-A15 · Data cleaning

Clean messy phone numbers from a list (`"(512)555 0101"`, `"+1 713.555.0105"`, `"555-0101"`, `"1-800-AMERIMD"`) into
`ddd-ddd-dddd`, rejecting ones that don't have 10 digits after removing a leading country code 1. Letters map like a phone keypad.

```python
import re
keypad = {c: str(d) for d, letters in {2: "ABC", 3: "DEF", 4: "GHI", 5: "JKL", 6: "MNO", 7: "PQRS", 8: "TUV",
                                      9: "WXYZ"}.items() for c in letters}

def clean(raw):
    digits = "".join(keypad.get(c, c) for c in raw.upper())
    digits = re.sub(r"\D", "", digits)
    if len(digits) == 11 and digits.startswith("1"):
        digits = digits[1:]
    if len(digits) != 10:
        return None
    return re.sub(r"(\d{3})(\d{3})(\d{4})", r"\1-\2-\3", digits)

print({r: clean(r) for r in ["(512)555 0101", "+1 713.555.0105", "555-0101", "1-800-AMERIMD"]})
```

Output:

```text
{'(512)555 0101': '512-555-0101', '+1 713.555.0105': '713-555-0105', '555-0101': None, '1-800-AMERIMD': '800-263-7463'}
```

## Expert

### RE-E01 · Patterns with metacharacters (validating ICD-10 codes)

Write one compiled, commented regex (`re.VERBOSE`) that validates ICD-10-CM codes: a letter (not `U`), two digits
(the second may be a letter `A`/`B` for a few categories, so allow `[0-9AB]`), then optionally a dot and 1 to 4
alphanumeric characters, where a 7th-character extension may be `A`, `D` or `S` only when the code has 7 characters.
Use named groups `category` and `detail`. Test against `ICD10_CODES` plus good and bad samples.

Acceptance checks:

```python
from amerimed import ICD10_CODES
assert all(ICD10_PATTERN.fullmatch(c) for c in ICD10_CODES)
for good in ("E11", "I10", "J45.909", "S52.501A", "C4A.0"):
    assert ICD10_PATTERN.fullmatch(good), good
for bad in ("U07.1", "E1", "E11.", "e11.9", "S52.501X", "I10.12345", "E11 9"):
    assert not ICD10_PATTERN.fullmatch(bad), bad
m = ICD10_PATTERN.fullmatch("S52.501A")
assert m["category"] == "S52" and m["detail"] == "501A"
```

```python
import re
from amerimed import ICD10_CODES

ICD10_PATTERN = re.compile(r"""
    (?P<category>
        [A-TV-Z]          # chapter letter, U is reserved
        [0-9]             # first digit
        [0-9AB]           # second digit (a few categories use A or B)
    )
    (?:
        \.
        (?P<detail>
            [0-9A-Z]{1,3}             # up to three more characters ...
            |[0-9A-Z]{3}[ADS]         # ... or a 7th-character extension A/D/S
        )
    )?
""", re.VERBOSE)

assert all(ICD10_PATTERN.fullmatch(c) for c in ICD10_CODES)
for good in ("E11", "I10", "J45.909", "S52.501A", "C4A.0"):
    assert ICD10_PATTERN.fullmatch(good), good
for bad in ("U07.1", "E1", "E11.", "e11.9", "S52.501X", "I10.12345", "E11 9"):
    assert not ICD10_PATTERN.fullmatch(bad), bad
m = ICD10_PATTERN.fullmatch("S52.501A")
assert m["category"] == "S52" and m["detail"] == "501A"
print(m.groupdict())
```

Output:

```text
{'category': 'S52', 'detail': '501A'}
```

### RE-E02 · re.sub with a function (PHI scrubbing)

Write `scrub(text)` that uses `re.sub` with **replacement functions** to de-identify a clinical note:
phone numbers in any of `512-555-0101`, `(512) 555-0101`, `512.555.0101` -> `[PHONE-0101]` (keep the last 4);
emails -> `[EMAIL@domain]` (keep the domain); dates `YYYY-MM-DD` or `MM/DD/YYYY` -> only the year `[2024]`;
MRNs `MRN: 123456` (any spacing, case-insensitive) -> `MRN: [REDACTED]`. Also return a `Counter` of how many of each
kind were replaced.

Acceptance checks:

```python
note = ("Pt seen 2024-01-05, f/u 02/02/2024. Call (512) 555-0101 or 512.555.0199; "
        "email maria.lopez@example.com. mrn:  884421")
text, counts = scrub(note)
assert text == ("Pt seen [2024], f/u [2024]. Call [PHONE-0101] or [PHONE-0199]; "
                "email [EMAIL@example.com]. MRN: [REDACTED]")
assert counts == {"date": 2, "phone": 2, "email": 1, "mrn": 1}
```

```python
import re
from collections import Counter

PHONE = re.compile(r"\(?\b(\d{3})\)?[\s.-]?(\d{3})[.-](\d{4})\b")
EMAIL = re.compile(r"\b[\w.+-]+@([\w-]+(?:\.[\w-]+)+)\b")
DATE = re.compile(r"\b(?:(\d{4})-\d{2}-\d{2}|\d{2}/\d{2}/(\d{4}))\b")
MRN = re.compile(r"\bmrn\s*:\s*\d+", re.IGNORECASE)

def scrub(text):
    counts = Counter()

    def counted(kind, fn):
        def repl(m):
            counts[kind] += 1
            return fn(m)
        return repl

    text = EMAIL.sub(counted("email", lambda m: f"[EMAIL@{m[1]}]"), text)
    text = MRN.sub(counted("mrn", lambda m: "MRN: [REDACTED]"), text)
    text = DATE.sub(counted("date", lambda m: f"[{m[1] or m[2]}]"), text)
    text = PHONE.sub(counted("phone", lambda m: f"[PHONE-{m[3]}]"), text)
    return text, counts

note = ("Pt seen 2024-01-05, f/u 02/02/2024. Call (512) 555-0101 or 512.555.0199; "
        "email maria.lopez@example.com. mrn:  884421")
text, counts = scrub(note)
print(text)
print(counts)
assert text == ("Pt seen [2024], f/u [2024]. Call [PHONE-0101] or [PHONE-0199]; "
                "email [EMAIL@example.com]. MRN: [REDACTED]")
assert counts == {"date": 2, "phone": 2, "email": 1, "mrn": 1}
```

Output:

```text
Pt seen [2024], f/u [2024]. Call [PHONE-0101] or [PHONE-0199]; email [EMAIL@example.com]. MRN: [REDACTED]
Counter({'date': 2, 'phone': 2, 'email': 1, 'mrn': 1})
```

### RE-E03 · re.findall and re.finditer (parsing HL7 messages)

An HL7 v2 message has segments separated by `\r`, fields by `|` and components by `^`. Using `re.finditer` with named
groups, parse this ADT message into a dict: patient id and name from `PID`, the attending doctor from `PV1`, and a list
of observations `(code, value, unit, flag)` from every `OBX`. Ignore segments you do not know. Do not use `str.split`
for the segment structure (regex only), but you may split components.

```python
MSG = ("MSH|^~\\&|AMERIMED|ER|LAB|ER|202401150930||ADT^A01|1|P|2.5\r"
       "PID|1||103^^^AMERIMED||KHAN^AISHA||19920725|F\r"
       "PV1|1|E|ER^01^A||||3^KIM^LAURA\r"
       "OBX|1|NM|8867-4^Heart rate||104|bpm|60-100|H\r"
       "OBX|2|NM|8310-5^Body temperature||101.3|degF|97-99|H\r"
       "OBX|3|NM|8480-6^Systolic BP||118|mmHg|90-120|N\r")
```

Acceptance checks:

```python
r = parse_hl7(MSG)
assert r["patient"] == {"id": "103", "last": "KHAN", "first": "AISHA"}
assert r["attending"] == "Dr. Laura Kim"
assert r["obs"][0] == ("8867-4", 104.0, "bpm", "H") and len(r["obs"]) == 3
assert [o[0] for o in r["obs"] if o[3] == "H"] == ["8867-4", "8310-5"]
```

```python
import re

MSG = ("MSH|^~\\&|AMERIMED|ER|LAB|ER|202401150930||ADT^A01|1|P|2.5\r"
       "PID|1||103^^^AMERIMED||KHAN^AISHA||19920725|F\r"
       "PV1|1|E|ER^01^A||||3^KIM^LAURA\r"
       "OBX|1|NM|8867-4^Heart rate||104|bpm|60-100|H\r"
       "OBX|2|NM|8310-5^Body temperature||101.3|degF|97-99|H\r"
       "OBX|3|NM|8480-6^Systolic BP||118|mmHg|90-120|N\r")

SEGMENT = re.compile(r"(?P<type>[A-Z][A-Z0-9]{2})\|(?P<body>[^\r]*)")
PID = re.compile(r"^[^|]*\|[^|]*\|(?P<id>[^|^]*)[^|]*\|[^|]*\|(?P<last>[^|^]*)\^(?P<first>[^|^]*)")
PV1 = re.compile(r"^(?:[^|]*\|){6}(?P<id>[^|^]*)\^(?P<last>[^|^]*)\^(?P<first>[^|^]*)")
OBX = re.compile(r"^[^|]*\|[^|]*\|(?P<code>[^|^]*)\^[^|]*\|[^|]*\|(?P<value>[^|]*)\|(?P<unit>[^|]*)\|[^|]*\|(?P<flag>[^|]*)")

def parse_hl7(msg):
    out = {"patient": None, "attending": None, "obs": []}
    for seg in SEGMENT.finditer(msg):
        kind, body = seg["type"], seg["body"]
        if kind == "PID" and (m := PID.match(body)):
            out["patient"] = m.groupdict()
        elif kind == "PV1" and (m := PV1.match(body)):
            out["attending"] = f"Dr. {m['first'].title()} {m['last'].title()}"
        elif kind == "OBX" and (m := OBX.match(body)):
            out["obs"].append((m["code"], float(m["value"]), m["unit"], m["flag"]))
    return out

r = parse_hl7(MSG)
print(r)
assert r["patient"] == {"id": "103", "last": "KHAN", "first": "AISHA"}
assert r["attending"] == "Dr. Laura Kim"
assert r["obs"][0] == ("8867-4", 104.0, "bpm", "H") and len(r["obs"]) == 3
assert [o[0] for o in r["obs"] if o[3] == "H"] == ["8867-4", "8310-5"]
```

Output:

```text
{'patient': {'id': '103', 'last': 'KHAN', 'first': 'AISHA'}, 'attending': 'Dr. Laura Kim', 'obs': [('8867-4', 104.0, 'bpm', 'H'), ('8310-5', 101.3, 'degF', 'H'), ('8480-6', 118.0, 'mmHg', 'N')]}
```

### RE-E04 · re.split and lookarounds

Split a free-text medication list into individual orders. Orders are separated by `;`, by newlines, or by `, ` **only
when the next word starts a new drug name** (a capital letter), so `"Metformin 500 mg, twice daily"` stays together.
Use `re.split` with a **lookahead**. Then parse each order with one regex into `(drug, dose, unit, frequency)` where
the dose may be a decimal and the frequency is optional (`None`). Units: `mg`, `mcg`, `g`, `mL` (case-insensitive).

Acceptance checks:

```python
text = "Metformin 500 mg, twice daily; Lisinopril 10mg daily, Warfarin 2.5 MG\nAmoxicillin 500 mg, every 8 hours"
orders = parse_orders(text)
assert orders == [("Metformin", 500.0, "mg", "twice daily"), ("Lisinopril", 10.0, "mg", "daily"),
                  ("Warfarin", 2.5, "mg", None), ("Amoxicillin", 500.0, "mg", "every 8 hours")]
assert split_orders("A 1 mg, B 2 mg") == ["A 1 mg", "B 2 mg"]
```

```python
import re

SPLIT = re.compile(r"\s*;\s*|\s*\n\s*|,\s+(?=[A-Z])")  # comma only when a capital letter follows
ORDER = re.compile(r"""^(?P<drug>[A-Z][a-z]+)\s+(?P<dose>\d+(?:\.\d+)?)\s*(?P<unit>mcg|mg|g|ml)\b
                       (?:,?\s*(?P<freq>.+))?$""", re.IGNORECASE | re.VERBOSE)

def split_orders(text):
    return [part for part in SPLIT.split(text.strip()) if part]

def parse_orders(text):
    out = []
    for part in split_orders(text):
        m = ORDER.match(part)
        if not m:
            raise ValueError(f"cannot parse order {part!r}")
        unit = m["unit"].lower()
        out.append((m["drug"], float(m["dose"]), "mL" if unit == "ml" else unit, m["freq"]))
    return out

text = "Metformin 500 mg, twice daily; Lisinopril 10mg daily, Warfarin 2.5 MG\nAmoxicillin 500 mg, every 8 hours"
print(split_orders(text))
orders = parse_orders(text)
print(orders)
assert orders == [("Metformin", 500.0, "mg", "twice daily"), ("Lisinopril", 10.0, "mg", "daily"),
                  ("Warfarin", 2.5, "mg", None), ("Amoxicillin", 500.0, "mg", "every 8 hours")]
assert split_orders("A 1 mg, B 2 mg") == ["A 1 mg", "B 2 mg"]
```

Output:

```text
['Metformin 500 mg, twice daily', 'Lisinopril 10mg daily', 'Warfarin 2.5 MG', 'Amoxicillin 500 mg, every 8 hours']
[('Metformin', 500.0, 'mg', 'twice daily'), ('Lisinopril', 10.0, 'mg', 'daily'), ('Warfarin', 2.5, 'mg', None), ('Amoxicillin', 500.0, 'mg', 'every 8 hours')]
```

### RE-E05 · Regex performance (catastrophic backtracking)

The pattern `^(\w+\s?)+$` looks harmless but takes exponential time on input that almost matches, such as
`"aaaa...a!"`. Time it on 18, 20 and 22 characters (with a hard limit so the build never hangs) to show the growth,
then write an equivalent safe pattern without nested quantifiers (`^\w+(?:\s\w+)*\s?$`) and prove the two patterns
agree on a set of normal inputs while the safe one stays fast on 10,000 characters.

Acceptance checks:

```python
for s in ["Maria Lopez", "a", "a b c ", "two  spaces", "", "tab\tname", "ok!"]:
    assert bool(SLOW.match(s)) == bool(SAFE.match(s)), s
times = [time_it(SLOW, "a" * n + "!") for n in (18, 20, 22)]
assert times[2] > times[0] * 3                  # grows exponentially
assert time_it(SAFE, "a" * 10_000 + "!") < 0.05
```

```python
import re
import time

SLOW = re.compile(r"^(\w+\s?)+$")
SAFE = re.compile(r"^\w+(?:\s\w+)*\s?$")

def time_it(pattern, text):
    start = time.perf_counter()
    pattern.match(text)
    return time.perf_counter() - start

for s in ["Maria Lopez", "a", "a b c ", "two  spaces", "", "tab\tname", "ok!"]:
    assert bool(SLOW.match(s)) == bool(SAFE.match(s)), s
times = [time_it(SLOW, "a" * n + "!") for n in (18, 20, 22)]
print("slow pattern:", [f"{t * 1000:.0f} ms" for t in times])
assert times[2] > times[0] * 3
fast = time_it(SAFE, "a" * 10_000 + "!")
print(f"safe pattern on 10,000 chars: {fast * 1000:.2f} ms")
assert fast < 0.05
```

Output:

```text
slow pattern: ['44 ms', '177 ms', '681 ms']
safe pattern on 10,000 chars: 1.01 ms
```
