# 04 · Python Operators — instructor solutions

[Instructor index](README.md) · [Student questions](../questions/04_operators.md) · Source: [04_operators.py](04_operators.py)

Reference answers only: any answer that produces the same result is acceptable. Output shown is from an actual run against `amerimed.py`.

## Beginner

### OPS-B01 · Arithmetic operators

A visit costs 180.00 and the payer covers 80%. Compute and print the payer share and the patient share.

```python
charge = 180.00
payer = charge * 0.8
print(payer, charge - payer)
```

Output:

```text
144.0 36.0
```

### OPS-B02 · Arithmetic operators

A pharmacy has 95 tablets and each patient needs 30. Use `//` and `%` to print how many full 30-day supplies can be filled
and how many tablets are left.

```python
print(95 // 30, 95 % 30)
```

Output:

```text
3 5
```

### OPS-B03 · Arithmetic operators

Compute BMI = weight / height² for 82 kg and 1.78 m using the `**` operator. Print it rounded to 1 decimal.

```python
print(round(82 / 1.78 ** 2, 1))
```

Output:

```text
25.9
```

### OPS-B04 · Comparison operators

`systolic = 152`. Print whether it is `>= 140`, `== 120` and `!= 152`.

```python
systolic = 152
print(systolic >= 140, systolic == 120, systolic != 152)
```

Output:

```text
True False False
```

### OPS-B05 · Comparison operators

Use a chained comparison to check if a temperature `98.9` is in the normal range 97.0 to 99.5 (inclusive).

```python
temp = 98.9
print(97.0 <= temp <= 99.5)
```

Output:

```text
True
```

### OPS-B06 · Assignment operators

Start with `beds_free = 20`. Apply `-= 3` (admissions), `+= 1` (discharge), `*= 2` (new wing opens) and `//= 3`.
Print the value after each step.

```python
beds_free = 20
for op, n in (("-=", 3), ("+=", 1), ("*=", 2), ("//=", 3)):
    if op == "-=":
        beds_free -= n
    elif op == "+=":
        beds_free += n
    elif op == "*=":
        beds_free *= n
    else:
        beds_free //= n
    print(op, n, "->", beds_free)
```

Output:

```text
-= 3 -> 17
+= 1 -> 18
*= 2 -> 36
//= 3 -> 12
```

### OPS-B07 · Logical operators

`is_insured = True`, `has_referral = False`. A specialist visit is covered when the patient is insured AND has a referral.
Print whether it is covered, and whether the patient has at least one of the two.

```python
is_insured, has_referral = True, False
print(is_insured and has_referral, is_insured or has_referral)
```

Output:

```text
False True
```

### OPS-B08 · Logical operators

Use `not` to print `True` when a patient has no email. Check `PATIENTS[3]["email"]`.

```python
from amerimed import PATIENTS
print(not PATIENTS[3]["email"])
```

Output:

```text
True
```

### OPS-B09 · Membership operators

Check whether `"Medicare"` is in the list `["Medicare", "Medicaid"]` and whether `"Aetna"` is not in it.

```python
public = ["Medicare", "Medicaid"]
print("Medicare" in public, "Aetna" not in public)
```

Output:

```text
True True
```

### OPS-B10 · Membership operators

Check whether the substring `"@example.com"` is in `"jcarter@example.com"`, and whether the key `"email"` is in `PATIENTS[0]`.

```python
from amerimed import PATIENTS
print("@example.com" in "jcarter@example.com", "email" in PATIENTS[0])
```

Output:

```text
True True
```

### OPS-B11 · Identity operators

Use `is` and `is not` to test the encounter charges of encounters 1001 and 1010 for None.

```python
from amerimed import ENCOUNTERS
print(ENCOUNTERS[0]["charge"] is None, ENCOUNTERS[9]["charge"] is not None)
```

Output:

```text
False False
```

### OPS-B12 · Arithmetic operators

