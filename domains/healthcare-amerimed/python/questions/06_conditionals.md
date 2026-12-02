# 06 · Conditional Decision Making

[All topics](README.md) · [Practice data](DATA_GUIDE.md) · Study material: [python-core-language/conditional-decision-making](https://github.com/tinitiateprime/python/tree/main/python-core-language/conditional-decision-making)

Subtopics: if, if-else, if-elif-else, nested if, short-hand if (conditional expressions) and logical operators in conditions.

Put `amerimed.py` in the same folder as your answer file and start with `from amerimed import *` whenever a question uses PATIENTS, ENCOUNTERS, CLAIMS or the other practice data.

## Beginner

### COND-B01 · if statement

`temp_f = 101.3`. If the temperature is 100.4 or higher, print `Fever alert`.

### COND-B02 · if-else

`age = 17`. Print `Adult ward` if age is 18 or more, otherwise `Pediatric ward`.

### COND-B03 · if-else

`beds_free = 0`. Print `Admit patient` if there are free beds, otherwise `Divert ambulance`.

### COND-B04 · if-elif-else

Classify `systolic = 135`: below 120 `Normal`, 120-129 `Elevated`, 130-139 `Stage 1`, 140 or more `Stage 2`.

### COND-B05 · if-elif-else

Print the claim message for `status = "Denied"`: Paid -> `Closed`, Pending -> `Waiting for payer`, Denied ->
`Send to appeals`, anything else -> `Unknown status`.

### COND-B06 · Nested if

`is_insured = True`, `has_referral = False`. If insured, then check the referral: with referral print `Specialist covered`,
without print `Referral needed`. If not insured print `Self-pay`.

### COND-B07 · Short-hand if

Use a conditional expression to set `label = "Senior" if age >= 65 else "Adult"` for `age = 70` and print it.

### COND-B08 · Short-hand if

Write a one-line `if` that prints `Missing email` when `PATIENTS[3]["email"]` is None.

### COND-B09 · Logical operators

`heart_rate = 104` and `temp_f = 101.3`. Print `Possible infection` if heart rate is above 100 AND temperature is 100.4 or more.

### COND-B10 · Logical operators

A visit is urgent when `type == "Emergency"` OR `charge > 5000`. Check encounter 1002 from `ENCOUNTERS`.

### COND-B11 · Logical operators

Use `not`: if the patient is NOT on Medicare (check `PATIENTS[1]`), print `Check private insurance`.

### COND-B12 · if-else

Check if a patient id entered as text `"105"` is a digit string; if yes convert and print it, otherwise print `Invalid id`.

### COND-B13 · if statement

Use truthiness: `allergies = []`. If the list is empty print `No known allergies`, otherwise print the list.

### COND-B14 · if-elif-else

Determine the shift for `hour = 15`: 7-14 `Day`, 15-22 `Evening`, otherwise `Night`.

### COND-B15 · if statement

For each patient in `PATIENTS`, print the name only if the state is `"TX"`.

## Intermediate

### COND-I01 · if-elif-else

Write `bmi_category(weight_kg, height_m)` returning Underweight (<18.5), Normal (<25), Overweight (<30) or Obese.
Test with (50, 1.7), (68.5, 1.65), (82, 1.78), (110, 1.75).

### COND-I02 · Nested if

Compute the copay: Medicare 20% of charge, Medicaid $0, Aetna/Cigna: Emergency $250 flat, otherwise 10%; Self-Pay 100%.
Print the copay for every encounter (skip None charges) using the patient's insurance.

### COND-I03 · Logical operators

Flag vitals for review if: systolic >= 140 or diastolic >= 90, or (heart_rate is known and > 100), or temp >= 100.4.
Print each VITALS row's patient id and `REVIEW` or `ok`.

### COND-I04 · Short-hand if

Use nested conditional expressions to label each claim: `"write-off"` if Denied, `"open"` if Pending, else `"full"`
when paid >= 90% of billed or `"partial"`. Print `claim_id label`.

### COND-I05 · if-elif-else

Compute each patient's age on 2024-06-01 from `dob` (account for whether the birthday has happened) and print the age
group: 0-17 Child, 18-64 Adult, 65+ Senior.

### COND-I06 · Nested if

Validate a login attempt: user must exist in `{"nurse01": "Nurse!2024", "dr_reed": "Heart#123"}`; if the user exists,
check password; if wrong, say how many attempts remain out of 3 (`attempts_used = 2`). Test three cases.

### COND-I07 · if-elif-else

Triage the ER using ESI-like rules on a dict `{"breathing": bool, "pain": 0-10, "hr": int}`: not breathing -> 1;
pain >= 8 or hr > 120 -> 2; pain >= 5 -> 3; else 4. Test on four patients.

### COND-I08 · if statement

For each encounter, print a warning when the charge is missing, otherwise print the charge category: `<500 low`,
`<3000 medium`, else `high`. Use `continue` for missing charges.

### COND-I09 · Logical operators

Use `any()` and `all()` in conditions: print whether any claim is Denied, whether all claims have billed > 0, and whether
all patients have a phone.

### COND-I10 · Nested if

Drug interaction check: warn if a patient takes Warfarin AND (Ibuprofen or Aspirin); warn if a patient takes two drugs from
the same class `{"Lisinopril": "ACE", "Enalapril": "ACE"}`. Apply to `PRESCRIPTIONS` grouped by patient.

### COND-I11 · if-else

Write `safe_divide(paid, billed)` that returns the collection rate or `None` when billed is 0, and print the rate for a
claim with billed 0 and for `CLAIMS[0]`.

### COND-I12 · Short-hand if

Build a list of `"Y"`/`"N"` flags for whether each patient is on a public plan (Medicare/Medicaid) using a conditional
expression inside a list comprehension.

### COND-I13 · if-elif-else

Convert a pain score input (0-10) into a word: 0 `none`, 1-3 `mild`, 4-6 `moderate`, 7-10 `severe`. Reject values outside 0-10
or non-integers with a message. Test `[0, 2, 5, 9, 11, -1, 4.5]`.

### COND-I14 · Logical operators

De Morgan's laws: rewrite `not (is_insured and has_referral)` as `not is_insured or not has_referral` and prove both
give the same result for all four True/False combinations.

### COND-I15 · if statement

Find patients whose email domain is not `example.com` OR who have no email, and print why for each one.

## Advanced

### COND-A01 · match statement

Use structural pattern matching (`match`/`case`) to route claims: Denied with billed > 1000 -> `"senior appeals"`;
Denied -> `"appeals"`; Pending from Medicaid -> `"state follow-up"`; Paid with paid < billed * 0.8 -> `"underpayment review"`;
otherwise `"close"`. Use guards.

### COND-A02 · if-elif-else

Replace a long if-elif chain with a lookup table: map encounter type to a handler function (`Outpatient`, `Inpatient`,
`Emergency`) that returns the follow-up days (7, 14, 3), with a default handler for unknown types. Apply to ENCOUNTERS
and a fake type `"Telehealth"`.

### COND-A03 · Nested if

Flatten deeply nested ifs with guard clauses: write `can_schedule(patient, provider, slot)` that returns
`(False, reason)` early for: no insurance or Self-Pay without deposit, provider specialty Orthopedics without referral,
slot outside 8-17, otherwise `(True, "ok")`. Test 4 cases.

### COND-A04 · match statement

Parse simple commands for a ward assistant with `match` on `command.split()`:
`"admit 101 ICU"`, `"discharge 101"`, `"transfer 101 ICU ER"`, `"list"`, and anything else -> help text. Maintain a
dict of patient -> ward and print the state after each command.

### COND-A05 · Logical operators

Implement a clinical "early warning score" (simplified NEWS): points for systolic (<=90:3, 91-100:2, 101-110:1,
111-219:0, >=220:3), heart rate (<=40:3, 41-50:1, 51-90:0, 91-110:1, 111-130:2, >130:3, None:0) and temp
(<=95:3, 95.1-96.8:1, 96.9-100.4:0, 100.5-102.2:1, >102.2:2). Total for each VITALS row and label >=5 as `urgent`.

### COND-A06 · if-elif-else

Write a prior-authorization decision function using a table of rules evaluated in order, each rule a `(condition, result)`
pair of lambdas/strings. First match wins. Rules: Inpatient & charge > 5000 -> `"PA required"`; Self-Pay -> `"No PA"`;
Emergency -> `"Retro review"`; default `"Auto approve"`. Apply to every encounter joined with patient insurance.

### COND-A07 · Short-hand if

Explain the evaluation order of chained conditional expressions and short-circuiting: write a function `trace(name, value)`
that prints when it is called, then evaluate `trace("a", 0) or trace("b", 5) and trace("c", 0)` and
`trace("x", 1) if trace("cond", False) else trace("y", 2)`. Print which functions ran.

### COND-A08 · Nested if

Determine claim eligibility for timely filing: claim must be filed within 90 days of the encounter date for commercial
payers, 365 for Medicare, 180 for Medicaid. Given filing dates `{"C-5001": "2024-02-01", "C-5003": "2024-05-20",
"C-5005": "2024-09-01", "C-5007": "2025-03-15"}`, print on-time/late with days elapsed.

### COND-A09 · if statement

Compare `if x:` with `if x is not None:` on a list of heart rates `[72, 0, None, 104]` and explain which readings each
version would wrongly skip. Write the correct average that keeps 0 but skips None.

### COND-A10 · match statement

Use `match` with class patterns: define dataclasses `Lab(name, value)`, `Vital(kind, value)` and `Note(text)`. Write
`summarize(event)` that matches `Lab(name="Glucose", value=v) if v > 180`, any `Lab`, `Vital(kind="temp")`, `Note` with
text containing "fall", and a default. Run it on 6 events.

### COND-A11 · Logical operators

Write `matches(row, **criteria)` where each criterion value can be a literal (equality), a tuple (membership), or a
callable (predicate). All criteria must pass. Use it to find Closed Emergency/Inpatient encounters with charge > 1000.

### COND-A12 · if-elif-else

Write a function that determines the "next action" for each patient by combining data from several tables:
open encounter -> "finish visit"; denied claim -> "appeal"; on Warfarin -> "INR check"; no encounters -> "outreach";
else "none". A patient can have several actions; print all in priority order.

### COND-A13 · Short-hand if

Write `fmt_value(v)` as a single expression returning `"n/a"` for None, `"0"` for zero, a 2-decimal string for floats,
`"yes"/"no"` for bools and `str(v)` otherwise. (Watch the bool/int order.) Test on `[None, 0, 3.14159, True, False, 7, "x"]`.

### COND-A14 · if-else

Use `try/except/else` together with an if-check to load a dosage from a config dict: if the key is missing use a default,
if the value is not a positive number raise ValueError, else return it. Test `{"Metformin": 500, "Warfarin": -5,
"Ibuprofen": "high"}` for each drug plus `"Aspirin"`.

### COND-A15 · Nested if

Determine admission bed type with nested decisions: Emergency + systolic >= 160 -> ICU; Emergency otherwise -> ER Obs;
Inpatient + age >= 65 -> Geriatric; Inpatient otherwise -> Med-Surg; Outpatient -> none. Join ENCOUNTERS with VITALS
(same patient and date) and PATIENTS (age at encounter date).
