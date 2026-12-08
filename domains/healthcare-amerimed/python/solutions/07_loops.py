import sys; sys.path.insert(0, __file__.rsplit("solutions", 1)[0])  # noqa: E702
from bank import Topic, B, I, A, E

T = Topic("LOOP", "07 · Iterative Loops", "python-core-language/iterative-loops",
          "Subtopics: for loops, while loops, nested loops, looping through range, break, continue, pass, looping through "
          "dictionaries and looping with an index.")

# ---------------- Beginner ----------------
@T.q(B, "for loop", """
Loop over `["ICU", "ER", "Pediatrics", "Oncology"]` and print each ward.""")
def _():
    for ward in ["ICU", "ER", "Pediatrics", "Oncology"]:
        print(ward)

@T.q(B, "for loop", """
Loop over `PROVIDERS` and print `name - specialty` for each.""")
def _():
    from amerimed import PROVIDERS
    for p in PROVIDERS:
        print(p["name"], "-", p["specialty"])

@T.q(B, "Looping through range", """
Print room numbers 101 to 110 using `range`.""")
def _():
    for room in range(101, 111):
        print(room, end=" ")
    print()

@T.q(B, "Looping through range", """
Print medication times every 6 hours over a day starting at 0 (`0, 6, 12, 18`) using `range` with a step.""")
def _():
    print(list(range(0, 24, 6)))

@T.q(B, "while loop", """
A patient has 5 doses left. Use a `while` loop to print `Dose taken, N left` until no doses remain.""")
def _():
    doses = 5
    while doses > 0:
        doses -= 1
        print(f"Dose taken, {doses} left")

@T.q(B, "while loop", """
A waiting room has 12 patients and 3 are seen every 15 minutes. Use `while` to count how many minutes until it is empty.""")
def _():
    waiting, minutes = 12, 0
    while waiting > 0:
        waiting -= 3
        minutes += 15
    print(minutes)

@T.q(B, "break", """
Loop through `PATIENTS` and stop (`break`) when you find the first patient from `"CA"`. Print that name.""")
def _():
    from amerimed import PATIENTS
    for p in PATIENTS:
        if p["state"] == "CA":
            print(p["name"])
            break

@T.q(B, "continue", """
Print all encounter ids from `ENCOUNTERS` except those with status `"Open"` (use `continue`).""")
def _():
    from amerimed import ENCOUNTERS
    for e in ENCOUNTERS:
        if e["status"] == "Open":
            continue
        print(e["encounter_id"])

@T.q(B, "pass", """
Write a loop over the claims where Denied claims are "not implemented yet": use `pass` for them and print the others.""")
def _():
    from amerimed import CLAIMS
    for c in CLAIMS:
        if c["status"] == "Denied":
            pass  # TODO: appeals workflow
        else:
            print(c["claim_id"], c["status"])

@T.q(B, "Looping through dictionary", """
Loop through `ICD10_CODES` with `.items()` and print `code: description`.""")
def _():
    from amerimed import ICD10_CODES
    for code, desc in ICD10_CODES.items():
        print(f"{code}: {desc}")

@T.q(B, "Looping through index", """
Print a numbered list of patient names starting at 1 using `enumerate(..., start=1)`.""")
def _():
    from amerimed import PATIENTS
    for i, p in enumerate(PATIENTS, start=1):
        print(i, p["name"])

@T.q(B, "for loop", """
Sum all the `billed` amounts in `CLAIMS` with a `for` loop and an accumulator variable (no `sum()`).""")
def _():
    from amerimed import CLAIMS
    total = 0
    for c in CLAIMS:
        total += c["billed"]
    print(total)

@T.q(B, "for loop", """
Loop over the characters of the claim id `"C-5003"` and print only the digits.""")
def _():
    for ch in "C-5003":
        if ch.isdigit():
            print(ch, end="")
    print()

@T.q(B, "Nested loops", """
Print a schedule grid: for each day in `["Mon", "Tue"]` and each slot in `["09:00", "11:00", "14:00"]` print `day slot`.""")
def _():
    for day in ["Mon", "Tue"]:
        for slot in ["09:00", "11:00", "14:00"]:
            print(day, slot)

@T.q(B, "Looping through range", """
Count down from 10 to 1 using `range(10, 0, -1)` and then print `Surgery starts`.""")
def _():
    for n in range(10, 0, -1):
        print(n, end=" ")
    print("\nSurgery starts")

