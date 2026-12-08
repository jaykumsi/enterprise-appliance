import sys; sys.path.insert(0, __file__.rsplit("solutions", 1)[0])  # noqa: E702
from bank import Topic, B, I, A, E

T = Topic("SET", "10 · Python Sets", "python-core-language/python-sets",
          "Subtopics: creation, modification, operations (union, intersection, difference, symmetric difference), "
          "comprehensions, membership testing and frozen (immutable) sets.")

# ---------------- Beginner ----------------
@T.q(B, "Creation", """
Create a set of payers `{"Aetna", "Cigna", "Medicare"}`, an empty set (careful: `{}` is a dict) and a set from the list
`["TX", "NY", "TX", "CA"]`. Print each.""")
def _():
    payers = {"Aetna", "Cigna", "Medicare"}
    empty = set()
    states = set(["TX", "NY", "TX", "CA"])
    print(sorted(payers), empty, type({}).__name__, sorted(states))

@T.q(B, "Creation", """
Build the set of unique states from `PATIENTS` and print it sorted with its size.""")
def _():
    from amerimed import PATIENTS
    states = {p["state"] for p in PATIENTS}
    print(sorted(states), len(states))

@T.q(B, "Modification", """
Start with `allergies = {"Latex"}`. `add` `"Penicillin"`, `update` with `["Sulfa", "Latex"]`, then `discard` `"Nuts"`
(not present) and `remove` `"Latex"`. Print after each step.""")
def _():
    allergies = {"Latex"}
    allergies.add("Penicillin")
    print(sorted(allergies))
    allergies.update(["Sulfa", "Latex"])
    print(sorted(allergies))
    allergies.discard("Nuts")
    print(sorted(allergies))
    allergies.remove("Latex")
    print(sorted(allergies))

@T.q(B, "Modification", """
Show the difference between `remove` and `discard` for a missing item: catch the KeyError from `remove`.""")
def _():
    s = {"ICU"}
    s.discard("ER")
    try:
        s.remove("ER")
    except KeyError as e:
        print("KeyError:", e)

@T.q(B, "Operations", """
`morning = {101, 102, 103}`, `evening = {103, 104}`. Print the union (all patients seen) and the intersection (seen twice).""")
def _():
    morning, evening = {101, 102, 103}, {103, 104}
    print(morning | evening, morning & evening)

@T.q(B, "Operations", """
Using the same sets, print patients seen only in the morning (difference) and patients seen in exactly one shift
(symmetric difference).""")
def _():
    morning, evening = {101, 102, 103}, {103, 104}
    print(morning - evening, morning ^ evening)

@T.q(B, "Operations", """
Repeat the previous two questions using methods: `union`, `intersection`, `difference`, `symmetric_difference`.""")
def _():
    morning, evening = {101, 102, 103}, {103, 104}
    print(morning.union(evening), morning.intersection(evening),
          morning.difference(evening), morning.symmetric_difference(evening))

@T.q(B, "Membership testing", """
Check whether 108 is in the set of patient ids that have encounters, and whether 101 is.""")
def _():
    from amerimed import ENCOUNTERS
    seen = {e["patient_id"] for e in ENCOUNTERS}
    print(108 in seen, 101 in seen)

@T.q(B, "Comprehensions", """
Create the set of all drug names from `PRESCRIPTIONS` with a set comprehension.""")
def _():
    from amerimed import PRESCRIPTIONS
    print(sorted({r["drug"] for r in PRESCRIPTIONS}))

@T.q(B, "Frozen sets", """
Create a `frozenset` of public payers `("Medicare", "Medicaid")`. Show that `.add` is not available (catch AttributeError).""")
def _():
    public = frozenset(["Medicare", "Medicaid"])
    try:
        public.add("Aetna")
    except AttributeError as e:
        print("AttributeError:", e)
    print(sorted(public))

@T.q(B, "Creation", """
Remove duplicates from the list of encounter types and print how many distinct types there are.""")
def _():
    from amerimed import ENCOUNTERS
    types = {e["type"] for e in ENCOUNTERS}
    print(sorted(types), len(types))

@T.q(B, "Modification", """
Use `pop()` to take an arbitrary item from `{"ICU", "ER"}` until the set is empty, then `clear()` a second set.""")
def _():
    s = {"ICU", "ER"}
    while s:
        s.pop()
    print(s)
    t = {1, 2}
    t.clear()
    print(t)

