# 06 · Conditional Decision Making — instructor solutions

[Instructor index](README.md) · [Student questions](../questions/06_conditionals.md) · Source: [06_conditionals.py](06_conditionals.py)

Reference answers only: any answer that produces the same result is acceptable. Output shown is from an actual run against `amerimed.py`.

## Beginner

### COND-B01 · if statement

`temp_f = 101.3`. If the temperature is 100.4 or higher, print `Fever alert`.

```python
temp_f = 101.3
if temp_f >= 100.4:
    print("Fever alert")
```

Output:

```text
Fever alert
```

### COND-B02 · if-else

`age = 17`. Print `Adult ward` if age is 18 or more, otherwise `Pediatric ward`.

```python
age = 17
if age >= 18:
    print("Adult ward")
else:
    print("Pediatric ward")
```

Output:

```text
Pediatric ward
```

### COND-B03 · if-else

`beds_free = 0`. Print `Admit patient` if there are free beds, otherwise `Divert ambulance`.

```python
beds_free = 0
if beds_free > 0:
    print("Admit patient")
else:
    print("Divert ambulance")
```

Output:

```text
Divert ambulance
```

### COND-B04 · if-elif-else

Classify `systolic = 135`: below 120 `Normal`, 120-129 `Elevated`, 130-139 `Stage 1`, 140 or more `Stage 2`.

```python
systolic = 135
if systolic < 120:
    print("Normal")
elif systolic < 130:
    print("Elevated")
elif systolic < 140:
    print("Stage 1")
else:
    print("Stage 2")
```

Output:

```text
Stage 1
```

### COND-B05 · if-elif-else

Print the claim message for `status = "Denied"`: Paid -> `Closed`, Pending -> `Waiting for payer`, Denied ->
`Send to appeals`, anything else -> `Unknown status`.

```python
status = "Denied"
if status == "Paid":
    print("Closed")
elif status == "Pending":
    print("Waiting for payer")
elif status == "Denied":
    print("Send to appeals")
else:
    print("Unknown status")
```

Output:

```text
Send to appeals
```

### COND-B06 · Nested if

`is_insured = True`, `has_referral = False`. If insured, then check the referral: with referral print `Specialist covered`,
without print `Referral needed`. If not insured print `Self-pay`.

```python
is_insured, has_referral = True, False
if is_insured:
    if has_referral:
        print("Specialist covered")
    else:
        print("Referral needed")
else:
    print("Self-pay")
```

Output:

```text
Referral needed
```

### COND-B07 · Short-hand if

Use a conditional expression to set `label = "Senior" if age >= 65 else "Adult"` for `age = 70` and print it.

```python
age = 70
label = "Senior" if age >= 65 else "Adult"
print(label)
```

Output:

```text
Senior
```

### COND-B08 · Short-hand if

Write a one-line `if` that prints `Missing email` when `PATIENTS[3]["email"]` is None.

```python
from amerimed import PATIENTS
if PATIENTS[3]["email"] is None: print("Missing email")  # noqa: E701
```

Output:

```text
Missing email
```

### COND-B09 · Logical operators

`heart_rate = 104` and `temp_f = 101.3`. Print `Possible infection` if heart rate is above 100 AND temperature is 100.4 or more.

```python
heart_rate, temp_f = 104, 101.3
if heart_rate > 100 and temp_f >= 100.4:
    print("Possible infection")
```

Output:

```text
Possible infection
```

### COND-B10 · Logical operators

A visit is urgent when `type == "Emergency"` OR `charge > 5000`. Check encounter 1002 from `ENCOUNTERS`.

```python
from amerimed import ENCOUNTERS
e = ENCOUNTERS[1]
if e["type"] == "Emergency" or e["charge"] > 5000:
    print(e["encounter_id"], "urgent")
else:
    print(e["encounter_id"], "routine")
```

Output:

```text
1002 urgent
```

### COND-B11 · Logical operators

Use `not`: if the patient is NOT on Medicare (check `PATIENTS[1]`), print `Check private insurance`.

```python
from amerimed import PATIENTS
if not PATIENTS[1]["insurance"] == "Medicare":
    print("Check private insurance")
```

Output:

```text
Check private insurance
```

### COND-B12 · if-else

Check if a patient id entered as text `"105"` is a digit string; if yes convert and print it, otherwise print `Invalid id`.

```python
text = "105"
if text.isdigit():
    print(int(text))
else:
    print("Invalid id")
```

Output:

```text
105
```

### COND-B13 · if statement

Use truthiness: `allergies = []`. If the list is empty print `No known allergies`, otherwise print the list.

```python
allergies = []
if not allergies:
    print("No known allergies")
else:
    print(allergies)
```

Output:

```text
No known allergies
```

### COND-B14 · if-elif-else

Determine the shift for `hour = 15`: 7-14 `Day`, 15-22 `Evening`, otherwise `Night`.

```python
hour = 15
if 7 <= hour <= 14:
    print("Day")
elif 15 <= hour <= 22:
    print("Evening")
else:
    print("Night")
```

Output:

```text
Evening
```

### COND-B15 · if statement

For each patient in `PATIENTS`, print the name only if the state is `"TX"`.

```python
from amerimed import PATIENTS
for p in PATIENTS:
    if p["state"] == "TX":
        print(p["name"])
```

Output:

```text
Maria Lopez
Emily Davis
```

## Intermediate

### COND-I01 · if-elif-else

Write `bmi_category(weight_kg, height_m)` returning Underweight (<18.5), Normal (<25), Overweight (<30) or Obese.
Test with (50, 1.7), (68.5, 1.65), (82, 1.78), (110, 1.75).

```python
def bmi_category(w, h):
    bmi = w / h ** 2
    if bmi < 18.5:
        return "Underweight"
    elif bmi < 25:
        return "Normal"
    elif bmi < 30:
        return "Overweight"
    return "Obese"

print([bmi_category(w, h) for w, h in [(50, 1.7), (68.5, 1.65), (82, 1.78), (110, 1.75)]])
```