# ---------------- Intermediate ----------------
@T.q(I, "for loop", """
Find the maximum and minimum encounter charge with a single loop (skip None, no `max/min`). Print the encounter ids too.""")
def _():
    from amerimed import ENCOUNTERS
    hi = lo = None
    for e in ENCOUNTERS:
        if e["charge"] is None:
            continue
        if hi is None or e["charge"] > hi["charge"]:
            hi = e
        if lo is None or e["charge"] < lo["charge"]:
            lo = e
    print(hi["encounter_id"], hi["charge"], lo["encounter_id"], lo["charge"])

@T.q(I, "Looping through dictionary", """
Count encounters per patient into a dict with a loop, then loop over the dict sorted by count (descending) and print it.""")
def _():
    from amerimed import ENCOUNTERS
    counts = {}
    for e in ENCOUNTERS:
        counts[e["patient_id"]] = counts.get(e["patient_id"], 0) + 1
    for pid, n in sorted(counts.items(), key=lambda kv: kv[1], reverse=True):
        print(pid, n)

@T.q(I, "while loop", """
Simulate an IV drip: 1000 ml bag, 125 ml/hour. Loop hour by hour printing remaining volume; alert when below 250 ml and stop
when empty.""")
def _():
    volume, hour = 1000, 0
    while volume > 0:
        hour += 1
        volume -= 125
        alert = "  <- replace soon" if 0 < volume < 250 else ""
        print(f"hour {hour}: {volume} ml{alert}")
    print("bag empty")

@T.q(I, "Nested loops", """
Join `ENCOUNTERS` and `PROVIDERS` with nested loops (no dicts) and print `encounter_id provider_name`.""")
def _():
    from amerimed import ENCOUNTERS, PROVIDERS
    for e in ENCOUNTERS:
        for p in PROVIDERS:
            if p["provider_id"] == e["provider_id"]:
                print(e["encounter_id"], p["name"])
                break

@T.q(I, "for-else", """
Use `for ... else`: search `PATIENTS` for patient id 999; if not found (loop ends without `break`) print `Not found`. Do the
same for 105.""")
def _():
    from amerimed import PATIENTS
    for target in (999, 105):
        for p in PATIENTS:
            if p["patient_id"] == target:
                print(target, "found:", p["name"])
                break
        else:
            print(target, "Not found")

@T.q(I, "Looping through index", """
Loop through `VITALS` with `enumerate` and print readings where systolic increased compared with the previous row of the
same patient. Use the index to look back.""")
def _():
    from amerimed import VITALS
    for i, v in enumerate(VITALS):
        for j in range(i - 1, -1, -1):
            prev = VITALS[j]
            if prev["patient_id"] == v["patient_id"]:
                if v["systolic"] > prev["systolic"]:
                    print(v["patient_id"], prev["systolic"], "->", v["systolic"])
                break

@T.q(I, "zip", """
Loop over two parallel lists at the same time with `zip`: `drugs = ["Metformin", "Lisinopril", "Warfarin"]` and
`doses = [500, 10, 5]`. Print `drug: dose mg`.""")
def _():
    drugs = ["Metformin", "Lisinopril", "Warfarin"]
    doses = [500, 10, 5]
    for d, mg in zip(drugs, doses):
        print(f"{d}: {mg} mg")

@T.q(I, "while loop", """
Validate input in a loop: given the simulated entries `["abc", "-3", "250", "72"]`, keep reading (with `input()`) until a
heart rate between 30 and 220 is entered. Print each rejection reason.""", inputs=["abc", "-3", "250", "72"])
def _():
    while True:
        raw = input("Heart rate: ")
        if not raw.lstrip("-").isdigit():
            print("  not a number")
            continue
        hr = int(raw)
        if 30 <= hr <= 220:
            break
        print("  out of range")
    print("accepted", hr)

@T.q(I, "Nested loops", """
Print a multiplication-style dosage table: rows are weights 50-90 kg (step 10), columns are mg/kg doses 5, 10, 15;
each cell is the total mg.""")
def _():
    doses = [5, 10, 15]
    print("kg  " + "".join(f"{d:>7}" for d in doses))
    for kg in range(50, 91, 10):
        row = f"{kg:<4}"
        for d in doses:
            row += f"{kg * d:>7}"
        print(row)

