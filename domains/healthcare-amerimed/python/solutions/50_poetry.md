# 50 · Poetry (Dependency Management and Packaging) — instructor solutions

[Instructor index](README.md) · [Student questions](../questions/50_poetry.md) · Source: [50_poetry.py](50_poetry.py)

Reference answers only: any answer that produces the same result is acceptable. Output shown is from an actual run against `amerimed.py`.

## Helpers used in these answers

Some answers call these small helpers (sample files, setup). Define them first when running an answer on its own.

```python
PYPROJECT = """[project]
name = "amerimed-billing"
version = "0.3.0"
description = "AmeriMed claims and billing tools"
authors = [{ name = "AmeriMed Data Team", email = "data@amerimed.example" }]
readme = "README.md"
requires-python = ">=3.10,<4.0"
dependencies = [
    "requests (>=2.32,<3.0)",
    "pandas (>=2.2,<3.0)",
    "psycopg2-binary (>=2.9,<3.0)",
]

[project.scripts]
amerimed-billing = "amerimed_billing.cli:main"

[tool.poetry]
packages = [{ include = "amerimed_billing", from = "src" }]

[tool.poetry.group.dev.dependencies]
pytest = "^8.3"
ruff = "^0.6"

[build-system]
requires = ["poetry-core>=2.0.0,<3.0.0"]
build-backend = "poetry.core.masonry.api"
"""


def _write_pyproject(text=PYPROJECT):
    with open("pyproject.toml", "w") as f:
        f.write(text)
    return "pyproject.toml"
```

## Beginner

### POET-B01 · Install Poetry

Install Poetry with the recommended tool (`pipx`) and check the version.

```bash
python -m pip install --user pipx
python -m pipx ensurepath
pipx install poetry
poetry --version
```

### POET-B02 · New project

Create a new project `amerimed-billing` with a `src` layout and show the folder structure Poetry creates.

```bash
poetry new --src amerimed-billing
# amerimed-billing/
#   pyproject.toml
#   README.md
#   src/amerimed_billing/__init__.py
#   tests/__init__.py
```

### POET-B03 · Init in an existing folder

Turn an existing folder of scripts into a Poetry project interactively and non-interactively.

```bash
cd amerimed-billing
poetry init                       # interactive questions
poetry init --name amerimed-billing --no-interaction
```

### POET-B04 · Add dependencies

Add `requests` and `pandas` as runtime dependencies, then `pytest` to the dev group.

```bash
poetry add requests pandas
poetry add --group dev pytest
```

### POET-B05 · Install

Install all dependencies from the lock file (creating the venv if needed), and install without dev dependencies for production.

```bash
poetry install
poetry install --without dev     # production / CI images
```

### POET-B06 · Run commands

Run a script and the test suite inside Poetry's environment without activating it.

```bash
poetry run python scripts/denied_claims.py
poetry run pytest -q
```

### POET-B07 · Read pyproject.toml

Read `pyproject.toml` with `tomllib` (binary mode) and print the project name, version and Python requirement.

```python
import tomllib
with open(_write_pyproject(), "rb") as f:
    data = tomllib.load(f)
p = data["project"]
print(p["name"], p["version"], p["requires-python"])
```

Output:

```text
amerimed-billing 0.3.0 >=3.10,<4.0
```

### POET-B08 · List dependencies

Print the runtime dependencies (`project.dependencies`) and the dev group dependencies from `pyproject.toml`.

```python
import tomllib
data = tomllib.load(open(_write_pyproject(), "rb"))
print(data["project"]["dependencies"])
print(data["tool"]["poetry"]["group"]["dev"]["dependencies"])
```

Output:

```text
['requests (>=2.32,<3.0)', 'pandas (>=2.2,<3.0)', 'psycopg2-binary (>=2.9,<3.0)']
{'pytest': '^8.3', 'ruff': '^0.6'}
```

### POET-B09 · Remove a dependency

Remove `psycopg2-binary` and check it is gone from `pyproject.toml` and the environment.

```bash
poetry remove psycopg2-binary
poetry show psycopg2-binary    # error: package not found
```

### POET-B10 · Show packages

List installed packages, show the dependency tree, and show details of `requests`.

```bash
poetry show
poetry show --tree
poetry show requests
```

### POET-B11 · The lock file

Explain (in comments) what `poetry.lock` is for, whether to commit it, and the command that refreshes it after editing `pyproject.toml` by hand.

```bash
# poetry.lock pins the exact versions (and hashes) of every package, including transitive ones,
# so every developer and server installs the same set.
# Commit it for applications (services, scripts). Libraries usually commit it too for reproducible CI.
poetry lock
```

### POET-B12 · Entry points

Print the console scripts declared under `[project.scripts]` and split the target into module and function.

```python
import tomllib
data = tomllib.load(open(_write_pyproject(), "rb"))
for name, target in data["project"]["scripts"].items():
    module, func = target.split(":")
    print(name, "->", module, func)
```

Output:

```text
amerimed-billing -> amerimed_billing.cli main
```

### POET-B13 · Environment info

Show information about the virtual environment Poetry uses for this project and get the path of its Python.

```bash
poetry env info
poetry env info --path
poetry run python -c "import sys; print(sys.executable)"
```

### POET-B14 · Version bump

Bump the project version (patch, minor) with Poetry and show the new version.

```bash
poetry version patch     # 0.3.0 -> 0.3.1
poetry version minor     # 0.3.1 -> 0.4.0
poetry version --short
```

### POET-B15 · Validate pyproject

Write a small Python check that `pyproject.toml` has the required `[project]` keys (name, version, requires-python) and a `[build-system]` table.

```python
import tomllib
data = tomllib.load(open(_write_pyproject(), "rb"))
missing = [k for k in ("name", "version", "requires-python") if k not in data.get("project", {})]
print("missing:", missing, "| build-system:", "build-system" in data)
```

Output:

```text
missing: [] | build-system: True
```

## Intermediate

### POET-I01 · Version constraints

Explain caret/tilde/range constraints by computing, for each constraint, whether sample versions satisfy it. Implement checks for `^2.2` (>=2.2,<3.0),
`~2.2` (>=2.2,<2.3) and `>=2.32,<3.0` with tuple comparisons.

