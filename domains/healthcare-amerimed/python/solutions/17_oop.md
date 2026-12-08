# 17 · Python OOP Basics — instructor solutions

[Instructor index](README.md) · [Student questions](../questions/17_oop.md) · Source: [17_oop.py](17_oop.py)

Reference answers only: any answer that produces the same result is acceptable. Output shown is from an actual run against `amerimed.py`.

## Beginner

### OOP-B01 · Class and object

Define an empty class `Patient`, create two objects, give each a `name` attribute and print both names and
`type(obj).__name__`.

```python
class Patient:
    pass

a, b = Patient(), Patient()
a.name, b.name = "Maria Lopez", "James Carter"
print(a.name, b.name, type(a).__name__)
```

Output:

```text
Maria Lopez James Carter Patient
```

### OOP-B02 · Constructor

Write `class Patient` with `__init__(self, patient_id, name, insurance)` that stores the three attributes. Create a
patient from `PATIENTS[0]` and print its attributes.

```python
from amerimed import PATIENTS

class Patient:
    def __init__(self, patient_id, name, insurance):
        self.patient_id = patient_id
        self.name = name
        self.insurance = insurance

p = Patient(PATIENTS[0]["patient_id"], PATIENTS[0]["name"], PATIENTS[0]["insurance"])
print(p.patient_id, p.name, p.insurance)
```

Output:

```text
101 Maria Lopez Medicare
```

### OOP-B03 · Methods

Add a method `describe(self)` to `Patient` that returns `"Maria Lopez (101) - Medicare"`. Create objects for all PATIENTS
and print each description.

```python
from amerimed import PATIENTS

class Patient:
    def __init__(self, patient_id, name, insurance):
        self.patient_id, self.name, self.insurance = patient_id, name, insurance

    def describe(self):
        return f"{self.name} ({self.patient_id}) - {self.insurance}"

for row in PATIENTS:
    print(Patient(row["patient_id"], row["name"], row["insurance"]).describe())
```

Output:

```text
Maria Lopez (101) - Medicare
James Carter (102) - Aetna
Aisha Khan (103) - Cigna
Robert Chen (104) - Medicaid
Emily Davis (105) - Aetna
David Wilson (106) - Medicare
Sofia Rossi (107) - Cigna
Michael Brown (108) - Self-Pay
```

### OOP-B04 · Constructor

Write `class Ward` with `__init__(self, name, capacity)` and an attribute `patients = []` created in the constructor.
Create ICU (capacity 2) and print its attributes.

```python
class Ward:
    def __init__(self, name, capacity):
        self.name = name
        self.capacity = capacity
        self.patients = []

icu = Ward("ICU", 2)
print(icu.name, icu.capacity, icu.patients)
```

Output:

```text
ICU 2 []
```

### OOP-B05 · Methods

Add methods `admit(pid)` and `discharge(pid)` to `Ward`, plus `is_full()`. Admit two patients to ICU (capacity 2), check
`is_full()`, discharge one and check again.

```python
class Ward:
    def __init__(self, name, capacity):
        self.name, self.capacity, self.patients = name, capacity, []

    def admit(self, pid):
        self.patients.append(pid)

    def discharge(self, pid):
        self.patients.remove(pid)

    def is_full(self):
        return len(self.patients) >= self.capacity

icu = Ward("ICU", 2)
icu.admit(101)
icu.admit(102)
print(icu.patients, icu.is_full())
icu.discharge(101)
print(icu.patients, icu.is_full())
```

Output:

```text
[101, 102] True
[102] False
```

### OOP-B06 · Class attributes

Add a class attribute `hospital = "AmeriMed Healthcare"` to `Patient`. Show it is shared by all objects and accessible from
the class.

```python
class Patient:
    hospital = "AmeriMed Healthcare"

    def __init__(self, name):
        self.name = name

a, b = Patient("Maria"), Patient("James")
print(a.hospital, b.hospital, Patient.hospital)
```

Output:

```text
AmeriMed Healthcare AmeriMed Healthcare AmeriMed Healthcare
```

### OOP-B07 · Class and object

Show that each object has its own instance attributes: create two `Ward` objects and admit a patient only to the first.
Print both patient lists.

```python
class Ward:
    def __init__(self, name):
        self.name, self.patients = name, []

icu, er = Ward("ICU"), Ward("ER")
icu.patients.append(101)
print(icu.patients, er.patients)
```

Output:

```text
[101] []
```

### OOP-B08 · Private variables

Write `class Account` with a "private" attribute `__balance` (name mangling). Show that `acct.__balance` raises
AttributeError but a method `get_balance()` works.

```python
class Account:
    def __init__(self, balance):
        self.__balance = balance

    def get_balance(self):
        return self.__balance

acct = Account(320.0)
try:
    print(acct.__balance)
except AttributeError as e:
    print("AttributeError:", e)
print(acct.get_balance())
```

Output:

```text
AttributeError: 'Account' object has no attribute '__balance'
320.0
```

### OOP-B09 · Encapsulation

Write `class PatientBill` with a protected `_total` and methods `add_charge(amount)` (rejects negative amounts) and
`total()`. Add 180, 320 and -50 and print the total.

```python
class PatientBill:
    def __init__(self):
        self._total = 0.0

    def add_charge(self, amount):
        if amount < 0:
            print("rejected negative charge", amount)
            return
        self._total += amount

    def total(self):
        return self._total

bill = PatientBill()
for amount in (180, 320, -50):
    bill.add_charge(amount)
print(bill.total())
```

Output:

```text
rejected negative charge -50
500.0
```

### OOP-B10 · Inheritance

Write a base class `Person(name)` with `greet()` and a subclass `Doctor(Person)` that adds `specialty`. Create a doctor from
`PROVIDERS[0]` and call `greet()`.

```python
from amerimed import PROVIDERS

class Person:
    def __init__(self, name):
        self.name = name

    def greet(self):
        return f"Hello, I am {self.name}"

class Doctor(Person):
    def __init__(self, name, specialty):
        super().__init__(name)
        self.specialty = specialty

d = Doctor(PROVIDERS[0]["name"], PROVIDERS[0]["specialty"])
print(d.greet(), "-", d.specialty)
```

Output:

```text
Hello, I am Dr. Priya Nair - Cardiology
```

### OOP-B11 · Polymorphism

Write classes `Outpatient`, `Inpatient`, `Emergency` each with a method `follow_up_days()` (7, 14, 3). Loop over a list of
one of each and print the result — the same method call works on all.

```python
class Outpatient:
    def follow_up_days(self):
        return 7

class Inpatient:
    def follow_up_days(self):
        return 14

class Emergency:
    def follow_up_days(self):
        return 3

for visit in (Outpatient(), Inpatient(), Emergency()):
    print(type(visit).__name__, visit.follow_up_days())
```

