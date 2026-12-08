import sys; sys.path.insert(0, __file__.rsplit("solutions", 1)[0])  # noqa: E702
from bank import Topic, B, I, A, E

T = Topic("PKG", "16 · Custom Module Folders (Packages)", "python-modules/custom-module-folder",
          "Subtopics: module files with functions (addition_module, math_functions), caller scripts, `main()` and "
          "`if __name__ == \"__main__\"`, package folders with `__init__.py` (MathCalc), `__all__` in `__init__.py` "
          "(MathCalcInit_all) and runnable packages with `__main__.py` (MathModule).\n\n"
          "Answers create the files with `pathlib` so they run anywhere. `_setup()` in the answers adds the current folder "
          "to `sys.path` and clears import caches.")


def _setup():
    import importlib
    import os
    if os.getcwd() not in sys.path:
        sys.path.insert(0, os.getcwd())
    importlib.invalidate_caches()


def _write(files):
    """Create {path: text} files (helper used by the answers)."""
    from pathlib import Path
    for path, text in files.items():
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        Path(path).write_text(text)
    _setup()


# ---------------- Beginner ----------------
@T.q(B, "Module file", """
Create `charge_math.py` with `add_charges(a, b)` and `subtract_payment(total, paid)`. Write a caller that imports it and
prints the balance for C-5001 (billed 180, paid 144).""")
def _():
    _write({"charge_math.py": "def add_charges(a, b):\n    return a + b\n\ndef subtract_payment(total, paid):\n    return total - paid\n"})
    import charge_math
    print(charge_math.subtract_payment(180, 144), charge_math.add_charges(180, 320))

@T.q(B, "Caller script", """
Create `unit_convert.py` with `lb_to_kg(lb)` and `in_to_cm(inches)`. In a caller, import both with `from ... import ...` and
convert 150 lb and 65 in.""")
def _():
    _write({"unit_convert.py": "def lb_to_kg(lb):\n    return round(lb * 0.4536, 1)\n\ndef in_to_cm(inches):\n    return round(inches * 2.54, 1)\n"})
    from unit_convert import in_to_cm, lb_to_kg
    print(lb_to_kg(150), in_to_cm(65))

@T.q(B, "main function", """
Write a script `census.py` with a `main()` function that prints the number of patients, and call `main()` only under
`if __name__ == "__main__":`. Run it with `runpy.run_path`.""")
def _():
    import runpy
    _write({"census.py": "from amerimed import PATIENTS\n\ndef main():\n    print('patients:', len(PATIENTS))\n\n"
                         "if __name__ == '__main__':\n    main()\n"})
    runpy.run_path("census.py", run_name="__main__")

@T.q(B, "main function", """
Import the `census` module from the previous question (create it again) and show that `main()` does not run on import,
but you can call `census.main()` yourself.""")
def _():
    _write({"census2.py": "from amerimed import PATIENTS\n\ndef main():\n    print('patients:', len(PATIENTS))\n\n"
                          "if __name__ == '__main__':\n    main()\n"})
    import census2
    print("imported without output")
    census2.main()

@T.q(B, "Package folder", """
Create a folder `vitals/` with an empty `__init__.py` and a module `bp.py` containing `category(sys_bp)`. Import it with
`from vitals import bp`.""")
def _():
    _write({"vitals/__init__.py": "",
            "vitals/bp.py": "def category(sys_bp):\n    return 'high' if sys_bp >= 140 else 'normal'\n"})
    from vitals import bp
    print(bp.category(152), bp.category(118))

@T.q(B, "Package folder", """
Using the `vitals` package, import with the full dotted name `import vitals.bp` and call `vitals.bp.category(...)`.""")
def _():
    _write({"vitals_b/__init__.py": "",
            "vitals_b/bp.py": "def category(sys_bp):\n    return 'high' if sys_bp >= 140 else 'normal'\n"})
    import vitals_b.bp
    print(vitals_b.bp.category(141))

@T.q(B, "Package folder", """
Create a package `calc/` with three modules `add2nums.py`, `sub2nums.py`, `mul2nums.py` (each one function). Import all three
and compute `(180 + 320) - 144` and `150 * 3`.""")
def _():
    _write({"calc/__init__.py": "",
            "calc/add2nums.py": "def add(a, b):\n    return a + b\n",
            "calc/sub2nums.py": "def sub(a, b):\n    return a - b\n",
            "calc/mul2nums.py": "def mul(a, b):\n    return a * b\n"})
    from calc import add2nums, mul2nums, sub2nums
    print(sub2nums.sub(add2nums.add(180, 320), 144), mul2nums.mul(150, 3))

@T.q(B, "__init__.py imports", """
Make the `calc` package easier to use: in `calc/__init__.py` import the three functions so callers can write
`from calc2 import add, sub, mul`.""")
def _():
    _write({"calc2/__init__.py": "from .add2nums import add\nfrom .sub2nums import sub\nfrom .mul2nums import mul\n",
            "calc2/add2nums.py": "def add(a, b):\n    return a + b\n",
            "calc2/sub2nums.py": "def sub(a, b):\n    return a - b\n",
            "calc2/mul2nums.py": "def mul(a, b):\n    return a * b\n"})
    from calc2 import add, mul, sub
    print(add(1, 2), sub(5, 3), mul(4, 5))

