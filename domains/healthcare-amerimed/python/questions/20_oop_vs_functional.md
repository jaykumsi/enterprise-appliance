# 20 · OOP vs Functional Programming

[All topics](README.md) · [Practice data](DATA_GUIDE.md) · Study material: [python-object-oriented-programming/oop-vs-functional-programming](https://github.com/tinitiateprime/python/tree/main/python-object-oriented-programming/oop-vs-functional-programming)

Subtopics: solving the same problem with classes (state + methods) and with pure functions (data in, data out), immutability, higher-order functions, and testing each style.

Put `amerimed.py` in the same folder as your answer file and start with `from amerimed import *` whenever a question uses PATIENTS, ENCOUNTERS, CLAIMS or the other practice data.

## Beginner

### OOPFP-B01 · Functional style

Write a pure function `copay(charge, rate)` (no side effects, same input -> same output). Call it twice with the same values.

### OOPFP-B02 · OOP style

Write the same calculation as a class `CopayCalculator` that stores `rate` in `__init__` and has a method `copay(charge)`.

### OOPFP-B03 · Functional style

Use `map` with a function to convert all charges in ENCOUNTERS (None -> 0) to cents (int).

### OOPFP-B04 · Functional style

Use `filter` to keep only Closed encounters and print their ids.

### OOPFP-B05 · Functional style

Use `functools.reduce` to total the paid amount of all claims.

### OOPFP-B06 · OOP style

Write `class Counter` with a `count` attribute and `increment()` method; create one and increment it 3 times. Then write the
functional equivalent `increment(count) -> count + 1`.

### OOPFP-B07 · Side effects

Spot the side effect: `def add_charge(bill, amount): bill.append(amount); return sum(bill)`. Show that calling it twice with the
same list returns different results, then write a pure version.

### OOPFP-B08 · Immutability

Represent a patient as a tuple (immutable) and as a dict (mutable). "Change" the state in each: for the tuple create a new tuple,
for the dict update it in place.

### OOPFP-B09 · Functional style

Use a list comprehension (functional style) to get the names of patients on Medicare.

### OOPFP-B10 · OOP style

Write `class PatientList` that wraps PATIENTS and has a method `on_plan(plan)` returning names. Compare to the comprehension.

### OOPFP-B11 · Higher-order functions

Write `apply_to_all(fn, values)` that returns `[fn(v) for v in values]`, and use it with `round` and with a lambda that converts
F to C on `[98.6, 101.3]`.

### OOPFP-B12 · Functional style

Use `sorted` with a key function (no mutation of the original) to sort CLAIMS by billed amount; show the original order is
unchanged. Compare with `list.sort()` which mutates.

### OOPFP-B13 · OOP style

Write `class Thermometer` that remembers every reading (state) and has `average()`. Then write a pure function
`average(readings)`. Use both on the VITALS temperatures.

### OOPFP-B14 · Functional style

Use `any()` and `all()` with generator expressions to check whether any patient is from FL and whether all claims have a
claim_id starting with `"C-"`.

### OOPFP-B15 · Comparison

In 3-4 comment lines, write when you would pick a class vs functions for an AmeriMed feature, then print the two short
answers as a dict.

## Intermediate

### OOPFP-I01 · Same problem, two styles

Compute the total charges per patient twice: (a) OOP — a `BillingLedger` class with `post(encounter)` and `totals()`;
(b) functional — a pure function using a dict comprehension over sorted/grouped data. Assert both give the same result.

### OOPFP-I02 · Immutability

Model a claim as a frozen dataclass and write pure "update" functions `pay(claim, amount)` and `deny(claim)` that return NEW
claims using `dataclasses.replace`. Show the original is unchanged.

### OOPFP-I03 · Higher-order functions

Write `make_filter(**criteria)` that returns a predicate function, and combine predicates with `and_(*preds)` and `not_(pred)`.
Find Closed non-Emergency encounters with provider 2.

### OOPFP-I04 · Function composition

Build a data pipeline as composed pure functions: `parse -> clean -> validate -> to_record` over INTAKE_LINES, using a
`compose` helper. Invalid lines return None and are dropped at the end.

### OOPFP-I05 · Closures vs objects

Implement a running-average tracker twice: as a closure (`make_averager()` returning a function that keeps state with
`nonlocal`) and as a class with `__call__`. Feed both the systolic readings from VITALS.

### OOPFP-I06 · Testing both styles

Write a tiny test for each style: a pure function `bmi(kg, m)` (test with direct asserts) and a `Scale` class with
state (needs setup before asserting). Run the tests and print `all tests passed`.

### OOPFP-I07 · Functional style

Use `itertools` (functional building blocks) to: chain two lists of patient ids, take the first 3 with `islice`, compute
running totals of charges with `accumulate`, and group claims by status with `groupby`.

### OOPFP-I08 · OOP style

Model a `Ward` as an object with invariants (never more patients than beds). Show that the class protects its invariant in
`admit()`, while a plain dict-based functional approach needs every function to re-check it.

### OOPFP-I09 · Partial application

Use `functools.partial` to specialise a general function `price(charge, rate, cap)` into `medicare_share` and `aetna_share`,
and compare with creating small classes for each payer.

### OOPFP-I10 · Recursion vs iteration

Sum the beds in a nested department tree recursively (functional) and with an explicit stack in a `TreeWalker` class
(imperative/OOP). Assert both totals match.

### OOPFP-I11 · Data vs behaviour

Separate data from behaviour: define patients as `NamedTuple`s (data only) and a module of pure functions
(`age_on(p, date)`, `is_senior(p, date)`, `contact(p)`). Apply them to all PATIENTS.

### OOPFP-I12 · Lazy evaluation

Compare eager lists vs lazy generators: build a generator pipeline (`(e for e in ...)` -> map -> filter) over ENCOUNTERS that
prints when each item is processed, and show that nothing runs until you consume it with `next()`.

### OOPFP-I13 · OOP style

Implement a `ClaimProcessor` class whose methods `validate()`, `adjudicate()`, `report()` share state through `self`, then a
functional version where each step is a function that takes and returns a plain dict. Print the final reports of both.

### OOPFP-I14 · Higher-order functions

Write a decorator `audited` (functional technique) that logs calls to any function into a list, and apply it to a pure
`discharge_summary(pid)` function. Compare with adding a logging method to a class.

### OOPFP-I15 · Mutability bugs

Show a shared-state bug in OOP: a class-level `notes = []` default shared by all charts. Then show the functional approach
(return new tuples) can't have this bug.

## Advanced

### OOPFP-A01 · Event sourcing

Implement a patient account functionally with event sourcing: a list of events (`charge`, `payment`, `adjustment`) and a pure
`apply(state, event)` reduced over the events to get the balance; replay to any point in time. Then show the OOP equivalent
mutating a balance and why the event log is more auditable.

### OOPFP-A02 · Expression problem

Show the "expression problem": with classes, adding a new TYPE (Telehealth encounter) is easy but adding a new OPERATION
(export_hl7) touches every class; with functions + `singledispatch`, adding an operation is easy. Implement both and add a
new type and a new operation to each.

### OOPFP-A03 · Functional core, imperative shell

Structure a nightly "denied claims" job as a functional core (pure functions: select denied, compute appeal priority, build
letters) and an imperative shell (I/O: read data, write letter files, print summary). Run it and show the files written.

### OOPFP-A04 · Immutable data structures

Implement an immutable, persistent "waiting list" as a tuple-based linked list (`(head, tail)` pairs) with pure `push`, `pop`
and `to_list` functions. Show that older versions remain valid after pushes (structural sharing).

### OOPFP-A05 · Testing

Use property-based thinking without libraries: generate 1,000 random claims and check invariants of a pure function
`settle(claim, payment)` (paid never exceeds billed, balance never negative, status Paid iff balance == 0). Show how a stateful
class version is harder to check (needs reset between cases).

### OOPFP-A06 · Concurrency friendliness

Explain why pure functions are safe to run in parallel: compute copays for all encounters with `concurrent.futures
.ThreadPoolExecutor.map` using a pure function, then show a race-prone class that increments a shared counter from threads
(protect it with a Lock to fix).

### OOPFP-A07 · Monads lite

Implement a minimal `Result` type (Ok/Err) to chain validations without exceptions: `parse_id -> find_patient ->
check_insurance`, where any step can fail. Use a `bind` method and run it for ids `"101"`, `"x"`, `"999"`, `"108"` (Self-Pay
-> error).

### OOPFP-A08 · Memoization

Pure functions can be cached safely. Cache an "expensive" risk score `risk(pid)` with `functools.lru_cache` and show the speed
of repeated calls; then show why caching a METHOD that depends on mutable `self` state can return stale results.

### OOPFP-A09 · Point-free pipelines

Build a reusable report pipeline from small functions using `operator.itemgetter`, `functools.partial`, `map`, `filter`, and
`sorted`, with NO explicit loops or lambdas: names of patients with Paid claims, sorted.

### OOPFP-A10 · Hybrid design

Design a hybrid: immutable dataclasses for data (`Encounter`, `Claim`), a small stateful `Hospital` object only where state is
essential (bed occupancy), and pure functions for every calculation (revenue, denial rate). Show a short scenario using all
three parts.

### OOPFP-A11 · Refactoring

Refactor an imperative, stateful function (given) that computes "average charge per encounter type, ignoring None, rounded"
into a pure functional version. Keep the original, run both on ENCOUNTERS, and assert they match.

### OOPFP-A12 · Dependency injection

Make code testable in both styles by injecting dependencies: an OOP `ReminderService(clock, sender)` and a functional
`send_reminders(encounters, now, send)`. Test both with a fake clock and a fake sender that records messages.

### OOPFP-A13 · State machines

Model encounter status transitions as data (a dict of allowed transitions) with a pure `transition(state, event)` function, and
reduce a list of events over it. Compare with a class holding state. Invalid events should return the state unchanged plus an
error list.

### OOPFP-A14 · Generators as functional streams

Process a (simulated) infinite stream of monitor readings functionally with generators: `readings()` yields heart rates forever
(cycle through VITALS values, None skipped), `windows(stream, n)` yields rolling windows, `alerts(windows)` yields a message when
the window average exceeds 85. Take the first 3 alerts with `itertools.islice`. Then write the same as a stateful `Monitor`
class with `feed(hr)` returning an alert or None.

### OOPFP-A15 · Performance trade-offs

Compare performance of three styles for summing paid amounts of Paid claims over 200,000 generated claims: OOP (objects with
methods), functional (`sum` + generator), and imperative loop. Print which was fastest (varies) and verify equal results.