@T.q(I, "continue", """
Process `INTAKE_LINES`: skip blank or malformed lines (`continue`), stop processing at a line equal to `"END"` (`break`),
and count good lines. Append `"END"` and an extra line to a copy of the list to test.""")
def _():
    from amerimed import INTAKE_LINES
    good = 0
    for line in INTAKE_LINES + ["END", "105 | Emily Davis | 2001-09-14 | TX"]:
        if line.strip() == "END":
            break
        if line.count("|") != 3:
            print("skip:", line)
            continue
        good += 1
    print("good lines:", good)

@T.q(I, "Looping through dictionary", """
Build a nested dict `{payer: {"billed": x, "paid": y}}` from CLAIMS with a loop, then loop over it to print each payer's
collection rate.""")
def _():
    from amerimed import CLAIMS
    totals = {}
    for c in CLAIMS:
        t = totals.setdefault(c["payer"], {"billed": 0, "paid": 0})
        t["billed"] += c["billed"]
        t["paid"] += c["paid"]
    for payer, t in totals.items():
        print(f"{payer:9} {t['paid'] / t['billed']:.1%}")

@T.q(I, "Looping through range", """
Use `range(len(...))` to compare each encounter with the next one and print the number of days between consecutive
encounters (ENCOUNTERS is sorted by date).""")
def _():
    from datetime import date
    from amerimed import ENCOUNTERS
    for i in range(len(ENCOUNTERS) - 1):
        d1 = date.fromisoformat(ENCOUNTERS[i]["date"])
        d2 = date.fromisoformat(ENCOUNTERS[i + 1]["date"])
        print(ENCOUNTERS[i]["encounter_id"], "->", ENCOUNTERS[i + 1]["encounter_id"], (d2 - d1).days, "days")

@T.q(I, "Nested loops", """
Find all pairs of patients living in the same state (each pair once) with nested `range` loops.""")
def _():
    from amerimed import PATIENTS
    for i in range(len(PATIENTS)):
        for j in range(i + 1, len(PATIENTS)):
            if PATIENTS[i]["state"] == PATIENTS[j]["state"]:
                print(PATIENTS[i]["state"], PATIENTS[i]["name"], "&", PATIENTS[j]["name"])

@T.q(I, "for loop", """
Compute a running total of charges by date (cumulative revenue) and print each date with its cumulative total (None = 0).""")
def _():
    from amerimed import ENCOUNTERS
    running = 0
    for e in ENCOUNTERS:
        running += e["charge"] or 0
        print(e["date"], f"{running:>10,.2f}")

@T.q(I, "while loop", """
Use a while loop to find how many months it takes to pay off a $2,100 bill with $150 monthly payments and 1% monthly
interest on the remaining balance. Print the months and total paid.""")
def _():
    balance, months, paid = 2100.0, 0, 0.0
    while balance > 0:
        balance *= 1.01
        pay = min(150, balance)
        balance -= pay
        paid += pay
        months += 1
    print(months, round(paid, 2))

# ---------------- Advanced ----------------
@T.q(A, "Nested loops", """
Build an appointment scheduler: providers 1-4, slots 09:00-12:00 every 30 min. Book a list of requests
`(patient_id, provider_id, preferred_slot)`; if the slot is taken, give the next free slot that day for that provider, or
report `no slot`. Print the final schedule.""")
def _():
    slots = [f"{h:02d}:{m:02d}" for h in range(9, 12) for m in (0, 30)]
    booked = {pid: {} for pid in range(1, 5)}
    requests = [(101, 1, "09:00"), (102, 1, "09:00"), (103, 1, "09:00"), (104, 2, "11:30"), (105, 2, "11:30"),
                (106, 1, "11:30"), (107, 1, "11:30")]
    for patient, prov, pref in requests:
        for s in slots[slots.index(pref):]:
            if s not in booked[prov]:
                booked[prov][s] = patient
                print(patient, "-> provider", prov, s)
                break
        else:
            print(patient, "-> provider", prov, "no slot")
    print({p: dict(sorted(b.items())) for p, b in booked.items() if b})