Output:

```text
['Underweight', 'Overweight', 'Overweight', 'Obese']
```

### COND-I02 · Nested if

Compute the copay: Medicare 20% of charge, Medicaid $0, Aetna/Cigna: Emergency $250 flat, otherwise 10%; Self-Pay 100%.
Print the copay for every encounter (skip None charges) using the patient's insurance.

```python
from amerimed import ENCOUNTERS, PATIENTS
plan = {p["patient_id"]: p["insurance"] for p in PATIENTS}
for e in ENCOUNTERS:
    if e["charge"] is None:
        continue
    ins = plan[e["patient_id"]]
    if ins == "Medicare":
        copay = e["charge"] * 0.2
    elif ins == "Medicaid":
        copay = 0
    elif ins in ("Aetna", "Cigna"):
        if e["type"] == "Emergency":
            copay = 250
        else:
            copay = e["charge"] * 0.1
    else:
        copay = e["charge"]
    print(e["encounter_id"], ins, f"{copay:.2f}")
```

Output:

```text
1001 Medicare 36.00
1002 Aetna 540.00
1003 Cigna 250.00
1004 Medicare 64.00
1005 Medicaid 0.00
1006 Aetna 15.00
1007 Medicare 420.00
1008 Cigna 21.00
1009 Aetna 250.00
```

### COND-I03 · Logical operators

Flag vitals for review if: systolic >= 140 or diastolic >= 90, or (heart_rate is known and > 100), or temp >= 100.4.
Print each VITALS row's patient id and `REVIEW` or `ok`.

```python
from amerimed import VITALS
for v in VITALS:
    review = (v["systolic"] >= 140 or v["diastolic"] >= 90
              or (v["heart_rate"] is not None and v["heart_rate"] > 100) or v["temp_f"] >= 100.4)
    print(v["patient_id"], v["date"], "REVIEW" if review else "ok")
```

Output:

```text
101 2024-01-05 ok
102 2024-01-09 REVIEW
103 2024-01-15 REVIEW
101 2024-02-02 ok
104 2024-02-11 REVIEW
105 2024-02-20 ok
106 2024-03-01 REVIEW
107 2024-03-07 ok
```

### COND-I04 · Short-hand if

Use nested conditional expressions to label each claim: `"write-off"` if Denied, `"open"` if Pending, else `"full"`
when paid >= 90% of billed or `"partial"`. Print `claim_id label`.

```python
from amerimed import CLAIMS
for c in CLAIMS:
    label = ("write-off" if c["status"] == "Denied" else "open" if c["status"] == "Pending"
             else "full" if c["paid"] >= 0.9 * c["billed"] else "partial")
    print(c["claim_id"], label)
```

Output:

```text
C-5001 partial
C-5002 full
C-5003 write-off
C-5004 partial
C-5005 open
C-5006 partial
C-5007 partial
C-5008 write-off
```

### COND-I05 · if-elif-else

Compute each patient's age on 2024-06-01 from `dob` (account for whether the birthday has happened) and print the age
group: 0-17 Child, 18-64 Adult, 65+ Senior.

```python
from datetime import date
from amerimed import PATIENTS
today = date(2024, 6, 1)
for p in PATIENTS:
    d = date.fromisoformat(p["dob"])
    age = today.year - d.year - ((today.month, today.day) < (d.month, d.day))
    group = "Child" if age < 18 else "Adult" if age < 65 else "Senior"
    print(p["name"], age, group)
```

Output:

```text
Maria Lopez 40 Adult
James Carter 64 Adult
Aisha Khan 31 Adult
Robert Chen 49 Adult
Emily Davis 22 Adult
David Wilson 76 Senior
Sofia Rossi 35 Adult
Michael Brown 58 Adult
```

### COND-I06 · Nested if

Validate a login attempt: user must exist in `{"nurse01": "Nurse!2024", "dr_reed": "Heart#123"}`; if the user exists,
check password; if wrong, say how many attempts remain out of 3 (`attempts_used = 2`). Test three cases.

```python
users = {"nurse01": "Nurse!2024", "dr_reed": "Heart#123"}

def login(user, pw, attempts_used):
    if user in users:
        if users[user] == pw:
            return "Welcome " + user
        else:
            left = 3 - attempts_used - 1
            return f"Wrong password, {left} attempt(s) left" if left > 0 else "Account locked"
    return "Unknown user"

print(login("nurse01", "Nurse!2024", 0))
print(login("dr_reed", "bad", 0))
print(login("dr_reed", "bad", 2))
print(login("admin", "x", 0))
```

Output:

```text
Welcome nurse01
Wrong password, 2 attempt(s) left
Account locked
Unknown user
```

### COND-I07 · if-elif-else

Triage the ER using ESI-like rules on a dict `{"breathing": bool, "pain": 0-10, "hr": int}`: not breathing -> 1;
pain >= 8 or hr > 120 -> 2; pain >= 5 -> 3; else 4. Test on four patients.

```python
def esi(p):
    if not p["breathing"]:
        return 1
    elif p["pain"] >= 8 or p["hr"] > 120:
        return 2
    elif p["pain"] >= 5:
        return 3
    return 4

for p in [{"breathing": False, "pain": 0, "hr": 40}, {"breathing": True, "pain": 9, "hr": 90},
          {"breathing": True, "pain": 6, "hr": 88}, {"breathing": True, "pain": 2, "hr": 70}]:
    print(p, "-> ESI", esi(p))
```

Output:

```text
{'breathing': False, 'pain': 0, 'hr': 40} -> ESI 1
{'breathing': True, 'pain': 9, 'hr': 90} -> ESI 2
{'breathing': True, 'pain': 6, 'hr': 88} -> ESI 3
{'breathing': True, 'pain': 2, 'hr': 70} -> ESI 4
```

### COND-I08 · if statement

