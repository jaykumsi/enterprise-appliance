import sys; sys.path.insert(0, __file__.rsplit("solutions", 1)[0])  # noqa: E702
from bank import Topic, B, I, A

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
