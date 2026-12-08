# 10 · Python Sets — instructor solutions

[Instructor index](README.md) · [Student questions](../questions/10_sets.md) · Source: [10_sets.py](10_sets.py)

Reference answers only: any answer that produces the same result is acceptable. Output shown is from an actual run against `amerimed.py`.

## Beginner

### SET-B01 · Creation

Create a set of payers `{"Aetna", "Cigna", "Medicare"}`, an empty set (careful: `{}` is a dict) and a set from the list
`["TX", "NY", "TX", "CA"]`. Print each.

```python
payers = {"Aetna", "Cigna", "Medicare"}
empty = set()
states = set(["TX", "NY", "TX", "CA"])
print(sorted(payers), empty, type({}).__name__, sorted(states))
```

Output:

```text
['Aetna', 'Cigna', 'Medicare'] set() dict ['CA', 'NY', 'TX']
```

### SET-B02 · Creation

Build the set of unique states from `PATIENTS` and print it sorted with its size.

```python
from amerimed import PATIENTS
states = {p["state"] for p in PATIENTS}
print(sorted(states), len(states))
```

Output:

```text
['CA', 'FL', 'IL', 'NY', 'TX'] 5
```

### SET-B03 · Modification

Start with `allergies = {"Latex"}`. `add` `"Penicillin"`, `update` with `["Sulfa", "Latex"]`, then `discard` `"Nuts"`
(not present) and `remove` `"Latex"`. Print after each step.

```python
allergies = {"Latex"}
allergies.add("Penicillin")
print(sorted(allergies))
allergies.update(["Sulfa", "Latex"])
print(sorted(allergies))
allergies.discard("Nuts")
print(sorted(allergies))
allergies.remove("Latex")
print(sorted(allergies))
```

Output:

```text
['Latex', 'Penicillin']
['Latex', 'Penicillin', 'Sulfa']
['Latex', 'Penicillin', 'Sulfa']
['Penicillin', 'Sulfa']
```

### SET-B04 · Modification

Show the difference between `remove` and `discard` for a missing item: catch the KeyError from `remove`.

```python
s = {"ICU"}
s.discard("ER")
try:
    s.remove("ER")
except KeyError as e:
    print("KeyError:", e)
```

Output:

```text
KeyError: 'ER'
```

### SET-B05 · Operations

`morning = {101, 102, 103}`, `evening = {103, 104}`. Print the union (all patients seen) and the intersection (seen twice).

```python
morning, evening = {101, 102, 103}, {103, 104}
print(morning | evening, morning & evening)
```

Output:

```text
{101, 102, 103, 104} {103}
```

### SET-B06 · Operations

Using the same sets, print patients seen only in the morning (difference) and patients seen in exactly one shift
(symmetric difference).

```python
morning, evening = {101, 102, 103}, {103, 104}
print(morning - evening, morning ^ evening)
```

Output:

```text
{101, 102} {104, 101, 102}
```

### SET-B07 · Operations

Repeat the previous two questions using methods: `union`, `intersection`, `difference`, `symmetric_difference`.

```python
morning, evening = {101, 102, 103}, {103, 104}
print(morning.union(evening), morning.intersection(evening),
      morning.difference(evening), morning.symmetric_difference(evening))
```

Output:

```text
{101, 102, 103, 104} {103} {101, 102} {104, 101, 102}
```

### SET-B08 · Membership testing

Check whether 108 is in the set of patient ids that have encounters, and whether 101 is.

```python
from amerimed import ENCOUNTERS
seen = {e["patient_id"] for e in ENCOUNTERS}
print(108 in seen, 101 in seen)
```

Output:

```text
False True
```

### SET-B09 · Comprehensions

Create the set of all drug names from `PRESCRIPTIONS` with a set comprehension.

```python
from amerimed import PRESCRIPTIONS
print(sorted({r["drug"] for r in PRESCRIPTIONS}))
```

Output:

```text
['Amoxicillin', 'Atorvastatin', 'Ibuprofen', 'Lisinopril', 'Metformin', 'Warfarin']
```

