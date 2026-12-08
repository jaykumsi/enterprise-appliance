# 05 · Python Strings — instructor solutions

[Instructor index](README.md) · [Student questions](../questions/05_strings.md) · Source: [05_strings.py](05_strings.py)

Reference answers only: any answer that produces the same result is acceptable. Output shown is from an actual run against `amerimed.py`.

## Beginner

### STR-B01 · Creation

Create the name `"Aisha Khan"` with single quotes, double quotes and triple quotes. Print all three and check they are equal.

```python
a, b, c = 'Aisha Khan', "Aisha Khan", """Aisha Khan"""
print(a, b, c, a == b == c)
```

Output:

```text
Aisha Khan Aisha Khan Aisha Khan True
```

### STR-B02 · Indexing

For `name = "Robert Chen"` print the first character, the last character (negative index) and the character at index 7.

```python
name = "Robert Chen"
print(name[0], name[-1], name[7])
```

Output:

```text
R n C
```

### STR-B03 · Slicing

From `dob = "1984-03-12"` slice out the year, month and day into three variables and print them.

```python
dob = "1984-03-12"
year, month, day = dob[:4], dob[5:7], dob[8:]
print(year, month, day)
```

Output:

```text
1984 03 12
```

### STR-B04 · Slicing

Reverse the claim id `"C-5003"` with slicing and print every second character of `"AMERIMED"`.

```python
print("C-5003"[::-1], "AMERIMED"[::2])
```

Output:

```text
3005-C AEIE
```

### STR-B05 · Concatenation

Join first name `"Emily"` and last name `"Davis"` with a space using `+`, and repeat `"-"` 20 times with `*`.

```python
print("Emily" + " " + "Davis")
print("-" * 20)
```

Output:

```text
Emily Davis
--------------------
```

### STR-B06 · Case conversion

For `"maria LOPEZ"` print `.upper()`, `.lower()`, `.title()`, `.capitalize()` and `.swapcase()`.

```python
s = "maria LOPEZ"
print(s.upper(), s.lower(), s.title(), s.capitalize(), s.swapcase(), sep=" | ")
```

Output:

```text
MARIA LOPEZ | maria lopez | Maria Lopez | Maria lopez | MARIA lopez
```

### STR-B07 · Checking methods

For the strings `"101"`, `"10a"`, `"Maria"`, `"   "` print the results of `.isdigit()`, `.isalpha()` and `.isspace()`.

```python
for s in ["101", "10a", "Maria", "   "]:
    print(repr(s), s.isdigit(), s.isalpha(), s.isspace())
```

Output:

```text
'101' True False False
'10a' False False False
'Maria' False True False
'   ' False False True
```

### STR-B08 · Stripping

Clean `"   102|JAMES CARTER   "` with `.strip()`, `.lstrip()` and `.rstrip()` and print each result inside brackets.

```python
s = "   102|JAMES CARTER   "
print(f"[{s.strip()}] [{s.lstrip()}] [{s.rstrip()}]")
```

Output:

```text
[102|JAMES CARTER] [102|JAMES CARTER   ] [   102|JAMES CARTER]
```

### STR-B09 · Justify and padding

Print the patient id `"7"` padded with zeros to 5 digits using `.zfill()`, and `"ICU"` with `.ljust(10, ".")`,
`.rjust(10, ".")` and `.center(10, "*")`.

```python
print("7".zfill(5), "ICU".ljust(10, "."), "ICU".rjust(10, "."), "ICU".center(10, "*"))
```

Output:

```text
00007 ICU....... .......ICU ***ICU****
```

### STR-B10 · Searching

In `"Patient reports chest pain and shortness of breath"` find the index of `"pain"`, count the letter `"s"`, and check
whether it starts with `"Patient"` and ends with `"breath"`.

```python
note = "Patient reports chest pain and shortness of breath"
print(note.find("pain"), note.count("s"), note.startswith("Patient"), note.endswith("breath"))
```

Output:

```text
22 5 True True
```

### STR-B11 · Misc methods

Split `"Metformin,Lisinopril,Atorvastatin"` into a list, then join it back with `" + "`.

```python
drugs = "Metformin,Lisinopril,Atorvastatin".split(",")
print(drugs, " + ".join(drugs))
```

Output:

```text
['Metformin', 'Lisinopril', 'Atorvastatin'] Metformin + Lisinopril + Atorvastatin
```

### STR-B12 · Misc methods

Replace `"ER"` with `"Emergency Room"` in `"Patient moved to ER at 10:15"`.

```python
print("Patient moved to ER at 10:15".replace("ER", "Emergency Room"))
```

Output:

```text
Patient moved to Emergency Room at 10:15
```

### STR-B13 · Formatting

Print `Claim C-5001: billed $180.00, paid $144.00` using an f-string with values from `CLAIMS[0]`.

