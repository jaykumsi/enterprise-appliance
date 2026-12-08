import sys; sys.path.insert(0, __file__.rsplit("solutions", 1)[0])  # noqa: E702
from bank import Topic, B, I, A, E

T = Topic("RE", "26 · Regular Expressions", "python-libraries/regular-expressions",
          "Subtopics: common metacharacters, re.match, re.search, re.findall, re.split, re.sub, regex in strings and in "
          "words of a string, and patterns with metacharacters.")

# ---------------- Beginner ----------------
@T.q(B, "re.search", """
Use `re.search` to check whether the note `"Patient reports chest pain"` contains the word `pain`. Print the match position.""")
def _():
    import re
    m = re.search(r"pain", "Patient reports chest pain")
    print(bool(m), m.start(), m.group())

@T.q(B, "re.match", """
Use `re.match` to check whether claim ids `"C-5001"` and `"X-5001"` start with `C-`. Explain the difference between `match` and
`search` in a comment.""")
def _():
    import re
    print(bool(re.match(r"C-", "C-5001")), bool(re.match(r"C-", "X-5001")))
    # match only checks at the start of the string; search scans the whole string

@T.q(B, "re.findall", """
Find all numbers in `"BP 128/82, HR 72, Temp 98.6"` with `re.findall(r"\\d+")`.""")
def _():
    import re
    print(re.findall(r"\d+", "BP 128/82, HR 72, Temp 98.6"))

@T.q(B, "re.findall", """
Find all decimal or whole numbers (`\\d+(?:\\.\\d+)?`) in the same text so `98.6` stays together.""")
def _():
    import re
    print(re.findall(r"\d+(?:\.\d+)?", "BP 128/82, HR 72, Temp 98.6"))

@T.q(B, "re.split", """
Split `"Metformin, Lisinopril;Warfarin |Ibuprofen"` on commas, semicolons or pipes with optional spaces.""")
def _():
    import re
    print(re.split(r"\s*[,;|]\s*", "Metformin, Lisinopril;Warfarin |Ibuprofen"))

@T.q(B, "re.sub", """
Replace every digit in a phone number `"512-555-0101"` with `#` using `re.sub`.""")
def _():
    import re
    print(re.sub(r"\d", "#", "512-555-0101"))

@T.q(B, "re.sub", """
Collapse multiple spaces in `"maria    lopez   TX"` into a single space with `re.sub(r"\\s+", " ", ...)`.""")
def _():
    import re
    print(re.sub(r"\s+", " ", "maria    lopez   TX"))

@T.q(B, "Metacharacters", """
Test the pattern `^\\d{3}-\\d{3}-\\d{4}$` with `re.fullmatch` on each phone in PATIENTS (skip None).""")
def _():
    import re
    from amerimed import PATIENTS
    print([(p["phone"], bool(re.fullmatch(r"\d{3}-\d{3}-\d{4}", p["phone"]))) for p in PATIENTS if p["phone"]])

@T.q(B, "Metacharacters", """
Use the dot `.` and `*` to match any text between `"BP"` and `"HR"` in `"BP 128/82 sitting HR 72"`.""")
def _():
    import re
    print(re.search(r"BP(.*)HR", "BP 128/82 sitting HR 72").group(1).strip())

@T.q(B, "Metacharacters", """
Use a character class to find all upper-case words (2+ letters) like `ICU`, `ER` in `"Moved from ER to ICU, then Ward"`.""")
def _():
    import re
    print(re.findall(r"\b[A-Z]{2,}\b", "Moved from ER to ICU, then Ward"))

@T.q(B, "Regex in words of string", """
Find all words starting with `"hyper"` (case-insensitive) in `"Hypertension and hyperlipidemia, no hypoglycemia"`.""")
def _():
    import re
    print(re.findall(r"\bhyper\w*", "Hypertension and hyperlipidemia, no hypoglycemia", flags=re.IGNORECASE))

@T.q(B, "Groups", """
Use groups to extract systolic and diastolic from `"BP 152/95"` with `re.search(r"(\\d+)/(\\d+)", ...)`.""")
def _():
    import re
    m = re.search(r"(\d+)/(\d+)", "BP 152/95")
    print(int(m.group(1)), int(m.group(2)), m.groups())

@T.q(B, "Regex in string", """
Check which claim ids in CLAIMS match the pattern `C-\\d{4}`.""")
def _():
    import re
    from amerimed import CLAIMS
    print(all(re.fullmatch(r"C-\d{4}", c["claim_id"]) for c in CLAIMS))