### SET-B10 · Frozen sets

Create a `frozenset` of public payers `("Medicare", "Medicaid")`. Show that `.add` is not available (catch AttributeError).

```python
public = frozenset(["Medicare", "Medicaid"])
try:
    public.add("Aetna")
except AttributeError as e:
    print("AttributeError:", e)
print(sorted(public))
```

Output:

```text
AttributeError: 'frozenset' object has no attribute 'add'
['Medicaid', 'Medicare']
```

### SET-B11 · Creation

Remove duplicates from the list of encounter types and print how many distinct types there are.

```python
from amerimed import ENCOUNTERS
types = {e["type"] for e in ENCOUNTERS}
print(sorted(types), len(types))
```

Output:

```text
['Emergency', 'Inpatient', 'Outpatient'] 3
```

### SET-B12 · Modification

Use `pop()` to take an arbitrary item from `{"ICU", "ER"}` until the set is empty, then `clear()` a second set.

```python
s = {"ICU", "ER"}
while s:
    s.pop()
print(s)
t = {1, 2}
t.clear()
print(t)
```

Output:

```text
set()
set()
```

### SET-B13 · Operations

Check subset/superset: is `{"I10"}` a subset of the set of all diagnosis codes in `DIAGNOSES`? Is that set a superset of
`{"I10", "E11.9"}`?

```python
from amerimed import DIAGNOSES
codes = {c for _, c in DIAGNOSES}
print({"I10"}.issubset(codes), codes.issuperset({"I10", "E11.9"}))
```

Output:

```text
True True
```

### SET-B14 · Membership testing

Check `isdisjoint`: do Medicare patients and Aetna patients share any patient id?

```python
from amerimed import PATIENTS
medicare = {p["patient_id"] for p in PATIENTS if p["insurance"] == "Medicare"}
aetna = {p["patient_id"] for p in PATIENTS if p["insurance"] == "Aetna"}
print(medicare.isdisjoint(aetna))
```

Output:

```text
True
```

### SET-B15 · Creation

Sets are unordered and do not allow duplicates or unhashable items. Show `len({1, 1, 2})` and try to create `{[1, 2]}`.

```python
print(len({1, 1, 2}))
try:
    {[1, 2]}
except TypeError as e:
    print("TypeError:", e)
```

Output:

```text
2
TypeError: cannot use 'list' as a set element (unhashable type: 'list')
```

## Intermediate

### SET-I01 · Operations

Find patients with no encounters: the set of all patient ids minus the set of patient ids in `ENCOUNTERS`.

```python
from amerimed import ENCOUNTERS, PATIENTS
print({p["patient_id"] for p in PATIENTS} - {e["patient_id"] for e in ENCOUNTERS})
```

Output:

```text
{108}
```

### SET-I02 · Operations

Find encounters that have no claim (encounter ids minus claim encounter ids) and claims whose encounter id doesn't exist.

```python
from amerimed import CLAIMS, ENCOUNTERS
enc = {e["encounter_id"] for e in ENCOUNTERS}
claimed = {c["encounter_id"] for c in CLAIMS}
print(sorted(enc - claimed), sorted(claimed - enc))
```

Output:

```text
[1008, 1010] []
```

### SET-I03 · Comprehensions

Build the set of patient ids that had a Denied claim using a set comprehension that joins CLAIMS to ENCOUNTERS.

```python
from amerimed import CLAIMS, ENCOUNTERS
enc_pid = {e["encounter_id"]: e["patient_id"] for e in ENCOUNTERS}
print({enc_pid[c["encounter_id"]] for c in CLAIMS if c["status"] == "Denied"})
```

Output:

```text
{102, 103}
```

### SET-I04 · Operations

Use set operations on drug lists: which drugs do patients 101 and 102 both take? Which does 101 take that 102 doesn't?

```python
from amerimed import PRESCRIPTIONS

def drugs(pid):
    return {r["drug"] for r in PRESCRIPTIONS if r["patient_id"] == pid}

print(drugs(101) & drugs(102), drugs(101) - drugs(102))
```

