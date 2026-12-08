# 19 · OOP Inheritance — instructor solutions

[Instructor index](README.md) · [Student questions](../questions/19_inheritance.md) · Source: [19_inheritance.py](19_inheritance.py)

Reference answers only: any answer that produces the same result is acceptable. Output shown is from an actual run against `amerimed.py`.

## Beginner

### INH-B01 · Single inheritance

Create `class Person` with a method `introduce()` returning `"I am <name>"`, and `class Patient(Person)` with no body. Create a
Patient and call `introduce()`.

```python
class Person:
    def __init__(self, name):
        self.name = name

    def introduce(self):
        return f"I am {self.name}"

class Patient(Person):
    pass

print(Patient("Maria Lopez").introduce())
```

Output:

```text
I am Maria Lopez
```

### INH-B02 · Single inheritance

Add a method `book_visit()` to `Patient` only. Show that a `Patient` has both methods but a plain `Person` has no `book_visit`.

```python
class Person:
    def __init__(self, name):
        self.name = name

    def introduce(self):
        return f"I am {self.name}"

class Patient(Person):
    def book_visit(self):
        return f"{self.name} booked a visit"

p, q = Patient("James Carter"), Person("Visitor")
print(p.introduce(), "|", p.book_visit(), "|", hasattr(q, "book_visit"))
```

Output:

```text
I am James Carter | James Carter booked a visit | False
```

### INH-B03 · Overriding

`Person.role()` returns `"person"`. Override it in `Nurse(Person)` to return `"nurse"`. Call `role()` on both.

```python
class Person:
    def role(self):
        return "person"

class Nurse(Person):
    def role(self):
        return "nurse"

print(Person().role(), Nurse().role())
```

Output:

```text
person nurse
```

### INH-B04 · super() function

Override `introduce()` in `Doctor(Person)` to call the parent's version with `super()` and append the specialty:
`"I am Dr. Priya Nair, Cardiology"`.

```python
class Person:
    def __init__(self, name):
        self.name = name

    def introduce(self):
        return f"I am {self.name}"

class Doctor(Person):
    def __init__(self, name, specialty):
        super().__init__(name)
        self.specialty = specialty

    def introduce(self):
        return f"{super().introduce()}, {self.specialty}"

print(Doctor("Dr. Priya Nair", "Cardiology").introduce())
```

Output:

```text
I am Dr. Priya Nair, Cardiology
```

### INH-B05 · Single inheritance with constructors

`Staff(name, staff_id)`; `Nurse(Staff)` adds `ward` and must call `super().__init__(name, staff_id)`. Print all attributes of
a nurse.

```python
class Staff:
    def __init__(self, name, staff_id):
        self.name, self.staff_id = name, staff_id

class Nurse(Staff):
    def __init__(self, name, staff_id, ward):
        super().__init__(name, staff_id)
        self.ward = ward

print(vars(Nurse("Ana Ruiz", "N-01", "ICU")))
```

Output:

```text
{'name': 'Ana Ruiz', 'staff_id': 'N-01', 'ward': 'ICU'}
```

### INH-B06 · Single inheritance with constructors

Show what happens if the child's `__init__` forgets to call `super().__init__`: accessing a parent attribute raises
AttributeError.

```python
class Staff:
    def __init__(self, name):
        self.name = name

class Nurse(Staff):
    def __init__(self, name, ward):
        self.ward = ward  # forgot super().__init__(name)

n = Nurse("Ana", "ICU")
try:
    print(n.name)
except AttributeError as e:
    print("AttributeError:", e)
```

Output:

```text
AttributeError: 'Nurse' object has no attribute 'name'
```

### INH-B07 · Multi-level inheritance

Create `Person -> Staff -> Nurse` (each level adds one method: `introduce`, `clock_in`, `give_meds`). Call all three on a Nurse.

```python
class Person:
    def introduce(self):
        return "introduce"

class Staff(Person):
    def clock_in(self):
        return "clock_in"

class Nurse(Staff):
    def give_meds(self):
        return "give_meds"

n = Nurse()
print(n.introduce(), n.clock_in(), n.give_meds())
```

Output:

```text
introduce clock_in give_meds
```

### INH-B08 · Multiple inheritance

Create `class Researcher` with `publish()` and `class Clinician` with `treat()`, and `class ClinicianScientist(Clinician,
Researcher)`. Call both methods on one object.

```python
class Researcher:
    def publish(self):
        return "published a study"

class Clinician:
    def treat(self):
        return "treated a patient"

class ClinicianScientist(Clinician, Researcher):
    pass

cs = ClinicianScientist()
print(cs.treat(), "|", cs.publish())
```

Output:

```text
treated a patient | published a study
```

### INH-B09 · isinstance and issubclass

For `Person -> Staff -> Nurse`, print `isinstance(nurse, Person)`, `isinstance(person, Nurse)`, `issubclass(Nurse, Staff)`.

```python
class Person:
    pass

class Staff(Person):
    pass

class Nurse(Staff):
    pass

nurse, person = Nurse(), Person()
print(isinstance(nurse, Person), isinstance(person, Nurse), issubclass(Nurse, Staff))
```

Output:

```text
True False True
```

### INH-B10 · Overriding

`Encounter.bill()` returns `charge`. Override it in `EmergencyEncounter` to add a $250 facility fee. Bill encounter 1003 as
both types.

```python
from amerimed import ENCOUNTERS

class Encounter:
    def __init__(self, charge):
        self.charge = charge

    def bill(self):
        return self.charge

class EmergencyEncounter(Encounter):
    def bill(self):
        return self.charge + 250

charge = next(e["charge"] for e in ENCOUNTERS if e["encounter_id"] == 1003)
print(Encounter(charge).bill(), EmergencyEncounter(charge).bill())
```

Output:

```text
1250.5 1500.5
```

### INH-B11 · Inheritance of class attributes

A class attribute `Staff.hospital = "AmeriMed"` is inherited by `Nurse`. Override it in `ContractNurse` with `"Agency"`.
Print the value for all three classes.

```python
class Staff:
    hospital = "AmeriMed"

class Nurse(Staff):
    pass

class ContractNurse(Nurse):
    hospital = "Agency"

print(Staff.hospital, Nurse.hospital, ContractNurse.hospital)
```

Output:

```text
AmeriMed AmeriMed Agency
```

### INH-B12 · Single inheritance

