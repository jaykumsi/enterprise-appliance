import sys; sys.path.insert(0, __file__.rsplit("solutions", 1)[0])  # noqa: E702
from bank import Topic, B, I, A

T = Topic("MOD", "15 · Python Modules", "python-modules/modules",
          "Subtopics: using your own module, importing module content (from ... import), aliasing modules, the math module "
          "and other standard-library modules, packages.\n\n"
          "Many answers create small files with `pathlib.Path.write_text` so they can run anywhere; in your own work, "
          "create the files in your editor instead. In the instructor answers, `_setup()` only adds the current folder to "
          "`sys.path` and clears import caches so freshly written files can be imported.")


def _setup():
    """Make the current folder importable (used by the answers below)."""
    import importlib
    import os
    if os.getcwd() not in sys.path:
        sys.path.insert(0, os.getcwd())
    importlib.invalidate_caches()


# ---------------- Beginner ----------------
@T.q(B, "Using my module", """
Create a module `vitals_utils.py` with a function `f_to_c(f)` and a constant `NORMAL_TEMP_F = 98.6`. In your main script
`import vitals_utils` and print `vitals_utils.f_to_c(vitals_utils.NORMAL_TEMP_F)`.""")
def _():
    from pathlib import Path
    Path("vitals_utils.py").write_text(
        "NORMAL_TEMP_F = 98.6\n\n"
        "def f_to_c(f):\n"
        "    return round((f - 32) * 5 / 9, 1)\n")
    _setup()
    import vitals_utils
    print(vitals_utils.f_to_c(vitals_utils.NORMAL_TEMP_F))

@T.q(B, "Import module content", """
Use `from vitals_utils import f_to_c, NORMAL_TEMP_F` (create the module as in the previous question) and call the function
without the module prefix.""")
def _():
    from pathlib import Path
    Path("vitals_utils.py").write_text("NORMAL_TEMP_F = 98.6\ndef f_to_c(f):\n    return round((f - 32) * 5 / 9, 1)\n")
    _setup()
    from vitals_utils import NORMAL_TEMP_F, f_to_c
    print(f_to_c(101.3), NORMAL_TEMP_F)

@T.q(B, "Aliasing modules", """
Import `statistics` as `st` and `datetime` as `dt`. Print the mean systolic pressure from VITALS and today's date type.""")
def _():
    import datetime as dt
    import statistics as st
    from amerimed import VITALS
    print(st.mean(v["systolic"] for v in VITALS), type(dt.date.today()).__name__)

@T.q(B, "Aliasing modules", """
Import a function with an alias: `from math import sqrt as square_root` and compute the square root of 144.""")
def _():
    from math import sqrt as square_root
    print(square_root(144))

@T.q(B, "Math module", """
Use `math.ceil` to compute how many 30-tablet bottles are needed for 95 tablets, and `math.floor` for complete weeks in 45 days.""")
def _():
    import math
    print(math.ceil(95 / 30), math.floor(45 / 7))

@T.q(B, "Math module", """
Use `math.pi` to compute the area of a circular wound with diameter 3.2 cm, rounded to 2 decimals, and `math.pow(2, 10)`.""")
def _():
    import math
    print(round(math.pi * (3.2 / 2) ** 2, 2), math.pow(2, 10))

@T.q(B, "Standard library", """
Use the `random` module with `random.seed(42)` to pick a random patient name from PATIENTS and shuffle a copy of the ward list.""")
def _():
    import random
    from amerimed import PATIENTS
    random.seed(42)
    print(random.choice(PATIENTS)["name"])
    wards = ["ICU", "ER", "Ward", "Ortho"]
    random.shuffle(wards)
    print(wards)

@T.q(B, "Standard library", """
Use the `datetime` module to print today's date in `YYYY-MM-DD` and the date 30 days after `2024-01-05`.""")
def _():
    from datetime import date, timedelta
    print(type(date.today().isoformat()).__name__, date(2024, 1, 5) + timedelta(days=30))

@T.q(B, "Module attributes", """
Print the `__name__` of the `math` module and of your current script, and list 5 names from `dir(math)` that do not start
with `_`.""")
def _():
    import math
    print(math.__name__, __name__ if __name__ != "__main__" else "__main__")
    print([n for n in dir(math) if not n.startswith("_")][:5])