@T.q(B, "__all__", """
In `calc3/__init__.py` set `__all__ = ["add", "sub"]` (not `mul`). Show what `from calc3 import *` brings in.""")
def _():
    _write({"calc3/__init__.py": "from .ops import add, sub, mul\n__all__ = ['add', 'sub']\n",
            "calc3/ops.py": "def add(a, b):\n    return a + b\ndef sub(a, b):\n    return a - b\ndef mul(a, b):\n    return a * b\n"})
    ns = {}
    exec("from calc3 import *", ns)
    print(sorted(k for k in ns if not k.startswith("__")))

@T.q(B, "Module file", """
Create `hello_amerimed.py` that prints `Hello from AmeriMed` at import time. Import it and explain why top-level print
statements in modules are usually a bad idea.""")
def _():
    _write({"hello_amerimed.py": "print('Hello from AmeriMed')\n"})
    import hello_amerimed  # noqa: F401  - side effects run on every first import, even in tests
    print("imported")

@T.q(B, "Module variables", """
Create `hospital_info.py` with variables `NAME`, `BEDS` and a list `WARDS`. Import it and print each variable.""")
def _():
    _write({"hospital_info.py": "NAME = 'AmeriMed Healthcare'\nBEDS = 250\nWARDS = ['ICU', 'ER', 'Ward']\n"})
    import hospital_info as hi
    print(hi.NAME, hi.BEDS, hi.WARDS)

@T.q(B, "Runnable package", """
Create a package `hello_pkg/` with `__main__.py` that prints `Running hello_pkg`. Run it like `python -m hello_pkg` using
`runpy.run_module`.""")
def _():
    import runpy
    _write({"hello_pkg/__init__.py": "", "hello_pkg/__main__.py": "print('Running hello_pkg')\n"})
    runpy.run_module("hello_pkg", run_name="__main__")

@T.q(B, "Caller script", """
Create `math_functions.py` with `square(n)` and `cube(n)`, and a caller that imports the module with an alias `mf` and prints
the squares of 1-5.""")
def _():
    _write({"math_functions.py": "def square(n):\n    return n * n\n\ndef cube(n):\n    return n ** 3\n"})
    import math_functions as mf
    print([mf.square(n) for n in range(1, 6)], mf.cube(3))

@T.q(B, "Package folder", """
Print where an imported package lives on disk using `package.__file__` and `package.__path__` (show only the folder name).""")
def _():
    from pathlib import Path
    _write({"where_pkg/__init__.py": ""})
    import where_pkg
    print(Path(where_pkg.__file__).name, Path(list(where_pkg.__path__)[0]).name)

@T.q(B, "Module file", """
Show that a module file name must be a valid identifier: `my-module.py` cannot be imported with `import my-module`. Create
`my_module.py` instead and import it.""")
def _():
    _write({"my_module.py": "VALUE = 'ok'\n"})
    try:
        compile("import my-module", "<demo>", "exec")
    except SyntaxError as e:
        print("SyntaxError:", e.msg)
    import my_module
    print(my_module.VALUE)

# ---------------- Intermediate ----------------
@T.q(I, "Package structure", """
Build a package `amerimed_core/` with modules `patients.py`, `encounters.py` and `reports.py`. `reports.py` imports from the
other two (relative imports) to print visits per patient. Call `reports.visits_per_patient()`.""")
def _():
    _write({
        "amerimed_core/__init__.py": "",
        "amerimed_core/patients.py": "from amerimed import PATIENTS\n\ndef all_ids():\n    return [p['patient_id'] for p in PATIENTS]\n",
        "amerimed_core/encounters.py": "from amerimed import ENCOUNTERS\n\ndef for_patient(pid):\n"
                                       "    return [e for e in ENCOUNTERS if e['patient_id'] == pid]\n",
        "amerimed_core/reports.py": "from .patients import all_ids\nfrom .encounters import for_patient\n\n"
                                    "def visits_per_patient():\n    return {pid: len(for_patient(pid)) for pid in all_ids()}\n",
    })
    from amerimed_core import reports
    print(reports.visits_per_patient())

@T.q(I, "__main__.py", """
Create a runnable package `claims_tool/` with `__main__.py` that reads a status from `sys.argv` (default `"Denied"`) and prints
matching claim ids. Run it with and without an argument via `runpy.run_module`.""")
def _():
    import sys
    import runpy
    _write({"claims_tool/__init__.py": "",
            "claims_tool/__main__.py": "import sys\nfrom amerimed import CLAIMS\n"
                                       "status = sys.argv[1] if len(sys.argv) > 1 else 'Denied'\n"
                                       "print(status, [c['claim_id'] for c in CLAIMS if c['status'] == status])\n"})
    saved = sys.argv
    try:
        for argv in (["claims_tool"], ["claims_tool", "Pending"]):
            sys.argv = argv
            runpy.run_module("claims_tool", run_name="__main__")
    finally:
        sys.argv = saved

@T.q(I, "__all__", """
Explain the difference between `__all__` (controls `import *`) and a leading underscore (convention for private). In a module
with `_helper()` and `public()`, show that `_helper` can still be imported explicitly.""")
def _():
    _write({"privacy_demo.py": "__all__ = ['public']\n\ndef _helper():\n    return 'helper'\n\ndef public():\n    return 'public'\n"})
    from privacy_demo import _helper, public
    print(public(), _helper(), "(private by convention only)")