```python
def parse(v):
    return tuple(int(x) for x in v.split("."))

def caret(base):
    b = parse(base)
    upper = (b[0] + 1, 0) if b[0] > 0 else (0, b[1] + 1)
    return lambda v: b <= parse(v) < upper

def tilde(base):
    b = parse(base)
    return lambda v: b <= parse(v) < (b[0], b[1] + 1)

def between(lo, hi):
    return lambda v: parse(lo) <= parse(v) < parse(hi)

checks = {"^2.2": caret("2.2"), "~2.2": tilde("2.2"), ">=2.32,<3.0": between("2.32", "3.0")}
for name, ok in checks.items():
    print(name, {v: ok(v) for v in ("2.1.9", "2.2.0", "2.2.5", "2.3.0", "2.32.3", "3.0.0")})
```

Output:

```text
^2.2 {'2.1.9': False, '2.2.0': True, '2.2.5': True, '2.3.0': True, '2.32.3': True, '3.0.0': False}
~2.2 {'2.1.9': False, '2.2.0': True, '2.2.5': True, '2.3.0': False, '2.32.3': False, '3.0.0': False}
>=2.32,<3.0 {'2.1.9': False, '2.2.0': False, '2.2.5': False, '2.3.0': False, '2.32.3': True, '3.0.0': False}
```

### POET-I02 · Dependency groups

Create a `docs` group (mkdocs) and a `test` group (pytest, pytest-cov), install only main + test in CI, and add an optional group that isn't installed by
default.

```bash
poetry add --group docs mkdocs
poetry add --group test pytest pytest-cov
poetry install --only main,test          # CI
# pyproject.toml
# [tool.poetry.group.docs]
# optional = true
poetry install --with docs               # install the optional group explicitly
```

### POET-I03 · Parsing poetry.lock

Parse a small `poetry.lock` (TOML with `[[package]]` tables) and print each package name/version and which packages depend on `urllib3`.

```python
import tomllib
    lock = """
[[package]]
name = "requests"
version = "2.32.3"
[package.dependencies]
urllib3 = ">=1.21.1,<3"
idna = ">=2.5,<4"

[[package]]
name = "urllib3"
version = "2.2.3"

[[package]]
name = "idna"
version = "3.10"

[[package]]
name = "botocore"
version = "1.35.0"
[package.dependencies]
urllib3 = ">=1.25.4,<3"
"""
    data = tomllib.loads(lock)
    print({p["name"]: p["version"] for p in data["package"]})
    print(sorted(p["name"] for p in data["package"] if "urllib3" in p.get("dependencies", {})))
```

Output:

```text
{'requests': '2.32.3', 'urllib3': '2.2.3', 'idna': '3.10', 'botocore': '1.35.0'}
['botocore', 'requests']
```

### POET-I04 · Exporting requirements