```python
from amerimed import CLAIMS
c = CLAIMS[0]
print(f"Claim {c['claim_id']}: billed ${c['billed']:.2f}, paid ${c['paid']:.2f}")
```

Output:

```text
Claim C-5001: billed $180.00, paid $144.00
```

### STR-B14 · Operations

Print the length of each provider name and check whether `"Dr."` is in each name using `in`.

```python
from amerimed import PROVIDERS
for p in PROVIDERS:
    print(p["name"], len(p["name"]), "Dr." in p["name"])
```

Output:

```text
Dr. Priya Nair 14 True
Dr. Thomas Reed 15 True
Dr. Laura Kim 13 True
Dr. Samuel Ortiz 16 True
```

### STR-B15 · Immutability

Try to change the first letter of `name = "maria"` with `name[0] = "M"` (catch the TypeError), then build the corrected
string with slicing.

```python
name = "maria"
try:
    name[0] = "M"
except TypeError as e:
    print("TypeError:", e)
print("M" + name[1:])
```

Output:

```text
TypeError: 'str' object does not support item assignment
Maria
```

## Intermediate

### STR-I01 · Misc methods

Get the first names and last names of all `PATIENTS` using `.split()` and print `Last, First` for each.

```python
from amerimed import PATIENTS
for p in PATIENTS:
    first, last = p["name"].split(maxsplit=1)
    print(f"{last}, {first}")
```

Output:

```text
Lopez, Maria
Carter, James
Khan, Aisha
Chen, Robert
Davis, Emily
Wilson, David
Rossi, Sofia
Brown, Michael
```

### STR-I02 · Stripping

Clean every line in `INTAKE_LINES`: strip spaces around each `|`-separated field, title-case the name, upper-case the state.
Skip lines without `|`. Print the cleaned lines joined with `|`.

```python
from amerimed import INTAKE_LINES
for line in INTAKE_LINES:
    if "|" not in line:
        continue
    pid, name, dob, state = [f.strip() for f in line.split("|")]
    print("|".join([pid, name.title(), dob, state.upper()]))
```

Output:

```text
101|Maria Lopez|1984-03-12|TX
102|James Carter|1959-11-02|NY
103|Aisha Khan|1992-07-25|IL
104|Robert Chen|1975-01-30|CA
```

### STR-I03 · Searching

Extract the domain from each patient email (text after `@`) using `.partition()` or `.split()`; print `"(none)"` for None.

```python
from amerimed import PATIENTS
for p in PATIENTS:
    print(p["patient_id"], p["email"].partition("@")[2] if p["email"] else "(none)")
```

Output:

```text
101 example.com
102 example.com
103 example.com
104 (none)
105 example.com
106 example.com
107 example.com
108 example.com
```

### STR-I04 · Checking methods

Validate phone numbers in `PATIENTS`: valid means format `ddd-ddd-dddd`. Check with `.split("-")`, `len` and `.isdigit()`
(no regex). Print each phone and valid/invalid/missing.

```python
from amerimed import PATIENTS

def valid(phone):
    parts = phone.split("-")
    return [len(x) for x in parts] == [3, 3, 4] and all(x.isdigit() for x in parts)

for p in PATIENTS:
    ph = p["phone"]
    print(ph, "missing" if ph is None else "valid" if valid(ph) else "invalid")
```

Output:

```text
512-555-0101 valid
212-555-0102 valid
312-555-0103 valid
415-555-0104 valid
713-555-0105 valid
None missing
619-555-0107 valid
718-555-0108 valid
```

### STR-I05 · Formatting

Create patient initials (`"ML"` for Maria Lopez) and a username `lastname + first initial` lowercase (`lopezm`) for all patients.

```python
from amerimed import PATIENTS
for p in PATIENTS:
    parts = p["name"].split()
    print("".join(w[0] for w in parts), (parts[-1] + parts[0][0]).lower())
```

Output:

```text
ML lopezm
JC carterj
AK khana
RC chenr
ED davise
DW wilsond
SR rossis
MB brownm
```

### STR-I06 · Operations

Count how many times each vowel appears across all patient names (case-insensitive). Print a dict.

```python
from amerimed import PATIENTS
text = " ".join(p["name"] for p in PATIENTS).lower()
print({v: text.count(v) for v in "aeiou"})
```

Output:

```text
{'a': 11, 'e': 7, 'i': 9, 'o': 6, 'u': 0}
```

### STR-I07 · Slicing

Mask all but the last 4 digits of each phone number with `*` using slicing and `len`, keeping dashes:
`512-555-0101` -> `***-***-0101`.

```python
from amerimed import PATIENTS
for p in PATIENTS:
    ph = p["phone"]
    if ph:
        print("".join("*" if ch.isdigit() else ch for ch in ph[:-4]) + ph[-4:])
```

Output:

```text
***-***-0101
***-***-0102
***-***-0103
***-***-0104
***-***-0105
***-***-0107
***-***-0108
```