@T.q(I, "Subpackages", """
Create a package with subpackages: `hospital/clinical/labs.py` and `hospital/admin/staff.py`. From `staff.py` import a
function from `labs.py` with `from ..clinical.labs import ...`. Call it.""")
def _():
    _write({"hospital/__init__.py": "", "hospital/clinical/__init__.py": "", "hospital/admin/__init__.py": "",
            "hospital/clinical/labs.py": "def pending_labs():\n    return ['CBC', 'A1C']\n",
            "hospital/admin/staff.py": "from ..clinical.labs import pending_labs\n\n"
                                       "def morning_brief():\n    return f'{len(pending_labs())} labs pending'\n"})
    from hospital.admin import staff
    print(staff.morning_brief())

@T.q(I, "Relative imports", """
Show why running a module that uses relative imports directly as a script fails (`attempted relative import with no known
parent package`), and that running it with `-m package.module` works (use `runpy.run_path` vs `runpy.run_module`).""")
def _():
    import runpy
    _write({"relpkg/__init__.py": "", "relpkg/helpers.py": "def hi():\n    return 'hi from helpers'\n",
            "relpkg/main.py": "from .helpers import hi\nprint(hi())\n"})
    try:
        runpy.run_path("relpkg/main.py", run_name="__main__")
    except ImportError as e:
        print("as script:", e)
    runpy.run_module("relpkg.main", run_name="__main__")

@T.q(I, "Package API", """
Create a package `meds/` whose `__init__.py` exposes a `Formulary` class from `meds/formulary.py` and a `check_interactions`
function from `meds/interactions.py`, and sets `__version__`. Use the public API only.""")
def _():
    _write({
        "meds/__init__.py": "from .formulary import Formulary\nfrom .interactions import check_interactions\n"
                            "__all__ = ['Formulary', 'check_interactions']\n__version__ = '0.3.0'\n",
        "meds/formulary.py": "class Formulary:\n    def __init__(self, drugs):\n        self.drugs = set(drugs)\n"
                             "    def covers(self, drug):\n        return drug in self.drugs\n",
        "meds/interactions.py": "PAIRS = {frozenset({'Warfarin', 'Ibuprofen'})}\n\n"
                                "def check_interactions(drugs):\n    drugs = set(drugs)\n"
                                "    return [sorted(p) for p in PAIRS if p <= drugs]\n",
    })
    import meds
    f = meds.Formulary(["Metformin", "Warfarin"])
    print(meds.__version__, f.covers("Warfarin"), meds.check_interactions(["Warfarin", "Ibuprofen", "Metformin"]))

@T.q(I, "Module reuse", """
Write a reusable `validators.py` module with `is_phone(s)`, `is_email(s)` and `is_state(s)`; import it in two different
"apps" (`intake.py`, `billing_app.py`) that each validate PATIENTS fields. Run both.""")
def _():
    _write({
        "validators.py": "import re\n\ndef is_phone(s):\n    return bool(s) and re.fullmatch(r'\\d{3}-\\d{3}-\\d{4}', s) is not None\n\n"
                         "def is_email(s):\n    return bool(s) and '@' in s\n\ndef is_state(s):\n"
                         "    return len(s) == 2 and s.isupper()\n",
        "intake.py": "from validators import is_phone, is_state\nfrom amerimed import PATIENTS\n\n"
                     "def run():\n    return [p['patient_id'] for p in PATIENTS if not (is_phone(p['phone']) and is_state(p['state']))]\n",
        "billing_app.py": "from validators import is_email\nfrom amerimed import PATIENTS\n\n"
                          "def run():\n    return [p['patient_id'] for p in PATIENTS if not is_email(p['email'])]\n",
    })
    import billing_app
    import intake
    print("intake problems:", intake.run(), "| billing problems:", billing_app.run())

@T.q(I, "Package data", """
Store a JSON config file inside a package (`settings_pkg/defaults.json`) and load it from `settings_pkg/__init__.py` using a
path relative to `__file__` (not the current working directory).""")
def _():
    _write({"settings_pkg/defaults.json": '{"er_wait_limit": 45, "max_visitors": 2}',
            "settings_pkg/__init__.py": "import json\nfrom pathlib import Path\n"
                                        "DEFAULTS = json.loads((Path(__file__).parent / 'defaults.json').read_text())\n"})
    import settings_pkg
    print(settings_pkg.DEFAULTS)

@T.q(I, "Module docs", """
Add docstrings to a module, its function and a class, then print them with `help()`-style output using `pydoc.render_doc`
(plain text, first 6 lines).""")
def _():
    import pydoc
    _write({"documented.py": '"""Utilities for AmeriMed ward management."""\n\n'
                             'def free_beds(total, used):\n    """Return the number of free beds."""\n    return total - used\n'})
    import documented
    text = pydoc.render_doc(documented, renderer=pydoc.plaintext)
    print("\n".join(text.splitlines()[:6]))

@T.q(I, "Caller script", """
Write a caller script that tries to import an optional module `fast_icd` and falls back to a slow built-in implementation
when it is missing (`try: import ... except ImportError:`).""")
def _():
    try:
        import fast_icd as icd  # noqa: F401
        source = "fast_icd"
    except ImportError:
        from amerimed import ICD10_CODES

        class icd:  # noqa: N801 - fallback with the same interface
            @staticmethod
            def lookup(code):
                return ICD10_CODES.get(code, "unknown")

        source = "fallback"
    print(source, icd.lookup("I10"))