Use inheritance to avoid repetition: `Claim` stores `claim_id`, `billed`, `paid` with a `balance()` method; `MedicareClaim`
and `CommercialClaim` inherit everything and only set a class attribute `payer_type`. Print balances and payer types.

```python
class Claim:
    payer_type = "generic"

    def __init__(self, claim_id, billed, paid):
        self.claim_id, self.billed, self.paid = claim_id, billed, paid

    def balance(self):
        return self.billed - self.paid

class MedicareClaim(Claim):
    payer_type = "government"

class CommercialClaim(Claim):
    payer_type = "commercial"

for c in (MedicareClaim("C-5001", 180, 144), CommercialClaim("C-5002", 5400, 4860)):
    print(c.claim_id, c.payer_type, c.balance())
```

Output:

```text
C-5001 government 36
C-5002 commercial 540
```

### INH-B13 · Method resolution order

Print `Nurse.__mro__` (class names only) for `Person -> Staff -> Nurse`, and `Nurse.mro()`.

```python
class Person:
    pass

class Staff(Person):
    pass

class Nurse(Staff):
    pass

print([c.__name__ for c in Nurse.__mro__], [c.__name__ for c in Nurse.mro()] == [c.__name__ for c in Nurse.__mro__])
```

Output:

```text
['Nurse', 'Staff', 'Person', 'object'] True
```

### INH-B14 · Overriding

Override `__str__` in a subclass: `Patient.__str__` returns the name; `InPatient.__str__` returns `"<name> [Room 204]"` using
`super().__str__()`.

```python
class Patient:
    def __init__(self, name):
        self.name = name

    def __str__(self):
        return self.name

class InPatient(Patient):
    def __init__(self, name, room):
        super().__init__(name)
        self.room = room

    def __str__(self):
        return f"{super().__str__()} [Room {self.room}]"

print(Patient("Robert Chen"), "|", InPatient("Robert Chen", 204))
```

Output:

```text
Robert Chen | Robert Chen [Room 204]
```

### INH-B15 · Inheriting from built-ins

Create `class PatientList(list)` with an extra method `ids()` that returns the patient ids of the dicts it holds. Fill it with
PATIENTS and use both list methods and `ids()`.

```python
from amerimed import PATIENTS

class PatientList(list):
    def ids(self):
        return [p["patient_id"] for p in self]

pl = PatientList(PATIENTS[:3])
pl.append(PATIENTS[3])
print(len(pl), pl.ids())
```

Output:

```text
4 [101, 102, 103, 104]
```

## Intermediate

### INH-I01 · Multi-level inheritance with constructors

Build `Person(name) -> Staff(name, staff_id) -> Doctor(name, staff_id, specialty)` where every level calls `super().__init__`
and prints `"init <Class>"`. Show the order of constructor calls.

```python
class Person:
    def __init__(self, name):
        print("init Person")
        self.name = name

class Staff(Person):
    def __init__(self, name, staff_id):
        print("init Staff")
        super().__init__(name)
        self.staff_id = staff_id

class Doctor(Staff):
    def __init__(self, name, staff_id, specialty):
        print("init Doctor")
        super().__init__(name, staff_id)
        self.specialty = specialty

print(vars(Doctor("Dr. Laura Kim", "D-03", "Emergency")))
```

Output:

```text
init Doctor
init Staff
init Person
{'name': 'Dr. Laura Kim', 'staff_id': 'D-03', 'specialty': 'Emergency'}
```

### INH-I02 · Multiple inheritance with constructors

`Clinician(license_no)` and `Researcher(grant_id)` both have constructors. Make `ClinicianScientist(name, license_no,
grant_id)` initialise both parents by calling each parent's `__init__` explicitly, and print the attributes.

```python
class Clinician:
    def __init__(self, license_no):
        self.license_no = license_no

class Researcher:
    def __init__(self, grant_id):
        self.grant_id = grant_id

class ClinicianScientist(Clinician, Researcher):
    def __init__(self, name, license_no, grant_id):
        Clinician.__init__(self, license_no)
        Researcher.__init__(self, grant_id)
        self.name = name

print(vars(ClinicianScientist("Dr. Nair", "TX-4471", "NIH-2024-17")))
```

Output:

```text
{'license_no': 'TX-4471', 'grant_id': 'NIH-2024-17', 'name': 'Dr. Nair'}
```

### INH-I03 · Cooperative multiple inheritance

Rewrite the previous question using cooperative `super().__init__(**kwargs)` in every class so one `super()` chain
initialises everything. Print the MRO and the attributes.

```python
class Base:
    def __init__(self, **kwargs):
        super().__init__()  # object.__init__ takes no arguments

class Clinician(Base):
    def __init__(self, license_no, **kwargs):
        super().__init__(**kwargs)
        self.license_no = license_no

class Researcher(Base):
    def __init__(self, grant_id, **kwargs):
        super().__init__(**kwargs)
        self.grant_id = grant_id

class ClinicianScientist(Clinician, Researcher):
    def __init__(self, name, **kwargs):
        super().__init__(**kwargs)
        self.name = name

cs = ClinicianScientist(name="Dr. Nair", license_no="TX-4471", grant_id="NIH-2024-17")
print([c.__name__ for c in ClinicianScientist.__mro__])
print(vars(cs))
```

Output:

```text
['ClinicianScientist', 'Clinician', 'Researcher', 'Base', 'object']
{'grant_id': 'NIH-2024-17', 'license_no': 'TX-4471', 'name': 'Dr. Nair'}
```

### INH-I04 · Method resolution order

The diamond problem: `Staff` has `shift()`; `Nurse(Staff)` and `Pharmacist(Staff)` both override it; `NursePharmacist(Nurse,
Pharmacist)`. Which `shift()` runs? Print the MRO, then swap the base order and compare.

```python
class Staff:
    def shift(self):
        return "Staff shift"

class Nurse(Staff):
    def shift(self):
        return "Nurse shift"

class Pharmacist(Staff):
    def shift(self):
        return "Pharmacist shift"

class NursePharmacist(Nurse, Pharmacist):
    pass

class PharmacistNurse(Pharmacist, Nurse):
    pass

for cls in (NursePharmacist, PharmacistNurse):
    print(cls().shift(), [c.__name__ for c in cls.__mro__])
```

Output:

```text
Nurse shift ['NursePharmacist', 'Nurse', 'Pharmacist', 'Staff', 'object']
Pharmacist shift ['PharmacistNurse', 'Pharmacist', 'Nurse', 'Staff', 'object']
```

### INH-I05 · super() function

