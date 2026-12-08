import sys; sys.path.insert(0, __file__.rsplit("solutions", 1)[0])  # noqa: E702
from bank import Topic, B, I, A, E

T = Topic("LIST", "08 · Python Lists", "python-core-language/python-lists",
          "Subtopics: creation, accessing elements, nested lists, slicing, operations, methods, modification and comprehensions.")

# ---------------- Beginner ----------------
@T.q(B, "Creation", """
Create a list `wards = ["ICU", "ER", "Pediatrics"]`, an empty list `queue = []` and a list from `range(101, 106)`. Print all three.""")
def _():
    wards = ["ICU", "ER", "Pediatrics"]
    queue = []
    rooms = list(range(101, 106))
    print(wards, queue, rooms)

@T.q(B, "Accessing elements", """
From `drugs = ["Metformin", "Lisinopril", "Warfarin", "Ibuprofen"]` print the first, the last and the second-to-last drug.""")
def _():
    drugs = ["Metformin", "Lisinopril", "Warfarin", "Ibuprofen"]
    print(drugs[0], drugs[-1], drugs[-2])

@T.q(B, "Slicing", """
`temps = [98.6, 99.1, 101.3, 98.4, 98.9, 99.8]`. Print the first three, the last two and every second reading.""")
def _():
    temps = [98.6, 99.1, 101.3, 98.4, 98.9, 99.8]
    print(temps[:3], temps[-2:], temps[::2])

@T.q(B, "Methods", """
Start with `queue = ["101"]`. `append` `"102"`, `insert` `"100"` at position 0, `extend` with `["103", "104"]`. Print after each step.""")
def _():
    queue = ["101"]
    queue.append("102")
    print(queue)
    queue.insert(0, "100")
    print(queue)
    queue.extend(["103", "104"])
    print(queue)

@T.q(B, "Methods", """
From `queue = ["100", "101", "102", "103"]` remove `"101"` with `remove`, pop the last item and pop the first item. Print
what was popped and the final list.""")
def _():
    queue = ["100", "101", "102", "103"]
    queue.remove("101")
    last = queue.pop()
    first = queue.pop(0)
    print(last, first, queue)

@T.q(B, "Methods", """
Sort `charges = [180.0, 5400.0, 1250.5, 320.0]` ascending with `.sort()`, then descending with `sorted(..., reverse=True)`.""")
def _():
    charges = [180.0, 5400.0, 1250.5, 320.0]
    charges.sort()
    print(charges, sorted(charges, reverse=True))

@T.q(B, "Operations", """
Print `len`, `sum`, `min` and `max` of `[72, 88, 104, 70, 79]` (heart rates).""")
def _():
    hr = [72, 88, 104, 70, 79]
    print(len(hr), sum(hr), min(hr), max(hr))

@T.q(B, "Operations", """
Concatenate `morning = ["101", "102"]` and `evening = ["105"]` with `+`, and repeat `["--"]` 3 times with `*`.""")
def _():
    morning, evening = ["101", "102"], ["105"]
    print(morning + evening, ["--"] * 3)

@T.q(B, "Modification", """
Change the second drug in `["Metformin", "Lisinopril", "Warfarin"]` to `"Enalapril"` by index.""")
def _():
    drugs = ["Metformin", "Lisinopril", "Warfarin"]
    drugs[1] = "Enalapril"
    print(drugs)

@T.q(B, "Methods", """
Count how many times `"Lisinopril"` appears in the drug list built from `PRESCRIPTIONS` and find the index of the first `"Warfarin"`.""")
def _():
    from amerimed import PRESCRIPTIONS
    drugs = [r["drug"] for r in PRESCRIPTIONS]
    print(drugs.count("Lisinopril"), drugs.index("Warfarin"))

@T.q(B, "Nested lists", """
A bed map `beds = [["101A", "101B"], ["201A", "201B", "201C"]]`. Print the second floor's list, then bed `"201C"`.""")
def _():
    beds = [["101A", "101B"], ["201A", "201B", "201C"]]
    print(beds[1], beds[1][2])

