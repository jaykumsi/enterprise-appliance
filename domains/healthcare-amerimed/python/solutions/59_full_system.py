import sys; sys.path.insert(0, __file__.rsplit("solutions", 1)[0])  # noqa: E702
from bank import Topic, B, I, A, E  # noqa: F401

T = Topic("FULL", "59 · Full Source System (all 17 tables)", "",
          "These questions use the whole AmeriMed source system instead of the small teaching dataset: clinics and "
          "where doctors work, patient demographics and addresses, insurance payers and coverage periods, "
          "appointments, coded diagnoses, vital signs, insurance claims and the encounter status history, 2,831 rows "
          "in all. This is the data a healthcare data engineer works with: you join tables through dict indexes, "
          "parse dates, match coverage periods to encounter dates, check business rules and build report-ready "
          "outputs. Use only the standard library.\n\n"
          "Rules the data follows (the questions rely on them):\n\n"
          "- Every encounter has exactly one `Completed` appointment (that is where it happened); NoShow and "
          "Cancelled appointments have no encounter.\n"
          "- The coverage that applies to an encounter is the one **active on the encounter date** "
          "(`start_date <= date` and `end_date` is None or `>= date`). Some patients switched plan on 2024-07-01; "
          "patients with no active coverage are self-pay.\n"
          "- Claims exist only for Closed encounters of insured patients. Paid: `allowed = paid + "
          "patient_responsibility`. Denied: the patient owes the full charge. Submitted: not adjudicated yet.\n"
          "- Status history runs Pending -> Open -> Closed; the latest row matches the encounter's status.\n"
          "- Telehealth encounters (type C) have no vital signs.", data="amerimed_full")


# ------------------------------------------------------------------ Beginner

@T.q(B, "Exploring the tables", """
Import the module and print every table name with its row count, largest table first. Use
`vars(amerimed_full)` and keep only the names that are upper-case and hold a list.""")
def _():
    import amerimed_full
    tables = {name: rows for name, rows in vars(amerimed_full).items() if name.isupper() and isinstance(rows, list)}
    for name, rows in sorted(tables.items(), key=lambda kv: -len(kv[1])):
        print(f"{name:26} {len(rows):>4}")
    print("total", sum(len(r) for r in tables.values()))


@T.q(B, "Lookups by key", """
Build a dict `clinic_by_id` from CLINICS (clinic_id -> row) and use it to print the name, city and state of
clinics 1, 12 and 25.""")
def _():
    from amerimed_full import CLINICS
    clinic_by_id = {c["clinic_id"]: c for c in CLINICS}
    for cid in (1, 12, 25):
        c = clinic_by_id[cid]
        print(cid, c["clinic_name"], "-", c["city"], c["state"])


@T.q(B, "Reference data", """
Count the clinics per region with `collections.Counter` and print them largest first.""")
def _():
    from collections import Counter
    from amerimed_full import CLINICS
    for region, n in Counter(c["region"] for c in CLINICS).most_common():
        print(region, n)


@T.q(B, "Reference data", """
Group INSURANCE_PAYERS by `payer_type` into a dict of sorted name lists, e.g.
`{"Commercial": [...], "Government": [...]}`, and print it.""")
def _():
    from amerimed_full import INSURANCE_PAYERS
    by_type = {}
    for p in INSURANCE_PAYERS:
        by_type.setdefault(p["payer_type"], []).append(p["payer_name"])
    print({t: sorted(names) for t, names in sorted(by_type.items())})


@T.q(B, "One-to-one details", """
PATIENT_DEMOGRAPHICS has one row per patient (same `patient_id`). Join it to PATIENTS through a dict and print
how many patients were born before 1960, then the names and birth dates of the first five (oldest first).""")
def _():
    from amerimed_full import PATIENTS, PATIENT_DEMOGRAPHICS
    name = {p["patient_id"]: p["patient_name"] for p in PATIENTS}
    old = sorted((d for d in PATIENT_DEMOGRAPHICS if d["date_of_birth"] < "1960-01-01"),
                 key=lambda d: d["date_of_birth"])
    print(len(old), "patients born before 1960")
    for d in old[:5]:
        print(d["date_of_birth"], name[d["patient_id"]])


@T.q(B, "Addresses", """
Every patient has exactly one address with `is_primary` True. Build `home = {patient_id: "City, ST"}` from the
primary addresses and print it for patients 1, 2 and 3. Also print how many patients have a Mailing address.""")
def _():
    from amerimed_full import PATIENT_ADDRESSES
    home = {a["patient_id"]: f"{a['city']}, {a['state']}" for a in PATIENT_ADDRESSES if a["is_primary"]}
    for pid in (1, 2, 3):
        print(pid, home[pid])
    print("with a mailing address:", sum(a["address_type"] == "Mailing" for a in PATIENT_ADDRESSES))


@T.q(B, "Appointments", """
Count APPOINTMENTS by `appointment_status` and print each status with its count and percentage (1 decimal).""")
def _():
    from collections import Counter
    from amerimed_full import APPOINTMENTS
    counts = Counter(a["appointment_status"] for a in APPOINTMENTS)
    for status, n in counts.most_common():
        print(f"{status:10} {n:>4} {100 * n / len(APPOINTMENTS):5.1f}%")


@T.q(B, "Claims", """
For each `claim_status` in CLAIMS print the number of claims and the total billed amount (2 decimals).""")
def _():
    from amerimed_full import CLAIMS
    totals = {}
    for c in CLAIMS:
        n, billed = totals.get(c["claim_status"], (0, 0.0))
        totals[c["claim_status"]] = (n + 1, billed + c["billed_amount"])
    for status, (n, billed) in sorted(totals.items()):
        print(f"{status:10} {n:>4} {billed:10.2f}")


@T.q(B, "Vital signs", """
Print the minimum and maximum of `systolic_bp`, `diastolic_bp`, `heart_rate` and `temperature_c` in VITALS.""")
def _():
    from amerimed_full import VITALS
    for col in ("systolic_bp", "diastolic_bp", "heart_rate", "temperature_c"):
        values = [v[col] for v in VITALS]
        print(f"{col:14} min {min(values):>6} max {max(values):>6}")


@T.q(B, "Coverage periods", """
A coverage is current when its `end_date` is None. Count the current coverages per payer **name** (join
PATIENT_COVERAGES to INSURANCE_PAYERS through `payer_id`), largest first.""")
def _():
    from collections import Counter
    from amerimed_full import INSURANCE_PAYERS, PATIENT_COVERAGES
    payer = {p["payer_id"]: p["payer_name"] for p in INSURANCE_PAYERS}
    current = Counter(payer[c["payer_id"]] for c in PATIENT_COVERAGES if c["end_date"] is None)
    for name, n in current.most_common():
        print(f"{name:30} {n}")


@T.q(B, "Doctors and clinics", """
Using DOCTOR_CLINIC_ASSIGNMENTS (`is_primary` True), build `{doctor_name: primary clinic name}` and print the
first five doctors by `doctor_id`.""")
def _():
    from amerimed_full import CLINICS, DOCTOR_CLINIC_ASSIGNMENTS, DOCTORS
    clinic = {c["clinic_id"]: c["clinic_name"] for c in CLINICS}
    primary = {a["doctor_id"]: clinic[a["clinic_id"]] for a in DOCTOR_CLINIC_ASSIGNMENTS if a["is_primary"]}
    result = {d["doctor_name"]: primary[d["doctor_id"]] for d in sorted(DOCTORS, key=lambda d: d["doctor_id"])}
    for doctor, name in list(result.items())[:5]:
        print(f"{doctor:22} {name}")


@T.q(B, "Diagnoses", """
Find the three most common **primary** diagnoses (`diagnosis_rank` 1 in ENCOUNTER_DIAGNOSES). Print the code,
the description (from DIAGNOSES) and the count.""")
def _():
    from collections import Counter
    from amerimed_full import DIAGNOSES, ENCOUNTER_DIAGNOSES
    dx = {d["diagnosis_id"]: d for d in DIAGNOSES}
    top = Counter(ed["diagnosis_id"] for ed in ENCOUNTER_DIAGNOSES if ed["diagnosis_rank"] == 1).most_common(3)
    for did, n in top:
        print(dx[did]["diagnosis_code"], dx[did]["description"], n)