For each encounter, print a warning when the charge is missing, otherwise print the charge category: `<500 low`,
`<3000 medium`, else `high`. Use `continue` for missing charges.

```python
from amerimed import ENCOUNTERS
for e in ENCOUNTERS:
    if e["charge"] is None:
        print(e["encounter_id"], "WARNING: no charge")
        continue
    cat = "low" if e["charge"] < 500 else "medium" if e["charge"] < 3000 else "high"
    print(e["encounter_id"], cat)
```

Output:

```text
1001 low
1002 high
1003 medium
1004 low
1005 high
1006 low
1007 medium
1008 low
1009 medium
1010 WARNING: no charge
```

### COND-I09 · Logical operators

Use `any()` and `all()` in conditions: print whether any claim is Denied, whether all claims have billed > 0, and whether
all patients have a phone.

```python
from amerimed import CLAIMS, PATIENTS
print(any(c["status"] == "Denied" for c in CLAIMS), all(c["billed"] > 0 for c in CLAIMS),
      all(p["phone"] for p in PATIENTS))
```

Output:

```text
True True False
```

### COND-I10 · Nested if

Drug interaction check: warn if a patient takes Warfarin AND (Ibuprofen or Aspirin); warn if a patient takes two drugs from
the same class `{"Lisinopril": "ACE", "Enalapril": "ACE"}`. Apply to `PRESCRIPTIONS` grouped by patient.

```python
from amerimed import PRESCRIPTIONS
drug_class = {"Lisinopril": "ACE", "Enalapril": "ACE"}
by_patient = {}
for rx in PRESCRIPTIONS:
    by_patient.setdefault(rx["patient_id"], set()).add(rx["drug"])
for pid, drugs in by_patient.items():
    if "Warfarin" in drugs:
        if drugs & {"Ibuprofen", "Aspirin"}:
            print(pid, "bleeding risk")
    classes = [drug_class[d] for d in drugs if d in drug_class]
    if len(classes) != len(set(classes)):
        print(pid, "duplicate drug class")
    print(pid, sorted(drugs), "checked")
```

Output:

```text
101 ['Lisinopril', 'Metformin'] checked
102 ['Atorvastatin', 'Lisinopril'] checked
104 ['Ibuprofen'] checked
106 ['Warfarin'] checked
107 ['Amoxicillin'] checked
```

### COND-I11 · if-else

Write `safe_divide(paid, billed)` that returns the collection rate or `None` when billed is 0, and print the rate for a
claim with billed 0 and for `CLAIMS[0]`.

```python
from amerimed import CLAIMS

def safe_divide(paid, billed):
    if billed == 0:
        return None
    else:
        return paid / billed

print(safe_divide(10, 0), safe_divide(CLAIMS[0]["paid"], CLAIMS[0]["billed"]))
```

Output:

```text
None 0.8
```

### COND-I12 · Short-hand if

Build a list of `"Y"`/`"N"` flags for whether each patient is on a public plan (Medicare/Medicaid) using a conditional
expression inside a list comprehension.

```python
from amerimed import PATIENTS
print([("Y" if p["insurance"] in ("Medicare", "Medicaid") else "N") for p in PATIENTS])
```

Output:

```text
['Y', 'N', 'N', 'Y', 'N', 'Y', 'N', 'N']
```

### COND-I13 · if-elif-else

Convert a pain score input (0-10) into a word: 0 `none`, 1-3 `mild`, 4-6 `moderate`, 7-10 `severe`. Reject values outside 0-10
or non-integers with a message. Test `[0, 2, 5, 9, 11, -1, 4.5]`.

```python
def pain_word(score):
    if not isinstance(score, int) or not 0 <= score <= 10:
        return f"invalid score {score!r}"
    if score == 0:
        return "none"
    elif score <= 3:
        return "mild"
    elif score <= 6:
        return "moderate"
    return "severe"

print([pain_word(s) for s in [0, 2, 5, 9, 11, -1, 4.5]])
```

Output:

```text
['none', 'mild', 'moderate', 'severe', 'invalid score 11', 'invalid score -1', 'invalid score 4.5']
```

### COND-I14 · Logical operators

De Morgan's laws: rewrite `not (is_insured and has_referral)` as `not is_insured or not has_referral` and prove both
give the same result for all four True/False combinations.

```python
from itertools import product
for ins, ref in product([True, False], repeat=2):
    print(ins, ref, not (ins and ref), (not ins) or (not ref))
```

Output:

```text
True True False False
True False True True
False True True True
False False True True
```

### COND-I15 · if statement

Find patients whose email domain is not `example.com` OR who have no email, and print why for each one.

```python
from amerimed import PATIENTS
for p in PATIENTS:
    if p["email"] is None:
        print(p["name"], "no email")
    elif not p["email"].endswith("@example.com"):
        print(p["name"], "external domain")
print("check done")
```

Output:

```text
Robert Chen no email
check done
```

## Advanced

### COND-A01 · match statement

Use structural pattern matching (`match`/`case`) to route claims: Denied with billed > 1000 -> `"senior appeals"`;
Denied -> `"appeals"`; Pending from Medicaid -> `"state follow-up"`; Paid with paid < billed * 0.8 -> `"underpayment review"`;
otherwise `"close"`. Use guards.

```python
from amerimed import CLAIMS

def route(c):
    match c:
        case {"status": "Denied", "billed": b} if b > 1000:
            return "senior appeals"
        case {"status": "Denied"}:
            return "appeals"
        case {"status": "Pending", "payer": "Medicaid"}:
            return "state follow-up"
        case {"status": "Paid", "paid": p, "billed": b} if p < b * 0.8:
            return "underpayment review"
        case _:
            return "close"

for c in CLAIMS:
    print(c["claim_id"], route(c))
```

Output:

```text
C-5001 close
C-5002 close
C-5003 senior appeals
C-5004 close
C-5005 state follow-up
C-5006 close
C-5007 close
C-5008 appeals
```

