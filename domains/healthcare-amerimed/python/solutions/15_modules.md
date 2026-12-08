# 15 · Python Modules — instructor solutions

[Instructor index](README.md) · [Student questions](../questions/15_modules.md) · Source: [15_modules.py](15_modules.py)

Reference answers only: any answer that produces the same result is acceptable. Output shown is from an actual run against `amerimed.py`.

## Helpers used in these answers

Some answers call these small helpers (sample files, setup). Define them first when running an answer on its own.

```python
def _setup():
    """Make the current folder importable (used by the answers below)."""
    import importlib
    import os
    if os.getcwd() not in sys.path:
        sys.path.insert(0, os.getcwd())
    importlib.invalidate_caches()
```

## Beginner

### MOD-B01 · Using my module

Create a module `vitals_utils.py` with a function `f_to_c(f)` and a constant `NORMAL_TEMP_F = 98.6`. In your main script
`import vitals_utils` and print `vitals_utils.f_to_c(vitals_utils.NORMAL_TEMP_F)`.

```python
from pathlib import Path
Path("vitals_utils.py").write_text(
    "NORMAL_TEMP_F = 98.6\n\n"
    "def f_to_c(f):\n"
    "    return round((f - 32) * 5 / 9, 1)\n")
_setup()
import vitals_utils
print(vitals_utils.f_to_c(vitals_utils.NORMAL_TEMP_F))
```

Output:

```text
37.0
```

### MOD-B02 · Import module content

Use `from vitals_utils import f_to_c, NORMAL_TEMP_F` (create the module as in the previous question) and call the function
without the module prefix.

```python
from pathlib import Path
Path("vitals_utils.py").write_text("NORMAL_TEMP_F = 98.6\ndef f_to_c(f):\n    return round((f - 32) * 5 / 9, 1)\n")
_setup()
from vitals_utils import NORMAL_TEMP_F, f_to_c
print(f_to_c(101.3), NORMAL_TEMP_F)
```

Output:

```text
38.5 98.6
```

### MOD-B03 · Aliasing modules

Import `statistics` as `st` and `datetime` as `dt`. Print the mean systolic pressure from VITALS and today's date type.

```python
import datetime as dt
import statistics as st
from amerimed import VITALS
print(st.mean(v["systolic"] for v in VITALS), type(dt.date.today()).__name__)
```

Output:

```text
133.875 date
```

### MOD-B04 · Aliasing modules

Import a function with an alias: `from math import sqrt as square_root` and compute the square root of 144.

```python
from math import sqrt as square_root
print(square_root(144))
```

Output:

```text
12.0
```

### MOD-B05 · Math module

Use `math.ceil` to compute how many 30-tablet bottles are needed for 95 tablets, and `math.floor` for complete weeks in 45 days.

```python
import math
print(math.ceil(95 / 30), math.floor(45 / 7))
```

Output:

```text
4 6
```

### MOD-B06 · Math module

Use `math.pi` to compute the area of a circular wound with diameter 3.2 cm, rounded to 2 decimals, and `math.pow(2, 10)`.

```python
import math
print(round(math.pi * (3.2 / 2) ** 2, 2), math.pow(2, 10))
```

Output:

```text
8.04 1024.0
```

### MOD-B07 · Standard library

Use the `random` module with `random.seed(42)` to pick a random patient name from PATIENTS and shuffle a copy of the ward list.

```python
import random
from amerimed import PATIENTS
random.seed(42)
print(random.choice(PATIENTS)["name"])
wards = ["ICU", "ER", "Ward", "Ortho"]
random.shuffle(wards)
print(wards)
```

Output:

```text
James Carter
['Ortho', 'ER', 'Ward', 'ICU']
```

### MOD-B08 · Standard library

Use the `datetime` module to print today's date in `YYYY-MM-DD` and the date 30 days after `2024-01-05`.

```python
from datetime import date, timedelta
print(type(date.today().isoformat()).__name__, date(2024, 1, 5) + timedelta(days=30))
```

Output:

```text
str 2024-02-04
```

### MOD-B09 · Module attributes

Print the `__name__` of the `math` module and of your current script, and list 5 names from `dir(math)` that do not start
with `_`.