In the diamond above, make every `shift()` call `super().shift()` and combine the results, so each class contributes exactly
once (`Nurse > Pharmacist > Staff`). Show the combined string.

```python
class Staff:
    def shift(self):
        return ["Staff"]

class Nurse(Staff):
    def shift(self):
        return ["Nurse"] + super().shift()

class Pharmacist(Staff):
    def shift(self):
        return ["Pharmacist"] + super().shift()

class NursePharmacist(Nurse, Pharmacist):
    def shift(self):
        return ["NursePharmacist"] + super().shift()

print(" > ".join(NursePharmacist().shift()))
```

Output:

```text
NursePharmacist > Nurse > Pharmacist > Staff
```

### INH-I06 · Overriding

Build an `Encounter` hierarchy with a template method: `Encounter.summary()` calls `self.details()` (overridden in
`Outpatient`, `Inpatient`, `Emergency`). Create the right subclass for every row in ENCOUNTERS and print summaries.

```python
from amerimed import ENCOUNTERS

class Encounter:
    def __init__(self, row):
        self.row = row

    def summary(self):
        return f"{self.row['encounter_id']} {self.row['date']}: {self.details()}"

    def details(self):
        return "visit"

class Outpatient(Encounter):
    def details(self):
        return "clinic visit, follow up in 7 days"

class Inpatient(Encounter):
    def details(self):
        return "admitted, discharge planning required"

class Emergency(Encounter):
    def details(self):
        return "ER visit, triage reviewed"

kinds = {"Outpatient": Outpatient, "Inpatient": Inpatient, "Emergency": Emergency}
for row in ENCOUNTERS[:5]:
    print(kinds[row["type"]](row).summary())
```

Output:

```text
1001 2024-01-05: clinic visit, follow up in 7 days
1002 2024-01-09: admitted, discharge planning required
1003 2024-01-15: ER visit, triage reviewed
1004 2024-02-02: clinic visit, follow up in 7 days
1005 2024-02-11: admitted, discharge planning required
```

### INH-I07 · Mixins

Write mixins `JsonMixin` (adds `to_json()` using `vars(self)`) and `TimestampMixin` (adds `touch()` storing an `updated` string).
Combine them with a `Claim` base class into `AuditedClaim(JsonMixin, TimestampMixin, Claim)`.

```python
import json

class JsonMixin:
    def to_json(self):
        return json.dumps(vars(self), sort_keys=True)

class TimestampMixin:
    def touch(self, when):
        self.updated = when

class Claim:
    def __init__(self, claim_id, status):
        self.claim_id, self.status = claim_id, status

class AuditedClaim(JsonMixin, TimestampMixin, Claim):
    pass

c = AuditedClaim("C-5005", "Pending")
c.touch("2024-04-01T10:00")
print(c.to_json())
```

Output:

```text
{"claim_id": "C-5005", "status": "Pending", "updated": "2024-04-01T10:00"}
```

### INH-I08 · Abstract base classes

Make `Payer` an abstract base class with abstract method `coverage_rate()` and a concrete `payer_share(charge)`. Subclasses
`Medicare`, `Aetna`. Show the abstract class can't be instantiated and a subclass missing the method can't either.

```python
from abc import ABC, abstractmethod

class Payer(ABC):
    @abstractmethod
    def coverage_rate(self):
        ...

    def payer_share(self, charge):
        return round(charge * self.coverage_rate(), 2)

class Medicare(Payer):
    def coverage_rate(self):
        return 0.8

class Aetna(Payer):
    def coverage_rate(self):
        return 0.9

class Broken(Payer):
    pass

print(Medicare().payer_share(180), Aetna().payer_share(5400))
for cls in (Payer, Broken):
    try:
        cls()
    except TypeError as e:
        print("TypeError:", e)
```

Output:

```text
144.0 4860.0
TypeError: Can't instantiate abstract class Payer without an implementation for abstract method 'coverage_rate'
TypeError: Can't instantiate abstract class Broken without an implementation for abstract method 'coverage_rate'
```

### INH-I09 · Overriding built-in behaviour

Subclass `dict` as `DefaultZeroDict` overriding `__missing__` to return 0, and use it to count encounters per provider. Then
subclass `UserDict` for a `VitalsDict` that rejects negative values in `__setitem__`.

```python
from collections import UserDict
from amerimed import ENCOUNTERS

class DefaultZeroDict(dict):
    def __missing__(self, key):
        return 0

counts = DefaultZeroDict()
for e in ENCOUNTERS:
    counts[e["provider_id"]] += 1
print(dict(counts), counts[99])

class VitalsDict(UserDict):
    def __setitem__(self, key, value):
        if value < 0:
            raise ValueError(f"{key} cannot be negative")
        super().__setitem__(key, value)

v = VitalsDict(systolic=128)
try:
    v["heart_rate"] = -5
except ValueError as e:
    print(e)
print(dict(v))
```

Output:

```text
{2: 4, 1: 3, 3: 2, 4: 1} 0
heart_rate cannot be negative
{'systolic': 128}
```

### INH-I10 · Multi-level inheritance

Model `Account -> PatientAccount -> InsuredPatientAccount`. Each level overrides `amount_due()` adding a rule: base = charges
- payments; patient level adds a $25 statement fee if due > 0; insured level subtracts the insurer's expected payment
first. Compute for encounter 1002 (charge 5400, insurer pays 4860).

```python
class Account:
    def __init__(self, charges, payments):
        self.charges, self.payments = charges, payments

    def amount_due(self):
        return self.charges - self.payments

class PatientAccount(Account):
    def amount_due(self):
        due = super().amount_due()
        return due + 25 if due > 0 else due

class InsuredPatientAccount(PatientAccount):
    def __init__(self, charges, payments, insurer_expected):
        super().__init__(charges, payments)
        self.insurer_expected = insurer_expected

    def amount_due(self):
        self.payments += self.insurer_expected
        try:
            return super().amount_due()
        finally:
            self.payments -= self.insurer_expected

print(Account(5400, 0).amount_due(), PatientAccount(5400, 0).amount_due(), InsuredPatientAccount(5400, 0, 4860).amount_due())
```

Output:

```text
5400 5425 565
```

### INH-I11 · super() function

Show that `super()` follows the MRO of the INSTANCE, not the class where it is written: in `A -> B, C -> D(B, C)`, `B.hello`
calls `super().hello()` which reaches `C`, not `A`, when called on a `D` object.

