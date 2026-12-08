# 19 · OOP Inheritance

[All topics](README.md) · [Practice data](DATA_GUIDE.md) · Study material: [python-object-oriented-programming/oop-inheritance](https://github.com/tinitiateprime/python/tree/main/python-object-oriented-programming/oop-inheritance)

Subtopics: single inheritance, multiple inheritance, multi-level inheritance, overriding, the super() function, and constructors in single, multiple and multi-level inheritance.

Put `amerimed.py` in the same folder as your answer file and start with `from amerimed import *` whenever a question uses PATIENTS, ENCOUNTERS, CLAIMS or the other practice data.

## Beginner

### INH-B01 · Single inheritance

Create `class Person` with a method `introduce()` returning `"I am <name>"`, and `class Patient(Person)` with no body. Create a
Patient and call `introduce()`.

### INH-B02 · Single inheritance

Add a method `book_visit()` to `Patient` only. Show that a `Patient` has both methods but a plain `Person` has no `book_visit`.

### INH-B03 · Overriding

`Person.role()` returns `"person"`. Override it in `Nurse(Person)` to return `"nurse"`. Call `role()` on both.

### INH-B04 · super() function

Override `introduce()` in `Doctor(Person)` to call the parent's version with `super()` and append the specialty:
`"I am Dr. Priya Nair, Cardiology"`.

### INH-B05 · Single inheritance with constructors

`Staff(name, staff_id)`; `Nurse(Staff)` adds `ward` and must call `super().__init__(name, staff_id)`. Print all attributes of
a nurse.

### INH-B06 · Single inheritance with constructors

Show what happens if the child's `__init__` forgets to call `super().__init__`: accessing a parent attribute raises
AttributeError.

### INH-B07 · Multi-level inheritance

Create `Person -> Staff -> Nurse` (each level adds one method: `introduce`, `clock_in`, `give_meds`). Call all three on a Nurse.

### INH-B08 · Multiple inheritance

Create `class Researcher` with `publish()` and `class Clinician` with `treat()`, and `class ClinicianScientist(Clinician,
Researcher)`. Call both methods on one object.

### INH-B09 · isinstance and issubclass

For `Person -> Staff -> Nurse`, print `isinstance(nurse, Person)`, `isinstance(person, Nurse)`, `issubclass(Nurse, Staff)`.

### INH-B10 · Overriding

`Encounter.bill()` returns `charge`. Override it in `EmergencyEncounter` to add a $250 facility fee. Bill encounter 1003 as
both types.

### INH-B11 · Inheritance of class attributes

A class attribute `Staff.hospital = "AmeriMed"` is inherited by `Nurse`. Override it in `ContractNurse` with `"Agency"`.
Print the value for all three classes.

### INH-B12 · Single inheritance

Use inheritance to avoid repetition: `Claim` stores `claim_id`, `billed`, `paid` with a `balance()` method; `MedicareClaim`
and `CommercialClaim` inherit everything and only set a class attribute `payer_type`. Print balances and payer types.

### INH-B13 · Method resolution order

Print `Nurse.__mro__` (class names only) for `Person -> Staff -> Nurse`, and `Nurse.mro()`.

### INH-B14 · Overriding

Override `__str__` in a subclass: `Patient.__str__` returns the name; `InPatient.__str__` returns `"<name> [Room 204]"` using
`super().__str__()`.

### INH-B15 · Inheriting from built-ins

Create `class PatientList(list)` with an extra method `ids()` that returns the patient ids of the dicts it holds. Fill it with
PATIENTS and use both list methods and `ids()`.

## Intermediate

### INH-I01 · Multi-level inheritance with constructors

Build `Person(name) -> Staff(name, staff_id) -> Doctor(name, staff_id, specialty)` where every level calls `super().__init__`
and prints `"init <Class>"`. Show the order of constructor calls.

### INH-I02 · Multiple inheritance with constructors

`Clinician(license_no)` and `Researcher(grant_id)` both have constructors. Make `ClinicianScientist(name, license_no,
grant_id)` initialise both parents by calling each parent's `__init__` explicitly, and print the attributes.

### INH-I03 · Cooperative multiple inheritance

Rewrite the previous question using cooperative `super().__init__(**kwargs)` in every class so one `super()` chain
initialises everything. Print the MRO and the attributes.

### INH-I04 · Method resolution order

The diamond problem: `Staff` has `shift()`; `Nurse(Staff)` and `Pharmacist(Staff)` both override it; `NursePharmacist(Nurse,
Pharmacist)`. Which `shift()` runs? Print the MRO, then swap the base order and compare.

### INH-I05 · super() function

In the diamond above, make every `shift()` call `super().shift()` and combine the results, so each class contributes exactly
once (`Nurse > Pharmacist > Staff`). Show the combined string.

### INH-I06 · Overriding

Build an `Encounter` hierarchy with a template method: `Encounter.summary()` calls `self.details()` (overridden in
`Outpatient`, `Inpatient`, `Emergency`). Create the right subclass for every row in ENCOUNTERS and print summaries.

### INH-I07 · Mixins

Write mixins `JsonMixin` (adds `to_json()` using `vars(self)`) and `TimestampMixin` (adds `touch()` storing an `updated` string).
Combine them with a `Claim` base class into `AuditedClaim(JsonMixin, TimestampMixin, Claim)`.

### INH-I08 · Abstract base classes

Make `Payer` an abstract base class with abstract method `coverage_rate()` and a concrete `payer_share(charge)`. Subclasses
`Medicare`, `Aetna`. Show the abstract class can't be instantiated and a subclass missing the method can't either.

### INH-I09 · Overriding built-in behaviour

Subclass `dict` as `DefaultZeroDict` overriding `__missing__` to return 0, and use it to count encounters per provider. Then
subclass `UserDict` for a `VitalsDict` that rejects negative values in `__setitem__`.

### INH-I10 · Multi-level inheritance

Model `Account -> PatientAccount -> InsuredPatientAccount`. Each level overrides `amount_due()` adding a rule: base = charges
- payments; patient level adds a $25 statement fee if due > 0; insured level subtracts the insurer's expected payment
first. Compute for encounter 1002 (charge 5400, insurer pays 4860).

### INH-I11 · super() function

Show that `super()` follows the MRO of the INSTANCE, not the class where it is written: in `A -> B, C -> D(B, C)`, `B.hello`
calls `super().hello()` which reaches `C`, not `A`, when called on a `D` object.

### INH-I12 · Polymorphism via inheritance

Write a function `process_all(staff_list)` that calls `daily_tasks()` on a mixed list of `Nurse`, `Doctor` and `Pharmacist`
objects (all inheriting from `Staff`, which provides a default). One subclass does not override it.

### INH-I13 · Overriding with extended signature

Override a method while keeping it compatible (Liskov): base `Report.render(rows)`; subclass `PagedReport.render(rows,
page_size=3)` adds an optional parameter. Show both work when called with only `rows`.

### INH-I14 · Class methods and inheritance

A `@classmethod from_row(cls, row)` defined in a base `Record` class should build instances of whichever subclass calls it.
Create `PatientRecord` and `ProviderRecord` and build them from the amerimed data via the inherited classmethod.

### INH-I15 · Preventing overriding

Use `typing.final` to mark a method and a class as final (checked by type checkers), and enforce it at runtime with
`__init_subclass__` that raises if a subclass overrides `audit_id()`.

## Advanced

### INH-A01 · Cooperative multiple inheritance

Build validators as cooperative mixins: `RequiredFields`, `PositiveAmounts`, `KnownPayer` each implement `validate(self, row)`
that appends errors and calls `super().validate(row)`. A `ClaimValidator(RequiredFields, PositiveAmounts, KnownPayer, Base)`
runs all. Validate every claim plus two bad rows.

### INH-A02 · Template method

Implement an ETL base class `Importer` with a fixed `run(lines)` algorithm (parse -> validate -> transform -> load) where
`parse` and `transform` are abstract and `validate` has a default. Write `IntakeImporter` for INTAKE_LINES and
`ClaimCsvImporter` for CSV claim lines. Report loaded and rejected rows.

### INH-A03 · Inheritance vs composition

The "Square/Rectangle" problem in healthcare: `ReadOnlyChart(Chart)` that raises on `add_note` breaks code expecting a `Chart`
(Liskov violation). Show the failing client code, then redesign with composition (a `ChartView` that wraps a Chart and
only exposes read methods).

### INH-A04 · Abstract properties

Define an abstract base `Device` with abstract property `reading_unit` and abstract method `read()`; a concrete `@classmethod`
`create(kind)` factory that picks a subclass by `kind` from `__subclasses__()`. Implement `Thermometer` and `BpCuff`.

### INH-A05 · Exception hierarchies

Design an exception hierarchy using inheritance: `EHRError` -> `ValidationError` -> (`MissingFieldError`, `RangeError`),
`EHRError` -> `AccessError`. Catch at different levels and show which handler runs for each raised error, and that
`MissingFieldError` can carry the field name.

### INH-A06 · Generic base classes

Write a generic `Repository[T]` base (using `typing.Generic`) with `add`, `get`, `all`, and subclass it as
`PatientRepo(Repository[Patient])` keyed by `patient_id` and `ClaimRepo(Repository[Claim])` keyed by `claim_id` (each subclass
only defines `key(item)`).

### INH-A07 · Method resolution order

Show a class hierarchy that Python refuses to create because no consistent MRO exists (`class X(A, B)`, `class Y(B, A)`,
`class Z(X, Y)`). Catch the TypeError and explain C3 linearization in one comment.

### INH-A08 · Overriding special methods

Subclass `int` as `PainScore` that only accepts 0-10 (validate in `__new__`, since ints are immutable) and override `__add__`
to clamp results to 10 and return a `PainScore`. Show `PainScore(8) + 5`.

### INH-A09 · Plugin inheritance

Use `__init_subclass__(code=...)` class keyword arguments to auto-register encounter types: `class Telehealth(Encounter,
code="TH", follow_up=10)`. Look up classes by code and list all registered types with their follow-up days.

### INH-A10 · Delegation

Implement `ProxyRecord` that wraps any record object and delegates attribute access via `__getattr__`, but logs each access
and blocks attributes listed in `HIDDEN = {"ssn"}`. Compare with inheritance: why can't a subclass "hide" a parent
attribute as cleanly?

### INH-A11 · Inheritance testing

Write a reusable test mixin `PayerContract` with test methods every Payer subclass must pass (share between 0 and charge,
zero charge -> zero share). Apply it to `MedicareTests` and `AetnaTests` (`unittest.TestCase`) and run the suite.

### INH-A12 · Dataclass inheritance

Use dataclass inheritance: `@dataclass class Encounter(encounter_id, patient_id, date)` and `@dataclass class
InpatientEncounter(Encounter)` adding `admit_date`, `discharge_date` and a property `length_of_stay`. Explain the
"non-default argument follows default argument" pitfall and solve it with `kw_only=True`.

### INH-A13 · super() with classmethods

Use `super()` inside classmethods: a base `Config.defaults()` returns a dict; `HospitalConfig.defaults()` extends it with
`super().defaults()`, and `AustinConfig` extends again. Show the merged config for each level.

### INH-A14 · Equality and inheritance

Equality can break across a hierarchy: `Patient.__eq__` compares `patient_id`; `VipPatient(Patient)` overrides `__eq__` to
also compare `tier`. Show that `p == vip` and `vip == p` disagree (asymmetric), then fix it by comparing `type(self) is
type(other)` (or returning `NotImplemented` for different types).

### INH-A15 · Design review

Refactor a deep, fragile hierarchy `Staff -> ClinicalStaff -> Nurse -> ICUNurse -> NightICUNurse` into a flat `Staff` class
composed of a `Role` and a `Shift` object (composition over inheritance). Show that adding "Day ER Nurse" no longer needs a new
class, and print badges for several combinations.

## Expert

Expert questions are job-ready challenges: each one combines several ideas, has traps in the data and ends with **acceptance checks**. Paste the checks under your answer and run it: if every `assert` passes, your answer is correct.

### INH-E01 · Multiple inheritance (MRO and cooperative super)

Build staff classes with **cooperative** multiple inheritance: `Staff(name, **kw)`, `Clinician(license, **kw)`,
`Manager(reports, **kw)` and `ClinicalManager(Clinician, Manager)`. Every `__init__` takes `**kw` and calls
`super().__init__(**kw)` so each base runs exactly once. Each class adds to `describe()` via `super().describe()`.
Show the MRO, prove `Staff.__init__` runs once (count calls), and explain why `describe()` lists "manages" before
"license" even though `Clinician` comes first in the MRO.

Acceptance checks:

```python
cm = ClinicalManager(name="Dr. Priya Nair", license="TX-1234", reports=["Reed", "Kim"])
assert [c.__name__ for c in ClinicalManager.__mro__] == ["ClinicalManager", "Clinician", "Manager", "Staff", "object"]
assert Staff.init_calls == 1
assert cm.describe() == "Dr. Priya Nair | manages 2 | license TX-1234 | clinical lead"
assert isinstance(cm, Manager) and isinstance(cm, Clinician)
```

### INH-E02 · Overriding (abstract base classes)

Use `abc.ABC` to define `Notifier` with an abstract `send(to, message) -> bool` and a concrete template method
`notify(patient, message)` that picks the contact field (`contact_field` class attribute), skips patients without it
(returns `"skipped"`), calls `send` and returns `"sent"`/`"failed"`. Implement `EmailNotifier` and `SmsNotifier`
(SMS fails for messages over 160 characters). Show that instantiating `Notifier` or a subclass that forgets `send`
raises `TypeError`. Notify every patient with both.

Acceptance checks:

```python
from amerimed import PATIENTS
email, sms = EmailNotifier(), SmsNotifier()
assert [email.notify(p, "Reminder") for p in PATIENTS].count("skipped") == 1
assert sms.notify(PATIENTS[5], "Reminder") == "skipped"            # David Wilson has no phone
assert sms.notify(PATIENTS[0], "x" * 161) == "failed" and sms.notify(PATIENTS[0], "Hi") == "sent"
assert email.outbox[0] == ("maria.lopez@example.com", "Reminder")
for cls in (Notifier, Broken):
    try:
        cls(); raise AssertionError
    except TypeError:
        pass
```

### INH-E03 · Multi-level inheritance (extending built-ins)

Subclass `dict` as `CaseInsensitiveDict` so `d["ICD10"]`, `d["icd10"]` and `"Icd10" in d` all work, while
remembering the original key spelling for iteration. **Trap:** `dict.__init__`, `update`, `get`, `setdefault` and `pop`
do not call your `__setitem__`/`__getitem__`; override them (or inherit from `collections.UserDict`). Then make a
second level `AuditedDict(CaseInsensitiveDict)` that records every write.

Acceptance checks:

```python
d = CaseInsensitiveDict({"Insurance": "Medicare"}, State="TX")
assert d["insurance"] == "Medicare" and d.get("STATE") == "TX" and "state" in d
d.update({"STATE": "NY"}); assert d["state"] == "NY" and len(d) == 2
assert list(d) == ["Insurance", "STATE"]
assert d.setdefault("REGION", "North") == "North" and d.pop("region") == "North" and "Region" not in d
a = AuditedDict(); a["Phone"] = "1"; a.update(phone="2")
assert a.writes == [("Phone", "1"), ("phone", "2")] and a["PHONE"] == "2"
```

### INH-E04 · The super() function (mixins)

Write reusable mixins and combine them with a base `Record` class: `TimestampMixin` (adds `created_at` in `__init__`
from an injectable clock), `ValidateMixin` (calls every `validate_<field>` method in `__init__` and collects errors into
a `ValueError`), `JsonMixin` (`to_json()` with sorted keys, dates as ISO strings). `PatientRecord(TimestampMixin,
ValidateMixin, JsonMixin, Record)` must work with each mixin calling `super()` so the order of mixins does not break
initialisation.

Acceptance checks:

```python
import datetime as dt, json
clock = lambda: dt.datetime(2024, 4, 1, 9, 30)
p = PatientRecord(clock=clock, patient_id=101, name="Maria Lopez", state="TX")
assert json.loads(p.to_json()) == {"created_at": "2024-04-01T09:30:00", "name": "Maria Lopez", "patient_id": 101, "state": "TX"}
try:
    PatientRecord(clock=clock, patient_id=-1, name="", state="Texas"); raise AssertionError
except ValueError as e:
    assert str(e) == "name: blank; patient_id: must be positive; state: must be 2 letters"
```

### INH-E05 · Composition vs inheritance

A junior developer made `class Hospital(list)` so a hospital "is a list of wards". Explain in comments why that leaks
the whole list API (`hospital.sort()`, `hospital.clear()`, `hospital + [...]`), then redesign with **composition**:
`Hospital` *has* wards, exposes only `add_ward`, `find_bed()`, `occupancy()` and iteration, and delegates to `Ward`
objects. `find_bed(prefer)` returns the first ward with space, trying the preferred ward first.

Acceptance checks:

```python
h = Hospital("AmeriMed")
h.add_ward(Ward("ICU", 2)); h.add_ward(Ward("ER", 3)); h.add_ward(Ward("Peds", 1))
for pid in (101, 102):
    h.admit(pid, prefer="ICU")
assert h.admit(103, prefer="ICU") == "ER"
assert h.occupancy() == {"ICU": "2/2", "ER": "1/3", "Peds": "0/1"}
assert not hasattr(h, "sort") and not hasattr(h, "clear")
assert [w.name for w in h] == ["ICU", "ER", "Peds"]
```