@T.q(A, "while loop", """
Simulate an ER queue minute by minute for 60 minutes: arrivals given as `{minute: [(patient, esi)]}`, 2 doctors, each visit
takes `esi * 10` minutes; lower ESI is seen first, ties by arrival. Print when each patient starts and finishes.""")
def _():
    import heapq
    arrivals = {0: [("A", 3), ("B", 2)], 5: [("C", 1)], 8: [("D", 4)], 12: [("E", 2)]}
    queue, busy, seq = [], [], 0  # busy: list of (finish_minute, patient)
    for minute in range(61):
        for p, esi in arrivals.get(minute, []):
            heapq.heappush(queue, (esi, seq, p))
            seq += 1
        for f, p in [b for b in busy if b[0] == minute]:
            busy.remove((f, p))
            print(f"{minute:>3} {p} finished")
        while queue and len(busy) < 2:
            esi, _, p = heapq.heappop(queue)
            busy.append((minute + esi * 10, p))
            print(f"{minute:>3} {p} starts (ESI {esi})")
    print("still waiting:", [p for *_, p in queue])

@T.q(A, "Looping through dictionary", """
Detect dictionary-changed-during-iteration errors: try to delete Denied claims from a dict while iterating it (catch the
RuntimeError), then show two correct ways (iterate over `list(d)` and build a new dict).""")
def _():
    from amerimed import CLAIMS
    claims = {c["claim_id"]: c for c in CLAIMS}
    try:
        for cid, c in claims.items():
            if c["status"] == "Denied":
                del claims[cid]
    except RuntimeError as e:
        print("RuntimeError:", e)
    claims = {c["claim_id"]: c for c in CLAIMS}
    for cid in list(claims):
        if claims[cid]["status"] == "Denied":
            del claims[cid]
    print(sorted(claims))
    print(sorted({k: v for k, v in {c["claim_id"]: c for c in CLAIMS}.items() if v["status"] != "Denied"}))

@T.q(A, "Nested loops", """
Break out of two nested loops cleanly: search a 2-D bed map `[["101A","free"],...]` organised by floor for the first free
ICU bed. Show three techniques: a flag variable, a function with `return`, and `for/else` + `continue/break`.""")
def _():
    floors = {"1": [("101A", "occupied"), ("101B", "occupied")], "2": [("201A", "occupied"), ("201B", "free")],
              "3": [("301A", "free")]}
    found = None
    for floor, beds in floors.items():
        for bed, state in beds:
            if state == "free":
                found = bed
                break
        if found:
            break
    print("flag:", found)

    def first_free():
        for beds in floors.values():
            for bed, state in beds:
                if state == "free":
                    return bed

    print("return:", first_free())
    for beds in floors.values():
        for bed, state in beds:
            if state == "free":
                break
        else:
            continue
        break
    print("for/else:", bed)

@T.q(A, "while loop", """
Implement binary search with a `while` loop on the sorted list of all encounter charges (None removed) to find whether
2100.0 and 999.0 exist. Print the number of iterations used.""")
def _():
    from amerimed import ENCOUNTERS
    charges = sorted(e["charge"] for e in ENCOUNTERS if e["charge"] is not None)

    def search(target):
        lo, hi, steps = 0, len(charges) - 1, 0
        while lo <= hi:
            steps += 1
            mid = (lo + hi) // 2
            if charges[mid] == target:
                return mid, steps
            if charges[mid] < target:
                lo = mid + 1
            else:
                hi = mid - 1
        return -1, steps

    print(charges)
    print(search(2100.0), search(999.0))

@T.q(A, "for loop", """
Group consecutive vitals readings of the same patient (VITALS is in date order, not patient order) using
`itertools.groupby` after sorting by patient. Print each patient with their systolic trend as `128 -> 135`.""")
def _():
    from itertools import groupby
    from amerimed import VITALS
    rows = sorted(VITALS, key=lambda v: (v["patient_id"], v["date"]))
    for pid, group in groupby(rows, key=lambda v: v["patient_id"]):
        print(pid, " -> ".join(str(v["systolic"]) for v in group))

@T.q(A, "Looping through range", """
Generate a 4-week medication calendar starting 2024-03-04 (Monday) for a drug taken every other day, as a printed grid with
Mon-Sun columns where dose days are `X` and others `.`.""")
def _():
    from datetime import date, timedelta
    start = date(2024, 3, 4)
    print("week of  " + " ".join(["Mo", "Tu", "We", "Th", "Fr", "Sa", "Su"]))
    for week in range(4):
        cells = []
        for day in range(7):
            n = week * 7 + day
            cells.append(" X" if n % 2 == 0 else " .")
        print(f"{start + timedelta(weeks=week):%Y-%m-%d}", " ".join(cells))