```python
class A:
    def hello(self):
        return ["A"]

class B(A):
    def hello(self):
        return ["B"] + super().hello()

class C(A):
    def hello(self):
        return ["C"] + super().hello()

class D(B, C):
    pass

print(B().hello(), D().hello())
```

Output:

```text
['B', 'A'] ['B', 'C', 'A']
```

### INH-I12 · Polymorphism via inheritance

Write a function `process_all(staff_list)` that calls `daily_tasks()` on a mixed list of `Nurse`, `Doctor` and `Pharmacist`
objects (all inheriting from `Staff`, which provides a default). One subclass does not override it.

```python
class Staff:
    def __init__(self, name):
        self.name = name

    def daily_tasks(self):
        return ["attend huddle"]

class Nurse(Staff):
    def daily_tasks(self):
        return super().daily_tasks() + ["vitals rounds", "medication pass"]

class Doctor(Staff):
    def daily_tasks(self):
        return super().daily_tasks() + ["patient rounds"]

class Pharmacist(Staff):
    pass

def process_all(staff):
    for s in staff:
        print(type(s).__name__, s.name, s.daily_tasks())

process_all([Nurse("Ana"), Doctor("Dr. Reed"), Pharmacist("Sam")])
```

Output:

```text
Nurse Ana ['attend huddle', 'vitals rounds', 'medication pass']
Doctor Dr. Reed ['attend huddle', 'patient rounds']
Pharmacist Sam ['attend huddle']
```

### INH-I13 · Overriding with extended signature

Override a method while keeping it compatible (Liskov): base `Report.render(rows)`; subclass `PagedReport.render(rows,
page_size=3)` adds an optional parameter. Show both work when called with only `rows`.

```python
from amerimed import CLAIMS

class Report:
    def render(self, rows):
        return [r["claim_id"] for r in rows]

class PagedReport(Report):
    def render(self, rows, page_size=3):
        items = super().render(rows)
        return [items[i:i + page_size] for i in range(0, len(items), page_size)]

for report in (Report(), PagedReport()):
    print(type(report).__name__, report.render(CLAIMS))
```

Output:

```text
Report ['C-5001', 'C-5002', 'C-5003', 'C-5004', 'C-5005', 'C-5006', 'C-5007', 'C-5008']
PagedReport [['C-5001', 'C-5002', 'C-5003'], ['C-5004', 'C-5005', 'C-5006'], ['C-5007', 'C-5008']]
```

### INH-I14 · Class methods and inheritance

A `@classmethod from_row(cls, row)` defined in a base `Record` class should build instances of whichever subclass calls it.
Create `PatientRecord` and `ProviderRecord` and build them from the amerimed data via the inherited classmethod.

```python
from amerimed import PATIENTS, PROVIDERS

class Record:
    fields = ()

    def __init__(self, **values):
        self.__dict__.update(values)

    @classmethod
    def from_row(cls, row):
        return cls(**{f: row[f] for f in cls.fields})

    def __repr__(self):
        return f"{type(self).__name__}({vars(self)})"

class PatientRecord(Record):
    fields = ("patient_id", "name")

class ProviderRecord(Record):
    fields = ("provider_id", "specialty")

print(PatientRecord.from_row(PATIENTS[0]))
print(ProviderRecord.from_row(PROVIDERS[0]))
```

Output:

```text
PatientRecord({'patient_id': 101, 'name': 'Maria Lopez'})
ProviderRecord({'provider_id': 1, 'specialty': 'Cardiology'})
```

### INH-I15 · Preventing overriding

Use `typing.final` to mark a method and a class as final (checked by type checkers), and enforce it at runtime with
`__init_subclass__` that raises if a subclass overrides `audit_id()`.

```python
from typing import final

class AuditedEntity:
    @final
    def audit_id(self):
        return f"AUD-{id(self) % 1000:03d}"

    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)
        if "audit_id" in cls.__dict__:
            raise TypeError(f"{cls.__name__} may not override audit_id()")

class Chart(AuditedEntity):
    pass

print(Chart().audit_id().startswith("AUD-"))
try:
    class Hacked(AuditedEntity):
        def audit_id(self):
            return "fake"
except TypeError as e:
    print("TypeError:", e)
```

Output:

```text
True
TypeError: Hacked may not override audit_id()
```

## Advanced

### INH-A01 · Cooperative multiple inheritance

Build validators as cooperative mixins: `RequiredFields`, `PositiveAmounts`, `KnownPayer` each implement `validate(self, row)`
that appends errors and calls `super().validate(row)`. A `ClaimValidator(RequiredFields, PositiveAmounts, KnownPayer, Base)`
runs all. Validate every claim plus two bad rows.

```python
from amerimed import CLAIMS

class Base:
    def validate(self, row):
        return []

class RequiredFields(Base):
    def validate(self, row):
        missing = [f for f in ("claim_id", "payer", "billed") if row.get(f) is None]
        return [f"missing {m}" for m in missing] + super().validate(row)

class PositiveAmounts(Base):
    def validate(self, row):
        bad = [f for f in ("billed", "paid") if (row.get(f) or 0) < 0]
        return [f"negative {b}" for b in bad] + super().validate(row)

class KnownPayer(Base):
    PAYERS = {"Medicare", "Medicaid", "Aetna", "Cigna"}

    def validate(self, row):
        errs = [] if row.get("payer") in self.PAYERS else [f"unknown payer {row.get('payer')}"]
        return errs + super().validate(row)

class ClaimValidator(RequiredFields, PositiveAmounts, KnownPayer):
    pass

v = ClaimValidator()
print([c["claim_id"] for c in CLAIMS if v.validate(c)])
for row in ({"claim_id": "X1", "payer": "Acme", "billed": -5, "paid": 0}, {"claim_id": "X2", "billed": 10}):
    print(row["claim_id"], v.validate(row))
```

Output:

```text
[]
X1 ['negative billed', 'unknown payer Acme']
X2 ['missing payer', 'unknown payer None']
```

### INH-A02 · Template method

Implement an ETL base class `Importer` with a fixed `run(lines)` algorithm (parse -> validate -> transform -> load) where
`parse` and `transform` are abstract and `validate` has a default. Write `IntakeImporter` for INTAKE_LINES and
`ClaimCsvImporter` for CSV claim lines. Report loaded and rejected rows.