```python
import math
print(math.__name__, __name__ if __name__ != "__main__" else "__main__")
print([n for n in dir(math) if not n.startswith("_")][:5])
```

Output:

```text
math 15_modules
['acos', 'acosh', 'asin', 'asinh', 'atan']
```

### MOD-B10 · Using my module

Create `greetings.py` with `def welcome(name): return f"Welcome to AmeriMed, {name}!"`. Import it and greet the first three
patients.

```python
from pathlib import Path
Path("greetings.py").write_text('def welcome(name):\n    return f"Welcome to AmeriMed, {name}!"\n')
_setup()
import greetings
from amerimed import PATIENTS
for p in PATIENTS[:3]:
    print(greetings.welcome(p["name"]))
```

Output:

```text
Welcome to AmeriMed, Maria Lopez!
Welcome to AmeriMed, James Carter!
Welcome to AmeriMed, Aisha Khan!
```

### MOD-B11 · Standard library

Use the `os` module to print the current working directory's last folder name type and `os.sep`; use `platform.system()`.

```python
import os
import platform
print(type(os.getcwd()).__name__, repr(os.sep) in ("'/'", "'\\\\'"), platform.system() in ("Windows", "Linux", "Darwin"))
```

Output:

```text
str True True
```

### MOD-B12 · Import module content

Import the practice data with `from amerimed import PATIENTS, CLAIMS` and print the number of rows in each.

```python
from amerimed import CLAIMS, PATIENTS
print(len(PATIENTS), len(CLAIMS))
```

Output:

```text
8 8
```

### MOD-B13 · Math module

Use `math.isclose` to compare `0.1 + 0.2` with `0.3`, and `math.fsum` to add `[0.1] * 10` exactly.

```python
import math
print(math.isclose(0.1 + 0.2, 0.3), sum([0.1] * 10), math.fsum([0.1] * 10))
```

Output:

```text
True 1.0 1.0
```

### MOD-B14 · Standard library

Use the `string` module: print `string.ascii_uppercase` and check that every character of `"ICU"` is in it.

```python
import string
print(string.ascii_uppercase, all(c in string.ascii_uppercase for c in "ICU"))
```

Output:

```text
ABCDEFGHIJKLMNOPQRSTUVWXYZ True
```

### MOD-B15 · Module search path

Print the first 3 entries of `sys.path` and explain in a comment where Python looks for modules.

```python
import sys
print(len(sys.path) > 0, type(sys.path[0]).__name__)
```

Output:

```text
True str
```

## Intermediate

### MOD-I01 · __name__ guard

Create `billing.py` with a function `total(claims)` and test code under `if __name__ == "__main__":`. Show that importing
the module does NOT run the test code, while running it as a script does (use `runpy.run_path`).

```python
import runpy
from pathlib import Path
Path("billing.py").write_text(
    "def total(claims):\n    return sum(c['billed'] for c in claims)\n\n"
    "if __name__ == '__main__':\n    print('self-test:', total([{'billed': 10}, {'billed': 5}]))\n")
_setup()
import billing
print("imported, total =", billing.total([{"billed": 1}]))
runpy.run_path("billing.py", run_name="__main__")
```

Output:

```text
imported, total = 1
self-test: 15
```

### MOD-I02 · Packages

Create a package `amerimed_pkg/` with `__init__.py`, `patients.py` (function `find(pid)`) and `claims.py` (function
`denied()`). Import with `from amerimed_pkg import patients, claims` and call both.

```python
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
```

Output:

```text
Aisha Khan ['C-5003', 'C-5008']
```

### MOD-I03 · Packages

Use `__init__.py` to expose a clean public API: in `clinic/__init__.py` import `admit` from `clinic/adt.py` and define
`__all__ = ["admit"]`. Then `from clinic import *` and call `admit`.

```python
from pathlib import Path
pkg = Path("clinic")
pkg.mkdir()
(pkg / "adt.py").write_text("def admit(pid):\n    return f'patient {pid} admitted'\n\ndef _internal():\n    pass\n")
(pkg / "__init__.py").write_text("from .adt import admit\n\n__all__ = ['admit']\n")
_setup()
ns = {}
exec("from clinic import *", ns)
print([k for k in ns if not k.startswith("__")], ns["admit"](101))
```