### COND-A02 · if-elif-else

Replace a long if-elif chain with a lookup table: map encounter type to a handler function (`Outpatient`, `Inpatient`,
`Emergency`) that returns the follow-up days (7, 14, 3), with a default handler for unknown types. Apply to ENCOUNTERS
and a fake type `"Telehealth"`.

```python
from amerimed import ENCOUNTERS
handlers = {"Outpatient": lambda e: 7, "Inpatient": lambda e: 14, "Emergency": lambda e: 3}

def follow_up(e):
    return handlers.get(e["type"], lambda e: 30)(e)

for e in ENCOUNTERS[:4] + [{"encounter_id": 9999, "type": "Telehealth"}]:
    print(e["encounter_id"], e["type"], follow_up(e))
```

Output:

```text
1001 Outpatient 7
1002 Inpatient 14
1003 Emergency 3
1004 Outpatient 7
9999 Telehealth 30
```

### COND-A03 · Nested if

Flatten deeply nested ifs with guard clauses: write `can_schedule(patient, provider, slot)` that returns
`(False, reason)` early for: no insurance or Self-Pay without deposit, provider specialty Orthopedics without referral,
slot outside 8-17, otherwise `(True, "ok")`. Test 4 cases.

```python
def can_schedule(patient, provider, slot):
    if patient.get("insurance") is None:
        return False, "no insurance on file"
    if patient["insurance"] == "Self-Pay" and not patient.get("deposit"):
        return False, "deposit required"
    if provider["specialty"] == "Orthopedics" and not patient.get("referral"):
        return False, "referral required"
    if not 8 <= slot < 17:
        return False, "outside clinic hours"
    return True, "ok"

ortho = {"specialty": "Orthopedics"}
fam = {"specialty": "Family Medicine"}
print(can_schedule({"insurance": "Self-Pay"}, fam, 9))
print(can_schedule({"insurance": "Aetna"}, ortho, 9))
print(can_schedule({"insurance": "Aetna", "referral": True}, ortho, 18))
print(can_schedule({"insurance": "Aetna"}, fam, 10))
```

Output:

```text
(False, 'deposit required')
(False, 'referral required')
(False, 'outside clinic hours')
(True, 'ok')
```

### COND-A04 · match statement

Parse simple commands for a ward assistant with `match` on `command.split()`:
`"admit 101 ICU"`, `"discharge 101"`, `"transfer 101 ICU ER"`, `"list"`, and anything else -> help text. Maintain a
dict of patient -> ward and print the state after each command.

```python
wards = {}

def handle(command):
    match command.split():
        case ["admit", pid, ward]:
            wards[pid] = ward
        case ["discharge", pid] if pid in wards:
            del wards[pid]
        case ["transfer", pid, src, dst] if wards.get(pid) == src:
            wards[pid] = dst
        case ["list"]:
            return dict(wards)
        case _:
            return f"cannot run {command!r}; try admit/discharge/transfer/list"
    return dict(wards)

for cmd in ["admit 101 ICU", "admit 102 ER", "transfer 101 ICU ER", "discharge 102", "transfer 101 ICU Ward", "list"]:
    print(cmd, "->", handle(cmd))
```

Output:

```text
admit 101 ICU -> {'101': 'ICU'}
admit 102 ER -> {'101': 'ICU', '102': 'ER'}
transfer 101 ICU ER -> {'101': 'ER', '102': 'ER'}
discharge 102 -> {'101': 'ER'}
transfer 101 ICU Ward -> cannot run 'transfer 101 ICU Ward'; try admit/discharge/transfer/list
list -> {'101': 'ER'}
```

### COND-A05 · Logical operators

Implement a clinical "early warning score" (simplified NEWS): points for systolic (<=90:3, 91-100:2, 101-110:1,
111-219:0, >=220:3), heart rate (<=40:3, 41-50:1, 51-90:0, 91-110:1, 111-130:2, >130:3, None:0) and temp
(<=95:3, 95.1-96.8:1, 96.9-100.4:0, 100.5-102.2:1, >102.2:2). Total for each VITALS row and label >=5 as `urgent`.

```python
from amerimed import VITALS

def band(x, rules):
    for limit, pts in rules:
        if x <= limit:
            return pts
    return rules[-1][1]

def news(v):
    s = band(v["systolic"], [(90, 3), (100, 2), (110, 1), (219, 0), (999, 3)])
    hr = 0 if v["heart_rate"] is None else band(v["heart_rate"], [(40, 3), (50, 1), (90, 0), (110, 1), (130, 2), (999, 3)])
    t = band(v["temp_f"], [(95, 3), (96.8, 1), (100.4, 0), (102.2, 1), (999, 2)])
    return s + hr + t

for v in VITALS:
    score = news(v)
    print(v["patient_id"], v["date"], score, "urgent" if score >= 5 else "routine")
```

Output:

```text
101 2024-01-05 0 routine
102 2024-01-09 0 routine
103 2024-01-15 2 routine
101 2024-02-02 0 routine
104 2024-02-11 0 routine
105 2024-02-20 1 routine
106 2024-03-01 1 routine
107 2024-03-07 0 routine
```

### COND-A06 · if-elif-else

Write a prior-authorization decision function using a table of rules evaluated in order, each rule a `(condition, result)`
pair of lambdas/strings. First match wins. Rules: Inpatient & charge > 5000 -> `"PA required"`; Self-Pay -> `"No PA"`;
Emergency -> `"Retro review"`; default `"Auto approve"`. Apply to every encounter joined with patient insurance.

```python
from amerimed import ENCOUNTERS, PATIENTS
plan = {p["patient_id"]: p["insurance"] for p in PATIENTS}
rules = [
    (lambda e: e["type"] == "Inpatient" and (e["charge"] or 0) > 5000, "PA required"),
    (lambda e: e["insurance"] == "Self-Pay", "No PA"),
    (lambda e: e["type"] == "Emergency", "Retro review"),
    (lambda e: True, "Auto approve"),
]
for e in ENCOUNTERS:
    row = {**e, "insurance": plan[e["patient_id"]]}
    print(e["encounter_id"], next(result for cond, result in rules if cond(row)))
```