@T.q(A, "Nested loops", """
Compute a "co-prescription" matrix: for every pair of drugs, how many patients take both. Print the matrix with drug names as
row/column labels (use nested loops over a sorted drug list).""")
def _():
    from amerimed import PRESCRIPTIONS
    by_pid = {}
    for r in PRESCRIPTIONS:
        by_pid.setdefault(r["patient_id"], set()).add(r["drug"])
    drugs = sorted({r["drug"] for r in PRESCRIPTIONS})
    short = [d[:5] for d in drugs]
    print(" " * 13 + " ".join(f"{s:>5}" for s in short))
    for a in drugs:
        row = []
        for b in drugs:
            row.append(sum(1 for ds in by_pid.values() if a in ds and b in ds))
        print(f"{a:<13}" + " ".join(f"{n:>5}" for n in row))

@T.q(A, "while loop", """
Retry with exponential backoff: simulate a claims API that fails the first 3 calls (use an iterator of results). Loop with
`while`, doubling the wait (0.1, 0.2, 0.4 ... simulated, no real sleep) up to 5 attempts. Print the attempt log.""")
def _():
    responses = iter(["timeout", "timeout", "503", "200 OK", "200 OK"])
    attempt, wait = 0, 0.1
    while attempt < 5:
        attempt += 1
        result = next(responses)
        print(f"attempt {attempt}: {result}")
        if result.startswith("200"):
            break
        print(f"  waiting {wait:.1f}s")
        wait *= 2
    else:
        print("gave up")

@T.q(A, "Looping through index", """
Find the longest streak of consecutive months with at least one Emergency encounter, and the 3-encounter moving average
of charges (ignore None by using the last known value). Use index-based loops.""")
def _():
    from amerimed import ENCOUNTERS
    months = sorted({e["date"][:7] for e in ENCOUNTERS})
    er = {e["date"][:7] for e in ENCOUNTERS if e["type"] == "Emergency"}
    best = cur = 0
    for i in range(len(months)):
        cur = cur + 1 if months[i] in er else 0
        best = max(best, cur)
    print("longest ER month streak:", best)
    charges, last = [], 0
    for e in ENCOUNTERS:
        last = e["charge"] if e["charge"] is not None else last
        charges.append(last)
    print([round(sum(charges[i - 2:i + 1]) / 3, 1) for i in range(2, len(charges))])

@T.q(A, "for loop", """
Write a loop-based "pivot": print a table with patients as rows and encounter types as columns, each cell the total
charge (None = 0). Include row and column totals.""")
def _():
    from amerimed import ENCOUNTERS
    types = ["Outpatient", "Inpatient", "Emergency"]
    table = {}
    for e in ENCOUNTERS:
        row = table.setdefault(e["patient_id"], dict.fromkeys(types, 0.0))
        row[e["type"]] += e["charge"] or 0
    print(f"{'pid':<5}" + "".join(f"{t:>12}" for t in types) + f"{'total':>12}")
    col = dict.fromkeys(types, 0.0)
    for pid in sorted(table):
        for t in types:
            col[t] += table[pid][t]
        print(f"{pid:<5}" + "".join(f"{table[pid][t]:>12.2f}" for t in types) + f"{sum(table[pid].values()):>12.2f}")
    print(f"{'all':<5}" + "".join(f"{col[t]:>12.2f}" for t in types) + f"{sum(col.values()):>12.2f}")

@T.q(A, "while loop", """
Process a work queue where items can create new work: start with claims needing review; a Denied claim generates an
"appeal" task, an appeal generates a "letter" task. Use `collections.deque` and `while queue:`; print the processing order.""")
def _():
    from collections import deque
    from amerimed import CLAIMS
    queue = deque(("review", c["claim_id"], c["status"]) for c in CLAIMS[:4])
    while queue:
        task, cid, status = queue.popleft()
        print(task, cid)
        if task == "review" and status == "Denied":
            queue.append(("appeal", cid, status))
        elif task == "appeal":
            queue.append(("letter", cid, status))

@T.q(A, "for loop", """
Use `itertools.product`, `combinations` and `permutations` to (a) list all provider/day combinations for Mon-Wed,
(b) count possible 2-nurse teams from 5 nurses, (c) count ordered 3-step rounds through ICU, ER, Ward, Lab.""")
def _():
    from itertools import combinations, permutations, product
    from amerimed import PROVIDERS
    combos = list(product([p["provider_id"] for p in PROVIDERS], ["Mon", "Tue", "Wed"]))
    print(len(combos), combos[:4])
    print(len(list(combinations(["Ana", "Ben", "Cara", "Dev", "Eli"], 2))))
    print(len(list(permutations(["ICU", "ER", "Ward", "Lab"], 3))))