@T.q(B, "Using my module", """
Create `greetings.py` with `def welcome(name): return f"Welcome to AmeriMed, {name}!"`. Import it and greet the first three
patients.""")
def _():
    from pathlib import Path
    Path("greetings.py").write_text('def welcome(name):\n    return f"Welcome to AmeriMed, {name}!"\n')
    _setup()
    import greetings
    from amerimed import PATIENTS
    for p in PATIENTS[:3]:
        print(greetings.welcome(p["name"]))

@T.q(B, "Standard library", """
Use the `os` module to print the current working directory's last folder name type and `os.sep`; use `platform.system()`.""")
def _():
    import os
    import platform
    print(type(os.getcwd()).__name__, repr(os.sep) in ("'/'", "'\\\\'"), platform.system() in ("Windows", "Linux", "Darwin"))

@T.q(B, "Import module content", """
Import the practice data with `from amerimed import PATIENTS, CLAIMS` and print the number of rows in each.""")
def _():
    from amerimed import CLAIMS, PATIENTS
    print(len(PATIENTS), len(CLAIMS))

@T.q(B, "Math module", """
Use `math.isclose` to compare `0.1 + 0.2` with `0.3`, and `math.fsum` to add `[0.1] * 10` exactly.""")
def _():
    import math
    print(math.isclose(0.1 + 0.2, 0.3), sum([0.1] * 10), math.fsum([0.1] * 10))

@T.q(B, "Standard library", """
Use the `string` module: print `string.ascii_uppercase` and check that every character of `"ICU"` is in it.""")
def _():
    import string
    print(string.ascii_uppercase, all(c in string.ascii_uppercase for c in "ICU"))

@T.q(B, "Module search path", """
Print the first 3 entries of `sys.path` and explain in a comment where Python looks for modules.""")
def _():
    import sys
    print(len(sys.path) > 0, type(sys.path[0]).__name__)
    # the script's folder first, then PYTHONPATH, then the standard library and site-packages

# ---------------- Intermediate ----------------
@T.q(I, "__name__ guard", """
Create `billing.py` with a function `total(claims)` and test code under `if __name__ == "__main__":`. Show that importing
the module does NOT run the test code, while running it as a script does (use `runpy.run_path`).""")
def _():
    import runpy
    from pathlib import Path
    Path("billing.py").write_text(
        "def total(claims):\n    return sum(c['billed'] for c in claims)\n\n"
        "if __name__ == '__main__':\n    print('self-test:', total([{'billed': 10}, {'billed': 5}]))\n")
    _setup()
    import billing
    print("imported, total =", billing.total([{"billed": 1}]))
    runpy.run_path("billing.py", run_name="__main__")

@T.q(I, "Packages", """
Create a package `amerimed_pkg/` with `__init__.py`, `patients.py` (function `find(pid)`) and `claims.py` (function
`denied()`). Import with `from amerimed_pkg import patients, claims` and call both.""")
def _():
    from pathlib import Path
    pkg = Path("amerimed_pkg")
    pkg.mkdir()
    (pkg / "__init__.py").write_text("")
    (pkg / "patients.py").write_text(
        "from amerimed import PATIENTS\n\ndef find(pid):\n"
        "    return next((p for p in PATIENTS if p['patient_id'] == pid), None)\n")
    (pkg / "claims.py").write_text(
        "from amerimed import CLAIMS\n\ndef denied():\n    return [c['claim_id'] for c in CLAIMS if c['status'] == 'Denied']\n")
    _setup()
    from amerimed_pkg import claims, patients
    print(patients.find(103)["name"], claims.denied())

@T.q(I, "Packages", """
Use `__init__.py` to expose a clean public API: in `clinic/__init__.py` import `admit` from `clinic/adt.py` and define
`__all__ = ["admit"]`. Then `from clinic import *` and call `admit`.""")
def _():
    from pathlib import Path
    pkg = Path("clinic")
    pkg.mkdir()
    (pkg / "adt.py").write_text("def admit(pid):\n    return f'patient {pid} admitted'\n\ndef _internal():\n    pass\n")
    (pkg / "__init__.py").write_text("from .adt import admit\n\n__all__ = ['admit']\n")
    _setup()
    ns = {}
    exec("from clinic import *", ns)
    print([k for k in ns if not k.startswith("__")], ns["admit"](101))