@T.q(I, "Package versions", """
Expose `__version__` in a package and read it two ways: `pkg.__version__` and by parsing `pkg/__init__.py` text with a regex
(as build tools do).""")
def _():
    import re
    from pathlib import Path
    _write({"versioned/__init__.py": '__version__ = "1.4.2"\n'})
    import versioned
    text = Path("versioned/__init__.py").read_text()
    print(versioned.__version__, re.search(r'__version__\s*=\s*"([^"]+)"', text)[1])

@T.q(I, "main function", """
Write `main(argv=None)` in a module so it can be tested by passing a list (e.g. `main(["--state", "TX"])`) and run from the
command line with `sys.argv[1:]`. Call it from a test-like caller.""")
def _():
    _write({"patient_cli.py": "import argparse\nfrom amerimed import PATIENTS\n\n"
                              "def main(argv=None):\n    ap = argparse.ArgumentParser()\n    ap.add_argument('--state')\n"
                              "    args = ap.parse_args(argv)\n"
                              "    names = [p['name'] for p in PATIENTS if args.state in (None, p['state'])]\n"
                              "    print(names)\n    return 0\n\n"
                              "if __name__ == '__main__':\n    raise SystemExit(main())\n"})
    import patient_cli
    print(patient_cli.main(["--state", "TX"]))

@T.q(I, "Package folder", """
List the contents of a package programmatically: create a package with 3 modules and print their names using
`pkgutil.iter_modules`, then import them all into a dict `{name: module}`.""")
def _():
    import importlib
    import pkgutil
    _write({"wards_pkg/__init__.py": "", "wards_pkg/icu.py": "BEDS = 12\n", "wards_pkg/er.py": "BEDS = 20\n",
            "wards_pkg/ortho.py": "BEDS = 8\n"})
    import wards_pkg
    mods = {m.name: importlib.import_module(f"wards_pkg.{m.name}") for m in pkgutil.iter_modules(wards_pkg.__path__)}
    print({name: m.BEDS for name, m in sorted(mods.items())})

@T.q(I, "__init__.py imports", """
Show the cost of eager imports in `__init__.py`: a package whose `__init__` imports a slow submodule (simulate with a print)
makes every `import pkg` pay that cost. Compare with importing the submodule only when needed.""")
def _():
    _write({"eager_pkg/__init__.py": "from . import slow_reports\n",
            "eager_pkg/slow_reports.py": "print('  (loading slow_reports...)')\n",
            "lazy_pkg/__init__.py": "",
            "lazy_pkg/slow_reports.py": "print('  (loading slow_reports...)')\n"})
    print("import eager_pkg:")
    import eager_pkg  # noqa: F401
    print("import lazy_pkg:")
    import lazy_pkg  # noqa: F401
    print("only now load lazy_pkg.slow_reports:")
    import lazy_pkg.slow_reports  # noqa: F401

@T.q(I, "Module file", """
Create a module with a function that uses a module-level cache dict to avoid recomputing provider workloads. Import it and
call the function twice, printing whether the cache was used.""")
def _():
    _write({"workload.py": "from amerimed import ENCOUNTERS\n_CACHE = {}\n\n"
                           "def visits(provider_id):\n    if provider_id in _CACHE:\n        return _CACHE[provider_id], 'cached'\n"
                           "    n = sum(1 for e in ENCOUNTERS if e['provider_id'] == provider_id)\n"
                           "    _CACHE[provider_id] = n\n    return n, 'computed'\n"})
    import workload
    print(workload.visits(2), workload.visits(2))

# ---------------- Advanced ----------------
@T.q(A, "Project layout", """
Create a "src layout" project: `project/src/amerimed_tools/__init__.py` + `cli.py`, and `project/tests/test_cli.py`. Add
`project/src` to `sys.path` (as an editable install would) and run the test function manually.""")
def _():
    import sys
    from pathlib import Path
    _write({
        "project/src/amerimed_tools/__init__.py": "__version__ = '0.1.0'\n",
        "project/src/amerimed_tools/cli.py": "def greet(name):\n    return f'Hello {name}'\n",
        "project/tests/test_cli.py": "from amerimed_tools.cli import greet\n\ndef test_greet():\n    assert greet('Ana') == 'Hello Ana'\n",
    })
    sys.path.insert(0, str(Path("project/src").resolve()))
    sys.path.insert(0, str(Path("project/tests").resolve()))
    import importlib
    importlib.invalidate_caches()
    import test_cli
    test_cli.test_greet()
    print("test_greet passed")
    del sys.path[:2]

@T.q(A, "Plugin registry", """
Build a package `exporters/` where each module registers itself in a registry dict defined in `exporters/registry.py` using
a decorator `@register("csv")`. Importing `exporters` auto-imports all modules (pkgutil in `__init__`). Export CLAIMS in
each format.""")
def _():
    _write({
        "exporters/registry.py": "REGISTRY = {}\n\ndef register(name):\n    def deco(fn):\n        REGISTRY[name] = fn\n"
                                 "        return fn\n    return deco\n",
        "exporters/__init__.py": "import importlib, pkgutil\nfrom .registry import REGISTRY\n"
                                 "for _m in pkgutil.iter_modules(__path__):\n"
                                 "    if _m.name != 'registry':\n        importlib.import_module(f'{__name__}.{_m.name}')\n",
        "exporters/csv_export.py": "from .registry import register\n\n@register('csv')\n"
                                   "def export(rows):\n    return '\\n'.join(','.join(str(v) for v in r.values()) for r in rows[:2])\n",
        "exporters/json_export.py": "import json\nfrom .registry import register\n\n@register('json')\n"
                                    "def export(rows):\n    return json.dumps(rows[:1])\n",
    })
    import exporters
    from amerimed import CLAIMS
    for name, fn in sorted(exporters.REGISTRY.items()):
        print(f"--- {name}\n{fn(CLAIMS)}")