@T.q(A, "Nested loops", """
Detect overlapping shifts: given shifts `[(nurse, start_hour, end_hour)]` (end may be past midnight, e.g. 22 -> 6), print
every pair of shifts for the same nurse that overlap. Normalise overnight shifts by adding 24 to the end.""")
def _():
    shifts = [("Ana", 7, 15), ("Ana", 14, 22), ("Ben", 22, 6), ("Ben", 5, 13), ("Ana", 23, 7), ("Ben", 13, 21)]
    norm = [(n, s, e + 24 if e <= s else e) for n, s, e in shifts]
    for i in range(len(norm)):
        for j in range(i + 1, len(norm)):
            a, b = norm[i], norm[j]
            if a[0] == b[0] and a[1] < b[2] and b[1] < a[2]:
                print("overlap:", shifts[i], shifts[j])

@T.q(A, "pass", """
Explain `pass` vs `...` vs `continue`: write three loops over claims that differ only in those statements followed by a
print, and show that `pass`/`...` fall through to the print while `continue` skips it.""")
def _():
    from amerimed import CLAIMS
    for word in ("pass", "ellipsis", "continue"):
        printed = 0
        for c in CLAIMS:
            if c["status"] == "Denied":
                if word == "pass":
                    pass
                elif word == "ellipsis":
                    ...
                else:
                    continue
            printed += 1
        print(word, "printed", printed, "of", len(CLAIMS))


# ---------------- Expert ----------------
@T.q(E, "while loops", """
Simulate an ER waiting room minute by minute with a `while` loop. `simulate(arrivals, doctors)` takes a list of
`(arrival_minute, patient_id, treatment_minutes)` sorted by arrival and a number of doctors. Each minute: free doctors
whose patient is done, then admit waiting patients in arrival order. Return `{patient_id: wait_minutes}` and the
minute the last patient leaves. The loop must stop as soon as everyone is treated.

Acceptance checks:

```python
arrivals = [(0, 101, 30), (5, 102, 10), (6, 103, 20), (10, 104, 5), (40, 105, 5)]
waits, end = simulate(arrivals, 2)
assert waits == {101: 0, 102: 0, 103: 9, 104: 20, 105: 0} and end == 45
waits1, end1 = simulate(arrivals, 1)
assert waits1 == {101: 0, 102: 25, 103: 34, 104: 50, 105: 25} and end1 == 70
assert simulate([], 3) == ({}, 0)
```""")
def _():
    def simulate(arrivals, doctors):
        minute, nxt, waiting, busy, waits = 0, 0, [], [], {}  # busy: list of finish minutes
        end = 0
        while nxt < len(arrivals) or waiting or busy:
            busy = [f for f in busy if f > minute]
            while nxt < len(arrivals) and arrivals[nxt][0] <= minute:
                waiting.append(arrivals[nxt])
                nxt += 1
            while waiting and len(busy) < doctors:
                arrived, pid, treat = waiting.pop(0)
                waits[pid] = minute - arrived
                busy.append(minute + treat)
                end = max(end, minute + treat)
            if not busy and not waiting and nxt == len(arrivals):
                break
            minute += 1
        return waits, end

    arrivals = [(0, 101, 30), (5, 102, 10), (6, 103, 20), (10, 104, 5), (40, 105, 5)]
    waits, end = simulate(arrivals, 2)
    print(waits, end)
    assert waits == {101: 0, 102: 0, 103: 9, 104: 20, 105: 0} and end == 45
    waits1, end1 = simulate(arrivals, 1)
    print(waits1, end1)
    assert waits1 == {101: 0, 102: 25, 103: 34, 104: 50, 105: 25} and end1 == 70
    assert simulate([], 3) == ({}, 0)


