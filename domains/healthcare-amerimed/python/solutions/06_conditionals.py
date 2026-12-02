import sys; sys.path.insert(0, __file__.rsplit("solutions", 1)[0])  # noqa: E702
from bank import Topic, B, I, A

T = Topic("COND", "06 · Conditional Decision Making", "python-core-language/conditional-decision-making",
          "Subtopics: if, if-else, if-elif-else, nested if, short-hand if (conditional expressions) and logical operators in conditions.")

# ---------------- Beginner ----------------
@T.q(B, "if statement", """
`temp_f = 101.3`. If the temperature is 100.4 or higher, print `Fever alert`.""")
def _():
    temp_f = 101.3
    if temp_f >= 100.4:
        print("Fever alert")

@T.q(B, "if-else", """
`age = 17`. Print `Adult ward` if age is 18 or more, otherwise `Pediatric ward`.""")
def _():
    age = 17
    if age >= 18:
        print("Adult ward")
    else:
        print("Pediatric ward")

@T.q(B, "if-else", """
`beds_free = 0`. Print `Admit patient` if there are free beds, otherwise `Divert ambulance`.""")
def _():
    beds_free = 0
    if beds_free > 0:
        print("Admit patient")
    else:
        print("Divert ambulance")

@T.q(B, "if-elif-else", """
Classify `systolic = 135`: below 120 `Normal`, 120-129 `Elevated`, 130-139 `Stage 1`, 140 or more `Stage 2`.""")
def _():
    systolic = 135
    if systolic < 120:
        print("Normal")
    elif systolic < 130:
        print("Elevated")
    elif systolic < 140:
        print("Stage 1")
    else:
        print("Stage 2")

@T.q(B, "if-elif-else", """
Print the claim message for `status = "Denied"`: Paid -> `Closed`, Pending -> `Waiting for payer`, Denied ->
`Send to appeals`, anything else -> `Unknown status`.""")
def _():
    status = "Denied"
    if status == "Paid":
        print("Closed")
    elif status == "Pending":
        print("Waiting for payer")
    elif status == "Denied":
        print("Send to appeals")
    else:
        print("Unknown status")

@T.q(B, "Nested if", """
`is_insured = True`, `has_referral = False`. If insured, then check the referral: with referral print `Specialist covered`,
without print `Referral needed`. If not insured print `Self-pay`.""")
def _():
    is_insured, has_referral = True, False
    if is_insured:
        if has_referral:
            print("Specialist covered")
        else:
            print("Referral needed")
    else:
        print("Self-pay")

@T.q(B, "Short-hand if", """
Use a conditional expression to set `label = "Senior" if age >= 65 else "Adult"` for `age = 70` and print it.""")
def _():
    age = 70
    label = "Senior" if age >= 65 else "Adult"
    print(label)

@T.q(B, "Short-hand if", """
Write a one-line `if` that prints `Missing email` when `PATIENTS[3]["email"]` is None.""")
def _():
    from amerimed import PATIENTS
    if PATIENTS[3]["email"] is None: print("Missing email")  # noqa: E701

@T.q(B, "Logical operators", """
`heart_rate = 104` and `temp_f = 101.3`. Print `Possible infection` if heart rate is above 100 AND temperature is 100.4 or more.""")
def _():
    heart_rate, temp_f = 104, 101.3
    if heart_rate > 100 and temp_f >= 100.4:
        print("Possible infection")

@T.q(B, "Logical operators", """
A visit is urgent when `type == "Emergency"` OR `charge > 5000`. Check encounter 1002 from `ENCOUNTERS`.""")
def _():
    from amerimed import ENCOUNTERS
    e = ENCOUNTERS[1]
    if e["type"] == "Emergency" or e["charge"] > 5000:
        print(e["encounter_id"], "urgent")
    else:
        print(e["encounter_id"], "routine")

@T.q(B, "Logical operators", """
Use `not`: if the patient is NOT on Medicare (check `PATIENTS[1]`), print `Check private insurance`.""")
def _():
    from amerimed import PATIENTS
    if not PATIENTS[1]["insurance"] == "Medicare":
        print("Check private insurance")

@T.q(B, "if-else", """
Check if a patient id entered as text `"105"` is a digit string; if yes convert and print it, otherwise print `Invalid id`.""")
def _():
    text = "105"
    if text.isdigit():
        print(int(text))
    else:
        print("Invalid id")