Output:

```text
Outpatient 7
Inpatient 14
Emergency 3
```

### OOP-B12 · Class and object

Use `isinstance` to check whether an object is a `Patient`, and `hasattr` / `getattr` / `setattr` to read and set an
attribute by name.

```python
class Patient:
    def __init__(self, name):
        self.name = name

p = Patient("Aisha Khan")
print(isinstance(p, Patient), hasattr(p, "email"), getattr(p, "email", "none"))
setattr(p, "email", "aisha.khan@example.com")
print(p.email)
```

Output:

```text
True False none
aisha.khan@example.com
```

### OOP-B13 · Constructor

Give `Prescription(drug, dose_mg, days=30)` a default argument, and a method `total_mg()`. Create two prescriptions (one with
the default) and print the totals.

```python
class Prescription:
    def __init__(self, drug, dose_mg, days=30):
        self.drug, self.dose_mg, self.days = drug, dose_mg, days

    def total_mg(self):
        return self.dose_mg * self.days

print(Prescription("Lisinopril", 10).total_mg(), Prescription("Metformin", 500, 90).total_mg())
```

Output:

```text
300 45000
```

### OOP-B14 · Methods

Write `class Vital` with `systolic`, `diastolic` and a method `is_high()` (>= 140 or >= 90). Build Vital objects from VITALS
and print which are high.

```python
from amerimed import VITALS

class Vital:
    def __init__(self, pid, systolic, diastolic):
        self.pid, self.systolic, self.diastolic = pid, systolic, diastolic

    def is_high(self):
        return self.systolic >= 140 or self.diastolic >= 90

vitals = [Vital(v["patient_id"], v["systolic"], v["diastolic"]) for v in VITALS]
print([v.pid for v in vitals if v.is_high()])
```

Output:

```text
[102, 104, 106]
```

### OOP-B15 · Class and object

Print `vars(obj)` (the instance `__dict__`) for a `Patient` object, and add a new attribute at runtime.

```python
class Patient:
    def __init__(self, pid, name):
        self.pid, self.name = pid, name

p = Patient(105, "Emily Davis")
print(vars(p))
p.allergies = ["Latex"]
print(vars(p))
```

Output:

```text
{'pid': 105, 'name': 'Emily Davis'}
{'pid': 105, 'name': 'Emily Davis', 'allergies': ['Latex']}
```

## Intermediate

### OOP-I01 · Encapsulation

Use `@property` to expose `age` computed from `dob` (as of 2024-06-01) on a `Patient` class, and a property with a setter for
`email` that validates `@`. Try setting an invalid email.

```python
from datetime import date

class Patient:
    def __init__(self, name, dob, email=None):
        self.name, self.dob = name, date.fromisoformat(dob)
        self.email = email

    @property
    def age(self):
        today = date(2024, 6, 1)
        return today.year - self.dob.year - ((today.month, today.day) < (self.dob.month, self.dob.day))

    @property
    def email(self):
        return self._email

    @email.setter
    def email(self, value):
        if value is not None and "@" not in value:
            raise ValueError(f"invalid email {value!r}")
        self._email = value

p = Patient("Maria Lopez", "1984-03-12", "maria.lopez@example.com")
print(p.age, p.email)
try:
    p.email = "not-an-email"
except ValueError as e:
    print(e)
```

Output:

```text
40 maria.lopez@example.com
invalid email 'not-an-email'
```

### OOP-I02 · Class methods

Add a `@classmethod from_dict(cls, row)` to `Patient` that builds an object from a PATIENTS row, and a `@staticmethod
is_valid_state(code)`. Build all patients and validate their states.

```python
from amerimed import PATIENTS

class Patient:
    def __init__(self, pid, name, state):
        self.pid, self.name, self.state = pid, name, state

    @classmethod
    def from_dict(cls, row):
        return cls(row["patient_id"], row["name"], row["state"])

    @staticmethod
    def is_valid_state(code):
        return len(code) == 2 and code.isalpha() and code.isupper()

patients = [Patient.from_dict(r) for r in PATIENTS]
print(len(patients), all(Patient.is_valid_state(p.state) for p in patients))
```

Output:

```text
8 True
```

### OOP-I03 · Class attributes

Use a class attribute as a counter of created objects (`Encounter.count`) and to give each encounter an auto-incremented id.
Show the pitfall of `self.count += 1` (creates an instance attribute) vs `Encounter.count += 1`.

```python
class Encounter:
    count = 0

    def __init__(self, kind):
        Encounter.count += 1
        self.id = 5000 + Encounter.count
        self.kind = kind

visits = [Encounter(k) for k in ("Outpatient", "Emergency", "Inpatient")]
print([v.id for v in visits], Encounter.count)

class Wrong:
    count = 0

    def __init__(self):
        self.count += 1  # reads class attr, writes a NEW instance attr

Wrong()
Wrong()
print("class counter still", Wrong.count)
```

Output:

```text
[5001, 5002, 5003] 3
class counter still 0
```

### OOP-I04 · Composition

Model composition: a `Hospital` has many `Ward` objects; each Ward has many patient ids. Implement `Hospital.admit(pid,
ward_name)` and `Hospital.census()` returning `{ward: count}`.

```python
class Ward:
    def __init__(self, name, capacity):
        self.name, self.capacity, self.patients = name, capacity, []

class Hospital:
    def __init__(self, name):
        self.name, self.wards = name, {}

    def add_ward(self, ward):
        self.wards[ward.name] = ward

    def admit(self, pid, ward_name):
        ward = self.wards[ward_name]
        if len(ward.patients) >= ward.capacity:
            raise RuntimeError(f"{ward_name} is full")
        ward.patients.append(pid)

    def census(self):
        return {name: len(w.patients) for name, w in self.wards.items()}

h = Hospital("AmeriMed")
for name, cap in (("ICU", 2), ("ER", 5)):
    h.add_ward(Ward(name, cap))
for pid, ward in ((101, "ICU"), (102, "ER"), (103, "ICU")):
    h.admit(pid, ward)
print(h.census())
```

Output:

```text
{'ICU': 2, 'ER': 1}
```

### OOP-I05 · Polymorphism

Write an abstract-like base `Payer` with `copay(charge)` raising `NotImplementedError`, and subclasses `Medicare` (20%),
`Medicaid` (0), `Commercial(rate)`. Compute copays for every encounter using the patient's payer object.