@T.q(E, "Nested loops with break and else", """
Assign each PRESCRIPTIONS row a pharmacist. Pharmacists `{"Ann": 3, "Ben": 2, "Cy": 2}` can each take that many
prescriptions, and nobody may verify a drug on their own `conflicts` list (`{"Ann": {"Warfarin"}, "Ben": {"Lisinopril"}}`).
Use nested `for` loops with `break` and a `for ... else` to report prescriptions nobody can take.
Assign greedily in rx order, trying pharmacists in the given order.

Acceptance checks:

```python
from amerimed import PRESCRIPTIONS
plan, unassigned = assign(PRESCRIPTIONS, {"Ann": 3, "Ben": 2, "Cy": 2}, {"Ann": {"Warfarin"}, "Ben": {"Lisinopril"}})
assert plan == {9001: "Ann", 9002: "Ann", 9003: "Ann", 9004: "Ben", 9005: "Ben", 9006: "Cy", 9007: "Cy"}
assert unassigned == []
plan2, un2 = assign(PRESCRIPTIONS, {"Ann": 1, "Ben": 5}, {"Ben": {"Lisinopril", "Warfarin"}})
assert un2 == [9003, 9005, 9007]
```""")
def _():
    from amerimed import PRESCRIPTIONS

    def assign(rxs, capacity, conflicts):
        left = dict(capacity)
        plan, unassigned = {}, []
        for rx in rxs:
            for name in left:
                if left[name] > 0 and rx["drug"] not in conflicts.get(name, set()):
                    plan[rx["rx_id"]] = name
                    left[name] -= 1
                    break
            else:  # no break: nobody could take it
                unassigned.append(rx["rx_id"])
        return plan, unassigned

    plan, unassigned = assign(PRESCRIPTIONS, {"Ann": 3, "Ben": 2, "Cy": 2}, {"Ann": {"Warfarin"}, "Ben": {"Lisinopril"}})
    print(plan, unassigned)
    assert plan == {9001: "Ann", 9002: "Ann", 9003: "Ann", 9004: "Ben", 9005: "Ben", 9006: "Cy", 9007: "Cy"}
    assert unassigned == []
    plan2, un2 = assign(PRESCRIPTIONS, {"Ann": 1, "Ben": 5}, {"Ben": {"Lisinopril", "Warfarin"}})
    print(plan2, un2)
    assert un2 == [9003, 9005, 9007]


@T.q(E, "Looping through dictionaries", """
Write `group_totals(rows, keys, value)` that groups any list of dicts by one **or more** key fields and totals a value
field, skipping `None` values but still counting the row. Return a dict `{group_tuple: {"rows": n, "total": t}}`
with groups sorted by key. Do it with plain loops (no `itertools.groupby`, no pandas). Then group ENCOUNTERS by
`(type, status)`.

Acceptance checks:

```python
from amerimed import ENCOUNTERS, CLAIMS
g = group_totals(ENCOUNTERS, ["type", "status"], "charge")
assert list(g)[0] == ("Emergency", "Closed")
assert g[("Outpatient", "Open")] == {"rows": 2, "total": 210.0}
assert g[("Inpatient", "Closed")] == {"rows": 1, "total": 5400.0}
assert sum(v["rows"] for v in g.values()) == 10
assert group_totals(CLAIMS, ["status"], "paid")[("Denied",)] == {"rows": 2, "total": 0.0}
```""")
def _():
    from amerimed import ENCOUNTERS, CLAIMS

    def group_totals(rows, keys, value):
        groups = {}
        for row in rows:
            key = tuple(row[k] for k in keys)
            if key not in groups:
                groups[key] = {"rows": 0, "total": 0.0}
            groups[key]["rows"] += 1
            if row[value] is not None:
                groups[key]["total"] += row[value]
        return {k: groups[k] for k in sorted(groups)}

    g = group_totals(ENCOUNTERS, ["type", "status"], "charge")
    for k, v in g.items():
        print(k, v)
    assert list(g)[0] == ("Emergency", "Closed")
    assert g[("Outpatient", "Open")] == {"rows": 2, "total": 210.0}
    assert g[("Inpatient", "Closed")] == {"rows": 1, "total": 5400.0}
    assert sum(v["rows"] for v in g.values()) == 10
    assert group_totals(CLAIMS, ["status"], "paid")[("Denied",)] == {"rows": 2, "total": 0.0}