Output:

```text
{'Lisinopril'} {'Metformin'}
```

### SET-I05 · Modification

Use in-place operators: `on_call = {"Nair", "Reed"}`; `|=` add `{"Kim"}`, `&=` keep only `{"Reed", "Kim", "Ortiz"}`,
`-=` remove `{"Kim"}`. Print after each.

```python
on_call = {"Nair", "Reed"}
on_call |= {"Kim"}
print(sorted(on_call))
on_call &= {"Reed", "Kim", "Ortiz"}
print(sorted(on_call))
on_call -= {"Kim"}
print(sorted(on_call))
```

Output:

```text
['Kim', 'Nair', 'Reed']
['Kim', 'Reed']
['Reed']
```

### SET-I06 · Membership testing

Validate a list of submitted ICD-10 codes against the known codes (`ICD10_CODES` keys): print the invalid ones using a set
difference. Codes: `["I10", "E11.9", "Z00.0", "R50.9", "ABC"]`.

```python
from amerimed import ICD10_CODES
print(sorted(set(["I10", "E11.9", "Z00.0", "R50.9", "ABC"]) - ICD10_CODES.keys()))
```

Output:

```text
['ABC', 'Z00.0']
```

### SET-I07 · Operations

Find providers who saw BOTH Emergency and Outpatient encounters, and providers who saw Emergency only.

```python
from amerimed import ENCOUNTERS

def provs(kind):
    return {e["provider_id"] for e in ENCOUNTERS if e["type"] == kind}

er, op = provs("Emergency"), provs("Outpatient")
print(er & op, er - op - provs("Inpatient"))
```

Output:

```text
{1} {3}
```

### SET-I08 · Comprehensions

Get the set of `(state, insurance)` combinations in PATIENTS and the set of states that have more than one insurer.

```python
from amerimed import PATIENTS
combos = {(p["state"], p["insurance"]) for p in PATIENTS}
print(sorted(combos))
print({s for s, _ in combos if len({i for s2, i in combos if s2 == s}) > 1})
```

Output:

```text
[('CA', 'Cigna'), ('CA', 'Medicaid'), ('FL', 'Medicare'), ('IL', 'Cigna'), ('NY', 'Aetna'), ('NY', 'Self-Pay'), ('TX', 'Aetna'), ('TX', 'Medicare')]
{'CA', 'NY', 'TX'}
```

### SET-I09 · Membership testing

Remove duplicates from a list of patient check-ins `[101, 103, 101, 105, 103, 102]` while keeping first-seen order, using a
`seen` set.

```python
seen, out = set(), []
for pid in [101, 103, 101, 105, 103, 102]:
    if pid not in seen:
        seen.add(pid)
        out.append(pid)
print(out)
```

Output:

```text
[101, 103, 105, 102]
```

### SET-I10 · Frozen sets

Use a `frozenset` as a dict key: map each pair of drugs that interact `frozenset({"Warfarin", "Ibuprofen"})` to a warning.
Look up the pair in either order.

```python
interactions = {frozenset({"Warfarin", "Ibuprofen"}): "bleeding risk",
                frozenset({"Lisinopril", "Potassium"}): "hyperkalemia"}
print(interactions[frozenset({"Ibuprofen", "Warfarin"})], interactions.get(frozenset({"Metformin", "Warfarin"}), "none"))
```

Output:

```text
bleeding risk none
```

### SET-I11 · Operations

Compute the Jaccard similarity of two patients' diagnosis code sets (|A∩B| / |A∪B|) for patients 101 and 102 (join
DIAGNOSES to ENCOUNTERS).

```python
from amerimed import DIAGNOSES, ENCOUNTERS
enc_pid = {e["encounter_id"]: e["patient_id"] for e in ENCOUNTERS}

def codes(pid):
    return {c for eid, c in DIAGNOSES if enc_pid[eid] == pid}

a, b = codes(101), codes(102)
print(a, b, round(len(a & b) / len(a | b), 2))
```