```python
from abc import ABC, abstractmethod
from amerimed import INTAKE_LINES

class Importer(ABC):
    def __init__(self):
        self.loaded, self.rejected = [], []

    def run(self, lines):
        for line in lines:
            try:
                record = self.parse(line)
                self.validate(record)
                self.loaded.append(self.transform(record))
            except ValueError as e:
                self.rejected.append((line.strip(), str(e)))
        return self

    @abstractmethod
    def parse(self, line): ...

    def validate(self, record):
        if not all(record):
            raise ValueError("empty field")

    @abstractmethod
    def transform(self, record): ...

class IntakeImporter(Importer):
    def parse(self, line):
        parts = [p.strip() for p in line.split("|")]
        if len(parts) != 4:
            raise ValueError("expected 4 fields")
        return parts

    def transform(self, r):
        return {"id": int(r[0]), "name": r[1].title(), "state": r[3].upper()}

class ClaimCsvImporter(Importer):
    def parse(self, line):
        cid, billed, paid = line.split(",")
        return [cid, float(billed), float(paid)]

    def validate(self, record):
        super().validate(record[:1])
        if record[2] > record[1]:
            raise ValueError("paid > billed")

    def transform(self, r):
        return {"claim_id": r[0], "balance": r[1] - r[2]}

a = IntakeImporter().run(INTAKE_LINES)
b = ClaimCsvImporter().run(["C-1,100,80", "C-2,50,60", ",10,0", "C-4,abc,1"])
print(len(a.loaded), a.rejected)
print(b.loaded, b.rejected)
```

Output:

```text
4 [('bad line without separators', 'expected 4 fields')]
[{'claim_id': 'C-1', 'balance': 20.0}] [('C-2,50,60', 'paid > billed'), (',10,0', 'empty field'), ('C-4,abc,1', "could not convert string to float: 'abc'")]
```

### INH-A03 · Inheritance vs composition

The "Square/Rectangle" problem in healthcare: `ReadOnlyChart(Chart)` that raises on `add_note` breaks code expecting a `Chart`
(Liskov violation). Show the failing client code, then redesign with composition (a `ChartView` that wraps a Chart and
only exposes read methods).

```python
class Chart:
    def __init__(self):
        self.notes = []

    def add_note(self, text):
        self.notes.append(text)

    def read(self):
        return list(self.notes)

class ReadOnlyChart(Chart):
    def add_note(self, text):
        raise PermissionError("read-only")

def nightly_summary(chart: Chart):
    chart.add_note("auto summary")  # valid for any Chart... in theory
    return chart.read()

try:
    nightly_summary(ReadOnlyChart())
except PermissionError as e:
    print("LSP violation:", e)

class ChartView:
    def __init__(self, chart):
        self._chart = chart

    def read(self):
        return self._chart.read()

c = Chart()
c.add_note("BP stable")
view = ChartView(c)
print(view.read(), hasattr(view, "add_note"))
```

Output:

```text
LSP violation: read-only
['BP stable'] False
```

### INH-A04 · Abstract properties

Define an abstract base `Device` with abstract property `reading_unit` and abstract method `read()`; a concrete `@classmethod`
`create(kind)` factory that picks a subclass by `kind` from `__subclasses__()`. Implement `Thermometer` and `BpCuff`.

```python
import itertools
from abc import ABC, abstractmethod

class Device(ABC):
    kind = None

    @property
    @abstractmethod
    def reading_unit(self): ...

    @abstractmethod
    def read(self): ...

    @classmethod
    def create(cls, kind):
        for sub in cls.__subclasses__():
            if sub.kind == kind:
                return sub()
        raise ValueError(f"no device {kind}")

temps = itertools.cycle([98.6, 101.3])

class Thermometer(Device):
    kind = "temp"

    @property
    def reading_unit(self):
        return "F"

    def read(self):
        return next(temps)

class BpCuff(Device):
    kind = "bp"

    @property
    def reading_unit(self):
        return "mmHg"

    def read(self):
        return "128/82"

for k in ("temp", "bp", "temp"):
    d = Device.create(k)
    print(type(d).__name__, d.read(), d.reading_unit)
```

Output:

```text
Thermometer 98.6 F
BpCuff 128/82 mmHg
Thermometer 101.3 F
```

### INH-A05 · Exception hierarchies

Design an exception hierarchy using inheritance: `EHRError` -> `ValidationError` -> (`MissingFieldError`, `RangeError`),
`EHRError` -> `AccessError`. Catch at different levels and show which handler runs for each raised error, and that
`MissingFieldError` can carry the field name.

```python
class EHRError(Exception):
    pass

class ValidationError(EHRError):
    pass

class MissingFieldError(ValidationError):
    def __init__(self, field):
        super().__init__(f"missing field {field}")
        self.field = field

class RangeError(ValidationError):
    pass

class AccessError(EHRError):
    pass

for exc in (MissingFieldError("dob"), RangeError("systolic 400"), AccessError("nurse01 cannot sign")):
    try:
        raise exc
    except MissingFieldError as e:
        print("missing-field handler:", e.field)
    except ValidationError as e:
        print("validation handler:", e)
    except EHRError as e:
        print("generic EHR handler:", type(e).__name__, e)
```

Output:

```text
missing-field handler: dob
validation handler: systolic 400
generic EHR handler: AccessError nurse01 cannot sign
```

### INH-A06 · Generic base classes

Write a generic `Repository[T]` base (using `typing.Generic`) with `add`, `get`, `all`, and subclass it as
`PatientRepo(Repository[Patient])` keyed by `patient_id` and `ClaimRepo(Repository[Claim])` keyed by `claim_id` (each subclass
only defines `key(item)`).

```python
from dataclasses import dataclass
from typing import Generic, TypeVar
from amerimed import CLAIMS, PATIENTS
T_ = TypeVar("T_")

class Repository(Generic[T_]):
    def __init__(self):
        self._items: dict = {}

    def key(self, item: T_):
        raise NotImplementedError

    def add(self, item: T_) -> None:
        self._items[self.key(item)] = item

    def get(self, key) -> T_:
        return self._items[key]

    def all(self) -> list[T_]:
        return list(self._items.values())

@dataclass
class Patient:
    patient_id: int
    name: str

@dataclass
class Claim:
    claim_id: str
    status: str

class PatientRepo(Repository[Patient]):
    def key(self, item):
        return item.patient_id

class ClaimRepo(Repository[Claim]):
    def key(self, item):
        return item.claim_id

pr, cr = PatientRepo(), ClaimRepo()
for p in PATIENTS:
    pr.add(Patient(p["patient_id"], p["name"]))
for c in CLAIMS:
    cr.add(Claim(c["claim_id"], c["status"]))
print(pr.get(104), cr.get("C-5003"), len(pr.all()), len(cr.all()))
```

