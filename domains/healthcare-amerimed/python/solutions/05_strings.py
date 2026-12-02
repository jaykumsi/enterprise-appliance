import sys; sys.path.insert(0, __file__.rsplit("solutions", 1)[0])  # noqa: E702
from bank import Topic, B, I, A

T = Topic("STR", "05 · Python Strings", "python-core-language/python-strings",
          "Subtopics: creation, indexing, slicing, concatenation, case conversion, checking, stripping, justify/padding, "
          "searching, miscellaneous methods (split/join/replace), formatting and operations.")

# ---------------- Beginner ----------------
@T.q(B, "Creation", """
Create the name `"Aisha Khan"` with single quotes, double quotes and triple quotes. Print all three and check they are equal.""")
def _():
    a, b, c = 'Aisha Khan', "Aisha Khan", """Aisha Khan"""
    print(a, b, c, a == b == c)

@T.q(B, "Indexing", """
For `name = "Robert Chen"` print the first character, the last character (negative index) and the character at index 7.""")
def _():
    name = "Robert Chen"
    print(name[0], name[-1], name[7])

@T.q(B, "Slicing", """
From `dob = "1984-03-12"` slice out the year, month and day into three variables and print them.""")
def _():
    dob = "1984-03-12"
    year, month, day = dob[:4], dob[5:7], dob[8:]
    print(year, month, day)

@T.q(B, "Slicing", """
Reverse the claim id `"C-5003"` with slicing and print every second character of `"AMERIMED"`.""")
def _():
    print("C-5003"[::-1], "AMERIMED"[::2])

@T.q(B, "Concatenation", """
Join first name `"Emily"` and last name `"Davis"` with a space using `+`, and repeat `"-"` 20 times with `*`.""")
def _():
    print("Emily" + " " + "Davis")
    print("-" * 20)

@T.q(B, "Case conversion", """
For `"maria LOPEZ"` print `.upper()`, `.lower()`, `.title()`, `.capitalize()` and `.swapcase()`.""")
def _():
    s = "maria LOPEZ"
    print(s.upper(), s.lower(), s.title(), s.capitalize(), s.swapcase(), sep=" | ")

@T.q(B, "Checking methods", """
For the strings `"101"`, `"10a"`, `"Maria"`, `"   "` print the results of `.isdigit()`, `.isalpha()` and `.isspace()`.""")
def _():
    for s in ["101", "10a", "Maria", "   "]:
        print(repr(s), s.isdigit(), s.isalpha(), s.isspace())

@T.q(B, "Stripping", """
Clean `"   102|JAMES CARTER   "` with `.strip()`, `.lstrip()` and `.rstrip()` and print each result inside brackets.""")
def _():
    s = "   102|JAMES CARTER   "
    print(f"[{s.strip()}] [{s.lstrip()}] [{s.rstrip()}]")

@T.q(B, "Justify and padding", """
Print the patient id `"7"` padded with zeros to 5 digits using `.zfill()`, and `"ICU"` with `.ljust(10, ".")`,
`.rjust(10, ".")` and `.center(10, "*")`.""")
def _():
    print("7".zfill(5), "ICU".ljust(10, "."), "ICU".rjust(10, "."), "ICU".center(10, "*"))

@T.q(B, "Searching", """
In `"Patient reports chest pain and shortness of breath"` find the index of `"pain"`, count the letter `"s"`, and check
whether it starts with `"Patient"` and ends with `"breath"`.""")
def _():
    note = "Patient reports chest pain and shortness of breath"
    print(note.find("pain"), note.count("s"), note.startswith("Patient"), note.endswith("breath"))

@T.q(B, "Misc methods", """
Split `"Metformin,Lisinopril,Atorvastatin"` into a list, then join it back with `" + "`.""")
def _():
    drugs = "Metformin,Lisinopril,Atorvastatin".split(",")
    print(drugs, " + ".join(drugs))

@T.q(B, "Misc methods", """
Replace `"ER"` with `"Emergency Room"` in `"Patient moved to ER at 10:15"`.""")
def _():
    print("Patient moved to ER at 10:15".replace("ER", "Emergency Room"))