Print the result of `7 / 2`, `7 // 2`, `-7 // 2` and `-7 % 2`, and note how floor division rounds negative numbers.

```python
print(7 / 2, 7 // 2, -7 // 2, -7 % 2)  # // rounds toward negative infinity
```

Output:

```text
3.5 3 -4 1
```

### OPS-B13 · Comparison operators

Compare the strings `"Aetna" < "Cigna"` and `"apple" < "Banana"` and explain the second result in a comment.

```python
print("Aetna" < "Cigna", "apple" < "Banana")  # uppercase letters sort before lowercase (code points)
```

Output:

```text
True False
```

### OPS-B14 · Bitwise operators

Print `5 & 3`, `5 | 3`, `5 ^ 3`, `~5`, `5 << 1` and `5 >> 1`, and print 5 and 3 in binary with `bin()`.

```python
print(bin(5), bin(3))
print(5 & 3, 5 | 3, 5 ^ 3, ~5, 5 << 1, 5 >> 1)
```

Output:

```text
0b101 0b11
1 7 6 -6 10 2
```

### OPS-B15 · Arithmetic operators

Compute the total days of medication supplied across all `PRESCRIPTIONS` and the average days per prescription.

```python
from amerimed import PRESCRIPTIONS
total = sum(rx["days"] for rx in PRESCRIPTIONS)
print(total, total / len(PRESCRIPTIONS))
```

Output:

```text
317 45.285714285714285
```

## Intermediate

### OPS-I01 · Logical operators

Short-circuiting: write `has_high_bp(v)` that returns True when `v` is not None and `v["systolic"] >= 140`. Show that
`None and ...` does not raise. Test with `VITALS[1]`, `VITALS[0]` and `None`.

```python
from amerimed import VITALS

def has_high_bp(v):
    return v is not None and v["systolic"] >= 140

print(has_high_bp(VITALS[1]), has_high_bp(VITALS[0]), has_high_bp(None))
```

Output:

```text
True False False
```

### OPS-I02 · Logical operators

`and`/`or` return one of their operands, not just True/False. Print the results of `"" or "unknown"`, `"TX" or "unknown"`,
`0 and 5`, `3 and 5`, then use `or` to default each patient's phone to `"no phone"`.

```python
from amerimed import PATIENTS
print(repr("" or "unknown"), "TX" or "unknown", 0 and 5, 3 and 5)
print([p["phone"] or "no phone" for p in PATIENTS])
```

Output:

```text
'unknown' TX 0 5
['512-555-0101', '212-555-0102', '312-555-0103', '415-555-0104', '713-555-0105', 'no phone', '619-555-0107', '718-555-0108']
```

### OPS-I03 · Comparison operators

Find the encounters whose charge is between 500 and 3000 (inclusive) using a chained comparison. Skip None charges.

```python
from amerimed import ENCOUNTERS
print([e["encounter_id"] for e in ENCOUNTERS if e["charge"] is not None and 500 <= e["charge"] <= 3000])
```

Output:

```text
[1003, 1007, 1009]
```

### OPS-I04 · Bitwise operators

Store patient flags as bits: `ALLERGY=1, FALL_RISK=2, DNR=4, VIP=8`. Set ALLERGY and DNR for a patient with `|`, check
for DNR with `&`, toggle VIP with `^` and clear ALLERGY with `& ~`. Print the flags in binary after each step.

```python
ALLERGY, FALL_RISK, DNR, VIP = 1, 2, 4, 8
flags = ALLERGY | DNR
print(f"{flags:04b}", "DNR?", bool(flags & DNR))
flags ^= VIP
print(f"{flags:04b}")
flags &= ~ALLERGY
print(f"{flags:04b}", "FALL_RISK?", bool(flags & FALL_RISK))
```

Output:

```text
0101 DNR? True
1101
1100 FALL_RISK? False
```