@T.q(B, "Comprehensions", """
Build a list of all patient names from `PATIENTS` with a list comprehension.""")
def _():
    from amerimed import PATIENTS
    print([p["name"] for p in PATIENTS])

@T.q(B, "Comprehensions", """
Build a list of temperatures in Celsius from `[98.6, 101.3, 99.1]` (`(f - 32) * 5 / 9`, rounded to 1 decimal).""")
def _():
    print([round((f - 32) * 5 / 9, 1) for f in [98.6, 101.3, 99.1]])

@T.q(B, "Methods", """
Reverse `["Triage", "Exam", "Lab", "Discharge"]` in place with `.reverse()` and print it; then clear the list with `.clear()`.""")
def _():
    steps = ["Triage", "Exam", "Lab", "Discharge"]
    steps.reverse()
    print(steps)
    steps.clear()
    print(steps)

@T.q(B, "Operations", """
Check with `in` whether `"Warfarin"` is in the drug list from `PRESCRIPTIONS`, and whether `"Aspirin"` is not.""")
def _():
    from amerimed import PRESCRIPTIONS
    drugs = [r["drug"] for r in PRESCRIPTIONS]
    print("Warfarin" in drugs, "Aspirin" not in drugs)

# ---------------- Intermediate ----------------
@T.q(I, "Comprehensions", """
Using a comprehension with a condition, list encounter ids with charge above 1000 (skip None).""")
def _():
    from amerimed import ENCOUNTERS
    print([e["encounter_id"] for e in ENCOUNTERS if e["charge"] is not None and e["charge"] > 1000])

@T.q(I, "Methods", """
Sort `PATIENTS` by date of birth (oldest first) with `sorted(key=...)` and print `name dob`. Then sort by state, then name.""")
def _():
    from amerimed import PATIENTS
    for p in sorted(PATIENTS, key=lambda p: p["dob"]):
        print(p["name"], p["dob"])
    print([(p["state"], p["name"]) for p in sorted(PATIENTS, key=lambda p: (p["state"], p["name"]))])

@T.q(I, "Copying", """
Show the difference between `b = a`, `b = a.copy()` and `copy.deepcopy(a)` for `a = [["Latex"], ["Penicillin"]]` by
modifying `b` and printing `a` each time.""")
def _():
    import copy
    a = [["Latex"], ["Penicillin"]]
    b = a
    b.append(["Sulfa"])
    print(a)
    a = [["Latex"], ["Penicillin"]]
    b = a.copy()
    b[0].append("Nuts")
    print(a)
    a = [["Latex"], ["Penicillin"]]
    b = copy.deepcopy(a)
    b[0].append("Nuts")
    print(a)

@T.q(I, "Nested lists", """
Build a 2-D list (matrix) of systolic/diastolic pairs from `VITALS`, then compute the column averages with nested loops or `zip(*m)`.""")
def _():
    from amerimed import VITALS
    m = [[v["systolic"], v["diastolic"]] for v in VITALS]
    print([round(sum(col) / len(col), 1) for col in zip(*m)])

@T.q(I, "Slicing", """
Use slice assignment: in `steps = ["Triage", "Exam", "Discharge"]` insert `["Lab", "Imaging"]` before `"Discharge"` with
`steps[2:2] = ...`, then replace the first two items with `["Check-in"]`, and delete the last item with `del steps[-1:]`.""")
def _():
    steps = ["Triage", "Exam", "Discharge"]
    steps[2:2] = ["Lab", "Imaging"]
    print(steps)
    steps[0:2] = ["Check-in"]
    print(steps)
    del steps[-1:]
    print(steps)

@T.q(I, "Comprehensions", """
Flatten a nested list of diagnoses per encounter `[["I10"], ["E11.9", "I10"], [], ["R50.9"]]` into one list with a nested
comprehension, then remove duplicates while keeping order.""")
def _():
    nested = [["I10"], ["E11.9", "I10"], [], ["R50.9"]]
    flat = [code for codes in nested for code in codes]
    print(flat, list(dict.fromkeys(flat)))