Output:

```text
_.<locals>.Patient(patient_id=104, name='Robert Chen') _.<locals>.Claim(claim_id='C-5003', status='Denied') 8 8
```

### INH-A07 · Method resolution order

Show a class hierarchy that Python refuses to create because no consistent MRO exists (`class X(A, B)`, `class Y(B, A)`,
`class Z(X, Y)`). Catch the TypeError and explain C3 linearization in one comment.

```python
class A:
    pass

class B:
    pass

class X(A, B):
    pass

class Y(B, A):
    pass

try:
    class Z(X, Y):
        pass
except TypeError as e:
    print("TypeError:", e)
```

Output:

```text
TypeError: Cannot create a consistent method resolution order (MRO) for bases A, B
```

### INH-A08 · Overriding special methods

Subclass `int` as `PainScore` that only accepts 0-10 (validate in `__new__`, since ints are immutable) and override `__add__`
to clamp results to 10 and return a `PainScore`. Show `PainScore(8) + 5`.

```python
class PainScore(int):
    def __new__(cls, value):
        if not 0 <= value <= 10:
            raise ValueError("pain score must be 0-10")
        return super().__new__(cls, value)

    def __add__(self, other):
        return PainScore(min(int(self) + int(other), 10))

    def __repr__(self):
        return f"PainScore({int(self)})"

print(PainScore(8) + 5, PainScore(3) + 2, isinstance(PainScore(4), int))
try:
    PainScore(11)
except ValueError as e:
    print(e)
```

Output:

```text
PainScore(10) PainScore(5) True
pain score must be 0-10
```

### INH-A09 · Plugin inheritance

Use `__init_subclass__(code=...)` class keyword arguments to auto-register encounter types: `class Telehealth(Encounter,
code="TH", follow_up=10)`. Look up classes by code and list all registered types with their follow-up days.

```python
class Encounter:
    registry = {}

    def __init_subclass__(cls, code, follow_up, **kwargs):
        super().__init_subclass__(**kwargs)
        cls.code, cls.follow_up = code, follow_up
        Encounter.registry[code] = cls

class Outpatient(Encounter, code="OP", follow_up=7):
    pass

class Emergency(Encounter, code="ER", follow_up=3):
    pass

class Telehealth(Encounter, code="TH", follow_up=10):
    pass

print({code: (cls.__name__, cls.follow_up) for code, cls in Encounter.registry.items()})
print(Encounter.registry["TH"]().follow_up)
```

Output:

```text
{'OP': ('Outpatient', 7), 'ER': ('Emergency', 3), 'TH': ('Telehealth', 10)}
10
```

### INH-A10 · Delegation

Implement `ProxyRecord` that wraps any record object and delegates attribute access via `__getattr__`, but logs each access
and blocks attributes listed in `HIDDEN = {"ssn"}`. Compare with inheritance: why can't a subclass "hide" a parent
attribute as cleanly?

```python
class PatientRecord:
    def __init__(self):
        self.name, self.ssn, self.state = "Maria Lopez", "123-45-6789", "TX"

class ProxyRecord:
    HIDDEN = {"ssn"}

    def __init__(self, target):
        self._target, self.accessed = target, []

    def __getattr__(self, name):
        if name in self.HIDDEN:
            raise AttributeError(f"{name} is restricted")
        self.accessed.append(name)
        return getattr(self._target, name)

p = ProxyRecord(PatientRecord())
print(p.name, p.state)
try:
    p.ssn
except AttributeError as e:
    print(e)
print(p.accessed)
```

Output:

```text
Maria Lopez TX
ssn is restricted
['name', 'state']
```

### INH-A11 · Inheritance testing

Write a reusable test mixin `PayerContract` with test methods every Payer subclass must pass (share between 0 and charge,
zero charge -> zero share). Apply it to `MedicareTests` and `AetnaTests` (`unittest.TestCase`) and run the suite.

```python
import io
import unittest

class Payer:
    rate = 0.0

    def share(self, charge):
        return round(charge * self.rate, 2)

class Medicare(Payer):
    rate = 0.8

class Aetna(Payer):
    rate = 0.9

class PayerContract:
    payer = None

    def test_share_bounds(self):
        for charge in (0, 180, 5400):
            self.assertTrue(0 <= self.payer.share(charge) <= charge)

    def test_zero_charge(self):
        self.assertEqual(self.payer.share(0), 0)

class MedicareTests(PayerContract, unittest.TestCase):
    payer = Medicare()

class AetnaTests(PayerContract, unittest.TestCase):
    payer = Aetna()

suite = unittest.TestSuite()
for case in (MedicareTests, AetnaTests):
    suite.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(case))
result = unittest.TextTestRunner(stream=io.StringIO()).run(suite)
print("tests run:", result.testsRun, "ok:", result.wasSuccessful())
```

Output:

```text
tests run: 4 ok: True
```

### INH-A12 · Dataclass inheritance

Use dataclass inheritance: `@dataclass class Encounter(encounter_id, patient_id, date)` and `@dataclass class
InpatientEncounter(Encounter)` adding `admit_date`, `discharge_date` and a property `length_of_stay`. Explain the
"non-default argument follows default argument" pitfall and solve it with `kw_only=True`.

```python
from dataclasses import dataclass, field
from datetime import date

@dataclass
class Encounter:
    encounter_id: int
    patient_id: int
    status: str = "Open"

@dataclass(kw_only=True)
class InpatientEncounter(Encounter):
    admit_date: date  # no default after a defaulted parent field: allowed thanks to kw_only
    discharge_date: date
    notes: list = field(default_factory=list)

    @property
    def length_of_stay(self):
        return (self.discharge_date - self.admit_date).days

e = InpatientEncounter(1002, 102, admit_date=date(2024, 1, 9), discharge_date=date(2024, 1, 14))
print(e, e.length_of_stay)
```

Output:

```text
_.<locals>.InpatientEncounter(encounter_id=1002, patient_id=102, status='Open', admit_date=datetime.date(2024, 1, 9), discharge_date=datetime.date(2024, 1, 14), notes=[]) 5
```

### INH-A13 · super() with classmethods

Use `super()` inside classmethods: a base `Config.defaults()` returns a dict; `HospitalConfig.defaults()` extends it with
`super().defaults()`, and `AustinConfig` extends again. Show the merged config for each level.