Output:

```text
['admit'] patient 101 admitted
```

### MOD-I04 · Module caching

Show that a module is executed only once: create `counter_mod.py` that prints `loading` at import time. Import it twice and
check `sys.modules`. Then use `importlib.reload` to run it again.

```python
import sys
import importlib
from pathlib import Path
Path("counter_mod.py").write_text("print('loading counter_mod')\nVALUE = 1\n")
_setup()
import counter_mod
import counter_mod  # noqa: F811 - second import uses the cache
print("counter_mod" in sys.modules)
importlib.reload(counter_mod)
```

Output:

```text
loading counter_mod
True
loading counter_mod
```

### MOD-I05 · Dynamic import

Import a module by name from a string with `importlib.import_module`. Given `["statistics", "json", "nonexistent_mod"]`,
import each and print its `__name__` or the error.

```python
import importlib
for name in ["statistics", "json", "nonexistent_mod"]:
    try:
        mod = importlib.import_module(name)
        print("ok", mod.__name__)
    except ModuleNotFoundError as e:
        print("error:", e)
```

Output:

```text
ok statistics
ok json
error: No module named 'nonexistent_mod'
```

### MOD-I06 · Relative imports

In a package `ehr/` with `ehr/core/models.py` and `ehr/core/services.py`, make `services.py` use a relative import
`from .models import Patient`. Import `ehr.core.services` and create a patient through a service function.

```python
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
```

Output:

```text
Patient(109, 'Liam Patel')
```

### MOD-I07 · Math module

Compute the geometric mean of growth factors `[1.05, 0.98, 1.10]` with `math.prod` and `** (1/n)`, the GCD of 84 and 36,
and `math.dist` between two points (ER at (0, 0), ICU at (30, 40)).

```python
import math
f = [1.05, 0.98, 1.10]
print(round(math.prod(f) ** (1 / len(f)), 4), math.gcd(84, 36), math.dist((0, 0), (30, 40)))
```

Output:

```text
1.0422 12 50.0
```

### MOD-I08 · Standard library

Use `collections.Counter` to count encounter types, `itertools.groupby` to group sorted claims by payer, and
`functools.reduce` to multiply `[2, 3, 4]`. (Three modules, three imports.)

```python
from collections import Counter
from functools import reduce
from itertools import groupby
from amerimed import CLAIMS, ENCOUNTERS
print(Counter(e["type"] for e in ENCOUNTERS))
print({k: len(list(g)) for k, g in groupby(sorted(CLAIMS, key=lambda c: c["payer"]), key=lambda c: c["payer"])})
print(reduce(lambda a, b: a * b, [2, 3, 4]))
```

Output:

```text
Counter({'Outpatient': 5, 'Emergency': 3, 'Inpatient': 2})
{'Aetna': 3, 'Cigna': 1, 'Medicaid': 1, 'Medicare': 3}
24
```

### MOD-I09 · Module attributes

Create `config_mod.py` with a docstring, a `VERSION = "1.2.0"` and a private `_SECRET`. Import it and print `__doc__`,
`__file__` (file name only), `VERSION`, and show that `from config_mod import *` does not import `_SECRET`.

```python
from pathlib import Path
Path("config_mod.py").write_text('"""AmeriMed configuration."""\nVERSION = "1.2.0"\n_SECRET = "s3cr3t"\n')
_setup()
import config_mod
print(config_mod.__doc__, Path(config_mod.__file__).name, config_mod.VERSION)
ns = {}
exec("from config_mod import *", ns)
print("_SECRET" in ns, "VERSION" in ns)
```

Output:

```text
AmeriMed configuration. config_mod.py 1.2.0
False True
```

### MOD-I10 · Circular imports

Create two modules that import each other at the top (`a_mod` imports `b_mod` and vice versa, each using a function of the
other at import time) and show the error. Fix it by importing inside the function.

```python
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
```

Output:

```text
A sees B | B sees A
```

### MOD-I11 · Standard library

Use `json`, `csv` and `io` together: write CLAIMS to an in-memory CSV string with `csv.DictWriter` and convert the first row
back to JSON.

```python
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
```

Output:

```text
{"claim_id": "C-5001", "encounter_id": "1001", "payer": "Medicare", "billed": "180.0", "paid": "144.0", "status": "Paid"}
```

### MOD-I12 · Module search path

Put a module in a sub-folder `libs/` that is not on the path, show that importing fails, then add the folder to `sys.path`
and import it.

```python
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
```

Output:

```text
before: No module named 'icd_lookup'
after: {'I10': 'Hypertension'}
```

### MOD-I13 · Packages

Inspect a standard package: list the submodules of the `json` package with `pkgutil.iter_modules(json.__path__)` and print
whether `json` is a package (`hasattr(json, "__path__")`) and `math` is not.

```python
import json
import math
import pkgutil
print(sorted(m.name for m in pkgutil.iter_modules(json.__path__)))
print(hasattr(json, "__path__"), hasattr(math, "__path__"))
```

Output:

```text
['__main__', 'decoder', 'encoder', 'scanner', 'tool']
True False
```

### MOD-I14 · Import module content

Explain why `from module import *` is discouraged: create `meds_a.py` and `meds_b.py` that both define `dose()` and show the
second star-import silently replaces the first.

```python
from pathlib import Path
Path("meds_a.py").write_text("def dose():\n    return 'meds_a: 500 mg'\n")
Path("meds_b.py").write_text("def dose():\n    return 'meds_b: 5 mg'\n")
_setup()
ns = {}
exec("from meds_a import *\nfrom meds_b import *", ns)
print(ns["dose"]())  # name clash hidden by star imports
```

Output:

```text
meds_b: 5 mg
```

### MOD-I15 · Packages

Package initialisation code runs once: create `pharmacy_pkg/__init__.py` that sets `__version__ = "2.1.0"` and builds a
formulary dict from PRESCRIPTIONS at import time (print `initialising` when it runs). Import the package and one of its
submodules twice and show the init code ran once.

```python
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
```

Output:

```text
initialising pharmacy_pkg
2.1.0 True False
```

## Advanced

### MOD-A01 · Plugin loading

Build a plugin system: put report modules in a `reports/` folder; each has `NAME` and `run(data)`. Discover them with
`pkgutil.iter_modules` + `importlib.import_module` and run each on CLAIMS.

```python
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
```

Output:

```text
Denied claims -> ['C-5003', 'C-5008']
Totals -> 7060.0
```

### MOD-A02 · Dynamic import

Load a module from an arbitrary file path (not on sys.path) with `importlib.util.spec_from_file_location` and
`module_from_spec`. Use it to load `site_rules/austin_rules.py` that defines `MAX_ER_WAIT = 30`.

```python
import sys
import importlib.util
from pathlib import Path
Path("site_rules").mkdir()
Path("site_rules/austin_rules.py").write_text("MAX_ER_WAIT = 30\n")
spec = importlib.util.spec_from_file_location("austin_rules", "site_rules/austin_rules.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
print(mod.MAX_ER_WAIT, "austin_rules" in sys.modules)
```

Output:

```text
30 False
```

### MOD-A03 · Lazy import

Implement lazy loading with a module-level `__getattr__` (PEP 562): `heavy_pkg/__init__.py` loads the submodule `analytics`
only when `heavy_pkg.analytics` is first accessed. Prove it with a print inside the submodule.

```python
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
```

Output:

```text
package imported
  analytics loaded
42
```

### MOD-A04 · Module as singleton

Modules are singletons. Create `audit_log.py` holding a module-level list and `record(event)`. Import it from two other
modules (`ward.py`, `pharmacy.py`) that both record events; show the shared list contains both.

```python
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
```

Output:

```text
['admit 101', 'dispense Warfarin']
```

### MOD-A05 · Namespace packages

Create a namespace package (no `__init__.py`) split across two folders `vendor_a/amerimed_ext/labs.py` and
`vendor_b/amerimed_ext/imaging.py`. Add both folders to `sys.path` and import both submodules from `amerimed_ext`.

```python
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
```

Output:

```text
vendor A labs | vendor B imaging | 2 paths
```

### MOD-A06 · Running packages

Make a package runnable with `python -m`: create `triage_cli/__main__.py` that prints the ESI level for a pain score given in
`sys.argv`. Run it with `runpy.run_module("triage_cli", run_name="__main__")` after setting `sys.argv`.