@T.q(A, "Package refactoring", """
Move a function to a new module without breaking old imports: `old_utils.compute_bmi` must keep working (with a
`DeprecationWarning`) after the real code moves to `clinical/bmi.py`. Show both import paths work.""")
def _():
    import warnings
    _write({
        "clinical/__init__.py": "",
        "clinical/bmi.py": "def compute_bmi(kg, m):\n    return round(kg / m ** 2, 1)\n",
        "old_utils.py": "import warnings\nfrom clinical.bmi import compute_bmi as _compute_bmi\n\n"
                        "def compute_bmi(*args, **kwargs):\n"
                        "    warnings.warn('old_utils.compute_bmi moved to clinical.bmi', DeprecationWarning, stacklevel=2)\n"
                        "    return _compute_bmi(*args, **kwargs)\n",
    })
    from clinical.bmi import compute_bmi
    import old_utils
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        print(old_utils.compute_bmi(82, 1.78), compute_bmi(82, 1.78))
    print(w[0].category.__name__, w[0].message)

@T.q(A, "Distribution", """
Write a minimal `pyproject.toml` for the `amerimed_tools` package (name, version, dependencies, a console script entry
point `amerimed-census = amerimed_tools.cli:main`). Parse it with `tomllib` and print the entry point.""")
def _():
    import tomllib
    from pathlib import Path
    Path("pyproject.toml").write_text(
        '[build-system]\nrequires = ["setuptools>=68"]\nbuild-backend = "setuptools.build_meta"\n\n'
        '[project]\nname = "amerimed-tools"\nversion = "0.1.0"\nrequires-python = ">=3.10"\n'
        'dependencies = ["requests>=2.31"]\n\n'
        '[project.scripts]\namerimed-census = "amerimed_tools.cli:main"\n')
    data = tomllib.loads(Path("pyproject.toml").read_text())
    print(data["project"]["name"], data["project"]["scripts"])

@T.q(A, "Testing packages", """
Use `importlib.reload` carefully: show that after reloading a module, objects created from the OLD class are not instances
of the NEW class (`isinstance` fails). Explain why reload is risky in production.""")
def _():
    import importlib
    from pathlib import Path
    _write({"bed_model.py": "class Bed:\n    VERSION = 1\n"})
    import bed_model
    old = bed_model.Bed()
    Path("bed_model.py").write_text("class Bed:\n    VERSION = 2\n")
    import os
    st = os.stat("bed_model.py")
    os.utime("bed_model.py", (st.st_atime, st.st_mtime + 2))  # same-second edits can look unchanged to the cache
    importlib.invalidate_caches()
    importlib.reload(bed_model)
    print(bed_model.Bed.VERSION, isinstance(old, bed_model.Bed))  # old objects keep the old class

@T.q(A, "Package design", """
Design a layered package `ehr2/` with `models.py` (dataclasses), `repository.py` (data access over amerimed lists),
`services.py` (business rules) and `api.py` (functions returning dicts). Lower layers must not import higher layers.
Call `api.patient_summary(102)`.""")
def _():
    _write({
        "ehr2/__init__.py": "",
        "ehr2/models.py": "from dataclasses import dataclass\n\n@dataclass\nclass Patient:\n    pid: int\n    name: str\n"
                          "    insurance: str\n",
        "ehr2/repository.py": "from amerimed import PATIENTS, ENCOUNTERS\nfrom .models import Patient\n\n"
                              "def get_patient(pid):\n    p = next(x for x in PATIENTS if x['patient_id'] == pid)\n"
                              "    return Patient(p['patient_id'], p['name'], p['insurance'])\n\n"
                              "def encounters(pid):\n    return [e for e in ENCOUNTERS if e['patient_id'] == pid]\n",
        "ehr2/services.py": "from . import repository\n\ndef total_charges(pid):\n"
                            "    return sum(e['charge'] or 0 for e in repository.encounters(pid))\n",
        "ehr2/api.py": "from . import repository, services\n\ndef patient_summary(pid):\n"
                       "    p = repository.get_patient(pid)\n"
                       "    return {'name': p.name, 'insurance': p.insurance, 'total': services.total_charges(pid)}\n",
    })
    from ehr2 import api
    print(api.patient_summary(102))

@T.q(A, "Dependency check", """
Write a script that scans all `.py` files in a package folder with `ast` and lists which modules each file imports, then
flags any import from a higher layer (rule: `models` may import nothing from the package; `repository` may import `models`).""")
def _():
    import ast
    from pathlib import Path
    _write({"layers/__init__.py": "",
            "layers/models.py": "from . import services  # violation\n",
            "layers/repository.py": "from . import models\n",
            "layers/services.py": "from . import repository, models\n"})
    allowed = {"models": set(), "repository": {"models"}, "services": {"models", "repository"}}
    for path in sorted(Path("layers").glob("*.py")):
        if path.stem == "__init__":
            continue
        tree = ast.parse(path.read_text())
        deps = {alias.name for node in ast.walk(tree) if isinstance(node, ast.ImportFrom) and node.level == 1
                for alias in node.names}
        bad = deps - allowed[path.stem]
        print(path.stem, sorted(deps), "VIOLATION " + str(sorted(bad)) if bad else "ok")

