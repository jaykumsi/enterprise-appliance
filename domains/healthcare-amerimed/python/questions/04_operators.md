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

## Expert

Expert questions are job-ready challenges: each one combines several ideas, has traps in the data and ends with **acceptance checks**. Paste the checks under your answer and run it: if every `assert` passes, your answer is correct.

### OPS-E01 · Bitwise operators

Patient alerts are stored as bit flags in one int: `ALLERGY=1, FALL_RISK=2, DNR=4, ISOLATION=8, DIABETIC=16`.
Write `encode(names)`, `decode(mask)` (names in flag order), `add(mask, name)`, `remove(mask, name)`,
`toggle(mask, name)` and `has_all(mask, *names)` using only `| & ^ ~ <<` (no strings or sets inside the functions
except for name lookups). `remove` of a flag that is not set must leave the mask unchanged.

Acceptance checks:

```python
m = encode(["DNR", "ALLERGY"])
assert m == 5 and decode(m) == ["ALLERGY", "DNR"]
assert remove(m, "FALL_RISK") == 5 and remove(m, "DNR") == 1
assert toggle(toggle(m, "DIABETIC"), "DIABETIC") == m
assert has_all(add(m, "ISOLATION"), "DNR", "ISOLATION") and not has_all(m, "DNR", "ISOLATION")
assert decode(encode([])) == [] and decode(31) == ["ALLERGY", "FALL_RISK", "DNR", "ISOLATION", "DIABETIC"]
```

### OPS-E02 · Identity and membership operators

Explain with code why `is` must never be used to compare values. Write `audit(pairs)` that, for each `(a, b)`, returns
`(a == b, a is b)`, and use it to show: two equal lists are `==` but not `is`; `None` must be compared with `is`;
an object whose `__eq__` always returns True fools `==` but not `is`. Then write `find_index(items, target)` that
uses identity first and equality second, and does not get fooled by `float("nan")` (which is not equal to itself).

Acceptance checks:

```python
a = [1, 2]
assert audit([(a, [1, 2]), (a, a)]) == [(True, False), (True, True)]
class Liar:
    def __eq__(self, other): return True
assert audit([(Liar(), None)]) == [(True, False)]
nan = float("nan")
assert find_index([1.0, nan, 3.0], nan) == 1 and [nan].index(nan) == 0
assert find_index([1.0, float("nan")], float("nan")) == -1
assert find_index(["x", "y"], "y") == 1
```

### OPS-E03 · Arithmetic operators

Medication doses are split into pills. Write `dispense(dose_mg, days, strengths)` that returns how many pills of each
strength are needed per day (fewest pills, greedy from the largest strength, using `//` and `%`), the total pills for
the course and the leftover mg per day that cannot be made (if any). Apply it to every PRESCRIPTIONS row with
`strengths = [500, 250, 100, 20, 10, 5]`.

Acceptance checks:

```python
assert dispense(500, 90, [500, 250, 100, 20, 10, 5]) == ({500: 1}, 90, 0)
assert dispense(400, 10, [500, 250, 100, 20, 10, 5]) == ({250: 1, 100: 1, 20: 2, 10: 1}, 50, 0)
assert dispense(7, 30, [5]) == ({5: 1}, 30, 2)
assert dispense(0, 5, [5]) == ({}, 0, 0)
```

### OPS-E04 · Comparison and logical operators

Write `triage(v)` for one VITALS row that returns `"RED"`, `"AMBER"` or `"GREEN"` using chained comparisons and
`and`/`or` only (no nested ifs): RED if systolic >= 160 or diastolic >= 100 or temp >= 103 or heart rate > 120;
AMBER if `130 <= systolic < 160` or `90 <= diastolic < 100` or `100.4 <= temp < 103` or `100 < heart rate <= 120`;
otherwise GREEN. A missing heart rate must not crash and must not count. Also return the reasons.

Acceptance checks:

```python
from amerimed import VITALS
result = {(v["patient_id"], v["date"]): triage(v)[0] for v in VITALS}
assert result[(106, "2024-03-01")] == "RED"
assert result[(103, "2024-01-15")] == "AMBER" and "temp" in triage(VITALS[2])[1]
assert result[(105, "2024-02-20")] == "GREEN"
assert sorted(result.values()).count("AMBER") == 4
```

### OPS-E05 · Assignment operators

Write `running_balance(events)` for a patient account. Events are `(kind, amount)`: `charge` adds, `payment` and
`adjustment` subtract, `interest` multiplies the balance by `1 + amount` (rounded to whole cents) and `split` divides it between `amount`
payers using `//=` on **cents** (keep all money as int cents; the remainder stays with the first payer). Use augmented
assignment (`+=`, `-=`, `*=`, `//=`, `%=`) for every update and return the history of balances in cents plus the
split shares.

Acceptance checks:

```python
hist, shares = running_balance([("charge", 1250.50), ("payment", 250.50), ("interest", 0.015), ("split", 3)])
assert hist == [125050, 100000, 101500, 101500]
assert shares == [33834, 33833, 33833] and sum(shares) == 101500
assert running_balance([]) == ([], [])
```