@T.q(E, "Looping with an index", """
Find "readmission" pairs: a patient whose next encounter starts within `days` days of the previous one.
Write `readmissions(encounters, days)` that sorts by patient then date, loops once with `enumerate` (comparing item `i`
to item `i - 1`), and returns `(patient_id, first_encounter, second_encounter, gap_days)` tuples. Also return the
longest streak of consecutive encounters for one patient that are each within `days` of the previous.

Acceptance checks:

```python
from amerimed import ENCOUNTERS
pairs, streak = readmissions(ENCOUNTERS, 30)
assert pairs == [(101, 1001, 1004, 28)]
pairs60, streak60 = readmissions(ENCOUNTERS, 70)
assert pairs60 == [(101, 1001, 1004, 28), (102, 1002, 1009, 69), (103, 1003, 1010, 70)]
assert streak == (101, 2)
extra = ENCOUNTERS + [{"encounter_id": 1011, "patient_id": 101, "date": "2024-02-20"}]
assert readmissions(extra, 30)[1] == (101, 3)
```""")
def _():
    from datetime import date
    from amerimed import ENCOUNTERS

    def readmissions(encounters, days):
        rows = sorted(encounters, key=lambda e: (e["patient_id"], e["date"]))
        pairs, best, run = [], (None, 0), 1
        for i, e in enumerate(rows):
            if i == 0:
                continue
            prev = rows[i - 1]
            gap = (date.fromisoformat(e["date"]) - date.fromisoformat(prev["date"])).days
            if prev["patient_id"] == e["patient_id"] and gap <= days:
                pairs.append((e["patient_id"], prev["encounter_id"], e["encounter_id"], gap))
                run += 1
                if run > best[1]:
                    best = (e["patient_id"], run)
            else:
                run = 1
        return pairs, best

    pairs, streak = readmissions(ENCOUNTERS, 30)
    pairs60, streak60 = readmissions(ENCOUNTERS, 70)
    print(pairs, streak)
    print(pairs60, streak60)
    assert pairs == [(101, 1001, 1004, 28)]
    assert pairs60 == [(101, 1001, 1004, 28), (102, 1002, 1009, 69), (103, 1003, 1010, 70)]
    assert streak == (101, 2)
    extra = ENCOUNTERS + [{"encounter_id": 1011, "patient_id": 101, "date": "2024-02-20"}]
    assert readmissions(extra, 30)[1] == (101, 3)


@T.q(E, "for loops, continue and pass", """
Write `reconcile(encounters, claims)` that loops over encounters once and builds a reconciliation report with a
`continue` for each case that is fully handled. Categories: `unbilled` (no claim; open encounters with no charge go
to `not_ready` instead), `short_paid` (paid claim where paid < 75% of billed), `denied`, `pending`, and `ok`.
Return `{category: [encounter_id, ...]}` with every encounter in exactly one category.

Acceptance checks:

```python
from amerimed import ENCOUNTERS, CLAIMS
r = reconcile(ENCOUNTERS, CLAIMS)
assert r == {"not_ready": [1010], "unbilled": [1008], "short_paid": [], "denied": [1003, 1009],
             "pending": [1005], "ok": [1001, 1002, 1004, 1006, 1007]}
assert sorted(sum(r.values(), [])) == sorted(e["encounter_id"] for e in ENCOUNTERS)
r2 = reconcile(ENCOUNTERS, [{**CLAIMS[0], "paid": 100.0}])
assert r2["short_paid"] == [1001]
```""")
def _():
    from amerimed import ENCOUNTERS, CLAIMS

    def reconcile(encounters, claims):
        by_enc = {c["encounter_id"]: c for c in claims}
        report = {k: [] for k in ("not_ready", "unbilled", "short_paid", "denied", "pending", "ok")}
        for e in encounters:
            eid, claim = e["encounter_id"], by_enc.get(e["encounter_id"])
            if claim is None:
                report["not_ready" if e["status"] == "Open" and e["charge"] is None else "unbilled"].append(eid)
                continue
            if claim["status"] == "Denied":
                report["denied"].append(eid)
                continue
            if claim["status"] == "Pending":
                report["pending"].append(eid)
                continue
            if claim["paid"] < 0.75 * claim["billed"]:
                report["short_paid"].append(eid)
                continue
            report["ok"].append(eid)
        return report

    r = reconcile(ENCOUNTERS, CLAIMS)
    print(r)
    assert r == {"not_ready": [1010], "unbilled": [1008], "short_paid": [], "denied": [1003, 1009],
                 "pending": [1005], "ok": [1001, 1002, 1004, 1006, 1007]}
    assert sorted(sum(r.values(), [])) == sorted(e["encounter_id"] for e in ENCOUNTERS)
    r2 = reconcile(ENCOUNTERS, [{**CLAIMS[0], "paid": 100.0}])
    assert r2["short_paid"] == [1001]
