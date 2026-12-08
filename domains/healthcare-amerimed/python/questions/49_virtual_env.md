# 49 · Virtual Environments (venv and pip)

[All topics](README.md) · [Practice data](DATA_GUIDE.md) · Study material: [python-libraries/virtual-env](https://github.com/tinitiateprime/python/tree/main/python-libraries/virtual-env)

Subtopics: why virtual environments, creating (`python -m venv`), activating on Windows/macOS/Linux, installing packages with pip, `requirements.txt`, freezing, upgrading, removing environments, and inspecting the active environment from Python. Shell answers show commands for both Windows (PowerShell) and macOS/Linux (bash); Python answers run for real.

Put `amerimed.py` in the same folder as your answer file and start with `from amerimed import *` whenever a question uses PATIENTS, ENCOUNTERS, CLAIMS or the other practice data.

## Beginner

### VENV-B01 · Why venv

In 3 short comment lines explain why each AmeriMed project (billing, analytics) should have its own virtual environment, then print whether the
current Python is running inside a virtual environment (`sys.prefix != sys.base_prefix`).

### VENV-B02 · Create a venv

Write the command to create a virtual environment named `.venv` for the `amerimed-billing` project, on Windows and on macOS/Linux.

### VENV-B03 · Activate

Write the commands to activate `.venv` on Windows PowerShell, Windows cmd and macOS/Linux bash, and how to deactivate it.

### VENV-B04 · Install packages

With the venv active, install `requests` and `pandas`, then show the installed packages.

### VENV-B05 · Specific versions

Install exactly `requests==2.32.3` and a pandas version compatible with 2.2 (`~=2.2`). Explain `==` vs `~=` in comments.

### VENV-B06 · requirements.txt

Save the current environment's packages to `requirements.txt` and install them into a new environment on another machine.

### VENV-B07 · Which Python

From Python, print the path of the running interpreter's folder name (`sys.executable`'s parent folder name), `sys.prefix` type and the Python version
tuple (major, minor).

### VENV-B08 · Upgrade pip

Upgrade pip inside the venv (and explain why `python -m pip` is preferred over plain `pip`).

### VENV-B09 · Uninstall

Uninstall `pandas` from the venv without a confirmation prompt, and show how to check that it is gone.

### VENV-B10 · Remove a venv

Delete the `.venv` folder completely on Windows and on macOS/Linux (a venv is just a folder).

### VENV-B11 · .gitignore

Write the `.gitignore` lines that keep the venv and Python caches out of git, and explain why `requirements.txt` IS committed.

### VENV-B12 · Create a venv from Python

Create a venv from Python with `venv.create("demo_env", with_pip=False)` in a temp folder and list the top-level items it created.

### VENV-B13 · pyvenv.cfg

Read the `pyvenv.cfg` file of a freshly created venv and print its keys (home, include-system-site-packages, version...).

### VENV-B14 · Run without activating

Run a script with the venv's Python WITHOUT activating it (useful in scheduled tasks), on Windows and on macOS/Linux.

### VENV-B15 · Installed version from code

Print the installed version of `requests` and `pandas` from Python with `importlib.metadata.version`, and handle a package that isn't installed.

## Intermediate

### VENV-I01 · Execution policy

On Windows PowerShell, `Activate.ps1` may fail with "running scripts is disabled". Write the safe fix for the current user only.

### VENV-I02 · Separating dev dependencies

Split dependencies into `requirements.txt` (runtime) and `requirements-dev.txt` (pytest, ruff) where the dev file includes the runtime file. Show the
files and the install command for developers.

### VENV-I03 · Freeze parsing

Parse a `pip freeze`-style text into a dict `{package: version}` (ignoring comments, `-e` editable lines and blank lines), and find packages pinned
below a minimum version table.

### VENV-I04 · Compare environments

Compare two `requirements.txt` files (dev laptop vs server) and report packages missing on either side and version mismatches.

### VENV-I05 · Multiple Python versions

Create a venv with a specific Python version (3.12) when several are installed: use the Windows `py` launcher and, on macOS/Linux, the versioned
binary. Verify the version.

### VENV-I06 · Detect missing requirements

Write a check that reads a requirements list and reports which packages are not installed in the current environment (using
`importlib.metadata`). Use `["requests", "pandas", "amerimed-nonexistent"]`.

### VENV-I07 · Installing from a local project

Install your own package (folder `amerimed_tools/` with a `pyproject.toml`) into the venv in editable mode so code changes are picked up without
reinstalling.

### VENV-I08 · Constraints files

Use a constraints file to cap versions of transitive dependencies (e.g. `urllib3<2`) without adding them as direct requirements.

### VENV-I09 · Environment report

Print a short environment report for support tickets: Python version, platform, whether inside a venv, and the versions of a list of key packages.

### VENV-I10 · pip check and outdated

Show the commands to (a) check installed packages have compatible dependencies and (b) list outdated packages.

### VENV-I11 · Site packages location

