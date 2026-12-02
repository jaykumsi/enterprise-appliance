# 04 · Python Operators

[All topics](README.md) · [Practice data](DATA_GUIDE.md) · Study material: [python-core-language/python-operators](https://github.com/tinitiateprime/python/tree/main/python-core-language/python-operators)

Subtopics: arithmetic, comparison, assignment, logical, bitwise, identity and membership operators.

Put `amerimed.py` in the same folder as your answer file and start with `from amerimed import *` whenever a question uses PATIENTS, ENCOUNTERS, CLAIMS or the other practice data.

## Beginner

### OPS-B01 · Arithmetic operators

A visit costs 180.00 and the payer covers 80%. Compute and print the payer share and the patient share.

### OPS-B02 · Arithmetic operators

A pharmacy has 95 tablets and each patient needs 30. Use `//` and `%` to print how many full 30-day supplies can be filled
and how many tablets are left.

### OPS-B03 · Arithmetic operators

Compute BMI = weight / height² for 82 kg and 1.78 m using the `**` operator. Print it rounded to 1 decimal.

### OPS-B04 · Comparison operators

`systolic = 152`. Print whether it is `>= 140`, `== 120` and `!= 152`.

### OPS-B05 · Comparison operators

Use a chained comparison to check if a temperature `98.9` is in the normal range 97.0 to 99.5 (inclusive).

### OPS-B06 · Assignment operators

Start with `beds_free = 20`. Apply `-= 3` (admissions), `+= 1` (discharge), `*= 2` (new wing opens) and `//= 3`.
Print the value after each step.

### OPS-B07 · Logical operators

`is_insured = True`, `has_referral = False`. A specialist visit is covered when the patient is insured AND has a referral.
Print whether it is covered, and whether the patient has at least one of the two.

### OPS-B08 · Logical operators

Use `not` to print `True` when a patient has no email. Check `PATIENTS[3]["email"]`.

### OPS-B09 · Membership operators

Check whether `"Medicare"` is in the list `["Medicare", "Medicaid"]` and whether `"Aetna"` is not in it.

### OPS-B10 · Membership operators

Check whether the substring `"@example.com"` is in `"jcarter@example.com"`, and whether the key `"email"` is in `PATIENTS[0]`.

### OPS-B11 · Identity operators

Use `is` and `is not` to test the encounter charges of encounters 1001 and 1010 for None.

### OPS-B12 · Arithmetic operators

Print the result of `7 / 2`, `7 // 2`, `-7 // 2` and `-7 % 2`, and note how floor division rounds negative numbers.

### OPS-B13 · Comparison operators

Compare the strings `"Aetna" < "Cigna"` and `"apple" < "Banana"` and explain the second result in a comment.

### OPS-B14 · Bitwise operators

Print `5 & 3`, `5 | 3`, `5 ^ 3`, `~5`, `5 << 1` and `5 >> 1`, and print 5 and 3 in binary with `bin()`.

### OPS-B15 · Arithmetic operators

Compute the total days of medication supplied across all `PRESCRIPTIONS` and the average days per prescription.

## Intermediate

### OPS-I01 · Logical operators

Short-circuiting: write `has_high_bp(v)` that returns True when `v` is not None and `v["systolic"] >= 140`. Show that
`None and ...` does not raise. Test with `VITALS[1]`, `VITALS[0]` and `None`.

### OPS-I02 · Logical operators

`and`/`or` return one of their operands, not just True/False. Print the results of `"" or "unknown"`, `"TX" or "unknown"`,
`0 and 5`, `3 and 5`, then use `or` to default each patient's phone to `"no phone"`.

### OPS-I03 · Comparison operators

Find the encounters whose charge is between 500 and 3000 (inclusive) using a chained comparison. Skip None charges.

### OPS-I04 · Bitwise operators

Store patient flags as bits: `ALLERGY=1, FALL_RISK=2, DNR=4, VIP=8`. Set ALLERGY and DNR for a patient with `|`, check
for DNR with `&`, toggle VIP with `^` and clear ALLERGY with `& ~`. Print the flags in binary after each step.

### OPS-I05 · Identity operators

Explain `==` vs `is` with lists: `a = [101, 102]`, `b = [101, 102]`, `c = a`. Print `a == b`, `a is b`, `a is c`.

### OPS-I06 · Membership operators

Membership speed: build a list and a set of 100,000 patient ids and time `99_999 in ...` for both with `timeit` (1,000
runs). Print which is faster and explain why in a comment.

### OPS-I07 · Assignment operators

Use augmented assignment on collections: start `queue = ["101"]`, do `queue += ["102", "103"]`, `queue *= 2` and for a
string `log = "start"`, `log += ";triage"`. Print results.

### OPS-I08 · Arithmetic operators

For each claim compute the adjustment `billed - paid` and the collection rate `paid / billed * 100`. Print
`claim_id adjustment rate%`.

### OPS-I09 · Comparison operators

Compare tuples: sort `VITALS` by `(systolic, diastolic)` descending using tuple comparison and print the top 3 readings.

### OPS-I10 · Logical operators

Select patients who are (from TX or FL) and (insured by Medicare or Aetna) and not missing a phone. Print their names.

### OPS-I11 · Membership operators

Using `DIAGNOSES`, print the encounter ids that have a hypertension code (`"I10"`) and check if `(1004, "E11.9")` is in the list.

### OPS-I12 · Arithmetic operators

Operator precedence: predict then print `2 + 3 * 4 ** 2 / 8 - 1` and the same with parentheses `((2 + 3) * 4) ** 2 / (8 - 1)`.

### OPS-I13 · Bitwise operators

Check whether an int is even with `n & 1` and multiply by 8 with `<< 3`. Apply both to every patient id.

### OPS-I14 · Assignment operators

Use the walrus operator in a `while` loop to pop encounters from a queue list until it is empty, printing each id.

### OPS-I15 · Comparison operators

Find the patient with the highest total charges using `max` with a key, and the oldest patient by comparing ISO date strings
(`"1948-05-08" < "1959-11-02"`). Explain in a comment why ISO strings compare correctly.

## Advanced

### OPS-A01 · Arithmetic operators

Implement operator overloading: class `Money` with `__add__`, `__sub__`, `__mul__` (by a number), `__eq__` and `__lt__`,
storing cents as int. Total all paid claims with `sum(..., Money(0))`, and compare two amounts.

### OPS-A02 · Bitwise operators

Use `enum.Flag` for patient alerts (`ALLERGY`, `FALL_RISK`, `DNR`, `ISOLATION`). Combine flags with `|`, test with `in`,
remove with `& ~`, and print the members of a combined value.

### OPS-A03 · Comparison operators

Make a `Patient` class sortable by (last name, first name) using `functools.total_ordering` with `__eq__` and `__lt__`.
Sort `PATIENTS` as `Patient` objects and print the names.

### OPS-A04 · Membership operators

Implement `__contains__` on a `Ward` class so `patient_id in ward` works, and an `__iter__` fallback demo: show that a
class with only `__iter__` also supports `in`. Use patients 101, 103, 105.

### OPS-A05 · Logical operators

Write `rule_engine(patient, vitals)` that returns a triage level using combined logical rules:
`"RED"` when systolic >= 160 or (temp >= 101 and heart_rate > 100); `"YELLOW"` when systolic >= 140 or temp >= 100.4;
otherwise `"GREEN"`. Handle None heart rate. Apply it to every row in `VITALS`.

### OPS-A06 · Arithmetic operators

Use the `operator` module (`operator.add`, `mul`, `itemgetter`, `attrgetter`) with `functools.reduce` to compute the
total billed and the product of `(1 - denial_rate)` factors `[0.95, 0.9, 0.98]`.

### OPS-A07 · Identity operators

Explain why `x == None` should be `x is None`: create a class whose `__eq__` always returns True and show that `obj == None`
is True but `obj is None` is False.

### OPS-A08 · Assignment operators

Implement `__iadd__` on a `Census` class so that `census += patient_id` adds to an internal set and returns self. Show that
the object id stays the same, unlike `+=` on a tuple which creates a new object.

### OPS-A09 · Bitwise operators

Pack a blood-pressure reading into one int: systolic in the high 8 bits and diastolic in the low 8 bits
(`(sys << 8) | dia`). Write `pack` and `unpack` and round-trip every `VITALS` reading.

### OPS-A10 · Comparison operators

Floats can't be compared with `==`. Find vitals whose temperature equals 98.6 within a tolerance of 0.05 using
`math.isclose(abs_tol=...)`, and show why `0.1 * 3 == 0.3` fails.

### OPS-A11 · Membership operators

Write a function that validates a list of ICD-10 codes against `ICD10_CODES` and returns `(valid, unknown)` sets using set
operators `&` and `-`. Test with `["I10", "E11.9", "Z99.9", "R50.9", "XX"]`.

### OPS-A12 · Logical operators

Build a tiny filter language: a list of `(field, op, value)` rules combined with AND, where op is one of
`== != < <= > >= in`. Use the `operator` module to apply them to `ENCOUNTERS`. Find Closed encounters with charge > 1000
of type in ("Emergency", "Inpatient").

### OPS-A13 · Arithmetic operators

Implement `__truediv__` and `__floordiv__` for a `Dose` class (milligrams) so `Dose(1000) / Dose(250)` returns 4.0 and
`Dose(1000) // 3` returns a `Dose`. Add `__rmul__` so `3 * Dose(500)` works.

### OPS-A14 · Comparison operators

Use `sorted` with a multi-key tuple to rank claims: Denied first, then Pending, then Paid; within a status by billed
amount descending. Print the order.

### OPS-A15 · Assignment operators

Show a subtle `+=` bug with tuples holding lists: `t = ([],)`; run `t[0] += [1]` inside try/except, print the exception
AND the tuple afterwards, and explain in a comment why the list was changed even though an error was raised.