### OPS-I05 · Identity operators

Explain `==` vs `is` with lists: `a = [101, 102]`, `b = [101, 102]`, `c = a`. Print `a == b`, `a is b`, `a is c`.

```python
a, b = [101, 102], [101, 102]
c = a
print(a == b, a is b, a is c)
```

Output:

```text
True False True
```

### OPS-I06 · Membership operators

Membership speed: build a list and a set of 100,000 patient ids and time `99_999 in ...` for both with `timeit` (1,000
runs). Print which is faster and explain why in a comment.

```python
import timeit
ids_list = list(range(100_000))
ids_set = set(ids_list)
t_list = timeit.timeit(lambda: 99_999 in ids_list, number=1000)
t_set = timeit.timeit(lambda: 99_999 in ids_set, number=1000)
print("set faster:", t_set < t_list)  # set uses hashing (O(1)); list scans every element (O(n))
```

Output:

```text
set faster: True
```

### OPS-I07 · Assignment operators

Use augmented assignment on collections: start `queue = ["101"]`, do `queue += ["102", "103"]`, `queue *= 2` and for a
string `log = "start"`, `log += ";triage"`. Print results.

```python
queue = ["101"]
queue += ["102", "103"]
queue *= 2
log = "start"
log += ";triage"
print(queue, log)
```

Output:

```text
['101', '102', '103', '101', '102', '103'] start;triage
```

### OPS-I08 · Arithmetic operators

For each claim compute the adjustment `billed - paid` and the collection rate `paid / billed * 100`. Print
`claim_id adjustment rate%`.

```python
from amerimed import CLAIMS
for c in CLAIMS:
    print(c["claim_id"], c["billed"] - c["paid"], f"{c['paid'] / c['billed'] * 100:.1f}%")
```

Output:

```text
C-5001 36.0 80.0%
C-5002 540.0 90.0%
C-5003 1250.5 0.0%
C-5004 64.0 80.0%
C-5005 8900.0 0.0%
C-5006 30.0 80.0%
C-5007 420.0 80.0%
C-5008 980.0 0.0%
```

### OPS-I09 · Comparison operators

Compare tuples: sort `VITALS` by `(systolic, diastolic)` descending using tuple comparison and print the top 3 readings.

```python
from amerimed import VITALS
top = sorted(VITALS, key=lambda v: (v["systolic"], v["diastolic"]), reverse=True)[:3]
print([(v["patient_id"], v["systolic"], v["diastolic"]) for v in top])
```

Output:

```text
[(106, 165, 100), (102, 152, 95), (104, 141, 90)]
```

### OPS-I10 · Logical operators

Select patients who are (from TX or FL) and (insured by Medicare or Aetna) and not missing a phone. Print their names.

```python
from amerimed import PATIENTS
print([p["name"] for p in PATIENTS
       if p["state"] in ("TX", "FL") and p["insurance"] in ("Medicare", "Aetna") and p["phone"] is not None])
```

Output:

```text
['Maria Lopez', 'Emily Davis']
```

### OPS-I11 · Membership operators

Using `DIAGNOSES`, print the encounter ids that have a hypertension code (`"I10"`) and check if `(1004, "E11.9")` is in the list.

```python
from amerimed import DIAGNOSES
print([eid for eid, code in DIAGNOSES if code == "I10"])
print((1004, "E11.9") in DIAGNOSES)
```

Output:

```text
[1002, 1004, 1007]
True
```

### OPS-I12 · Arithmetic operators

Operator precedence: predict then print `2 + 3 * 4 ** 2 / 8 - 1` and the same with parentheses `((2 + 3) * 4) ** 2 / (8 - 1)`.

```python
print(2 + 3 * 4 ** 2 / 8 - 1, ((2 + 3) * 4) ** 2 / (8 - 1))
```

Output:

```text
7.0 57.142857142857146
```

### OPS-I13 · Bitwise operators