Print where third-party packages are installed for the current environment (`sysconfig.get_paths()["purelib"]`) and whether `requests` lives there.

### VENV-I12 · Reproducible installs with hashes

Generate a fully pinned requirements file with hashes using pip-tools and install with `--require-hashes` so tampered packages are rejected.

### VENV-I13 · Running a command in another venv

Create a venv with `venv.create(..., with_pip=False)` and run a one-line Python command with ITS interpreter via `subprocess`, printing that
interpreter's `sys.prefix` folder name.

### VENV-I14 · Offline installs

The hospital's production servers have no internet. Download wheels for `requirements.txt` on a connected machine into a `wheelhouse/` folder and install
from it offline on the server.

### VENV-I15 · Private package index

Configure pip to use AmeriMed's private package index (with PyPI as a fallback) via a `pip.ini`/`pip.conf` file and via environment variables, without
putting passwords in the file.

## Advanced

### VENV-A01 · Security audits

Scan the environment for packages with known vulnerabilities using `pip-audit`, fail CI when any are found, and audit a requirements file without
installing it.

### VENV-A02 · Verifying package hashes

Verify a downloaded package file against the `--hash=sha256:...` value in a requirements line (as `pip --require-hashes` does): compute the SHA-256 of a
file in chunks and compare. Simulate with a fake wheel file and a tampered copy.

### VENV-A03 · Automating setup

Write a PowerShell script `setup.ps1` and a bash script `setup.sh` that create `.venv` if missing, upgrade pip, install `requirements-dev.txt` and run
the tests.

### VENV-A04 · Programmatic environment builder

Subclass `venv.EnvBuilder` to create an environment and, in `post_setup`, write a marker file `AMERIMED_ENV.txt` with the creation details. Create one
and read the marker.

### VENV-A05 · Isolated script execution

Show that packages installed in the current environment are NOT visible in a fresh venv created without system site packages: run `import requests`
with the new venv's interpreter and capture the ModuleNotFoundError.

### VENV-A06 · Lock-step deployments

Describe (as commented commands) a safe deployment of the AmeriMed billing service to a server: build a fresh venv next to the old one, install pinned
requirements with hashes, run smoke tests, then switch a symlink/folder and keep the old venv for rollback.

### VENV-A07 · Dependency tree

Build a dependency tree for an installed package (`requests`) from `importlib.metadata.requires`, recursively, ignoring extras/markers, printing it with
indentation (depth limit 2).

### VENV-A08 · Docker vs venv

Write a minimal `Dockerfile` for the AmeriMed billing job that still uses a virtual environment inside the image (multi-stage build), and explain in a
comment why a venv inside Docker is still useful.

### VENV-A09 · Validate pinned requirements

Write a CI check that fails when `requirements.txt` contains unpinned lines (no `==`), duplicates, or packages with known-bad versions from a deny list.
Return a list of problems for a sample file.

### VENV-A10 · uv as a faster alternative

Show the equivalent commands with `uv` (a fast Rust-based tool): create a venv, install requirements, and run a script with a temporary
environment.

### VENV-A11 · Requirements from imports

Find third-party packages a script needs by parsing its imports with `ast` and removing standard-library modules (`sys.stdlib_module_names`). Use a
sample billing script.

### VENV-A12 · Troubleshooting

A teammate runs `python billing_job.py` and gets `ModuleNotFoundError: No module named 'pandas'` although they "installed pandas". Write the
diagnostic commands you'd ask them to run and the most likely fix.

### VENV-A13 · Comparing two environments programmatically

Create two venvs with different system-site-packages settings and compare what each can import (`requests`, `json`), running a probe script with each
interpreter via subprocess.

### VENV-A14 · Pinning Python itself

Pin the Python version for a project in three ways: a `.python-version` file (pyenv/uv), `requires-python` in `pyproject.toml`, and a CI matrix
entry. Show each.

### VENV-A15 · Environment snapshot

Write a function that snapshots the current environment to JSON (python version, platform, list of installed distributions with versions sorted) and a
diff function comparing two snapshots. Compare the real snapshot with a modified copy.

## Expert

Expert questions are job-ready challenges: each one combines several ideas, has traps in the data and ends with **acceptance checks**. Paste the checks under your answer and run it: if every `assert` passes, your answer is correct.

### VENV-E01 · Creating environments (venv.EnvBuilder and proving isolation)

Create a virtual environment **from Python** with `venv.EnvBuilder(with_pip=False)` (fast, no network), find its
interpreter path on both Windows (`Scripts/python.exe`) and POSIX (`bin/python`), and prove isolation by running code
inside it with `subprocess`: `sys.prefix != sys.base_prefix`, `pyvenv.cfg` exists, and a package installed in your
current environment (`requests`) **cannot** be imported there. Also show that running the venv's interpreter directly
works without "activating" it.

Acceptance checks:

```python
from pathlib import Path
info = make_and_probe("envs/clinic")
assert info["in_venv"] and info["cfg_exists"] and not info["has_requests"]
assert Path(info["python"]).exists() and info["prefix"].endswith("clinic")
```

### VENV-E02 · requirements.txt (parsing and auditing against the installed environment)

Write `parse_requirements(text)` that understands comments, blank lines, extras (`requests[socks]`), environment
markers (`; python_version >= "3.10"`, evaluate only `python_version` and `sys_platform` simply), exact pins `==`,
minimums `>=` and `-r other.txt` includes (from a dict of files). Then `audit(reqs)` compares each requirement with
`importlib.metadata.version` and reports `ok`, `missing`, `too_old` or `wrong_pin`. Compare versions numerically
(`"1.10" > "1.9"`).

Acceptance checks:

```python
files = {"requirements.txt": "# app\nrequests[socks]>=2.0\npandas==0.0.1  # wrong on purpose\n-r dev.txt\n"
                             "pywin32>=1; sys_platform == 'never'\n",
         "dev.txt": "pytest>=999\nnot-a-real-package-xyz\n"}
reqs = parse_requirements("requirements.txt", files)
assert [r["name"] for r in reqs] == ["requests", "pandas", "pytest", "not-a-real-package-xyz"]
assert reqs[0]["extras"] == ["socks"]
report = audit(reqs)
assert report == {"requests": "ok", "pandas": "wrong_pin", "pytest": "too_old", "not-a-real-package-xyz": "missing"}
assert vkey("1.10") > vkey("1.9") and vkey("2.0") == vkey("2.0.0")
```

### VENV-E03 · Freezing (a lock file with hashes and a diff between environments)

Without calling `pip`, write `freeze()` that lists every installed distribution as `name==version` (names normalised
per PEP 503: lower-case, runs of `-_.` become `-`), sorted, from `importlib.metadata.distributions()`. Save it as a lock
file whose first line is `# sha256: <hash of the remaining lines>` and write `verify_lock(path)` that detects edits.
Then write `diff_locks(old, new)` returning added, removed and changed packages.

Acceptance checks:

```python
from pathlib import Path
lines = freeze()
assert lines == sorted(lines) and any(l.startswith("requests==") for l in lines)
write_lock("env.lock", lines); assert verify_lock("env.lock")
Path("env.lock").write_text(Path("env.lock").read_text().replace("requests==", "requests==0"))
assert not verify_lock("env.lock")
d = diff_locks(["a==1.0", "b==2.0", "c==1.0"], ["b==2.1", "c==1.0", "d==0.1"])
assert d == {"added": ["d==0.1"], "removed": ["a==1.0"], "changed": ["b: 2.0 -> 2.1"]}
assert normalise("Zope.Interface__x") == "zope-interface-x"
```

### VENV-E04 · Installing packages (a mini 'pip check' for dependency conflicts)

Write `check_requirements(package)` that walks the **dependency tree** of an installed distribution using
`importlib.metadata.requires()`: parse each requirement's name and version specifiers (`>=`, `<`, `==`, `!=`, `~=` and
comma-combined like `>=1.21.1,<3`), skip requirements whose marker contains `extra ==` (optional extras), recursively
check that each dependency is installed and satisfies its specifiers, and return a list of problems plus the set of
packages visited. Run it on `requests`, and write `check_list(requirement_strings)` for a list that includes an unsatisfied pin.

Acceptance checks:

```python
from importlib.metadata import version
problems, visited = check_requirements("requests")
assert problems == [] and {"requests", "urllib3", "idna", "certifi", "charset-normalizer"} <= visited
assert satisfies("2.31.0", ">=2.0,<3") and not satisfies("3.0", ">=2.0,<3") and satisfies("1.4.2", "~=1.4")
assert not satisfies("1.5", "!=1.5") and not satisfies("2.0", "~=1.4")
assert check_list(["requests>=99", "no-such-pkg-xyz"]) == [f"requests {version('requests')} does not satisfy >=99",
                                                           "no-such-pkg-xyz is not installed"]
```

### VENV-E05 · Inspecting the active environment (a diagnostics report for bug tickets)

When a student says "it works on my machine", ask for a diagnostics report. Write `env_report(packages)` returning a
dict with: Python version and implementation, executable, whether a venv is active (compare `sys.prefix` with
`sys.base_prefix`, **not** only the `VIRTUAL_ENV` variable, which is unset when the venv python is run directly),
platform, the `site-packages` folders in use, and the versions of the requested packages (`"not installed"` when
absent). Render it as a Markdown table with `to_markdown(report)`.

Acceptance checks:

```python
import sys
r = env_report(["requests", "pandas", "no-such-pkg-xyz"])
assert r["python"].startswith("3.") and r["packages"]["no-such-pkg-xyz"] == "not installed"
assert r["in_venv"] == (sys.prefix != sys.base_prefix) and r["site_packages"]
md = to_markdown(r)
assert md.splitlines()[0] == "| Item | Value |" and "| requests |" in md
```