@T.q(I, "Modification", """
Remove all None charges from a list of charges built from `ENCOUNTERS` in place (without creating a new list object). Show
the id stays the same. Hint: slice assignment `charges[:] = ...`.""")
def _():
    from amerimed import ENCOUNTERS
    charges = [e["charge"] for e in ENCOUNTERS]
    before = id(charges)
    charges[:] = [c for c in charges if c is not None]
    print(len(charges), id(charges) == before)

@T.q(I, "Operations", """
Use `zip` to build a list of `(name, insurance)` tuples from two lists, and `enumerate` to print them numbered.""")
def _():
    from amerimed import PATIENTS
    names = [p["name"] for p in PATIENTS]
    plans = [p["insurance"] for p in PATIENTS]
    for i, pair in enumerate(zip(names, plans), 1):
        print(i, pair)

@T.q(I, "Methods", """
Find the top 3 most expensive encounters (skip None) using `sorted` with a key and slicing, and print id and charge.""")
def _():
    from amerimed import ENCOUNTERS
    top = sorted((e for e in ENCOUNTERS if e["charge"] is not None), key=lambda e: e["charge"], reverse=True)[:3]
    print([(e["encounter_id"], e["charge"]) for e in top])

@T.q(I, "Accessing elements", """
Safely get an element by index: write `get(lst, i, default=None)` that returns the default instead of raising IndexError.
Test with indices 0, 10 and -1 on the wards list.""")
def _():
    def get(lst, i, default=None):
        try:
            return lst[i]
        except IndexError:
            return default

    wards = ["ICU", "ER"]
    print(get(wards, 0), get(wards, 10, "n/a"), get(wards, -1))

@T.q(I, "Comprehensions", """
Build a list of `"pid:drug"` strings for patients taking more than one drug, using comprehensions only.""")
def _():
    from amerimed import PRESCRIPTIONS
    pids = [r["patient_id"] for r in PRESCRIPTIONS]
    print([f"{r['patient_id']}:{r['drug']}" for r in PRESCRIPTIONS if pids.count(r["patient_id"]) > 1])

@T.q(I, "Operations", """
Split the list of encounters into chunks of 3 for batch processing and print each batch's ids.""")
def _():
    from amerimed import ENCOUNTERS
    ids = [e["encounter_id"] for e in ENCOUNTERS]
    print([ids[i:i + 3] for i in range(0, len(ids), 3)])

@T.q(I, "Methods", """
Use a list as a stack (`append`/`pop`) to undo chart edits: push three edits, undo two, print the remaining edits.""")
def _():
    history = []
    for edit in ["set BP 128/82", "add allergy Latex", "set weight 68.5"]:
        history.append(edit)
    print("undo:", history.pop())
    print("undo:", history.pop())
    print(history)

@T.q(I, "Nested lists", """
Transpose a weekly staffing matrix (rows = wards ICU/ER/Ward, columns = Mon-Fri nurse counts) so rows become days. Print it.""")
def _():
    staff = [[5, 5, 6, 5, 4], [8, 7, 7, 9, 10], [3, 3, 3, 4, 3]]
    print([list(day) for day in zip(*staff)])

@T.q(I, "Comprehensions", """
Create a list of `(patient_id, age_group)` using a conditional expression in a comprehension (age on 2024-01-01 from dob
year only: <18 child, <65 adult, else senior).""")
def _():
    from amerimed import PATIENTS
    print([(p["patient_id"], "child" if (a := 2024 - int(p["dob"][:4])) < 18 else "adult" if a < 65 else "senior")
           for p in PATIENTS])

# ---------------- Advanced ----------------
@T.q(A, "Methods", """
Keep a waiting list sorted by priority as items arrive using `bisect.insort` with a key (Python 3.10+). Insert
`(esi, arrival, patient)` tuples in random order and show the list stays sorted; then pop the most urgent.""")
def _():
    import bisect
    waiting = []
    for item in [(3, 1, "A"), (2, 2, "B"), (1, 3, "C"), (2, 4, "D"), (4, 5, "E")]:
        bisect.insort(waiting, item, key=lambda t: (t[0], t[1]))
        print([p for *_, p in waiting])
    print("next:", waiting.pop(0))