### STR-I08 · Misc methods

Use `str.maketrans` and `.translate` to remove the characters `"-() "` from `"(512) 555-0101"` and keep only digits.

```python
print("(512) 555-0101".translate(str.maketrans("", "", "-() ")))
```

Output:

```text
5125550101
```

### STR-I09 · Searching

Find every position of the word `"pain"` in the note `"pain in chest; pain radiates; no pain at rest"` using `.find`
in a loop with a start index.

```python
note = "pain in chest; pain radiates; no pain at rest"
pos, found = note.find("pain"), []
while pos != -1:
    found.append(pos)
    pos = note.find("pain", pos + 1)
print(found)
```

Output:

```text
[0, 15, 33]
```

### STR-I10 · Justify and padding

Print a fixed-width (40 chars) prescription label for each row in `PRESCRIPTIONS`: drug left-justified (20),
dose right-justified (8) and days right-justified (8) using `ljust/rjust`.

```python
from amerimed import PRESCRIPTIONS
for rx in PRESCRIPTIONS:
    print(rx["drug"].ljust(20) + f"{rx['dose_mg']}mg".rjust(8) + f"{rx['days']}d".rjust(8))
```

Output:

```text
Metformin              500mg     90d
Atorvastatin            20mg     30d
Lisinopril              10mg     30d
Ibuprofen              400mg     10d
Warfarin                 5mg     60d
Amoxicillin            500mg      7d
Lisinopril              10mg     90d
```

### STR-I11 · Case conversion

Compare names case-insensitively: check whether `"JAMES CARTER"` matches any name in `PATIENTS` using `.casefold()`.

```python
from amerimed import PATIENTS
target = "JAMES CARTER".casefold()
print([p["patient_id"] for p in PATIENTS if p["name"].casefold() == target])
```

Output:

```text
[102]
```

### STR-I12 · Misc methods

Split a multi-line clinical note into lines with `.splitlines()`, number them, and drop empty lines.

```python
note = "Chief complaint: fever\n\nHR 104\nTemp 101.3F\n"
for i, line in enumerate((l for l in note.splitlines() if l.strip()), 1):
    print(i, line)
```

Output:

```text
1 Chief complaint: fever
2 HR 104
3 Temp 101.3F
```

### STR-I13 · Operations

Check whether a string is a palindrome ignoring case and non-letters. Test with `"Nurses run"`, `"Level"` and `"AmeriMed"`.

```python
def is_pal(s):
    letters = [c.lower() for c in s if c.isalpha()]
    return letters == letters[::-1]

print([is_pal(s) for s in ["Nurses run", "Level", "AmeriMed"]])
```

Output:

```text
[True, True, False]
```

### STR-I14 · Formatting

Build an address-label string for each provider with a multi-line f-string: name, specialty (upper), department in brackets.

```python
from amerimed import PROVIDERS
for p in PROVIDERS:
    print(f"{p['name']}\n{p['specialty'].upper()}\n[{p['department']}]\n")
```

Output:

```text
Dr. Priya Nair
CARDIOLOGY
[Heart Center]

Dr. Thomas Reed
FAMILY MEDICINE
[Primary Care]

Dr. Laura Kim
EMERGENCY
[Emergency]

Dr. Samuel Ortiz
ORTHOPEDICS
[Surgery]
```

### STR-I15 · Concatenation

Build a comma-separated list of all drugs per patient (from `PRESCRIPTIONS`) using `join`, not `+` in a loop. Print
`patient_id: drug1, drug2`.

```python
from amerimed import PRESCRIPTIONS
drugs = {}
for rx in PRESCRIPTIONS:
    drugs.setdefault(rx["patient_id"], []).append(rx["drug"])
for pid, names in drugs.items():
    print(f"{pid}: {', '.join(names)}")
```

Output:

```text
101: Metformin, Lisinopril
102: Atorvastatin, Lisinopril
104: Ibuprofen
106: Warfarin
107: Amoxicillin
```

## Advanced

### STR-A01 · Misc methods

Write `parse_note(note)` that turns `"BP: 128/82; HR: 72; Temp: 98.6F; Notes: stable, eating well"` into a dict
(`{"bp": "128/82", "hr": "72", ...}`). Keys lower-case, values stripped; only split on the FIRST `:` of each part.

```python
def parse_note(note):
    out = {}
    for part in note.split(";"):
        if ":" in part:
            key, _, value = part.partition(":")
            out[key.strip().lower()] = value.strip()
    return out

print(parse_note("BP: 128/82; HR: 72; Temp: 98.6F; Notes: stable, eating well"))
```

Output:

```text
{'bp': '128/82', 'hr': '72', 'temp': '98.6F', 'notes': 'stable, eating well'}
```

### STR-A02 · Operations

Write `wrap_note(text, width)` that wraps a long note into lines of at most `width` characters without splitting words
(do it by hand, then compare with `textwrap.wrap`).

