# 01 · Python Variables

[All topics](README.md) · [Practice data](DATA_GUIDE.md) · Study material: [python-core-language/python-variables](https://github.com/tinitiateprime/python/tree/main/python-core-language/python-variables)

Subtopics: simple creation, reassign and delete, syntax variations (multiple assignment, naming rules, constants).

Put `amerimed.py` in the same folder as your answer file and start with `from amerimed import *` whenever a question uses PATIENTS, ENCOUNTERS, CLAIMS or the other practice data.

## Beginner

### VAR-B01 · Simple creation

Create variables `patient_name = "Maria Lopez"`, `age = 40`, `weight_kg = 68.5` and `is_admitted = False`.
Print each variable on its own line.

### VAR-B02 · Simple creation

Create `hospital = "AmeriMed Healthcare"` and `beds = 250`. Print one line: `AmeriMed Healthcare has 250 beds`.

### VAR-B03 · Simple creation

Create `room_number = 204` and print the value and its type using `type()`.

### VAR-B04 · Reassign and delete

Create `status = "Waiting"`. Reassign it to `"In Triage"`, then to `"Discharged"`, printing it after every assignment.

### VAR-B05 · Reassign and delete

Create `heart_rate = 72`, then reassign it to the string `"72 bpm"`. Print the type before and after to show that
Python variables can change type.

### VAR-B06 · Reassign and delete

Create `temp_note = "recheck at 6pm"`, print it, delete it with `del`, then show (using `try/except NameError`) that it no
longer exists.

### VAR-B07 · Syntax variations

Assign three ward names in one line: `ward_a, ward_b, ward_c = "ICU", "ER", "Pediatrics"`. Print all three.

### VAR-B08 · Syntax variations

Set the same starting value 0 for `admissions`, `discharges` and `transfers` in a single statement. Print them.

### VAR-B09 · Syntax variations

Which of these names are valid Python variables? `patient1`, `1patient`, `_patient`, `patient-id`, `patientId`, `class`.
Write a program that checks each with `str.isidentifier()` and `keyword.iskeyword()` and prints valid/invalid.

### VAR-B10 · Syntax variations

Create a constant `MAX_VISITORS = 2` (constants use UPPER_CASE by convention) and a variable `visitors = 1`.
Print `True` if another visitor is allowed.

### VAR-B11 · Simple creation

Python is case-sensitive. Create `patient = "Maria"` and `Patient = "James"` and print both to show they are different variables.

### VAR-B12 · Reassign and delete

Create `bed_count = 10`. Two patients are admitted: decrease it using `-=`. One is discharged: increase it using `+=`. Print the final value.

### VAR-B13 · Syntax variations

Swap the values of `morning_nurse = "Ana"` and `night_nurse = "Ben"` in one line without a temporary variable.

### VAR-B14 · Simple creation

Create `copay = None` for a patient whose copay is not known yet. Print the value and check it with `is None`.

### VAR-B15 · Simple creation

Using `from amerimed import *`, store the first patient's name and insurance from `PATIENTS[0]` in variables
`first_name_full` and `plan`, then print them.

## Intermediate

### VAR-I01 · Reassign and delete

Show that two names can refer to the same object: `a = [120, 80]`, `b = a`, append 72 to `b`, then print `a`, and print
`id(a) == id(b)`. Then reassign `b = [120, 80]` and print the id comparison again.

### VAR-I02 · Syntax variations

Unpack the vitals string `"128/82"` into `systolic` and `diastolic` integer variables in one line using `split` and `map`.

### VAR-I03 · Syntax variations

Use starred assignment to split `readings = [98.6, 99.1, 101.3, 98.4, 98.9]` into `first`, `last` and `middle` (a list of the rest).

### VAR-I04 · Simple creation

Large numbers are easier to read with underscores. Create `annual_budget = 12_500_000` and print it, and print it
formatted with commas.

### VAR-I05 · Reassign and delete

Show the difference between rebinding and mutating: write a function `add_allergy(allergies)` that appends `"Penicillin"`
and a function `reset(allergies)` that does `allergies = []`. Call both on the same list and print the list after each.

### VAR-I06 · Syntax variations

Using `PATIENTS`, unpack the first three patients' `name` values into `p1, p2, p3` with a single statement.

### VAR-I07 · Simple creation

Inside a function `front_desk()`, create `total_checkins = 0` and a nested function `check_in()` that increments it using
`nonlocal`. Call `check_in()` three times and print the total. (At module level you would use `global` instead.)

### VAR-I08 · Reassign and delete

Create three variables for a discharge form (`patient_id`, `discharge_date`, `notes`). Delete all three in one `del`
statement, then confirm with `locals()` that none of them remain.

### VAR-I09 · Syntax variations

Small integers and short strings may be cached, so `is` can be misleading. Compare `x = 1000; y = int("1000")` with both `==`
and `is` and explain in a comment why `==` is the right choice for values.

### VAR-I10 · Simple creation

Create variables `name`, `age`, `insurance` from `PATIENTS[1]` with one dictionary unpacking step using
`operator.itemgetter`. Print them.

### VAR-I11 · Syntax variations

Use nested unpacking to extract values from `record = (101, ("Maria", "Lopez"), [128, 82])` into `pid`, `first`, `last`,
`sys_bp`, `dia_bp` in one statement.

### VAR-I12 · Reassign and delete

Immutable values are replaced, not changed. Show this with `name = "maria"`: print `id(name)`, then do `name = name.title()`
and print the new id and value.

### VAR-I13 · Simple creation

Add type hints to these variables and print `__annotations__`-style info using a small class:
`patient_id: int`, `name: str`, `charge: float | None`. (Hint: define them in a class body and print `Visit.__annotations__`.)

### VAR-I14 · Syntax variations

Use the walrus operator `:=` to read the length of a patient's name once and reuse it: print `"Long name (N chars)"` only
when the name of each patient in `PATIENTS` is longer than 11 characters.

### VAR-I15 · Simple creation

Read configuration from environment variables: get `AMERIMED_ENV` with `os.environ.get`, defaulting to `"dev"`, and store it
in `env`. Print the value.

## Advanced

### VAR-A01 · Reassign and delete

Demonstrate the aliasing trap with default lists: build `ward = [[]] * 3` and append `"Maria"` to `ward[0]`. Print the result,
explain the problem in a comment, then build it correctly with a list comprehension.

### VAR-A02 · Reassign and delete

Use `copy.copy` and `copy.deepcopy` on `chart = {"id": 101, "allergies": ["Latex"]}`. Append to the allergies of each copy
and print the original after each step to show the difference.

### VAR-A03 · Simple creation

Explain the LEGB lookup rule with code: write `outer()` that sets `level = "enclosing"` and contains `inner()` (sets its own
`level = "local"`) and `reads_enclosing()` (no assignment). Return what each sees, and show that `len` is found in the
built-in scope because no other scope defines it.

### VAR-A04 · Syntax variations

Write `safe_name(text)` that converts any column header like `"Patient ID"`, `"2nd Opinion?"` or `"class"` into a valid,
non-keyword snake_case Python variable name (prefix `_` when it starts with a digit, add `_` suffix for keywords).
Test it on the three headers.

### VAR-A05 · Simple creation

Create variables dynamically from a dict of settings `{"max_beds": 250, "er_wait_limit": 45}` WITHOUT using `globals()`
(use `types.SimpleNamespace`), and explain in a comment why creating variables with `globals()`/`exec` is a bad idea.

### VAR-A06 · Syntax variations

Make "constants" that cannot be reassigned: create a frozen dataclass `Limits` with `MAX_BEDS=250` and `MAX_VISITORS=2`.
Show that assigning to a field raises `FrozenInstanceError`.

### VAR-A07 · Reassign and delete

Use `sys.getrefcount` to show the reference count of a list `bed_list` rise when you assign it to two more names and fall
after `del`. Print the counts (exact numbers can vary between Python versions, so print the differences).

### VAR-A08 · Simple creation

Use `weakref` to show that deleting the last strong reference to an object frees it: create a class `Chart`, make a
`weakref.ref` to an instance, `del` the instance and print what the weak reference returns.

### VAR-A09 · Syntax variations

Parse each line of `INTAKE_LINES` with unpacking: `pid, name, dob, state = ...`. Skip lines that do not unpack into exactly
four fields (catch `ValueError`). Normalise name to title case and state to upper case and print the clean records.

### VAR-A10 · Reassign and delete

Explain the `UnboundLocalError` trap: write a function that reads a module-level counter `visits` then tries `visits += 1`
without `global`. Catch and print the error, then show the fixed version using a closure with `nonlocal`.

### VAR-A11 · Syntax variations

Use `match`/`case` with capture patterns to bind variables from each `ENCOUNTERS` row: print
`"<id>: ER visit for patient <pid>"` for Emergency encounters and `"<id>: <type>"` for the rest.

### VAR-A12 · Simple creation

Show that variables in a comprehension do not leak: run `[pid for pid in range(3)]` inside a function, then check whether
`pid` is defined afterwards. Compare with a normal `for` loop, where the loop variable does survive.

### VAR-A13 · Syntax variations

Write `describe(**vars)` that prints each variable name, its value, type and whether it is mutable
(mutable = list, dict, set, bytearray). Call it with a name, age, allergies list and a frozenset of flags.

### VAR-A14 · Reassign and delete

Use an f-string debug specifier (`f"{var=}"`) to print a compact snapshot of `patient_id`, `charge` and `charge * 0.8`
(expected payer share) for encounter 1002 from `ENCOUNTERS`.

### VAR-A15 · Simple creation

Build a small "variable inspector": for every global name in the `amerimed` module that is UPPER_CASE, print the name,
type and length (for collections). Use `vars(module)`.

## Expert

Expert questions are job-ready challenges: each one combines several ideas, has traps in the data and ends with **acceptance checks**. Paste the checks under your answer and run it: if every `assert` passes, your answer is correct.

### VAR-E01 · Reassign and delete (aliasing)

A nurse writes `saved = census` to "save" the ward census before updating it, and the saved copy changes too.
Write `snapshot(census)` that returns a copy that never changes when `census` (a dict of ward -> list of patient ids)
is modified later, and `diff(before, after)` that returns `{ward: (added_ids, removed_ids)}` for the wards that changed.

Acceptance checks:

```python
census = {"ICU": [101, 102], "ER": [103]}
before = snapshot(census)
census["ICU"].append(104); census["ER"].remove(103); census["Peds"] = [105]
assert before == {"ICU": [101, 102], "ER": [103]}
assert before["ICU"] is not census["ICU"]
assert diff(before, census) == {"ICU": ([104], []), "ER": ([], [103]), "Peds": ([105], [])}
```

### VAR-E02 · Multiple assignment

Three providers rotate on call: `("Nair", "Reed", "Kim")` means Nair is primary, Reed backup and Kim off.
Each day everyone moves up one place. Write `rotate(oncall, days)` that uses only tuple unpacking and assignment for
the move (no list methods) and never moves more than 2 times, even for a huge `days`. Then write `schedule(oncall, n)`
that returns `n` daily tuples starting with today.

Acceptance checks:

```python
assert rotate(("Nair", "Reed", "Kim"), 1) == ("Reed", "Kim", "Nair")
assert rotate(("Nair", "Reed", "Kim"), 3) == ("Nair", "Reed", "Kim")
assert rotate(("Nair", "Reed", "Kim"), 1_000_000_001) == ("Kim", "Nair", "Reed")
assert schedule(("Nair", "Reed", "Kim"), 4)[-1] == ("Nair", "Reed", "Kim")
```

### VAR-E03 · Naming rules

Column headers from a lab export must become Python variable names. Write `to_identifier(label)`:
lower-case; every run of characters other than `a-z` and `0-9` becomes one `_`; no leading or trailing `_`; a leading
digit gets a `_` prefix; a Python keyword gets a `_` suffix. Also write `is_valid_name(s)`, True only for valid
identifiers that are not keywords. Every output of `to_identifier` must pass `is_valid_name`.

Acceptance checks:

```python
assert to_identifier("Heart Rate (bpm)") == "heart_rate_bpm"
assert to_identifier("  2nd Opinion?? ") == "_2nd_opinion"
assert to_identifier("class") == "class_"
assert to_identifier("Temp °F") == "temp_f"
assert not is_valid_name("2nd") and not is_valid_name("for") and is_valid_name("_x1")
assert all(is_valid_name(to_identifier(s)) for s in ["Heart Rate (bpm)", "2nd Opinion", "class", "None", "a-b-c", "!!"])
```

### VAR-E04 · Simple creation, reassign and delete

Build a tiny "variable table" interpreter for a nurse's scratchpad. `run(lines)` executes the commands and returns the
final table (a dict). Commands: `set NAME VALUE` (VALUE is an int, or an existing NAME whose value is copied),
`del NAME` and `swap A B`. Unknown names, invalid identifiers and unknown commands raise `ValueError` with the line
number in the message. Do **not** use `eval` or `exec`.

Acceptance checks:

```python
assert run(["set bed 4", "set icu bed", "set bed 7", "swap bed icu"]) == {"bed": 4, "icu": 7}
assert run(["set a 1", "del a"]) == {}
assert run(["set t -3"]) == {"t": -3}
for bad in (["del ghost"], ["set 9x 1"], ["set a b"], ["jump a"]):
    try:
        run(bad); raise AssertionError("should fail")
    except ValueError as e:
        assert "line 1" in str(e)
```

### VAR-E05 · Constants

Python has no real constants. Make `LIMITS` a read-only settings object for vital-sign limits that supports attribute
access (`LIMITS.MAX_SYSTOLIC`) and mapping access (`LIMITS["MAX_SYSTOLIC"]`), where **any** attempt to assign, delete or
add a value raises `AttributeError` or `TypeError`. Use it to flag VITALS rows above `MAX_SYSTOLIC = 140` or
`MAX_HEART_RATE = 100` (a missing heart rate is not a flag), returning `(patient_id, date)` pairs.

Acceptance checks:

```python
from amerimed import VITALS
assert LIMITS.MAX_SYSTOLIC == LIMITS["MAX_SYSTOLIC"] == 140
for attempt in (lambda: setattr(LIMITS, "MAX_SYSTOLIC", 200),
                lambda: LIMITS.__setitem__("MAX_SYSTOLIC", 200),
                lambda: delattr(LIMITS, "MAX_HEART_RATE"),
                lambda: setattr(LIMITS, "NEW", 1)):
    try:
        attempt(); raise AssertionError("constant was changed")
    except (AttributeError, TypeError):
        pass
assert flagged(VITALS) == [(102, "2024-01-09"), (103, "2024-01-15"), (104, "2024-02-11"), (106, "2024-03-01")]
```