@T.q(A, "Modification", """
Explain why removing items while iterating a list skips elements: try to remove all Closed encounters from a list in a
`for` loop and show the wrong result. Then fix it three ways (iterate a copy, comprehension, iterate backwards by index).""")
def _():
    from amerimed import ENCOUNTERS
    statuses = [e["status"] for e in ENCOUNTERS]
    bad = statuses.copy()
    for s in bad:
        if s == "Closed":
            bad.remove(s)
    print("buggy:", bad)
    a = statuses.copy()
    for s in a[:]:
        if s == "Closed":
            a.remove(s)
    b = [s for s in statuses if s != "Closed"]
    c = statuses.copy()
    for i in range(len(c) - 1, -1, -1):
        if c[i] == "Closed":
            del c[i]
    print(a, b, c)

@T.q(A, "Comprehensions", """
Write `group_by(rows, key)` returning a list of `(key_value, [rows])` in first-seen order, using only lists (no dict).
Group ENCOUNTERS by type and print the counts. Then explain why a dict-based version is O(n) and the list version O(n·k).""")
def _():
    from amerimed import ENCOUNTERS

    def group_by(rows, key):
        groups = []
        for r in rows:
            for k, members in groups:
                if k == r[key]:
                    members.append(r)
                    break
            else:
                groups.append((r[key], [r]))
        return groups

    print([(k, len(v)) for k, v in group_by(ENCOUNTERS, "type")])
    # each row scans the k existing groups; a dict lookup is O(1) per row

@T.q(A, "Nested lists", """
Represent a hospital floor as a grid (`"."` free, `"#"` wall, `"B"` bed). Find the shortest path length from the nurse
station `S` to every bed using BFS over the 2-D list. Print each bed coordinate and distance.""")
def _():
    from collections import deque
    grid = ["S..#B",
            ".#..#",
            "...#B",
            "B#...",
            "...B."]
    rows, cols = len(grid), len(grid[0])
    start = next((r, c) for r in range(rows) for c in range(cols) if grid[r][c] == "S")
    dist = [[None] * cols for _ in range(rows)]
    dist[start[0]][start[1]] = 0
    q = deque([start])
    while q:
        r, c = q.popleft()
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] != "#" and dist[nr][nc] is None:
                dist[nr][nc] = dist[r][c] + 1
                q.append((nr, nc))
    print([((r, c), dist[r][c]) for r in range(rows) for c in range(cols) if grid[r][c] == "B"])

@T.q(A, "Methods", """
Merge two already-sorted lists of appointment times (`["08:00","09:30","13:00"]` and `["09:00","09:30","16:00"]`) into one
sorted list without calling `sort` (two-pointer merge), keeping duplicates. Compare with `heapq.merge`.""")
def _():
    import heapq
    a, b = ["08:00", "09:30", "13:00"], ["09:00", "09:30", "16:00"]
    i = j = 0
    out = []
    while i < len(a) and j < len(b):
        if a[i] <= b[j]:
            out.append(a[i])
            i += 1
        else:
            out.append(b[j])
            j += 1
    out += a[i:] + b[j:]
    print(out, out == list(heapq.merge(a, b)))

@T.q(A, "Comprehensions", """
Compute, with comprehensions only, a list of `(patient_name, total_billed, total_paid)` by joining PATIENTS ->
ENCOUNTERS -> CLAIMS. Patients with no claims should show 0. Sort by total_billed descending.""")
def _():
    from amerimed import CLAIMS, ENCOUNTERS, PATIENTS
    rows = [(p["name"],
             sum(c["billed"] for e in ENCOUNTERS if e["patient_id"] == p["patient_id"]
                 for c in CLAIMS if c["encounter_id"] == e["encounter_id"]),
             sum(c["paid"] for e in ENCOUNTERS if e["patient_id"] == p["patient_id"]
                 for c in CLAIMS if c["encounter_id"] == e["encounter_id"]))
            for p in PATIENTS]
    for r in sorted(rows, key=lambda r: r[1], reverse=True):
        print(r)