```python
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
```

Output:

```text
ESI 2
ESI 4
```

### MOD-A07 · Import hooks

Write a tiny import hook (a `MetaPathFinder` + `Loader`) that makes `import icd_virtual` produce a module built from the
`ICD10_CODES` dict at runtime, with one attribute per code (dots replaced by `_`). Remove the hook afterwards.

```python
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
```

Output:

```text
Hypertension | Type 2 diabetes
```

### MOD-A08 · Module design

Refactor a "god script" into modules: given one file with data loading, calculations and printing mixed together, split it
into `data.py`, `calc.py`, `report.py` and `main.py` (each with one responsibility). Create the files and run `main.py`.

```python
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
```

Output:

```text
Aetna       4,980.00
Cigna           0.00
Medicaid        0.00
Medicare    2,080.00
```

### MOD-A09 · Versioning

Write `require(module_name, min_version)` that imports a module, reads its `__version__` (or `importlib.metadata.version`),
compares versions numerically (not as strings: "1.10" > "1.9") and raises `ImportError` if too old. Test with `json` and
`pip`/`pytest` if installed.

```python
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
```

Output:

```text
True False
json 2.0.9 ok
ImportError: pytest 9.2.0 < 99.0
```

### MOD-A10 · Testing modules

Use `unittest.mock.patch.dict(sys.modules, ...)` to fake an unavailable module (`pyodbc`) so code that imports it can be
tested without the real driver. Show the fake connect function being called.

```python
import sys
import types
from unittest import mock
fake = types.ModuleType("pyodbc")
fake.connect = lambda dsn: f"fake connection to {dsn}"
with mock.patch.dict(sys.modules, {"pyodbc": fake}):
    import pyodbc
    print(pyodbc.connect("DSN=amerimed"))
print("restored:", sys.modules.get("pyodbc") is not fake)
```

Output:

```text
fake connection to DSN=amerimed
restored: True
```

### MOD-A11 · Module introspection

Use `inspect` on your own module: create `toolkit.py` with two functions and a class, import it, and list all public
functions with their signatures and first docstring line using `inspect.getmembers`.

```python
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
```

Output:

```text
copay(charge, rate=0.2) - Patient share of a charge.
los(admit, discharge) - Length of stay in days.
['Ward']
```

### MOD-A12 · Configuration modules

Pick a settings module at runtime by environment variable: create `settings_dev.py` and `settings_prod.py`; load
`settings_<AMERIMED_ENV>` (default dev) with importlib and print the DB host. Try both values.

```python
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
```

Output:

```text
settings_dev localhost True
settings_prod db.amerimed.internal False
```

### MOD-A13 · Packages

Create a package with subpackages `amr/` -> `amr/clinical/vitals.py` and `amr/billing/claims.py`, where `claims.py` uses an
absolute import of `amr.clinical.vitals` and `vitals.py` uses `from ..billing import claims` lazily inside a function.
Call functions across both.

```python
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
```

Output:

```text
ok review
```

### MOD-A14 · Standard library

Use `importlib.resources` to read a data file shipped inside a package (`formulary/data/drugs.txt`) without hard-coding
paths. Print the drug list.

```python
from importlib import resources
from pathlib import Path
Path("formulary/data").mkdir(parents=True)
Path("formulary/__init__.py").write_text("")
Path("formulary/data/__init__.py").write_text("")
Path("formulary/data/drugs.txt").write_text("Metformin\nLisinopril\nWarfarin\n")
_setup()
text = resources.files("formulary.data").joinpath("drugs.txt").read_text()
print(text.split())
```

Output:

```text
['Metformin', 'Lisinopril', 'Warfarin']
```

### MOD-A15 · Module design

Hide implementation details: in `scheduling.py` expose only `book()` via `__all__`, keep helpers `_slot_free()` private, and
add a module-level `__dir__` that returns only the public names. Show `dir(scheduling)` and `from scheduling import *`.

```python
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
```

Output:

```text
['book'] True False
['book']
```

## Expert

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