@T.q(B, "Formatting", """
Print `Claim C-5001: billed $180.00, paid $144.00` using an f-string with values from `CLAIMS[0]`.""")
def _():
    from amerimed import CLAIMS
    c = CLAIMS[0]
    print(f"Claim {c['claim_id']}: billed ${c['billed']:.2f}, paid ${c['paid']:.2f}")

@T.q(B, "Operations", """
Print the length of each provider name and check whether `"Dr."` is in each name using `in`.""")
def _():
    from amerimed import PROVIDERS
    for p in PROVIDERS:
        print(p["name"], len(p["name"]), "Dr." in p["name"])

@T.q(B, "Immutability", """
Try to change the first letter of `name = "maria"` with `name[0] = "M"` (catch the TypeError), then build the corrected
string with slicing.""")
def _():
    name = "maria"
    try:
        name[0] = "M"
    except TypeError as e:
        print("TypeError:", e)
    print("M" + name[1:])

# ---------------- Intermediate ----------------
@T.q(I, "Misc methods", """
Get the first names and last names of all `PATIENTS` using `.split()` and print `Last, First` for each.""")
def _():
    from amerimed import PATIENTS
    for p in PATIENTS:
        first, last = p["name"].split(maxsplit=1)
        print(f"{last}, {first}")

@T.q(I, "Stripping", """
Clean every line in `INTAKE_LINES`: strip spaces around each `|`-separated field, title-case the name, upper-case the state.
Skip lines without `|`. Print the cleaned lines joined with `|`.""")
def _():
    from amerimed import INTAKE_LINES
    for line in INTAKE_LINES:
        if "|" not in line:
            continue
        pid, name, dob, state = [f.strip() for f in line.split("|")]
        print("|".join([pid, name.title(), dob, state.upper()]))

@T.q(I, "Searching", """
Extract the domain from each patient email (text after `@`) using `.partition()` or `.split()`; print `"(none)"` for None.""")
def _():
    from amerimed import PATIENTS
    for p in PATIENTS:
        print(p["patient_id"], p["email"].partition("@")[2] if p["email"] else "(none)")

@T.q(I, "Checking methods", """
Validate phone numbers in `PATIENTS`: valid means format `ddd-ddd-dddd`. Check with `.split("-")`, `len` and `.isdigit()`
(no regex). Print each phone and valid/invalid/missing.""")
def _():
    from amerimed import PATIENTS

    def valid(phone):
        parts = phone.split("-")
        return [len(x) for x in parts] == [3, 3, 4] and all(x.isdigit() for x in parts)

    for p in PATIENTS:
        ph = p["phone"]
        print(ph, "missing" if ph is None else "valid" if valid(ph) else "invalid")

@T.q(I, "Formatting", """
Create patient initials (`"ML"` for Maria Lopez) and a username `lastname + first initial` lowercase (`lopezm`) for all patients.""")
def _():
    from amerimed import PATIENTS
    for p in PATIENTS:
        parts = p["name"].split()
        print("".join(w[0] for w in parts), (parts[-1] + parts[0][0]).lower())

@T.q(I, "Operations", """
Count how many times each vowel appears across all patient names (case-insensitive). Print a dict.""")
def _():
    from amerimed import PATIENTS
    text = " ".join(p["name"] for p in PATIENTS).lower()
    print({v: text.count(v) for v in "aeiou"})

@T.q(I, "Slicing", """
Mask all but the last 4 digits of each phone number with `*` using slicing and `len`, keeping dashes:
`512-555-0101` -> `***-***-0101`.""")
def _():
    from amerimed import PATIENTS
    for p in PATIENTS:
        ph = p["phone"]
        if ph:
            print("".join("*" if ch.isdigit() else ch for ch in ph[:-4]) + ph[-4:])

@T.q(I, "Misc methods", """
Use `str.maketrans` and `.translate` to remove the characters `"-() "` from `"(512) 555-0101"` and keep only digits.""")
def _():
    print("(512) 555-0101".translate(str.maketrans("", "", "-() ")))

@T.q(I, "Searching", """
Find every position of the word `"pain"` in the note `"pain in chest; pain radiates; no pain at rest"` using `.find`
in a loop with a start index.""")
def _():
    note = "pain in chest; pain radiates; no pain at rest"
    pos, found = note.find("pain"), []
    while pos != -1:
        found.append(pos)
        pos = note.find("pain", pos + 1)
    print(found)