Check whether an int is even with `n & 1` and multiply by 8 with `<< 3`. Apply both to every patient id.

```python
from amerimed import PATIENTS
for p in PATIENTS:
    n = p["patient_id"]
    print(n, "even" if n & 1 == 0 else "odd", n << 3)
```

Output:

```text
101 odd 808
102 even 816
103 odd 824
104 even 832
105 odd 840
106 even 848
107 odd 856
108 even 864
```

### OPS-I14 · Assignment operators

Use the walrus operator in a `while` loop to pop encounters from a queue list until it is empty, printing each id.

```python
from amerimed import ENCOUNTERS
queue = [e["encounter_id"] for e in ENCOUNTERS[:4]]
while queue and (eid := queue.pop(0)):
    print("processing", eid)
```

Output:

```text
processing 1001
processing 1002
processing 1003
processing 1004
```

### OPS-I15 · Comparison operators

Find the patient with the highest total charges using `max` with a key, and the oldest patient by comparing ISO date strings
(`"1948-05-08" < "1959-11-02"`). Explain in a comment why ISO strings compare correctly.

```python
from amerimed import ENCOUNTERS, PATIENTS
totals = {}
for e in ENCOUNTERS:
    totals[e["patient_id"]] = totals.get(e["patient_id"], 0) + (e["charge"] or 0)
print(max(totals, key=totals.get), min(PATIENTS, key=lambda p: p["dob"])["name"])
```

Output:

```text
104 David Wilson
```

## Advanced

### OPS-A01 · Arithmetic operators

Implement operator overloading: class `Money` with `__add__`, `__sub__`, `__mul__` (by a number), `__eq__` and `__lt__`,
storing cents as int. Total all paid claims with `sum(..., Money(0))`, and compare two amounts.

```python
from functools import total_ordering
from amerimed import CLAIMS

@total_ordering
class Money:
    def __init__(self, amount=0):
        self.cents = round(amount * 100)

    @classmethod
    def _c(cls, cents):
        m = cls()
        m.cents = cents
        return m

    def __add__(self, o):
        return Money._c(self.cents + o.cents)

    def __sub__(self, o):
        return Money._c(self.cents - o.cents)

    def __mul__(self, k):
        return Money._c(round(self.cents * k))

    def __eq__(self, o):
        return self.cents == o.cents

    def __lt__(self, o):
        return self.cents < o.cents

    def __repr__(self):
        return f"${self.cents / 100:,.2f}"

paid = sum((Money(c["paid"]) for c in CLAIMS), Money(0))
print(paid, paid * 0.1, Money(180) < Money(320), Money(0.1) + Money(0.2) == Money(0.3))
```

Output:

```text
$7,060.00 $706.00 True True
```

### OPS-A02 · Bitwise operators

Use `enum.Flag` for patient alerts (`ALLERGY`, `FALL_RISK`, `DNR`, `ISOLATION`). Combine flags with `|`, test with `in`,
remove with `& ~`, and print the members of a combined value.

```python
from enum import Flag, auto

class Alert(Flag):
    ALLERGY = auto()
    FALL_RISK = auto()
    DNR = auto()
    ISOLATION = auto()

a = Alert.ALLERGY | Alert.DNR | Alert.ISOLATION
print(Alert.DNR in a, Alert.FALL_RISK in a)
a &= ~Alert.DNR
print([m.name for m in a], a.value)
```

Output:

```text
True False
['ALLERGY', 'ISOLATION'] 9
```

### OPS-A03 · Comparison operators

Make a `Patient` class sortable by (last name, first name) using `functools.total_ordering` with `__eq__` and `__lt__`.
Sort `PATIENTS` as `Patient` objects and print the names.