```python
import textwrap
note = "Patient presents with intermittent chest pain radiating to the left arm, worse on exertion."

def wrap_note(text, width):
    lines, line = [], ""
    for word in text.split():
        if line and len(line) + 1 + len(word) > width:
            lines.append(line)
            line = word
        else:
            line = f"{line} {word}".strip()
    return lines + ([line] if line else [])

print(wrap_note(note, 30))
print(wrap_note(note, 30) == textwrap.wrap(note, 30))
```

Output:

```text
['Patient presents with', 'intermittent chest pain', 'radiating to the left arm,', 'worse on exertion.']
True
```

### STR-A03 · Searching

Compute the Levenshtein edit distance between two names (dynamic programming) and use it to find likely duplicates among
`["Maria Lopez", "Mария Lopez", "Maria Lopes", "James Carter", "Jame Carter"]` with distance <= 2.

```python
from itertools import combinations

def lev(a, b):
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]

names = ["Maria Lopez", "Mария Lopez", "Maria Lopes", "James Carter", "Jame Carter"]
for a, b in combinations(names, 2):
    if (d := lev(a.lower(), b.lower())) <= 2:
        print(a, "~", b, d)
```

Output:

```text
Maria Lopez ~ Maria Lopes 1
James Carter ~ Jame Carter 1
```

### STR-A04 · Formatting

Build an HL7-like segment string from `PATIENTS[0]`: `PID|1||101||Lopez^Maria||19840312|F`. Then write the reverse
`parse_pid(segment)` that returns a dict with id, last, first, dob (ISO) and gender.

```python
from amerimed import PATIENTS
p = PATIENTS[0]
first, last = p["name"].split()
seg = f"PID|1||{p['patient_id']}||{last}^{first}||{p['dob'].replace('-', '')}|{p['gender']}"
print(seg)

def parse_pid(segment):
    f = segment.split("|")
    last, first = f[5].split("^")
    d = f[7]
    return {"id": int(f[3]), "last": last, "first": first, "dob": f"{d[:4]}-{d[4:6]}-{d[6:]}", "gender": f[8]}

print(parse_pid(seg))
```

Output:

```text
PID|1||101||Lopez^Maria||19840312|F
{'id': 101, 'last': 'Lopez', 'first': 'Maria', 'dob': '1984-03-12', 'gender': 'F'}
```

### STR-A05 · Case conversion

Write `to_snake(name)` and `to_camel(name)` converters: `"PatientID"` -> `"patient_id"`, `"encounterType"` ->
`"encounter_type"`, `"claim_id"` -> `"claimId"`. Handle acronyms like `"HTTPResponseCode"` -> `"http_response_code"`.

```python
import re

def to_snake(name):
    name = re.sub(r"([A-Z]+)([A-Z][a-z])", r"\1_\2", name)
    return re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", name).lower()

def to_camel(name):
    first, *rest = name.split("_")
    return first + "".join(w.title() for w in rest)

print([to_snake(n) for n in ["PatientID", "encounterType", "HTTPResponseCode"]], to_camel("claim_id"))
```

Output:

```text
['patient_id', 'encounter_type', 'http_response_code'] claimId
```

### STR-A06 · Operations

Implement run-length encoding for a heart-monitor signal string like `"NNNNAANNNNNVV"` -> `"4N2A5N2V"` and the decoder.
Verify the round trip.

```python
from itertools import groupby

def encode(s):
    return "".join(f"{len(list(g))}{ch}" for ch, g in groupby(s))

def decode(s):
    import re
    return "".join(ch * int(n) for n, ch in re.findall(r"(\d+)(\D)", s))

sig = "NNNNAANNNNNVV"
print(encode(sig), decode(encode(sig)) == sig)
```

Output:

```text
4N2A5N2V True
```

### STR-A07 · Checking methods

Validate a US NPI-style 10-digit provider number with the Luhn check (prefix `"80840"` before applying Luhn). Write
`valid_npi(npi)` and test `"1234567893"` (valid) and `"1234567890"` (invalid).

```python
def luhn_ok(digits):
    total = 0
    for i, d in enumerate(reversed(digits)):
        n = int(d)
        if i % 2 == 1:
            n = n * 2 - 9 if n * 2 > 9 else n * 2
        total += n
    return total % 10 == 0

def valid_npi(npi):
    return len(npi) == 10 and npi.isdigit() and luhn_ok("80840" + npi)

print(valid_npi("1234567893"), valid_npi("1234567890"))
```

Output:

```text
True False
```

### STR-A08 · Misc methods

Redact PHI from a free-text note without regex: replace every patient name from `PATIENTS` (case-insensitive) with
`[PATIENT]`. Note: `"maria lopez called about MARIA LOPEZ's refill"`.