```python
import importlib
import os
import sys
from pathlib import Path

sys.path.insert(0, os.getcwd())
Path("formulary.py").write_text('DRUGS = {"Metformin": 500}\n\ndef max_dose(drug):\n    return DRUGS[drug]\n')
importlib.invalidate_caches()
import formulary
from formulary import DRUGS as old_drugs
print("first import", formulary.max_dose("Metformin"))

Path("formulary.py").write_text('DRUGS = {"Metformin": 1000}\n\ndef max_dose(drug):\n    return DRUGS[drug]\n')
import formulary as again
print("second import", again.max_dose("Metformin"), f"(cached: {again is sys.modules['formulary']})")

# make sure reload sees the new file even if the timestamp did not change
for cached in Path("__pycache__").glob("formulary*") if Path("__pycache__").exists() else []:
    cached.unlink()
importlib.reload(formulary)
print("after reload", formulary.max_dose("Metformin"))
print("old from-import", old_drugs["Metformin"])
assert formulary.DRUGS["Metformin"] == 1000 and old_drugs["Metformin"] == 500
```

Output:

```text
first import 500
second import 500 (cached: True)
after reload 1000
old from-import 500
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

```python
import importlib
import os
import sys
from pathlib import Path

sys.path.insert(0, os.getcwd())

def write(folder, files):
    Path(folder).mkdir()
    for name, code in files.items():
        Path(folder, name).write_text(code)
    sys.path.insert(0, str(Path(folder).resolve()))
    importlib.invalidate_caches()

def forget(*names):
    for n in names:
        sys.modules.pop(n, None)

# broken: from-imports at the top of both modules
write("broken", {
    "patients.py": "from billing import balance\nPATIENT_NAMES = {101: 'Maria Lopez'}\n"
                   "def summary(pid):\n    return f'{PATIENT_NAMES[pid]} owes {balance(pid)}'\n",
    "billing.py": "from patients import PATIENT_NAMES\ndef balance(pid):\n    return 100.0\n"})
try:
    import patients  # noqa: F401
except ImportError as e:
    print("ImportError:", e)
    assert "partially initialized module" in str(e)
forget("patients", "billing")
sys.path.pop(0)

# fix 1: import the module, look the attribute up when the function runs
write("fix1", {
    "patients.py": "import billing\nPATIENT_NAMES = {101: 'Maria Lopez'}\n"
                   "def summary(pid):\n    return f'{PATIENT_NAMES[pid]} owes {billing.balance(pid)}'\n",
    "billing.py": "import patients\ndef balance(pid):\n    return 100.0 if pid in patients.PATIENT_NAMES else 0.0\n"})
import patients
print("fix 1:", patients.summary(101))
forget("patients", "billing")
sys.path.pop(0)

# fix 2: shared data in a third module, no cycle at all
write("fix2", {
    "registry.py": "PATIENT_NAMES = {101: 'Maria Lopez'}\n",
    "billing.py": "from registry import PATIENT_NAMES\ndef balance(pid):\n"
                  "    return 100.0 if pid in PATIENT_NAMES else 0.0\n",
    "patients.py": "from registry import PATIENT_NAMES\nfrom billing import balance\n"
                   "def summary(pid):\n    return f'{PATIENT_NAMES[pid]} owes {balance(pid)}'\n"})
import patients
print("fix 2:", patients.summary(101))
forget("patients", "billing", "registry")
```

Output:

```text
ImportError: cannot import name 'PATIENT_NAMES' from partially initialized module 'patients' (most likely due to a circular import) (<tmp>\broken\patients.py)
fix 1: Maria Lopez owes 100.0
fix 2: Maria Lopez owes 100.0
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

```python
import math
import statistics

def bmi_report(heights_cm, weights_kg):
    bmis, dropped = [], 0
    for h, w in zip(heights_cm, weights_kg):
        value = w / (h / 100) ** 2 if h else math.inf
        if not math.isfinite(value):
            dropped += 1
            continue
        bmis.append(round(value, 1))
    mean = statistics.mean(bmis)
    assert math.isclose(mean, math.fsum(bmis) / len(bmis))
    return {"bmis": bmis, "mean": round(mean, 2), "median": statistics.median(bmis),
            "pstdev": round(statistics.pstdev(bmis), 2),
            "p90": round(statistics.quantiles(bmis, n=10, method="inclusive")[-1], 2), "dropped": dropped}

heights = [165, 180, 170, 175, 0, 160]
weights = [68, 95, 59, 80, 70, 55]
r = bmi_report(heights, weights)
print(r)
assert r["bmis"] == [25.0, 29.3, 20.4, 26.1, 21.5]
assert r["mean"] == 24.46 and r["median"] == 25.0 and r["p90"] == 28.02
assert r["pstdev"] == 3.21 and r["dropped"] == 1
```