@T.q(I, "Module caching", """
Show that a module is executed only once: create `counter_mod.py` that prints `loading` at import time. Import it twice and
check `sys.modules`. Then use `importlib.reload` to run it again.""")
def _():
    import sys
    import importlib
    from pathlib import Path
    Path("counter_mod.py").write_text("print('loading counter_mod')\nVALUE = 1\n")
    _setup()
    import counter_mod
    import counter_mod  # noqa: F811 - second import uses the cache
    print("counter_mod" in sys.modules)
    importlib.reload(counter_mod)

@T.q(I, "Dynamic import", """
Import a module by name from a string with `importlib.import_module`. Given `["statistics", "json", "nonexistent_mod"]`,
import each and print its `__name__` or the error.""")
def _():
    import importlib
    for name in ["statistics", "json", "nonexistent_mod"]:
        try:
            mod = importlib.import_module(name)
            print("ok", mod.__name__)
        except ModuleNotFoundError as e:
            print("error:", e)

@T.q(I, "Relative imports", """
In a package `ehr/` with `ehr/core/models.py` and `ehr/core/services.py`, make `services.py` use a relative import
`from .models import Patient`. Import `ehr.core.services` and create a patient through a service function.""")
def _():
    from pathlib import Path
    core = Path("ehr/core")
    core.mkdir(parents=True)
    Path("ehr/__init__.py").write_text("")
    (core / "__init__.py").write_text("")
    (core / "models.py").write_text(
        "class Patient:\n    def __init__(self, pid, name):\n        self.pid, self.name = pid, name\n"
        "    def __repr__(self):\n        return f'Patient({self.pid}, {self.name!r})'\n")
    (core / "services.py").write_text("from .models import Patient\n\ndef register(pid, name):\n    return Patient(pid, name)\n")
    _setup()
    from ehr.core import services
    print(services.register(109, "Liam Patel"))

@T.q(I, "Math module", """
Compute the geometric mean of growth factors `[1.05, 0.98, 1.10]` with `math.prod` and `** (1/n)`, the GCD of 84 and 36,
and `math.dist` between two points (ER at (0, 0), ICU at (30, 40)).""")
def _():
    import math
    f = [1.05, 0.98, 1.10]
    print(round(math.prod(f) ** (1 / len(f)), 4), math.gcd(84, 36), math.dist((0, 0), (30, 40)))

@T.q(I, "Standard library", """
Use `collections.Counter` to count encounter types, `itertools.groupby` to group sorted claims by payer, and
`functools.reduce` to multiply `[2, 3, 4]`. (Three modules, three imports.)""")
def _():
    from collections import Counter
    from functools import reduce
    from itertools import groupby
    from amerimed import CLAIMS, ENCOUNTERS
    print(Counter(e["type"] for e in ENCOUNTERS))
    print({k: len(list(g)) for k, g in groupby(sorted(CLAIMS, key=lambda c: c["payer"]), key=lambda c: c["payer"])})
    print(reduce(lambda a, b: a * b, [2, 3, 4]))

@T.q(I, "Module attributes", """
Create `config_mod.py` with a docstring, a `VERSION = "1.2.0"` and a private `_SECRET`. Import it and print `__doc__`,
`__file__` (file name only), `VERSION`, and show that `from config_mod import *` does not import `_SECRET`.""")
def _():
    from pathlib import Path
    Path("config_mod.py").write_text('"""AmeriMed configuration."""\nVERSION = "1.2.0"\n_SECRET = "s3cr3t"\n')
    _setup()
    import config_mod
    print(config_mod.__doc__, Path(config_mod.__file__).name, config_mod.VERSION)
    ns = {}
    exec("from config_mod import *", ns)
    print("_SECRET" in ns, "VERSION" in ns)

@T.q(I, "Circular imports", """
Create two modules that import each other at the top (`a_mod` imports `b_mod` and vice versa, each using a function of the
other at import time) and show the error. Fix it by importing inside the function.""")
def _():
    import sys
    from pathlib import Path
    Path("a_mod.py").write_text("import b_mod\nNAME = 'A'\ndef hello():\n    return 'A sees ' + b_mod.NAME\nX = b_mod.hello()\n")
    Path("b_mod.py").write_text("import a_mod\nNAME = 'B'\ndef hello():\n    return 'B sees ' + a_mod.NAME\n")
    _setup()
    try:
        import a_mod  # noqa: F401
    except AttributeError as e:
        print("circular import problem:", e)
    for m in ("a_mod", "b_mod"):
        sys.modules.pop(m, None)
    Path("a_fix.py").write_text("NAME = 'A'\ndef hello():\n    import b_fix\n    return 'A sees ' + b_fix.NAME\n")
    Path("b_fix.py").write_text("NAME = 'B'\ndef hello():\n    import a_fix\n    return 'B sees ' + a_fix.NAME\n")
    import importlib
    importlib.invalidate_caches()
    import a_fix
    import b_fix
    print(a_fix.hello(), "|", b_fix.hello())