```python
from amerimed import PATIENTS
note = "maria lopez called about MARIA LOPEZ's refill; James Carter is her neighbour"
for p in PATIENTS:
    target = p["name"].lower()
    out, i = [], 0
    while (j := note.lower().find(target, i)) != -1:
        out.append(note[i:j] + "[PATIENT]")
        i = j + len(target)
    note = "".join(out) + note[i:]
print(note)
```

Output:

```text
[PATIENT] called about [PATIENT]'s refill; [PATIENT] is her neighbour
```

### STR-A09 · Formatting

Generate a fixed-width text file record (like old billing systems): claim id (10, left), payer (12, left), billed in
cents (10, zero-padded right). Then parse the record back using slicing. Round-trip all `CLAIMS`.

```python
from amerimed import CLAIMS
for c in CLAIMS:
    rec = f"{c['claim_id']:<10}{c['payer']:<12}{round(c['billed'] * 100):010d}"
    back = (rec[:10].rstrip(), rec[10:22].rstrip(), int(rec[22:32]) / 100)
    assert back == (c["claim_id"], c["payer"], c["billed"])
    print(repr(rec))
```

Output:

```text
'C-5001    Medicare    0000018000'
'C-5002    Aetna       0000540000'
'C-5003    Cigna       0000125050'
'C-5004    Medicare    0000032000'
'C-5005    Medicaid    0000890000'
'C-5006    Aetna       0000015000'
'C-5007    Medicare    0000210000'
'C-5008    Aetna       0000098000'
```

### STR-A10 · Searching

Write `soundex(name)` (American Soundex: keep first letter, map consonants to digits, drop vowels/h/w/y, collapse
duplicates, pad to 4). Show that `"Robert"` and `"Rupert"` share a code, and code all patient last names.

```python
from amerimed import PATIENTS
codes = {c: str(d) for d, letters in enumerate(["bfpv", "cgjkqsxz", "dt", "l", "mn", "r"], 1) for c in letters}

def soundex(name):
    name = name.lower()
    out, prev = name[0].upper(), codes.get(name[0])
    for ch in name[1:]:
        code = codes.get(ch)
        if code and code != prev:
            out += code
        if ch not in "hw":
            prev = code
    return (out + "000")[:4]

print(soundex("Robert"), soundex("Rupert"))
print({p["name"].split()[-1]: soundex(p["name"].split()[-1]) for p in PATIENTS})
```

Output:

```text
R163 R163
{'Lopez': 'L120', 'Carter': 'C636', 'Khan': 'K500', 'Chen': 'C500', 'Davis': 'D120', 'Wilson': 'W425', 'Rossi': 'R200', 'Brown': 'B650'}
```

### STR-A11 · Concatenation

Show why `+=` in a loop can be slow for building large strings: time building a 100,000-item string with `+=` vs
`"".join(...)` vs `io.StringIO`. Print which is fastest (results may vary) and the final lengths.

```python
import io
import timeit
n = 100_000

def plus():
    s = ""
    for i in range(n):
        s += "x"
    return s

def join():
    return "".join("x" for _ in range(n))

def sio():
    b = io.StringIO()
    for _ in range(n):
        b.write("x")
    return b.getvalue()

t = {f.__name__: timeit.timeit(f, number=3) for f in (plus, join, sio)}
print({k: len(f()) for k, f in (("plus", plus), ("join", join), ("sio", sio))}, "fastest:", min(t, key=t.get))
```

Output:

```text
{'plus': 100000, 'join': 100000, 'sio': 100000} fastest: sio
```

### STR-A12 · Slicing

Write `chunk(text, size)` that splits a long base64-like string into chunks of `size` with slicing (like PEM files use 64
chars per line), and `unchunk` that rebuilds it. Use `"AMERIMED" * 20` and size 16.

```python
def chunk(text, size):
    return [text[i:i + size] for i in range(0, len(text), size)]

def unchunk(lines):
    return "".join(lines)

data = "AMERIMED" * 20
parts = chunk(data, 16)
print(len(parts), parts[0], unchunk(parts) == data)
```

Output:

```text
10 AMERIMEDAMERIMED True
```

### STR-A13 · Formatting

Create a "discharge summary" report string using `textwrap.dedent` and `textwrap.indent` from a template, filling it with
the patient's name, their encounters (id, date, type) and prescriptions. Print it for patient 101.

```python
import textwrap
from amerimed import ENCOUNTERS, PATIENTS, PRESCRIPTIONS
pid = 101
p = next(x for x in PATIENTS if x["patient_id"] == pid)
enc = "\n".join(f"- {e['encounter_id']} {e['date']} {e['type']}" for e in ENCOUNTERS if e["patient_id"] == pid)
rx = "\n".join(f"- {r['drug']} {r['dose_mg']} mg for {r['days']} days" for r in PRESCRIPTIONS if r["patient_id"] == pid)
report = textwrap.dedent(f"""\
    DISCHARGE SUMMARY: {p['name']} ({pid})
    Encounters:
    {{enc}}
    Medications:
    {{rx}}""").format(enc=textwrap.indent(enc, "  "), rx=textwrap.indent(rx, "  "))
print(report)
```