Output:

```text
{'I10', 'E11.9'} {'R50.9', 'I10'} 0.33
```

### SET-I12 · Operations

Combine several sets at once: union of the patient sets for each provider using `set().union(*list_of_sets)`, and the
intersection of the patient sets of providers 1 and 2 and 3 using `set.intersection(*...)`.

```python
from amerimed import ENCOUNTERS
per_prov = [{e["patient_id"] for e in ENCOUNTERS if e["provider_id"] == pid} for pid in (1, 2, 3)]
print(sorted(set().union(*per_prov)), set.intersection(*per_prov))
```

Output:

```text
[101, 102, 103, 105, 106, 107] set()
```

### SET-I13 · Membership testing

Write `has_all_required(record, required)` that returns the missing required fields as a set (keys whose value is missing
or None). Required: `{"patient_id", "name", "phone", "email"}`. Run it on all PATIENTS.

```python
from amerimed import PATIENTS
required = {"patient_id", "name", "phone", "email"}

def missing(record):
    return required - {k for k, v in record.items() if v is not None}

for p in PATIENTS:
    if m := missing(p):
        print(p["patient_id"], m)
```

Output:

```text
104 {'email'}
106 {'phone'}
```

### SET-I14 · Comprehensions

Find the months (YYYY-MM) in which each encounter type occurred: build `{type: set_of_months}` and print the types that
occurred in every month.

```python
from amerimed import ENCOUNTERS
months = {}
for e in ENCOUNTERS:
    months.setdefault(e["type"], set()).add(e["date"][:7])
all_months = {e["date"][:7] for e in ENCOUNTERS}
print({t: sorted(m) for t, m in months.items()})
print([t for t, m in months.items() if m == all_months])
```

Output:

```text
{'Outpatient': ['2024-01', '2024-02', '2024-03'], 'Inpatient': ['2024-01', '2024-02'], 'Emergency': ['2024-01', '2024-03']}
['Outpatient']
```

### SET-I15 · Creation

Sets compare by membership: show `{1, 2, 3} == {3, 2, 1}`, and use sets to check if two lists of drug orders contain the
same drugs regardless of order and duplicates.

```python
order_a = ["Metformin", "Lisinopril", "Metformin"]
order_b = ["Lisinopril", "Metformin"]
print({1, 2, 3} == {3, 2, 1}, set(order_a) == set(order_b), order_a == order_b)
```

Output:

```text
True True False
```

## Advanced

### SET-A01 · Operations

Build an inverted index: for every word in a set of clinical notes, a set of note ids containing it. Then answer the query
"fever AND cough NOT night" with set operations.

```python
notes = {1: "fever and cough for three days", 2: "cough worse at night", 3: "fever resolved cough remains",
         4: "night sweats and fever"}
index = {}
for nid, text in notes.items():
    for w in set(text.split()):
        index.setdefault(w, set()).add(nid)
print((index["fever"] & index["cough"]) - index["night"])
```

Output:

```text
{1, 3}
```

### SET-A02 · Comprehensions

Find "care gaps": patients on Lisinopril or with an I10 diagnosis (hypertensive) who have NO vitals reading with
systolic < 140 (never controlled). Combine sets from PRESCRIPTIONS, DIAGNOSES/ENCOUNTERS and VITALS.

```python
from amerimed import DIAGNOSES, ENCOUNTERS, PRESCRIPTIONS, VITALS
enc_pid = {e["encounter_id"]: e["patient_id"] for e in ENCOUNTERS}
hypertensive = ({r["patient_id"] for r in PRESCRIPTIONS if r["drug"] == "Lisinopril"}
                | {enc_pid[eid] for eid, c in DIAGNOSES if c == "I10"})
controlled = {v["patient_id"] for v in VITALS if v["systolic"] < 140}
print(sorted(hypertensive), sorted(hypertensive - controlled))
```

Output:

```text
[101, 102, 106] [102, 106]
```

### SET-A03 · Frozen sets