Output:

```text
1001 Auto approve
1002 PA required
1003 Retro review
1004 Auto approve
1005 PA required
1006 Auto approve
1007 Retro review
1008 Auto approve
1009 Retro review
1010 Auto approve
```

### COND-A07 · Short-hand if

Explain the evaluation order of chained conditional expressions and short-circuiting: write a function `trace(name, value)`
that prints when it is called, then evaluate `trace("a", 0) or trace("b", 5) and trace("c", 0)` and
`trace("x", 1) if trace("cond", False) else trace("y", 2)`. Print which functions ran.

```python
def trace(name, value):
    print("  called", name)
    return value

print("result:", trace("a", 0) or trace("b", 5) and trace("c", 0))
print("result:", trace("x", 1) if trace("cond", False) else trace("y", 2))
```

Output:

```text
  called a
  called b
  called c
result: 0
  called cond
  called y
result: 2
```

### COND-A08 · Nested if

Determine claim eligibility for timely filing: claim must be filed within 90 days of the encounter date for commercial
payers, 365 for Medicare, 180 for Medicaid. Given filing dates `{"C-5001": "2024-02-01", "C-5003": "2024-05-20",
"C-5005": "2024-09-01", "C-5007": "2025-03-15"}`, print on-time/late with days elapsed.

```python
from datetime import date
from amerimed import CLAIMS, ENCOUNTERS
enc_date = {e["encounter_id"]: date.fromisoformat(e["date"]) for e in ENCOUNTERS}
filed = {"C-5001": "2024-02-01", "C-5003": "2024-05-20", "C-5005": "2024-09-01", "C-5007": "2025-03-15"}
limits = {"Medicare": 365, "Medicaid": 180}
for c in CLAIMS:
    if c["claim_id"] not in filed:
        continue
    days = (date.fromisoformat(filed[c["claim_id"]]) - enc_date[c["encounter_id"]]).days
    limit = limits.get(c["payer"], 90)
    print(c["claim_id"], c["payer"], days, "on-time" if days <= limit else f"late (limit {limit})")
```

Output:

```text
C-5001 Medicare 27 on-time
C-5003 Cigna 126 late (limit 90)
C-5005 Medicaid 203 late (limit 180)
C-5007 Medicare 379 late (limit 365)
```

### COND-A09 · if statement

Compare `if x:` with `if x is not None:` on a list of heart rates `[72, 0, None, 104]` and explain which readings each
version would wrongly skip. Write the correct average that keeps 0 but skips None.

```python
rates = [72, 0, None, 104]
print("if x:", [r for r in rates if r])
print("is not None:", [r for r in rates if r is not None])
valid = [r for r in rates if r is not None]
print("avg:", sum(valid) / len(valid))  # `if r:` would also drop the (bogus but real) 0 reading
```

Output:

```text
if x: [72, 104]
is not None: [72, 0, 104]
avg: 58.666666666666664
```

### COND-A10 · match statement

Use `match` with class patterns: define dataclasses `Lab(name, value)`, `Vital(kind, value)` and `Note(text)`. Write
`summarize(event)` that matches `Lab(name="Glucose", value=v) if v > 180`, any `Lab`, `Vital(kind="temp")`, `Note` with
text containing "fall", and a default. Run it on 6 events.

```python
from dataclasses import dataclass

@dataclass
class Lab:
    name: str
    value: float

@dataclass
class Vital:
    kind: str
    value: float

@dataclass
class Note:
    text: str

def summarize(event):
    match event:
        case Lab(name="Glucose", value=v) if v > 180:
            return f"HIGH glucose {v}"
        case Lab(name=n, value=v):
            return f"lab {n}={v}"
        case Vital(kind="temp", value=t):
            return f"temperature {t}F" + (" fever" if t >= 100.4 else "")
        case Note(text=t) if "fall" in t.lower():
            return "fall risk note"
        case _:
            return "other event"

for ev in [Lab("Glucose", 220), Lab("A1C", 6.1), Vital("temp", 101.2), Vital("hr", 80),
           Note("Patient had a fall at home"), Note("eating well")]:
    print(summarize(ev))
```

Output:

```text
HIGH glucose 220
lab A1C=6.1
temperature 101.2F fever
other event
fall risk note
other event
```

### COND-A11 · Logical operators

Write `matches(row, **criteria)` where each criterion value can be a literal (equality), a tuple (membership), or a
callable (predicate). All criteria must pass. Use it to find Closed Emergency/Inpatient encounters with charge > 1000.

```python
from amerimed import ENCOUNTERS

def matches(row, **criteria):
    for field, want in criteria.items():
        value = row.get(field)
        if callable(want):
            ok = value is not None and want(value)
        elif isinstance(want, tuple):
            ok = value in want
        else:
            ok = value == want
        if not ok:
            return False
    return True

print([e["encounter_id"] for e in ENCOUNTERS
       if matches(e, status="Closed", type=("Emergency", "Inpatient"), charge=lambda c: c > 1000)])
```

Output:

```text
[1002, 1003, 1007]
```

### COND-A12 · if-elif-else

Write a function that determines the "next action" for each patient by combining data from several tables:
open encounter -> "finish visit"; denied claim -> "appeal"; on Warfarin -> "INR check"; no encounters -> "outreach";
else "none". A patient can have several actions; print all in priority order.