Output:

```text
DISCHARGE SUMMARY: Maria Lopez (101)
Encounters:
  - 1001 2024-01-05 Outpatient
  - 1004 2024-02-02 Outpatient
Medications:
  - Metformin 500 mg for 90 days
  - Lisinopril 10 mg for 90 days
```

### STR-A14 · Checking methods

Write `password_strength(pw)` for the staff portal: at least 12 chars, one upper, one lower, one digit, one symbol
(non-alphanumeric), no 3 identical characters in a row. Return a list of failed rules. Test 4 passwords.

```python
def password_strength(pw):
    rules = {
        "length>=12": len(pw) >= 12,
        "upper": any(c.isupper() for c in pw),
        "lower": any(c.islower() for c in pw),
        "digit": any(c.isdigit() for c in pw),
        "symbol": any(not c.isalnum() for c in pw),
        "no-triple": not any(pw[i] == pw[i + 1] == pw[i + 2] for i in range(len(pw) - 2)),
    }
    return [name for name, ok in rules.items() if not ok]

for pw in ["password", "Nurse2024!", "AmeriMed#2024ok", "Aaaa1111!!!!bb"]:
    print(pw, password_strength(pw) or "strong")
```

Output:

```text
password ['length>=12', 'upper', 'digit', 'symbol']
Nurse2024! ['length>=12']
AmeriMed#2024ok strong
Aaaa1111!!!!bb ['no-triple']
```

### STR-A15 · Operations

Find the most common word (ignoring case, punctuation and stop-words `{"the","and","of","a","to","in"}`) in a set of
clinical notes, without `collections.Counter`.

```python
notes = ["Fever and cough for 3 days.", "Cough worse at night; fever spikes.", "The fever resolved, cough remains."]
stop = {"the", "and", "of", "a", "to", "in", "for", "at"}
counts = {}
for note in notes:
    for word in note.lower().split():
        w = word.strip(".,;:!?")
        if w and w not in stop and not w.isdigit():
            counts[w] = counts.get(w, 0) + 1
top = max(counts, key=counts.get)
print(top, counts[top], counts)
```

Output:

```text
fever 3 {'fever': 3, 'cough': 3, 'days': 1, 'worse': 1, 'night': 1, 'spikes': 1, 'resolved': 1, 'remains': 1}
```

## Expert

### STR-E01 · Stripping, case conversion, split/join

Parse `INTAKE_LINES` into clean records **without regex**. Write `parse_intake(lines)` returning `(good, bad)`:
`good` is a list of dicts `{"patient_id": int, "name": "Title Case", "dob": str, "state": "UPPER"}` and `bad` is a
list of `(line_number, reason)` for lines without exactly 4 `|`-separated fields or with a non-numeric id. Names like
`"o'brien-SMITH"` must become `"O'Brien-Smith"`. Capitalise the first letter after a space, `-` or `'` yourself instead of calling `str.title()`.

Acceptance checks:

```python
from amerimed import INTAKE_LINES
good, bad = parse_intake(INTAKE_LINES + ["105 | o'brien-SMITH | 2001-09-14 | tx", "x1 | A | 2000-01-01 | TX"])
assert [g["patient_id"] for g in good] == [101, 102, 103, 104, 105]
assert good[1] == {"patient_id": 102, "name": "James Carter", "dob": "1959-11-02", "state": "NY"}
assert good[-1]["name"] == "O'Brien-Smith"
assert bad == [(4, "expected 4 fields, got 1"), (7, "patient id is not a number: 'x1'")]
```

```python
from amerimed import INTAKE_LINES

def smart_title(name):
    out, upper_next = [], True
    for ch in name.lower():
        out.append(ch.upper() if upper_next else ch)
        upper_next = ch in " -'"
    return "".join(out)

def parse_intake(lines):
    good, bad = [], []
    for n, line in enumerate(lines, 1):
        parts = [p.strip() for p in line.split("|")]
        if len(parts) != 4:
            bad.append((n, f"expected 4 fields, got {len(parts)}"))
            continue
        pid, name, dob, state = parts
        if not pid.isdigit():
            bad.append((n, f"patient id is not a number: {pid!r}"))
            continue
        good.append({"patient_id": int(pid), "name": smart_title(" ".join(name.split())),
                     "dob": dob, "state": state.upper()})
    return good, bad

good, bad = parse_intake(INTAKE_LINES + ["105 | o'brien-SMITH | 2001-09-14 | tx", "x1 | A | 2000-01-01 | TX"])
assert [g["patient_id"] for g in good] == [101, 102, 103, 104, 105]
assert good[1] == {"patient_id": 102, "name": "James Carter", "dob": "1959-11-02", "state": "NY"}
assert good[-1]["name"] == "O'Brien-Smith"
assert bad == [(4, "expected 4 fields, got 1"), (7, "patient id is not a number: 'x1'")]
for g in good:
    print(g)
print(bad)
```