@T.q(A, "Configuration per package", """
Give a package its own logger and config: `labsvc/__init__.py` creates `logging.getLogger(__name__)` with a `NullHandler`
(library best practice) and reads `LABSVC_TIMEOUT` from the environment with a default. A submodule logs through the
package logger. Show the logger names and that the app (not the library) decides where logs go.""")
def _():
    import io
    import logging
    import os
    _write({"labsvc/__init__.py": "import logging, os\nlogger = logging.getLogger(__name__)\n"
                                  "logger.addHandler(logging.NullHandler())\n"
                                  "TIMEOUT = float(os.environ.get('LABSVC_TIMEOUT', '5'))\n",
            "labsvc/orders.py": "import logging\nfrom . import TIMEOUT\nlog = logging.getLogger(__name__)\n\n"
                                "def order(test):\n    log.info('ordering %s (timeout %ss)', test, TIMEOUT)\n    return test\n"})
    os.environ["LABSVC_TIMEOUT"] = "2.5"
    from labsvc import orders
    stream = io.StringIO()
    app_handler = logging.StreamHandler(stream)
    pkg_logger = logging.getLogger("labsvc")
    pkg_logger.addHandler(app_handler)
    pkg_logger.setLevel(logging.INFO)
    orders.order("CBC")
    print(orders.log.name, "->", stream.getvalue().strip())
    pkg_logger.removeHandler(app_handler)
    os.environ.pop("LABSVC_TIMEOUT")

@T.q(A, "Entry points", """
Simulate console-script entry points: parse `"amerimed-census = amerimed_tools.cli:main"`, import the module and attribute
dynamically and call it. Create the package first.""")
def _():
    import importlib
    _write({"amerimed_tools2/__init__.py": "",
            "amerimed_tools2/cli.py": "from amerimed import PATIENTS\n\ndef main():\n    print('census:', len(PATIENTS))\n    return 0\n"})
    spec = "amerimed-census = amerimed_tools2.cli:main"
    name, target = (s.strip() for s in spec.split("="))
    module_name, func_name = target.split(":")
    fn = getattr(importlib.import_module(module_name), func_name)
    print(name, "->", fn())

@T.q(A, "Package metadata", """
Use `importlib.metadata` to list the installed distributions that provide `requests` and `pytest`, their versions and
`requires` (first 3 dependencies).""")
def _():
    import importlib.metadata as md
    for dist_name in ("requests", "pytest"):
        try:
            dist = md.distribution(dist_name)
            print(dist.metadata["Name"], dist.version, (dist.requires or [])[:3])
        except md.PackageNotFoundError:
            print(dist_name, "not installed")

@T.q(A, "Testing packages", """
Write unit tests for the `calc` package (add/sub/mul) with `unittest`, put them in `tests/test_calc.py`, and discover and run
them programmatically with `unittest.TestLoader().discover`.""")
def _():
    import io
    import unittest
    _write({"calc9/__init__.py": "from .ops import add, sub, mul\n",
            "calc9/ops.py": "def add(a, b):\n    return a + b\ndef sub(a, b):\n    return a - b\ndef mul(a, b):\n    return a * b\n",
            "tests9/test_calc.py": "import unittest\nimport calc9\n\nclass T(unittest.TestCase):\n"
                                   "    def test_add(self):\n        self.assertEqual(calc9.add(2, 3), 5)\n"
                                   "    def test_sub(self):\n        self.assertEqual(calc9.sub(5, 3), 2)\n"
                                   "    def test_mul(self):\n        self.assertEqual(calc9.mul(4, 5), 20)\n"})
    suite = unittest.TestLoader().discover("tests9", top_level_dir="tests9")
    result = unittest.TextTestRunner(stream=io.StringIO()).run(suite)
    print("ran", result.testsRun, "ok:", result.wasSuccessful())

@T.q(A, "Package structure", """
Turn the single-module `addition_module.py` + `addition_module_caller_script.py` pattern into a proper package with a public
API, private helpers, a `__main__.py` CLI and type hints. Print the tree of files you created and run the CLI.""")
def _():
    import sys
    import runpy
    from pathlib import Path
    _write({
        "addition/__init__.py": '"""Simple addition utilities."""\nfrom ._core import add_all\n__all__ = ["add_all"]\n',
        "addition/_core.py": "def _to_number(x: str | float) -> float:\n    return float(x)\n\n"
                             "def add_all(*values: str | float) -> float:\n    return sum(_to_number(v) for v in values)\n",
        "addition/__main__.py": "import sys\nfrom . import add_all\nprint(add_all(*sys.argv[1:]))\n",
    })
    print(sorted(str(p).replace("\\", "/") for p in Path("addition").rglob("*.py")))
    saved = sys.argv
    sys.argv = ["addition", "180", "320.5"]
    try:
        runpy.run_module("addition", run_name="__main__")
    finally:
        sys.argv = saved