Export a `requirements.txt` from the lock file (for tools that don't use Poetry), with and without hashes. (Needs the export plugin in Poetry 2.)

```bash
poetry self add poetry-plugin-export
poetry export -f requirements.txt --output requirements.txt
poetry export -f requirements.txt --without-hashes --only main -o requirements-prod.txt
```

### POET-I05 · In-project virtualenv

Configure Poetry to create the venv inside the project folder (`.venv`) so IDEs find it, for this project only.

```bash
poetry config virtualenvs.in-project true --local   # writes poetry.toml in the project
poetry env remove --all
poetry install
# the environment now lives in ./.venv
```

### POET-I06 · Using a specific Python

Tell Poetry to use Python 3.12 for this project's environment and list the environments.

```bash
poetry env use 3.12          # or a full path to python.exe
poetry env list
```

### POET-I07 · Comparing pyproject and lock

Check that every runtime dependency declared in `pyproject.toml` appears in the lock file (simulated lock as a dict); report missing ones (a sign you
need `poetry lock`).

```python
import re
import tomllib
data = tomllib.load(open(_write_pyproject(), "rb"))
declared = {re.split(r"[ (<>=~^]", d, maxsplit=1)[0].lower() for d in data["project"]["dependencies"]}
locked = {"requests": "2.32.3", "pandas": "2.2.3", "numpy": "2.1.2"}
print(sorted(declared - locked.keys()))
```

Output:

```text
['psycopg2-binary']
```

### POET-I08 · Updating dependencies

Update all dependencies within their constraints, update only `requests`, and preview updates without changing anything.

```bash
poetry update
poetry update requests
poetry update --dry-run
poetry show --outdated
```

### POET-I09 · Package source layout

Create the `src/amerimed_billing/` package with `__init__.py` (exposing `__version__` read from `importlib.metadata` with a fallback) and `cli.py`
(`main()`), then import and call it to verify the layout works.

```python
import sys
import importlib
import os
from pathlib import Path
Path("src/amerimed_billing").mkdir(parents=True)
Path("src/amerimed_billing/__init__.py").write_text(
    "from importlib import metadata\ntry:\n    __version__ = metadata.version('amerimed-billing')\n"
    "except metadata.PackageNotFoundError:\n    __version__ = '0.0.0+local'\n")
Path("src/amerimed_billing/cli.py").write_text("def main():\n    print('amerimed-billing ready')\n    return 0\n")
sys.path.insert(0, os.path.abspath("src"))
importlib.invalidate_caches()
import amerimed_billing
from amerimed_billing import cli
print(amerimed_billing.__version__, cli.main())
```

Output:

```text
amerimed-billing ready
0.0.0+local 0
```

### POET-I10 · Build

Build the source distribution and wheel and list the files produced.

```bash
poetry build
ls dist/
# amerimed_billing-0.3.0.tar.gz
# amerimed_billing-0.3.0-py3-none-any.whl
```

### POET-I11 · Inspecting a wheel

A wheel is a zip file. Build a tiny wheel-like zip with `amerimed_billing/__init__.py` and a `*.dist-info/METADATA` file, then list its contents and
read Name/Version from METADATA with `email.parser`.

```python
import zipfile
from email.parser import Parser
with zipfile.ZipFile("amerimed_billing-0.3.0-py3-none-any.whl", "w") as z:
    z.writestr("amerimed_billing/__init__.py", "__version__ = '0.3.0'\n")
    z.writestr("amerimed_billing-0.3.0.dist-info/METADATA", "Metadata-Version: 2.3\nName: amerimed-billing\nVersion: 0.3.0\n"
                                                              "Requires-Dist: requests (>=2.32,<3.0)\n")
with zipfile.ZipFile("amerimed_billing-0.3.0-py3-none-any.whl") as z:
    print(z.namelist())
    meta = Parser().parsestr(z.read("amerimed_billing-0.3.0.dist-info/METADATA").decode())
print(meta["Name"], meta["Version"], meta.get_all("Requires-Dist"))
```

Output:

```text
['amerimed_billing/__init__.py', 'amerimed_billing-0.3.0.dist-info/METADATA']
amerimed-billing 0.3.0 ['requests (>=2.32,<3.0)']
```

### POET-I12 · Private repositories

Add AmeriMed's private package repository as a source for one dependency, and configure credentials via environment variables (not in files).

```bash
poetry source add --priority=supplemental amerimed https://pypi.amerimed.example/simple/
poetry add --source amerimed amerimed-common
# credentials (CI secret variables)
export POETRY_HTTP_BASIC_AMERIMED_USERNAME=ci-bot
export POETRY_HTTP_BASIC_AMERIMED_PASSWORD=$AMERIMED_PYPI_TOKEN
```

### POET-I13 · Bumping versions in code

Implement `bump(version, part)` for semantic versions (`major`/`minor`/`patch`) like `poetry version`, and rewrite the version in pyproject.toml text.

```python
import re
import tomllib

def bump(version, part):
    major, minor, patch = map(int, version.split("."))
    if part == "major":
        return f"{major + 1}.0.0"
    if part == "minor":
        return f"{major}.{minor + 1}.0"
    return f"{major}.{minor}.{patch + 1}"

text = open(_write_pyproject()).read()
current = tomllib.loads(text)["project"]["version"]
new = bump(current, "minor")
text = re.sub(r'^version = "[^"]+"', f'version = "{new}"', text, count=1, flags=re.M)
print(current, "->", tomllib.loads(text)["project"]["version"], [bump("1.4.9", p) for p in ("major", "minor", "patch")])
```

Output:

```text
0.3.0 -> 0.4.0 ['2.0.0', '1.5.0', '1.4.10']
```

### POET-I14 · Scripts

Add a console script `amerimed-billing` pointing at `amerimed_billing.cli:main`, install the project, and run the command.

```bash
# pyproject.toml
[project.scripts]
amerimed-billing = "amerimed_billing.cli:main"

poetry install
poetry run amerimed-billing
```

### POET-I15 · Optional extras

Declare optional extras in `pyproject.toml` (`[project.optional-dependencies]`: `postgres = ["psycopg2-binary"]`, `aws = ["boto3"]`), parse them with
tomllib and print the pip install commands users would run for each extra.

```python
import tomllib
text = PYPROJECT.replace("[project.scripts]", '[project.optional-dependencies]\npostgres = ["psycopg2-binary (>=2.9,<3.0)"]\n'
                                              'aws = ["boto3 (>=1.35,<2.0)"]\n\n[project.scripts]')
data = tomllib.loads(text)
for extra, deps in data["project"]["optional-dependencies"].items():
    print(f'pip install "amerimed-billing[{extra}]"  ->', deps)
```

Output:

```text
pip install "amerimed-billing[postgres]"  -> ['psycopg2-binary (>=2.9,<3.0)']
pip install "amerimed-billing[aws]"  -> ['boto3 (>=1.35,<2.0)']
```

## Advanced

### POET-A01 · Version from git tags

Use dynamic versioning so the package version comes from git tags (e.g. `v0.4.0`) instead of editing `pyproject.toml`, with the
`poetry-dynamic-versioning` plugin.

```bash
poetry self add "poetry-dynamic-versioning[plugin]"

# pyproject.toml
[tool.poetry-dynamic-versioning]
enable = true
vcs = "git"
style = "pep440"

git tag v0.4.0
poetry build        # produces amerimed_billing-0.4.0-...whl
```

### POET-A02 · Checking requires-python

Implement a check that the running Python satisfies `requires-python` (">=3.10,<4.0") by parsing the specifier list and comparing version tuples, and
test it against several fake interpreter versions.

```python
import operator
import re
import tomllib
spec = tomllib.loads(PYPROJECT)["project"]["requires-python"]
ops = {">=": operator.ge, "<=": operator.le, ">": operator.gt, "<": operator.lt, "==": operator.eq, "!=": operator.ne}

def satisfies(version, spec):
    v = tuple(int(x) for x in version.split("."))
    for part in spec.split(","):
        op, target = re.fullmatch(r"\s*(>=|<=|==|!=|>|<)\s*([\d.]+)\s*", part).groups()
        t = tuple(int(x) for x in target.split("."))
        if not ops[op](v[:len(t)], t):
            return False
    return True

print(spec, {v: satisfies(v, spec) for v in ("3.9.18", "3.10.0", "3.12.4", "4.0.0")})
```

Output:

```text
>=3.10,<4.0 {'3.9.18': False, '3.10.0': True, '3.12.4': True, '4.0.0': False}
```

### POET-A03 · Dependency audit

Given a lock file (TOML string) with package versions and a dictionary of vulnerable version ranges, report vulnerable locked packages. Implement
version-range checks with tuples.

```python
import tomllib
lock = tomllib.loads('[[package]]\nname = "urllib3"\nversion = "1.26.5"\n\n[[package]]\nname = "requests"\nversion = "2.32.3"\n\n'
                    '[[package]]\nname = "jinja2"\nversion = "3.1.2"\n')
advisories = {"urllib3": [("1.25.4", "1.26.17", "CVE-2023-43804")], "jinja2": [("0.0.0", "3.1.4", "CVE-2024-34064")]}

def v(s):
    return tuple(int(x) for x in s.split("."))

for pkg in lock["package"]:
    for lo, fixed, cve in advisories.get(pkg["name"], []):
        if v(lo) <= v(pkg["version"]) < v(fixed):
            print(pkg["name"], pkg["version"], cve, "-> upgrade to", fixed)
```

Output:

```text
urllib3 1.26.5 CVE-2023-43804 -> upgrade to 1.26.17
jinja2 3.1.2 CVE-2024-34064 -> upgrade to 3.1.4
```

### POET-A04 · CI pipeline

Write a GitHub Actions job that installs Poetry, caches the venv keyed by `poetry.lock`, installs dependencies without the root package for speed, and runs
ruff + pytest.

```yaml
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with: { python-version: "3.12" }
      - run: pipx install poetry
      - run: poetry config virtualenvs.in-project true
      - uses: actions/cache@v4
        with:
          path: .venv
          key: venv-${{ runner.os }}-${{ hashFiles('poetry.lock') }}
      - run: poetry install --no-root --with dev
      - run: poetry run ruff check .
      - run: poetry run pytest -q
```

### POET-A05 · Lock freshness check

Poetry stores a `content-hash` in `poetry.lock` computed from the relevant pyproject content. Implement a simplified freshness check: hash the sorted
runtime + dev dependency declarations and compare with a stored hash; show it detects a newly added dependency.

```python
import hashlib
import json
import tomllib

def deps_hash(text):
    data = tomllib.loads(text)
    relevant = {"main": sorted(data["project"]["dependencies"]),
                "dev": data["tool"]["poetry"]["group"]["dev"]["dependencies"]}
    return hashlib.sha256(json.dumps(relevant, sort_keys=True).encode()).hexdigest()[:12]

stored = deps_hash(PYPROJECT)
changed = PYPROJECT.replace('"psycopg2-binary (>=2.9,<3.0)",', '"psycopg2-binary (>=2.9,<3.0)",\n    "boto3 (>=1.35,<2.0)",')
print(deps_hash(PYPROJECT) == stored, deps_hash(changed) == stored)
```

Output:

```text
True False
```

### POET-A06 · Monorepo with path dependencies

AmeriMed has `libs/amerimed-common` and `services/billing`. Make billing depend on the local library in editable (develop) mode with Poetry.

```toml
# services/billing/pyproject.toml
[tool.poetry.dependencies]
amerimed-common = { path = "../../libs/amerimed-common", develop = true }

cd services/billing
poetry lock
poetry install
# changes in libs/amerimed-common are visible immediately
```

### POET-A07 · Resolving conflicts

Simulate dependency resolution: given candidate versions per package and constraints from two dependents (`requests` needs `urllib3 >=1.21,<3`,
`botocore` needs `urllib3 >=1.25.4,<2.1`), find the highest urllib3 version satisfying all constraints.

```python
candidates = ["1.26.18", "2.0.7", "2.1.0", "2.2.3"]
constraints = {"requests": ("1.21", "3"), "botocore": ("1.25.4", "2.1")}

def v(s):
    return tuple(int(x) for x in s.split("."))

ok = [c for c in candidates if all(v(lo) <= v(c) < v(hi) for lo, hi in constraints.values())]
print(ok, "chosen:", max(ok, key=v))
```

Output:

```text
['1.26.18', '2.0.7'] chosen: 2.0.7
```

### POET-A08 · Publishing

Publish the package to a private repository and to TestPyPI using API tokens, building first.

```bash
poetry config repositories.amerimed https://pypi.amerimed.example/legacy/
poetry config pypi-token.amerimed $AMERIMED_PYPI_TOKEN
poetry publish --build -r amerimed

poetry config repositories.testpypi https://test.pypi.org/legacy/
poetry config pypi-token.testpypi $TEST_PYPI_TOKEN
poetry publish -r testpypi
```

### POET-A09 · Generating a pyproject

Generate a `pyproject.toml` text programmatically from a Python dict (project metadata + dependencies + dev group) with a minimal TOML writer (strings,
lists, nested tables), then parse it back with `tomllib` to verify it is valid.

```python
import tomllib

def to_toml(data):
    lines = []

    def value(v):
        if isinstance(v, str):
            return '"' + v.replace('"', '\\"') + '"'
        if isinstance(v, list):
            return "[" + ", ".join(value(x) for x in v) + "]"
        return str(v).lower() if isinstance(v, bool) else str(v)

    def table(prefix, d):
        scalars = {k: v for k, v in d.items() if not isinstance(v, dict)}
        if prefix:
            lines.append(f"\n[{prefix}]")
        lines.extend(f"{k} = {value(v)}" for k, v in scalars.items())
        for k, v in d.items():
            if isinstance(v, dict):
                table(f"{prefix}.{k}" if prefix else k, v)

    table("", data)
    return "\n".join(lines).strip() + "\n"

spec = {"project": {"name": "amerimed-reports", "version": "0.1.0", "requires-python": ">=3.11",
                    "dependencies": ["pandas (>=2.2,<3.0)", "jinja2 (>=3.1.4,<4.0)"]},
        "tool": {"poetry": {"group": {"dev": {"dependencies": {"pytest": "^8.3"}}}}},
        "build-system": {"requires": ["poetry-core>=2.0.0,<3.0.0"], "build-backend": "poetry.core.masonry.api"}}
text = to_toml(spec)
print(tomllib.loads(text) == spec)
print(text.splitlines()[:4])
```

Output:

```text
True
['[project]', 'name = "amerimed-reports"', 'version = "0.1.0"', 'requires-python = ">=3.11"']
```

### POET-A10 · Dependency hygiene

List the commands/checks you'd run before a release: show the tree to spot heavy transitive deps, check the lock is in sync, list outdated, and audit.

```bash
poetry show --tree --only main
poetry check --lock            # pyproject and lock are consistent
poetry show --outdated --only main
poetry export -f requirements.txt --without-hashes | pip-audit -r /dev/stdin
```

### POET-A11 · Migrating from requirements.txt

Convert a `requirements.txt` with pinned and ranged requirements into PEP 621 `project.dependencies` strings (Poetry 2 style), skipping comments and
`-r` includes; show the resulting list.

```python
import re
    reqs = """# runtime
requests==2.32.3
pandas>=2.2,<3
psycopg2-binary~=2.9
-r other.txt
boto3
"""
    deps = []
    for line in reqs.splitlines():
        line = line.strip()
        if not line or line.startswith(("#", "-")):
            continue
        m = re.match(r"([A-Za-z0-9_.\-]+)\s*(.*)", line)
        name, spec = m.group(1), m.group(2).replace(" ", "")
        deps.append(f"{name} ({spec})" if spec else name)
    print(deps)
```

Output:

```text
['requests (==2.32.3)', 'pandas (>=2.2,<3)', 'psycopg2-binary (~=2.9)', 'boto3']
```

### POET-A12 · Plugins and self management

Show how to list Poetry's own plugins, add the export plugin, update Poetry itself, and check Poetry's configuration.

```bash
poetry self show plugins
poetry self add poetry-plugin-export
poetry self update
poetry config --list
```

### POET-A13 · Reproducibility check

Two developers report different results. Compare their `poetry.lock` package lists (given as dicts) and the Python versions in use, then write a short
diagnosis of what differs.

```python
dev_a = {"python": "3.12.4", "packages": {"pandas": "2.2.3", "numpy": "2.1.2", "requests": "2.32.3"}}
dev_b = {"python": "3.11.9", "packages": {"pandas": "2.2.3", "numpy": "1.26.4", "requests": "2.32.3"}}
issues = []
if dev_a["python"].rsplit(".", 1)[0] != dev_b["python"].rsplit(".", 1)[0]:
    issues.append(f"different Python minor versions ({dev_a['python']} vs {dev_b['python']})")
for pkg in sorted(dev_a["packages"].keys() | dev_b["packages"].keys()):
    a, b = dev_a["packages"].get(pkg), dev_b["packages"].get(pkg)
    if a != b:
        issues.append(f"{pkg}: {a} vs {b}")
print(issues, "-> run `poetry lock` once, commit poetry.lock, and pin requires-python")
```

Output:

```text
['different Python minor versions (3.12.4 vs 3.11.9)', 'numpy: 2.1.2 vs 1.26.4'] -> run `poetry lock` once, commit poetry.lock, and pin requires-python
```

### POET-A14 · Docker with Poetry

Write a production Dockerfile that uses Poetry only in a build stage to export/install dependencies into a venv, and ships a slim runtime image without
Poetry.

```bash
FROM python:3.12-slim AS build
RUN pip install poetry poetry-plugin-export
WORKDIR /src
COPY pyproject.toml poetry.lock ./
RUN poetry export -f requirements.txt --only main -o requirements.txt \
 && python -m venv /opt/venv && /opt/venv/bin/pip install -r requirements.txt
COPY src ./src
RUN /opt/venv/bin/pip install --no-deps .

FROM python:3.12-slim
COPY --from=build /opt/venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"
CMD ["amerimed-billing"]
```

### POET-A15 · Comparing tools

Build a small comparison table (as printed rows) of pip+venv, Poetry and uv for: lock file, dependency groups, building packages, speed, and when you'd
pick each for AmeriMed projects.

```python
rows = [("feature", "pip + venv", "Poetry", "uv"),
        ("lock file", "pip-tools/freeze", "poetry.lock", "uv.lock"),
        ("dependency groups", "multiple req files", "yes", "yes"),
        ("build/publish", "build + twine", "built in", "built in"),
        ("speed", "baseline", "moderate", "very fast"),
        ("pick when", "simple scripts", "existing Poetry projects", "new projects, CI speed")]
for r in rows:
    print(" | ".join(f"{c:<20}" for c in r))
```

Output:

```text
feature              | pip + venv           | Poetry               | uv                  
lock file            | pip-tools/freeze     | poetry.lock          | uv.lock             
dependency groups    | multiple req files   | yes                  | yes                 
build/publish        | build + twine        | built in             | built in            
speed                | baseline             | moderate             | very fast           
pick when            | simple scripts       | existing Poetry projects | new projects, CI speed
```

## Expert

### POET-E01 · Version constraints (implementing caret and tilde semantics)

Poetry's `^` and `~` constraints confuse people. Implement `to_range(constraint)` returning `(lower_inclusive,
upper_exclusive)` version tuples for: `^1.2.3` (`>=1.2.3,<2.0.0`), `^0.2.3` (`>=0.2.3,<0.3.0`), `^0.0.3`
(`>=0.0.3,<0.0.4`), `~1.2.3` (`>=1.2.3,<1.3.0`), `~1.2` (`>=1.2,<1.3`), `~1` (`>=1,<2`), `1.2.*` and exact `1.2.3`.
Then `allows(constraint, version)` and use it to decide which versions of a package a project can get.

Acceptance checks:

```python
assert to_range("^1.2.3") == ((1, 2, 3), (2, 0, 0)) and to_range("^0.2.3") == ((0, 2, 3), (0, 3, 0))
assert to_range("^0.0.3") == ((0, 0, 3), (0, 0, 4)) and to_range("~1.2") == ((1, 2, 0), (1, 3, 0))
assert to_range("~1") == ((1, 0, 0), (2, 0, 0)) and to_range("1.2.*") == ((1, 2, 0), (1, 3, 0))
versions = ["1.9.0", "2.0.0", "2.1.4", "2.31.0", "3.0.0"]
assert [v for v in versions if allows("^2.1", v)] == ["2.1.4", "2.31.0"]
assert [v for v in versions if allows("~2.1", v)] == ["2.1.4"] and allows("2.0.0", "2.0") and not allows("2.0.0", "2.0.1")
```

```python
def parse(v):
    parts = [int(p) for p in v.split(".")]
    return tuple(parts + [0] * (3 - len(parts)))

