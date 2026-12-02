# 13 · Python Functions

[All topics](README.md) · [Practice data](DATA_GUIDE.md) · Study material: [python-core-language/python-functions](https://github.com/tinitiateprime/python/tree/main/python-core-language/python-functions)

Subtopics: define and call, scope of variables, positional/keyword/default arguments, *args and **kwargs, empty and input parameters, loops and conditions inside functions, return values, list/tuple/dict parameters, pass by reference vs value, lambda functions.

Put `amerimed.py` in the same folder as your answer file and start with `from amerimed import *` whenever a question uses PATIENTS, ENCOUNTERS, CLAIMS or the other practice data.

## Beginner

### FUNC-B01 · Define and call

Write `greet_patient()` (no parameters) that prints `Welcome to AmeriMed Healthcare`. Call it twice.

### FUNC-B02 · Input parameters

Write `greet(name)` that prints `Hello, <name>`. Call it for every patient in PATIENTS.

### FUNC-B03 · Return value

Write `f_to_c(temp_f)` that returns the Celsius temperature rounded to 1 decimal. Print the result for 98.6 and 101.3.

### FUNC-B04 · Positional arguments

Write `bmi(weight_kg, height_m)` returning the BMI rounded to 1 decimal. Call it with positional arguments (82, 1.78).

### FUNC-B05 · Keyword arguments

Call the same `bmi` function with keyword arguments in reverse order: `bmi(height_m=1.65, weight_kg=68.5)`.

### FUNC-B06 · Default arguments

Write `copay(charge, rate=0.2)` returning the patient's share. Call it with only the charge (180) and with rate 0.1.

### FUNC-B07 · Variable length arguments

Write `total_charges(*charges)` that returns the sum of any number of charges. Call it with 1, 3 and 0 arguments.

### FUNC-B08 · Keyword variable length arguments

Write `print_record(**fields)` that prints each `key: value`. Call it with `id=101, name="Maria", state="TX"`.

### FUNC-B09 · Conditions in functions

Write `is_fever(temp_f)` that returns True when temp >= 100.4. Use it to print the patient ids with fever from VITALS.

### FUNC-B10 · Loops in functions

Write `count_status(status)` that loops over ENCOUNTERS and returns how many have that status. Call it for Open and Closed.

### FUNC-B11 · Scope of variables

Show local vs global scope: a global `hospital = "AmeriMed"` and a function that creates a local `hospital = "Clinic"` and
prints it. Print the global after calling the function.

### FUNC-B12 · Return value

Write `min_max_avg(values)` that returns three values (a tuple). Use it on the heart rates in VITALS (skip None).

### FUNC-B13 · List input parameter

Write `average(numbers)` that takes a list and returns the average, or 0 for an empty list. Test both cases.

### FUNC-B14 · Lambda functions

Write a lambda `full_name = lambda first, last: ...` that returns `"Last, First"` and call it.

### FUNC-B15 · Dict input parameter

Write `describe_patient(patient)` that takes a patient dict and returns `"Maria Lopez (TX, Medicare)"`. Use it on all PATIENTS.

## Intermediate

### FUNC-I01 · Default arguments

Show the mutable default argument bug: `add_allergy(allergy, allergies=[])` called twice keeps old data. Fix it with
`allergies=None`.

### FUNC-I02 · Pass by reference

Python passes object references. Write `discharge(census, pid)` that removes `pid` from a list in place, and
`rename(name)` that reassigns its parameter. Show which change is visible to the caller.

### FUNC-I03 · Pass by value

Show that ints/strings/tuples behave "like pass-by-value": a function that does `count += 1` on its parameter does not change
the caller's int. Then return the new value instead.

### FUNC-I04 · Keyword-only and positional-only

Write `schedule(patient_id, /, provider_id, *, day="Mon", time="09:00")`. Show valid calls and catch the TypeError for
`schedule(patient_id=101, provider_id=2)` and `schedule(101, 2, "Tue")`.

### FUNC-I05 · Variable length arguments

Write `log_event(level, *messages, sep=" | ", **context)` that prints `[LEVEL] msg1 | msg2 {context}`. Call it with several
combinations.

### FUNC-I06 · Unpacking arguments

Call `bmi(weight_kg, height_m)` with a tuple using `*` and with a dict using `**`. Then call `print_record(**PATIENTS[0])`.

### FUNC-I07 · Lambda functions

Use lambdas as sort keys: sort PATIENTS by insurance then name, and CLAIMS by the unpaid amount (billed - paid) descending.

### FUNC-I08 · Scope of variables

Use `global` to keep a module-level counter of chart views: create `VIEWS = 0` at module level and write
`view_chart(pid)` that increments `VIEWS` and returns the count. Call it three times.

### FUNC-I09 · Return value

Write `find_patient(pid)` that returns the patient dict or `None`. Write `patient_name(pid)` that uses it and returns
`"Unknown"` when not found. Explain why returning None is better than printing inside the function.

### FUNC-I10 · Tuple input parameter

Write `bp_category(reading)` that accepts a `(systolic, diastolic)` tuple and returns Normal / Elevated / Stage 1 / Stage 2
(Stage 2 if sys >= 140 or dia >= 90; Stage 1 if sys >= 130 or dia >= 80; Elevated if sys >= 120). Apply to VITALS.

### FUNC-I11 · Functions as values

Store functions in a dict to compute different statistics (`"min"`, `"max"`, `"avg"`) over the charges and call them by name.

### FUNC-I12 · Docstrings and annotations

Write `claim_balance(billed: float, paid: float) -> float` with a docstring. Print `help`-style info: `__doc__`,
`__annotations__` and `__name__`.

### FUNC-I13 · Recursion

Write a recursive function `count_beds(dept)` that totals beds in a nested department tree
`{"beds": 4, "children": [{"beds": 10, "children": []}, ...]}`.

### FUNC-I14 · Lambda functions

Use `map`, `filter` and lambdas to get the names (upper case) of patients born before 1970.

### FUNC-I15 · Validation in functions

Write `admit(patient_id, ward, beds_free)` that raises `ValueError` for an unknown patient id or an unknown ward and returns
the new beds_free otherwise. Call it with good and bad values inside try/except.

## Advanced

### FUNC-A01 · Closures

Write a factory `make_copay_calculator(rate, cap)` that returns a function computing `min(charge * rate, cap)`. Create
calculators for Medicare (20%, cap 500) and Aetna (10%, cap 250) and apply them to encounters by payer.

### FUNC-A02 · Higher-order functions

Write `pipeline(*steps)` that returns a function applying each step in order to a record. Build a cleaning pipeline for
INTAKE_LINES: strip -> split on `|` -> strip fields -> validate 4 fields (else None) -> to dict.

### FUNC-A03 · Recursion

Write a recursive `flatten(obj)` that turns any nesting of lists/tuples into a flat list, and a recursive
`depth(obj)` that returns the maximum nesting depth. Then rewrite `flatten` iteratively with a stack.

### FUNC-A04 · Memoization

Compute the number of ways to schedule `n` visits using 1-day and 2-day blocks (a Fibonacci-like recurrence) recursively.
Show how slow it is for n=30 without caching (count calls), then use `functools.cache`.

### FUNC-A05 · Scope of variables

Demonstrate closures capturing variables by reference in a loop: create a list of lambdas for wards `["ICU", "ER", "Ward"]`
that each should return their ward name; show the late-binding bug and fix it two ways (default arg, factory function).

### FUNC-A06 · Function introspection

Use `inspect.signature` to write `call_with_available(fn, data)` that calls a function passing only the parameters it
accepts from a big dict. Use it to call several report functions with one PATIENTS record.

### FUNC-A07 · Generic functions

Use `functools.singledispatch` to write `render(value)` that formats floats as money, dates as `MM/DD/YYYY`, lists as comma
lists, None as `-` and anything else with `str`. Render a mixed row.

### FUNC-A08 · Partial functions

Use `functools.partial` to create `medicare_copay = partial(copay, rate=0.2, cap=500)` and `aetna_copay`. Show the partial's
`.func`, `.args`, `.keywords` and compare with a lambda-based version.

### FUNC-A09 · Generators as functions

Write a generator function `encounters_for(pid)` that yields encounters lazily, and `paged(iterable, size)` that yields
lists of `size`. Show lazy evaluation by printing when each item is produced.

### FUNC-A10 · Recursion

Write a recursive backtracking function that assigns 4 nurses to 3 shifts (Day, Evening, Night) so that each shift has at
least one nurse and Ana does not work Night. Count all valid assignments and print the first two.

### FUNC-A11 · Return value

Write `analyze_claims(claims)` returning a `NamedTuple` `ClaimStats(count, billed, paid, denied_ids, rate)` instead of a bare
tuple, and explain in a comment why it's better for callers.

### FUNC-A12 · Keyword variable length arguments

Write `query(table, *, order_by=None, limit=None, **filters)` that filters a list of dicts with equality filters, supports
`field__gt`/`field__lt`/`field__in` suffixes, sorting and limit. Run three queries on ENCOUNTERS.

### FUNC-A13 · Lambda functions

Compose functions: write `compose(*fns)` so `compose(f, g, h)(x) == f(g(h(x)))` using `functools.reduce`. Use it with
lambdas to turn a raw name `"  maria LOPEZ "` into `"LOPEZ, Maria"`.

### FUNC-A14 · Pass by reference

Write a "pure" version and an "in-place" version of `apply_payment(claim, amount)`. The pure version returns a new dict and
leaves the original untouched; the in-place one mutates and returns None. Show both behaviours on a copy of `CLAIMS[4]`.

### FUNC-A15 · Type hints

Write a fully typed function `summarize(rows: Iterable[Mapping[str, Any]], key: str, value: str) -> dict[str, float]` that
sums `value` grouped by `key`, skipping None. Use it for charges by type and paid by payer; print `typing.get_type_hints`.