@T.q(B, "Dates and times", """
`scheduled_at` in APPOINTMENTS is an ISO timestamp string. Parse it with `datetime.fromisoformat` and count the
appointments per weekday name (Monday first).""")
def _():
    from collections import Counter
    from datetime import datetime
    from amerimed_full import APPOINTMENTS
    days = Counter(datetime.fromisoformat(a["scheduled_at"]).strftime("%A") for a in APPOINTMENTS)
    for day in ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"):
        print(f"{day:9} {days.get(day, 0)}")


@T.q(B, "Code lookups", """
`encounter_type` is a code: A = office visit, B = follow-up, C = telehealth. Map the codes to labels with a dict and
print the number of encounters and the average charge (2 decimals) per label.""")
def _():
    from amerimed_full import ENCOUNTERS
    label = {"A": "Office visit", "B": "Follow-up", "C": "Telehealth"}
    for code, name in label.items():
        charges = [e["charge"] for e in ENCOUNTERS if e["encounter_type"] == code]
        print(f"{name:12} {len(charges):>4} {sum(charges) / len(charges):8.2f}")


@T.q(B, "Status history", """
Count the rows of ENCOUNTER_STATUS_HISTORY per `(from_status, to_status)` pair. How many encounters reached each
status?""")
def _():
    from collections import Counter
    from amerimed_full import ENCOUNTER_STATUS_HISTORY
    pairs = Counter((h["from_status"], h["to_status"]) for h in ENCOUNTER_STATUS_HISTORY)
    for (src, dst), n in pairs.items():
        print(f"{str(src):8} -> {dst:8} {n}")


# ------------------------------------------------------------------ Intermediate

@T.q(I, "Coverage periods", """
Which patients have **no coverage row at all** (self-pay)? Use set arithmetic on the patient ids and print the
count and the sorted names.""")
def _():
    from amerimed_full import PATIENT_COVERAGES, PATIENTS
    covered = {c["patient_id"] for c in PATIENT_COVERAGES}
    self_pay = sorted(p["patient_name"] for p in PATIENTS if p["patient_id"] not in covered)
    print(len(self_pay), self_pay)


@T.q(I, "Dates and times", """
Write `age_on(dob, day)` that returns the age in whole years (subtract one if the birthday has not happened yet that
year). Count the patients per age band on 2024-12-31: `<18`, `18-39`, `40-64`, `65+`.""",
      note="Subtracting the years alone is wrong for anyone whose birthday is later in the year; compare "
           "(month, day) tuples.")
def _():
    from collections import Counter
    from datetime import date
    from amerimed_full import PATIENT_DEMOGRAPHICS

    def age_on(dob, day):
        born = date.fromisoformat(dob)
        return day.year - born.year - ((day.month, day.day) < (born.month, born.day))

    def band(age):
        return "<18" if age < 18 else "18-39" if age < 40 else "40-64" if age < 65 else "65+"

    day = date(2024, 12, 31)
    bands = Counter(band(age_on(d["date_of_birth"], day)) for d in PATIENT_DEMOGRAPHICS)
    for b in ("<18", "18-39", "40-64", "65+"):
        print(b, bands.get(b, 0))
    assert age_on("2000-12-31", day) == 24 and age_on("2001-01-01", day) == 23


@T.q(I, "Appointments", """
No-show rate per clinic = NoShow / (Completed + NoShow); cancelled appointments do not count. Print the five
clinics with the highest rate (1 decimal), with the number of NoShows.""")
def _():
    from collections import defaultdict
    from amerimed_full import APPOINTMENTS, CLINICS
    name = {c["clinic_id"]: c["clinic_name"] for c in CLINICS}
    stats = defaultdict(lambda: [0, 0])          # clinic_id -> [no_shows, attended_or_missed]
    for a in APPOINTMENTS:
        if a["appointment_status"] == "Cancelled":
            continue
        stats[a["clinic_id"]][1] += 1
        stats[a["clinic_id"]][0] += a["appointment_status"] == "NoShow"
    rates = sorted(((100 * ns / total, ns, name[cid]) for cid, (ns, total) in stats.items()), reverse=True)
    for rate, ns, clinic in rates[:5]:
        print(f"{clinic:40} {ns:>2} {rate:5.1f}%")


@T.q(I, "Doctors and clinics", """
Using `collections.defaultdict(list)`, list the doctors who work at **more than one** clinic, with their clinic
codes (primary clinic first). Print how many there are and the first five.""")
def _():
    from collections import defaultdict
    from amerimed_full import CLINICS, DOCTOR_CLINIC_ASSIGNMENTS, DOCTORS
    code = {c["clinic_id"]: c["clinic_code"] for c in CLINICS}
    doctor = {d["doctor_id"]: d["doctor_name"] for d in DOCTORS}
    clinics = defaultdict(list)
    for a in sorted(DOCTOR_CLINIC_ASSIGNMENTS, key=lambda a: not a["is_primary"]):
        clinics[a["doctor_id"]].append(code[a["clinic_id"]])
    multi = {doctor[d]: c for d, c in sorted(clinics.items()) if len(c) > 1}
    print(len(multi), "doctors cover two clinics")
    for name, codes in list(multi.items())[:5]:
        print(name, codes)


@T.q(I, "Claims", """
A claim reaches its payer through its coverage (CLAIMS.coverage_id -> PATIENT_COVERAGES.payer_id ->
INSURANCE_PAYERS). For each payer print claims, billed, paid and the collection rate paid / billed in percent
(1 decimal), best rate first. Careful: Submitted claims have no `paid_amount` yet (None).""")
def _():
    from collections import defaultdict
    from amerimed_full import CLAIMS, INSURANCE_PAYERS, PATIENT_COVERAGES
    payer_of_cov = {c["coverage_id"]: c["payer_id"] for c in PATIENT_COVERAGES}
    payer = {p["payer_id"]: p["payer_name"] for p in INSURANCE_PAYERS}
    agg = defaultdict(lambda: [0, 0.0, 0.0])
    for c in CLAIMS:
        row = agg[payer[payer_of_cov[c["coverage_id"]]]]
        row[0] += 1
        row[1] += c["billed_amount"]
        row[2] += c["paid_amount"] or 0.0      # Submitted claims: None
    for name, (n, billed, paid) in sorted(agg.items(), key=lambda kv: -kv[1][2] / kv[1][1]):
        print(f"{name:30} {n:>3} {billed:9.2f} {paid:9.2f} {100 * paid / billed:5.1f}%")


@T.q(I, "Claims", """
Denial rate by payer **type**: among adjudicated claims (Paid or Denied, not Submitted), the share that was
Denied. Print the type, adjudicated claims, denials and the rate (1 decimal).""")
def _():
    from collections import Counter
    from amerimed_full import CLAIMS, INSURANCE_PAYERS, PATIENT_COVERAGES
    ptype = {p["payer_id"]: p["payer_type"] for p in INSURANCE_PAYERS}
    type_of_cov = {c["coverage_id"]: ptype[c["payer_id"]] for c in PATIENT_COVERAGES}
    done, denied = Counter(), Counter()
    for c in CLAIMS:
        if c["claim_status"] == "Submitted":
            continue
        t = type_of_cov[c["coverage_id"]]
        done[t] += 1
        denied[t] += c["claim_status"] == "Denied"
    for t in sorted(done):
        print(f"{t:10} {done[t]:>3} {denied[t]:>2} {100 * denied[t] / done[t]:5.1f}%")


@T.q(I, "Dates and times", """
Days to adjudicate = `adjudicated_date - submitted_date`. Using the `statistics` module, print the count, mean
(1 decimal), median and maximum for Paid claims and for Denied claims. Submitted claims have no adjudication date.""")
def _():
    from datetime import date
    from statistics import mean, median
    from amerimed_full import CLAIMS
    for status in ("Paid", "Denied"):
        days = [(date.fromisoformat(c["adjudicated_date"]) - date.fromisoformat(c["submitted_date"])).days
                for c in CLAIMS if c["claim_status"] == status]
        print(f"{status:7} n={len(days):>3} mean={mean(days):.1f} median={median(days)} max={max(days)}")