@T.q(B, "re.findall", """
Extract all email domains from the patient emails (skip None) with a group: `@([\\w.]+)`.""")
def _():
    import re
    from amerimed import PATIENTS
    print(sorted({re.search(r"@([\w.]+)", p["email"]).group(1) for p in PATIENTS if p["email"]}))

@T.q(B, "Raw strings", """
Explain raw strings: print `len("\\\\d")` vs `len(r"\\d")` and show that `re.findall("\\\\d", "a1")` and `re.findall(r"\\d", "a1")` match.""")
def _():
    import re
    print(len("\\d"), len(r"\d"), re.findall("\\d", "a1") == re.findall(r"\d", "a1"))

# ---------------- Intermediate ----------------
@T.q(I, "Named groups", """
Parse `"PID|101|Lopez^Maria|19840312|F"` with named groups `(?P<id>...)`, `(?P<last>...)`, `(?P<first>...)` and print `groupdict()`.""")
def _():
    import re
    m = re.match(r"PID\|(?P<id>\d+)\|(?P<last>\w+)\^(?P<first>\w+)\|(?P<dob>\d{8})\|(?P<sex>[MF])", "PID|101|Lopez^Maria|19840312|F")
    print(m.groupdict())

@T.q(I, "re.sub with groups", """
Convert dates from `MM/DD/YYYY` to ISO `YYYY-MM-DD` in `"Seen 01/05/2024 and 02/02/2024"` using backreferences in `re.sub`.""")
def _():
    import re
    print(re.sub(r"(\d{2})/(\d{2})/(\d{4})", r"\3-\1-\2", "Seen 01/05/2024 and 02/02/2024"))

@T.q(I, "re.sub with function", """
Mask all but the last 4 digits of any phone number found in free text using `re.sub` with a function.""")
def _():
    import re
    note = "Call 512-555-0101 or backup 713-555-0105 after 5pm"
    print(re.sub(r"\d{3}-\d{3}-(\d{4})", lambda m: f"***-***-{m.group(1)}", note))

@T.q(I, "Compiled patterns", """
Compile a pattern for ICD-10 codes (`[A-Z]\\d{2}(?:\\.\\d{1,4}[A-Z]?)?`) and use it to find codes in a note and to validate the
keys of ICD10_CODES.""")
def _():
    import re
    from amerimed import ICD10_CODES
    icd = re.compile(r"\b[A-Z]\d{2}(?:\.\d{1,4}[A-Z]?)?\b")
    print(icd.findall("Dx: I10, E11.9; r/o S52.501A and J45.909"))
    print(all(icd.fullmatch(code) for code in ICD10_CODES))

@T.q(I, "re.finditer", """
Use `re.finditer` to print every vital sign mentioned in a note with its position: patterns like `HR 72`, `RR 18`, `SpO2 97`.""")
def _():
    import re
    note = "HR 104, RR 22, SpO2 93 on room air; recheck HR 98"
    for m in re.finditer(r"\b(HR|RR|SpO2)\s+(\d+)", note):
        print(m.group(1), m.group(2), m.span())

@T.q(I, "Flags", """
Use `re.IGNORECASE | re.MULTILINE` to find lines that start with `allergy:` in a multi-line note, regardless of case.""")
def _():
    import re
    note = "Chief complaint: rash\nALLERGY: penicillin\nallergy: latex\nMeds: none"
    print(re.findall(r"^allergy:\s*(.+)$", note, flags=re.IGNORECASE | re.MULTILINE))

@T.q(I, "Validation", """
Validate emails with a reasonable pattern and print which patient emails are valid, plus test `"bad@"`, `"a@b"`, `"x.y@z.org"`.""")
def _():
    import re
    from amerimed import PATIENTS
    email = re.compile(r"[\w.+-]+@[\w-]+(\.[\w-]+)+")
    tests = [p["email"] for p in PATIENTS if p["email"]] + ["bad@", "a@b", "x.y@z.org"]
    print([(e, bool(email.fullmatch(e))) for e in tests][-4:])

@T.q(I, "re.split with groups", """
Split a note into sentences with `re.split(r"(?<=[.!?])\\s+", text)` (lookbehind keeps the punctuation).""")
def _():
    import re
    print(re.split(r"(?<=[.!?])\s+", "Fever since Monday. Cough worse at night! Any travel? None reported."))