@T.q(B, "Operations", """
Check subset/superset: is `{"I10"}` a subset of the set of all diagnosis codes in `DIAGNOSES`? Is that set a superset of
`{"I10", "E11.9"}`?""")
def _():
    from amerimed import DIAGNOSES
    codes = {c for _, c in DIAGNOSES}
    print({"I10"}.issubset(codes), codes.issuperset({"I10", "E11.9"}))

@T.q(B, "Membership testing", """
Check `isdisjoint`: do Medicare patients and Aetna patients share any patient id?""")
def _():
    from amerimed import PATIENTS
    medicare = {p["patient_id"] for p in PATIENTS if p["insurance"] == "Medicare"}
    aetna = {p["patient_id"] for p in PATIENTS if p["insurance"] == "Aetna"}
    print(medicare.isdisjoint(aetna))

@T.q(B, "Creation", """
Sets are unordered and do not allow duplicates or unhashable items. Show `len({1, 1, 2})` and try to create `{[1, 2]}`.""")
def _():
    print(len({1, 1, 2}))
    try:
        {[1, 2]}
    except TypeError as e:
        print("TypeError:", e)

# ---------------- Intermediate ----------------
@T.q(I, "Operations", """
Find patients with no encounters: the set of all patient ids minus the set of patient ids in `ENCOUNTERS`.""")
def _():
    from amerimed import ENCOUNTERS, PATIENTS
    print({p["patient_id"] for p in PATIENTS} - {e["patient_id"] for e in ENCOUNTERS})

@T.q(I, "Operations", """
Find encounters that have no claim (encounter ids minus claim encounter ids) and claims whose encounter id doesn't exist.""")
def _():
    from amerimed import CLAIMS, ENCOUNTERS
    enc = {e["encounter_id"] for e in ENCOUNTERS}
    claimed = {c["encounter_id"] for c in CLAIMS}
    print(sorted(enc - claimed), sorted(claimed - enc))

@T.q(I, "Comprehensions", """
Build the set of patient ids that had a Denied claim using a set comprehension that joins CLAIMS to ENCOUNTERS.""")
def _():
    from amerimed import CLAIMS, ENCOUNTERS
    enc_pid = {e["encounter_id"]: e["patient_id"] for e in ENCOUNTERS}
    print({enc_pid[c["encounter_id"]] for c in CLAIMS if c["status"] == "Denied"})

@T.q(I, "Operations", """
Use set operations on drug lists: which drugs do patients 101 and 102 both take? Which does 101 take that 102 doesn't?""")
def _():
    from amerimed import PRESCRIPTIONS

    def drugs(pid):
        return {r["drug"] for r in PRESCRIPTIONS if r["patient_id"] == pid}

    print(drugs(101) & drugs(102), drugs(101) - drugs(102))

@T.q(I, "Modification", """
Use in-place operators: `on_call = {"Nair", "Reed"}`; `|=` add `{"Kim"}`, `&=` keep only `{"Reed", "Kim", "Ortiz"}`,
`-=` remove `{"Kim"}`. Print after each.""")
def _():
    on_call = {"Nair", "Reed"}
    on_call |= {"Kim"}
    print(sorted(on_call))
    on_call &= {"Reed", "Kim", "Ortiz"}
    print(sorted(on_call))
    on_call -= {"Kim"}
    print(sorted(on_call))

@T.q(I, "Membership testing", """
Validate a list of submitted ICD-10 codes against the known codes (`ICD10_CODES` keys): print the invalid ones using a set
difference. Codes: `["I10", "E11.9", "Z00.0", "R50.9", "ABC"]`.""")
def _():
    from amerimed import ICD10_CODES
    print(sorted(set(["I10", "E11.9", "Z00.0", "R50.9", "ABC"]) - ICD10_CODES.keys()))

@T.q(I, "Operations", """
Find providers who saw BOTH Emergency and Outpatient encounters, and providers who saw Emergency only.""")
def _():
    from amerimed import ENCOUNTERS

    def provs(kind):
        return {e["provider_id"] for e in ENCOUNTERS if e["type"] == kind}

    er, op = provs("Emergency"), provs("Outpatient")
    print(er & op, er - op - provs("Inpatient"))

@T.q(I, "Comprehensions", """
Get the set of `(state, insurance)` combinations in PATIENTS and the set of states that have more than one insurer.""")
def _():
    from amerimed import PATIENTS
    combos = {(p["state"], p["insurance"]) for p in PATIENTS}
    print(sorted(combos))
    print({s for s, _ in combos if len({i for s2, i in combos if s2 == s}) > 1})