```python
from functools import total_ordering
from amerimed import PATIENTS

@total_ordering
class Patient:
    def __init__(self, name):
        self.first, self.last = name.split(" ", 1)

    def _key(self):
        return (self.last, self.first)

    def __eq__(self, other):
        return self._key() == other._key()

    def __lt__(self, other):
        return self._key() < other._key()

print([f"{p.last}, {p.first}" for p in sorted(Patient(x["name"]) for x in PATIENTS)])
```

Output:

```text
['Brown, Michael', 'Carter, James', 'Chen, Robert', 'Davis, Emily', 'Khan, Aisha', 'Lopez, Maria', 'Rossi, Sofia', 'Wilson, David']
```

### OPS-A04 · Membership operators

Implement `__contains__` on a `Ward` class so `patient_id in ward` works, and an `__iter__` fallback demo: show that a
class with only `__iter__` also supports `in`. Use patients 101, 103, 105.

```python
class Ward:
    def __init__(self, ids):
        self._ids = set(ids)

    def __contains__(self, pid):
        print("  (__contains__ called)")
        return pid in self._ids

class IterWard:
    def __init__(self, ids):
        self._ids = list(ids)

    def __iter__(self):
        return iter(self._ids)

print(103 in Ward([101, 103, 105]))
print(104 in IterWard([101, 103, 105]))
```

Output:

```text
  (__contains__ called)
True
False
```

### OPS-A05 · Logical operators

Write `rule_engine(patient, vitals)` that returns a triage level using combined logical rules:
`"RED"` when systolic >= 160 or (temp >= 101 and heart_rate > 100); `"YELLOW"` when systolic >= 140 or temp >= 100.4;
otherwise `"GREEN"`. Handle None heart rate. Apply it to every row in `VITALS`.

```python
from amerimed import VITALS

def rule_engine(v):
    hr = v["heart_rate"] or 0
    if v["systolic"] >= 160 or (v["temp_f"] >= 101 and hr > 100):
        return "RED"
    if v["systolic"] >= 140 or v["temp_f"] >= 100.4:
        return "YELLOW"
    return "GREEN"

for v in VITALS:
    print(v["patient_id"], v["date"], rule_engine(v))
```

Output:

```text
101 2024-01-05 GREEN
102 2024-01-09 YELLOW
103 2024-01-15 RED
101 2024-02-02 GREEN
104 2024-02-11 YELLOW
105 2024-02-20 GREEN
106 2024-03-01 RED
107 2024-03-07 GREEN
```

### OPS-A06 · Arithmetic operators

Use the `operator` module (`operator.add`, `mul`, `itemgetter`, `attrgetter`) with `functools.reduce` to compute the
total billed and the product of `(1 - denial_rate)` factors `[0.95, 0.9, 0.98]`.

```python
import operator
from functools import reduce
from amerimed import CLAIMS
billed = reduce(operator.add, map(operator.itemgetter("billed"), CLAIMS))
survival = reduce(operator.mul, [0.95, 0.9, 0.98])
print(billed, round(survival, 4))
```

Output:

```text
19280.5 0.8379
```

### OPS-A07 · Identity operators

Explain why `x == None` should be `x is None`: create a class whose `__eq__` always returns True and show that `obj == None`
is True but `obj is None` is False.

```python
class Weird:
    def __eq__(self, other):
        return True

obj = Weird()
print(obj == None, obj is None)  # noqa: E711
```

Output:

```text
True False
```

### OPS-A08 · Assignment operators

Implement `__iadd__` on a `Census` class so that `census += patient_id` adds to an internal set and returns self. Show that
the object id stays the same, unlike `+=` on a tuple which creates a new object.

```python
class Census:
    def __init__(self):
        self.ids = set()

    def __iadd__(self, pid):
        self.ids.add(pid)
        return self

c = Census()
before = id(c)
c += 101
c += 102
print(sorted(c.ids), id(c) == before)
t = (101,)
tid = id(t)
t += (102,)
print(t, id(t) == tid)
```

Output:

```text
[101, 102] True
(101, 102) False
```

