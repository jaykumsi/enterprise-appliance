# 05 · Python Strings

[All topics](README.md) · [Practice data](DATA_GUIDE.md) · Study material: [python-core-language/python-strings](https://github.com/tinitiateprime/python/tree/main/python-core-language/python-strings)

Subtopics: creation, indexing, slicing, concatenation, case conversion, checking, stripping, justify/padding, searching, miscellaneous methods (split/join/replace), formatting and operations.

Put `amerimed.py` in the same folder as your answer file and start with `from amerimed import *` whenever a question uses PATIENTS, ENCOUNTERS, CLAIMS or the other practice data.

## Beginner

### STR-B01 · Creation

Create the name `"Aisha Khan"` with single quotes, double quotes and triple quotes. Print all three and check they are equal.

### STR-B02 · Indexing

For `name = "Robert Chen"` print the first character, the last character (negative index) and the character at index 7.

### STR-B03 · Slicing

From `dob = "1984-03-12"` slice out the year, month and day into three variables and print them.

### STR-B04 · Slicing

Reverse the claim id `"C-5003"` with slicing and print every second character of `"AMERIMED"`.

### STR-B05 · Concatenation

Join first name `"Emily"` and last name `"Davis"` with a space using `+`, and repeat `"-"` 20 times with `*`.

### STR-B06 · Case conversion

For `"maria LOPEZ"` print `.upper()`, `.lower()`, `.title()`, `.capitalize()` and `.swapcase()`.

### STR-B07 · Checking methods

For the strings `"101"`, `"10a"`, `"Maria"`, `"   "` print the results of `.isdigit()`, `.isalpha()` and `.isspace()`.

### STR-B08 · Stripping

Clean `"   102|JAMES CARTER   "` with `.strip()`, `.lstrip()` and `.rstrip()` and print each result inside brackets.

### STR-B09 · Justify and padding

Print the patient id `"7"` padded with zeros to 5 digits using `.zfill()`, and `"ICU"` with `.ljust(10, ".")`,
`.rjust(10, ".")` and `.center(10, "*")`.

### STR-B10 · Searching

In `"Patient reports chest pain and shortness of breath"` find the index of `"pain"`, count the letter `"s"`, and check
whether it starts with `"Patient"` and ends with `"breath"`.

### STR-B11 · Misc methods

Split `"Metformin,Lisinopril,Atorvastatin"` into a list, then join it back with `" + "`.

### STR-B12 · Misc methods

Replace `"ER"` with `"Emergency Room"` in `"Patient moved to ER at 10:15"`.

### STR-B13 · Formatting

Print `Claim C-5001: billed $180.00, paid $144.00` using an f-string with values from `CLAIMS[0]`.

### STR-B14 · Operations

Print the length of each provider name and check whether `"Dr."` is in each name using `in`.

### STR-B15 · Immutability

Try to change the first letter of `name = "maria"` with `name[0] = "M"` (catch the TypeError), then build the corrected
string with slicing.

## Intermediate

### STR-I01 · Misc methods

Get the first names and last names of all `PATIENTS` using `.split()` and print `Last, First` for each.

### STR-I02 · Stripping

Clean every line in `INTAKE_LINES`: strip spaces around each `|`-separated field, title-case the name, upper-case the state.
Skip lines without `|`. Print the cleaned lines joined with `|`.

### STR-I03 · Searching

Extract the domain from each patient email (text after `@`) using `.partition()` or `.split()`; print `"(none)"` for None.

### STR-I04 · Checking methods

Validate phone numbers in `PATIENTS`: valid means format `ddd-ddd-dddd`. Check with `.split("-")`, `len` and `.isdigit()`
(no regex). Print each phone and valid/invalid/missing.

### STR-I05 · Formatting

Create patient initials (`"ML"` for Maria Lopez) and a username `lastname + first initial` lowercase (`lopezm`) for all patients.

### STR-I06 · Operations

Count how many times each vowel appears across all patient names (case-insensitive). Print a dict.

### STR-I07 · Slicing

Mask all but the last 4 digits of each phone number with `*` using slicing and `len`, keeping dashes:
`512-555-0101` -> `***-***-0101`.

### STR-I08 · Misc methods

Use `str.maketrans` and `.translate` to remove the characters `"-() "` from `"(512) 555-0101"` and keep only digits.

### STR-I09 · Searching

Find every position of the word `"pain"` in the note `"pain in chest; pain radiates; no pain at rest"` using `.find`
in a loop with a start index.

### STR-I10 · Justify and padding

Print a fixed-width (40 chars) prescription label for each row in `PRESCRIPTIONS`: drug left-justified (20),
dose right-justified (8) and days right-justified (8) using `ljust/rjust`.

### STR-I11 · Case conversion

Compare names case-insensitively: check whether `"JAMES CARTER"` matches any name in `PATIENTS` using `.casefold()`.

### STR-I12 · Misc methods

Split a multi-line clinical note into lines with `.splitlines()`, number them, and drop empty lines.

### STR-I13 · Operations

Check whether a string is a palindrome ignoring case and non-letters. Test with `"Nurses run"`, `"Level"` and `"AmeriMed"`.

### STR-I14 · Formatting

Build an address-label string for each provider with a multi-line f-string: name, specialty (upper), department in brackets.

### STR-I15 · Concatenation

Build a comma-separated list of all drugs per patient (from `PRESCRIPTIONS`) using `join`, not `+` in a loop. Print
`patient_id: drug1, drug2`.

## Advanced

### STR-A01 · Misc methods

Write `parse_note(note)` that turns `"BP: 128/82; HR: 72; Temp: 98.6F; Notes: stable, eating well"` into a dict
(`{"bp": "128/82", "hr": "72", ...}`). Keys lower-case, values stripped; only split on the FIRST `:` of each part.

### STR-A02 · Operations

Write `wrap_note(text, width)` that wraps a long note into lines of at most `width` characters without splitting words
(do it by hand, then compare with `textwrap.wrap`).

### STR-A03 · Searching

Compute the Levenshtein edit distance between two names (dynamic programming) and use it to find likely duplicates among
`["Maria Lopez", "Mария Lopez", "Maria Lopes", "James Carter", "Jame Carter"]` with distance <= 2.

### STR-A04 · Formatting

Build an HL7-like segment string from `PATIENTS[0]`: `PID|1||101||Lopez^Maria||19840312|F`. Then write the reverse
`parse_pid(segment)` that returns a dict with id, last, first, dob (ISO) and gender.

### STR-A05 · Case conversion

Write `to_snake(name)` and `to_camel(name)` converters: `"PatientID"` -> `"patient_id"`, `"encounterType"` ->
`"encounter_type"`, `"claim_id"` -> `"claimId"`. Handle acronyms like `"HTTPResponseCode"` -> `"http_response_code"`.

### STR-A06 · Operations

Implement run-length encoding for a heart-monitor signal string like `"NNNNAANNNNNVV"` -> `"4N2A5N2V"` and the decoder.
Verify the round trip.

### STR-A07 · Checking methods

Validate a US NPI-style 10-digit provider number with the Luhn check (prefix `"80840"` before applying Luhn). Write
`valid_npi(npi)` and test `"1234567893"` (valid) and `"1234567890"` (invalid).

### STR-A08 · Misc methods

Redact PHI from a free-text note without regex: replace every patient name from `PATIENTS` (case-insensitive) with
`[PATIENT]`. Note: `"maria lopez called about MARIA LOPEZ's refill"`.

### STR-A09 · Formatting

Generate a fixed-width text file record (like old billing systems): claim id (10, left), payer (12, left), billed in
cents (10, zero-padded right). Then parse the record back using slicing. Round-trip all `CLAIMS`.

### STR-A10 · Searching

Write `soundex(name)` (American Soundex: keep first letter, map consonants to digits, drop vowels/h/w/y, collapse
duplicates, pad to 4). Show that `"Robert"` and `"Rupert"` share a code, and code all patient last names.

### STR-A11 · Concatenation

Show why `+=` in a loop can be slow for building large strings: time building a 100,000-item string with `+=` vs
`"".join(...)` vs `io.StringIO`. Print which is fastest (results may vary) and the final lengths.

### STR-A12 · Slicing

Write `chunk(text, size)` that splits a long base64-like string into chunks of `size` with slicing (like PEM files use 64
chars per line), and `unchunk` that rebuilds it. Use `"AMERIMED" * 20` and size 16.

### STR-A13 · Formatting

Create a "discharge summary" report string using `textwrap.dedent` and `textwrap.indent` from a template, filling it with
the patient's name, their encounters (id, date, type) and prescriptions. Print it for patient 101.

### STR-A14 · Checking methods

Write `password_strength(pw)` for the staff portal: at least 12 chars, one upper, one lower, one digit, one symbol
(non-alphanumeric), no 3 identical characters in a row. Return a list of failed rules. Test 4 passwords.

### STR-A15 · Operations

Find the most common word (ignoring case, punctuation and stop-words `{"the","and","of","a","to","in"}`) in a set of
clinical notes, without `collections.Counter`.