```python
from amerimed import ENCOUNTERS, PATIENTS

class Payer:
    def copay(self, charge):
        raise NotImplementedError

class Medicare(Payer):
    def copay(self, charge):
        return charge * 0.2

class Medicaid(Payer):
    def copay(self, charge):
        return 0.0

class Commercial(Payer):
    def __init__(self, rate):
        self.rate = rate

    def copay(self, charge):
        return charge * self.rate

payers = {"Medicare": Medicare(), "Medicaid": Medicaid(), "Aetna": Commercial(0.1), "Cigna": Commercial(0.15),
          "Self-Pay": Commercial(1.0)}
plan = {p["patient_id"]: p["insurance"] for p in PATIENTS}
for e in ENCOUNTERS:
    if e["charge"] is not None:
        print(e["encounter_id"], plan[e["patient_id"]], round(payers[plan[e["patient_id"]]].copay(e["charge"]), 2))
```

Output:

```text
1001 Medicare 36.0
1002 Aetna 540.0
1003 Cigna 187.57
1004 Medicare 64.0
1005 Medicaid 0.0
1006 Aetna 15.0
1007 Medicare 420.0
1008 Cigna 31.5
1009 Aetna 98.0
```

### OOP-I06 · Inheritance

Write `Staff(name, staff_id)` and subclasses `Nurse(ward)` and `Doctor(specialty)`, each overriding `role()` and using
`super().__init__`. Add a `badge()` method in `Staff` that uses `self.role()`.

```python
class Staff:
    def __init__(self, name, staff_id):
        self.name, self.staff_id = name, staff_id

    def role(self):
        return "Staff"

    def badge(self):
        return f"[{self.staff_id}] {self.name} - {self.role()}"

class Nurse(Staff):
    def __init__(self, name, staff_id, ward):
        super().__init__(name, staff_id)
        self.ward = ward

    def role(self):
        return f"Nurse ({self.ward})"

class Doctor(Staff):
    def __init__(self, name, staff_id, specialty):
        super().__init__(name, staff_id)
        self.specialty = specialty

    def role(self):
        return f"Doctor ({self.specialty})"

for s in (Nurse("Ana Ruiz", "N-01", "ICU"), Doctor("Priya Nair", "D-01", "Cardiology"), Staff("Sam Lee", "S-09")):
    print(s.badge())
```

Output:

```text
[N-01] Ana Ruiz - Nurse (ICU)
[D-01] Priya Nair - Doctor (Cardiology)
[S-09] Sam Lee - Staff
```

### OOP-I07 · Private variables

Show how name mangling works: print `obj.__dict__` for a class with `self.__ssn`, access it as `obj._Patient__ssn`, and
explain in a comment why mangling exists (avoid clashes in subclasses), not security.

```python
class Patient:
    def __init__(self, ssn):
        self.__ssn = ssn

    def masked(self):
        return "***-**-" + self.__ssn[-4:]

p = Patient("123-45-6789")
print(p.__dict__, p._Patient__ssn, p.masked())
```

Output:

```text
{'_Patient__ssn': '123-45-6789'} 123-45-6789 ***-**-6789
```

### OOP-I08 · Encapsulation

Write `class Claim` where `status` can only change through methods `pay(amount)`, `deny(reason)` following rules: only
Pending claims can be paid or denied; paying more than billed raises ValueError. Use a read-only property for `status`.

```python
class Claim:
    def __init__(self, claim_id, billed):
        self.claim_id, self.billed = claim_id, billed
        self._status, self.paid, self.reason = "Pending", 0.0, None

    @property
    def status(self):
        return self._status

    def _require_pending(self):
        if self._status != "Pending":
            raise RuntimeError(f"{self.claim_id} is already {self._status}")

    def pay(self, amount):
        self._require_pending()
        if amount > self.billed:
            raise ValueError("payment exceeds billed amount")
        self.paid, self._status = amount, "Paid"

    def deny(self, reason):
        self._require_pending()
        self.reason, self._status = reason, "Denied"

c = Claim("C-5005", 8900.0)
c.pay(8000)
print(c.status, c.paid)
for action in (lambda: c.deny("late"), lambda: setattr(c, "status", "Pending")):
    try:
        action()
    except (RuntimeError, AttributeError) as e:
        print(type(e).__name__, e)
```

Output:

```text
Paid 8000
RuntimeError C-5005 is already Paid
AttributeError property 'status' of '_.<locals>.Claim' object has no setter
```

### OOP-I09 · Class and object

Implement `__str__` and `__repr__` for `Patient` so `print(p)` shows `Maria Lopez (101)` and `repr(p)` shows
`Patient(patient_id=101, name='Maria Lopez')`. Print a list of patients (which uses repr).

```python
from amerimed import PATIENTS

class Patient:
    def __init__(self, patient_id, name):
        self.patient_id, self.name = patient_id, name

    def __str__(self):
        return f"{self.name} ({self.patient_id})"

    def __repr__(self):
        return f"Patient(patient_id={self.patient_id}, name={self.name!r})"

ps = [Patient(r["patient_id"], r["name"]) for r in PATIENTS[:2]]
print(ps[0])
print(ps)
```

Output:

```text
Maria Lopez (101)
[Patient(patient_id=101, name='Maria Lopez'), Patient(patient_id=102, name='James Carter')]
```

### OOP-I10 · Equality

Implement `__eq__` and `__hash__` for `Patient` based on `patient_id` so duplicates collapse in a set and `in` works on lists.

```python
class Patient:
    def __init__(self, pid, name):
        self.pid, self.name = pid, name

    def __eq__(self, other):
        return isinstance(other, Patient) and self.pid == other.pid

    def __hash__(self):
        return hash(self.pid)

a, b, c = Patient(101, "Maria Lopez"), Patient(101, "M. Lopez"), Patient(102, "James Carter")
print(a == b, len({a, b, c}), Patient(102, "x") in [a, c])
```

Output:

```text
True 2 True
```

### OOP-I11 · Dataclasses

Rewrite `Encounter` as a `@dataclass` with fields `encounter_id, patient_id, type, charge: float | None = None`. Build
objects from ENCOUNTERS with `Encounter(**row)` after filtering keys, and sort them by charge.

```python
from dataclasses import dataclass, fields
from amerimed import ENCOUNTERS

@dataclass
class Encounter:
    encounter_id: int
    patient_id: int
    type: str
    charge: float | None = None

names = {f.name for f in fields(Encounter)}
encs = [Encounter(**{k: v for k, v in row.items() if k in names}) for row in ENCOUNTERS]
print(sorted(encs, key=lambda e: e.charge or 0)[-2:])
```

Output:

```text
[_.<locals>.Encounter(encounter_id=1002, patient_id=102, type='Inpatient', charge=5400.0), _.<locals>.Encounter(encounter_id=1005, patient_id=104, type='Inpatient', charge=8900.0)]
```

### OOP-I12 · Polymorphism

Duck typing: write `print_all(items)` that calls `.summary()` on anything. Pass it a `Patient`, a `Claim` and a plain
object without `summary` — handle the missing method gracefully with `getattr`.

