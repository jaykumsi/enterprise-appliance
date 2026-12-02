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