@T.q(I, "Membership testing", """
Remove duplicates from a list of patient check-ins `[101, 103, 101, 105, 103, 102]` while keeping first-seen order, using a
`seen` set.""")
def _():
    seen, out = set(), []
    for pid in [101, 103, 101, 105, 103, 102]:
        if pid not in seen:
            seen.add(pid)
            out.append(pid)
    print(out)

@T.q(I, "Frozen sets", """
Use a `frozenset` as a dict key: map each pair of drugs that interact `frozenset({"Warfarin", "Ibuprofen"})` to a warning.
Look up the pair in either order.""")
def _():
    interactions = {frozenset({"Warfarin", "Ibuprofen"}): "bleeding risk",
                    frozenset({"Lisinopril", "Potassium"}): "hyperkalemia"}
    print(interactions[frozenset({"Ibuprofen", "Warfarin"})], interactions.get(frozenset({"Metformin", "Warfarin"}), "none"))

@T.q(I, "Operations", """
Compute the Jaccard similarity of two patients' diagnosis code sets (|A∩B| / |A∪B|) for patients 101 and 102 (join
DIAGNOSES to ENCOUNTERS).""")
def _():
    from amerimed import DIAGNOSES, ENCOUNTERS
    enc_pid = {e["encounter_id"]: e["patient_id"] for e in ENCOUNTERS}

    def codes(pid):
        return {c for eid, c in DIAGNOSES if enc_pid[eid] == pid}

    a, b = codes(101), codes(102)
    print(a, b, round(len(a & b) / len(a | b), 2))

@T.q(I, "Operations", """
Combine several sets at once: union of the patient sets for each provider using `set().union(*list_of_sets)`, and the
intersection of the patient sets of providers 1 and 2 and 3 using `set.intersection(*...)`.""")
def _():
    from amerimed import ENCOUNTERS
    per_prov = [{e["patient_id"] for e in ENCOUNTERS if e["provider_id"] == pid} for pid in (1, 2, 3)]
    print(sorted(set().union(*per_prov)), set.intersection(*per_prov))

@T.q(I, "Membership testing", """
Write `has_all_required(record, required)` that returns the missing required fields as a set (keys whose value is missing
or None). Required: `{"patient_id", "name", "phone", "email"}`. Run it on all PATIENTS.""")
def _():
    from amerimed import PATIENTS
    required = {"patient_id", "name", "phone", "email"}

    def missing(record):
        return required - {k for k, v in record.items() if v is not None}

    for p in PATIENTS:
        if m := missing(p):
            print(p["patient_id"], m)

@T.q(I, "Comprehensions", """
Find the months (YYYY-MM) in which each encounter type occurred: build `{type: set_of_months}` and print the types that
occurred in every month.""")
def _():
    from amerimed import ENCOUNTERS
    months = {}
    for e in ENCOUNTERS:
        months.setdefault(e["type"], set()).add(e["date"][:7])
    all_months = {e["date"][:7] for e in ENCOUNTERS}
    print({t: sorted(m) for t, m in months.items()})
    print([t for t, m in months.items() if m == all_months])

@T.q(I, "Creation", """
Sets compare by membership: show `{1, 2, 3} == {3, 2, 1}`, and use sets to check if two lists of drug orders contain the
same drugs regardless of order and duplicates.""")
def _():
    order_a = ["Metformin", "Lisinopril", "Metformin"]
    order_b = ["Lisinopril", "Metformin"]
    print({1, 2, 3} == {3, 2, 1}, set(order_a) == set(order_b), order_a == order_b)

# ---------------- Advanced ----------------
@T.q(A, "Operations", """
Build an inverted index: for every word in a set of clinical notes, a set of note ids containing it. Then answer the query
"fever AND cough NOT night" with set operations.""")
def _():
    notes = {1: "fever and cough for three days", 2: "cough worse at night", 3: "fever resolved cough remains",
             4: "night sweats and fever"}
    index = {}
    for nid, text in notes.items():
        for w in set(text.split()):
            index.setdefault(w, set()).add(nid)
    print((index["fever"] & index["cough"]) - index["night"])

@T.q(A, "Comprehensions", """
Find "care gaps": patients on Lisinopril or with an I10 diagnosis (hypertensive) who have NO vitals reading with
systolic < 140 (never controlled). Combine sets from PRESCRIPTIONS, DIAGNOSES/ENCOUNTERS and VITALS.""")
def _():
    from amerimed import DIAGNOSES, ENCOUNTERS, PRESCRIPTIONS, VITALS
    enc_pid = {e["encounter_id"]: e["patient_id"] for e in ENCOUNTERS}
    hypertensive = ({r["patient_id"] for r in PRESCRIPTIONS if r["drug"] == "Lisinopril"}
                    | {enc_pid[eid] for eid, c in DIAGNOSES if c == "I10"})
    controlled = {v["patient_id"] for v in VITALS if v["systolic"] < 140}
    print(sorted(hypertensive), sorted(hypertensive - controlled))