@T.q(I, "Vital signs", """
Which encounters have no VITALS row? Count them per `encounter_type` and confirm the rule that only telehealth
(C) encounters lack vitals.""")
def _():
    from collections import Counter
    from amerimed_full import ENCOUNTERS, VITALS
    with_vitals = {v["encounter_id"] for v in VITALS}
    missing = Counter(e["encounter_type"] for e in ENCOUNTERS if e["encounter_id"] not in with_vitals)
    print(dict(missing))
    print("rule holds:", set(missing) == {"C"})


@T.q(I, "Status history", """
For each encounter take the **latest** status-history row (largest `changed_at`) and compare its `to_status` with
the encounter's `status`. Print how many encounters were checked and how many disagree.""")
def _():
    from amerimed_full import ENCOUNTER_STATUS_HISTORY, ENCOUNTERS
    latest = {}
    for h in ENCOUNTER_STATUS_HISTORY:
        if h["encounter_id"] not in latest or h["changed_at"] > latest[h["encounter_id"]]["changed_at"]:
            latest[h["encounter_id"]] = h
    bad = [e["encounter_id"] for e in ENCOUNTERS if latest[e["encounter_id"]]["to_status"] != e["status"]]
    print("checked", len(latest), "mismatches", len(bad))


@T.q(I, "Diagnoses", """
Count the **distinct encounters** per diagnosis `body_system` (an encounter with two respiratory codes counts once
for Respiratory). Print largest first.""")
def _():
    from collections import defaultdict
    from amerimed_full import DIAGNOSES, ENCOUNTER_DIAGNOSES
    system = {d["diagnosis_id"]: d["body_system"] for d in DIAGNOSES}
    encounters = defaultdict(set)
    for ed in ENCOUNTER_DIAGNOSES:
        encounters[system[ed["diagnosis_id"]]].add(ed["encounter_id"])
    for s, ids in sorted(encounters.items(), key=lambda kv: (-len(kv[1]), kv[0])):
        print(f"{s:16} {len(ids)}")


@T.q(I, "Coverage periods", """
Write `coverage_on(patient_id, day)` that returns the coverage row active on `day` (ISO string), or None. Build
an index `{patient_id: [coverages]}` once, not a scan per call. Count the encounters by payer type using the
coverage on the **encounter date** (`Self-pay` when None).""",
      note="ISO date strings compare correctly as strings, so `start <= day` works without parsing.")
def _():
    from collections import Counter, defaultdict
    from amerimed_full import ENCOUNTERS, INSURANCE_PAYERS, PATIENT_COVERAGES
    by_patient = defaultdict(list)
    for c in PATIENT_COVERAGES:
        by_patient[c["patient_id"]].append(c)
    ptype = {p["payer_id"]: p["payer_type"] for p in INSURANCE_PAYERS}

    def coverage_on(patient_id, day):
        for c in by_patient.get(patient_id, []):
            if c["start_date"] <= day and (c["end_date"] is None or c["end_date"] >= day):
                return c
        return None

    mix = Counter()
    for e in ENCOUNTERS:
        c = coverage_on(e["patient_id"], e["encounter_date"])
        mix[ptype[c["payer_id"]] if c else "Self-pay"] += 1
    print(dict(mix))


@T.q(I, "Addresses", """
For the patients who have a Mailing address, build `{patient_name: {"Home": "City, ST", "Mailing": "City, ST"}}`
and print the first three. How many of them receive mail in a different state from their home?""")
def _():
    from collections import defaultdict
    from amerimed_full import PATIENT_ADDRESSES, PATIENTS
    name = {p["patient_id"]: p["patient_name"] for p in PATIENTS}
    addr = defaultdict(dict)
    for a in PATIENT_ADDRESSES:
        addr[a["patient_id"]][a["address_type"]] = (a["city"], a["state"])
    both = {name[pid]: {t: f"{c}, {s}" for t, (c, s) in kinds.items()}
            for pid, kinds in sorted(addr.items()) if "Mailing" in kinds}
    for n, kinds in list(both.items())[:3]:
        print(n, kinds)
    print("different state:", sum(k["Home"][-2:] != k["Mailing"][-2:] for k in both.values()), "of", len(both))


@T.q(I, "Appointments", """
Print a month-by-status table of appointment volume for 2024: one line per month (`2024-01` ...) with the counts of
Completed, NoShow and Cancelled.""")
def _():
    from collections import Counter
    from amerimed_full import APPOINTMENTS
    counts = Counter((a["scheduled_at"][:7], a["appointment_status"]) for a in APPOINTMENTS)
    months = sorted({m for m, _ in counts})
    print("month    Completed NoShow Cancelled")
    for m in months:
        print(f"{m}  {counts[m, 'Completed']:>9} {counts[m, 'NoShow']:>6} {counts[m, 'Cancelled']:>9}")