@T.q(I, "Standard library", """
Use `json`, `csv` and `io` together: write CLAIMS to an in-memory CSV string with `csv.DictWriter` and convert the first row
back to JSON.""")
def _():
    import csv
    import io
    import json
    from amerimed import CLAIMS
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=list(CLAIMS[0]))
    w.writeheader()
    w.writerows(CLAIMS)
    buf.seek(0)
    first = next(csv.DictReader(buf))
    print(json.dumps(first))

@T.q(I, "Module search path", """
Put a module in a sub-folder `libs/` that is not on the path, show that importing fails, then add the folder to `sys.path`
and import it.""")
def _():
    import sys
    import importlib
    from pathlib import Path
    Path("libs").mkdir()
    Path("libs/icd_lookup.py").write_text("CODES = {'I10': 'Hypertension'}\n")
    _setup()
    try:
        import icd_lookup  # noqa: F401
    except ModuleNotFoundError as e:
        print("before:", e)
    sys.path.insert(0, str(Path("libs").resolve()))
    importlib.invalidate_caches()
    import icd_lookup
    print("after:", icd_lookup.CODES)
    sys.path.pop(0)

@T.q(I, "Packages", """
Inspect a standard package: list the submodules of the `json` package with `pkgutil.iter_modules(json.__path__)` and print
whether `json` is a package (`hasattr(json, "__path__")`) and `math` is not.""")
def _():
    import json
    import math
    import pkgutil
    print(sorted(m.name for m in pkgutil.iter_modules(json.__path__)))
    print(hasattr(json, "__path__"), hasattr(math, "__path__"))

@T.q(I, "Import module content", """
Explain why `from module import *` is discouraged: create `meds_a.py` and `meds_b.py` that both define `dose()` and show the
second star-import silently replaces the first.""")
def _():
    from pathlib import Path
    Path("meds_a.py").write_text("def dose():\n    return 'meds_a: 500 mg'\n")
    Path("meds_b.py").write_text("def dose():\n    return 'meds_b: 5 mg'\n")
    _setup()
    ns = {}
    exec("from meds_a import *\nfrom meds_b import *", ns)
    print(ns["dose"]())  # name clash hidden by star imports

@T.q(I, "Packages", """
Package initialisation code runs once: create `pharmacy_pkg/__init__.py` that sets `__version__ = "2.1.0"` and builds a
formulary dict from PRESCRIPTIONS at import time (print `initialising` when it runs). Import the package and one of its
submodules twice and show the init code ran once.""")
def _():
    from pathlib import Path
    Path("pharmacy_pkg").mkdir()
    Path("pharmacy_pkg/__init__.py").write_text(
        "from amerimed import PRESCRIPTIONS\nprint('initialising pharmacy_pkg')\n__version__ = '2.1.0'\n"
        "FORMULARY = sorted({r['drug'] for r in PRESCRIPTIONS})\n")
    Path("pharmacy_pkg/stock.py").write_text("from . import FORMULARY\n\ndef in_stock(drug):\n    return drug in FORMULARY\n")
    _setup()
    import pharmacy_pkg
    from pharmacy_pkg import stock
    from pharmacy_pkg import stock as stock_again  # noqa: F401 - cached, no re-initialisation
    print(pharmacy_pkg.__version__, stock.in_stock("Warfarin"), stock.in_stock("Aspirin"))

# ---------------- Advanced ----------------
@T.q(A, "Plugin loading", """
Build a plugin system: put report modules in a `reports/` folder; each has `NAME` and `run(data)`. Discover them with
`pkgutil.iter_modules` + `importlib.import_module` and run each on CLAIMS.""")
def _():
    import importlib
    import pkgutil
    from pathlib import Path
    from amerimed import CLAIMS
    Path("reports").mkdir()
    Path("reports/__init__.py").write_text("")
    Path("reports/denied.py").write_text(
        "NAME = 'Denied claims'\ndef run(data):\n    return [c['claim_id'] for c in data if c['status'] == 'Denied']\n")
    Path("reports/totals.py").write_text(
        "NAME = 'Totals'\ndef run(data):\n    return round(sum(c['paid'] for c in data), 2)\n")
    _setup()
    import reports
    for info in pkgutil.iter_modules(reports.__path__):
        mod = importlib.import_module(f"reports.{info.name}")
        print(mod.NAME, "->", mod.run(CLAIMS))