```python
class Patient:
    def summary(self):
        return "Patient Maria Lopez"

class Claim:
    def summary(self):
        return "Claim C-5001 Paid"

def print_all(items):
    for item in items:
        fn = getattr(item, "summary", None)
        print(fn() if callable(fn) else f"<{type(item).__name__} has no summary>")

print_all([Patient(), Claim(), 42])
```

Output:

```text
Patient Maria Lopez
Claim C-5001 Paid
<int has no summary>
```

### OOP-I13 · Class methods

Use a classmethod as an alternative constructor `Vital.from_string("101,2024-01-05,128/82,72")` that parses a CSV-like string.
Build Vitals from three strings.

```python
class Vital:
    def __init__(self, pid, date, systolic, diastolic, hr):
        self.pid, self.date, self.systolic, self.diastolic, self.hr = pid, date, systolic, diastolic, hr

    @classmethod
    def from_string(cls, text):
        pid, date, bp, hr = text.split(",")
        s, d = bp.split("/")
        return cls(int(pid), date, int(s), int(d), int(hr))

    def __repr__(self):
        return f"Vital({self.pid}, {self.date}, {self.systolic}/{self.diastolic}, hr={self.hr})"

print([Vital.from_string(s) for s in ("101,2024-01-05,128/82,72", "102,2024-01-09,152/95,88")])
```

Output:

```text
[Vital(101, 2024-01-05, 128/82, hr=72), Vital(102, 2024-01-09, 152/95, hr=88)]
```

### OOP-I14 · Encapsulation

Use `__slots__` on a `Bed` class to prevent typos creating new attributes (`bed.occupid = True` should fail). Show the error.

```python
class Bed:
    __slots__ = ("bed_id", "occupied")

    def __init__(self, bed_id):
        self.bed_id, self.occupied = bed_id, False

b = Bed("101A")
b.occupied = True
try:
    b.occupid = True
except AttributeError as e:
    print("AttributeError:", e)
print(b.bed_id, b.occupied)
```

Output:

```text
AttributeError: 'Bed' object has no attribute 'occupid' and no __dict__ for setting new attributes
101A True
```

### OOP-I15 · Class and object

Build a `Clinic` class that loads providers and encounters from the amerimed data and has methods
`provider_load()` -> `{provider_name: visits}` and `busiest()` -> name.

```python
from amerimed import ENCOUNTERS, PROVIDERS

class Clinic:
    def __init__(self, providers, encounters):
        self.providers = {p["provider_id"]: p for p in providers}
        self.encounters = encounters

    def provider_load(self):
        load = {p["name"]: 0 for p in self.providers.values()}
        for e in self.encounters:
            load[self.providers[e["provider_id"]]["name"]] += 1
        return load

    def busiest(self):
        load = self.provider_load()
        return max(load, key=load.get)

c = Clinic(PROVIDERS, ENCOUNTERS)
print(c.provider_load(), c.busiest())
```

Output:

```text
{'Dr. Priya Nair': 3, 'Dr. Thomas Reed': 4, 'Dr. Laura Kim': 2, 'Dr. Samuel Ortiz': 1} Dr. Thomas Reed
```

## Advanced

### OOP-A01 · Abstract classes

Use `abc.ABC` and `@abstractmethod` to define `Notifier` with `send(patient, message)`. Implement `SmsNotifier` (needs phone)
and `EmailNotifier` (needs email). Show that `Notifier()` cannot be instantiated and send a reminder to every patient using
whichever channel they support.

```python
from abc import ABC, abstractmethod
from amerimed import PATIENTS

class Notifier(ABC):
    @abstractmethod
    def can_send(self, patient): ...

    @abstractmethod
    def send(self, patient, message): ...

class SmsNotifier(Notifier):
    def can_send(self, patient):
        return bool(patient["phone"])

    def send(self, patient, message):
        return f"SMS to {patient['phone']}: {message}"

class EmailNotifier(Notifier):
    def can_send(self, patient):
        return bool(patient["email"])

    def send(self, patient, message):
        return f"EMAIL to {patient['email']}: {message}"

try:
    Notifier()
except TypeError as e:
    print("TypeError:", e)
channels = [SmsNotifier(), EmailNotifier()]
for p in PATIENTS[2:6]:
    ch = next((c for c in channels if c.can_send(p)), None)
    print(ch.send(p, "appointment tomorrow") if ch else f"{p['name']}: no channel")
```

Output:

```text
TypeError: Can't instantiate abstract class Notifier without an implementation for abstract methods 'can_send', 'send'
SMS to 312-555-0103: appointment tomorrow
SMS to 415-555-0104: appointment tomorrow
SMS to 713-555-0105: appointment tomorrow
EMAIL to dwilson@example.com: appointment tomorrow
```

### OOP-A02 · Design