### OPS-A09 · Bitwise operators

Pack a blood-pressure reading into one int: systolic in the high 8 bits and diastolic in the low 8 bits
(`(sys << 8) | dia`). Write `pack` and `unpack` and round-trip every `VITALS` reading.

```python
from amerimed import VITALS

def pack(s, d):
    return (s << 8) | d

def unpack(n):
    return n >> 8, n & 0xFF

for v in VITALS:
    n = pack(v["systolic"], v["diastolic"])
    assert unpack(n) == (v["systolic"], v["diastolic"])
    print(n, unpack(n))
```

Output:

```text
32850 (128, 82)
39007 (152, 95)
30284 (118, 76)
34645 (135, 85)
36186 (141, 90)
28230 (110, 70)
42340 (165, 100)
31312 (122, 80)
```

### OPS-A10 · Comparison operators

Floats can't be compared with `==`. Find vitals whose temperature equals 98.6 within a tolerance of 0.05 using
`math.isclose(abs_tol=...)`, and show why `0.1 * 3 == 0.3` fails.

```python
import math
from amerimed import VITALS
print(0.1 * 3 == 0.3, math.isclose(0.1 * 3, 0.3))
print([v["patient_id"] for v in VITALS if math.isclose(v["temp_f"], 98.6, abs_tol=0.05)])
```

Output:

```text
False True
[101]
```

### OPS-A11 · Membership operators

Write a function that validates a list of ICD-10 codes against `ICD10_CODES` and returns `(valid, unknown)` sets using set
operators `&` and `-`. Test with `["I10", "E11.9", "Z99.9", "R50.9", "XX"]`.

```python
from amerimed import ICD10_CODES

def validate(codes):
    codes = set(codes)
    return codes & ICD10_CODES.keys(), codes - ICD10_CODES.keys()

valid, unknown = validate(["I10", "E11.9", "Z99.9", "R50.9", "XX"])
print(sorted(valid), sorted(unknown))
```

Output:

```text
['E11.9', 'I10', 'R50.9'] ['XX', 'Z99.9']
```

### OPS-A12 · Logical operators

Build a tiny filter language: a list of `(field, op, value)` rules combined with AND, where op is one of
`== != < <= > >= in`. Use the `operator` module to apply them to `ENCOUNTERS`. Find Closed encounters with charge > 1000
of type in ("Emergency", "Inpatient").

```python
import operator as op
from amerimed import ENCOUNTERS
OPS = {"==": op.eq, "!=": op.ne, "<": op.lt, "<=": op.le, ">": op.gt, ">=": op.ge,
       "in": lambda a, b: a in b}
rules = [("status", "==", "Closed"), ("charge", ">", 1000), ("type", "in", ("Emergency", "Inpatient"))]

def matches(row):
    return all(row[f] is not None and OPS[o](row[f], v) for f, o, v in rules)

print([e["encounter_id"] for e in ENCOUNTERS if matches(e)])
```

Output:

```text
[1002, 1003, 1007]
```

### OPS-A13 · Arithmetic operators

Implement `__truediv__` and `__floordiv__` for a `Dose` class (milligrams) so `Dose(1000) / Dose(250)` returns 4.0 and
`Dose(1000) // 3` returns a `Dose`. Add `__rmul__` so `3 * Dose(500)` works.

```python
class Dose:
    def __init__(self, mg):
        self.mg = mg

    def __truediv__(self, other):
        return self.mg / other.mg if isinstance(other, Dose) else Dose(self.mg / other)

    def __floordiv__(self, k):
        return Dose(self.mg // k)

    def __mul__(self, k):
        return Dose(self.mg * k)

    __rmul__ = __mul__

    def __repr__(self):
        return f"Dose({self.mg} mg)"

print(Dose(1000) / Dose(250), Dose(1000) // 3, 3 * Dose(500))
```

Output:

```text
4.0 Dose(333 mg) Dose(1500 mg)
```

### OPS-A14 · Comparison operators

Use `sorted` with a multi-key tuple to rank claims: Denied first, then Pending, then Paid; within a status by billed
amount descending. Print the order.

```python
from amerimed import CLAIMS
rank = {"Denied": 0, "Pending": 1, "Paid": 2}
for c in sorted(CLAIMS, key=lambda c: (rank[c["status"]], -c["billed"])):
    print(c["claim_id"], c["status"], c["billed"])
```

Output:

```text
C-5003 Denied 1250.5
C-5008 Denied 980.0
C-5005 Pending 8900.0
C-5002 Paid 5400.0
C-5007 Paid 2100.0
C-5004 Paid 320.0
C-5001 Paid 180.0
C-5006 Paid 150.0
```

### OPS-A15 · Assignment operators

Show a subtle `+=` bug with tuples holding lists: `t = ([],)`; run `t[0] += [1]` inside try/except, print the exception
AND the tuple afterwards, and explain in a comment why the list was changed even though an error was raised.

```python
t = ([],)
try:
    t[0] += [101]
except TypeError as e:
    print("TypeError:", e)
print(t)  # list.__iadd__ mutates in place first; only the item re-assignment into the tuple fails
```

Output:

```text
TypeError: 'tuple' object does not support item assignment
([101],)
```

## Expert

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

```python
NAMES = ["ALLERGY", "FALL_RISK", "DNR", "ISOLATION", "DIABETIC"]
FLAG = {name: 1 << i for i, name in enumerate(NAMES)}

def encode(names):
    mask = 0
    for n in names:
        mask |= FLAG[n]
    return mask

def decode(mask):
    return [n for n in NAMES if mask & FLAG[n]]

def add(mask, name):
    return mask | FLAG[name]

def remove(mask, name):
    return mask & ~FLAG[name]

def toggle(mask, name):
    return mask ^ FLAG[name]

def has_all(mask, *names):
    want = encode(names)
    return mask & want == want

m = encode(["DNR", "ALLERGY"])
assert m == 5 and decode(m) == ["ALLERGY", "DNR"]
assert remove(m, "FALL_RISK") == 5 and remove(m, "DNR") == 1
assert toggle(toggle(m, "DIABETIC"), "DIABETIC") == m
assert has_all(add(m, "ISOLATION"), "DNR", "ISOLATION") and not has_all(m, "DNR", "ISOLATION")
assert decode(encode([])) == [] and decode(31) == ["ALLERGY", "FALL_RISK", "DNR", "ISOLATION", "DIABETIC"]
print(m, bin(m), decode(add(m, "ISOLATION")))
```

Output:

```text
5 0b101 ['ALLERGY', 'DNR', 'ISOLATION']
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

```python
def audit(pairs):
    return [(a == b, a is b) for a, b in pairs]

def find_index(items, target):
    for i, item in enumerate(items):
        if item is target or item == target:  # same rule list.index uses
            return i
    return -1

a = [1, 2]
assert audit([(a, [1, 2]), (a, a)]) == [(True, False), (True, True)]

class Liar:
    def __eq__(self, other):
        return True

assert audit([(Liar(), None)]) == [(True, False)]
nan = float("nan")
assert find_index([1.0, nan, 3.0], nan) == 1 and [nan].index(nan) == 0
assert find_index([1.0, float("nan")], float("nan")) == -1  # different nan objects, and nan != nan
assert find_index(["x", "y"], "y") == 1
print(audit([(a, [1, 2]), (a, a), (Liar(), None)]))
```

Output:

```text
[(True, False), (True, True), (True, False)]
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