def to_range(constraint):
    c = constraint.strip()
    if c.startswith("^"):
        raw = [int(p) for p in c[1:].split(".")]
        low = parse(c[1:])
        # bump the first non-zero part (or the last given part if all are zero)
        idx = next((i for i, p in enumerate(raw) if p != 0), len(raw) - 1)
        upper = list(low[:idx]) + [low[idx] + 1] + [0] * (2 - idx)
        return low, tuple(upper)
    if c.startswith("~"):
        raw = c[1:].split(".")
        low = parse(c[1:])
        idx = 0 if len(raw) == 1 else 1
        upper = list(low[:idx]) + [low[idx] + 1] + [0] * (2 - idx)
        return low, tuple(upper)
    if c.endswith(".*"):
        low = parse(c[:-2])
        n = len(c[:-2].split("."))
        upper = list(low[:n - 1]) + [low[n - 1] + 1] + [0] * (3 - n)
        return low, tuple(upper)
    exact = parse(c)
    return exact, exact[:2] + (exact[2] + 1,)

def allows(constraint, version):
    low, high = to_range(constraint)
    return low <= parse(version) < high

for c in ("^1.2.3", "^0.2.3", "^0.0.3", "~1.2.3", "~1.2", "~1", "1.2.*", "1.2.3"):
    low, high = to_range(c)
    print(f"{c:8} >= {'.'.join(map(str, low))}, < {'.'.join(map(str, high))}")