Output:

```text
{'bmis': [25.0, 29.3, 20.4, 26.1, 21.5], 'mean': 24.46, 'median': 25.0, 'pstdev': 3.21, 'p90': 28.02, 'dropped': 1}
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

```python
import importlib
import json
import os
import pkgutil
import sys
from pathlib import Path
from amerimed import PATIENTS

sys.path.insert(0, os.getcwd())
pkg = Path("exporters")
pkg.mkdir()
(pkg / "__init__.py").write_text('"""Exporter plugins: each module defines FORMAT and export(rows)."""\n')
(pkg / "csv_exporter.py").write_text(
    "import csv, io\nFORMAT = 'csv'\n\ndef export(rows):\n    buf = io.StringIO()\n"
    "    w = csv.DictWriter(buf, fieldnames=list(rows[0]))\n    w.writeheader()\n    w.writerows(rows)\n"
    "    return buf.getvalue()\n")
(pkg / "json_exporter.py").write_text("import json\nFORMAT = 'json'\n\ndef export(rows):\n"
                                      "    return json.dumps(rows, indent=2)\n")
(pkg / "helpers.py").write_text("def unused():\n    pass\n")  # no FORMAT: ignored
importlib.invalidate_caches()

def load_plugins(package_name):
    package = importlib.import_module(package_name)
    plugins = {}
    for info in pkgutil.iter_modules(package.__path__):
        module = importlib.import_module(f"{package_name}.{info.name}")
        if hasattr(module, "FORMAT"):
            plugins[module.FORMAT] = module.export
    return plugins

rows = [{"patient_id": p["patient_id"], "name": p["name"]} for p in PATIENTS[:2]]
plugins = load_plugins("exporters")
assert sorted(plugins) == ["csv", "json"]
assert plugins["csv"](rows) == "patient_id,name\r\n101,Maria Lopez\r\n102,James Carter\r\n"
assert json.loads(plugins["json"](rows)) == rows
print(sorted(plugins))
print(plugins["csv"](rows))
```

Output:

```text
['csv', 'json']
patient_id,name
101,Maria Lopez
102,James Carter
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

```python
import contextlib
import importlib
import sys
from amerimed import ENCOUNTERS

def optional_import(name):
    try:
        return importlib.import_module(name)
    except ModuleNotFoundError:
        return None

class MiniFrame:
    def __init__(self, rows):
        self.rows = list(rows)
        self.columns = list(self.rows[0]) if self.rows else []

    def __len__(self):
        return len(self.rows)

    def sum(self, col):
        return sum(r[col] for r in self.rows if r[col] is not None)

def frame(rows):
    try:
        import pandas as pd
    except ImportError:  # ModuleNotFoundError is a subclass of ImportError
        return MiniFrame(rows)
    return pd.DataFrame(rows)

@contextlib.contextmanager
def pandas_hidden():
    saved = sys.modules.get("pandas", "missing")
    sys.modules["pandas"] = None  # import pandas now raises ImportError
    try:
        yield
    finally:
        if saved == "missing":
            del sys.modules["pandas"]
        else:
            sys.modules["pandas"] = saved

assert optional_import("json").__name__ == "json" and optional_import("no_such_module_xyz") is None
backend = frame(ENCOUNTERS)
assert len(backend) == 10
print("normal backend:", type(backend).__name__)
with pandas_hidden():
    mini = frame(ENCOUNTERS)
    assert type(mini).__name__ == "MiniFrame" and mini.sum("charge") == 19490.5
    print("fallback backend:", type(mini).__name__, mini.sum("charge"))
assert "pandas" not in sys.modules or sys.modules["pandas"] is not None
```

Output:

```text
normal backend: DataFrame
fallback backend: MiniFrame 19490.5
```