```python
from amerimed import PRESCRIPTIONS

def dispense(dose_mg, days, strengths):
    per_day, rest = {}, dose_mg
    for s in sorted(strengths, reverse=True):
        count, rest = divmod(rest, s)  # same as rest // s, rest % s
        if count:
            per_day[s] = count
    return per_day, sum(per_day.values()) * days, rest

assert dispense(500, 90, [500, 250, 100, 20, 10, 5]) == ({500: 1}, 90, 0)
assert dispense(400, 10, [500, 250, 100, 20, 10, 5]) == ({250: 1, 100: 1, 20: 2, 10: 1}, 50, 0)
assert dispense(7, 30, [5]) == ({5: 1}, 30, 2)
assert dispense(0, 5, [5]) == ({}, 0, 0)
for rx in PRESCRIPTIONS:
    print(rx["drug"], rx["dose_mg"], dispense(rx["dose_mg"], rx["days"], [500, 250, 100, 20, 10, 5]))
```

Output:

```text
Metformin 500 ({500: 1}, 90, 0)
Atorvastatin 20 ({20: 1}, 30, 0)
Lisinopril 10 ({10: 1}, 30, 0)
Ibuprofen 400 ({250: 1, 100: 1, 20: 2, 10: 1}, 50, 0)
Warfarin 5 ({5: 1}, 60, 0)
Amoxicillin 500 ({500: 1}, 7, 0)
Lisinopril 10 ({10: 1}, 90, 0)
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

```python
from amerimed import VITALS

def triage(v):
    s, d, t, hr = v["systolic"], v["diastolic"], v["temp_f"], v["heart_rate"]
    red = [name for name, bad in (("systolic", s >= 160), ("diastolic", d >= 100), ("temp", t >= 103),
                                  ("heart_rate", hr is not None and hr > 120)) if bad]
    amber = [name for name, bad in (("systolic", 130 <= s < 160), ("diastolic", 90 <= d < 100),
                                    ("temp", 100.4 <= t < 103),
                                    ("heart_rate", hr is not None and 100 < hr <= 120)) if bad]
    level = red and "RED" or amber and "AMBER" or "GREEN"
    return level, red or amber

result = {(v["patient_id"], v["date"]): triage(v)[0] for v in VITALS}
assert result[(106, "2024-03-01")] == "RED"
assert result[(103, "2024-01-15")] == "AMBER" and "temp" in triage(VITALS[2])[1]
assert result[(105, "2024-02-20")] == "GREEN"
assert sorted(result.values()).count("AMBER") == 4
for v in VITALS:
    print(v["patient_id"], v["date"], *triage(v))
```

Output:

```text
101 2024-01-05 GREEN []
102 2024-01-09 AMBER ['systolic', 'diastolic']
103 2024-01-15 AMBER ['temp', 'heart_rate']
101 2024-02-02 AMBER ['systolic']
104 2024-02-11 AMBER ['systolic', 'diastolic']
105 2024-02-20 GREEN []
106 2024-03-01 RED ['systolic', 'diastolic']
107 2024-03-07 GREEN []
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

```python
def running_balance(events):
    balance, history, shares = 0, [], []
    for kind, amount in events:
        if kind == "charge":
            balance += round(amount * 100)
        elif kind in ("payment", "adjustment"):
            balance -= round(amount * 100)
        elif kind == "interest":
            balance = round(balance * (1 + amount))  # *= on an int would give a float
        elif kind == "split":
            each = balance
            each //= amount
            rest = balance
            rest %= amount
            shares = [each + rest] + [each] * (amount - 1)
        history.append(balance)
    return history, shares

hist, shares = running_balance([("charge", 1250.50), ("payment", 250.50), ("interest", 0.015), ("split", 3)])
assert hist == [125050, 100000, 101500, 101500]
assert shares == [33834, 33833, 33833] and sum(shares) == 101500
assert running_balance([]) == ([], [])
print([f"${c / 100:,.2f}" for c in hist], shares)
```

Output:

```text
['$1,250.50', '$1,000.00', '$1,015.00', '$1,015.00'] [33834, 33833, 33833]
```