assert to_range("^1.2.3") == ((1, 2, 3), (2, 0, 0)) and to_range("^0.2.3") == ((0, 2, 3), (0, 3, 0))
assert to_range("^0.0.3") == ((0, 0, 3), (0, 0, 4)) and to_range("~1.2") == ((1, 2, 0), (1, 3, 0))
assert to_range("~1") == ((1, 0, 0), (2, 0, 0)) and to_range("1.2.*") == ((1, 2, 0), (1, 3, 0))
versions = ["1.9.0", "2.0.0", "2.1.4", "2.31.0", "3.0.0"]
assert [v for v in versions if allows("^2.1", v)] == ["2.1.4", "2.31.0"]
assert [v for v in versions if allows("~2.1", v)] == ["2.1.4"] and allows("2.0.0", "2.0")
assert not allows("2.0.0", "2.0.1")
```

Output:

```text
^1.2.3   >= 1.2.3, < 2.0.0
^0.2.3   >= 0.2.3, < 0.3.0
^0.0.3   >= 0.0.3, < 0.0.4
~1.2.3   >= 1.2.3, < 1.3.0
~1.2     >= 1.2.0, < 1.3.0
~1       >= 1.0.0, < 2.0.0
1.2.*    >= 1.2.0, < 1.3.0
1.2.3    >= 1.2.3, < 1.2.4
```

### POET-E02 · The lock file (is poetry.lock in sync with pyproject.toml?)

Read a Poetry `pyproject.toml` and a `poetry.lock` (both TOML, use `tomllib`) and write `lock_status(pyproject, lock)`
that reports: direct dependencies per group (`main`, `dev`), dependencies declared in pyproject but **missing** from the
lock, locked versions that **violate** the pyproject constraint (reuse caret/tilde logic: `^` and `>=` are enough here),
and transitive packages (locked but not declared). If anything is missing or violated, the status is
`"run poetry lock"`. Sample data (write it as two TOML strings `PYPROJECT` and `LOCK`): the pyproject declares
`python = "^3.10"`, `pandas = "^2.1"`, `requests = "^2.31"` and a dev group with `pytest = ">=7.4"`; the lock has
certifi 2024.2.2, numpy 1.26.4, pandas 2.2.1, pytest 8.1.1, requests 2.31.0 and urllib3 2.2.1.

Acceptance checks:

```python
r = lock_status(PYPROJECT, LOCK)
assert r["direct"] == {"main": ["pandas", "requests"], "dev": ["pytest"]}
assert r["missing"] == [] and r["violations"] == [] and r["transitive"] == ["certifi", "numpy", "urllib3"]
assert r["status"] == "ok"
bad = lock_status(PYPROJECT.replace('requests = "^2.31"', 'requests = "^3.0"\nboto3 = "^1.34"'), LOCK)
assert bad["missing"] == ["boto3"] and bad["violations"] == ["requests 2.31.0 does not satisfy ^3.0"]
assert bad["status"] == "run poetry lock"
```

```python
import tomllib

    PYPROJECT = '''[tool.poetry]
name = "amerimed-analytics"
version = "0.3.0"
description = "AmeriMed reporting"
authors = ["AmeriMed Data Team <data@amerimed.example>"]

[tool.poetry.dependencies]
python = "^3.10"
pandas = "^2.1"
requests = "^2.31"

[tool.poetry.group.dev.dependencies]
pytest = ">=7.4"
'''
    LOCK = '''[[package]]
name = "certifi"
version = "2024.2.2"

[[package]]
name = "numpy"
version = "1.26.4"

[[package]]
name = "pandas"
version = "2.2.1"
[package.dependencies]
numpy = ">=1.22.4"

[[package]]
name = "pytest"
version = "8.1.1"

[[package]]
name = "requests"
version = "2.31.0"
[package.dependencies]
certifi = ">=2017.4.17"
urllib3 = ">=1.21.1,<3"

[[package]]
name = "urllib3"
version = "2.2.1"
'''

    def parse(v):
        parts = [int(p) for p in v.split(".")]
        return tuple(parts + [0] * (3 - len(parts)))

    def allows(constraint, version):
        v = parse(version)
        if constraint.startswith(">="):
            return v >= parse(constraint[2:])
        if constraint.startswith("^"):
            low = parse(constraint[1:])
            raw = [int(p) for p in constraint[1:].split(".")]
            idx = next((i for i, p in enumerate(raw) if p != 0), len(raw) - 1)
            high = tuple(list(low[:idx]) + [low[idx] + 1] + [0] * (2 - idx))
            return low <= v < high
        return v == parse(constraint)

    def lock_status(pyproject_text, lock_text):
        poetry = tomllib.loads(pyproject_text)["tool"]["poetry"]
        groups = {"main": {k: v for k, v in poetry["dependencies"].items() if k != "python"}}
        for name, g in poetry.get("group", {}).items():
            groups[name] = g["dependencies"]
        locked = {p["name"]: p["version"] for p in tomllib.loads(lock_text)["package"]}
        declared = {k: v for g in groups.values() for k, v in g.items()}
        missing = sorted(set(declared) - set(locked))
        violations = [f"{k} {locked[k]} does not satisfy {c}" for k, c in sorted(declared.items())
                      if k in locked and not allows(c, locked[k])]
        return {"direct": {g: sorted(d) for g, d in groups.items()}, "missing": missing, "violations": violations,
                "transitive": sorted(set(locked) - set(declared)),
                "status": "run poetry lock" if missing or violations else "ok"}

    r = lock_status(PYPROJECT, LOCK)
    print(r)
    assert r["direct"] == {"main": ["pandas", "requests"], "dev": ["pytest"]}
    assert r["missing"] == [] and r["violations"] == [] and r["transitive"] == ["certifi", "numpy", "urllib3"]
    assert r["status"] == "ok"
    bad = lock_status(PYPROJECT.replace('requests = "^2.31"', 'requests = "^3.0"\nboto3 = "^1.34"'), LOCK)
    print(bad)
    assert bad["missing"] == ["boto3"] and bad["violations"] == ["requests 2.31.0 does not satisfy ^3.0"]
    assert bad["status"] == "run poetry lock"