@T.q(A, "Import time", """
Measure how long importing a package takes with `time.perf_counter` around `importlib.import_module`, for a package whose
module does heavy work at import time vs one that defers work to a function. Print which is faster.""")
def _():
    import importlib
    import time
    _write({"heavy_import.py": "TABLE = [i * i for i in range(300_000)]\n",
            "light_import.py": "def table():\n    return [i * i for i in range(300_000)]\n"})
    t = {}
    for name in ("heavy_import", "light_import"):
        start = time.perf_counter()
        importlib.import_module(name)
        t[name] = time.perf_counter() - start
    print("light import faster:", t["light_import"] < t["heavy_import"])

@T.q(A, "Module conflicts", """
Show the "shadowing" problem: create a local file named `statistics.py` and show that `import statistics` picks up your file
instead of the standard library when the current folder is first on `sys.path`. Then remove it from `sys.modules` and fix.""")
def _():
    import sys
    import importlib
    _write({"statistics.py": "def mean(xs):\n    return 'my shadow module!'\n"})
    real = sys.modules.pop("statistics", None)
    import statistics
    print(statistics.mean([1, 2, 3]))
    import os
    sys.modules.pop("statistics", None)
    sys.path.remove(os.getcwd())
    os.remove("statistics.py")  # fix: rename your file so it doesn't clash with the stdlib
    importlib.invalidate_caches()
    import statistics  # noqa: F811
    print(statistics.mean([1, 2, 3]), real is None or statistics.mean is not None)

@T.q(A, "Package refactoring", """
Write a function `public_api(package)` that walks a package (recursively, `pkgutil.walk_packages`), imports every module and
returns `{module: [public callables]}` (respecting `__all__` when present). Use it on a small package you create.""")
def _():
    import importlib
    import inspect
    import pkgutil
    _write({"apipkg/__init__.py": "", "apipkg/a.py": "__all__ = ['x']\ndef x(): pass\ndef y(): pass\n",
            "apipkg/sub/__init__.py": "", "apipkg/sub/b.py": "def z(): pass\ndef _hidden(): pass\nclass K: pass\n"})
    import apipkg

    def public_api(package):
        out = {}
        for info in pkgutil.walk_packages(package.__path__, package.__name__ + "."):
            mod = importlib.import_module(info.name)
            if hasattr(mod, "__all__"):
                names = list(mod.__all__)
            else:  # public names defined in this module (not imported into it)
                names = [n for n, obj in inspect.getmembers(mod, callable)
                         if not n.startswith("_") and getattr(obj, "__module__", None) == mod.__name__]
            out[info.name] = sorted(names)
        return out

    print(public_api(apipkg))


# ---------------- Expert ----------------
@T.q(E, "Package folders with __init__.py (public API)", """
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
```""")
def _():
    import importlib
    import os
    import sys
    from pathlib import Path

    sys.path.insert(0, os.getcwd())
    pkg = Path("amerimed_billing")
    pkg.mkdir()
    (pkg / "_rules.py").write_text('RATES = {"Medicare": 0.80, "Medicaid": 0.70, "Aetna": 0.90, "Cigna": 0.85}\n'
                                   'DEFAULT_RATE = 0.0\n')
    (pkg / "_calc.py").write_text(
        "from ._rules import RATES, DEFAULT_RATE\n\n"
        "def allowed_amount(payer, billed):\n"
        "    return round(billed * RATES.get(payer, DEFAULT_RATE), 2)\n\n"
        "def copay(payer, billed):\n"
        "    return round(billed - allowed_amount(payer, billed), 2)\n")
    (pkg / "__init__.py").write_text(
        '"""AmeriMed billing: public API only."""\n'
        "from ._calc import allowed_amount, copay\n\n"
        '__all__ = ["allowed_amount", "copay"]\n'
        '__version__ = "1.2.0"\n')
    importlib.invalidate_caches()

    import amerimed_billing as ab
    assert ab.__all__ == ["allowed_amount", "copay"] and ab.__version__ == "1.2.0"
    assert ab.allowed_amount("Medicare", 180.0) == 144.0 and ab.copay("Aetna", 150.0) == 15.0
    ns = {}
    exec("from amerimed_billing import *", ns)
    assert sorted(k for k in ns if not k.startswith("__")) == ["allowed_amount", "copay"]
    assert "_rules" in dir(ab)
    print(ab.__version__, ab.allowed_amount("Medicare", 180.0), ab.copay("Aetna", 150.0))
    print([n for n in dir(ab) if not n.startswith("__")])


@T.q(E, "Sub-packages and relative imports", """
Create `clinic/` with sub-packages `clinic/core/` (`models.py` with a `Patient` dataclass) and `clinic/reports/`
(`summary.py` that uses `from ..core.models import Patient` and `from . import formatting`). Running `summary.py`
directly as a script fails with "attempted relative import with no known parent package"; show that, and show that
`python -m clinic.reports.summary` works (run both with `subprocess` and capture the output).

Acceptance checks:

```python
# printed by your answer:
# script run fails: ImportError ... no known parent package
# module run prints: Maria Lopez (TX)
```""")
def _():
    import subprocess
    import sys
    from pathlib import Path

    files = {
        "clinic/__init__.py": "",
        "clinic/core/__init__.py": "",
        "clinic/core/models.py": "from dataclasses import dataclass\n\n@dataclass\nclass Patient:\n"
                                 "    name: str\n    state: str\n",
        "clinic/reports/__init__.py": "",
        "clinic/reports/formatting.py": "def line(p):\n    return f'{p.name} ({p.state})'\n",
        "clinic/reports/summary.py": "from ..core.models import Patient\nfrom . import formatting\n\n"
                                     "if __name__ == '__main__':\n"
                                     "    print(formatting.line(Patient('Maria Lopez', 'TX')))\n",
    }
    for name, code in files.items():
        Path(name).parent.mkdir(parents=True, exist_ok=True)
        Path(name).write_text(code)

    script = subprocess.run([sys.executable, "clinic/reports/summary.py"], capture_output=True, text=True)
    last = script.stderr.strip().splitlines()[-1]
    print("script run fails:", last)
    assert "no known parent package" in last

    module = subprocess.run([sys.executable, "-m", "clinic.reports.summary"], capture_output=True, text=True)
    print("module run prints:", module.stdout.strip())
    assert module.stdout.strip() == "Maria Lopez (TX)"


