# 26 · Regular Expressions

[All topics](README.md) · [Practice data](DATA_GUIDE.md) · Study material: [python-libraries/regular-expressions](https://github.com/tinitiateprime/python/tree/main/python-libraries/regular-expressions)

Subtopics: common metacharacters, re.match, re.search, re.findall, re.split, re.sub, regex in strings and in words of a string, and patterns with metacharacters.

Put `amerimed.py` in the same folder as your answer file and start with `from amerimed import *` whenever a question uses PATIENTS, ENCOUNTERS, CLAIMS or the other practice data.

## Beginner

### RE-B01 · re.search

Use `re.search` to check whether the note `"Patient reports chest pain"` contains the word `pain`. Print the match position.

### RE-B02 · re.match

Use `re.match` to check whether claim ids `"C-5001"` and `"X-5001"` start with `C-`. Explain the difference between `match` and
`search` in a comment.

### RE-B03 · re.findall

Find all numbers in `"BP 128/82, HR 72, Temp 98.6"` with `re.findall(r"\d+")`.

### RE-B04 · re.findall

Find all decimal or whole numbers (`\d+(?:\.\d+)?`) in the same text so `98.6` stays together.

### RE-B05 · re.split

Split `"Metformin, Lisinopril;Warfarin |Ibuprofen"` on commas, semicolons or pipes with optional spaces.

### RE-B06 · re.sub

Replace every digit in a phone number `"512-555-0101"` with `#` using `re.sub`.

### RE-B07 · re.sub

Collapse multiple spaces in `"maria    lopez   TX"` into a single space with `re.sub(r"\s+", " ", ...)`.

### RE-B08 · Metacharacters

Test the pattern `^\d{3}-\d{3}-\d{4}$` with `re.fullmatch` on each phone in PATIENTS (skip None).

### RE-B09 · Metacharacters

Use the dot `.` and `*` to match any text between `"BP"` and `"HR"` in `"BP 128/82 sitting HR 72"`.

### RE-B10 · Metacharacters

Use a character class to find all upper-case words (2+ letters) like `ICU`, `ER` in `"Moved from ER to ICU, then Ward"`.

### RE-B11 · Regex in words of string

Find all words starting with `"hyper"` (case-insensitive) in `"Hypertension and hyperlipidemia, no hypoglycemia"`.

### RE-B12 · Groups

Use groups to extract systolic and diastolic from `"BP 152/95"` with `re.search(r"(\d+)/(\d+)", ...)`.

### RE-B13 · Regex in string

Check which claim ids in CLAIMS match the pattern `C-\d{4}`.

### RE-B14 · re.findall

Extract all email domains from the patient emails (skip None) with a group: `@([\w.]+)`.

### RE-B15 · Raw strings

Explain raw strings: print `len("\\d")` vs `len(r"\d")` and show that `re.findall("\\d", "a1")` and `re.findall(r"\d", "a1")` match.

## Intermediate

### RE-I01 · Named groups

Parse `"PID|101|Lopez^Maria|19840312|F"` with named groups `(?P<id>...)`, `(?P<last>...)`, `(?P<first>...)` and print `groupdict()`.

### RE-I02 · re.sub with groups

Convert dates from `MM/DD/YYYY` to ISO `YYYY-MM-DD` in `"Seen 01/05/2024 and 02/02/2024"` using backreferences in `re.sub`.

### RE-I03 · re.sub with function

Mask all but the last 4 digits of any phone number found in free text using `re.sub` with a function.

### RE-I04 · Compiled patterns

Compile a pattern for ICD-10 codes (`[A-Z]\d{2}(?:\.\d{1,4}[A-Z]?)?`) and use it to find codes in a note and to validate the
keys of ICD10_CODES.

### RE-I05 · re.finditer

Use `re.finditer` to print every vital sign mentioned in a note with its position: patterns like `HR 72`, `RR 18`, `SpO2 97`.

### RE-I06 · Flags

Use `re.IGNORECASE | re.MULTILINE` to find lines that start with `allergy:` in a multi-line note, regardless of case.

### RE-I07 · Validation

Validate emails with a reasonable pattern and print which patient emails are valid, plus test `"bad@"`, `"a@b"`, `"x.y@z.org"`.

### RE-I08 · re.split with groups

Split a note into sentences with `re.split(r"(?<=[.!?])\s+", text)` (lookbehind keeps the punctuation).

### RE-I09 · Greedy vs lazy

Show greedy vs lazy matching: extract the first `<b>...</b>` tag content from `"<b>BP</b> and <b>HR</b>"` with `.*` and `.*?`.

### RE-I10 · Parsing INTAKE_LINES

Parse INTAKE_LINES with one regex that tolerates spaces around `|` and any case: capture id, name, dob, state. Skip non-matching
lines.

### RE-I11 · Anchors and boundaries

Count whole-word occurrences of `"ER"` in `"ER visit; transferred from ER to ICU; FERTILITY clinic"` (not inside FERTILITY) using
`\b`.

### RE-I12 · Alternation

Normalise medication frequency abbreviations with alternation and a dict: `BID` -> twice daily, `TID` -> three times daily,
`QD|daily` -> once daily, `PRN` -> as needed.

### RE-I13 · Extract structured data

Extract `(drug, dose, unit)` triples from `"Metformin 500 mg, Warfarin 5mg and Insulin 10 units"` with one regex.

### RE-I14 · re.subn

Use `re.subn` to redact SSN-like numbers (`ddd-dd-dddd`) and report how many were redacted.

### RE-I15 · Verbose patterns

Write a US phone pattern in `re.VERBOSE` mode with comments that accepts `(512) 555-0101`, `512.555.0101`, `512-555-0101` and
`5125550101`. Test all four plus an invalid one.

## Advanced

### RE-A01 · Lookarounds

Use lookahead/lookbehind: (a) find numbers followed by `mg` without including `mg`; (b) find prices preceded by `$`; (c) a password
check requiring a digit, upper, lower and 10+ chars in one pattern with lookaheads.

### RE-A02 · Tokenizer

Write a tokenizer for simple clinical formulas like `"weight * 0.4536 + (dose_mg / 2)"` using `re.finditer` with named alternatives
(NUMBER, NAME, OP, LPAREN, RPAREN, SKIP) and raise an error on unknown characters.

### RE-A03 · PHI redaction

Build a PHI redactor that replaces names from PATIENTS (case-insensitive, whole words), dates (`YYYY-MM-DD` and `MM/DD/YYYY`),
phone numbers and emails in a note with tags like `[NAME]`, `[DATE]`, `[PHONE]`, `[EMAIL]`. Use one combined pattern with named
groups.

### RE-A04 · Log parsing

Parse web-server style access log lines for the patient portal into dicts (ip, time, method, path, status, bytes) with a verbose
named-group regex, then count 4xx/5xx errors per path.

### RE-A05 · Catastrophic backtracking

Demonstrate catastrophic backtracking with `(a+)+$` on `"a" * 22 + "!"` (time it) and fix it with a simpler equivalent pattern. Print
whether the fixed version is much faster.

### RE-A06 · Template filling

Implement a mini template engine with regex: placeholders `{{ name }}`, `{{ dob | date }}` (filter converts to MM/DD/YYYY),
`{{ name | upper }}`. Unknown fields raise KeyError. Render a letter for PATIENTS[0].

### RE-A07 · Validation suite

Write validators (compiled regexes) for NPI (10 digits), US ZIP (`12345` or `12345-6789`), MRN (`MRN-` + 6 digits) and ISO date,
then validate a list of mixed records and report every failing field.

### RE-A08 · Nested structures

Regex cannot match arbitrarily nested parentheses. Show a pattern that handles only one level, then write a small stack-based
checker for balanced parentheses in formulas, and combine: use regex to tokenise, stack to validate.

### RE-A09 · Search and highlight

Write `highlight(text, terms)` that wraps every occurrence of any search term (case-insensitive, whole word, longest match first) in
`**...**` while preserving the original casing. Use `re.escape` for safety. Test with terms containing special characters like `"C++"`.

### RE-A10 · Performance

Compare `str` methods with regex for simple tasks on 100,000 strings: checking `startswith("C-")` vs `re.match(r"C-")` vs a
pre-compiled pattern. Print whether the str method was fastest (it usually is).

### RE-A11 · Unicode

Show how `\w` behaves with Unicode names (`"José Müller"`, `"Zoë"`) by default vs with `re.ASCII`, and write a pattern that
matches names with letters, spaces, hyphens and apostrophes (`"O'Brien-Smith"`).

### RE-A12 · Conditional extraction

Extract lab results from free text in mixed formats: `"Glucose: 105 mg/dL"`, `"A1C 6.1%"`, `"K+ = 4.2 mmol/L"`. Return
`(test, value, unit)` with value as float, using one regex with optional separators and an optional unit.

### RE-A13 · Line-oriented processing

Convert a key-value note format into a dict where keys can repeat (collect lists) and values can continue on indented lines:
```
Allergy: penicillin
Allergy: latex
Plan: start metformin
  recheck A1C in 3 months
```

### RE-A14 · Regex-based router

Build a URL router for a patient API: routes like `/patients/<int:pid>`, `/patients/<int:pid>/encounters/<int:eid>` and
`/claims/<str:cid>` are converted to regexes with named groups and typed conversion. Dispatch several paths.

### RE-A15 · Data cleaning

Clean messy phone numbers from a list (`"(512)555 0101"`, `"+1 713.555.0105"`, `"555-0101"`, `"1-800-AMERIMD"`) into
`ddd-ddd-dddd`, rejecting ones that don't have 10 digits after removing a leading country code 1. Letters map like a phone keypad.