```

Output:

```text
{'direct': {'main': ['pandas', 'requests'], 'dev': ['pytest']}, 'missing': [], 'violations': [], 'transitive': ['certifi', 'numpy', 'urllib3'], 'status': 'ok'}
{'direct': {'main': ['boto3', 'pandas', 'requests'], 'dev': ['pytest']}, 'missing': ['boto3'], 'violations': ['requests 2.31.0 does not satisfy ^3.0'], 'transitive': ['certifi', 'numpy', 'urllib3'], 'status': 'run poetry lock'}
```

### POET-E03 · Adding dependencies (migrating requirements.txt to pyproject.toml)

Write `migrate(requirements_text, name)` that converts a `requirements.txt` into a Poetry `pyproject.toml` **text**:
`pkg==1.2.3` -> `"1.2.3"`, `pkg>=1.2` -> `">=1.2"`, `pkg~=1.4.2` -> `"~1.4.2"`, `pkg` -> `"*"`, extras
(`requests[socks]>=2`) -> an inline table `{version = ">=2", extras = ["socks"]}`, and lines after a `# dev` comment
go into `[tool.poetry.group.dev.dependencies]`. The output must parse with `tomllib` and keep the requirement order.

Acceptance checks:

```python
import tomllib
REQS = "pandas==2.2.1\nrequests[socks]>=2.31\npytz\nfastavro~=1.9.4\n# dev\npytest>=8\n"
text = migrate(REQS, "amerimed-etl")
cfg = tomllib.loads(text)["tool"]["poetry"]
assert cfg["name"] == "amerimed-etl" and cfg["dependencies"]["python"] == "^3.10"
assert list(cfg["dependencies"]) == ["python", "pandas", "requests", "pytz", "fastavro"]
assert cfg["dependencies"]["requests"] == {"version": ">=2.31", "extras": ["socks"]}
assert cfg["dependencies"]["fastavro"] == "~1.9.4" and cfg["dependencies"]["pytz"] == "*"
assert cfg["group"]["dev"]["dependencies"] == {"pytest": ">=8"}
```