@T.q(A, "Frozen sets", """
Group patients by their exact set of drugs using `frozenset` keys, and find the most common drug "regimen". Then compute
all 2-drug combinations across patients and count them (use `itertools.combinations` on sorted drug sets).""")
def _():
    from collections import Counter
    from itertools import combinations
    from amerimed import PRESCRIPTIONS
    regimen = {}
    for r in PRESCRIPTIONS:
        regimen.setdefault(r["patient_id"], set()).add(r["drug"])
    groups = Counter(frozenset(d) for d in regimen.values())
    print([(sorted(k), n) for k, n in groups.most_common()])
    pairs = Counter(pair for d in regimen.values() for pair in combinations(sorted(d), 2))
    print(pairs)

@T.q(A, "Membership testing", """
Benchmark membership tests: look up 1,000 random ids in a list vs a set of 50,000 ids. Print the speed-up factor (rounded)
and explain big-O in a comment.""")
def _():
    import random
    import timeit
    ids = list(range(50_000))
    id_set = set(ids)
    probes = [random.randrange(100_000) for _ in range(1000)]
    t_list = timeit.timeit(lambda: [p in ids for p in probes], number=3)
    t_set = timeit.timeit(lambda: [p in id_set for p in probes], number=3)
    print("set is much faster:", t_list / t_set > 10)  # list: O(n) scan per lookup; set: O(1) average hash lookup

@T.q(A, "Operations", """
Write `diff_records(old, new)` that returns `(added_keys, removed_keys, changed_keys)` as sets for two versions of a
patient dict. Use it to audit changes to patient 104 (new email, removed region, changed phone).""")
def _():
    from amerimed import PATIENTS
    old = next(p for p in PATIENTS if p["patient_id"] == 104)
    new = {k: v for k, v in old.items() if k != "region"}
    new.update(email="rchen@example.com", phone="415-555-9999", preferred_language="EN")

    def diff_records(old, new):
        added = new.keys() - old.keys()
        removed = old.keys() - new.keys()
        changed = {k for k in old.keys() & new.keys() if old[k] != new[k]}
        return added, removed, changed

    print(diff_records(old, new))

@T.q(A, "Comprehensions", """
Two patients are "linked" when they saw the same provider, and links are transitive (A-B and B-C puts A, B, C in one
group). Using sets, merge the per-provider patient sets into connected groups and print each group.""")
def _():
    from amerimed import ENCOUNTERS
    by_prov = {}
    for e in ENCOUNTERS:
        by_prov.setdefault(e["provider_id"], set()).add(e["patient_id"])
    groups = []
    for patients in by_prov.values():
        overlapping = [g for g in groups if g & patients]
        merged = set(patients).union(*overlapping)
        groups = [g for g in groups if not g & patients] + [merged]
    print([sorted(g) for g in groups])

@T.q(A, "Frozen sets", """
Implement a set-based "role permissions" check for the EHR: roles map to frozensets of permissions; a user can have several
roles. Write `can(user_roles, *perms)` and test a nurse+billing user against `"view_chart"`, `"edit_claim"`, `"prescribe"`.""")
def _():
    ROLES = {
        "nurse": frozenset({"view_chart", "edit_vitals"}),
        "doctor": frozenset({"view_chart", "edit_vitals", "prescribe"}),
        "billing": frozenset({"view_claim", "edit_claim"}),
    }

    def can(user_roles, *perms):
        granted = frozenset().union(*(ROLES[r] for r in user_roles))
        return set(perms) <= granted

    user = ["nurse", "billing"]
    print(can(user, "view_chart"), can(user, "edit_claim"), can(user, "prescribe"), can(user, "view_chart", "edit_claim"))

@T.q(A, "Operations", """
Reconcile two lists of claim ids: one from our billing system and one from the payer remittance file. Report matched,
missing at payer, unexpected from payer, and duplicates in either list (sets can't hold duplicates — detect them first).""")
def _():
    from collections import Counter
    ours = ["C-5001", "C-5002", "C-5003", "C-5004", "C-5004", "C-5007"]
    payer = ["C-5001", "C-5002", "C-5004", "C-5009", "C-5009"]
    dup = {k for lst in (ours, payer) for k, n in Counter(lst).items() if n > 1}
    a, b = set(ours), set(payer)
    print("matched", sorted(a & b))
    print("missing at payer", sorted(a - b))
    print("unexpected", sorted(b - a))
    print("duplicates", sorted(dup))

