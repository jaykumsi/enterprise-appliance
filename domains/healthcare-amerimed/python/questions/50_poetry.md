# 50 · Poetry (Dependency Management and Packaging)

[All topics](README.md) · [Practice data](DATA_GUIDE.md) · Study material: [python-libraries/poetry](https://github.com/tinitiateprime/python/tree/main/python-libraries/poetry)

Subtopics: installing Poetry, creating projects (`poetry new`, `poetry init`), `pyproject.toml`, adding/removing dependencies and dependency groups, the lock file, virtual environments managed by Poetry, running commands, scripts/entry points, building and publishing, and version constraints. Command answers are shown as shell; Python answers analyse `pyproject.toml`/`poetry.lock` files with `tomllib` and run for real.

Python questions use this `pyproject.toml`:

```toml
[project]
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
```

Put `amerimed.py` in the same folder as your answer file and start with `from amerimed import *` whenever a question uses PATIENTS, ENCOUNTERS, CLAIMS or the other practice data.

## Beginner

### POET-B01 · Install Poetry

Install Poetry with the recommended tool (`pipx`) and check the version.

### POET-B02 · New project

Create a new project `amerimed-billing` with a `src` layout and show the folder structure Poetry creates.

### POET-B03 · Init in an existing folder

Turn an existing folder of scripts into a Poetry project interactively and non-interactively.

### POET-B04 · Add dependencies

Add `requests` and `pandas` as runtime dependencies, then `pytest` to the dev group.

### POET-B05 · Install

Install all dependencies from the lock file (creating the venv if needed), and install without dev dependencies for production.

### POET-B06 · Run commands

Run a script and the test suite inside Poetry's environment without activating it.

### POET-B07 · Read pyproject.toml

Read `pyproject.toml` with `tomllib` (binary mode) and print the project name, version and Python requirement.

### POET-B08 · List dependencies

Print the runtime dependencies (`project.dependencies`) and the dev group dependencies from `pyproject.toml`.

### POET-B09 · Remove a dependency

Remove `psycopg2-binary` and check it is gone from `pyproject.toml` and the environment.

### POET-B10 · Show packages

List installed packages, show the dependency tree, and show details of `requests`.

### POET-B11 · The lock file

Explain (in comments) what `poetry.lock` is for, whether to commit it, and the command that refreshes it after editing `pyproject.toml` by hand.

### POET-B12 · Entry points

Print the console scripts declared under `[project.scripts]` and split the target into module and function.

### POET-B13 · Environment info

Show information about the virtual environment Poetry uses for this project and get the path of its Python.

### POET-B14 · Version bump

Bump the project version (patch, minor) with Poetry and show the new version.

### POET-B15 · Validate pyproject

Write a small Python check that `pyproject.toml` has the required `[project]` keys (name, version, requires-python) and a `[build-system]` table.

## Intermediate

### POET-I01 · Version constraints

Explain caret/tilde/range constraints by computing, for each constraint, whether sample versions satisfy it. Implement checks for `^2.2` (>=2.2,<3.0),
`~2.2` (>=2.2,<2.3) and `>=2.32,<3.0` with tuple comparisons.

### POET-I02 · Dependency groups

Create a `docs` group (mkdocs) and a `test` group (pytest, pytest-cov), install only main + test in CI, and add an optional group that isn't installed by
default.

### POET-I03 · Parsing poetry.lock

Parse a small `poetry.lock` (TOML with `[[package]]` tables) and print each package name/version and which packages depend on `urllib3`.

### POET-I04 · Exporting requirements

Export a `requirements.txt` from the lock file (for tools that don't use Poetry), with and without hashes. (Needs the export plugin in Poetry 2.)

### POET-I05 · In-project virtualenv

Configure Poetry to create the venv inside the project folder (`.venv`) so IDEs find it, for this project only.

### POET-I06 · Using a specific Python

Tell Poetry to use Python 3.12 for this project's environment and list the environments.

### POET-I07 · Comparing pyproject and lock

Check that every runtime dependency declared in `pyproject.toml` appears in the lock file (simulated lock as a dict); report missing ones (a sign you
need `poetry lock`).

### POET-I08 · Updating dependencies

Update all dependencies within their constraints, update only `requests`, and preview updates without changing anything.

### POET-I09 · Package source layout

Create the `src/amerimed_billing/` package with `__init__.py` (exposing `__version__` read from `importlib.metadata` with a fallback) and `cli.py`
(`main()`), then import and call it to verify the layout works.

### POET-I10 · Build

Build the source distribution and wheel and list the files produced.

### POET-I11 · Inspecting a wheel

A wheel is a zip file. Build a tiny wheel-like zip with `amerimed_billing/__init__.py` and a `*.dist-info/METADATA` file, then list its contents and
read Name/Version from METADATA with `email.parser`.

### POET-I12 · Private repositories

Add AmeriMed's private package repository as a source for one dependency, and configure credentials via environment variables (not in files).

### POET-I13 · Bumping versions in code

Implement `bump(version, part)` for semantic versions (`major`/`minor`/`patch`) like `poetry version`, and rewrite the version in pyproject.toml text.

### POET-I14 · Scripts

Add a console script `amerimed-billing` pointing at `amerimed_billing.cli:main`, install the project, and run the command.

### POET-I15 · Optional extras

Declare optional extras in `pyproject.toml` (`[project.optional-dependencies]`: `postgres = ["psycopg2-binary"]`, `aws = ["boto3"]`), parse them with
tomllib and print the pip install commands users would run for each extra.

## Advanced

### POET-A01 · Version from git tags

Use dynamic versioning so the package version comes from git tags (e.g. `v0.4.0`) instead of editing `pyproject.toml`, with the
`poetry-dynamic-versioning` plugin.

### POET-A02 · Checking requires-python

Implement a check that the running Python satisfies `requires-python` (">=3.10,<4.0") by parsing the specifier list and comparing version tuples, and
test it against several fake interpreter versions.

### POET-A03 · Dependency audit

Given a lock file (TOML string) with package versions and a dictionary of vulnerable version ranges, report vulnerable locked packages. Implement
version-range checks with tuples.

### POET-A04 · CI pipeline

Write a GitHub Actions job that installs Poetry, caches the venv keyed by `poetry.lock`, installs dependencies without the root package for speed, and runs
ruff + pytest.

### POET-A05 · Lock freshness check

Poetry stores a `content-hash` in `poetry.lock` computed from the relevant pyproject content. Implement a simplified freshness check: hash the sorted
runtime + dev dependency declarations and compare with a stored hash; show it detects a newly added dependency.

### POET-A06 · Monorepo with path dependencies

AmeriMed has `libs/amerimed-common` and `services/billing`. Make billing depend on the local library in editable (develop) mode with Poetry.

### POET-A07 · Resolving conflicts

Simulate dependency resolution: given candidate versions per package and constraints from two dependents (`requests` needs `urllib3 >=1.21,<3`,
`botocore` needs `urllib3 >=1.25.4,<2.1`), find the highest urllib3 version satisfying all constraints.

### POET-A08 · Publishing

Publish the package to a private repository and to TestPyPI using API tokens, building first.

### POET-A09 · Generating a pyproject

Generate a `pyproject.toml` text programmatically from a Python dict (project metadata + dependencies + dev group) with a minimal TOML writer (strings,
lists, nested tables), then parse it back with `tomllib` to verify it is valid.

### POET-A10 · Dependency hygiene

List the commands/checks you'd run before a release: show the tree to spot heavy transitive deps, check the lock is in sync, list outdated, and audit.

### POET-A11 · Migrating from requirements.txt

Convert a `requirements.txt` with pinned and ranged requirements into PEP 621 `project.dependencies` strings (Poetry 2 style), skipping comments and
`-r` includes; show the resulting list.

### POET-A12 · Plugins and self management

Show how to list Poetry's own plugins, add the export plugin, update Poetry itself, and check Poetry's configuration.

### POET-A13 · Reproducibility check

Two developers report different results. Compare their `poetry.lock` package lists (given as dicts) and the Python versions in use, then write a short
diagnosis of what differs.

### POET-A14 · Docker with Poetry

Write a production Dockerfile that uses Poetry only in a build stage to export/install dependencies into a venv, and ships a slim runtime image without
Poetry.

### POET-A15 · Comparing tools

Build a small comparison table (as printed rows) of pip+venv, Poetry and uv for: lock file, dependency groups, building packages, speed, and when you'd
pick each for AmeriMed projects.

## Expert

Expert questions are job-ready challenges: each one combines several ideas, has traps in the data and ends with **acceptance checks**. Paste the checks under your answer and run it: if every `assert` passes, your answer is correct.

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
