# 16 · Custom Module Folders (Packages)

[All topics](README.md) · [Practice data](DATA_GUIDE.md) · Study material: [python-modules/custom-module-folder](https://github.com/tinitiateprime/python/tree/main/python-modules/custom-module-folder)

Subtopics: module files with functions (addition_module, math_functions), caller scripts, `main()` and `if __name__ == "__main__"`, package folders with `__init__.py` (MathCalc), `__all__` in `__init__.py` (MathCalcInit_all) and runnable packages with `__main__.py` (MathModule).

Answers create the files with `pathlib` so they run anywhere. `_setup()` in the answers adds the current folder to `sys.path` and clears import caches.

Put `amerimed.py` in the same folder as your answer file and start with `from amerimed import *` whenever a question uses PATIENTS, ENCOUNTERS, CLAIMS or the other practice data.

## Beginner

### PKG-B01 · Module file

Create `charge_math.py` with `add_charges(a, b)` and `subtract_payment(total, paid)`. Write a caller that imports it and
prints the balance for C-5001 (billed 180, paid 144).

### PKG-B02 · Caller script

Create `unit_convert.py` with `lb_to_kg(lb)` and `in_to_cm(inches)`. In a caller, import both with `from ... import ...` and
convert 150 lb and 65 in.

### PKG-B03 · main function

Write a script `census.py` with a `main()` function that prints the number of patients, and call `main()` only under
`if __name__ == "__main__":`. Run it with `runpy.run_path`.

### PKG-B04 · main function

Import the `census` module from the previous question (create it again) and show that `main()` does not run on import,
but you can call `census.main()` yourself.

### PKG-B05 · Package folder

Create a folder `vitals/` with an empty `__init__.py` and a module `bp.py` containing `category(sys_bp)`. Import it with
`from vitals import bp`.

### PKG-B06 · Package folder

Using the `vitals` package, import with the full dotted name `import vitals.bp` and call `vitals.bp.category(...)`.

### PKG-B07 · Package folder

Create a package `calc/` with three modules `add2nums.py`, `sub2nums.py`, `mul2nums.py` (each one function). Import all three
and compute `(180 + 320) - 144` and `150 * 3`.

### PKG-B08 · __init__.py imports

Make the `calc` package easier to use: in `calc/__init__.py` import the three functions so callers can write
`from calc2 import add, sub, mul`.

### PKG-B09 · __all__

In `calc3/__init__.py` set `__all__ = ["add", "sub"]` (not `mul`). Show what `from calc3 import *` brings in.

### PKG-B10 · Module file

Create `hello_amerimed.py` that prints `Hello from AmeriMed` at import time. Import it and explain why top-level print
statements in modules are usually a bad idea.

### PKG-B11 · Module variables

Create `hospital_info.py` with variables `NAME`, `BEDS` and a list `WARDS`. Import it and print each variable.

### PKG-B12 · Runnable package

Create a package `hello_pkg/` with `__main__.py` that prints `Running hello_pkg`. Run it like `python -m hello_pkg` using
`runpy.run_module`.

### PKG-B13 · Caller script

Create `math_functions.py` with `square(n)` and `cube(n)`, and a caller that imports the module with an alias `mf` and prints
the squares of 1-5.

### PKG-B14 · Package folder

Print where an imported package lives on disk using `package.__file__` and `package.__path__` (show only the folder name).

### PKG-B15 · Module file

Show that a module file name must be a valid identifier: `my-module.py` cannot be imported with `import my-module`. Create
`my_module.py` instead and import it.

## Intermediate

### PKG-I01 · Package structure

Build a package `amerimed_core/` with modules `patients.py`, `encounters.py` and `reports.py`. `reports.py` imports from the
other two (relative imports) to print visits per patient. Call `reports.visits_per_patient()`.

### PKG-I02 · __main__.py

Create a runnable package `claims_tool/` with `__main__.py` that reads a status from `sys.argv` (default `"Denied"`) and prints
matching claim ids. Run it with and without an argument via `runpy.run_module`.

### PKG-I03 · __all__

Explain the difference between `__all__` (controls `import *`) and a leading underscore (convention for private). In a module
with `_helper()` and `public()`, show that `_helper` can still be imported explicitly.

### PKG-I04 · Subpackages

Create a package with subpackages: `hospital/clinical/labs.py` and `hospital/admin/staff.py`. From `staff.py` import a
function from `labs.py` with `from ..clinical.labs import ...`. Call it.

### PKG-I05 · Relative imports

Show why running a module that uses relative imports directly as a script fails (`attempted relative import with no known
parent package`), and that running it with `-m package.module` works (use `runpy.run_path` vs `runpy.run_module`).

### PKG-I06 · Package API

Create a package `meds/` whose `__init__.py` exposes a `Formulary` class from `meds/formulary.py` and a `check_interactions`
function from `meds/interactions.py`, and sets `__version__`. Use the public API only.

### PKG-I07 · Module reuse

Write a reusable `validators.py` module with `is_phone(s)`, `is_email(s)` and `is_state(s)`; import it in two different
"apps" (`intake.py`, `billing_app.py`) that each validate PATIENTS fields. Run both.

### PKG-I08 · Package data

Store a JSON config file inside a package (`settings_pkg/defaults.json`) and load it from `settings_pkg/__init__.py` using a
path relative to `__file__` (not the current working directory).

### PKG-I09 · Module docs

Add docstrings to a module, its function and a class, then print them with `help()`-style output using `pydoc.render_doc`
(plain text, first 6 lines).

### PKG-I10 · Caller script

Write a caller script that tries to import an optional module `fast_icd` and falls back to a slow built-in implementation
when it is missing (`try: import ... except ImportError:`).

### PKG-I11 · Package versions

Expose `__version__` in a package and read it two ways: `pkg.__version__` and by parsing `pkg/__init__.py` text with a regex
(as build tools do).

### PKG-I12 · main function

Write `main(argv=None)` in a module so it can be tested by passing a list (e.g. `main(["--state", "TX"])`) and run from the
command line with `sys.argv[1:]`. Call it from a test-like caller.

### PKG-I13 · Package folder

List the contents of a package programmatically: create a package with 3 modules and print their names using
`pkgutil.iter_modules`, then import them all into a dict `{name: module}`.

### PKG-I14 · __init__.py imports

Show the cost of eager imports in `__init__.py`: a package whose `__init__` imports a slow submodule (simulate with a print)
makes every `import pkg` pay that cost. Compare with importing the submodule only when needed.

### PKG-I15 · Module file

Create a module with a function that uses a module-level cache dict to avoid recomputing provider workloads. Import it and
call the function twice, printing whether the cache was used.

## Advanced

### PKG-A01 · Project layout

Create a "src layout" project: `project/src/amerimed_tools/__init__.py` + `cli.py`, and `project/tests/test_cli.py`. Add
`project/src` to `sys.path` (as an editable install would) and run the test function manually.

### PKG-A02 · Plugin registry

Build a package `exporters/` where each module registers itself in a registry dict defined in `exporters/registry.py` using
a decorator `@register("csv")`. Importing `exporters` auto-imports all modules (pkgutil in `__init__`). Export CLAIMS in
each format.

### PKG-A03 · Package refactoring

Move a function to a new module without breaking old imports: `old_utils.compute_bmi` must keep working (with a
`DeprecationWarning`) after the real code moves to `clinical/bmi.py`. Show both import paths work.

### PKG-A04 · Distribution

Write a minimal `pyproject.toml` for the `amerimed_tools` package (name, version, dependencies, a console script entry
point `amerimed-census = amerimed_tools.cli:main`). Parse it with `tomllib` and print the entry point.

### PKG-A05 · Testing packages

Use `importlib.reload` carefully: show that after reloading a module, objects created from the OLD class are not instances
of the NEW class (`isinstance` fails). Explain why reload is risky in production.

### PKG-A06 · Package design

Design a layered package `ehr2/` with `models.py` (dataclasses), `repository.py` (data access over amerimed lists),
`services.py` (business rules) and `api.py` (functions returning dicts). Lower layers must not import higher layers.
Call `api.patient_summary(102)`.

### PKG-A07 · Dependency check

Write a script that scans all `.py` files in a package folder with `ast` and lists which modules each file imports, then
flags any import from a higher layer (rule: `models` may import nothing from the package; `repository` may import `models`).

### PKG-A08 · Configuration per package

Give a package its own logger and config: `labsvc/__init__.py` creates `logging.getLogger(__name__)` with a `NullHandler`
(library best practice) and reads `LABSVC_TIMEOUT` from the environment with a default. A submodule logs through the
package logger. Show the logger names and that the app (not the library) decides where logs go.

### PKG-A09 · Entry points

Simulate console-script entry points: parse `"amerimed-census = amerimed_tools.cli:main"`, import the module and attribute
dynamically and call it. Create the package first.

### PKG-A10 · Package metadata

Use `importlib.metadata` to list the installed distributions that provide `requests` and `pytest`, their versions and
`requires` (first 3 dependencies).

### PKG-A11 · Testing packages

Write unit tests for the `calc` package (add/sub/mul) with `unittest`, put them in `tests/test_calc.py`, and discover and run
them programmatically with `unittest.TestLoader().discover`.

### PKG-A12 · Package structure

Turn the single-module `addition_module.py` + `addition_module_caller_script.py` pattern into a proper package with a public
API, private helpers, a `__main__.py` CLI and type hints. Print the tree of files you created and run the CLI.

### PKG-A13 · Import time

Measure how long importing a package takes with `time.perf_counter` around `importlib.import_module`, for a package whose
module does heavy work at import time vs one that defers work to a function. Print which is faster.

### PKG-A14 · Module conflicts

Show the "shadowing" problem: create a local file named `statistics.py` and show that `import statistics` picks up your file
instead of the standard library when the current folder is first on `sys.path`. Then remove it from `sys.modules` and fix.

### PKG-A15 · Package refactoring

Write a function `public_api(package)` that walks a package (recursively, `pkgutil.walk_packages`), imports every module and
returns `{module: [public callables]}` (respecting `__all__` when present). Use it on a small package you create.

## Expert

Expert questions are job-ready challenges: each one combines several ideas, has traps in the data and ends with **acceptance checks**. Paste the checks under your answer and run it: if every `assert` passes, your answer is correct.

### PKG-E01 · Package folders with __init__.py (public API)

Create a package `amerimed_billing/` with private modules `_rules.py` (rate tables) and `_calc.py` (calculations),
and an `__init__.py` that re-exports only `allowed_amount` and `copay`, defines `__all__`, and exposes
`__version__ = "1.2.0"`. Callers must never import from the private modules. Show that `from amerimed_billing import *`
brings in exactly the public names, and that `dir()` of the package contains the private modules too (underscore
means "private by convention", not enforced).

Acceptance checks:

```python
import amerimed_billing as ab
assert ab.__all__ == ["allowed_amount", "copay"] and ab.__version__ == "1.2.0"
assert ab.allowed_amount("Medicare", 180.0) == 144.0 and ab.copay("Aetna", 150.0) == 15.0
ns = {}
exec("from amerimed_billing import *", ns)
assert sorted(k for k in ns if not k.startswith("__")) == ["allowed_amount", "copay"]
assert "_rules" in dir(ab)
```

### PKG-E02 · Sub-packages and relative imports

Create `clinic/` with sub-packages `clinic/core/` (`models.py` with a `Patient` dataclass) and `clinic/reports/`
(`summary.py` that uses `from ..core.models import Patient` and `from . import formatting`). Running `summary.py`
directly as a script fails with "attempted relative import with no known parent package"; show that, and show that
`python -m clinic.reports.summary` works (run both with `subprocess` and capture the output).

Acceptance checks:

```python
# printed by your answer:
# script run fails: ImportError ... no known parent package
# module run prints: Maria Lopez (TX)
```

### PKG-E03 · main() and if __name__ == "__main__" (testable scripts)

Write a script `claims_report.py` whose `main(argv=None) -> int` parses `--status` and `--min-billed`, prints matching
CLAIMS ids and returns an exit code: 0 when something matched, 1 when nothing matched, 2 for a bad argument. The
module must do **nothing** on import (no printing). Test it three ways: import it and call `main([...])` directly,
run it with `subprocess` and check `returncode`, and prove importing it prints nothing.

Acceptance checks:

```python
import subprocess, sys
import claims_report
assert claims_report.main(["--status", "Paid", "--min-billed", "1000"]) == 0      # prints C-5002, C-5007
assert claims_report.main(["--status", "Denied", "--min-billed", "5000"]) == 1
r = subprocess.run([sys.executable, "claims_report.py", "--status", "Bogus"], capture_output=True, text=True)
assert r.returncode == 2
```

### PKG-E04 · __all__ in __init__.py (lazy loading)

A package `analytics/` has a slow sub-module `heavy.py` (simulate the cost by appending to a module-level `LOADED`
list when it is imported). Make `analytics.heavy` load **only when first used** with a module-level `__getattr__`
in `__init__.py` (PEP 562), keep `__all__ = ["quick", "heavy"]` and make `dir(analytics)` list `heavy` even before it is
loaded (module-level `__dir__`).

Acceptance checks:

```python
import sys
import analytics
assert "analytics.heavy" not in sys.modules and "heavy" in dir(analytics)
assert analytics.quick() == "quick"
assert analytics.heavy.run() == "heavy result"
assert "analytics.heavy" in sys.modules
try:
    analytics.missing; raise AssertionError
except AttributeError:
    pass
```

### PKG-E05 · Packaging a module folder (pyproject and entry point)

Turn a module folder into an installable package. Create `src/amerimed_tools/__init__.py` and `cli.py` (with
`main()` printing the number of patients), and a `pyproject.toml` using the setuptools build backend that declares the
package, a dependency-free install and a console script `amerimed-count = "amerimed_tools.cli:main"`. Then **verify**
the pyproject with `tomllib`: name, version, `requires-python >= 3.10` and the script entry. (Installing it is left to
the student: `pip install -e .`.)

Acceptance checks:

```python
import tomllib
from pathlib import Path
cfg = tomllib.loads(Path("pyproject.toml").read_text())
assert cfg["project"]["name"] == "amerimed-tools" and cfg["project"]["requires-python"] == ">=3.10"
assert cfg["project"]["scripts"]["amerimed-count"] == "amerimed_tools.cli:main"
assert cfg["build-system"]["build-backend"] == "setuptools.build_meta"
```