@T.q(A, "Operations", """
Implement a fixed-size rolling window of the last 3 heart-rate readings with a list (drop the oldest when full) and print
the rolling average after each reading. Then do the same with `collections.deque(maxlen=3)`.""")
def _():
    from collections import deque
    readings = [72, 88, 104, 70, 79, 96]
    window = []
    for r in readings:
        window.append(r)
        if len(window) > 3:
            window.pop(0)
        print(r, round(sum(window) / len(window), 1))
    d = deque(maxlen=3)  # the deque drops the oldest item by itself
    averages = []
    for r in readings:
        d.append(r)
        averages.append(round(sum(d) / len(d), 1))
    print(averages)

@T.q(A, "Slicing", """
Use a `slice` object to name and reuse field positions when parsing fixed-width records:
`"101Maria Lopez     19840312TX"` -> id (0:3), name (3:18), dob (18:26), state (26:28). Parse three records.""")
def _():
    ID, NAME, DOB, STATE = slice(0, 3), slice(3, 18), slice(18, 26), slice(26, 28)
    records = ["101Maria Lopez     19840312TX", "102James Carter    19591102NY", "103Aisha Khan      19920725IL"]
    for r in records:
        print(int(r[ID]), r[NAME].rstrip(), r[DOB], r[STATE])

@T.q(A, "Methods", """
Sort patients with a custom comparison using `functools.cmp_to_key`: Medicare first, then Medicaid, then others; within the
same group by age (oldest first); names as final tie-breaker.""")
def _():
    from functools import cmp_to_key
    from amerimed import PATIENTS
    order = {"Medicare": 0, "Medicaid": 1}

    def cmp(a, b):
        ka = (order.get(a["insurance"], 2), a["dob"], a["name"])
        kb = (order.get(b["insurance"], 2), b["dob"], b["name"])
        return (ka > kb) - (ka < kb)

    for p in sorted(PATIENTS, key=cmp_to_key(cmp)):
        print(p["insurance"], p["dob"], p["name"])

@T.q(A, "Comprehensions", """
Measure the speed of a list comprehension vs a `for` loop with `append` vs `map` + lambda for converting 100,000 °F values
to °C. Print which is fastest (timeit, 20 runs) and verify the results are equal.""")
def _():
    import timeit
    temps = [97 + (i % 50) / 10 for i in range(100_000)]

    def loop():
        out = []
        for f in temps:
            out.append((f - 32) * 5 / 9)
        return out

    def comp():
        return [(f - 32) * 5 / 9 for f in temps]

    def mapped():
        return list(map(lambda f: (f - 32) * 5 / 9, temps))

    t = {f.__name__: timeit.timeit(f, number=20) for f in (loop, comp, mapped)}
    print(loop() == comp() == mapped(), "fastest:", min(t, key=t.get))

@T.q(A, "Nested lists", """
Avoid the `[[0] * 3] * 3` aliasing bug when building a 3x3 bed-occupancy grid: show the bug, then build it correctly and mark
bed (1, 2) as occupied.""")
def _():
    bad = [[0] * 3] * 3
    bad[1][2] = 1
    print(bad)
    good = [[0] * 3 for _ in range(3)]
    good[1][2] = 1
    print(good)

@T.q(A, "Operations", """
Find patients that appear in ENCOUNTERS but not in PRESCRIPTIONS, and vice versa, using only lists (no sets), then redo it
with sets and compare the results.""")
def _():
    from amerimed import ENCOUNTERS, PRESCRIPTIONS
    enc = [e["patient_id"] for e in ENCOUNTERS]
    rx = [r["patient_id"] for r in PRESCRIPTIONS]
    only_enc = sorted({p for p in enc if p not in rx})
    only_rx = sorted({p for p in rx if p not in enc})
    print(only_enc, only_rx)
    print(only_enc == sorted(set(enc) - set(rx)), only_rx == sorted(set(rx) - set(enc)))