@T.q(I, "Greedy vs lazy", """
Show greedy vs lazy matching: extract the first `<b>...</b>` tag content from `"<b>BP</b> and <b>HR</b>"` with `.*` and `.*?`.""")
def _():
    import re
    text = "<b>BP</b> and <b>HR</b>"
    print(re.search(r"<b>(.*)</b>", text).group(1), "|", re.search(r"<b>(.*?)</b>", text).group(1))

@T.q(I, "Parsing INTAKE_LINES", """
Parse INTAKE_LINES with one regex that tolerates spaces around `|` and any case: capture id, name, dob, state. Skip non-matching
lines.""")
def _():
    import re
    from amerimed import INTAKE_LINES
    pat = re.compile(r"\s*(\d+)\s*\|\s*([A-Za-z ]+?)\s*\|\s*(\d{4}-\d{2}-\d{2})\s*\|\s*([A-Za-z]{2})\s*")
    for line in INTAKE_LINES:
        if m := pat.fullmatch(line):
            pid, name, dob, state = m.groups()
            print(int(pid), name.title(), dob, state.upper())

@T.q(I, "Anchors and boundaries", """
Count whole-word occurrences of `"ER"` in `"ER visit; transferred from ER to ICU; FERTILITY clinic"` (not inside FERTILITY) using
`\\b`.""")
def _():
    import re
    text = "ER visit; transferred from ER to ICU; FERTILITY clinic"
    print(len(re.findall(r"\bER\b", text)), len(re.findall(r"ER", text)))

@T.q(I, "Alternation", """
Normalise medication frequency abbreviations with alternation and a dict: `BID` -> twice daily, `TID` -> three times daily,
`QD|daily` -> once daily, `PRN` -> as needed.""")
def _():
    import re
    mapping = {"BID": "twice daily", "TID": "three times daily", "QD": "once daily", "DAILY": "once daily", "PRN": "as needed"}
    text = "Metformin 500mg BID; Lisinopril 10mg qd; Ibuprofen 400mg PRN; Amoxicillin TID"
    print(re.sub(r"\b(BID|TID|QD|daily|PRN)\b", lambda m: mapping[m.group(1).upper()], text, flags=re.IGNORECASE))

@T.q(I, "Extract structured data", """
Extract `(drug, dose, unit)` triples from `"Metformin 500 mg, Warfarin 5mg and Insulin 10 units"` with one regex.""")
def _():
    import re
    print(re.findall(r"([A-Z][a-z]+)\s+(\d+)\s*(mg|units?)", "Metformin 500 mg, Warfarin 5mg and Insulin 10 units"))

@T.q(I, "re.subn", """
Use `re.subn` to redact SSN-like numbers (`ddd-dd-dddd`) and report how many were redacted.""")
def _():
    import re
    text = "SSN 123-45-6789 on file; spouse 987-65-4321; phone 512-555-0101"
    print(re.subn(r"\b\d{3}-\d{2}-\d{4}\b", "[SSN]", text))

@T.q(I, "Verbose patterns", """
Write a US phone pattern in `re.VERBOSE` mode with comments that accepts `(512) 555-0101`, `512.555.0101`, `512-555-0101` and
`5125550101`. Test all four plus an invalid one.""")
def _():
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

# ---------------- Advanced ----------------
@T.q(A, "Lookarounds", """
Use lookahead/lookbehind: (a) find numbers followed by `mg` without including `mg`; (b) find prices preceded by `$`; (c) a password
check requiring a digit, upper, lower and 10+ chars in one pattern with lookaheads.""")
def _():
    import re
    print(re.findall(r"\d+(?=\s*mg)", "Metformin 500 mg, Warfarin 5mg, 10 units"))
    print(re.findall(r"(?<=\$)\d+(?:\.\d{2})?", "copay $25.00, deductible $500"))
    strong = re.compile(r"(?=.*\d)(?=.*[A-Z])(?=.*[a-z]).{10,}")
    print([bool(strong.fullmatch(p)) for p in ("AmeriMed2024", "amerimed2024", "Short1A")])

@T.q(A, "Tokenizer", """
Write a tokenizer for simple clinical formulas like `"weight * 0.4536 + (dose_mg / 2)"` using `re.finditer` with named alternatives
(NUMBER, NAME, OP, LPAREN, RPAREN, SKIP) and raise an error on unknown characters.""")
def _():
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