@T.q(B, "if statement", """
Use truthiness: `allergies = []`. If the list is empty print `No known allergies`, otherwise print the list.""")
def _():
    allergies = []
    if not allergies:
        print("No known allergies")
    else:
        print(allergies)

@T.q(B, "if-elif-else", """
Determine the shift for `hour = 15`: 7-14 `Day`, 15-22 `Evening`, otherwise `Night`.""")
def _():
    hour = 15
    if 7 <= hour <= 14:
        print("Day")
    elif 15 <= hour <= 22:
        print("Evening")
    else:
        print("Night")

@T.q(B, "if statement", """
For each patient in `PATIENTS`, print the name only if the state is `"TX"`.""")
def _():
    from amerimed import PATIENTS
    for p in PATIENTS:
        if p["state"] == "TX":
            print(p["name"])

# ---------------- Intermediate ----------------
@T.q(I, "if-elif-else", """
Write `bmi_category(weight_kg, height_m)` returning Underweight (<18.5), Normal (<25), Overweight (<30) or Obese.
Test with (50, 1.7), (68.5, 1.65), (82, 1.78), (110, 1.75).""")
def _():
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

@T.q(I, "Nested if", """
Compute the copay: Medicare 20% of charge, Medicaid $0, Aetna/Cigna: Emergency $250 flat, otherwise 10%; Self-Pay 100%.
Print the copay for every encounter (skip None charges) using the patient's insurance.""")
def _():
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

@T.q(I, "Logical operators", """
Flag vitals for review if: systolic >= 140 or diastolic >= 90, or (heart_rate is known and > 100), or temp >= 100.4.
Print each VITALS row's patient id and `REVIEW` or `ok`.""")
def _():
    from amerimed import VITALS
    for v in VITALS:
        review = (v["systolic"] >= 140 or v["diastolic"] >= 90
                  or (v["heart_rate"] is not None and v["heart_rate"] > 100) or v["temp_f"] >= 100.4)
        print(v["patient_id"], v["date"], "REVIEW" if review else "ok")

@T.q(I, "Short-hand if", """
Use nested conditional expressions to label each claim: `"write-off"` if Denied, `"open"` if Pending, else `"full"`
when paid >= 90% of billed or `"partial"`. Print `claim_id label`.""")
def _():
    from amerimed import CLAIMS
    for c in CLAIMS:
        label = ("write-off" if c["status"] == "Denied" else "open" if c["status"] == "Pending"
                 else "full" if c["paid"] >= 0.9 * c["billed"] else "partial")
        print(c["claim_id"], label)

@T.q(I, "if-elif-else", """
Compute each patient's age on 2024-06-01 from `dob` (account for whether the birthday has happened) and print the age
group: 0-17 Child, 18-64 Adult, 65+ Senior.""")
def _():
    from datetime import date
    from amerimed import PATIENTS
    today = date(2024, 6, 1)
    for p in PATIENTS:
        d = date.fromisoformat(p["dob"])
        age = today.year - d.year - ((today.month, today.day) < (d.month, d.day))
        group = "Child" if age < 18 else "Adult" if age < 65 else "Senior"
        print(p["name"], age, group)

@T.q(I, "Nested if", """
Validate a login attempt: user must exist in `{"nurse01": "Nurse!2024", "dr_reed": "Heart#123"}`; if the user exists,
check password; if wrong, say how many attempts remain out of 3 (`attempts_used = 2`). Test three cases.""")
def _():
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

@T.q(I, "if-elif-else", """
Triage the ER using ESI-like rules on a dict `{"breathing": bool, "pain": 0-10, "hr": int}`: not breathing -> 1;
pain >= 8 or hr > 120 -> 2; pain >= 5 -> 3; else 4. Test on four patients.""")
def _():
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

@T.q(I, "if statement", """
For each encounter, print a warning when the charge is missing, otherwise print the charge category: `<500 low`,
`<3000 medium`, else `high`. Use `continue` for missing charges.""")
def _():
    from amerimed import ENCOUNTERS
    for e in ENCOUNTERS:
        if e["charge"] is None:
            print(e["encounter_id"], "WARNING: no charge")
            continue
        cat = "low" if e["charge"] < 500 else "medium" if e["charge"] < 3000 else "high"
        print(e["encounter_id"], cat)

@T.q(I, "Logical operators", """
Use `any()` and `all()` in conditions: print whether any claim is Denied, whether all claims have billed > 0, and whether
all patients have a phone.""")
def _():
    from amerimed import CLAIMS, PATIENTS
    print(any(c["status"] == "Denied" for c in CLAIMS), all(c["billed"] > 0 for c in CLAIMS),
          all(p["phone"] for p in PATIENTS))