@T.q(A, "Comprehensions", """
Use set comprehensions with conditions across nested data: find all `(provider_name, drug)` pairs where a provider saw a
patient who is prescribed that drug.""")
def _():
    from amerimed import ENCOUNTERS, PRESCRIPTIONS, PROVIDERS
    prov_name = {p["provider_id"]: p["name"] for p in PROVIDERS}
    pairs = {(prov_name[e["provider_id"]], r["drug"]) for e in ENCOUNTERS for r in PRESCRIPTIONS
             if r["patient_id"] == e["patient_id"]}
    for p in sorted(pairs):
        print(p)

@T.q(A, "Membership testing", """
Explain hashing requirements: create a `PatientKey` class with `__eq__` but no `__hash__` and try to put it in a set. Then
implement `__hash__` consistently (based on patient_id) and show that two equal keys collapse into one set element.""")
def _():
    class NoHash:
        def __init__(self, pid):
            self.pid = pid

        def __eq__(self, other):
            return self.pid == other.pid

    try:
        {NoHash(101)}
    except TypeError as e:
        print("TypeError:", e)

    class PatientKey(NoHash):
        def __hash__(self):
            return hash(self.pid)

    print(len({PatientKey(101), PatientKey(101), PatientKey(102)}))

@T.q(A, "Operations", """
Compute a Venn summary of three payer groups (patients with Medicare claims, Aetna claims, Denied claims): print the
count in each of the 7 regions (only A, A∩B only, A∩B∩C, ...).""")
def _():
    from itertools import product
    from amerimed import CLAIMS, ENCOUNTERS
    enc_pid = {e["encounter_id"]: e["patient_id"] for e in ENCOUNTERS}
    sets = {
        "Medicare": {enc_pid[c["encounter_id"]] for c in CLAIMS if c["payer"] == "Medicare"},
        "Aetna": {enc_pid[c["encounter_id"]] for c in CLAIMS if c["payer"] == "Aetna"},
        "Denied": {enc_pid[c["encounter_id"]] for c in CLAIMS if c["status"] == "Denied"},
    }
    universe = set().union(*sets.values())
    for flags in product([True, False], repeat=3):
        if not any(flags):
            continue
        region = set(universe)
        for (name, s), inside in zip(sets.items(), flags):
            region = region & s if inside else region - s
        label = " & ".join(n for n, f in zip(sets, flags) if f)
        print(f"{label:25} {sorted(region)}")

@T.q(A, "Modification", """
Explain why mutating a set while iterating raises an error; then remove all patient ids below 105 from a set safely using a
comprehension and using `-=` with a computed set.""")
def _():
    ids = {101, 102, 103, 104, 105, 106}
    try:
        for i in ids:
            if i < 105:
                ids.remove(i)
    except RuntimeError as e:
        print("RuntimeError:", e)
    ids = {101, 102, 103, 104, 105, 106}
    print({i for i in ids if i >= 105})
    ids -= {i for i in ids if i < 105}
    print(ids)

@T.q(A, "Comprehensions", """
Find "doctor shopping" patterns: patients who saw 2+ different providers within 30 days. Use sets of provider ids per patient
built from a sliding comparison of encounter dates.""")
def _():
    from datetime import date
    from amerimed import ENCOUNTERS
    by_pid = {}
    for e in ENCOUNTERS:
        by_pid.setdefault(e["patient_id"], []).append((date.fromisoformat(e["date"]), e["provider_id"]))
    flagged = set()
    for pid, visits in by_pid.items():
        visits.sort()
        for i, (d1, _) in enumerate(visits):
            window = {p for d2, p in visits[i:] if (d2 - d1).days <= 30}
            if len(window) >= 2:
                flagged.add(pid)
    print(sorted(flagged))

@T.q(A, "Frozen sets", """
Find all distinct "symptom clusters" (sets of symptoms) reported by patients and identify clusters that are subsets of
other clusters (redundant), using frozensets and `<`.""")
def _():
    reports = [{"fever", "cough"}, {"fever", "cough", "fatigue"}, {"chest pain"}, {"cough", "fever"}, {"fatigue"}]
    clusters = {frozenset(r) for r in reports}
    redundant = {a for a in clusters for b in clusters if a < b}
    print(len(clusters), [sorted(c) for c in redundant])