@T.q(E, 'main() and if __name__ == "__main__" (testable scripts)', """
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
```""")
def _():
    import contextlib
    import importlib
    import io
    import os
    import shutil
    import subprocess
    import sys
    from pathlib import Path
    import amerimed

    sys.path.insert(0, os.getcwd())
    shutil.copy(amerimed.__file__, "amerimed.py")
    Path("claims_report.py").write_text('''import argparse
import sys
from amerimed import CLAIMS


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--status", choices=["Paid", "Denied", "Pending"], required=True)
    parser.add_argument("--min-billed", type=float, default=0.0)
    try:
        args = parser.parse_args(argv)
    except SystemExit as e:
        return e.code
    hits = [c["claim_id"] for c in CLAIMS if c["status"] == args.status and c["billed"] >= args.min_billed]
    for h in hits:
        print(h)
    return 0 if hits else 1


if __name__ == "__main__":
    sys.exit(main())
''')
    importlib.invalidate_caches()
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        import claims_report
    assert buf.getvalue() == ""  # importing has no side effects
    assert claims_report.main(["--status", "Paid", "--min-billed", "1000"]) == 0
    assert claims_report.main(["--status", "Denied", "--min-billed", "5000"]) == 1
    r = subprocess.run([sys.executable, "claims_report.py", "--status", "Bogus"], capture_output=True, text=True)
    print("subprocess exit code:", r.returncode)
    assert r.returncode == 2


@T.q(E, "__all__ in __init__.py (lazy loading)", """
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
```""")
def _():
    import importlib
    import os
    import sys
    from pathlib import Path

    sys.path.insert(0, os.getcwd())
    Path("analytics").mkdir()
    Path("analytics/heavy.py").write_text('print("loading heavy module ...")\n\ndef run():\n    return "heavy result"\n')
    Path("analytics/__init__.py").write_text('''import importlib

__all__ = ["quick", "heavy"]
_LAZY = {"heavy"}


def quick():
    return "quick"


def __getattr__(name):            # called only when normal lookup fails (PEP 562)
    if name in _LAZY:
        module = importlib.import_module(f".{name}", __name__)
        globals()[name] = module  # cache: __getattr__ will not be called again
        return module
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


def __dir__():
    return sorted(set(globals()) | _LAZY)
''')
    importlib.invalidate_caches()
    import analytics
    assert "analytics.heavy" not in sys.modules and "heavy" in dir(analytics)
    assert analytics.quick() == "quick"
    print("before first use:", "analytics.heavy" in sys.modules)
    assert analytics.heavy.run() == "heavy result"
    assert "analytics.heavy" in sys.modules
    try:
        analytics.missing
        raise AssertionError
    except AttributeError as e:
        print("AttributeError:", e)


@T.q(E, "Packaging a module folder (pyproject and entry point)", """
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
```""")
def _():
    import importlib
    import sys
    import tomllib
    from pathlib import Path

    Path("src/amerimed_tools").mkdir(parents=True)
    Path("src/amerimed_tools/__init__.py").write_text('__version__ = "0.1.0"\n')
    Path("src/amerimed_tools/cli.py").write_text(
        "PATIENT_IDS = [101, 102, 103, 104, 105, 106, 107, 108]\n\n"
        "def main():\n    print(f'{len(PATIENT_IDS)} patients')\n    return 0\n")
    Path("pyproject.toml").write_text('''[build-system]
requires = ["setuptools>=68"]
build-backend = "setuptools.build_meta"

[project]
name = "amerimed-tools"
version = "0.1.0"
description = "Small AmeriMed command-line tools"
requires-python = ">=3.10"
dependencies = []

[project.scripts]
amerimed-count = "amerimed_tools.cli:main"

[tool.setuptools.packages.find]
where = ["src"]
''')
    cfg = tomllib.loads(Path("pyproject.toml").read_text())
    assert cfg["project"]["name"] == "amerimed-tools" and cfg["project"]["requires-python"] == ">=3.10"
    assert cfg["project"]["scripts"]["amerimed-count"] == "amerimed_tools.cli:main"
    assert cfg["build-system"]["build-backend"] == "setuptools.build_meta"

    # what the console script will do once installed: import the module and call main()
    sys.path.insert(0, str(Path("src").resolve()))
    importlib.invalidate_caches()
    module_name, func = cfg["project"]["scripts"]["amerimed-count"].split(":")
    print("exit code:", getattr(importlib.import_module(module_name), func)())