@T.q(I, "Files", """
Write the clinic directory (code, name, city, state, region; ordered by region then name) to `clinics.csv` with
`csv.DictWriter`, read it back with `csv.DictReader` and print the row count and the first row.""")
def _():
    import csv
    from amerimed_full import CLINICS
    cols = ["clinic_code", "clinic_name", "city", "state", "region"]
    rows = sorted(({k: c[k] for k in cols} for c in CLINICS), key=lambda r: (r["region"], r["clinic_name"]))
    with open("clinics.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)
    with open("clinics.csv", newline="", encoding="utf-8") as f:
        back = list(csv.DictReader(f))
    print(len(back), back[0])


@T.q(I, "Prescriptions", """
The business asks for encounters **without** a prescription. Count them per encounter type label (A office visit,
B follow-up, C telehealth) and as a share of that type's encounters (1 decimal). Then use MEDICATIONS: print the
drug cost (`quantity * unit_cost`, 2 decimals) per type, and the number of catalog medications that were **never**
prescribed.""")
def _():
    from collections import Counter, defaultdict
    from amerimed_full import ENCOUNTERS, MEDICATIONS, PRESCRIPTIONS
    label = {"A": "Office visit", "B": "Follow-up", "C": "Telehealth"}
    unit_cost = {m["medication_id"]: m["unit_cost"] for m in MEDICATIONS}
    type_of = {e["encounter_id"]: e["encounter_type"] for e in ENCOUNTERS}
    with_rx = {p["encounter_id"] for p in PRESCRIPTIONS}
    cost = defaultdict(float)
    for p in PRESCRIPTIONS:
        cost[type_of[p["encounter_id"]]] += p["quantity"] * unit_cost[p["medication_id"]]
    total = Counter(e["encounter_type"] for e in ENCOUNTERS)
    without = Counter(e["encounter_type"] for e in ENCOUNTERS if e["encounter_id"] not in with_rx)
    for code in sorted(total):
        print(f"{label[code]:12} {without[code]:>3} of {total[code]:>3} {100 * without[code] / total[code]:5.1f}%"
              f"  drug cost {cost[code]:8.2f}")
    never = sorted(m["medication_name"] for m in MEDICATIONS
                   if m["medication_id"] not in {p["medication_id"] for p in PRESCRIPTIONS})
    print(len(never), "medications never prescribed, e.g.", never[:3])


# ------------------------------------------------------------------ Advanced

@T.q(A, "Data validation", """
Audit the claim arithmetic with a list of **rule functions**, each taking a claim and returning an error message
or None:

- Paid: `allowed_amount == paid_amount + patient_responsibility` (to the cent) and both dates present;
- Denied: `paid_amount == 0` and `patient_responsibility == billed_amount`;
- Submitted: no `adjudicated_date`;
- every claim: `submitted_date <= adjudicated_date` when adjudicated.

Print the number of claims checked and every violation (there should be none). Then prove the rules work on two
broken copies of real claims.""")
def _():
    from amerimed_full import CLAIMS

    def paid_rule(c):
        if c["claim_status"] == "Paid":
            if round(c["paid_amount"] + c["patient_responsibility"], 2) != round(c["allowed_amount"], 2):
                return "allowed != paid + patient responsibility"
            if not (c["submitted_date"] and c["adjudicated_date"]):
                return "paid claim without dates"

    def denied_rule(c):
        if c["claim_status"] == "Denied" and (c["paid_amount"] != 0 or c["patient_responsibility"] != c["billed_amount"]):
            return "denied claim: payer paid or patient does not owe the full charge"

    def submitted_rule(c):
        if c["claim_status"] == "Submitted" and c["adjudicated_date"] is not None:
            return "submitted claim already adjudicated"

    def date_rule(c):
        if c["adjudicated_date"] and c["adjudicated_date"] < c["submitted_date"]:
            return "adjudicated before submitted"

    rules = [paid_rule, denied_rule, submitted_rule, date_rule]

    def audit(claims):
        return [(c["claim_number"], msg) for c in claims for rule in rules if (msg := rule(c))]

    print("checked", len(CLAIMS), "violations", audit(CLAIMS))
    paid = next(c for c in CLAIMS if c["claim_status"] == "Paid")
    denied = next(c for c in CLAIMS if c["claim_status"] == "Denied")
    broken = [{**paid, "paid_amount": paid["paid_amount"] + 1}, {**denied, "patient_responsibility": 0.0}]
    print(audit(broken))


@T.q(A, "Referential integrity", """
Check every claim against the other tables:

1. `billed_amount` equals the encounter's `charge`;
2. the encounter is `Closed`;
3. the claim's coverage belongs to the **same patient** as the encounter;
4. the coverage was active on the encounter date.

Report the failures per rule in a dict (all should be 0) and the number of claims checked.""")
def _():
    from amerimed_full import CLAIMS, ENCOUNTERS, PATIENT_COVERAGES
    enc = {e["encounter_id"]: e for e in ENCOUNTERS}
    cov = {c["coverage_id"]: c for c in PATIENT_COVERAGES}
    checks = {
        "billed = charge": lambda c, e, v: c["billed_amount"] == e["charge"],
        "encounter closed": lambda c, e, v: e["status"] == "Closed",
        "same patient": lambda c, e, v: v["patient_id"] == e["patient_id"],
        "coverage active": lambda c, e, v: v["start_date"] <= e["encounter_date"]
                                           and (v["end_date"] is None or v["end_date"] >= e["encounter_date"]),
    }
    failures = {name: 0 for name in checks}
    for c in CLAIMS:
        e, v = enc[c["encounter_id"]], cov[c["coverage_id"]]
        for name, ok in checks.items():
            failures[name] += not ok(c, e, v)
    print("claims checked:", len(CLAIMS))
    print(failures)


@T.q(A, "Reconciliation", """
Reconcile encounters with claims: every **Closed** encounter of a patient who was insured on the encounter date
should have exactly one claim. Count Closed encounters split into insured-with-claim, insured-without-claim and
self-pay, and list any encounter with more than one claim.""")
def _():
    from collections import Counter, defaultdict
    from amerimed_full import CLAIMS, ENCOUNTERS, PATIENT_COVERAGES
    by_patient = defaultdict(list)
    for c in PATIENT_COVERAGES:
        by_patient[c["patient_id"]].append(c)

    def insured(pid, day):
        return any(c["start_date"] <= day and (c["end_date"] is None or c["end_date"] >= day)
                   for c in by_patient.get(pid, []))

    claims_per_encounter = Counter(c["encounter_id"] for c in CLAIMS)
    result = Counter()
    for e in ENCOUNTERS:
        if e["status"] != "Closed":
            continue
        if not insured(e["patient_id"], e["encounter_date"]):
            result["self-pay"] += 1
        elif claims_per_encounter[e["encounter_id"]]:
            result["insured with claim"] += 1
        else:
            result["insured without claim"] += 1
    print(dict(result))
    print("encounters with several claims:", [eid for eid, n in claims_per_encounter.items() if n > 1])


@T.q(A, "Status history", """
How long does an encounter spend in each status? Sort each encounter's history by `changed_at`, pair consecutive
rows with `itertools.pairwise`, and compute the hours spent in Pending (until Open) and in Open (until Closed).
Print the count, average and maximum hours (1 decimal) for each status.""")
def _():
    from collections import defaultdict
    from datetime import datetime
    from itertools import pairwise
    from amerimed_full import ENCOUNTER_STATUS_HISTORY
    history = defaultdict(list)
    for h in ENCOUNTER_STATUS_HISTORY:
        history[h["encounter_id"]].append(h)
    hours = defaultdict(list)
    for rows in history.values():
        rows.sort(key=lambda h: h["changed_at"])
        for a, b in pairwise(rows):
            spent = datetime.fromisoformat(b["changed_at"]) - datetime.fromisoformat(a["changed_at"])
            hours[a["to_status"]].append(spent.total_seconds() / 3600)
    for status, values in hours.items():
        print(f"{status:8} n={len(values):>3} avg={sum(values) / len(values):5.1f}h max={max(values):5.1f}h")


@T.q(A, "Coverage periods", """
Find the patients who **switched plan**: more than one coverage row. For each, print the patient name, the old and
new payer names and the switch date (the new coverage's `start_date`), ordered by name.""")
def _():
    from collections import defaultdict
    from amerimed_full import INSURANCE_PAYERS, PATIENT_COVERAGES, PATIENTS
    payer = {p["payer_id"]: p["payer_name"] for p in INSURANCE_PAYERS}
    name = {p["patient_id"]: p["patient_name"] for p in PATIENTS}
    by_patient = defaultdict(list)
    for c in PATIENT_COVERAGES:
        by_patient[c["patient_id"]].append(c)
    switches = []
    for pid, covs in by_patient.items():
        covs = sorted(covs, key=lambda c: c["start_date"])
        for old, new in zip(covs, covs[1:]):
            switches.append((name[pid], payer[old["payer_id"]], payer[new["payer_id"]], new["start_date"]))
    for row in sorted(switches):
        print(f"{row[0]:18} {row[1]:24} -> {row[2]:24} on {row[3]}")


@T.q(A, "Interval logic", """
Write `overlaps(a, b)` for two coverage periods (open-ended when `end_date` is None) and use it to check that no
patient has two coverages active on the same day. Prove the function with three hand-made cases: touching periods,
an open-ended period and a gap.""")
def _():
    from collections import defaultdict
    from itertools import combinations
    from amerimed_full import PATIENT_COVERAGES
    FAR = "9999-12-31"

    def overlaps(a, b):
        return a["start_date"] <= (b["end_date"] or FAR) and b["start_date"] <= (a["end_date"] or FAR)

    by_patient = defaultdict(list)
    for c in PATIENT_COVERAGES:
        by_patient[c["patient_id"]].append(c)
    bad = [(a["coverage_id"], b["coverage_id"]) for covs in by_patient.values()
           for a, b in combinations(covs, 2) if overlaps(a, b)]
    print("overlapping pairs:", bad)
    p = lambda s, e: {"start_date": s, "end_date": e}  # noqa: E731
    assert overlaps(p("2024-01-01", "2024-06-30"), p("2024-06-30", None))       # share one day
    assert overlaps(p("2024-01-01", None), p("2030-01-01", "2030-12-31"))       # open-ended
    assert not overlaps(p("2024-01-01", "2024-06-30"), p("2024-07-01", None))   # back to back, no overlap
    print("tests passed")


@T.q(A, "Running totals", """
Monthly cash: group the `paid_amount` of Paid claims by **adjudication month** and print each month with the
amount and a running total (`itertools.accumulate`).""")
def _():
    from collections import defaultdict
    from itertools import accumulate
    from amerimed_full import CLAIMS
    paid = defaultdict(float)
    for c in CLAIMS:
        if c["claim_status"] == "Paid":
            paid[c["adjudicated_date"][:7]] += c["paid_amount"]
    months = sorted(paid)
    for m, amount, running in zip(months, (paid[m] for m in months), accumulate(paid[m] for m in months)):
        print(f"{m} {amount:9.2f} {running:10.2f}")


@T.q(A, "Avoiding fan-out", """
Build a doctor scorecard: encounters, total charge, coded diagnoses, prescriptions and paid claims. An encounter has
one to three diagnoses, so count each measure from its own table: never add the charge once per diagnosis row. Print
the top five doctors by total charge. Then show the wrong grand total you get by summing the charge over the
encounter-diagnosis rows (what a join of ENCOUNTERS and ENCOUNTER_DIAGNOSES would give).""",
      note="Fan-out: an encounter with three diagnoses appears three times after a join, so summing the charge on "
           "the joined rows triples it. Aggregate each child table to the encounter (or doctor) first.")
def _():
    from collections import defaultdict
    from amerimed_full import CLAIMS, DOCTORS, ENCOUNTER_DIAGNOSES, ENCOUNTERS, PRESCRIPTIONS
    by_id = {e["encounter_id"]: e for e in ENCOUNTERS}
    card = defaultdict(lambda: {"encounters": 0, "charge": 0.0, "diagnoses": 0, "prescriptions": 0, "paid_claims": 0})
    for e in ENCOUNTERS:
        card[e["doctor_id"]]["encounters"] += 1
        card[e["doctor_id"]]["charge"] += e["charge"]
    for ed in ENCOUNTER_DIAGNOSES:
        card[by_id[ed["encounter_id"]]["doctor_id"]]["diagnoses"] += 1
    for p in PRESCRIPTIONS:
        card[by_id[p["encounter_id"]]["doctor_id"]]["prescriptions"] += 1
    for c in CLAIMS:
        card[by_id[c["encounter_id"]]["doctor_id"]]["paid_claims"] += c["claim_status"] == "Paid"
    name = {d["doctor_id"]: d["doctor_name"] for d in DOCTORS}
    for did, row in sorted(card.items(), key=lambda kv: (-kv[1]["charge"], kv[0]))[:5]:
        print(f"{name[did]:22} {row}")
    wrong = sum(by_id[ed["encounter_id"]]["charge"] for ed in ENCOUNTER_DIAGNOSES)
    print(f"right total {sum(e['charge'] for e in ENCOUNTERS):.2f} vs fanned-out total {wrong:.2f}")


@T.q(A, "Nested JSON", """
Write `patient_360(patient_id)` that returns a nested dict: name, number, region, demographics, primary address,
coverages (payer name, start, end), and an `encounters` summary (count, first and last date, total charge, claims by
status). Print it for patient 28 with `json.dumps(..., indent=2)`.""")
def _():
    import json
    from collections import Counter
    from amerimed_full import (CLAIMS, ENCOUNTERS, INSURANCE_PAYERS, PATIENT_ADDRESSES, PATIENT_COVERAGES,
                               PATIENT_DEMOGRAPHICS, PATIENTS)
    payer = {p["payer_id"]: p["payer_name"] for p in INSURANCE_PAYERS}

    def patient_360(pid):
        p = next(p for p in PATIENTS if p["patient_id"] == pid)
        demo = next(d for d in PATIENT_DEMOGRAPHICS if d["patient_id"] == pid)
        home = next(a for a in PATIENT_ADDRESSES if a["patient_id"] == pid and a["is_primary"])
        encs = sorted((e for e in ENCOUNTERS if e["patient_id"] == pid), key=lambda e: e["encounter_date"])
        ids = {e["encounter_id"] for e in encs}
        return {
            "name": p["patient_name"], "number": p["patient_number"], "region": p["region"],
            "demographics": {k: demo[k] for k in ("date_of_birth", "sex", "preferred_language")},
            "address": f"{home['line1']}, {home['city']}, {home['state']} {home['postal_code']}",
            "coverages": [{"payer": payer[c["payer_id"]], "start": c["start_date"], "end": c["end_date"]}
                          for c in sorted(PATIENT_COVERAGES, key=lambda c: c["start_date"]) if c["patient_id"] == pid],
            "encounters": {
                "count": len(encs),
                "first": encs[0]["encounter_date"] if encs else None,
                "last": encs[-1]["encounter_date"] if encs else None,
                "charge": round(sum(e["charge"] for e in encs), 2),
                "claims": dict(Counter(c["claim_status"] for c in CLAIMS if c["encounter_id"] in ids)),
            },
        }

    print(json.dumps(patient_360(28), indent=2))


@T.q(A, "Clinical logic", """
Hypertension follow-up: find the patients with an `I10` (essential hypertension) diagnosis on any encounter. For each,
take their **latest** vitals reading (by `recorded_at`, across all their encounters) and flag it `uncontrolled` when
systolic >= 140 or diastolic >= 90. Print the count per flag and the uncontrolled patients.""")
def _():
    from collections import Counter
    from amerimed_full import DIAGNOSES, ENCOUNTER_DIAGNOSES, ENCOUNTERS, PATIENTS, VITALS
    i10 = next(d["diagnosis_id"] for d in DIAGNOSES if d["diagnosis_code"] == "I10")
    patient_of = {e["encounter_id"]: e["patient_id"] for e in ENCOUNTERS}
    hypertensive = {patient_of[ed["encounter_id"]] for ed in ENCOUNTER_DIAGNOSES if ed["diagnosis_id"] == i10}
    latest = {}
    for v in VITALS:
        pid = patient_of[v["encounter_id"]]
        if pid in hypertensive and (pid not in latest or v["recorded_at"] > latest[pid]["recorded_at"]):
            latest[pid] = v
    name = {p["patient_id"]: p["patient_name"] for p in PATIENTS}
    flag = {pid: "uncontrolled" if v["systolic_bp"] >= 140 or v["diastolic_bp"] >= 90 else "controlled"
            for pid, v in latest.items()}
    print(len(hypertensive), "hypertensive patients,", len(latest), "with vitals:", dict(Counter(flag.values())))
    for pid in sorted(p for p, f in flag.items() if f == "uncontrolled"):
        v = latest[pid]
        print(f"  {name[pid]:18} {v['systolic_bp']}/{v['diastolic_bp']} on {v['recorded_at'][:10]}")


@T.q(A, "Funnels", """
Appointment-to-cash funnel per clinic region: appointments booked, completed (became an encounter), encounters
Closed, claimed, claims Paid and the paid amount, plus completed / booked and paid / claimed in percent (1 decimal).
Walk the chain appointment -> encounter -> claim with dict lookups so that each appointment is counted once. Check
the totals against the tables (315 appointments, 240 encounters, 181 claims).""")
def _():
    from collections import defaultdict
    from amerimed_full import APPOINTMENTS, CLAIMS, CLINICS, ENCOUNTERS
    region = {c["clinic_id"]: c["region"] for c in CLINICS}
    enc = {e["encounter_id"]: e for e in ENCOUNTERS}
    claim = {c["encounter_id"]: c for c in CLAIMS}
    stages = ("booked", "completed", "closed", "claimed", "paid")
    funnel = defaultdict(lambda: dict.fromkeys(stages, 0) | {"paid_amount": 0.0})
    for a in APPOINTMENTS:
        row = funnel[region[a["clinic_id"]]]
        row["booked"] += 1
        e = enc.get(a["encounter_id"])
        if e is None:
            continue
        row["completed"] += 1
        row["closed"] += e["status"] == "Closed"
        c = claim.get(e["encounter_id"])
        if c:
            row["claimed"] += 1
            row["paid"] += c["claim_status"] == "Paid"
            row["paid_amount"] += c["paid_amount"] or 0.0
    for r, row in sorted(funnel.items()):
        print(f"{r:6} " + " ".join(f"{s}={row[s]:<3}" for s in stages) + f" paid_amount={row['paid_amount']:8.2f} "
              f"completion={100 * row['completed'] / row['booked']:.1f}% paid/claimed={100 * row['paid'] / row['claimed']:.1f}%")
    totals = {s: sum(row[s] for row in funnel.values()) for s in stages}
    print(totals)
    assert (totals["booked"], totals["completed"], totals["claimed"]) == (len(APPOINTMENTS), len(ENCOUNTERS), len(CLAIMS))


@T.q(A, "Dates and times", """
Waiting time: for each Completed appointment, the minutes between `scheduled_at` and the encounter's `started_at`.
Print the average, the median and the share of encounters that started more than 15 minutes late, per visit mode.""")
def _():
    from collections import defaultdict
    from datetime import datetime
    from statistics import median
    from amerimed_full import APPOINTMENTS, ENCOUNTERS
    started = {e["encounter_id"]: datetime.fromisoformat(e["started_at"]) for e in ENCOUNTERS}
    waits = defaultdict(list)
    for a in APPOINTMENTS:
        if a["appointment_status"] == "Completed":
            delta = started[a["encounter_id"]] - datetime.fromisoformat(a["scheduled_at"])
            waits[a["visit_mode"]].append(delta.total_seconds() / 60)
    for mode, mins in sorted(waits.items()):
        late = sum(m > 15 for m in mins) / len(mins)
        print(f"{mode:10} n={len(mins):>3} avg={sum(mins) / len(mins):5.1f} median={median(mins):5.1f} "
              f"late>15m={100 * late:.1f}%")


@T.q(A, "Ranking with ties", """
Within each body system, find the diagnosis (or diagnoses, on a tie) used on the most encounters (any rank). Print
the body system, the code(s) and the count.""")
def _():
    from collections import Counter, defaultdict
    from amerimed_full import DIAGNOSES, ENCOUNTER_DIAGNOSES
    uses = Counter(ed["diagnosis_id"] for ed in ENCOUNTER_DIAGNOSES)
    by_system = defaultdict(list)
    for d in DIAGNOSES:
        by_system[d["body_system"]].append((uses[d["diagnosis_id"]], d["diagnosis_code"]))
    for system, items in sorted(by_system.items()):
        top = max(n for n, _ in items)
        print(f"{system:16} {', '.join(sorted(c for n, c in items if n == top)):14} {top}")


@T.q(A, "Data validation", """
Write a small data-quality framework: a dict `{rule name: function returning the list of offending keys}` and a
runner that prints each rule with its count and up to three examples. Include at least:

- every foreign key resolves (encounter -> patient, doctor; appointment -> clinic; claim -> coverage);
- exactly one primary address per patient and one primary clinic per doctor;
- PATIENT_DEMOGRAPHICS is 1:1 with PATIENTS;
- a doctor's appointment is at one of that doctor's clinics;
- no telehealth encounter has vitals.""")
def _():
    from collections import Counter
    from amerimed_full import (APPOINTMENTS, CLAIMS, CLINICS, DOCTOR_CLINIC_ASSIGNMENTS, DOCTORS, ENCOUNTERS,
                               PATIENT_ADDRESSES, PATIENT_COVERAGES, PATIENT_DEMOGRAPHICS, PATIENTS, VITALS)
    patients = {p["patient_id"] for p in PATIENTS}
    doctors = {d["doctor_id"] for d in DOCTORS}
    clinics = {c["clinic_id"] for c in CLINICS}
    coverages = {c["coverage_id"] for c in PATIENT_COVERAGES}
    works_at = {(a["doctor_id"], a["clinic_id"]) for a in DOCTOR_CLINIC_ASSIGNMENTS}
    telehealth = {e["encounter_id"] for e in ENCOUNTERS if e["encounter_type"] == "C"}
    primary_addr = Counter(a["patient_id"] for a in PATIENT_ADDRESSES if a["is_primary"])
    primary_clinic = Counter(a["doctor_id"] for a in DOCTOR_CLINIC_ASSIGNMENTS if a["is_primary"])
    demo = Counter(d["patient_id"] for d in PATIENT_DEMOGRAPHICS)
    rules = {
        "encounter -> patient": lambda: [e["encounter_id"] for e in ENCOUNTERS if e["patient_id"] not in patients],
        "encounter -> doctor": lambda: [e["encounter_id"] for e in ENCOUNTERS if e["doctor_id"] not in doctors],
        "appointment -> clinic": lambda: [a["appointment_id"] for a in APPOINTMENTS if a["clinic_id"] not in clinics],
        "claim -> coverage": lambda: [c["claim_id"] for c in CLAIMS if c["coverage_id"] not in coverages],
        "one primary address": lambda: [p for p in patients if primary_addr[p] != 1],
        "one primary clinic": lambda: [d for d in doctors if primary_clinic[d] != 1],
        "demographics 1:1": lambda: [p for p in patients | set(demo) if demo[p] != 1 or p not in patients],
        "doctor works at clinic": lambda: [a["appointment_id"] for a in APPOINTMENTS
                                           if (a["doctor_id"], a["clinic_id"]) not in works_at],
        "no telehealth vitals": lambda: [v["vital_id"] for v in VITALS if v["encounter_id"] in telehealth],
    }
    for name, rule in rules.items():
        bad = rule()
        print(f"{'FAIL' if bad else 'ok':4} {name:24} {len(bad):>3} {bad[:3]}")


@T.q(A, "Dataclasses", """
Convert ENCOUNTERS into frozen, slotted dataclasses with real types: `date` for `encounter_date`, `datetime` for
`started_at`, `Decimal` for `charge` (convert through `str` to avoid float noise). Add a `label` property for the
encounter type. Build an index `{patient_id: [Encounter, ...]}` sorted by date and print patient 1's encounters.""")
def _():
    from collections import defaultdict
    from dataclasses import dataclass
    from datetime import date, datetime
    from decimal import Decimal
    from amerimed_full import ENCOUNTERS

    @dataclass(frozen=True, slots=True)
    class Encounter:
        encounter_id: int
        patient_id: int
        encounter_type: str
        status: str
        charge: Decimal
        encounter_date: date
        started_at: datetime

        @property
        def label(self):
            return {"A": "Office visit", "B": "Follow-up", "C": "Telehealth"}[self.encounter_type]

        @classmethod
        def from_row(cls, r):
            return cls(r["encounter_id"], r["patient_id"], r["encounter_type"], r["status"], Decimal(str(r["charge"])),
                       date.fromisoformat(r["encounter_date"]), datetime.fromisoformat(r["started_at"]))

    index = defaultdict(list)
    for e in map(Encounter.from_row, ENCOUNTERS):
        index[e.patient_id].append(e)
    for lst in index.values():
        lst.sort(key=lambda e: e.encounter_date)
    for e in index[1]:
        print(e.encounter_id, e.encounter_date, e.label, e.status, e.charge)
    print(sum((e.charge for lst in index.values() for e in lst), Decimal("0")))


# ------------------------------------------------------------------ Expert

@T.q(E, "Reporting layer: an encounter fact table", """
Build `encounter_facts()` returning **one dict per encounter** with: `encounter_id`, `encounter_date`, `label`
(office visit, follow-up, telehealth), `status`, `patient_id`, `doctor_id`, `clinic_id` and `region` (from the
Completed appointment's clinic), `payer_type` (coverage active on the encounter date, else `Self-pay`),
`primary_dx` (rank-1 code, or None), `prescriptions` (count), `has_vitals` (bool), `claim_status` (`No claim` when
there is none), `charge` and `paid` (0.0 without a claim or while the claim is Submitted). Build every lookup **once** (dicts), never scan a table
inside the loop. Write the facts to `encounter_facts.csv` and read them back.

Traps: a patient can have two coverages (pick the one active on the date); an encounter can have up to three
diagnoses (take rank 1 only); prescriptions and vitals must not multiply rows.

Acceptance checks:

```python
import csv
facts = encounter_facts()
assert len(facts) == 240 and len({f["encounter_id"] for f in facts}) == 240
assert round(sum(f["charge"] for f in facts), 2) == round(sum(e["charge"] for e in ENCOUNTERS), 2)
assert sum(f["prescriptions"] for f in facts) == 164
assert sum(f["has_vitals"] for f in facts) == 219
assert sum(f["claim_status"] == "No claim" for f in facts) == 59
assert sum(f["payer_type"] == "Self-pay" for f in facts) == 25
assert len(list(csv.DictReader(open("encounter_facts.csv", newline="")))) == 240
```""")
def _():
    import csv
    from collections import Counter, defaultdict
    from amerimed_full import (APPOINTMENTS, CLAIMS, CLINICS, DIAGNOSES, ENCOUNTER_DIAGNOSES, ENCOUNTERS,
                               INSURANCE_PAYERS, PATIENT_COVERAGES, PRESCRIPTIONS, VITALS)

    def encounter_facts():
        label = {"A": "Office visit", "B": "Follow-up", "C": "Telehealth"}
        region = {c["clinic_id"]: c["region"] for c in CLINICS}
        clinic = {a["encounter_id"]: a["clinic_id"] for a in APPOINTMENTS if a["appointment_status"] == "Completed"}
        ptype = {p["payer_id"]: p["payer_type"] for p in INSURANCE_PAYERS}
        coverages = defaultdict(list)
        for c in PATIENT_COVERAGES:
            coverages[c["patient_id"]].append(c)
        code = {d["diagnosis_id"]: d["diagnosis_code"] for d in DIAGNOSES}
        primary = {ed["encounter_id"]: code[ed["diagnosis_id"]] for ed in ENCOUNTER_DIAGNOSES if ed["diagnosis_rank"] == 1}
        rx = Counter(p["encounter_id"] for p in PRESCRIPTIONS)
        vitals = {v["encounter_id"] for v in VITALS}
        claim = {c["encounter_id"]: c for c in CLAIMS}

        def payer_type(pid, day):
            for c in coverages.get(pid, []):
                if c["start_date"] <= day and (c["end_date"] is None or c["end_date"] >= day):
                    return ptype[c["payer_id"]]
            return "Self-pay"

        facts = []
        for e in ENCOUNTERS:
            eid, cl = e["encounter_id"], claim.get(e["encounter_id"])
            facts.append({
                "encounter_id": eid, "encounter_date": e["encounter_date"], "label": label[e["encounter_type"]],
                "status": e["status"], "patient_id": e["patient_id"], "doctor_id": e["doctor_id"],
                "clinic_id": clinic[eid], "region": region[clinic[eid]],
                "payer_type": payer_type(e["patient_id"], e["encounter_date"]),
                "primary_dx": primary.get(eid), "prescriptions": rx[eid], "has_vitals": eid in vitals,
                "claim_status": cl["claim_status"] if cl else "No claim",
                "charge": e["charge"], "paid": (cl["paid_amount"] or 0.0) if cl else 0.0,
            })
        return facts

    facts = encounter_facts()
    with open("encounter_facts.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(facts[0]))
        w.writeheader()
        w.writerows(facts)
    print(facts[0])
    print(Counter((f["region"], f["claim_status"]) for f in facts).most_common(5))

    assert len(facts) == 240 and len({f["encounter_id"] for f in facts}) == 240
    assert round(sum(f["charge"] for f in facts), 2) == round(sum(e["charge"] for e in ENCOUNTERS), 2)
    assert sum(f["prescriptions"] for f in facts) == 164
    assert sum(f["has_vitals"] for f in facts) == 219
    assert sum(f["claim_status"] == "No claim" for f in facts) == 59
    assert sum(f["payer_type"] == "Self-pay" for f in facts) == 25
    assert len(list(csv.DictReader(open("encounter_facts.csv", newline="")))) == 240
    print("all checks passed")


@T.q(E, "Revenue cycle: payer mix by quarter", """
For each quarter of 2024, split the charge of **Closed** encounters by payer type (coverage active on the encounter
date: Commercial, Government or Self-pay). Return `{quarter: {payer_type: {"encounters": n, "charge": x,
"share": pct}}}`. Shares are percentages with one decimal that must add up to **exactly 100.0** in every quarter:
round with the **largest-remainder method** (round everything down to 0.1, then give the missing tenths to the
largest remainders). Use `Decimal` for the money.

Acceptance checks:

```python
mix = payer_mix()
assert sorted(mix) == [1, 2, 3, 4]
assert all(sum(t["share"] for t in q.values()) == Decimal("100.0") for q in mix.values())
assert mix[1]["Commercial"]["charge"] == Decimal("5401") and mix[1]["Self-pay"]["encounters"] == 5
assert largest_remainder([Decimal(1), Decimal(1), Decimal(1)]) == [Decimal("33.4"), Decimal("33.3"), Decimal("33.3")]
assert sum(q[t]["encounters"] for q in mix.values() for t in q) == 204
```""")
def _():
    from collections import defaultdict
    from decimal import ROUND_DOWN, Decimal
    from amerimed_full import ENCOUNTERS, INSURANCE_PAYERS, PATIENT_COVERAGES

    TENTH = Decimal("0.1")

    def largest_remainder(values):
        total = sum(values)
        exact = [v * 100 / total for v in values]
        floors = [x.quantize(TENTH, rounding=ROUND_DOWN) for x in exact]
        missing = int((Decimal(100) - sum(floors)) / TENTH)
        order = sorted(range(len(values)), key=lambda i: (-(exact[i] - floors[i]), i))
        for i in order[:missing]:
            floors[i] += TENTH
        return floors

    def payer_mix():
        ptype = {p["payer_id"]: p["payer_type"] for p in INSURANCE_PAYERS}
        coverages = defaultdict(list)
        for c in PATIENT_COVERAGES:
            coverages[c["patient_id"]].append(c)

        def payer_type(pid, day):
            return next((ptype[c["payer_id"]] for c in coverages.get(pid, [])
                         if c["start_date"] <= day and (c["end_date"] is None or c["end_date"] >= day)), "Self-pay")

        mix = defaultdict(lambda: defaultdict(lambda: {"encounters": 0, "charge": Decimal(0)}))
        for e in ENCOUNTERS:
            if e["status"] != "Closed" or not e["encounter_date"].startswith("2024"):
                continue
            q = (int(e["encounter_date"][5:7]) - 1) // 3 + 1
            cell = mix[q][payer_type(e["patient_id"], e["encounter_date"])]
            cell["encounters"] += 1
            cell["charge"] += Decimal(str(e["charge"]))
        out = {}
        for q in sorted(mix):
            types = sorted(mix[q])
            shares = largest_remainder([mix[q][t]["charge"] for t in types])
            out[q] = {t: {**mix[q][t], "share": s} for t, s in zip(types, shares)}
        return out

    mix = payer_mix()
    for q, types in mix.items():
        print(f"Q{q}", {t: (v["encounters"], str(v["charge"]), str(v["share"])) for t, v in types.items()})

    assert sorted(mix) == [1, 2, 3, 4]
    assert all(sum(t["share"] for t in q.values()) == Decimal("100.0") for q in mix.values())
    assert mix[1]["Commercial"]["charge"] == Decimal("5401") and mix[1]["Self-pay"]["encounters"] == 5
    assert largest_remainder([Decimal(1), Decimal(1), Decimal(1)]) == [Decimal("33.4"), Decimal("33.3"), Decimal("33.3")]
    assert sum(q[t]["encounters"] for q in mix.values() for t in q) == 204
    print("all checks passed")


@T.q(E, "Revenue cycle: accounts receivable aging", """
Write `ar_aging(as_of)` (`as_of` is a `date`). Money still to come in is (a) the `billed_amount` of `Submitted`
claims, owed by the **Payer** and aged from `submitted_date`, and (b) the `patient_responsibility` of Paid and Denied
claims when it is above 0, owed by the **Patient** and aged from `adjudicated_date` (assume patients have paid
nothing yet). Only count items that already existed on `as_of` (dated on or before it). Return
`{(owner, bucket): {"items": n, "amount": x}}` with buckets `0-30`, `31-60`, `61-90`, `90+` days; leave out empty
buckets. Then print it as an aligned table with a total line.

Acceptance checks:

```python
from datetime import date
ar = ar_aging(date(2024, 12, 31))
assert ar[("Payer", "90+")] == {"items": 13, "amount": 2096.0}
assert ar[("Patient", "31-60")]["items"] == 14 and ("Payer", "0-30") not in ar
assert sum(v["items"] for v in ar.values()) == 164
mid = ar_aging(date(2024, 6, 30))
assert all(k[1] in ("0-30", "31-60", "61-90", "90+") for k in mid)
assert sum(v["items"] for v in mid.values()) < 164
```""")
def _():
    from collections import defaultdict
    from datetime import date
    from amerimed_full import CLAIMS

    def bucket(days):
        return "0-30" if days <= 30 else "31-60" if days <= 60 else "61-90" if days <= 90 else "90+"

    def ar_aging(as_of):
        out = defaultdict(lambda: {"items": 0, "amount": 0.0})
        for c in CLAIMS:
            if c["claim_status"] == "Submitted":
                owner, amount, since = "Payer", c["billed_amount"], c["submitted_date"]
            elif c["patient_responsibility"] > 0:
                owner, amount, since = "Patient", c["patient_responsibility"], c["adjudicated_date"]
            else:
                continue
            start = date.fromisoformat(since)
            if start > as_of:
                continue
            cell = out[owner, bucket((as_of - start).days)]
            cell["items"] += 1
            cell["amount"] = round(cell["amount"] + amount, 2)
        return dict(out)

    ar = ar_aging(date(2024, 12, 31))
    print(f"{'owner':8}{'bucket':>7}{'items':>7}{'amount':>11}")
    for (owner, b), v in sorted(ar.items()):
        print(f"{owner:8}{b:>7}{v['items']:>7}{v['amount']:>11.2f}")
    print(f"{'total':15}{sum(v['items'] for v in ar.values()):>7}{sum(v['amount'] for v in ar.values()):>11.2f}")

    assert ar[("Payer", "90+")] == {"items": 13, "amount": 2096.0}
    assert ar[("Patient", "31-60")]["items"] == 14 and ("Payer", "0-30") not in ar
    assert sum(v["items"] for v in ar.values()) == 164
    mid = ar_aging(date(2024, 6, 30))
    assert all(k[1] in ("0-30", "31-60", "61-90", "90+") for k in mid)
    assert sum(v["items"] for v in mid.values()) < 164
    print("all checks passed")


@T.q(E, "Operations: closing SLA monitor", """
Write a class `SlaMonitor(hours)` for the rule "an encounter must be Closed within N hours of its first status row".
`monitor.report()` returns one dict per clinic (the clinic of the Completed appointment) with `clinic`, `closed`,
`breaches`, `breach_pct` (1 decimal) and `slowest_hours` (1 decimal), highest breach rate first, then clinic name.
`monitor.open_items(as_of)` returns the encounters **not yet Closed** at the timestamp `as_of` whose age is already
over the limit (oldest first). Parse each timestamp once.

Traps: history rows are not stored in time order; Open and Pending encounters have no Closed row.

Acceptance checks:

```python
from datetime import datetime
m48 = SlaMonitor(48)
report = m48.report()
assert sum(r["closed"] for r in report) == 204 and sum(r["breaches"] for r in report) == 52
assert report == sorted(report, key=lambda r: (-r["breach_pct"], r["clinic"]))
assert sum(r["breaches"] for r in SlaMonitor(72).report()) == 0
late = m48.open_items(datetime(2024, 12, 31, 23, 59))
assert all(item["age_hours"] > 48 for item in late) and len(late) == 35
```""")
def _():
    from collections import defaultdict
    from datetime import datetime
    from amerimed_full import APPOINTMENTS, CLINICS, ENCOUNTER_STATUS_HISTORY

    class SlaMonitor:
        def __init__(self, hours):
            self.hours = hours
            clinic_name = {c["clinic_id"]: c["clinic_name"] for c in CLINICS}
            self.clinic = {a["encounter_id"]: clinic_name[a["clinic_id"]]
                           for a in APPOINTMENTS if a["appointment_status"] == "Completed"}
            self.first, self.closed = {}, {}
            for h in ENCOUNTER_STATUS_HISTORY:
                eid, at = h["encounter_id"], datetime.fromisoformat(h["changed_at"])
                if eid not in self.first or at < self.first[eid]:
                    self.first[eid] = at
                if h["to_status"] == "Closed":
                    self.closed[eid] = at

        def _hours(self, start, end):
            return (end - start).total_seconds() / 3600

        def report(self):
            per = defaultdict(list)
            for eid, done in self.closed.items():
                per[self.clinic[eid]].append(self._hours(self.first[eid], done))
            rows = []
            for clinic, hours in per.items():
                breaches = sum(h > self.hours for h in hours)
                rows.append({"clinic": clinic, "closed": len(hours), "breaches": breaches,
                             "breach_pct": round(100 * breaches / len(hours), 1),
                             "slowest_hours": round(max(hours), 1)})
            return sorted(rows, key=lambda r: (-r["breach_pct"], r["clinic"]))

        def open_items(self, as_of):
            items = [{"encounter_id": eid, "clinic": self.clinic[eid], "age_hours": round(self._hours(start, as_of), 1)}
                     for eid, start in self.first.items()
                     if start <= as_of and not (eid in self.closed and self.closed[eid] <= as_of)
                     and self._hours(start, as_of) > self.hours]
            return sorted(items, key=lambda i: -i["age_hours"])

    m48 = SlaMonitor(48)
    report = m48.report()
    for r in report[:5]:
        print(r)
    late = m48.open_items(datetime(2024, 12, 31, 23, 59))
    print(len(late), "open past the limit; oldest:", late[:2])

    assert sum(r["closed"] for r in report) == 204 and sum(r["breaches"] for r in report) == 52
    assert report == sorted(report, key=lambda r: (-r["breach_pct"], r["clinic"]))
    assert sum(r["breaches"] for r in SlaMonitor(72).report()) == 0
    assert all(item["age_hours"] > 48 for item in late) and len(late) == 35
    print("all checks passed")


@T.q(E, "Event replay: status as of any moment", """
Treat ENCOUNTER_STATUS_HISTORY as an event stream. Write a generator `events()` that yields the rows in `changed_at`
order (ties broken by `status_history_id`), and a class `EncounterStates` that applies them one at a time with a
**state machine**: `None -> Pending -> Open -> Closed` are the only legal moves; anything else raises `ValueError`
with the encounter id. Add `as_of(timestamp)` that replays the stream up to that moment and returns a `Counter` of
statuses, and use it for the end of each quarter of 2024.

Acceptance checks:

```python
s = EncounterStates()
for ev in events():
    s.apply(ev)
assert s.counts() == Counter({"Closed": 204, "Open": 24, "Pending": 12})
assert all(s.state[e["encounter_id"]] == e["status"] for e in ENCOUNTERS)
q = [EncounterStates.as_of(f"2024-{m}-{d}T23:59:59") for m, d in (("03", 31), ("06", 30), ("09", 30), ("12", 31))]
assert [sum(c.values()) for c in q] == sorted(sum(c.values()) for c in q) and sum(q[-1].values()) == 240
try:
    EncounterStates().apply({"encounter_id": 1, "from_status": None, "to_status": "Closed", "changed_at": "x"})
    raise AssertionError("illegal move accepted")
except ValueError as err:
    assert "1" in str(err)
```""")
def _():
    from collections import Counter
    from amerimed_full import ENCOUNTER_STATUS_HISTORY, ENCOUNTERS

    LEGAL = {None: "Pending", "Pending": "Open", "Open": "Closed"}

    def events(until=None):
        for row in sorted(ENCOUNTER_STATUS_HISTORY, key=lambda h: (h["changed_at"], h["status_history_id"])):
            if until is not None and row["changed_at"] > until:
                return
            yield row

    class EncounterStates:
        def __init__(self):
            self.state = {}

        def apply(self, ev):
            eid = ev["encounter_id"]
            current = self.state.get(eid)
            if ev["from_status"] != current or LEGAL.get(current) != ev["to_status"]:
                raise ValueError(f"encounter {eid}: illegal move {current} -> {ev['to_status']}")
            self.state[eid] = ev["to_status"]

        def counts(self):
            return Counter(self.state.values())

        @classmethod
        def as_of(cls, timestamp):
            s = cls()
            for ev in events(until=timestamp):
                s.apply(ev)
            return s.counts()

    s = EncounterStates()
    for ev in events():
        s.apply(ev)
    q = [EncounterStates.as_of(f"2024-{m}-{d}T23:59:59") for m, d in (("03", 31), ("06", 30), ("09", 30), ("12", 31))]
    for label, c in zip(("Q1", "Q2", "Q3", "Q4"), q):
        print(label, dict(sorted(c.items())))

    assert s.counts() == Counter({"Closed": 204, "Open": 24, "Pending": 12})
    assert all(s.state[e["encounter_id"]] == e["status"] for e in ENCOUNTERS)
    assert [sum(c.values()) for c in q] == sorted(sum(c.values()) for c in q) and sum(q[-1].values()) == 240
    try:
        EncounterStates().apply({"encounter_id": 1, "from_status": None, "to_status": "Closed", "changed_at": "x"})
        raise AssertionError("illegal move accepted")
    except ValueError as err:
        assert "1" in str(err)
    print("all checks passed")