@T.q(A, "Operations", """
Implement your own minimal `OrderedSet` class (keeps insertion order) on top of a dict, supporting `add`, `discard`,
`__contains__`, `__iter__`, `__len__` and `|`. Use it to collect states in first-seen order.""")
def _():
    from amerimed import PATIENTS

    class OrderedSet:
        def __init__(self, items=()):
            self._d = dict.fromkeys(items)

        def add(self, x):
            self._d[x] = None

        def discard(self, x):
            self._d.pop(x, None)

        def __contains__(self, x):
            return x in self._d

        def __iter__(self):
            return iter(self._d)

        def __len__(self):
            return len(self._d)

        def __or__(self, other):
            return OrderedSet([*self, *other])

        def __repr__(self):
            return f"OrderedSet({list(self)})"

    states = OrderedSet(p["state"] for p in PATIENTS)
    print(states, len(states), "TX" in states, states | ["WA", "TX"])


# ---------------- Expert ----------------
@T.q(E, "Set operations", """
Build a care-gap report with set algebra only (no loops inside the comparisons). From PATIENTS, ENCOUNTERS, CLAIMS,
PRESCRIPTIONS and DIAGNOSES compute these patient-id sets: `never_seen` (no encounter), `seen_not_billed`
(has an encounter with no claim), `diabetic_no_metformin` (diagnosed E11.9 but no Metformin), `on_meds_no_visit_q1`
(has a prescription but no encounter in 2024-01..03) and `any_gap` (union of all four).

Acceptance checks:

```python
g = care_gaps()
assert g["never_seen"] == {108}
assert g["seen_not_billed"] == {103, 107}
assert g["diabetic_no_metformin"] == set()
assert g["on_meds_no_visit_q1"] == set()
assert g["any_gap"] == {103, 107, 108}
```""")
def _():
    from amerimed import PATIENTS, ENCOUNTERS, CLAIMS, PRESCRIPTIONS, DIAGNOSES

    def care_gaps():
        everyone = {p["patient_id"] for p in PATIENTS}
        seen = {e["patient_id"] for e in ENCOUNTERS}
        claimed_enc = {c["encounter_id"] for c in CLAIMS}
        enc_patient = {e["encounter_id"]: e["patient_id"] for e in ENCOUNTERS}
        unbilled = {enc_patient[e] for e in enc_patient.keys() - claimed_enc}
        diabetic = {enc_patient[e] for e, code in DIAGNOSES if code == "E11.9"}
        metformin = {r["patient_id"] for r in PRESCRIPTIONS if r["drug"] == "Metformin"}
        on_meds = {r["patient_id"] for r in PRESCRIPTIONS}
        q1 = {e["patient_id"] for e in ENCOUNTERS if "2024-01" <= e["date"][:7] <= "2024-03"}
        gaps = {"never_seen": everyone - seen, "seen_not_billed": unbilled,
                "diabetic_no_metformin": diabetic - metformin, "on_meds_no_visit_q1": on_meds - q1}
        gaps["any_gap"] = set().union(*gaps.values())
        return gaps

    g = care_gaps()
    print(g)
    assert g["never_seen"] == {108}
    assert g["seen_not_billed"] == {103, 107}
    assert g["diabetic_no_metformin"] == set()
    assert g["on_meds_no_visit_q1"] == set()
    assert g["any_gap"] == {103, 107, 108}