```python
import re
import tomllib

def constraint(op, ver):
    if not op:
        return "*"
    return {"==": ver, ">=": f">={ver}", "~=": f"~{ver}", "<": f"<{ver}"}[op]

def migrate(requirements_text, name, python="^3.10"):
    main, dev, current = [], [], None
    current = main
    for raw in requirements_text.splitlines():
        line = raw.strip()
        if line.lower() == "# dev":
            current = dev
            continue
        line = line.split("#", 1)[0].strip()
        if not line:
            continue
        m = re.fullmatch(r"([A-Za-z0-9_.-]+)(?:\[([^\]]+)\])?\s*(?:(==|>=|~=|<)\s*([\w.]+))?", line)
        value = constraint(m[3], m[4])
        if m[2]:
            extras = ", ".join(f'"{e.strip()}"' for e in m[2].split(","))
            current.append(f'{m[1]} = {{version = "{value}", extras = [{extras}]}}')
        else:
            current.append(f'{m[1]} = "{value}"')
    out = ["[tool.poetry]", f'name = "{name}"', 'version = "0.1.0"', 'description = ""', "authors = []", "",
           "[tool.poetry.dependencies]", f'python = "{python}"', *main]
    if dev:
        out += ["", "[tool.poetry.group.dev.dependencies]", *dev]
    out += ["", "[build-system]", 'requires = ["poetry-core"]', 'build-backend = "poetry.core.masonry.api"']
    return "\n".join(out) + "\n"

REQS = "pandas==2.2.1\nrequests[socks]>=2.31\npytz\nfastavro~=1.9.4\n# dev\npytest>=8\n"
text = migrate(REQS, "amerimed-etl")
print(text)
cfg = tomllib.loads(text)["tool"]["poetry"]
assert cfg["name"] == "amerimed-etl" and cfg["dependencies"]["python"] == "^3.10"
assert list(cfg["dependencies"]) == ["python", "pandas", "requests", "pytz", "fastavro"]
assert cfg["dependencies"]["requests"] == {"version": ">=2.31", "extras": ["socks"]}
assert cfg["dependencies"]["fastavro"] == "~1.9.4" and cfg["dependencies"]["pytz"] == "*"
assert cfg["group"]["dev"]["dependencies"] == {"pytest": ">=8"}
```

Output:

```text
[tool.poetry]
name = "amerimed-etl"
version = "0.1.0"
description = ""
authors = []

[tool.poetry.dependencies]
python = "^3.10"
pandas = "2.2.1"
requests = {version = ">=2.31", extras = ["socks"]}
pytz = "*"
fastavro = "~1.9.4"

[tool.poetry.group.dev.dependencies]
pytest = ">=8"

[build-system]
requires = ["poetry-core"]
build-backend = "poetry.core.masonry.api"
```

### POET-E04 · Dependency groups and trees (poetry show --tree and --why)

From the `poetry.lock` packages and their `[package.dependencies]` tables, build the dependency graph and write:
`tree(root_packages)` that renders a `poetry show --tree` style text tree (children sorted, already-shown packages
marked `(*)` instead of repeating their subtree), `why(package)` returning every path from a direct dependency down to
that package, and `find_cycles()` that detects circular dependencies. Use the lock text below, which contains a cycle.

```python
LOCK_DEPS = {"pandas": ["numpy", "python-dateutil", "pytz"], "python-dateutil": ["six"], "requests": ["urllib3",
             "certifi", "idna"], "botocore": ["urllib3", "jmespath", "python-dateutil"], "boto3": ["botocore",
             "jmespath", "s3transfer"], "s3transfer": ["botocore"], "loop-a": ["loop-b"], "loop-b": ["loop-a"]}
```

Acceptance checks:

```python
t = tree(["boto3", "pandas"]).splitlines()
assert t[0] == "boto3" and t[1] == "├── botocore"
assert "└── botocore (*)" in "\n".join(t)
assert why("six") == [["boto3", "botocore", "python-dateutil", "six"], ["boto3", "s3transfer", "botocore", "python-dateutil", "six"],
                    ["pandas", "python-dateutil", "six"]]
assert find_cycles() == [["loop-a", "loop-b", "loop-a"]]
```