@T.q(A, "Methods", """
Implement `paginate(items, page, per_page)` returning `{"page", "pages", "items"}` with validation (page out of range -> empty
items). Page through all ENCOUNTERS 4 per page.""")
def _():
    import math
    from amerimed import ENCOUNTERS

    def paginate(items, page, per_page):
        pages = max(1, math.ceil(len(items) / per_page))
        start = (page - 1) * per_page
        chunk = items[start:start + per_page] if 1 <= page <= pages else []
        return {"page": page, "pages": pages, "items": chunk}

    for page in range(1, 5):
        r = paginate(ENCOUNTERS, page, 4)
        print(r["page"], "/", r["pages"], [e["encounter_id"] for e in r["items"]])

@T.q(A, "Comprehensions", """
Use a nested comprehension to build a "patient × month" visit-count matrix (rows patients 101-108, columns 2024-01..03)
and print it with labels.""")
def _():
    from amerimed import ENCOUNTERS
    months = ["2024-01", "2024-02", "2024-03"]
    pids = list(range(101, 109))
    matrix = [[sum(1 for e in ENCOUNTERS if e["patient_id"] == p and e["date"].startswith(m)) for m in months] for p in pids]
    print("pid  " + " ".join(m[-2:] for m in months))
    for p, row in zip(pids, matrix):
        print(p, " ", "  ".join(map(str, row)))

@T.q(A, "Modification", """
Write `dedupe_patients(rows)` that removes duplicate patient rows where duplicates have the same name (case-insensitive,
stripped) and dob, keeping the row with the most non-None fields. Test with PATIENTS plus two near-duplicates.""")
def _():
    from amerimed import PATIENTS
    rows = PATIENTS + [{"patient_id": 201, "name": " maria LOPEZ", "dob": "1984-03-12", "email": None, "phone": None},
                       {"patient_id": 202, "name": "Robert Chen", "dob": "1975-01-30", "email": "rchen@example.com",
                        "phone": "415-555-0104", "state": "CA", "insurance": "Medicaid", "region": "West", "gender": "M"}]

    def dedupe_patients(rows):
        best = {}
        order = []
        for r in rows:
            key = (r["name"].strip().casefold(), r["dob"])
            filled = sum(v is not None for v in r.values())
            if key not in best:
                order.append(key)
                best[key] = r
            elif filled > sum(v is not None for v in best[key].values()):
                best[key] = r
        return [best[k] for k in order]

    print([r["patient_id"] for r in dedupe_patients(rows)])


# ---------------- Expert ----------------
@T.q(E, "Methods (sort stability, multi-key)", """
Write `rank_encounters(encounters)` that sorts ENCOUNTERS by: status (Open first), then charge **descending** with
missing charges last, then date ascending. Do it two ways: (a) one `sorted` call with a tuple key, and (b) several
stable `list.sort` passes from the least to the most important key. Both must give the same order.

Acceptance checks:

```python
from amerimed import ENCOUNTERS
a, b = rank_one_pass(ENCOUNTERS), rank_multi_pass(ENCOUNTERS)
assert [e["encounter_id"] for e in a] == [1005, 1008, 1010, 1002, 1007, 1003, 1009, 1004, 1001, 1006]
assert a == b
assert ENCOUNTERS[0]["encounter_id"] == 1001  # the input list is not changed
```""")
def _():
    from amerimed import ENCOUNTERS

    def rank_one_pass(rows):
        return sorted(rows, key=lambda e: (e["status"] != "Open", e["charge"] is None, -(e["charge"] or 0), e["date"]))

    def rank_multi_pass(rows):
        out = list(rows)
        out.sort(key=lambda e: e["date"])
        out.sort(key=lambda e: e["charge"] or 0, reverse=True)
        out.sort(key=lambda e: e["charge"] is None)
        out.sort(key=lambda e: e["status"] != "Open")
        return out

    a, b = rank_one_pass(ENCOUNTERS), rank_multi_pass(ENCOUNTERS)
    print([e["encounter_id"] for e in a])
    assert [e["encounter_id"] for e in a] == [1005, 1008, 1010, 1002, 1007, 1003, 1009, 1004, 1001, 1006]
    assert a == b
    assert ENCOUNTERS[0]["encounter_id"] == 1001