@T.q(E, "Frozen sets", """
Drug interaction rules are unordered pairs, so `("Warfarin", "Ibuprofen")` and `("Ibuprofen", "Warfarin")` are the
same rule. Store rules in a dict keyed by `frozenset` pairs:
`{Warfarin+Ibuprofen: "bleeding risk", Lisinopril+Ibuprofen: "kidney risk", Metformin+Lisinopril: "monitor glucose"}`.
Write `interactions(drugs)` returning sorted `(drug_a, drug_b, warning)` for every interacting pair in a patient's drug
list (case-insensitive drug names), and run it for every patient in PRESCRIPTIONS plus a new Ibuprofen order for 101.

Acceptance checks:

```python
from amerimed import PRESCRIPTIONS
assert interactions(["warfarin", "IBUPROFEN"]) == [("Ibuprofen", "Warfarin", "bleeding risk")]
assert interactions(["Metformin", "Lisinopril", "Ibuprofen"]) == [
    ("Ibuprofen", "Lisinopril", "kidney risk"), ("Lisinopril", "Metformin", "monitor glucose")]
assert interactions(["Metformin"]) == [] and interactions([]) == []
assert by_patient(PRESCRIPTIONS) == {101: [("Lisinopril", "Metformin", "monitor glucose")]}
```""")
def _():
    from itertools import combinations
    from amerimed import PRESCRIPTIONS

    RULES = {frozenset({"Warfarin", "Ibuprofen"}): "bleeding risk",
             frozenset({"Lisinopril", "Ibuprofen"}): "kidney risk",
             frozenset({"Metformin", "Lisinopril"}): "monitor glucose"}

    def interactions(drugs):
        names = sorted({d.strip().capitalize() for d in drugs})
        return [(a, b, RULES[frozenset({a, b})]) for a, b in combinations(names, 2) if frozenset({a, b}) in RULES]

    def by_patient(rxs):
        drugs = {}
        for r in rxs:
            drugs.setdefault(r["patient_id"], []).append(r["drug"])
        return {p: found for p, d in drugs.items() if (found := interactions(d))}

    assert interactions(["warfarin", "IBUPROFEN"]) == [("Ibuprofen", "Warfarin", "bleeding risk")]
    assert interactions(["Metformin", "Lisinopril", "Ibuprofen"]) == [
        ("Ibuprofen", "Lisinopril", "kidney risk"), ("Lisinopril", "Metformin", "monitor glucose")]
    assert interactions(["Metformin"]) == [] and interactions([]) == []
    assert by_patient(PRESCRIPTIONS) == {101: [("Lisinopril", "Metformin", "monitor glucose")]}
    new = PRESCRIPTIONS + [{"rx_id": 9008, "patient_id": 101, "drug": "Ibuprofen", "dose_mg": 400, "days": 5}]
    print(by_patient(new))


@T.q(E, "Set comprehensions and membership testing", """
Membership tests on a list are O(n); on a set they are O(1) on average. Write `dedupe_fast(rows, key)` that removes
duplicate rows (keeping the first) using a `seen` set, and `dedupe_slow` using a list. Generate 20,000 synthetic
encounter rows with 5,000 distinct patient ids, time both with `time.perf_counter`, and assert they give the same result
and the set version is faster. Also build, with one set comprehension, the set of `(patient_id, month)` pairs.

Acceptance checks:

```python
rows = [{"patient_id": i % 5000, "n": i} for i in range(20000)]
assert dedupe_fast(rows, "patient_id") == dedupe_slow(rows, "patient_id")
assert len(dedupe_fast(rows, "patient_id")) == 5000 and dedupe_fast(rows, "patient_id")[0]["n"] == 0
from amerimed import ENCOUNTERS
assert len(patient_months(ENCOUNTERS)) == 10 and (101, "2024-02") in patient_months(ENCOUNTERS)
```""")
def _():
    import time
    from amerimed import ENCOUNTERS

    def dedupe_fast(rows, key):
        seen, out = set(), []
        for r in rows:
            if r[key] not in seen:
                seen.add(r[key])
                out.append(r)
        return out

    def dedupe_slow(rows, key):
        seen, out = [], []
        for r in rows:
            if r[key] not in seen:
                seen.append(r[key])
                out.append(r)
        return out

    def patient_months(encounters):
        return {(e["patient_id"], e["date"][:7]) for e in encounters}

    rows = [{"patient_id": i % 5000, "n": i} for i in range(20000)]
    t0 = time.perf_counter()
    fast = dedupe_fast(rows, "patient_id")
    t1 = time.perf_counter()
    slow = dedupe_slow(rows, "patient_id")
    t2 = time.perf_counter()
    assert fast == slow and len(fast) == 5000 and fast[0]["n"] == 0
    assert t1 - t0 < t2 - t1
    print(f"set is {(t2 - t1) / (t1 - t0):.0f}x faster")
    assert len(patient_months(ENCOUNTERS)) == 10 and (101, "2024-02") in patient_months(ENCOUNTERS)