Output:

```text
{'patient_id': 101, 'name': 'Maria Lopez', 'dob': '1984-03-12', 'state': 'TX'}
{'patient_id': 102, 'name': 'James Carter', 'dob': '1959-11-02', 'state': 'NY'}
{'patient_id': 103, 'name': 'Aisha Khan', 'dob': '1992-07-25', 'state': 'IL'}
{'patient_id': 104, 'name': 'Robert Chen', 'dob': '1975-01-30', 'state': 'CA'}
{'patient_id': 105, 'name': "O'Brien-Smith", 'dob': '2001-09-14', 'state': 'TX'}
[(4, 'expected 4 fields, got 1'), (7, "patient id is not a number: 'x1'")]
```

### STR-E02 · Formatting and justify/padding

Write `mask_phone(p)` and `mask_email(e)` for printed reports: phones keep only the last 4 digits (`***-***-0101`),
emails keep the first letter and the domain (`m*********@example.com`, one `*` per hidden character), and both return
`"(none)"` for `None`. Then write `fixed_width(record, spec)` that builds a fixed-width line for a legacy billing system
from `spec = [(field, width, align)]` where align is `"<"` or `">"`; values longer than the width are cut, and the line
length is always the sum of the widths.

Acceptance checks:

```python
from amerimed import PATIENTS
assert mask_phone("512-555-0101") == "***-***-0101" and mask_phone(None) == "(none)"
assert mask_email("maria.lopez@example.com") == "m**********@example.com"
assert mask_email(None) == "(none)" and mask_email("a@x.org") == "a@x.org"
spec = [("patient_id", 5, ">"), ("name", 10, "<"), ("state", 3, ">")]
assert fixed_width(PATIENTS[1], spec) == "  102James Cart NY"
assert all(len(fixed_width(p, spec)) == 18 for p in PATIENTS)
```

```python
from amerimed import PATIENTS

def mask_phone(p):
    if p is None:
        return "(none)"
    return "***-***-" + p[-4:]

def mask_email(e):
    if e is None:
        return "(none)"
    user, _, domain = e.partition("@")
    return user[0] + "*" * (len(user) - 1) + "@" + domain

def fixed_width(record, spec):
    parts = []
    for field, width, align in spec:
        text = "" if record.get(field) is None else str(record[field])
        parts.append(f"{text[:width]:{align}{width}}")
    return "".join(parts)

assert mask_phone("512-555-0101") == "***-***-0101" and mask_phone(None) == "(none)"
assert mask_email("maria.lopez@example.com") == "m**********@example.com"
assert mask_email(None) == "(none)" and mask_email("a@x.org") == "a@x.org"
spec = [("patient_id", 5, ">"), ("name", 10, "<"), ("state", 3, ">")]
assert fixed_width(PATIENTS[1], spec) == "  102James Cart NY"
assert all(len(fixed_width(p, spec)) == 18 for p in PATIENTS)
for p in PATIENTS:
    print(repr(fixed_width(p, spec)), mask_phone(p["phone"]), mask_email(p["email"]))
```

Output:

```text
'  101Maria Lope TX' ***-***-0101 m**********@example.com
'  102James Cart NY' ***-***-0102 j******@example.com
'  103Aisha Khan IL' ***-***-0103 a*********@example.com
'  104Robert Che CA' ***-***-0104 (none)
'  105Emily Davi TX' ***-***-0105 e******@example.com
'  106David Wils FL' (none) d******@example.com
'  107Sofia Ross CA' ***-***-0107 s**********@example.com
'  108Michael Br NY' ***-***-0108 m*****@example.com
```

### STR-E03 · Searching and checking

Write `find_all(text, word)` that returns every start index of `word` in `text`, case-insensitive, matching **whole
words only** (a match next to a letter or digit does not count), using only `str.find`/`str.lower`/`str.isalnum`
(no regex). Use it to find every `"pain"` in a clinical note, where `"painful"` and `"Painkillers"` must not match.

Acceptance checks:

```python
note = "Pain in lower back. painful to bend; pain score 6. Painkillers taken. PAIN!"
assert find_all(note, "pain") == [0, 37, 70]
assert find_all("aaaa", "aa") == []
assert find_all("aa aa", "aa") == [0, 3]
assert find_all("", "x") == [] and find_all("x", "") == []
```