@T.q(I, "Nested if", """
Drug interaction check: warn if a patient takes Warfarin AND (Ibuprofen or Aspirin); warn if a patient takes two drugs from
the same class `{"Lisinopril": "ACE", "Enalapril": "ACE"}`. Apply to `PRESCRIPTIONS` grouped by patient.""")
def _():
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

@T.q(I, "if-else", """
Write `safe_divide(paid, billed)` that returns the collection rate or `None` when billed is 0, and print the rate for a
claim with billed 0 and for `CLAIMS[0]`.""")
def _():
    from amerimed import CLAIMS

    def safe_divide(paid, billed):
        if billed == 0:
            return None
        else:
            return paid / billed

    print(safe_divide(10, 0), safe_divide(CLAIMS[0]["paid"], CLAIMS[0]["billed"]))

@T.q(I, "Short-hand if", """
Build a list of `"Y"`/`"N"` flags for whether each patient is on a public plan (Medicare/Medicaid) using a conditional
expression inside a list comprehension.""")
def _():
    from amerimed import PATIENTS
    print([("Y" if p["insurance"] in ("Medicare", "Medicaid") else "N") for p in PATIENTS])

@T.q(I, "if-elif-else", """
Convert a pain score input (0-10) into a word: 0 `none`, 1-3 `mild`, 4-6 `moderate`, 7-10 `severe`. Reject values outside 0-10
or non-integers with a message. Test `[0, 2, 5, 9, 11, -1, 4.5]`.""")
def _():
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

@T.q(I, "Logical operators", """
De Morgan's laws: rewrite `not (is_insured and has_referral)` as `not is_insured or not has_referral` and prove both
give the same result for all four True/False combinations.""")
def _():
    from itertools import product
    for ins, ref in product([True, False], repeat=2):
        print(ins, ref, not (ins and ref), (not ins) or (not ref))

@T.q(I, "if statement", """
Find patients whose email domain is not `example.com` OR who have no email, and print why for each one.""")
def _():
    from amerimed import PATIENTS
    for p in PATIENTS:
        if p["email"] is None:
            print(p["name"], "no email")
        elif not p["email"].endswith("@example.com"):
            print(p["name"], "external domain")
    print("check done")

# ---------------- Advanced ----------------
@T.q(A, "match statement", """
Use structural pattern matching (`match`/`case`) to route claims: Denied with billed > 1000 -> `"senior appeals"`;
Denied -> `"appeals"`; Pending from Medicaid -> `"state follow-up"`; Paid with paid < billed * 0.8 -> `"underpayment review"`;
otherwise `"close"`. Use guards.""")
def _():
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

@T.q(A, "if-elif-else", """
Replace a long if-elif chain with a lookup table: map encounter type to a handler function (`Outpatient`, `Inpatient`,
`Emergency`) that returns the follow-up days (7, 14, 3), with a default handler for unknown types. Apply to ENCOUNTERS
and a fake type `"Telehealth"`.""")
def _():
    from amerimed import ENCOUNTERS
    handlers = {"Outpatient": lambda e: 7, "Inpatient": lambda e: 14, "Emergency": lambda e: 3}

    def follow_up(e):
        return handlers.get(e["type"], lambda e: 30)(e)

    for e in ENCOUNTERS[:4] + [{"encounter_id": 9999, "type": "Telehealth"}]:
        print(e["encounter_id"], e["type"], follow_up(e))

@T.q(A, "Nested if", """
Flatten deeply nested ifs with guard clauses: write `can_schedule(patient, provider, slot)` that returns
`(False, reason)` early for: no insurance or Self-Pay without deposit, provider specialty Orthopedics without referral,
slot outside 8-17, otherwise `(True, "ok")`. Test 4 cases.""")
def _():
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

@T.q(A, "match statement", """
Parse simple commands for a ward assistant with `match` on `command.split()`:
`"admit 101 ICU"`, `"discharge 101"`, `"transfer 101 ICU ER"`, `"list"`, and anything else -> help text. Maintain a
dict of patient -> ward and print the state after each command.""")
def _():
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

@T.q(A, "Logical operators", """
Implement a clinical "early warning score" (simplified NEWS): points for systolic (<=90:3, 91-100:2, 101-110:1,
111-219:0, >=220:3), heart rate (<=40:3, 41-50:1, 51-90:0, 91-110:1, 111-130:2, >130:3, None:0) and temp
(<=95:3, 95.1-96.8:1, 96.9-100.4:0, 100.5-102.2:1, >102.2:2). Total for each VITALS row and label >=5 as `urgent`.""")
def _():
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

