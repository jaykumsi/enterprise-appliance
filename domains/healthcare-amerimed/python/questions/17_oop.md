# 17 · Python OOP Basics

[All topics](README.md) · [Practice data](DATA_GUIDE.md) · Study material: [python-object-oriented-programming/python-oop](https://github.com/tinitiateprime/python/tree/main/python-object-oriented-programming/python-oop)

Subtopics: class and object, constructor, private variables, encapsulation, inheritance and polymorphism.

Put `amerimed.py` in the same folder as your answer file and start with `from amerimed import *` whenever a question uses PATIENTS, ENCOUNTERS, CLAIMS or the other practice data.

## Beginner

### OOP-B01 · Class and object

Define an empty class `Patient`, create two objects, give each a `name` attribute and print both names and
`type(obj).__name__`.

### OOP-B02 · Constructor

Write `class Patient` with `__init__(self, patient_id, name, insurance)` that stores the three attributes. Create a
patient from `PATIENTS[0]` and print its attributes.

### OOP-B03 · Methods

Add a method `describe(self)` to `Patient` that returns `"Maria Lopez (101) - Medicare"`. Create objects for all PATIENTS
and print each description.

### OOP-B04 · Constructor

Write `class Ward` with `__init__(self, name, capacity)` and an attribute `patients = []` created in the constructor.
Create ICU (capacity 2) and print its attributes.

### OOP-B05 · Methods

Add methods `admit(pid)` and `discharge(pid)` to `Ward`, plus `is_full()`. Admit two patients to ICU (capacity 2), check
`is_full()`, discharge one and check again.

### OOP-B06 · Class attributes

Add a class attribute `hospital = "AmeriMed Healthcare"` to `Patient`. Show it is shared by all objects and accessible from
the class.

### OOP-B07 · Class and object

Show that each object has its own instance attributes: create two `Ward` objects and admit a patient only to the first.
Print both patient lists.

### OOP-B08 · Private variables

Write `class Account` with a "private" attribute `__balance` (name mangling). Show that `acct.__balance` raises
AttributeError but a method `get_balance()` works.

### OOP-B09 · Encapsulation

Write `class PatientBill` with a protected `_total` and methods `add_charge(amount)` (rejects negative amounts) and
`total()`. Add 180, 320 and -50 and print the total.

### OOP-B10 · Inheritance

Write a base class `Person(name)` with `greet()` and a subclass `Doctor(Person)` that adds `specialty`. Create a doctor from
`PROVIDERS[0]` and call `greet()`.

### OOP-B11 · Polymorphism

Write classes `Outpatient`, `Inpatient`, `Emergency` each with a method `follow_up_days()` (7, 14, 3). Loop over a list of
one of each and print the result — the same method call works on all.

### OOP-B12 · Class and object

Use `isinstance` to check whether an object is a `Patient`, and `hasattr` / `getattr` / `setattr` to read and set an
attribute by name.

### OOP-B13 · Constructor

Give `Prescription(drug, dose_mg, days=30)` a default argument, and a method `total_mg()`. Create two prescriptions (one with
the default) and print the totals.

### OOP-B14 · Methods

Write `class Vital` with `systolic`, `diastolic` and a method `is_high()` (>= 140 or >= 90). Build Vital objects from VITALS
and print which are high.

### OOP-B15 · Class and object

Print `vars(obj)` (the instance `__dict__`) for a `Patient` object, and add a new attribute at runtime.

## Intermediate

### OOP-I01 · Encapsulation

Use `@property` to expose `age` computed from `dob` (as of 2024-06-01) on a `Patient` class, and a property with a setter for
`email` that validates `@`. Try setting an invalid email.

### OOP-I02 · Class methods

Add a `@classmethod from_dict(cls, row)` to `Patient` that builds an object from a PATIENTS row, and a `@staticmethod
is_valid_state(code)`. Build all patients and validate their states.

### OOP-I03 · Class attributes

Use a class attribute as a counter of created objects (`Encounter.count`) and to give each encounter an auto-incremented id.
Show the pitfall of `self.count += 1` (creates an instance attribute) vs `Encounter.count += 1`.

### OOP-I04 · Composition

Model composition: a `Hospital` has many `Ward` objects; each Ward has many patient ids. Implement `Hospital.admit(pid,
ward_name)` and `Hospital.census()` returning `{ward: count}`.

### OOP-I05 · Polymorphism

Write an abstract-like base `Payer` with `copay(charge)` raising `NotImplementedError`, and subclasses `Medicare` (20%),
`Medicaid` (0), `Commercial(rate)`. Compute copays for every encounter using the patient's payer object.

### OOP-I06 · Inheritance

Write `Staff(name, staff_id)` and subclasses `Nurse(ward)` and `Doctor(specialty)`, each overriding `role()` and using
`super().__init__`. Add a `badge()` method in `Staff` that uses `self.role()`.

### OOP-I07 · Private variables

Show how name mangling works: print `obj.__dict__` for a class with `self.__ssn`, access it as `obj._Patient__ssn`, and
explain in a comment why mangling exists (avoid clashes in subclasses), not security.

### OOP-I08 · Encapsulation

Write `class Claim` where `status` can only change through methods `pay(amount)`, `deny(reason)` following rules: only
Pending claims can be paid or denied; paying more than billed raises ValueError. Use a read-only property for `status`.

### OOP-I09 · Class and object

Implement `__str__` and `__repr__` for `Patient` so `print(p)` shows `Maria Lopez (101)` and `repr(p)` shows
`Patient(patient_id=101, name='Maria Lopez')`. Print a list of patients (which uses repr).

### OOP-I10 · Equality

Implement `__eq__` and `__hash__` for `Patient` based on `patient_id` so duplicates collapse in a set and `in` works on lists.

### OOP-I11 · Dataclasses

Rewrite `Encounter` as a `@dataclass` with fields `encounter_id, patient_id, type, charge: float | None = None`. Build
objects from ENCOUNTERS with `Encounter(**row)` after filtering keys, and sort them by charge.

### OOP-I12 · Polymorphism

Duck typing: write `print_all(items)` that calls `.summary()` on anything. Pass it a `Patient`, a `Claim` and a plain
object without `summary` — handle the missing method gracefully with `getattr`.

### OOP-I13 · Class methods

Use a classmethod as an alternative constructor `Vital.from_string("101,2024-01-05,128/82,72")` that parses a CSV-like string.
Build Vitals from three strings.

### OOP-I14 · Encapsulation

Use `__slots__` on a `Bed` class to prevent typos creating new attributes (`bed.occupid = True` should fail). Show the error.

### OOP-I15 · Class and object

Build a `Clinic` class that loads providers and encounters from the amerimed data and has methods
`provider_load()` -> `{provider_name: visits}` and `busiest()` -> name.

## Advanced

### OOP-A01 · Abstract classes

Use `abc.ABC` and `@abstractmethod` to define `Notifier` with `send(patient, message)`. Implement `SmsNotifier` (needs phone)
and `EmailNotifier` (needs email). Show that `Notifier()` cannot be instantiated and send a reminder to every patient using
whichever channel they support.

### OOP-A02 · Design

Model a bed-management system: `Bed(bed_id, ward, occupied_by)`, `Ward` with beds, and `BedManager` with `assign(pid,
ward)` (first free bed), `release(pid)`, `transfer(pid, ward)` (atomic: don't release the old bed if the new ward is full).
Raise custom exceptions. Run a scenario.

### OOP-A03 · Descriptors

Write a reusable descriptor `Range(min, max)` that validates numeric attributes on assignment, and use it for `Vital.systolic`
(70-250), `diastolic` (40-150) and `heart_rate` (30-220). Show a valid object and an invalid assignment.

### OOP-A04 · State machine

Implement an `Encounter` state machine: states Scheduled -> CheckedIn -> InProgress -> Completed, or Scheduled/CheckedIn ->
Cancelled. Use a transitions dict and a `transition(to)` method that raises on illegal moves and records history with
timestamps (use a fake clock).

### OOP-A05 · Polymorphism

Use the strategy pattern: a `Scheduler` takes a strategy object to pick the next patient from a waiting list —
`FifoStrategy`, `PriorityStrategy` (lowest ESI), `LongestWaitOverThreshold` (anyone waiting > 60 min first, else priority).
Run all three on the same queue.

### OOP-A06 · Observer pattern

Implement an observer: `PatientChart` notifies subscribers when vitals are recorded. Subscribers: `AlertService` (prints alert
for systolic >= 160), `AuditLog` (stores events). Record three readings and show both subscribers reacted.

### OOP-A07 · Factory

Write a factory `make_payer(name)` backed by a registry populated with a class decorator `@register_payer("Medicare")`.
Adding a new payer class must not require changing the factory. Compute copays for all claims.

### OOP-A08 · Immutability

Create an immutable value object `Money(amount, currency)` with a frozen dataclass storing cents as int, supporting `+`
(same currency only), comparison and a nice `__str__`. Sum all paid claims and show adding USD + EUR raises.

### OOP-A09 · Iteration protocol

Make a `Schedule` class iterable (`__iter__` yielding appointments in time order), sized (`__len__`) and indexable by time
string (`__getitem__`). Add `__contains__` for patient ids. Use it in a for loop and with `in`.

### OOP-A10 · Context manager class

Write a `ChartLock` class usable with `with`: entering acquires a per-patient lock (class-level dict), exiting releases it,
and trying to lock an already-locked chart raises `RuntimeError`. Demonstrate nested use on two different charts and a
conflict.

### OOP-A11 · Repository pattern

Implement `PatientRepository` with an in-memory store (dict) offering `add`, `get`, `find(**criteria)`, `update(pid,
**changes)` and `delete`, returning copies so callers can't mutate the store directly. Prove it with a mutation attempt.

### OOP-A12 · Inheritance vs composition

Show why composition is often better: a `ReportPrinter` should print in CSV or table format. Implement it once with
inheritance (`CsvReport(Report)`, `TableReport(Report)`) and once with a pluggable formatter object. Add a new JSON
format to the composition version without touching existing classes.

### OOP-A13 · Class design

Design classes for an appointment booking domain with clear responsibilities: `Provider` (availability set of slots),
`Appointment` (value object), `BookingService` (book/cancel, prevents double booking for provider and patient, returns
`Appointment`). Write a short scenario including a double-booking attempt.

### OOP-A14 · Cached properties

Use `functools.cached_property` on a `PatientRecord` class for an expensive `total_charges` (count how many times it is
computed), and show how to invalidate it (`del obj.total_charges`) after a new encounter is added.

### OOP-A15 · Metaclass-free registration

Use `__init_subclass__` to automatically register every subclass of `LabTest` with its `code` class attribute, and to enforce
that subclasses define `code` and `normal_range`. Look up tests by code and evaluate results.

## Expert

Expert questions are job-ready challenges: each one combines several ideas, has traps in the data and ends with **acceptance checks**. Paste the checks under your answer and run it: if every `assert` passes, your answer is correct.

### OOP-E01 · Encapsulation (state machine)

Model an encounter's lifecycle as a class with a **guarded state machine**: states `Scheduled -> CheckedIn ->
InProgress -> Closed`, plus `Cancelled` from Scheduled or CheckedIn only. Methods `check_in()`, `start()`, `close(charge)`
and `cancel(reason)` change state; an illegal transition raises `InvalidTransition` naming both states. The state and
history are read-only from outside (properties, no setters). `close` requires a non-negative charge.

Acceptance checks:

```python
e = Encounter(1011, patient_id=101)
e.check_in(); e.start(); e.close(250.0)
assert e.state == "Closed" and e.charge == 250.0
assert [h[1] for h in e.history] == ["Scheduled", "CheckedIn", "InProgress", "Closed"]
try:
    e.cancel("late"); raise AssertionError
except InvalidTransition as err:
    assert "Closed" in str(err) and "Cancelled" in str(err)
try:
    e.state = "Scheduled"; raise AssertionError
except AttributeError:
    pass
c = Encounter(1012, patient_id=102); c.cancel("no show")
assert c.state == "Cancelled" and c.history[-1][2] == "no show"
```

### OOP-E02 · Class and object (class vs instance attributes)

A developer wrote `class Ward: patients = []` and every ward ended up sharing one list. Show the bug, then write a
correct `Ward` with: an instance list of patients, a **class-level** counter `total_admissions` shared by all wards
(updated through the class, not `self.total_admissions += 1`, and explain why in a comment), a class-level `registry`
dict of wards by name, and a `@classmethod get(name)`. Creating two wards with the same name raises `ValueError`.

Acceptance checks:

```python
icu, er = Ward("ICU", beds=2), Ward("ER", beds=3)
icu.admit(101); er.admit(103); er.admit(104)
assert icu.patients == [101] and er.patients == [103, 104]
assert Ward.total_admissions == 3 and "total_admissions" not in vars(icu)
assert Ward.get("ER") is er
try:
    Ward("ICU", beds=1); raise AssertionError
except ValueError:
    pass
icu.admit(102)
try:
    icu.admit(105); raise AssertionError
except OverflowError:
    pass
```

### OOP-E03 · Constructor (alternative constructors and validation)

Write a `Patient` class whose `__init__` validates everything (id > 0, name not blank, dob a real past date,
gender in M/F/X, state a 2-letter code) and stores `dob` as a `datetime.date`. Add alternative constructors:
`from_dict(row)` (for PATIENTS rows), `from_intake(line)` (for INTAKE_LINES, raising `ValueError` on bad lines) and an
`age(on)` method that counts full years correctly around birthdays. Build all PATIENTS and every valid intake line.

Acceptance checks:

```python
import datetime as dt
from amerimed import PATIENTS, INTAKE_LINES
people = [Patient.from_dict(p) for p in PATIENTS]
assert people[0].age(dt.date(2024, 3, 11)) == 39 and people[0].age(dt.date(2024, 3, 12)) == 40
ok = []
for line in INTAKE_LINES:
    try:
        ok.append(Patient.from_intake(line))
    except ValueError:
        pass
assert [p.name for p in ok] == ["Maria Lopez", "James Carter", "Aisha Khan", "Robert Chen"] and ok[1].state == "NY"
for bad in [dict(PATIENTS[0], patient_id=0), dict(PATIENTS[0], dob="2999-01-01"), dict(PATIENTS[0], gender="?")]:
    try:
        Patient.from_dict(bad); raise AssertionError
    except ValueError:
        pass
```

### OOP-E04 · Polymorphism (payer strategies)

Each payer pays differently. Write a `Payer` base class with `pays(billed) -> float` and subclasses:
`PercentPayer(rate)` (pays a percentage), `CapPayer(rate, cap)` (percentage up to a cap per claim),
`DeductiblePayer(rate, deductible)` (patient pays the first `deductible` across **all** claims for that payer object,
then the rate applies; it must remember how much deductible is left). `simulate(claims, payers)` replays CLAIMS in
order and returns expected payment per claim id. Callers must never check the type of a payer.

Acceptance checks:

```python
from amerimed import CLAIMS
payers = {"Medicare": PercentPayer(0.80), "Aetna": CapPayer(0.90, 1000), "Cigna": DeductiblePayer(0.85, 500),
          "Medicaid": DeductiblePayer(1.0, 1000)}
r = simulate(CLAIMS, payers)
assert r["C-5001"] == 144.0 and r["C-5004"] == 256.0
assert r["C-5002"] == 1000.0 and r["C-5006"] == 135.0
assert r["C-5003"] == 637.92 and r["C-5005"] == 7900.0
assert payers["Cigna"].remaining == 0
```

### OOP-E05 · Private variables (name mangling and __slots__)

Write a `MedicalRecordNumber` class that stores the MRN in a name-mangled attribute (`self.__mrn`), exposes only a
masked view (`masked` property: `"***-**-1234"`) and a `matches(candidate)` method using
`hmac.compare_digest` (constant-time comparison). Use `__slots__` so no other attributes can be added. Show that
`obj.__mrn` fails, that `obj._MedicalRecordNumber__mrn` still works (mangling is not security) and that `repr` never
shows the full number.

Acceptance checks:

```python
m = MedicalRecordNumber("123-45-1234")
assert m.masked == "***-**-1234" and m.matches("123-45-1234") and not m.matches("123-45-0000")
assert "123-45" not in repr(m)
try:
    m.__mrn; raise AssertionError
except AttributeError:
    pass
try:
    m.notes = "x"; raise AssertionError
except AttributeError:
    pass
assert m._MedicalRecordNumber__mrn == "123-45-1234"
```