Model a bed-management system: `Bed(bed_id, ward, occupied_by)`, `Ward` with beds, and `BedManager` with `assign(pid,
ward)` (first free bed), `release(pid)`, `transfer(pid, ward)` (atomic: don't release the old bed if the new ward is full).
Raise custom exceptions. Run a scenario.

```python
class NoBedAvailable(Exception):
    pass

class Bed:
    def __init__(self, bed_id, ward):
        self.bed_id, self.ward, self.occupied_by = bed_id, ward, None

class BedManager:
    def __init__(self, layout):
        self.beds = [Bed(f"{w}-{i}", w) for w, n in layout.items() for i in range(1, n + 1)]

    def _free(self, ward):
        return next((b for b in self.beds if b.ward == ward and b.occupied_by is None), None)

    def _bed_of(self, pid):
        return next((b for b in self.beds if b.occupied_by == pid), None)

    def assign(self, pid, ward):
        bed = self._free(ward)
        if bed is None:
            raise NoBedAvailable(ward)
        bed.occupied_by = pid
        return bed.bed_id

    def release(self, pid):
        self._bed_of(pid).occupied_by = None

    def transfer(self, pid, ward):
        new = self._free(ward)
        if new is None:
            raise NoBedAvailable(ward)
        self._bed_of(pid).occupied_by = None
        new.occupied_by = pid
        return new.bed_id

    def occupancy(self):
        return {b.bed_id: b.occupied_by for b in self.beds}

m = BedManager({"ICU": 1, "Ward": 2})
print(m.assign(101, "ICU"), m.assign(102, "Ward"))
try:
    m.transfer(102, "ICU")
except NoBedAvailable as e:
    print("no bed in", e, "- patient 102 keeps bed:", m._bed_of(102).bed_id)
m.release(101)
print(m.transfer(102, "ICU"), m.occupancy())
```

Output:

```text
ICU-1 Ward-1
no bed in ICU - patient 102 keeps bed: Ward-1
ICU-1 {'ICU-1': 102, 'Ward-1': None, 'Ward-2': None}
```

### OOP-A03 · Descriptors

Write a reusable descriptor `Range(min, max)` that validates numeric attributes on assignment, and use it for `Vital.systolic`
(70-250), `diastolic` (40-150) and `heart_rate` (30-220). Show a valid object and an invalid assignment.

```python
class Range:
    def __init__(self, lo, hi):
        self.lo, self.hi = lo, hi

    def __set_name__(self, owner, name):
        self.name = "_" + name

    def __get__(self, obj, objtype=None):
        return self if obj is None else getattr(obj, self.name)

    def __set__(self, obj, value):
        if not self.lo <= value <= self.hi:
            raise ValueError(f"{self.name[1:]}={value} outside {self.lo}-{self.hi}")
        setattr(obj, self.name, value)

class Vital:
    systolic = Range(70, 250)
    diastolic = Range(40, 150)
    heart_rate = Range(30, 220)

    def __init__(self, s, d, hr):
        self.systolic, self.diastolic, self.heart_rate = s, d, hr

v = Vital(128, 82, 72)
print(v.systolic, v.diastolic, v.heart_rate)
try:
    v.heart_rate = 400
except ValueError as e:
    print(e)
```

Output:

```text
128 82 72
heart_rate=400 outside 30-220
```

### OOP-A04 · State machine

Implement an `Encounter` state machine: states Scheduled -> CheckedIn -> InProgress -> Completed, or Scheduled/CheckedIn ->
Cancelled. Use a transitions dict and a `transition(to)` method that raises on illegal moves and records history with
timestamps (use a fake clock).

```python
import itertools

class Encounter:
    TRANSITIONS = {"Scheduled": {"CheckedIn", "Cancelled"}, "CheckedIn": {"InProgress", "Cancelled"},
                   "InProgress": {"Completed"}, "Completed": set(), "Cancelled": set()}

    def __init__(self, eid, clock):
        self.eid, self.state, self.clock = eid, "Scheduled", clock
        self.history = [(next(clock), "Scheduled")]

    def transition(self, to):
        if to not in self.TRANSITIONS[self.state]:
            raise ValueError(f"{self.eid}: cannot go {self.state} -> {to}")
        self.state = to
        self.history.append((next(self.clock), to))

clock = (f"08:{m:02d}" for m in itertools.count(0, 5))
e = Encounter(1011, clock)
for step in ("CheckedIn", "InProgress", "Cancelled", "Completed"):
    try:
        e.transition(step)
    except ValueError as err:
        print(err)
print(e.history)
```

Output:

```text
1011: cannot go InProgress -> Cancelled
[('08:00', 'Scheduled'), ('08:05', 'CheckedIn'), ('08:10', 'InProgress'), ('08:15', 'Completed')]
```

### OOP-A05 · Polymorphism

Use the strategy pattern: a `Scheduler` takes a strategy object to pick the next patient from a waiting list —
`FifoStrategy`, `PriorityStrategy` (lowest ESI), `LongestWaitOverThreshold` (anyone waiting > 60 min first, else priority).
Run all three on the same queue.

```python
class FifoStrategy:
    def pick(self, queue):
        return min(queue, key=lambda p: p["arrived"])

class PriorityStrategy:
    def pick(self, queue):
        return min(queue, key=lambda p: (p["esi"], p["arrived"]))

class LongestWaitOverThreshold:
    def __init__(self, now, threshold=60):
        self.now, self.threshold = now, threshold

    def pick(self, queue):
        overdue = [p for p in queue if self.now - p["arrived"] > self.threshold]
        return min(overdue, key=lambda p: p["arrived"]) if overdue else PriorityStrategy().pick(queue)

class Scheduler:
    def __init__(self, strategy):
        self.strategy = strategy

    def order(self, queue):
        queue, out = list(queue), []
        while queue:
            nxt = self.strategy.pick(queue)
            queue.remove(nxt)
            out.append(nxt["pid"])
        return out

queue = [{"pid": 101, "esi": 4, "arrived": 0}, {"pid": 102, "esi": 2, "arrived": 30},
         {"pid": 103, "esi": 3, "arrived": 10}, {"pid": 104, "esi": 1, "arrived": 50}]
for s in (FifoStrategy(), PriorityStrategy(), LongestWaitOverThreshold(now=75)):
    print(type(s).__name__, Scheduler(s).order(queue))
```

Output:

```text
FifoStrategy [101, 103, 102, 104]
PriorityStrategy [104, 102, 103, 101]
LongestWaitOverThreshold [101, 103, 104, 102]
```

### OOP-A06 · Observer pattern

Implement an observer: `PatientChart` notifies subscribers when vitals are recorded. Subscribers: `AlertService` (prints alert
for systolic >= 160), `AuditLog` (stores events). Record three readings and show both subscribers reacted.

```python
class PatientChart:
    def __init__(self, pid):
        self.pid, self._subscribers, self.vitals = pid, [], []

    def subscribe(self, fn):
        self._subscribers.append(fn)

    def record(self, systolic, diastolic):
        reading = {"pid": self.pid, "sys": systolic, "dia": diastolic}
        self.vitals.append(reading)
        for fn in self._subscribers:
            fn(reading)

class AlertService:
    def __call__(self, r):
        if r["sys"] >= 160:
            print(f"ALERT patient {r['pid']}: BP {r['sys']}/{r['dia']}")

class AuditLog:
    def __init__(self):
        self.events = []

    def __call__(self, r):
        self.events.append(f"vitals {r['pid']} {r['sys']}/{r['dia']}")

chart, audit = PatientChart(106), AuditLog()
chart.subscribe(AlertService())
chart.subscribe(audit)
for s, d in ((150, 92), (165, 100), (138, 86)):
    chart.record(s, d)
print(audit.events)
```

Output:

```text
ALERT patient 106: BP 165/100
['vitals 106 150/92', 'vitals 106 165/100', 'vitals 106 138/86']
```

### OOP-A07 · Factory

Write a factory `make_payer(name)` backed by a registry populated with a class decorator `@register_payer("Medicare")`.
Adding a new payer class must not require changing the factory. Compute copays for all claims.

```python
from amerimed import CLAIMS
REGISTRY = {}

def register_payer(name):
    def deco(cls):
        REGISTRY[name] = cls
        return cls
    return deco

@register_payer("Medicare")
class Medicare:
    def patient_share(self, billed, paid):
        return round(billed - paid, 2)

@register_payer("Medicaid")
class Medicaid:
    def patient_share(self, billed, paid):
        return 0.0

class Commercial:
    def patient_share(self, billed, paid):
        return round(min(billed - paid, 250), 2)

for n in ("Aetna", "Cigna"):
    register_payer(n)(Commercial)

def make_payer(name):
    try:
        return REGISTRY[name]()
    except KeyError:
        raise ValueError(f"unknown payer {name}") from None

for c in CLAIMS:
    print(c["claim_id"], c["payer"], make_payer(c["payer"]).patient_share(c["billed"], c["paid"]))
```

Output:

```text
C-5001 Medicare 36.0
C-5002 Aetna 250
C-5003 Cigna 250
C-5004 Medicare 64.0
C-5005 Medicaid 0.0
C-5006 Aetna 30.0
C-5007 Medicare 420.0
C-5008 Aetna 250
```

### OOP-A08 · Immutability

Create an immutable value object `Money(amount, currency)` with a frozen dataclass storing cents as int, supporting `+`
(same currency only), comparison and a nice `__str__`. Sum all paid claims and show adding USD + EUR raises.

```python
from dataclasses import dataclass
from functools import total_ordering
from amerimed import CLAIMS

@total_ordering
@dataclass(frozen=True)
class Money:
    cents: int
    currency: str = "USD"

    @classmethod
    def of(cls, amount, currency="USD"):
        return cls(round(amount * 100), currency)

    def __add__(self, other):
        if self.currency != other.currency:
            raise ValueError(f"cannot add {self.currency} and {other.currency}")
        return Money(self.cents + other.cents, self.currency)

    def __lt__(self, other):
        return (self.currency, self.cents) < (other.currency, other.cents)

    def __str__(self):
        return f"{self.cents / 100:,.2f} {self.currency}"

total = sum((Money.of(c["paid"]) for c in CLAIMS), Money(0))
print(total, Money.of(10) < Money.of(12))
try:
    Money.of(1) + Money.of(1, "EUR")
except ValueError as e:
    print(e)
```

Output:

```text
7,060.00 USD True
cannot add USD and EUR
```

### OOP-A09 · Iteration protocol

Make a `Schedule` class iterable (`__iter__` yielding appointments in time order), sized (`__len__`) and indexable by time
string (`__getitem__`). Add `__contains__` for patient ids. Use it in a for loop and with `in`.

```python
class Schedule:
    def __init__(self):
        self._slots = {}

    def book(self, time, pid):
        self._slots[time] = pid

    def __iter__(self):
        for t in sorted(self._slots):
            yield t, self._slots[t]

    def __len__(self):
        return len(self._slots)

    def __getitem__(self, time):
        return self._slots[time]

    def __contains__(self, pid):
        return pid in self._slots.values()

s = Schedule()
for t, pid in (("10:30", 103), ("09:00", 101), ("09:30", 102)):
    s.book(t, pid)
for t, pid in s:
    print(t, pid)
print(len(s), s["09:30"], 103 in s, 999 in s)
```

Output:

```text
09:00 101
09:30 102
10:30 103
3 102 True False
```

### OOP-A10 · Context manager class

Write a `ChartLock` class usable with `with`: entering acquires a per-patient lock (class-level dict), exiting releases it,
and trying to lock an already-locked chart raises `RuntimeError`. Demonstrate nested use on two different charts and a
conflict.

```python
class ChartLock:
    _locked = set()

    def __init__(self, pid, user):
        self.pid, self.user = pid, user

    def __enter__(self):
        if self.pid in ChartLock._locked:
            raise RuntimeError(f"chart {self.pid} is locked")
        ChartLock._locked.add(self.pid)
        print(f"{self.user} locked {self.pid}")
        return self

    def __exit__(self, *exc):
        ChartLock._locked.discard(self.pid)
        print(f"{self.user} released {self.pid}")
        return False

with ChartLock(101, "nurse01"), ChartLock(102, "nurse01"):
    try:
        with ChartLock(101, "dr_reed"):
            pass
    except RuntimeError as e:
        print(e)
print("locked now:", ChartLock._locked)
```

Output:

```text
nurse01 locked 101
nurse01 locked 102
chart 101 is locked
nurse01 released 102
nurse01 released 101
locked now: set()
```

### OOP-A11 · Repository pattern

Implement `PatientRepository` with an in-memory store (dict) offering `add`, `get`, `find(**criteria)`, `update(pid,
**changes)` and `delete`, returning copies so callers can't mutate the store directly. Prove it with a mutation attempt.

```python
import copy
from amerimed import PATIENTS

class PatientRepository:
    def __init__(self):
        self._store = {}

    def add(self, patient):
        if patient["patient_id"] in self._store:
            raise KeyError(f"duplicate {patient['patient_id']}")
        self._store[patient["patient_id"]] = copy.deepcopy(patient)

    def get(self, pid):
        return copy.deepcopy(self._store[pid])

    def find(self, **criteria):
        return [copy.deepcopy(p) for p in self._store.values()
                if all(p.get(k) == v for k, v in criteria.items())]

    def update(self, pid, **changes):
        self._store[pid].update(changes)

    def delete(self, pid):
        del self._store[pid]

repo = PatientRepository()
for p in PATIENTS:
    repo.add(p)
got = repo.get(101)
got["name"] = "HACKED"
print(repo.get(101)["name"], [p["name"] for p in repo.find(state="TX", insurance="Aetna")])
repo.update(104, email="rchen@example.com")
repo.delete(108)
print(repo.get(104)["email"], len(repo.find()))
```

Output:

```text
Maria Lopez ['Emily Davis']
rchen@example.com 7
```

### OOP-A12 · Inheritance vs composition

Show why composition is often better: a `ReportPrinter` should print in CSV or table format. Implement it once with
inheritance (`CsvReport(Report)`, `TableReport(Report)`) and once with a pluggable formatter object. Add a new JSON
format to the composition version without touching existing classes.

```python
import json
from amerimed import CLAIMS
rows = [{k: c[k] for k in ("claim_id", "payer", "paid")} for c in CLAIMS[:3]]

class Report:
    def __init__(self, rows):
        self.rows = rows

class CsvReport(Report):
    def render(self):
        return "\n".join(",".join(str(v) for v in r.values()) for r in self.rows)

print(CsvReport(rows).render().splitlines()[0])

class CsvFormatter:
    def format(self, rows):
        return "\n".join(",".join(str(v) for v in r.values()) for r in rows)

class TableFormatter:
    def format(self, rows):
        return "\n".join(" | ".join(f"{v!s:>8}" for v in r.values()) for r in rows)

class JsonFormatter:  # new format: no existing class changed
    def format(self, rows):
        return json.dumps(rows[0])

class ReportPrinter:
    def __init__(self, formatter):
        self.formatter = formatter

    def print(self, rows):
        print(self.formatter.format(rows).splitlines()[0])

for f in (CsvFormatter(), TableFormatter(), JsonFormatter()):
    ReportPrinter(f).print(rows)
```

Output:

```text
C-5001,Medicare,144.0
C-5001,Medicare,144.0
  C-5001 | Medicare |    144.0
{"claim_id": "C-5001", "payer": "Medicare", "paid": 144.0}
```

### OOP-A13 · Class design

Design classes for an appointment booking domain with clear responsibilities: `Provider` (availability set of slots),
`Appointment` (value object), `BookingService` (book/cancel, prevents double booking for provider and patient, returns
`Appointment`). Write a short scenario including a double-booking attempt.

```python
from dataclasses import dataclass

@dataclass(frozen=True)
class Appointment:
    provider_id: int
    patient_id: int
    slot: str

class Provider:
    def __init__(self, provider_id, slots):
        self.provider_id, self.slots = provider_id, set(slots)

class BookingService:
    def __init__(self, providers):
        self.providers = {p.provider_id: p for p in providers}
        self.appointments = set()

    def book(self, provider_id, patient_id, slot):
        if slot not in self.providers[provider_id].slots:
            raise ValueError(f"provider {provider_id} not available at {slot}")
        for a in self.appointments:
            if a.slot == slot and (a.provider_id == provider_id or a.patient_id == patient_id):
                raise ValueError(f"double booking at {slot}")
        appt = Appointment(provider_id, patient_id, slot)
        self.appointments.add(appt)
        return appt

    def cancel(self, appt):
        self.appointments.discard(appt)

svc = BookingService([Provider(1, ["09:00", "09:30"]), Provider(2, ["09:00"])])
a = svc.book(1, 101, "09:00")
print(a)
for args in ((2, 101, "09:00"), (1, 102, "09:00"), (2, 103, "10:00")):
    try:
        svc.book(*args)
    except ValueError as e:
        print(args, e)
svc.cancel(a)
print(svc.book(1, 102, "09:00"))
```

Output:

```text
_.<locals>.Appointment(provider_id=1, patient_id=101, slot='09:00')
(2, 101, '09:00') double booking at 09:00
(1, 102, '09:00') double booking at 09:00
(2, 103, '10:00') provider 2 not available at 10:00
_.<locals>.Appointment(provider_id=1, patient_id=102, slot='09:00')
```

### OOP-A14 · Cached properties

Use `functools.cached_property` on a `PatientRecord` class for an expensive `total_charges` (count how many times it is
computed), and show how to invalidate it (`del obj.total_charges`) after a new encounter is added.

```python
from functools import cached_property
from amerimed import ENCOUNTERS

class PatientRecord:
    computations = 0

    def __init__(self, pid):
        self.pid = pid
        self.encounters = [dict(e) for e in ENCOUNTERS if e["patient_id"] == pid]

    @cached_property
    def total_charges(self):
        PatientRecord.computations += 1
        return sum(e["charge"] or 0 for e in self.encounters)

    def add_encounter(self, charge):
        self.encounters.append({"charge": charge})
        self.__dict__.pop("total_charges", None)  # same as `del self.total_charges` but safe if not cached yet

r = PatientRecord(101)
print(r.total_charges, r.total_charges, "computed", PatientRecord.computations, "time(s)")
r.add_encounter(99.5)
print(r.total_charges, "computed", PatientRecord.computations, "time(s)")
```

Output:

```text
500.0 500.0 computed 1 time(s)
599.5 computed 2 time(s)
```

### OOP-A15 · Metaclass-free registration

Use `__init_subclass__` to automatically register every subclass of `LabTest` with its `code` class attribute, and to enforce
that subclasses define `code` and `normal_range`. Look up tests by code and evaluate results.

```python
class LabTest:
    registry = {}

    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)
        for attr in ("code", "normal_range"):
            if not hasattr(cls, attr):
                raise TypeError(f"{cls.__name__} must define {attr}")
        LabTest.registry[cls.code] = cls

    def evaluate(self, value):
        lo, hi = self.normal_range
        return "low" if value < lo else "high" if value > hi else "normal"

class Glucose(LabTest):
    code, normal_range = "GLU", (70, 99)

class A1C(LabTest):
    code, normal_range = "A1C", (4.0, 5.6)

try:
    class Broken(LabTest):
        code = "BRK"
except TypeError as e:
    print("TypeError:", e)
for code, value in (("GLU", 105), ("A1C", 5.2), ("GLU", 60)):
    print(code, value, LabTest.registry[code]().evaluate(value))
```

Output:

```text
TypeError: Broken must define normal_range
GLU 105 high
A1C 5.2 normal
GLU 60 low
```

## Expert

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

```python
class InvalidTransition(Exception):
    pass

class Encounter:
    _ALLOWED = {"Scheduled": {"CheckedIn", "Cancelled"}, "CheckedIn": {"InProgress", "Cancelled"},
                "InProgress": {"Closed"}, "Closed": set(), "Cancelled": set()}

    def __init__(self, encounter_id, patient_id):
        self.encounter_id, self.patient_id = encounter_id, patient_id
        self._state, self._charge = "Scheduled", None
        self._history = [(0, "Scheduled", "")]

    @property
    def state(self):
        return self._state

    @property
    def charge(self):
        return self._charge

    @property
    def history(self):
        return tuple(self._history)  # a copy the caller cannot change

    def _move(self, new, note=""):
        if new not in self._ALLOWED[self._state]:
            raise InvalidTransition(f"cannot go from {self._state} to {new}")
        self._state = new
        self._history.append((len(self._history), new, note))

    def check_in(self):
        self._move("CheckedIn")

    def start(self):
        self._move("InProgress")

    def close(self, charge):
        if charge is None or charge < 0:
            raise ValueError("charge must be >= 0")
        self._move("Closed")
        self._charge = charge

    def cancel(self, reason):
        self._move("Cancelled", reason)

e = Encounter(1011, patient_id=101)
e.check_in()
e.start()
e.close(250.0)
assert e.state == "Closed" and e.charge == 250.0
assert [h[1] for h in e.history] == ["Scheduled", "CheckedIn", "InProgress", "Closed"]
try:
    e.cancel("late")
    raise AssertionError
except InvalidTransition as err:
    print(err)
    assert "Closed" in str(err) and "Cancelled" in str(err)
try:
    e.state = "Scheduled"
    raise AssertionError
except AttributeError as err:
    print("AttributeError:", err)
c = Encounter(1012, patient_id=102)
c.cancel("no show")
assert c.state == "Cancelled" and c.history[-1][2] == "no show"
print(c.history)
```

Output:

```text
cannot go from Closed to Cancelled
AttributeError: property 'state' of '_.<locals>.Encounter' object has no setter
((0, 'Scheduled', ''), (1, 'Cancelled', 'no show'))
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

```python
class BuggyWard:
    patients = []  # ONE list shared by every instance

    def admit(self, pid):
        self.patients.append(pid)

a, b = BuggyWard(), BuggyWard()
a.admit(101)
print("buggy: ward b also has", b.patients)

class Ward:
    total_admissions = 0
    registry = {}

    def __init__(self, name, beds):
        if name in Ward.registry:
            raise ValueError(f"ward {name} already exists")
        self.name, self.beds, self.patients = name, beds, []
        Ward.registry[name] = self

    def admit(self, pid):
        if len(self.patients) >= self.beds:
            raise OverflowError(f"{self.name} is full")
        self.patients.append(pid)
        # self.total_admissions += 1 would READ the class value but WRITE a new instance attribute
        Ward.total_admissions += 1

    @classmethod
    def get(cls, name):
        return cls.registry[name]

icu, er = Ward("ICU", beds=2), Ward("ER", beds=3)
icu.admit(101)
er.admit(103)
er.admit(104)
assert icu.patients == [101] and er.patients == [103, 104]
assert Ward.total_admissions == 3 and "total_admissions" not in vars(icu)
assert Ward.get("ER") is er
try:
    Ward("ICU", beds=1)
    raise AssertionError
except ValueError as e:
    print(e)
icu.admit(102)
try:
    icu.admit(105)
    raise AssertionError
except OverflowError as e:
    print(e)
```

Output:

```text
buggy: ward b also has [101]
ward ICU already exists
ICU is full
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

```python
import datetime as dt
from amerimed import PATIENTS, INTAKE_LINES

class Patient:
    def __init__(self, patient_id, name, dob, gender="X", state="", today=None):
        today = today or dt.date.today()
        if not isinstance(patient_id, int) or patient_id <= 0:
            raise ValueError(f"bad patient id {patient_id!r}")
        if not name or not name.strip():
            raise ValueError("name is blank")
        dob = dob if isinstance(dob, dt.date) else dt.date.fromisoformat(dob)
        if dob >= today:
            raise ValueError(f"dob {dob} is not in the past")
        if gender not in ("M", "F", "X"):
            raise ValueError(f"bad gender {gender!r}")
        if state and not (len(state) == 2 and state.isalpha()):
            raise ValueError(f"bad state {state!r}")
        self.patient_id, self.name, self.dob = patient_id, " ".join(name.split()).title(), dob
        self.gender, self.state = gender, state.upper()

    @classmethod
    def from_dict(cls, row):
        return cls(row["patient_id"], row["name"], row["dob"], row.get("gender", "X"), row.get("state", ""))

    @classmethod
    def from_intake(cls, line):
        parts = [p.strip() for p in line.split("|")]
        if len(parts) != 4 or not parts[0].isdigit():
            raise ValueError(f"bad intake line {line!r}")
        pid, name, dob, state = parts
        return cls(int(pid), name, dob, "X", state)

    def age(self, on):
        had_birthday = (on.month, on.day) >= (self.dob.month, self.dob.day)
        return on.year - self.dob.year - (not had_birthday)

    def __repr__(self):
        return f"Patient({self.patient_id}, {self.name!r}, {self.dob})"

people = [Patient.from_dict(p) for p in PATIENTS]
assert people[0].age(dt.date(2024, 3, 11)) == 39 and people[0].age(dt.date(2024, 3, 12)) == 40
ok = []
for line in INTAKE_LINES:
    try:
        ok.append(Patient.from_intake(line))
    except ValueError as e:
        print("skipped:", e)
assert [p.name for p in ok] == ["Maria Lopez", "James Carter", "Aisha Khan", "Robert Chen"] and ok[1].state == "NY"
for bad in [dict(PATIENTS[0], patient_id=0), dict(PATIENTS[0], dob="2999-01-01"), dict(PATIENTS[0], gender="?")]:
    try:
        Patient.from_dict(bad)
        raise AssertionError
    except ValueError as e:
        print("rejected:", e)
print(ok)
```

Output:

```text
skipped: bad intake line 'bad line without separators'
rejected: bad patient id 0
rejected: dob 2999-01-01 is not in the past
rejected: bad gender '?'
[Patient(101, 'Maria Lopez', 1984-03-12), Patient(102, 'James Carter', 1959-11-02), Patient(103, 'Aisha Khan', 1992-07-25), Patient(104, 'Robert Chen', 1975-01-30)]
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

```python
from amerimed import CLAIMS

class Payer:
    def pays(self, billed):
        raise NotImplementedError

class PercentPayer(Payer):
    def __init__(self, rate):
        self.rate = rate

    def pays(self, billed):
        return round(billed * self.rate, 2)

class CapPayer(PercentPayer):
    def __init__(self, rate, cap):
        super().__init__(rate)
        self.cap = cap

    def pays(self, billed):
        return min(super().pays(billed), self.cap)

class DeductiblePayer(PercentPayer):
    def __init__(self, rate, deductible):
        super().__init__(rate)
        self.remaining = deductible

    def pays(self, billed):
        patient_part = min(billed, self.remaining)
        self.remaining -= patient_part
        return super().pays(billed - patient_part)

def simulate(claims, payers):
    return {c["claim_id"]: payers[c["payer"]].pays(c["billed"]) for c in claims}

payers = {"Medicare": PercentPayer(0.80), "Aetna": CapPayer(0.90, 1000), "Cigna": DeductiblePayer(0.85, 500),
          "Medicaid": DeductiblePayer(1.0, 1000)}
r = simulate(CLAIMS, payers)
print(r)
assert r["C-5001"] == 144.0 and r["C-5004"] == 256.0
assert r["C-5002"] == 1000.0 and r["C-5006"] == 135.0
assert r["C-5003"] == 637.92 and r["C-5005"] == 7900.0
assert payers["Cigna"].remaining == 0
```

Output:

```text
{'C-5001': 144.0, 'C-5002': 1000, 'C-5003': 637.92, 'C-5004': 256.0, 'C-5005': 7900.0, 'C-5006': 135.0, 'C-5007': 1680.0, 'C-5008': 882.0}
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

```python
import hmac

class MedicalRecordNumber:
    __slots__ = ("__mrn",)  # stored as _MedicalRecordNumber__mrn

    def __init__(self, mrn):
        self.__mrn = mrn

    @property
    def masked(self):
        return "***-**-" + self.__mrn[-4:]

    def matches(self, candidate):
        return hmac.compare_digest(self.__mrn.encode(), candidate.encode())

    def __repr__(self):
        return f"MedicalRecordNumber({self.masked!r})"

m = MedicalRecordNumber("123-45-1234")
assert m.masked == "***-**-1234" and m.matches("123-45-1234") and not m.matches("123-45-0000")
assert "123-45" not in repr(m)
try:
    m.__mrn
    raise AssertionError
except AttributeError as e:
    print("AttributeError:", e)
try:
    m.notes = "x"
    raise AssertionError
except AttributeError as e:
    print("AttributeError:", e)
assert m._MedicalRecordNumber__mrn == "123-45-1234"
print(repr(m))
```

Output:

```text
AttributeError: 'MedicalRecordNumber' object has no attribute '__mrn'
AttributeError: 'MedicalRecordNumber' object has no attribute 'notes' and no __dict__ for setting new attributes
MedicalRecordNumber('***-**-1234')
```