```python
LOCK_DEPS = {"pandas": ["numpy", "python-dateutil", "pytz"], "python-dateutil": ["six"],
             "requests": ["urllib3", "certifi", "idna"], "botocore": ["urllib3", "jmespath", "python-dateutil"],
             "boto3": ["botocore", "jmespath", "s3transfer"], "s3transfer": ["botocore"],
             "loop-a": ["loop-b"], "loop-b": ["loop-a"]}

def tree(roots):
    lines, shown = [], set()

    def walk(pkg, prefix):
        children = sorted(LOCK_DEPS.get(pkg, []))
        for i, child in enumerate(children):
            last = i == len(children) - 1
            repeat = child in shown and LOCK_DEPS.get(child)
            lines.append(prefix + ("└── " if last else "├── ") + child + (" (*)" if repeat else ""))
            if not repeat:
                shown.add(child)
                walk(child, prefix + ("    " if last else "│   "))

    for root in roots:
        lines.append(root)
        shown.add(root)
        walk(root, "")
    return "\n".join(lines)

def why(target, roots=("boto3", "pandas", "requests")):
    paths = []

    def walk(pkg, path):
        if pkg == target:
            paths.append(path)
            return
        for child in sorted(LOCK_DEPS.get(pkg, [])):
            if child not in path:
                walk(child, path + [child])

    for root in roots:
        walk(root, [root])
    return paths

def find_cycles():
    cycles, state = [], {}

    def visit(pkg, stack):
        state[pkg] = "active"
        for child in LOCK_DEPS.get(pkg, []):
            if state.get(child) == "active":
                cycles.append(stack[stack.index(child):] + [child])
            elif child not in state:
                visit(child, stack + [child])
        state[pkg] = "done"

    for pkg in sorted(LOCK_DEPS):
        if pkg not in state:
            visit(pkg, [pkg])
    return cycles

text = tree(["boto3", "pandas"])
print(text)
t = text.splitlines()
assert t[0] == "boto3" and t[1] == "├── botocore"
assert "└── botocore (*)" in text
assert why("six") == [["boto3", "botocore", "python-dateutil", "six"], ["boto3", "s3transfer", "botocore", "python-dateutil", "six"],
                ["pandas", "python-dateutil", "six"]]
assert find_cycles() == [["loop-a", "loop-b", "loop-a"]]
```

Output:

```text
boto3
├── botocore
│   ├── jmespath
│   ├── python-dateutil
│   │   └── six
│   └── urllib3
├── jmespath
└── s3transfer
    └── botocore (*)
pandas
├── numpy
├── python-dateutil (*)
└── pytz
```

### POET-E05 · Versioning (poetry version bump without losing comments)

Implement `bump(pyproject_text, rule)` like `poetry version <rule>` for rules `patch`, `minor`, `major`,
`prerelease` (`1.2.3` -> `1.2.4a0`, `1.2.4a0` -> `1.2.4a1`) and an explicit version string. It must change **only**
the `version = "..."` line inside `[tool.poetry]` (a `version` key in another table, comments and formatting stay
untouched), validate the result with `tomllib`, and return `(old, new, new_text)`. A pre-release bumped with `patch`
becomes the release (`1.2.4a1` -> `1.2.4`).

Acceptance checks:

```python
SRC = '# AmeriMed ETL\n[tool.poetry]\nname = "etl"\nversion = "1.2.3"  # keep me\n\n[tool.other]\nversion = "9.9.9"\n'
assert bump(SRC, "patch")[:2] == ("1.2.3", "1.2.4") and bump(SRC, "minor")[1] == "1.3.0" and bump(SRC, "major")[1] == "2.0.0"
old, new, text = bump(SRC, "prerelease")
assert new == "1.2.4a0" and bump(text, "prerelease")[1] == "1.2.4a1" and bump(bump(text, "prerelease")[2], "patch")[1] == "1.2.4"
assert '# keep me' in text and 'version = "9.9.9"' in text and text.startswith("# AmeriMed ETL")
assert bump(SRC, "3.0.0rc1")[1] == "3.0.0rc1"
```

```python
import re
import tomllib

def next_version(v, rule):
    m = re.fullmatch(r"(\d+)\.(\d+)\.(\d+)(?:(a|b|rc)(\d+))?", v)
    major, minor, patch = int(m[1]), int(m[2]), int(m[3])
    pre = (m[4], int(m[5])) if m[4] else None
    if rule == "major":
        return f"{major + 1}.0.0"
    if rule == "minor":
        return f"{major}.{minor + 1}.0"
    if rule == "patch":
        return f"{major}.{minor}.{patch}" if pre else f"{major}.{minor}.{patch + 1}"
    if rule == "prerelease":
        return f"{major}.{minor}.{patch}{pre[0]}{pre[1] + 1}" if pre else f"{major}.{minor}.{patch + 1}a0"
    if re.fullmatch(r"\d+\.\d+\.\d+((a|b|rc)\d+)?", rule):
        return rule
    raise ValueError(f"unknown rule {rule!r}")

def bump(text, rule):
    lines, section = text.splitlines(keepends=True), None
    for i, line in enumerate(lines):
        header = re.match(r"\s*\[([^\]]+)\]", line)
        if header:
            section = header[1].strip()
            continue
        m = re.match(r'(\s*version\s*=\s*")([^"]+)(".*)', line, re.S)
        if section == "tool.poetry" and m:
            old = m[2]
            new = next_version(old, rule)
            lines[i] = f"{m[1]}{new}{m[3]}"
            new_text = "".join(lines)
            assert tomllib.loads(new_text)["tool"]["poetry"]["version"] == new
            return old, new, new_text
    raise KeyError("no version in [tool.poetry]")

SRC = '# AmeriMed ETL\n[tool.poetry]\nname = "etl"\nversion = "1.2.3"  # keep me\n\n[tool.other]\nversion = "9.9.9"\n'
assert bump(SRC, "patch")[:2] == ("1.2.3", "1.2.4") and bump(SRC, "minor")[1] == "1.3.0"
assert bump(SRC, "major")[1] == "2.0.0"
old, new, text = bump(SRC, "prerelease")
assert new == "1.2.4a0" and bump(text, "prerelease")[1] == "1.2.4a1"
assert bump(bump(text, "prerelease")[2], "patch")[1] == "1.2.4"
assert '# keep me' in text and 'version = "9.9.9"' in text and text.startswith("# AmeriMed ETL")
assert bump(SRC, "3.0.0rc1")[1] == "3.0.0rc1"
print(text)
```

Output:

```text
# AmeriMed ETL
[tool.poetry]
name = "etl"
version = "1.2.4a0"  # keep me

[tool.other]
version = "9.9.9"
```