```python
from amerimed import CLAIMS, ENCOUNTERS, PATIENTS, PRESCRIPTIONS
enc_by_pid = {}
for e in ENCOUNTERS:
    enc_by_pid.setdefault(e["patient_id"], []).append(e)
denied_enc = {c["encounter_id"] for c in CLAIMS if c["status"] == "Denied"}
warfarin = {r["patient_id"] for r in PRESCRIPTIONS if r["drug"] == "Warfarin"}
for p in PATIENTS:
    encs = enc_by_pid.get(p["patient_id"], [])
    actions = []
    if any(e["status"] == "Open" for e in encs):
        actions.append("finish visit")
    if any(e["encounter_id"] in denied_enc for e in encs):
        actions.append("appeal")
    if p["patient_id"] in warfarin:
        actions.append("INR check")
    if not encs:
        actions.append("outreach")
    print(p["patient_id"], actions or ["none"])
```

Output:

```text
101 ['none']
102 ['appeal']
103 ['finish visit', 'appeal']
104 ['finish visit']
105 ['none']
106 ['INR check']
107 ['finish visit']
108 ['outreach']
```

### COND-A13 · Short-hand if

Write `fmt_value(v)` as a single expression returning `"n/a"` for None, `"0"` for zero, a 2-decimal string for floats,
`"yes"/"no"` for bools and `str(v)` otherwise. (Watch the bool/int order.) Test on `[None, 0, 3.14159, True, False, 7, "x"]`.

```python
def fmt_value(v):
    return ("n/a" if v is None else ("yes" if v else "no") if isinstance(v, bool)
            else "0" if v == 0 else f"{v:.2f}" if isinstance(v, float) else str(v))

print([fmt_value(v) for v in [None, 0, 3.14159, True, False, 7, "x"]])
```

Output:

```text
['n/a', '0', '3.14', 'yes', 'no', '7', 'x']
```

### COND-A14 · if-else

Use `try/except/else` together with an if-check to load a dosage from a config dict: if the key is missing use a default,
if the value is not a positive number raise ValueError, else return it. Test `{"Metformin": 500, "Warfarin": -5,
"Ibuprofen": "high"}` for each drug plus `"Aspirin"`.

```python
config = {"Metformin": 500, "Warfarin": -5, "Ibuprofen": "high"}

def dosage(drug, default=100):
    try:
        value = config[drug]
    except KeyError:
        return default
    else:
        if not isinstance(value, (int, float)) or value <= 0:
            raise ValueError(f"bad dose for {drug}: {value!r}")
        return value

for d in ["Metformin", "Warfarin", "Ibuprofen", "Aspirin"]:
    try:
        print(d, dosage(d))
    except ValueError as e:
        print("error:", e)
```

Output:

```text
Metformin 500
error: bad dose for Warfarin: -5
error: bad dose for Ibuprofen: 'high'
Aspirin 100
```

### COND-A15 · Nested if

Determine admission bed type with nested decisions: Emergency + systolic >= 160 -> ICU; Emergency otherwise -> ER Obs;
Inpatient + age >= 65 -> Geriatric; Inpatient otherwise -> Med-Surg; Outpatient -> none. Join ENCOUNTERS with VITALS
(same patient and date) and PATIENTS (age at encounter date).

```python
from datetime import date
from amerimed import ENCOUNTERS, PATIENTS, VITALS
dob = {p["patient_id"]: date.fromisoformat(p["dob"]) for p in PATIENTS}
vit = {(v["patient_id"], v["date"]): v for v in VITALS}
for e in ENCOUNTERS:
    d = date.fromisoformat(e["date"])
    b = dob[e["patient_id"]]
    age = d.year - b.year - ((d.month, d.day) < (b.month, b.day))
    v = vit.get((e["patient_id"], e["date"]))
    if e["type"] == "Emergency":
        bed = "ICU" if v and v["systolic"] >= 160 else "ER Obs"
    elif e["type"] == "Inpatient":
        bed = "Geriatric" if age >= 65 else "Med-Surg"
    else:
        bed = "none"
    print(e["encounter_id"], e["type"], age, bed)
```

Output:

```text
1001 Outpatient 39 none
1002 Inpatient 64 Med-Surg
1003 Emergency 31 ER Obs
1004 Outpatient 39 none
1005 Inpatient 49 Med-Surg
1006 Outpatient 22 none
1007 Emergency 75 ICU
1008 Outpatient 35 none
1009 Emergency 64 ER Obs
1010 Outpatient 31 none
```

## Expert

### COND-E01 · if-elif-else (business rules)

Write `adjudicate(claim, encounter, patient)` that returns `(decision, reason)` for a claim, applying the rules **in
this order** (the first rule that fires wins):
1. encounter missing -> `("REJECT", "no encounter")`
2. claim payer differs from the patient's insurance -> `("REJECT", "payer mismatch")`
3. billed differs from the encounter charge by more than 1 cent -> `("REVIEW", "amount mismatch")`
4. encounter status is `Open` -> `("PEND", "encounter open")`
5. billed > 5000 and payer is not Medicare -> `("REVIEW", "high value")`
6. otherwise -> `("APPROVE", "ok")`
Run it on every claim.

Acceptance checks:

```python
from amerimed import CLAIMS, ENCOUNTERS, PATIENTS
enc = {e["encounter_id"]: e for e in ENCOUNTERS}
pat = {p["patient_id"]: p for p in PATIENTS}
def run(c):
    e = enc.get(c["encounter_id"])
    return adjudicate(c, e, pat[e["patient_id"]] if e else None)
assert [run(c)[0] for c in CLAIMS] == ["APPROVE", "REVIEW", "APPROVE", "APPROVE", "PEND", "APPROVE", "APPROVE", "APPROVE"]
assert run({**CLAIMS[0], "encounter_id": 9999}) == ("REJECT", "no encounter")
assert run({**CLAIMS[0], "payer": "Aetna"}) == ("REJECT", "payer mismatch")
assert run({**CLAIMS[0], "billed": 181.0}) == ("REVIEW", "amount mismatch")
```

