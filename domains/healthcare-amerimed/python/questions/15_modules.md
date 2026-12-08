# 15 · Python Modules

[All topics](README.md) · [Practice data](DATA_GUIDE.md) · Study material: [python-modules/modules](https://github.com/tinitiateprime/python/tree/main/python-modules/modules)

Subtopics: using your own module, importing module content (from ... import), aliasing modules, the math module and other standard-library modules, packages.

Many answers create small files with `pathlib.Path.write_text` so they can run anywhere; in your own work, create the files in your editor instead. In the instructor answers, `_setup()` only adds the current folder to `sys.path` and clears import caches so freshly written files can be imported.

Put `amerimed.py` in the same folder as your answer file and start with `from amerimed import *` whenever a question uses PATIENTS, ENCOUNTERS, CLAIMS or the other practice data.

## Beginner

### MOD-B01 · Using my module

Create a module `vitals_utils.py` with a function `f_to_c(f)` and a constant `NORMAL_TEMP_F = 98.6`. In your main script
`import vitals_utils` and print `vitals_utils.f_to_c(vitals_utils.NORMAL_TEMP_F)`.

### MOD-B02 · Import module content

Use `from vitals_utils import f_to_c, NORMAL_TEMP_F` (create the module as in the previous question) and call the function
without the module prefix.

### MOD-B03 · Aliasing modules

Import `statistics` as `st` and `datetime` as `dt`. Print the mean systolic pressure from VITALS and today's date type.

### MOD-B04 · Aliasing modules

Import a function with an alias: `from math import sqrt as square_root` and compute the square root of 144.

### MOD-B05 · Math module

Use `math.ceil` to compute how many 30-tablet bottles are needed for 95 tablets, and `math.floor` for complete weeks in 45 days.

### MOD-B06 · Math module

Use `math.pi` to compute the area of a circular wound with diameter 3.2 cm, rounded to 2 decimals, and `math.pow(2, 10)`.

### MOD-B07 · Standard library

Use the `random` module with `random.seed(42)` to pick a random patient name from PATIENTS and shuffle a copy of the ward list.

### MOD-B08 · Standard library

Use the `datetime` module to print today's date in `YYYY-MM-DD` and the date 30 days after `2024-01-05`.

### MOD-B09 · Module attributes

Print the `__name__` of the `math` module and of your current script, and list 5 names from `dir(math)` that do not start
with `_`.

### MOD-B10 · Using my module

Create `greetings.py` with `def welcome(name): return f"Welcome to AmeriMed, {name}!"`. Import it and greet the first three
patients.

### MOD-B11 · Standard library

Use the `os` module to print the current working directory's last folder name type and `os.sep`; use `platform.system()`.

### MOD-B12 · Import module content

Import the practice data with `from amerimed import PATIENTS, CLAIMS` and print the number of rows in each.

### MOD-B13 · Math module

Use `math.isclose` to compare `0.1 + 0.2` with `0.3`, and `math.fsum` to add `[0.1] * 10` exactly.

### MOD-B14 · Standard library

Use the `string` module: print `string.ascii_uppercase` and check that every character of `"ICU"` is in it.

### MOD-B15 · Module search path

Print the first 3 entries of `sys.path` and explain in a comment where Python looks for modules.

## Intermediate

### MOD-I01 · __name__ guard

Create `billing.py` with a function `total(claims)` and test code under `if __name__ == "__main__":`. Show that importing
the module does NOT run the test code, while running it as a script does (use `runpy.run_path`).

### MOD-I02 · Packages

Create a package `amerimed_pkg/` with `__init__.py`, `patients.py` (function `find(pid)`) and `claims.py` (function
`denied()`). Import with `from amerimed_pkg import patients, claims` and call both.

### MOD-I03 · Packages

Use `__init__.py` to expose a clean public API: in `clinic/__init__.py` import `admit` from `clinic/adt.py` and define
`__all__ = ["admit"]`. Then `from clinic import *` and call `admit`.

### MOD-I04 · Module caching

Show that a module is executed only once: create `counter_mod.py` that prints `loading` at import time. Import it twice and
check `sys.modules`. Then use `importlib.reload` to run it again.

### MOD-I05 · Dynamic import

Import a module by name from a string with `importlib.import_module`. Given `["statistics", "json", "nonexistent_mod"]`,
import each and print its `__name__` or the error.

### MOD-I06 · Relative imports

In a package `ehr/` with `ehr/core/models.py` and `ehr/core/services.py`, make `services.py` use a relative import
`from .models import Patient`. Import `ehr.core.services` and create a patient through a service function.

### MOD-I07 · Math module

Compute the geometric mean of growth factors `[1.05, 0.98, 1.10]` with `math.prod` and `** (1/n)`, the GCD of 84 and 36,
and `math.dist` between two points (ER at (0, 0), ICU at (30, 40)).

### MOD-I08 · Standard library

Use `collections.Counter` to count encounter types, `itertools.groupby` to group sorted claims by payer, and
`functools.reduce` to multiply `[2, 3, 4]`. (Three modules, three imports.)

### MOD-I09 · Module attributes

Create `config_mod.py` with a docstring, a `VERSION = "1.2.0"` and a private `_SECRET`. Import it and print `__doc__`,
`__file__` (file name only), `VERSION`, and show that `from config_mod import *` does not import `_SECRET`.

### MOD-I10 · Circular imports

Create two modules that import each other at the top (`a_mod` imports `b_mod` and vice versa, each using a function of the
other at import time) and show the error. Fix it by importing inside the function.

### MOD-I11 · Standard library

Use `json`, `csv` and `io` together: write CLAIMS to an in-memory CSV string with `csv.DictWriter` and convert the first row
back to JSON.

### MOD-I12 · Module search path

Put a module in a sub-folder `libs/` that is not on the path, show that importing fails, then add the folder to `sys.path`
and import it.

### MOD-I13 · Packages

Inspect a standard package: list the submodules of the `json` package with `pkgutil.iter_modules(json.__path__)` and print
whether `json` is a package (`hasattr(json, "__path__")`) and `math` is not.

### MOD-I14 · Import module content

Explain why `from module import *` is discouraged: create `meds_a.py` and `meds_b.py` that both define `dose()` and show the
second star-import silently replaces the first.

### MOD-I15 · Packages

Package initialisation code runs once: create `pharmacy_pkg/__init__.py` that sets `__version__ = "2.1.0"` and builds a
formulary dict from PRESCRIPTIONS at import time (print `initialising` when it runs). Import the package and one of its
submodules twice and show the init code ran once.

## Advanced

### MOD-A01 · Plugin loading

Build a plugin system: put report modules in a `reports/` folder; each has `NAME` and `run(data)`. Discover them with
`pkgutil.iter_modules` + `importlib.import_module` and run each on CLAIMS.

### MOD-A02 · Dynamic import

Load a module from an arbitrary file path (not on sys.path) with `importlib.util.spec_from_file_location` and
`module_from_spec`. Use it to load `site_rules/austin_rules.py` that defines `MAX_ER_WAIT = 30`.

### MOD-A03 · Lazy import

Implement lazy loading with a module-level `__getattr__` (PEP 562): `heavy_pkg/__init__.py` loads the submodule `analytics`
only when `heavy_pkg.analytics` is first accessed. Prove it with a print inside the submodule.

### MOD-A04 · Module as singleton

Modules are singletons. Create `audit_log.py` holding a module-level list and `record(event)`. Import it from two other
modules (`ward.py`, `pharmacy.py`) that both record events; show the shared list contains both.

### MOD-A05 · Namespace packages

Create a namespace package (no `__init__.py`) split across two folders `vendor_a/amerimed_ext/labs.py` and
`vendor_b/amerimed_ext/imaging.py`. Add both folders to `sys.path` and import both submodules from `amerimed_ext`.

### MOD-A06 · Running packages

Make a package runnable with `python -m`: create `triage_cli/__main__.py` that prints the ESI level for a pain score given in
`sys.argv`. Run it with `runpy.run_module("triage_cli", run_name="__main__")` after setting `sys.argv`.

### MOD-A07 · Import hooks

Write a tiny import hook (a `MetaPathFinder` + `Loader`) that makes `import icd_virtual` produce a module built from the
`ICD10_CODES` dict at runtime, with one attribute per code (dots replaced by `_`). Remove the hook afterwards.

### MOD-A08 · Module design

Refactor a "god script" into modules: given one file with data loading, calculations and printing mixed together, split it
into `data.py`, `calc.py`, `report.py` and `main.py` (each with one responsibility). Create the files and run `main.py`.

### MOD-A09 · Versioning

Write `require(module_name, min_version)` that imports a module, reads its `__version__` (or `importlib.metadata.version`),
compares versions numerically (not as strings: "1.10" > "1.9") and raises `ImportError` if too old. Test with `json` and
`pip`/`pytest` if installed.

### MOD-A10 · Testing modules

Use `unittest.mock.patch.dict(sys.modules, ...)` to fake an unavailable module (`pyodbc`) so code that imports it can be
tested without the real driver. Show the fake connect function being called.

### MOD-A11 · Module introspection

Use `inspect` on your own module: create `toolkit.py` with two functions and a class, import it, and list all public
functions with their signatures and first docstring line using `inspect.getmembers`.

### MOD-A12 · Configuration modules

Pick a settings module at runtime by environment variable: create `settings_dev.py` and `settings_prod.py`; load
`settings_<AMERIMED_ENV>` (default dev) with importlib and print the DB host. Try both values.

### MOD-A13 · Packages

Create a package with subpackages `amr/` -> `amr/clinical/vitals.py` and `amr/billing/claims.py`, where `claims.py` uses an
absolute import of `amr.clinical.vitals` and `vitals.py` uses `from ..billing import claims` lazily inside a function.
Call functions across both.

### MOD-A14 · Standard library

Use `importlib.resources` to read a data file shipped inside a package (`formulary/data/drugs.txt`) without hard-coding
paths. Print the drug list.

### MOD-A15 · Module design

Hide implementation details: in `scheduling.py` expose only `book()` via `__all__`, keep helpers `_slot_free()` private, and
add a module-level `__dir__` that returns only the public names. Show `dir(scheduling)` and `from scheduling import *`.

## Expert

Expert questions are job-ready challenges: each one combines several ideas, has traps in the data and ends with **acceptance checks**. Paste the checks under your answer and run it: if every `assert` passes, your answer is correct.

### MOD-E01 · Using your own module (import caching and reload)

Write a module `formulary.py` (create it from your answer with `Path.write_text`) holding `DRUGS = {"Metformin": 500}`
and `def max_dose(drug)`. Import it, then change the file on disk to `{"Metformin": 1000}` and show that a second
`import formulary` still sees 500 (modules are cached in `sys.modules`), while `importlib.reload` sees 1000. Also show
that `from formulary import DRUGS` taken **before** the reload still points at the old dict.

Acceptance checks:

```python
# printed by your answer, in this order:
# first import 500
# second import 500 (cached: True)
# after reload 1000
# old from-import 500
```

### MOD-E02 · Importing module content (circular imports)

Create two modules that import each other: `patients.py` needs `billing.balance()` and `billing.py` needs
`patients.PATIENT_NAMES`. Show that `from billing import balance` at the **top** of `patients.py` fails with an
`ImportError` mentioning a partially initialized module, then fix it two ways: (1) `import billing` (module import,
attribute used later inside a function) and (2) moving the shared data into a third module `registry.py`.

Acceptance checks:

```python
# your answer must print an ImportError message containing "partially initialized module"
# and then: "fix 1: Maria Lopez owes 100.0" and "fix 2: Maria Lopez owes 100.0"
```

### MOD-E03 · The math module and other standard-library modules

Write `bmi_report(heights_cm, weights_kg)` using `math` and `statistics`: BMI per patient (`kg / m**2`, rounded with
`round(x, 1)`), plus `mean`, `median`, population `pstdev` and the 90th percentile using `statistics.quantiles(..., n=10,
method="inclusive")`. Use `math.isclose` (not `==`) to check that the mean of the BMIs equals `fsum(bmis)/len(bmis)`,
and `math.isfinite` to drop rows with a zero height. Return a dict.

Acceptance checks:

```python
heights = [165, 180, 170, 175, 0, 160]
weights = [68, 95, 59, 80, 70, 55]
r = bmi_report(heights, weights)
assert r["bmis"] == [25.0, 29.3, 20.4, 26.1, 21.5]
assert r["mean"] == 24.46 and r["median"] == 25.0 and r["p90"] == 28.02
assert r["pstdev"] == 3.21 and r["dropped"] == 1
```

### MOD-E04 · Packages (plugin discovery)

Build a plugin system: create a package `exporters/` with `__init__.py` and modules `csv_exporter.py` and
`json_exporter.py`, each defining `FORMAT = "csv"`/`"json"` and `def export(rows) -> str`. Write `load_plugins(pkg)`
that discovers every module in the package with `pkgutil.iter_modules` and `importlib.import_module` (no hard-coded
module names) and returns `{FORMAT: export}`. Modules without `FORMAT` are ignored. Export the first two PATIENTS ids
and names with both plugins.

Acceptance checks:

```python
import json
from amerimed import PATIENTS
rows = [{"patient_id": p["patient_id"], "name": p["name"]} for p in PATIENTS[:2]]
plugins = load_plugins("exporters")
assert sorted(plugins) == ["csv", "json"]
assert plugins["csv"](rows) == "patient_id,name\r\n101,Maria Lopez\r\n102,James Carter\r\n"
assert json.loads(plugins["json"](rows)) == rows
```

### MOD-E05 · Aliasing modules (lazy and optional imports)

Some AmeriMed servers have `pandas`, some do not. Write `get_dataframe_backend()` that tries `import pandas as pd` and
falls back to a tiny built-in `MiniFrame` class (with `len()`, `.columns` and `.sum(col)`) when pandas is missing.
Write `optional_import(name)` returning the module or `None` (catch `ModuleNotFoundError` only). Prove the fallback works
by simulating a missing module: temporarily put `None` into `sys.modules["pandas"]` (this makes `import pandas` raise
`ImportError`) and restore it afterwards.

Acceptance checks:

```python
import sys
from amerimed import ENCOUNTERS
assert optional_import("json").__name__ == "json" and optional_import("no_such_module_xyz") is None
backend = frame(ENCOUNTERS)                  # pandas if installed
assert len(backend) == 10
with pandas_hidden():
    mini = frame(ENCOUNTERS)
    assert type(mini).__name__ == "MiniFrame" and mini.sum("charge") == 19490.5
assert "pandas" not in sys.modules or sys.modules["pandas"] is not None
```