@T.q(E, "Nested lists", """
A ward is a grid of beds: `ward = [[101, None, 103], [None, None, 106], [107, 108, None]]` (`None` = empty).
Write `find_block(ward, size)` returning the `(row, col)` of the first horizontal run of `size` empty beds (row by
row, left to right) or `None`; `transpose(ward)` without `zip`; and `rotate(ward)` (90° clockwise) as new lists.
**Trap:** `[[None] * 3] * 3` creates three references to one row; write `empty_ward(r, c)` that does not.

Acceptance checks:

```python
ward = [[101, None, 103], [None, None, 106], [107, 108, None]]
assert find_block(ward, 2) == (1, 0) and find_block(ward, 3) is None and find_block(ward, 1) == (0, 1)
assert transpose(ward) == [[101, None, 107], [None, None, 108], [103, 106, None]]
assert rotate(ward) == [[107, None, 101], [108, None, None], [None, 106, 103]]
w = empty_ward(2, 3); w[0][0] = 999
assert w == [[999, None, None], [None, None, None]]
assert ward[0] == [101, None, 103]
```""")
def _():
    def find_block(ward, size):
        for r, row in enumerate(ward):
            run = 0
            for c, bed in enumerate(row):
                run = run + 1 if bed is None else 0
                if run == size:
                    return r, c - size + 1
        return None

    def transpose(ward):
        return [[ward[r][c] for r in range(len(ward))] for c in range(len(ward[0]))]

    def rotate(ward):
        return [row[::-1] for row in transpose(ward)]

    def empty_ward(rows, cols):
        return [[None] * cols for _ in range(rows)]  # a new inner list each time

    ward = [[101, None, 103], [None, None, 106], [107, 108, None]]
    assert find_block(ward, 2) == (1, 0) and find_block(ward, 3) is None and find_block(ward, 1) == (0, 1)
    assert transpose(ward) == [[101, None, 107], [None, None, 108], [103, 106, None]]
    assert rotate(ward) == [[107, None, 101], [108, None, None], [None, 106, 103]]
    w = empty_ward(2, 3)
    w[0][0] = 999
    assert w == [[999, None, None], [None, None, None]]
    bad = [[None] * 3] * 2
    bad[0][0] = 999
    print("shared rows:", bad)
    assert ward[0] == [101, None, 103]
    print(rotate(ward))


@T.q(E, "Slicing", """
Write `windows(values, size, step=1)` returning overlapping slices, then `moving_average(values, size)` (rounded to
1 decimal), and `find_spike(values, size, jump)` returning the indexes where a reading is more than `jump` above the
average of the `size` readings before it. Use slicing only (no index arithmetic inside loops beyond the slice bounds).
Apply them to all VITALS systolic readings in date order.

Acceptance checks:

```python
from amerimed import VITALS
s = [v["systolic"] for v in sorted(VITALS, key=lambda v: v["date"])]
assert windows([1, 2, 3, 4, 5], 3, 2) == [[1, 2, 3], [3, 4, 5]]
assert windows([1, 2], 3) == []
assert moving_average(s, 3) == [132.7, 135.0, 131.3, 128.7, 138.7, 132.3]
assert find_spike(s, 3, 25) == [6]
```""")
def _():
    from amerimed import VITALS

    def windows(values, size, step=1):
        return [values[i:i + size] for i in range(0, len(values) - size + 1, step)]

    def moving_average(values, size):
        return [round(sum(w) / size, 1) for w in windows(values, size)]

    def find_spike(values, size, jump):
        return [i for i in range(size, len(values)) if values[i] - sum(values[i - size:i]) / size > jump]

    s = [v["systolic"] for v in sorted(VITALS, key=lambda v: v["date"])]
    print(s, moving_average(s, 3), find_spike(s, 3, 25))
    assert windows([1, 2, 3, 4, 5], 3, 2) == [[1, 2, 3], [3, 4, 5]]
    assert windows([1, 2], 3) == []
    assert moving_average(s, 3) == [132.7, 135.0, 131.3, 128.7, 138.7, 132.3]
    assert find_spike(s, 3, 25) == [6]