```python
class Config:
    @classmethod
    def defaults(cls):
        return {"timezone": "UTC", "currency": "USD"}

class HospitalConfig(Config):
    @classmethod
    def defaults(cls):
        return {**super().defaults(), "er_wait_limit": 45, "visitors": 2}

class AustinConfig(HospitalConfig):
    @classmethod
    def defaults(cls):
        return {**super().defaults(), "timezone": "America/Chicago", "visitors": 3}

for cls in (Config, HospitalConfig, AustinConfig):
    print(cls.__name__, cls.defaults())
```

Output:

```text
Config {'timezone': 'UTC', 'currency': 'USD'}
HospitalConfig {'timezone': 'UTC', 'currency': 'USD', 'er_wait_limit': 45, 'visitors': 2}
AustinConfig {'timezone': 'America/Chicago', 'currency': 'USD', 'er_wait_limit': 45, 'visitors': 3}
```

### INH-A14 · Equality and inheritance

Equality can break across a hierarchy: `Patient.__eq__` compares `patient_id`; `VipPatient(Patient)` overrides `__eq__` to
also compare `tier`. Show that `p == vip` and `vip == p` disagree (asymmetric), then fix it by comparing `type(self) is
type(other)` (or returning `NotImplemented` for different types).

```python
class Patient:
    def __init__(self, pid):
        self.pid = pid

    def __eq__(self, other):
        return isinstance(other, Patient) and self.pid == other.pid

class VipPatient(Patient):
    def __init__(self, pid, tier):
        super().__init__(pid)
        self.tier = tier

    def __eq__(self, other):
        return isinstance(other, VipPatient) and self.pid == other.pid and self.tier == other.tier

p, vip = Patient(101), VipPatient(101, "gold")
print("asymmetric:", p == vip, vip == p)  # Python tries the subclass's reflected __eq__ first in both cases

class Patient2:
    def __init__(self, pid):
        self.pid = pid

    def __eq__(self, other):
        if type(self) is not type(other):
            return NotImplemented
        return vars(self) == vars(other)

class VipPatient2(Patient2):
    def __init__(self, pid, tier):
        super().__init__(pid)
        self.tier = tier

p2, vip2 = Patient2(101), VipPatient2(101, "gold")
print("fixed:", p2 == vip2, vip2 == p2, VipPatient2(101, "gold") == vip2)
```

Output:

```text
asymmetric: False False
fixed: False False True
```

### INH-A15 · Design review

Refactor a deep, fragile hierarchy `Staff -> ClinicalStaff -> Nurse -> ICUNurse -> NightICUNurse` into a flat `Staff` class
composed of a `Role` and a `Shift` object (composition over inheritance). Show that adding "Day ER Nurse" no longer needs a new
class, and print badges for several combinations.

```python
from dataclasses import dataclass

@dataclass(frozen=True)
class Role:
    title: str
    unit: str

@dataclass(frozen=True)
class Shift:
    name: str
    hours: str

@dataclass
class Staff:
    name: str
    role: Role
    shift: Shift

    def badge(self):
        return f"{self.name} - {self.shift.name} {self.role.unit} {self.role.title} ({self.shift.hours})"

night, day = Shift("Night", "19-07"), Shift("Day", "07-19")
icu_nurse, er_nurse = Role("Nurse", "ICU"), Role("Nurse", "ER")
for s in (Staff("Ana", icu_nurse, night), Staff("Ben", er_nurse, day), Staff("Cara", Role("Pharmacist", "Pharmacy"), day)):
    print(s.badge())
```

Output:

```text
Ana - Night ICU Nurse (19-07)
Ben - Day ER Nurse (07-19)
Cara - Day Pharmacy Pharmacist (07-19)
```

## Expert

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

```python
class Staff:
    init_calls = 0

    def __init__(self, name, **kw):
        super().__init__(**kw)  # passes leftovers on; object() gets nothing
        Staff.init_calls += 1
        self.name = name

    def describe(self):
        return self.name

class Clinician(Staff):
    def __init__(self, license, **kw):
        super().__init__(**kw)
        self.license = license

    def describe(self):
        # super() here is Manager (next in ClinicalManager's MRO), so its text is built first
        return f"{super().describe()} | license {self.license}"

class Manager(Staff):
    def __init__(self, reports, **kw):
        super().__init__(**kw)
        self.reports = list(reports)

    def describe(self):
        return f"{super().describe()} | manages {len(self.reports)}"

class ClinicalManager(Clinician, Manager):
    def describe(self):
        return f"{super().describe()} | clinical lead"

cm = ClinicalManager(name="Dr. Priya Nair", license="TX-1234", reports=["Reed", "Kim"])
print([c.__name__ for c in ClinicalManager.__mro__])
assert [c.__name__ for c in ClinicalManager.__mro__] == ["ClinicalManager", "Clinician", "Manager", "Staff", "object"]
assert Staff.init_calls == 1
print(cm.describe())
assert cm.describe() == "Dr. Priya Nair | manages 2 | license TX-1234 | clinical lead"
assert isinstance(cm, Manager) and isinstance(cm, Clinician)
```

Output:

```text
['ClinicalManager', 'Clinician', 'Manager', 'Staff', 'object']
Dr. Priya Nair | manages 2 | license TX-1234 | clinical lead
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

```python
from abc import ABC, abstractmethod
from amerimed import PATIENTS

class Notifier(ABC):
    contact_field = None

    def __init__(self):
        self.outbox = []

    @abstractmethod
    def send(self, to, message):
        """Deliver one message; return True on success."""

    def notify(self, patient, message):  # template method: same steps for every channel
        to = patient.get(self.contact_field)
        if not to:
            return "skipped"
        return "sent" if self.send(to, message) else "failed"

class EmailNotifier(Notifier):
    contact_field = "email"

    def send(self, to, message):
        self.outbox.append((to, message))
        return True

class SmsNotifier(Notifier):
    contact_field = "phone"

    def send(self, to, message):
        if len(message) > 160:
            return False
        self.outbox.append((to, message))
        return True

class Broken(Notifier):
    contact_field = "email"

email, sms = EmailNotifier(), SmsNotifier()
assert [email.notify(p, "Reminder") for p in PATIENTS].count("skipped") == 1
assert sms.notify(PATIENTS[5], "Reminder") == "skipped"
assert sms.notify(PATIENTS[0], "x" * 161) == "failed" and sms.notify(PATIENTS[0], "Hi") == "sent"
assert email.outbox[0] == ("maria.lopez@example.com", "Reminder")
for cls in (Notifier, Broken):
    try:
        cls()
        raise AssertionError
    except TypeError as e:
        print("TypeError:", e)