Group patients by their exact set of drugs using `frozenset` keys, and find the most common drug "regimen". Then compute
all 2-drug combinations across patients and count them (use `itertools.combinations` on sorted drug sets).

```python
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
```

Output:

```text
[(['Lisinopril', 'Metformin'], 1), (['Atorvastatin', 'Lisinopril'], 1), (['Ibuprofen'], 1), (['Warfarin'], 1), (['Amoxicillin'], 1)]
Counter({('Lisinopril', 'Metformin'): 1, ('Atorvastatin', 'Lisinopril'): 1})
```

### SET-A04 · Membership testing

Benchmark membership tests: look up 1,000 random ids in a list vs a set of 50,000 ids. Print the speed-up factor (rounded)
and explain big-O in a comment.

```python
import random
import timeit
ids = list(range(50_000))
id_set = set(ids)
probes = [random.randrange(100_000) for _ in range(1000)]
t_list = timeit.timeit(lambda: [p in ids for p in probes], number=3)
t_set = timeit.timeit(lambda: [p in id_set for p in probes], number=3)
print("set is much faster:", t_list / t_set > 10)  # list: O(n) scan per lookup; set: O(1) average hash lookup
```

Output:

```text
set is much faster: True
```

### SET-A05 · Operations

Write `diff_records(old, new)` that returns `(added_keys, removed_keys, changed_keys)` as sets for two versions of a
patient dict. Use it to audit changes to patient 104 (new email, removed region, changed phone).

```python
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
```

Output:

```text
({'preferred_language'}, {'region'}, {'email', 'phone'})
```

### SET-A06 · Comprehensions

Two patients are "linked" when they saw the same provider, and links are transitive (A-B and B-C puts A, B, C in one
group). Using sets, merge the per-provider patient sets into connected groups and print each group.

```python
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
```

Output:

```text
[[101, 102, 103, 105, 106, 107], [104]]
```

### SET-A07 · Frozen sets

Implement a set-based "role permissions" check for the EHR: roles map to frozensets of permissions; a user can have several
roles. Write `can(user_roles, *perms)` and test a nurse+billing user against `"view_chart"`, `"edit_claim"`, `"prescribe"`.

```python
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
```

Output:

```text
True True False True
```

### SET-A08 · Operations