@T.q(A, "PHI redaction", """
Build a PHI redactor that replaces names from PATIENTS (case-insensitive, whole words), dates (`YYYY-MM-DD` and `MM/DD/YYYY`),
phone numbers and emails in a note with tags like `[NAME]`, `[DATE]`, `[PHONE]`, `[EMAIL]`. Use one combined pattern with named
groups.""")
def _():
    import re
    from amerimed import PATIENTS
    names = "|".join(sorted((re.escape(p["name"]) for p in PATIENTS), key=len, reverse=True))
    pattern = re.compile(
        rf"(?P<NAME>\b(?:{names})\b)|(?P<DATE>\b\d{{4}}-\d{{2}}-\d{{2}}\b|\b\d{{2}}/\d{{2}}/\d{{4}}\b)"
        r"|(?P<PHONE>\b\d{3}-\d{3}-\d{4}\b)|(?P<EMAIL>[\w.+-]+@[\w-]+(?:\.[\w-]+)+)", re.IGNORECASE)
    note = ("maria lopez (DOB 1984-03-12) called 512-555-0101 on 03/07/2024; "
            "email maria.lopez@example.com. James Carter is her emergency contact.")
    print(pattern.sub(lambda m: f"[{m.lastgroup}]", note))

@T.q(A, "Log parsing", """
Parse web-server style access log lines for the patient portal into dicts (ip, time, method, path, status, bytes) with a verbose
named-group regex, then count 4xx/5xx errors per path.""")
def _():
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

@T.q(A, "Catastrophic backtracking", """
Demonstrate catastrophic backtracking with `(a+)+$` on `"a" * 22 + "!"` (time it) and fix it with a simpler equivalent pattern. Print
whether the fixed version is much faster.""")
def _():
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

@T.q(A, "Template filling", """
Implement a mini template engine with regex: placeholders `{{ name }}`, `{{ dob | date }}` (filter converts to MM/DD/YYYY),
`{{ name | upper }}`. Unknown fields raise KeyError. Render a letter for PATIENTS[0].""")
def _():
    import re
    from amerimed import PATIENTS
    filters = {"upper": str.upper, "date": lambda d: f"{d[5:7]}/{d[8:10]}/{d[:4]}", None: str}

    def render(template, ctx):
        def repl(m):
            field, filt = m.group(1), m.group(2)
            return filters[filt](str(ctx[field]))
        return re.sub(r"\{\{\s*(\w+)\s*(?:\|\s*(\w+)\s*)?\}\}", repl, template)

    print(render("Dear {{ name | upper }}, born {{ dob | date }}, plan: {{insurance}}.", PATIENTS[0]))

@T.q(A, "Validation suite", """
Write validators (compiled regexes) for NPI (10 digits), US ZIP (`12345` or `12345-6789`), MRN (`MRN-` + 6 digits) and ISO date,
then validate a list of mixed records and report every failing field.""")
def _():
    import re
    rules = {"npi": re.compile(r"\d{10}"), "zip": re.compile(r"\d{5}(?:-\d{4})?"),
             "mrn": re.compile(r"MRN-\d{6}"), "date": re.compile(r"\d{4}-(0[1-9]|1[0-2])-(0[1-9]|[12]\d|3[01])")}
    records = [{"npi": "1234567893", "zip": "78701", "mrn": "MRN-000101", "date": "2024-03-01"},
               {"npi": "12345", "zip": "78701-12", "mrn": "MRN-101", "date": "2024-13-01"}]
    for i, rec in enumerate(records):
        bad = [f for f, pat in rules.items() if not pat.fullmatch(rec[f])]
        print(i, bad or "ok")

@T.q(A, "Nested structures", """
Regex cannot match arbitrarily nested parentheses. Show a pattern that handles only one level, then write a small stack-based
checker for balanced parentheses in formulas, and combine: use regex to tokenise, stack to validate.""")
def _():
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

@T.q(A, "Search and highlight", """
Write `highlight(text, terms)` that wraps every occurrence of any search term (case-insensitive, whole word, longest match first) in
`**...**` while preserving the original casing. Use `re.escape` for safety. Test with terms containing special characters like `"C++"`.""")
def _():
    import re

    def highlight(text, terms):
        pattern = "|".join(re.escape(t) for t in sorted(terms, key=len, reverse=True))
        return re.sub(rf"(?<!\w)(?:{pattern})(?!\w)", lambda m: f"**{m.group()}**", text, flags=re.IGNORECASE)

    print(highlight("Chest pain and chest tightness; knows C++ and c", ["chest pain", "chest", "C++"]))