```python
from amerimed import CLAIMS, ENCOUNTERS, PATIENTS

def adjudicate(claim, encounter, patient):
    if encounter is None:
        return "REJECT", "no encounter"
    elif claim["payer"] != patient["insurance"]:
        return "REJECT", "payer mismatch"
    elif encounter["charge"] is None or abs(claim["billed"] - encounter["charge"]) > 0.01:
        return "REVIEW", "amount mismatch"
    elif encounter["status"] == "Open":
        return "PEND", "encounter open"
    elif claim["billed"] > 5000 and claim["payer"] != "Medicare":
        return "REVIEW", "high value"
    else:
        return "APPROVE", "ok"

enc = {e["encounter_id"]: e for e in ENCOUNTERS}
pat = {p["patient_id"]: p for p in PATIENTS}

def run(c):
    e = enc.get(c["encounter_id"])
    return adjudicate(c, e, pat[e["patient_id"]] if e else None)

assert [run(c)[0] for c in CLAIMS] == ["APPROVE", "REVIEW", "APPROVE", "APPROVE", "PEND", "APPROVE", "APPROVE",
                                       "APPROVE"]
assert run({**CLAIMS[0], "encounter_id": 9999}) == ("REJECT", "no encounter")
assert run({**CLAIMS[0], "payer": "Aetna"}) == ("REJECT", "payer mismatch")
assert run({**CLAIMS[0], "billed": 181.0}) == ("REVIEW", "amount mismatch")
for c in CLAIMS:
    print(c["claim_id"], *run(c))
```

Output:

```text
C-5001 APPROVE ok
C-5002 REVIEW high value
C-5003 APPROVE ok
C-5004 APPROVE ok
C-5005 PEND encounter open
C-5006 APPROVE ok
C-5007 APPROVE ok
C-5008 APPROVE ok
```

### COND-E02 · Nested if

Write `bp_category(systolic, diastolic)` following the American Heart Association table, where the **higher** category
of the two numbers wins: Normal (<120 and <80), Elevated (120-129 and <80), Stage 1 (130-139 or 80-89),
Stage 2 (>=140 or >=90), Crisis (>180 and/or >120). Invalid readings (non-positive, or diastolic >= systolic) raise
`ValueError`. Then count categories across VITALS.

Acceptance checks:

```python
from amerimed import VITALS
assert bp_category(118, 76) == "Normal" and bp_category(125, 79) == "Elevated"
assert bp_category(125, 85) == "Stage 1" and bp_category(128, 82) == "Stage 1"
assert bp_category(141, 70) == "Stage 2" and bp_category(185, 100) == "Crisis" and bp_category(150, 121) == "Crisis"
for bad in ((0, 70), (80, 90)):
    try:
        bp_category(*bad); raise AssertionError
    except ValueError:
        pass
from collections import Counter
assert Counter(bp_category(v["systolic"], v["diastolic"]) for v in VITALS) == {"Stage 1": 3, "Stage 2": 3, "Normal": 2}
```

```python
from collections import Counter
from amerimed import VITALS

def bp_category(systolic, diastolic):
    if systolic <= 0 or diastolic <= 0 or diastolic >= systolic:
        raise ValueError(f"invalid reading {systolic}/{diastolic}")
    if systolic > 180 or diastolic > 120:
        return "Crisis"
    if systolic >= 140 or diastolic >= 90:
        return "Stage 2"
    if systolic >= 130 or diastolic >= 80:
        return "Stage 1"
    if systolic >= 120:
        return "Elevated"
    return "Normal"

assert bp_category(118, 76) == "Normal" and bp_category(125, 79) == "Elevated"
assert bp_category(125, 85) == "Stage 1" and bp_category(128, 82) == "Stage 1"
assert bp_category(141, 70) == "Stage 2" and bp_category(185, 100) == "Crisis" and bp_category(150, 121) == "Crisis"
for bad in ((0, 70), (80, 90)):
    try:
        bp_category(*bad)
        raise AssertionError
    except ValueError as e:
        print(e)
counts = Counter(bp_category(v["systolic"], v["diastolic"]) for v in VITALS)
assert counts == {"Stage 1": 3, "Stage 2": 3, "Normal": 2}
print(counts)
```

Output:

```text
invalid reading 0/70
invalid reading 80/90
Counter({'Stage 1': 3, 'Stage 2': 3, 'Normal': 2})
```

### COND-E03 · Short-hand if and logical operators

Write `priority(enc, claims_by_enc, today="2024-04-01")` that returns a work-queue score for an encounter using only
conditional expressions and `and`/`or` (no `if` statements): +50 if status is Open, +30 if its claim is Denied,
+20 if it has no claim at all, +10 if charge is missing, +1 for every full 7 days since the encounter date
(string dates, compare with `datetime.date.fromisoformat`). Return encounter ids ordered by score descending, then id.

Acceptance checks:

```python
from amerimed import ENCOUNTERS, CLAIMS
by_enc = {c["encounter_id"]: c for c in CLAIMS}
scores = {e["encounter_id"]: priority(e, by_enc) for e in ENCOUNTERS}
assert scores[1010] == 50 + 20 + 10 + 1 and scores[1008] == 50 + 20 + 3
assert scores[1003] == 30 + 11 and scores[1001] == 12
assert queue(ENCOUNTERS, by_enc)[:3] == [1010, 1008, 1005]
```

```python
from datetime import date
from amerimed import ENCOUNTERS, CLAIMS

def priority(enc, claims_by_enc, today="2024-04-01"):
    claim = claims_by_enc.get(enc["encounter_id"])
    age_weeks = (date.fromisoformat(today) - date.fromisoformat(enc["date"])).days // 7
    return ((50 if enc["status"] == "Open" else 0)
            + (30 if claim and claim["status"] == "Denied" else 0)
            + (20 if claim is None else 0)
            + (10 if enc["charge"] is None else 0)
            + age_weeks)

def queue(encounters, claims_by_enc):
    return [e["encounter_id"] for e in
            sorted(encounters, key=lambda e: (-priority(e, claims_by_enc), e["encounter_id"]))]

by_enc = {c["encounter_id"]: c for c in CLAIMS}
scores = {e["encounter_id"]: priority(e, by_enc) for e in ENCOUNTERS}
assert scores[1010] == 50 + 20 + 10 + 1 and scores[1008] == 50 + 20 + 3
assert scores[1003] == 30 + 11 and scores[1001] == 12
assert queue(ENCOUNTERS, by_enc)[:3] == [1010, 1008, 1005]
print(scores)
print(queue(ENCOUNTERS, by_enc))
```