print(len(email.outbox), sms.outbox)
```

Output:

```text
TypeError: Can't instantiate abstract class Notifier without an implementation for abstract method 'send'
TypeError: Can't instantiate abstract class Broken without an implementation for abstract method 'send'
7 [('512-555-0101', 'Hi')]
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

```python
from collections import UserDict

class CaseInsensitiveDict(UserDict):
    """UserDict routes every method through __setitem__/__getitem__/__delitem__/__contains__."""

    def __init__(self, *args, **kw):
        self._names = {}  # lower-case key -> spelling last used
        super().__init__(*args, **kw)

    def __setitem__(self, key, value):
        self._names[key.lower()] = key
        self.data[key.lower()] = value

    def __getitem__(self, key):
        return self.data[key.lower()]

    def __delitem__(self, key):
        del self.data[key.lower()]
        del self._names[key.lower()]

    def __contains__(self, key):
        return key.lower() in self.data

    def __iter__(self):
        return (self._names[k] for k in self.data)

class AuditedDict(CaseInsensitiveDict):
    def __init__(self, *args, **kw):
        self.writes = []
        super().__init__(*args, **kw)

    def __setitem__(self, key, value):
        self.writes.append((key, value))
        super().__setitem__(key, value)

d = CaseInsensitiveDict({"Insurance": "Medicare"}, State="TX")
assert d["insurance"] == "Medicare" and d.get("STATE") == "TX" and "state" in d
d.update({"STATE": "NY"})
assert d["state"] == "NY" and len(d) == 2
assert list(d) == ["Insurance", "STATE"]
assert d.setdefault("REGION", "North") == "North" and d.pop("region") == "North" and "Region" not in d
a = AuditedDict()
a["Phone"] = "1"
a.update(phone="2")
assert a.writes == [("Phone", "1"), ("phone", "2")] and a["PHONE"] == "2"
print(dict(d.items()), a.writes)

class Naive(dict):
    def __setitem__(self, key, value):
        super().__setitem__(key.lower(), value)

print("plain dict subclass skips __setitem__ in __init__:", Naive({"State": "TX"}))
```

Output:

```text
{'Insurance': 'Medicare', 'STATE': 'NY'} [('Phone', '1'), ('phone', '2')]
plain dict subclass skips __setitem__ in __init__: {'State': 'TX'}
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

```python
import datetime as dt
import json

class Record:
    def __init__(self, **fields):
        self.fields = dict(fields)

class TimestampMixin:
    def __init__(self, *, clock=dt.datetime.now, **kw):
        super().__init__(**kw)
        self.fields["created_at"] = clock()

class ValidateMixin:
    def __init__(self, **kw):
        super().__init__(**kw)
        errors = []
        for name in sorted(n for n in dir(self) if n.startswith("validate_")):
            field = name.removeprefix("validate_")
            msg = getattr(self, name)(self.fields.get(field))
            if msg:
                errors.append(f"{field}: {msg}")
        if errors:
            raise ValueError("; ".join(errors))

class JsonMixin:
    def to_json(self):
        return json.dumps(self.fields, sort_keys=True,
                          default=lambda v: v.isoformat() if hasattr(v, "isoformat") else str(v))

class PatientRecord(TimestampMixin, ValidateMixin, JsonMixin, Record):
    def validate_patient_id(self, v):
        return None if isinstance(v, int) and v > 0 else "must be positive"

    def validate_name(self, v):
        return None if v and v.strip() else "blank"

    def validate_state(self, v):
        return None if v and len(v) == 2 and v.isalpha() else "must be 2 letters"

def clock():
    return dt.datetime(2024, 4, 1, 9, 30)

p = PatientRecord(clock=clock, patient_id=101, name="Maria Lopez", state="TX")
print(p.to_json())
assert json.loads(p.to_json()) == {"created_at": "2024-04-01T09:30:00", "name": "Maria Lopez",
                                   "patient_id": 101, "state": "TX"}
try:
    PatientRecord(clock=clock, patient_id=-1, name="", state="Texas")
    raise AssertionError
except ValueError as e:
    print("ValueError:", e)
    assert str(e) == "name: blank; patient_id: must be positive; state: must be 2 letters"
```

Output:

```text
{"created_at": "2024-04-01T09:30:00", "name": "Maria Lopez", "patient_id": 101, "state": "TX"}
ValueError: name: blank; patient_id: must be positive; state: must be 2 letters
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

```python
class LeakyHospital(list):  # IS-A list: callers can sort, clear or concatenate the hospital
    pass

leaky = LeakyHospital(["ICU", "ER"])
leaky.clear()  # nothing stops this
print("leaky after clear():", leaky)

class Ward:
    def __init__(self, name, beds):
        self.name, self.beds, self.patients = name, beds, []

    def has_space(self):
        return len(self.patients) < self.beds

class Hospital:  # HAS-A collection of wards; exposes only what callers need
    def __init__(self, name):
        self.name, self._wards = name, []

    def add_ward(self, ward):
        self._wards.append(ward)

    def __iter__(self):
        return iter(self._wards)

    def find_bed(self, prefer=None):
        ordered = sorted(self._wards, key=lambda w: w.name != prefer)  # stable: preferred first
        return next((w for w in ordered if w.has_space()), None)

    def admit(self, pid, prefer=None):
        ward = self.find_bed(prefer)
        if ward is None:
            raise OverflowError("hospital is full")
        ward.patients.append(pid)
        return ward.name

    def occupancy(self):
        return {w.name: f"{len(w.patients)}/{w.beds}" for w in self._wards}

h = Hospital("AmeriMed")
h.add_ward(Ward("ICU", 2))
h.add_ward(Ward("ER", 3))
h.add_ward(Ward("Peds", 1))
for pid in (101, 102):
    h.admit(pid, prefer="ICU")
assert h.admit(103, prefer="ICU") == "ER"
assert h.occupancy() == {"ICU": "2/2", "ER": "1/3", "Peds": "0/1"}
assert not hasattr(h, "sort") and not hasattr(h, "clear")
assert [w.name for w in h] == ["ICU", "ER", "Peds"]
print(h.occupancy())
```

Output:

```text
leaky after clear(): []
{'ICU': '2/2', 'ER': '1/3', 'Peds': '0/1'}
```