Reconcile two lists of claim ids: one from our billing system and one from the payer remittance file. Report matched,
missing at payer, unexpected from payer, and duplicates in either list (sets can't hold duplicates — detect them first).

```python
from collections import Counter
ours = ["C-5001", "C-5002", "C-5003", "C-5004", "C-5004", "C-5007"]
payer = ["C-5001", "C-5002", "C-5004", "C-5009", "C-5009"]
dup = {k for lst in (ours, payer) for k, n in Counter(lst).items() if n > 1}
a, b = set(ours), set(payer)
print("matched", sorted(a & b))
print("missing at payer", sorted(a - b))
print("unexpected", sorted(b - a))
print("duplicates", sorted(dup))
```

Output:

```text
matched ['C-5001', 'C-5002', 'C-5004']
missing at payer ['C-5003', 'C-5007']
unexpected ['C-5009']
duplicates ['C-5004', 'C-5009']
```

### SET-A09 · Comprehensions

Use set comprehensions with conditions across nested data: find all `(provider_name, drug)` pairs where a provider saw a
patient who is prescribed that drug.

```python
from amerimed import ENCOUNTERS, PRESCRIPTIONS, PROVIDERS
prov_name = {p["provider_id"]: p["name"] for p in PROVIDERS}
pairs = {(prov_name[e["provider_id"]], r["drug"]) for e in ENCOUNTERS for r in PRESCRIPTIONS
         if r["patient_id"] == e["patient_id"]}
for p in sorted(pairs):
    print(p)
```

Output:

```text
('Dr. Laura Kim', 'Atorvastatin')
('Dr. Laura Kim', 'Lisinopril')
('Dr. Priya Nair', 'Atorvastatin')
('Dr. Priya Nair', 'Lisinopril')
('Dr. Priya Nair', 'Metformin')
('Dr. Priya Nair', 'Warfarin')
('Dr. Samuel Ortiz', 'Ibuprofen')
('Dr. Thomas Reed', 'Amoxicillin')
('Dr. Thomas Reed', 'Lisinopril')
('Dr. Thomas Reed', 'Metformin')
```

### SET-A10 · Membership testing

Explain hashing requirements: create a `PatientKey` class with `__eq__` but no `__hash__` and try to put it in a set. Then
implement `__hash__` consistently (based on patient_id) and show that two equal keys collapse into one set element.

```python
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
```

Output:

```text
TypeError: cannot use '10_sets._.<locals>.NoHash' as a set element (unhashable type: 'NoHash')
2
```

### SET-A11 · Operations

Compute a Venn summary of three payer groups (patients with Medicare claims, Aetna claims, Denied claims): print the
count in each of the 7 regions (only A, A∩B only, A∩B∩C, ...).

```python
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
```

Output:

```text
Medicare & Aetna & Denied []
Medicare & Aetna          []
Medicare & Denied         []
Medicare                  [101, 106]
Aetna & Denied            [102]
Aetna                     [105]
Denied                    [103]
```

### SET-A12 · Modification

Explain why mutating a set while iterating raises an error; then remove all patient ids below 105 from a set safely using a
comprehension and using `-=` with a computed set.

```python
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
```

Output:

```text
RuntimeError: Set changed size during iteration
{105, 106}
{105, 106}
```

### SET-A13 · Comprehensions

Find "doctor shopping" patterns: patients who saw 2+ different providers within 30 days. Use sets of provider ids per patient
built from a sliding comparison of encounter dates.

```python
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
```

Output:

```text
[101]
```

### SET-A14 · Frozen sets

Find all distinct "symptom clusters" (sets of symptoms) reported by patients and identify clusters that are subsets of
other clusters (redundant), using frozensets and `<`.

```python
reports = [{"fever", "cough"}, {"fever", "cough", "fatigue"}, {"chest pain"}, {"cough", "fever"}, {"fatigue"}]
clusters = {frozenset(r) for r in reports}
redundant = {a for a in clusters for b in clusters if a < b}
print(len(clusters), [sorted(c) for c in redundant])
```

Output:

```text
4 [['cough', 'fever'], ['fatigue']]
```

### SET-A15 · Operations

Implement your own minimal `OrderedSet` class (keeps insertion order) on top of a dict, supporting `add`, `discard`,
`__contains__`, `__iter__`, `__len__` and `|`. Use it to collect states in first-seen order.

```python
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
```

Output:

```text
OrderedSet(['TX', 'NY', 'IL', 'CA', 'FL']) 5 True OrderedSet(['TX', 'NY', 'IL', 'CA', 'FL', 'WA'])
```

## Expert

### SET-E01 · Set operations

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
```

```python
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
```

Output:

```text
{'never_seen': {108}, 'seen_not_billed': {107, 103}, 'diabetic_no_metformin': set(), 'on_meds_no_visit_q1': set(), 'any_gap': {107, 108, 103}}
```

### SET-E02 · Frozen sets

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
```

```python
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
```

Output:

```text
{101: [('Ibuprofen', 'Lisinopril', 'kidney risk'), ('Lisinopril', 'Metformin', 'monitor glucose')]}
```

### SET-E03 · Set comprehensions and membership testing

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
```

```python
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
```

Output:

```text
set is 257x faster
```

### SET-E04 · Modification (add, discard, update in place)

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
```

```python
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
```

Output:

```text
{'B': {102, 103}}
room A is full
1 is already admitted
```

### SET-E05 · Symmetric difference (data reconciliation)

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
```

```python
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
```

Output:

```text
{'only_a': {106, 107, 108}, 'only_b': {109, 110}, 'both': {101, 102, 103, 104, 105}, 'mismatch': {106, 107, 108, 109, 110}, 'jaccard': 0.5}
```