@T.q(A, "if-elif-else", """
Write a prior-authorization decision function using a table of rules evaluated in order, each rule a `(condition, result)`
pair of lambdas/strings. First match wins. Rules: Inpatient & charge > 5000 -> `"PA required"`; Self-Pay -> `"No PA"`;
Emergency -> `"Retro review"`; default `"Auto approve"`. Apply to every encounter joined with patient insurance.""")
def _():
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

@T.q(A, "Short-hand if", """
Explain the evaluation order of chained conditional expressions and short-circuiting: write a function `trace(name, value)`
that prints when it is called, then evaluate `trace("a", 0) or trace("b", 5) and trace("c", 0)` and
`trace("x", 1) if trace("cond", False) else trace("y", 2)`. Print which functions ran.""")
def _():
    def trace(name, value):
        print("  called", name)
        return value

    print("result:", trace("a", 0) or trace("b", 5) and trace("c", 0))
    print("result:", trace("x", 1) if trace("cond", False) else trace("y", 2))

@T.q(A, "Nested if", """
Determine claim eligibility for timely filing: claim must be filed within 90 days of the encounter date for commercial
payers, 365 for Medicare, 180 for Medicaid. Given filing dates `{"C-5001": "2024-02-01", "C-5003": "2024-05-20",
"C-5005": "2024-09-01", "C-5007": "2025-03-15"}`, print on-time/late with days elapsed.""")
def _():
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

@T.q(A, "if statement", """
Compare `if x:` with `if x is not None:` on a list of heart rates `[72, 0, None, 104]` and explain which readings each
version would wrongly skip. Write the correct average that keeps 0 but skips None.""")
def _():
    rates = [72, 0, None, 104]
    print("if x:", [r for r in rates if r])
    print("is not None:", [r for r in rates if r is not None])
    valid = [r for r in rates if r is not None]
    print("avg:", sum(valid) / len(valid))  # `if r:` would also drop the (bogus but real) 0 reading

@T.q(A, "match statement", """
Use `match` with class patterns: define dataclasses `Lab(name, value)`, `Vital(kind, value)` and `Note(text)`. Write
`summarize(event)` that matches `Lab(name="Glucose", value=v) if v > 180`, any `Lab`, `Vital(kind="temp")`, `Note` with
text containing "fall", and a default. Run it on 6 events.""")
def _():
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

@T.q(A, "Logical operators", """
Write `matches(row, **criteria)` where each criterion value can be a literal (equality), a tuple (membership), or a
callable (predicate). All criteria must pass. Use it to find Closed Emergency/Inpatient encounters with charge > 1000.""")
def _():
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

@T.q(A, "if-elif-else", """
Write a function that determines the "next action" for each patient by combining data from several tables:
open encounter -> "finish visit"; denied claim -> "appeal"; on Warfarin -> "INR check"; no encounters -> "outreach";
else "none". A patient can have several actions; print all in priority order.""")
def _():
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

@T.q(A, "Short-hand if", """
Write `fmt_value(v)` as a single expression returning `"n/a"` for None, `"0"` for zero, a 2-decimal string for floats,
`"yes"/"no"` for bools and `str(v)` otherwise. (Watch the bool/int order.) Test on `[None, 0, 3.14159, True, False, 7, "x"]`.""")
def _():
    def fmt_value(v):
        return ("n/a" if v is None else ("yes" if v else "no") if isinstance(v, bool)
                else "0" if v == 0 else f"{v:.2f}" if isinstance(v, float) else str(v))

    print([fmt_value(v) for v in [None, 0, 3.14159, True, False, 7, "x"]])

@T.q(A, "if-else", """
Use `try/except/else` together with an if-check to load a dosage from a config dict: if the key is missing use a default,
if the value is not a positive number raise ValueError, else return it. Test `{"Metformin": 500, "Warfarin": -5,
"Ibuprofen": "high"}` for each drug plus `"Aspirin"`.""")
def _():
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

@T.q(A, "Nested if", """
Determine admission bed type with nested decisions: Emergency + systolic >= 160 -> ICU; Emergency otherwise -> ER Obs;
Inpatient + age >= 65 -> Geriatric; Inpatient otherwise -> Med-Surg; Outpatient -> none. Join ENCOUNTERS with VITALS
(same patient and date) and PATIENTS (age at encounter date).""")
def _():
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