@T.q(E, "Comprehensions", """
Write a single nested list comprehension that produces, for every PROVIDER, a row
`[provider_name, n_encounters, n_distinct_patients, total_charge, denied_claims]`, sorted by total charge descending.
Missing charges count as 0. Helper dicts built with comprehensions are allowed; loops with `append` are not.

Acceptance checks:

```python
rows = provider_summary()
assert rows[0] == ["Dr. Samuel Ortiz", 1, 1, 8900.0, 0]
assert rows[1] == ["Dr. Priya Nair", 3, 3, 7820.0, 0]
assert rows[2] == ["Dr. Laura Kim", 2, 2, 2230.5, 2]
assert rows[3] == ["Dr. Thomas Reed", 4, 4, 540.0, 0]
```""")
def _():
    from amerimed import ENCOUNTERS, PROVIDERS, CLAIMS

    def provider_summary():
        denied = {c["encounter_id"] for c in CLAIMS if c["status"] == "Denied"}
        rows = [[p["name"],
                 len(mine),
                 len({e["patient_id"] for e in mine}),
                 sum(e["charge"] or 0 for e in mine),
                 sum(e["encounter_id"] in denied for e in mine)]
                for p in PROVIDERS
                for mine in [[e for e in ENCOUNTERS if e["provider_id"] == p["provider_id"]]]]
        return sorted(rows, key=lambda r: -r[3])

    rows = provider_summary()
    for r in rows:
        print(r)
    assert rows[0] == ["Dr. Samuel Ortiz", 1, 1, 8900.0, 0]
    assert rows[1] == ["Dr. Priya Nair", 3, 3, 7820.0, 0]
    assert rows[2] == ["Dr. Laura Kim", 2, 2, 2230.5, 2]
    assert rows[3] == ["Dr. Thomas Reed", 4, 4, 540.0, 0]


@T.q(E, "Modification while iterating", """
Removing items from a list while looping over it skips elements. Show the bug with a loop that removes every
encounter with charge < 1000 (it misses one), then write three correct versions: a comprehension, iterating over a
copy (`rows[:]`), and an in-place index loop that walks backwards with `del`. The in-place version must keep the same
list object (`id` unchanged).

Acceptance checks:

```python
from amerimed import ENCOUNTERS
expected = [1002, 1003, 1005, 1007]
rows = [e for e in ENCOUNTERS if e["charge"] is not None]
assert [e["encounter_id"] for e in buggy(list(rows))] != expected
assert [e["encounter_id"] for e in keep_comprehension(rows)] == expected
assert [e["encounter_id"] for e in remove_copy(list(rows))] == expected
r = list(rows); before = id(r)
assert [e["encounter_id"] for e in remove_backwards(r)] == expected and id(r) == before
```""")
def _():
    from amerimed import ENCOUNTERS

    def buggy(rows):
        for e in rows:
            if e["charge"] < 1000:
                rows.remove(e)  # shifts the next item into this slot, so it is skipped
        return rows

    def keep_comprehension(rows):
        return [e for e in rows if e["charge"] >= 1000]

    def remove_copy(rows):
        for e in rows[:]:
            if e["charge"] < 1000:
                rows.remove(e)
        return rows

    def remove_backwards(rows):
        for i in range(len(rows) - 1, -1, -1):
            if rows[i]["charge"] < 1000:
                del rows[i]
        return rows

    expected = [1002, 1003, 1005, 1007]
    rows = [e for e in ENCOUNTERS if e["charge"] is not None]
    print("buggy:", [e["encounter_id"] for e in buggy(list(rows))])
    assert [e["encounter_id"] for e in buggy(list(rows))] != expected
    assert [e["encounter_id"] for e in keep_comprehension(rows)] == expected
    assert [e["encounter_id"] for e in remove_copy(list(rows))] == expected
    r = list(rows)
    before = id(r)
    assert [e["encounter_id"] for e in remove_backwards(r)] == expected and id(r) == before
    print("fixed:", expected)