@T.q(I, "Justify and padding", """
Print a fixed-width (40 chars) prescription label for each row in `PRESCRIPTIONS`: drug left-justified (20),
dose right-justified (8) and days right-justified (8) using `ljust/rjust`.""")
def _():
    from amerimed import PRESCRIPTIONS
    for rx in PRESCRIPTIONS:
        print(rx["drug"].ljust(20) + f"{rx['dose_mg']}mg".rjust(8) + f"{rx['days']}d".rjust(8))

@T.q(I, "Case conversion", """
Compare names case-insensitively: check whether `"JAMES CARTER"` matches any name in `PATIENTS` using `.casefold()`.""")
def _():
    from amerimed import PATIENTS
    target = "JAMES CARTER".casefold()
    print([p["patient_id"] for p in PATIENTS if p["name"].casefold() == target])

@T.q(I, "Misc methods", """
Split a multi-line clinical note into lines with `.splitlines()`, number them, and drop empty lines.""")
def _():
    note = "Chief complaint: fever\n\nHR 104\nTemp 101.3F\n"
    for i, line in enumerate((l for l in note.splitlines() if l.strip()), 1):
        print(i, line)

@T.q(I, "Operations", """
Check whether a string is a palindrome ignoring case and non-letters. Test with `"Nurses run"`, `"Level"` and `"AmeriMed"`.""")
def _():
    def is_pal(s):
        letters = [c.lower() for c in s if c.isalpha()]
        return letters == letters[::-1]

    print([is_pal(s) for s in ["Nurses run", "Level", "AmeriMed"]])

@T.q(I, "Formatting", """
Build an address-label string for each provider with a multi-line f-string: name, specialty (upper), department in brackets.""")
def _():
    from amerimed import PROVIDERS
    for p in PROVIDERS:
        print(f"{p['name']}\n{p['specialty'].upper()}\n[{p['department']}]\n")

@T.q(I, "Concatenation", """
Build a comma-separated list of all drugs per patient (from `PRESCRIPTIONS`) using `join`, not `+` in a loop. Print
`patient_id: drug1, drug2`.""")
def _():
    from amerimed import PRESCRIPTIONS
    drugs = {}
    for rx in PRESCRIPTIONS:
        drugs.setdefault(rx["patient_id"], []).append(rx["drug"])
    for pid, names in drugs.items():
        print(f"{pid}: {', '.join(names)}")

# ---------------- Advanced ----------------
@T.q(A, "Misc methods", """
Write `parse_note(note)` that turns `"BP: 128/82; HR: 72; Temp: 98.6F; Notes: stable, eating well"` into a dict
(`{"bp": "128/82", "hr": "72", ...}`). Keys lower-case, values stripped; only split on the FIRST `:` of each part.""")
def _():
    def parse_note(note):
        out = {}
        for part in note.split(";"):
            if ":" in part:
                key, _, value = part.partition(":")
                out[key.strip().lower()] = value.strip()
        return out

    print(parse_note("BP: 128/82; HR: 72; Temp: 98.6F; Notes: stable, eating well"))

@T.q(A, "Operations", """
Write `wrap_note(text, width)` that wraps a long note into lines of at most `width` characters without splitting words
(do it by hand, then compare with `textwrap.wrap`).""")
def _():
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

@T.q(A, "Searching", """
Compute the Levenshtein edit distance between two names (dynamic programming) and use it to find likely duplicates among
`["Maria Lopez", "Mария Lopez", "Maria Lopes", "James Carter", "Jame Carter"]` with distance <= 2.""")
def _():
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

@T.q(A, "Formatting", """
Build an HL7-like segment string from `PATIENTS[0]`: `PID|1||101||Lopez^Maria||19840312|F`. Then write the reverse
`parse_pid(segment)` that returns a dict with id, last, first, dob (ISO) and gender.""")
def _():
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