@T.q(A, "Dynamic import", """
Load a module from an arbitrary file path (not on sys.path) with `importlib.util.spec_from_file_location` and
`module_from_spec`. Use it to load `site_rules/austin_rules.py` that defines `MAX_ER_WAIT = 30`.""")
def _():
    import sys
    import importlib.util
    from pathlib import Path
    Path("site_rules").mkdir()
    Path("site_rules/austin_rules.py").write_text("MAX_ER_WAIT = 30\n")
    spec = importlib.util.spec_from_file_location("austin_rules", "site_rules/austin_rules.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    print(mod.MAX_ER_WAIT, "austin_rules" in sys.modules)

@T.q(A, "Lazy import", """
Implement lazy loading with a module-level `__getattr__` (PEP 562): `heavy_pkg/__init__.py` loads the submodule `analytics`
only when `heavy_pkg.analytics` is first accessed. Prove it with a print inside the submodule.""")
def _():
    from pathlib import Path
    Path("heavy_pkg").mkdir()
    Path("heavy_pkg/analytics.py").write_text("print('  analytics loaded')\ndef score():\n    return 42\n")
    Path("heavy_pkg/__init__.py").write_text(
        "import importlib\n\n"
        "def __getattr__(name):\n"
        "    if name == 'analytics':\n"
        "        return importlib.import_module('.analytics', __name__)\n"
        "    raise AttributeError(name)\n")
    _setup()
    import heavy_pkg
    print("package imported")
    print(heavy_pkg.analytics.score())

@T.q(A, "Module as singleton", """
Modules are singletons. Create `audit_log.py` holding a module-level list and `record(event)`. Import it from two other
modules (`ward.py`, `pharmacy.py`) that both record events; show the shared list contains both.""")
def _():
    from pathlib import Path
    Path("audit_log.py").write_text("EVENTS = []\ndef record(event):\n    EVENTS.append(event)\n")
    Path("ward.py").write_text("import audit_log\ndef admit(pid):\n    audit_log.record(f'admit {pid}')\n")
    Path("pharmacy.py").write_text("import audit_log\ndef dispense(drug):\n    audit_log.record(f'dispense {drug}')\n")
    _setup()
    import audit_log
    import pharmacy
    import ward
    ward.admit(101)
    pharmacy.dispense("Warfarin")
    print(audit_log.EVENTS)

@T.q(A, "Namespace packages", """
Create a namespace package (no `__init__.py`) split across two folders `vendor_a/amerimed_ext/labs.py` and
`vendor_b/amerimed_ext/imaging.py`. Add both folders to `sys.path` and import both submodules from `amerimed_ext`.""")
def _():
    import sys
    import importlib
    from pathlib import Path
    Path("vendor_a/amerimed_ext").mkdir(parents=True)
    Path("vendor_b/amerimed_ext").mkdir(parents=True)
    Path("vendor_a/amerimed_ext/labs.py").write_text("SOURCE = 'vendor A labs'\n")
    Path("vendor_b/amerimed_ext/imaging.py").write_text("SOURCE = 'vendor B imaging'\n")
    for folder in ("vendor_a", "vendor_b"):
        sys.path.insert(0, str(Path(folder).resolve()))
    importlib.invalidate_caches()
    from amerimed_ext import imaging, labs
    import amerimed_ext
    print(labs.SOURCE, "|", imaging.SOURCE, "|", len(list(amerimed_ext.__path__)), "paths")
    del sys.path[:2]

@T.q(A, "Running packages", """
Make a package runnable with `python -m`: create `triage_cli/__main__.py` that prints the ESI level for a pain score given in
`sys.argv`. Run it with `runpy.run_module("triage_cli", run_name="__main__")` after setting `sys.argv`.""")
def _():
    import sys
    import runpy
    from pathlib import Path
    Path("triage_cli").mkdir()
    Path("triage_cli/__init__.py").write_text("")
    Path("triage_cli/__main__.py").write_text(
        "import sys\npain = int(sys.argv[1])\nprint('ESI', 2 if pain >= 8 else 3 if pain >= 5 else 4)\n")
    _setup()
    saved = sys.argv
    try:
        for pain in ("9", "3"):
            sys.argv = ["triage_cli", pain]
            runpy.run_module("triage_cli", run_name="__main__")
    finally:
        sys.argv = saved

@T.q(A, "Import hooks", """
Write a tiny import hook (a `MetaPathFinder` + `Loader`) that makes `import icd_virtual` produce a module built from the
`ICD10_CODES` dict at runtime, with one attribute per code (dots replaced by `_`). Remove the hook afterwards.""")
def _():
    import sys
    import importlib.abc
    import importlib.util
    from amerimed import ICD10_CODES

    class ICDLoader(importlib.abc.Loader):
        def create_module(self, spec):
            return None

        def exec_module(self, module):
            for code, desc in ICD10_CODES.items():
                setattr(module, code.replace(".", "_"), desc)

    class ICDFinder(importlib.abc.MetaPathFinder):
        def find_spec(self, name, path, target=None):
            if name == "icd_virtual":
                return importlib.util.spec_from_loader(name, ICDLoader())
            return None

    finder = ICDFinder()
    sys.meta_path.insert(0, finder)
    try:
        import icd_virtual
        print(icd_virtual.I10, "|", icd_virtual.E11_9)
    finally:
        sys.meta_path.remove(finder)
        sys.modules.pop("icd_virtual", None)

@T.q(A, "Module design", """
Refactor a "god script" into modules: given one file with data loading, calculations and printing mixed together, split it
into `data.py`, `calc.py`, `report.py` and `main.py` (each with one responsibility). Create the files and run `main.py`.""")
def _():
    import runpy
    from pathlib import Path
    Path("data.py").write_text("from amerimed import CLAIMS\n\ndef load_claims():\n    return list(CLAIMS)\n")
    Path("calc.py").write_text(
        "def by_payer(claims):\n    out = {}\n    for c in claims:\n"
        "        out[c['payer']] = out.get(c['payer'], 0) + c['paid']\n    return out\n")
    Path("report.py").write_text(
        "def show(totals):\n    for payer, paid in sorted(totals.items()):\n        print(f'{payer:<10}{paid:>10,.2f}')\n")
    Path("main.py").write_text(
        "from calc import by_payer\nfrom data import load_claims\nfrom report import show\n\n"
        "if __name__ == '__main__':\n    show(by_payer(load_claims()))\n")
    _setup()
    runpy.run_path("main.py", run_name="__main__")

@T.q(A, "Versioning", """
Write `require(module_name, min_version)` that imports a module, reads its `__version__` (or `importlib.metadata.version`),
compares versions numerically (not as strings: "1.10" > "1.9") and raises `ImportError` if too old. Test with `json` and
`pip`/`pytest` if installed.""")
def _():
    import importlib
    import importlib.metadata as md

    def parse(v):
        return tuple(int(p) for p in v.split(".")[:3] if p.isdigit())

    def require(name, min_version):
        mod = importlib.import_module(name)
        version = getattr(mod, "__version__", None)
        if version is None:
            try:
                version = md.version(name)
            except md.PackageNotFoundError:
                return f"{name}: no version info (stdlib)"
        if parse(version) < parse(min_version):
            raise ImportError(f"{name} {version} < {min_version}")
        return f"{name} {version} ok"

    print(parse("1.10") > parse("1.9"), "1.10" > "1.9")
    print(require("json", "2.0"))
    try:
        print(require("pytest", "99.0"))
    except ImportError as e:
        print("ImportError:", e)

@T.q(A, "Testing modules", """
Use `unittest.mock.patch.dict(sys.modules, ...)` to fake an unavailable module (`pyodbc`) so code that imports it can be
tested without the real driver. Show the fake connect function being called.""")
def _():
    import sys
    import types
    from unittest import mock
    fake = types.ModuleType("pyodbc")
    fake.connect = lambda dsn: f"fake connection to {dsn}"
    with mock.patch.dict(sys.modules, {"pyodbc": fake}):
        import pyodbc
        print(pyodbc.connect("DSN=amerimed"))
    print("restored:", sys.modules.get("pyodbc") is not fake)

@T.q(A, "Module introspection", """
Use `inspect` on your own module: create `toolkit.py` with two functions and a class, import it, and list all public
functions with their signatures and first docstring line using `inspect.getmembers`.""")
def _():
    import inspect
    from pathlib import Path
    Path("toolkit.py").write_text(
        "def copay(charge, rate=0.2):\n    '''Patient share of a charge.'''\n    return charge * rate\n\n"
        "def los(admit, discharge):\n    '''Length of stay in days.'''\n    return (discharge - admit).days\n\n"
        "class Ward:\n    '''A hospital ward.'''\n")
    _setup()
    import toolkit
    for name, fn in inspect.getmembers(toolkit, inspect.isfunction):
        print(name + str(inspect.signature(fn)), "-", inspect.getdoc(fn).splitlines()[0])
    print([n for n, _ in inspect.getmembers(toolkit, inspect.isclass)])

@T.q(A, "Configuration modules", """
Pick a settings module at runtime by environment variable: create `settings_dev.py` and `settings_prod.py`; load
`settings_<AMERIMED_ENV>` (default dev) with importlib and print the DB host. Try both values.""")
def _():
    import importlib
    import os
    from pathlib import Path
    Path("settings_dev.py").write_text("DB_HOST = 'localhost'\nDEBUG = True\n")
    Path("settings_prod.py").write_text("DB_HOST = 'db.amerimed.internal'\nDEBUG = False\n")
    _setup()
    for env in (None, "prod"):
        if env:
            os.environ["AMERIMED_ENV"] = env
        settings = importlib.import_module(f"settings_{os.environ.get('AMERIMED_ENV', 'dev')}")
        print(settings.__name__, settings.DB_HOST, settings.DEBUG)
    os.environ.pop("AMERIMED_ENV", None)

@T.q(A, "Packages", """
Create a package with subpackages `amr/` -> `amr/clinical/vitals.py` and `amr/billing/claims.py`, where `claims.py` uses an
absolute import of `amr.clinical.vitals` and `vitals.py` uses `from ..billing import claims` lazily inside a function.
Call functions across both.""")
def _():
    from pathlib import Path
    for d in ("amr", "amr/clinical", "amr/billing"):
        Path(d).mkdir(parents=True, exist_ok=True)
        Path(d, "__init__.py").write_text("")
    Path("amr/clinical/vitals.py").write_text(
        "def is_high(sys_bp):\n    return sys_bp >= 140\n\n"
        "def high_bp_with_claims():\n    from ..billing import claims\n    return claims.flag(152)\n")
    Path("amr/billing/claims.py").write_text(
        "from amr.clinical import vitals\n\ndef flag(sys_bp):\n    return 'review' if vitals.is_high(sys_bp) else 'ok'\n")
    _setup()
    from amr.billing import claims
    from amr.clinical import vitals
    print(claims.flag(128), vitals.high_bp_with_claims())

@T.q(A, "Standard library", """
Use `importlib.resources` to read a data file shipped inside a package (`formulary/data/drugs.txt`) without hard-coding
paths. Print the drug list.""")
def _():
    from importlib import resources
    from pathlib import Path
    Path("formulary/data").mkdir(parents=True)
    Path("formulary/__init__.py").write_text("")
    Path("formulary/data/__init__.py").write_text("")
    Path("formulary/data/drugs.txt").write_text("Metformin\nLisinopril\nWarfarin\n")
    _setup()
    text = resources.files("formulary.data").joinpath("drugs.txt").read_text()
    print(text.split())

@T.q(A, "Module design", """
Hide implementation details: in `scheduling.py` expose only `book()` via `__all__`, keep helpers `_slot_free()` private, and
add a module-level `__dir__` that returns only the public names. Show `dir(scheduling)` and `from scheduling import *`.""")
def _():
    from pathlib import Path
    Path("scheduling.py").write_text(
        "__all__ = ['book']\n_BOOKED = set()\n\n"
        "def _slot_free(slot):\n    return slot not in _BOOKED\n\n"
        "def book(slot):\n    if _slot_free(slot):\n        _BOOKED.add(slot)\n        return True\n    return False\n\n"
        "def __dir__():\n    return __all__\n")
    _setup()
    import scheduling
    print(dir(scheduling), scheduling.book("09:00"), scheduling.book("09:00"))
    ns = {}
    exec("from scheduling import *", ns)
    print([k for k in ns if not k.startswith("__")])