Output:

```text
{1001: 12, 1002: 11, 1003: 41, 1004: 8, 1005: 57, 1006: 5, 1007: 4, 1008: 73, 1009: 32, 1010: 81}
[1010, 1008, 1005, 1003, 1009, 1001, 1002, 1004, 1006, 1007]
```

### COND-E04 · if-else (dispatch tables)

A long `if/elif` chain that maps an encounter type to a handler is hard to maintain. Write `route(encounter)` that
uses a dict of handler functions instead: Emergency -> `"ER triage desk"`, Inpatient -> `"Bed management"` (or
`"Bed management (discharge)"` when status is Closed), Outpatient -> `"Front desk"`. Unknown types fall back to
`"Manual review: <type>"` via `dict.get`. Prove it matches the `if/elif` version on every ENCOUNTERS row and on an
unknown type.

Acceptance checks:

```python
from amerimed import ENCOUNTERS
assert all(route(e) == route_if(e) for e in ENCOUNTERS + [{"type": "Telehealth", "status": "Open"}])
assert route(ENCOUNTERS[1]) == "Bed management (discharge)" and route(ENCOUNTERS[4]) == "Bed management"
assert route({"type": "Telehealth", "status": "Open"}) == "Manual review: Telehealth"
```

```python
from amerimed import ENCOUNTERS

def route_if(e):
    if e["type"] == "Emergency":
        return "ER triage desk"
    elif e["type"] == "Inpatient":
        return "Bed management (discharge)" if e["status"] == "Closed" else "Bed management"
    elif e["type"] == "Outpatient":
        return "Front desk"
    else:
        return f"Manual review: {e['type']}"

HANDLERS = {
    "Emergency": lambda e: "ER triage desk",
    "Inpatient": lambda e: "Bed management" + (" (discharge)" if e["status"] == "Closed" else ""),
    "Outpatient": lambda e: "Front desk",
}

def route(e):
    return HANDLERS.get(e["type"], lambda e: f"Manual review: {e['type']}")(e)

assert all(route(e) == route_if(e) for e in ENCOUNTERS + [{"type": "Telehealth", "status": "Open"}])
assert route(ENCOUNTERS[1]) == "Bed management (discharge)" and route(ENCOUNTERS[4]) == "Bed management"
assert route({"type": "Telehealth", "status": "Open"}) == "Manual review: Telehealth"
for e in ENCOUNTERS[:5]:
    print(e["encounter_id"], route(e))
```

Output:

```text
1001 Front desk
1002 Bed management (discharge)
1003 ER triage desk
1004 Front desk
1005 Bed management
```

### COND-E05 · Logical operators in conditions (match/case)

Python 3.10 added structural pattern matching. Write `describe(event)` with `match`/`case` for these event shapes and
return a sentence:
`{"kind": "admit", "patient": id, "ward": w}`, `{"kind": "transfer", "patient": id, "from": a, "to": b}` (if `a == b`
say "no move"), `{"kind": "vitals", "patient": id, "systolic": s}` with a guard for s >= 160 ("critical"),
`("discharge", id)` tuples, and anything else -> `"unknown event"`.

Acceptance checks:

```python
assert describe({"kind": "admit", "patient": 104, "ward": "Surgery"}) == "104 admitted to Surgery"
assert describe({"kind": "transfer", "patient": 104, "from": "ER", "to": "ICU"}) == "104 moved ER -> ICU"
assert describe({"kind": "transfer", "patient": 104, "from": "ER", "to": "ER"}) == "104 no move"
assert describe({"kind": "vitals", "patient": 106, "systolic": 165}) == "106 critical BP 165"
assert describe({"kind": "vitals", "patient": 101, "systolic": 128}) == "101 BP 128"
assert describe(("discharge", 102)) == "102 discharged"
assert describe(["discharge", 102, "extra"]) == "unknown event" and describe(None) == "unknown event"
```

```python
def describe(event):
    match event:
        case {"kind": "admit", "patient": pid, "ward": ward}:
            return f"{pid} admitted to {ward}"
        case {"kind": "transfer", "patient": pid, "from": a, "to": b} if a == b:
            return f"{pid} no move"
        case {"kind": "transfer", "patient": pid, "from": a, "to": b}:
            return f"{pid} moved {a} -> {b}"
        case {"kind": "vitals", "patient": pid, "systolic": int(s)} if s >= 160:
            return f"{pid} critical BP {s}"
        case {"kind": "vitals", "patient": pid, "systolic": s}:
            return f"{pid} BP {s}"
        case ("discharge", pid):
            return f"{pid} discharged"
        case _:
            return "unknown event"

assert describe({"kind": "admit", "patient": 104, "ward": "Surgery"}) == "104 admitted to Surgery"
assert describe({"kind": "transfer", "patient": 104, "from": "ER", "to": "ICU"}) == "104 moved ER -> ICU"
assert describe({"kind": "transfer", "patient": 104, "from": "ER", "to": "ER"}) == "104 no move"
assert describe({"kind": "vitals", "patient": 106, "systolic": 165}) == "106 critical BP 165"
assert describe({"kind": "vitals", "patient": 101, "systolic": 128}) == "101 BP 128"
assert describe(("discharge", 102)) == "102 discharged"
assert describe(["discharge", 102, "extra"]) == "unknown event" and describe(None) == "unknown event"
print(describe(("discharge", 102)))
```

Output:

```text
102 discharged
```