@T.q(A, "Case conversion", """
Write `to_snake(name)` and `to_camel(name)` converters: `"PatientID"` -> `"patient_id"`, `"encounterType"` ->
`"encounter_type"`, `"claim_id"` -> `"claimId"`. Handle acronyms like `"HTTPResponseCode"` -> `"http_response_code"`.""")
def _():
    import re

    def to_snake(name):
        name = re.sub(r"([A-Z]+)([A-Z][a-z])", r"\1_\2", name)
        return re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", name).lower()

    def to_camel(name):
        first, *rest = name.split("_")
        return first + "".join(w.title() for w in rest)

    print([to_snake(n) for n in ["PatientID", "encounterType", "HTTPResponseCode"]], to_camel("claim_id"))

@T.q(A, "Operations", """
Implement run-length encoding for a heart-monitor signal string like `"NNNNAANNNNNVV"` -> `"4N2A5N2V"` and the decoder.
Verify the round trip.""")
def _():
    from itertools import groupby

    def encode(s):
        return "".join(f"{len(list(g))}{ch}" for ch, g in groupby(s))

    def decode(s):
        import re
        return "".join(ch * int(n) for n, ch in re.findall(r"(\d+)(\D)", s))

    sig = "NNNNAANNNNNVV"
    print(encode(sig), decode(encode(sig)) == sig)

@T.q(A, "Checking methods", """
Validate a US NPI-style 10-digit provider number with the Luhn check (prefix `"80840"` before applying Luhn). Write
`valid_npi(npi)` and test `"1234567893"` (valid) and `"1234567890"` (invalid).""")
def _():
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

@T.q(A, "Misc methods", """
Redact PHI from a free-text note without regex: replace every patient name from `PATIENTS` (case-insensitive) with
`[PATIENT]`. Note: `"maria lopez called about MARIA LOPEZ's refill"`.""")
def _():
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

@T.q(A, "Formatting", """
Generate a fixed-width text file record (like old billing systems): claim id (10, left), payer (12, left), billed in
cents (10, zero-padded right). Then parse the record back using slicing. Round-trip all `CLAIMS`.""")
def _():
    from amerimed import CLAIMS
    for c in CLAIMS:
        rec = f"{c['claim_id']:<10}{c['payer']:<12}{round(c['billed'] * 100):010d}"
        back = (rec[:10].rstrip(), rec[10:22].rstrip(), int(rec[22:32]) / 100)
        assert back == (c["claim_id"], c["payer"], c["billed"])
        print(repr(rec))

@T.q(A, "Searching", """
Write `soundex(name)` (American Soundex: keep first letter, map consonants to digits, drop vowels/h/w/y, collapse
duplicates, pad to 4). Show that `"Robert"` and `"Rupert"` share a code, and code all patient last names.""")
def _():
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

@T.q(A, "Concatenation", """
Show why `+=` in a loop can be slow for building large strings: time building a 100,000-item string with `+=` vs
`"".join(...)` vs `io.StringIO`. Print which is fastest (results may vary) and the final lengths.""")
def _():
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

@T.q(A, "Slicing", """
Write `chunk(text, size)` that splits a long base64-like string into chunks of `size` with slicing (like PEM files use 64
chars per line), and `unchunk` that rebuilds it. Use `"AMERIMED" * 20` and size 16.""")
def _():
    def chunk(text, size):
        return [text[i:i + size] for i in range(0, len(text), size)]

    def unchunk(lines):
        return "".join(lines)

    data = "AMERIMED" * 20
    parts = chunk(data, 16)
    print(len(parts), parts[0], unchunk(parts) == data)

@T.q(A, "Formatting", """
Create a "discharge summary" report string using `textwrap.dedent` and `textwrap.indent` from a template, filling it with
the patient's name, their encounters (id, date, type) and prescriptions. Print it for patient 101.""")
def _():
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

@T.q(A, "Checking methods", """
Write `password_strength(pw)` for the staff portal: at least 12 chars, one upper, one lower, one digit, one symbol
(non-alphanumeric), no 3 identical characters in a row. Return a list of failed rules. Test 4 passwords.""")
def _():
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

@T.q(A, "Operations", """
Find the most common word (ignoring case, punctuation and stop-words `{"the","and","of","a","to","in"}`) in a set of
clinical notes, without `collections.Counter`.""")
def _():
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