@T.q(A, "Performance", """
Compare `str` methods with regex for simple tasks on 100,000 strings: checking `startswith("C-")` vs `re.match(r"C-")` vs a
pre-compiled pattern. Print whether the str method was fastest (it usually is).""")
def _():
    import re
    import timeit
    ids = [f"C-{i}" if i % 2 else f"X-{i}" for i in range(100_000)]
    pat = re.compile(r"C-")
    t_str = timeit.timeit(lambda: sum(s.startswith("C-") for s in ids), number=3)
    t_re = timeit.timeit(lambda: sum(bool(re.match(r"C-", s)) for s in ids), number=3)
    t_comp = timeit.timeit(lambda: sum(bool(pat.match(s)) for s in ids), number=3)
    print("str method fastest:", t_str < t_comp < t_re or t_str < min(t_re, t_comp))

@T.q(A, "Unicode", """
Show how `\\w` behaves with Unicode names (`"José Müller"`, `"Zoë"`) by default vs with `re.ASCII`, and write a pattern that
matches names with letters, spaces, hyphens and apostrophes (`"O'Brien-Smith"`).""")
def _():
    import re
    for name in ("José Müller", "Zoë", "O'Brien-Smith"):
        print(name, re.findall(r"\w+", name), re.findall(r"\w+", name, re.ASCII))
    name_pat = re.compile(r"[^\W\d_]+(?:[ '\-][^\W\d_]+)*")
    print([bool(name_pat.fullmatch(n)) for n in ("José Müller", "O'Brien-Smith", "R2D2")])

@T.q(A, "Conditional extraction", """
Extract lab results from free text in mixed formats: `"Glucose: 105 mg/dL"`, `"A1C 6.1%"`, `"K+ = 4.2 mmol/L"`. Return
`(test, value, unit)` with value as float, using one regex with optional separators and an optional unit.""")
def _():
    import re
    text = "Labs today - Glucose: 105 mg/dL; A1C 6.1%; K+ = 4.2 mmol/L; Hgb 13"
    pat = re.compile(r"(?P<test>[A-Za-z][A-Za-z0-9+]*)\s*[:=]?\s*(?P<value>\d+(?:\.\d+)?)\s*(?P<unit>%|[a-zA-Z]+/[a-zA-Z]+)?")
    print([(m["test"], float(m["value"]), m["unit"]) for m in pat.finditer(text) if m["test"] not in ("Labs",)])

@T.q(A, "Line-oriented processing", """
Convert a key-value note format into a dict where keys can repeat (collect lists) and values can continue on indented lines:
```
Allergy: penicillin
Allergy: latex
Plan: start metformin
  recheck A1C in 3 months
```""")
def _():
    import re
    from collections import defaultdict
    text = "Allergy: penicillin\nAllergy: latex\nPlan: start metformin\n  recheck A1C in 3 months\n"
    out = defaultdict(list)
    for m in re.finditer(r"^(\w+):\s*(.*(?:\n[ \t]+.*)*)", text, re.MULTILINE):
        out[m.group(1)].append(" ".join(part.strip() for part in m.group(2).splitlines()))
    print(dict(out))

@T.q(A, "Regex-based router", """
Build a URL router for a patient API: routes like `/patients/<int:pid>`, `/patients/<int:pid>/encounters/<int:eid>` and
`/claims/<str:cid>` are converted to regexes with named groups and typed conversion. Dispatch several paths.""")
def _():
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

@T.q(A, "Data cleaning", """
Clean messy phone numbers from a list (`"(512)555 0101"`, `"+1 713.555.0105"`, `"555-0101"`, `"1-800-AMERIMD"`) into
`ddd-ddd-dddd`, rejecting ones that don't have 10 digits after removing a leading country code 1. Letters map like a phone keypad.""")
def _():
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


# ---------------- Expert ----------------
@T.q(E, "Patterns with metacharacters (validating ICD-10 codes)", r"""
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
```""")
def _():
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


@T.q(E, "re.sub with a function (PHI scrubbing)", r"""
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
```""")
def _():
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


@T.q(E, "re.findall and re.finditer (parsing HL7 messages)", r"""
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
```""")
def _():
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


@T.q(E, "re.split and lookarounds", r"""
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
```""")
def _():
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


@T.q(E, "Regex performance (catastrophic backtracking)", r"""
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
```""")
def _():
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