```python
def find_all(text, word):
    if not word:
        return []
    hay, needle, out = text.lower(), word.lower(), []
    i = hay.find(needle)
    while i != -1:
        before = hay[i - 1] if i > 0 else " "
        after = hay[i + len(needle)] if i + len(needle) < len(hay) else " "
        if not before.isalnum() and not after.isalnum():
            out.append(i)
        i = hay.find(needle, i + 1)
    return out

note = "Pain in lower back. painful to bend; pain score 6. Painkillers taken. PAIN!"
assert find_all(note, "pain") == [0, 37, 70]
assert find_all("aaaa", "aa") == []
assert find_all("aa aa", "aa") == [0, 3]
assert find_all("", "x") == [] and find_all("x", "") == []
print([note[i:i + 4] for i in find_all(note, "pain")])
```

Output:

```text
['Pain', 'pain', 'PAIN']
```

### STR-E04 · Operations (string building)

Write `wrap_note(text, width)` that word-wraps a clinical note to at most `width` characters per line without
`textwrap`: words are never split unless a single word is longer than `width` (then it is cut into width-sized
pieces), runs of spaces collapse, and existing blank lines (paragraph breaks) are kept. Build lines with lists and
`"".join` / `" ".join`, not repeated `+=` on strings.

Acceptance checks:

```python
note = "Patient   reports chest pain radiating to left arm.\n\nECG: sinustachycardia-noted"
out = wrap_note(note, 16)
assert out.split("\n") == ["Patient reports", "chest pain", "radiating to", "left arm.", "",
                            "ECG:", "sinustachycardia", "-noted"]
assert all(len(l) <= 16 for l in out.split("\n"))
assert wrap_note("", 10) == ""
```

```python
def wrap_note(text, width):
    out = []
    for para in text.split("\n"):
        line = []
        length = 0
        for word in para.split():
            while len(word) > width:  # cut words that cannot fit on any line
                if line:
                    out.append(" ".join(line))
                    line, length = [], 0
                out.append(word[:width])
                word = word[width:]
            extra = len(word) + (1 if line else 0)
            if line and length + extra > width:
                out.append(" ".join(line))
                line, length = [], 0
                extra = len(word)
            line.append(word)
            length += extra
        out.append(" ".join(line))
    return "\n".join(out)

note = "Patient   reports chest pain radiating to left arm.\n\nECG: sinustachycardia-noted"
out = wrap_note(note, 16)
assert out.split("\n") == ["Patient reports", "chest pain", "radiating to", "left arm.", "",
                           "ECG:", "sinustachycardia", "-noted"]
assert all(len(l) <= 16 for l in out.split("\n"))
assert wrap_note("", 10) == ""
print(out)
```

Output:

```text
Patient reports
chest pain
radiating to
left arm.

ECG:
sinustachycardia
-noted
```

### STR-E05 · Miscellaneous methods (translate, replace, partition)

Write `redact(note)` that removes protected health information from free text before it goes to analytics:
every patient name from PATIENTS (any case) becomes `[PATIENT]`, every phone in `ddd-ddd-dddd` form becomes
`[PHONE]`, every email becomes `[EMAIL]`. Do it without regex: names with `replace` on a lower-cased search, phones and
emails by scanning words (`str.split`, `str.partition`, `str.translate` to strip punctuation around a word).

Acceptance checks:

```python
note = "Called MARIA LOPEZ at 512-555-0101; cc jcarter@example.com, re: James Carter."
assert redact(note) == "Called [PATIENT] at [PHONE]; cc [EMAIL], re: [PATIENT]."
assert redact("no phi here") == "no phi here"
assert redact("Dial 555-0101.") == "Dial 555-0101."
```

```python
import string
from amerimed import PATIENTS

STRIP = str.maketrans("", "", string.punctuation.replace("-", "").replace("@", "").replace(".", ""))

def is_phone(w):
    parts = w.split("-")
    return [len(p) for p in parts] == [3, 3, 4] and all(p.isdigit() for p in parts)

def is_email(w):
    user, at, domain = w.partition("@")
    return bool(user) and at == "@" and "." in domain.strip(".")

def redact(note):
    for p in PATIENTS:
        low, name = note.lower(), p["name"].lower()
        i = low.find(name)
        while i != -1:
            note = note[:i] + "[PATIENT]" + note[i + len(name):]
            low = note.lower()
            i = low.find(name)
    words = []
    for word in note.split(" "):
        core = word.translate(STRIP).rstrip(".")
        if core and (is_phone(core) or is_email(core)):
            word = word.replace(core, "[PHONE]" if is_phone(core) else "[EMAIL]")
        words.append(word)
    return " ".join(words)

note = "Called MARIA LOPEZ at 512-555-0101; cc jcarter@example.com, re: James Carter."
assert redact(note) == "Called [PATIENT] at [PHONE]; cc [EMAIL], re: [PATIENT]."
assert redact("no phi here") == "no phi here"
assert redact("Dial 555-0101.") == "Dial 555-0101."
print(redact(note))
```

Output:

```text
Called [PATIENT] at [PHONE]; cc [EMAIL], re: [PATIENT].
```