@T.q(E, "Modification (add, discard, update in place)", """
Maintain isolation-room occupancy as sets. `apply(events)` processes `("admit", room, pid)`, `("discharge", room, pid)`
and `("transfer", from_room, to_room, pid)` events against `rooms = {room: set_of_pids}` with capacity 2 per room.
Rules: admitting into a full room or admitting a patient who is already in any room raises `ValueError`; discharging a
patient who is not there is ignored (`discard`); a transfer is all-or-nothing (if the target is full, nothing
changes). Return the final rooms with empty rooms removed.

Acceptance checks:

```python
ok = apply([("admit", "A", 101), ("admit", "A", 102), ("admit", "B", 103), ("transfer", "A", "B", 102),
            ("discharge", "A", 999), ("discharge", "A", 101)])
assert ok == {"B": {102, 103}}
for bad in ([("admit", "A", 1), ("admit", "A", 2), ("admit", "A", 3)], [("admit", "A", 1), ("admit", "B", 1)]):
    try:
        apply(bad); raise AssertionError
    except ValueError:
        pass
assert apply([("admit", "A", 1), ("admit", "B", 2), ("admit", "B", 3), ("transfer", "A", "B", 1)]) == {"A": {1}, "B": {2, 3}}
```""")
def _():
    def apply(events, capacity=2):
        rooms = {}
        for ev in events:
            kind = ev[0]
            if kind == "admit":
                _, room, pid = ev
                if any(pid in r for r in rooms.values()):
                    raise ValueError(f"{pid} is already admitted")
                if len(rooms.setdefault(room, set())) >= capacity:
                    raise ValueError(f"room {room} is full")
                rooms[room].add(pid)
            elif kind == "discharge":
                _, room, pid = ev
                rooms.get(room, set()).discard(pid)
            elif kind == "transfer":
                _, src, dst, pid = ev
                if pid in rooms.get(src, set()) and len(rooms.get(dst, set())) < capacity:
                    rooms[src].discard(pid)
                    rooms.setdefault(dst, set()).add(pid)
        return {r: p for r, p in rooms.items() if p}

    ok = apply([("admit", "A", 101), ("admit", "A", 102), ("admit", "B", 103), ("transfer", "A", "B", 102),
                ("discharge", "A", 999), ("discharge", "A", 101)])
    print(ok)
    assert ok == {"B": {102, 103}}
    for bad in ([("admit", "A", 1), ("admit", "A", 2), ("admit", "A", 3)], [("admit", "A", 1), ("admit", "B", 1)]):
        try:
            apply(bad)
            raise AssertionError
        except ValueError as e:
            print(e)
    assert apply([("admit", "A", 1), ("admit", "B", 2), ("admit", "B", 3), ("transfer", "A", "B", 1)]) == {
        "A": {1}, "B": {2, 3}}


@T.q(E, "Symmetric difference (data reconciliation)", """
Two systems export patient ids: the EHR has PATIENTS, billing has `{101, 102, 103, 104, 105, 109, 110}`.
Write `compare(a, b)` returning a dict with `only_a`, `only_b`, `both` and `mismatch` (symmetric difference) plus a
`jaccard` similarity rounded to 3 places. Then write `compare_records(a_rows, b_rows, key, fields)` that also reports,
for ids in both, which fields differ (set of field names per id).

Acceptance checks:

```python
from amerimed import PATIENTS
r = compare({p["patient_id"] for p in PATIENTS}, {101, 102, 103, 104, 105, 109, 110})
assert r["only_a"] == {106, 107, 108} and r["only_b"] == {109, 110} and r["mismatch"] == {106, 107, 108, 109, 110}
assert r["jaccard"] == 0.5
billing = [{"patient_id": 101, "state": "TX", "insurance": "Medicare"}, {"patient_id": 102, "state": "NJ", "insurance": "Cigna"}]
assert compare_records(PATIENTS, billing, "patient_id", ["state", "insurance"]) == {102: {"state", "insurance"}}
```""")
def _():
    from amerimed import PATIENTS

    def compare(a, b):
        return {"only_a": a - b, "only_b": b - a, "both": a & b, "mismatch": a ^ b,
                "jaccard": round(len(a & b) / len(a | b), 3) if a | b else 1.0}

    def compare_records(a_rows, b_rows, key, fields):
        a = {r[key]: r for r in a_rows}
        b = {r[key]: r for r in b_rows}
        out = {}
        for k in sorted(a.keys() & b.keys()):
            diff = {f for f in fields if a[k].get(f) != b[k].get(f)}
            if diff:
                out[k] = diff
        return out

    r = compare({p["patient_id"] for p in PATIENTS}, {101, 102, 103, 104, 105, 109, 110})
    print(r)
    assert r["only_a"] == {106, 107, 108} and r["only_b"] == {109, 110} and r["mismatch"] == {106, 107, 108, 109, 110}
    assert r["jaccard"] == 0.5
    billing = [{"patient_id": 101, "state": "TX", "insurance": "Medicare"},
               {"patient_id": 102, "state": "NJ", "insurance": "Cigna"}]
    assert compare_records(PATIENTS, billing, "patient_id", ["state", "insurance"]) == {102: {"state", "insurance"}}
