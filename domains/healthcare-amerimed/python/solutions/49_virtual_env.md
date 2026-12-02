# 49 · Virtual Environments (venv and pip) — instructor solutions

[Instructor index](README.md) · [Student questions](../questions/49_virtual_env.md) · Source: [49_virtual_env.py](49_virtual_env.py)

Reference answers only: any answer that produces the same result is acceptable. Output shown is from an actual run against `amerimed.py`.

## Beginner

### VENV-B01 · Why venv

In 3 short comment lines explain why each AmeriMed project (billing, analytics) should have its own virtual environment, then print whether the
current Python is running inside a virtual environment (`sys.prefix != sys.base_prefix`).

```python
import sys
# 1. each project can pin its own library versions (billing may need pandas 2.x, analytics 3.x)
# 2. installing packages never touches the system Python
# 3. the environment can be recreated exactly from requirements.txt on any machine
print("inside a venv:", sys.prefix != sys.base_prefix)
```

Output:

```text
inside a venv: True
```

### VENV-B02 · Create a venv

Write the command to create a virtual environment named `.venv` for the `amerimed-billing` project, on Windows and on macOS/Linux.

```bash
# Windows (PowerShell)
cd amerimed-billing
py -m venv .venv

# macOS / Linux
cd amerimed-billing
python3 -m venv .venv
```

### VENV-B03 · Activate

Write the commands to activate `.venv` on Windows PowerShell, Windows cmd and macOS/Linux bash, and how to deactivate it.

```bash
# Windows PowerShell
.venv\Scripts\Activate.ps1
# Windows cmd
.venv\Scripts\activate.bat
# macOS / Linux
source .venv/bin/activate

# any platform
deactivate
```

### VENV-B04 · Install packages

With the venv active, install `requests` and `pandas`, then show the installed packages.

```bash
python -m pip install requests pandas
python -m pip list
```

### VENV-B05 · Specific versions

Install exactly `requests==2.32.3` and a pandas version compatible with 2.2 (`~=2.2`). Explain `==` vs `~=` in comments.

```bash
python -m pip install "requests==2.32.3"     # exactly this version
python -m pip install "pandas~=2.2"          # >=2.2, <3.0 (compatible release)
```

### VENV-B06 · requirements.txt

Save the current environment's packages to `requirements.txt` and install them into a new environment on another machine.

```bash
# save
python -m pip freeze > requirements.txt

# on the other machine (inside a fresh, activated venv)
python -m pip install -r requirements.txt
```

### VENV-B07 · Which Python

From Python, print the path of the running interpreter's folder name (`sys.executable`'s parent folder name), `sys.prefix` type and the Python version
tuple (major, minor).

```python
import sys
from pathlib import Path
print(Path(sys.executable).parent.name in ("Scripts", "bin"), type(sys.prefix).__name__, sys.version_info[:2] >= (3, 10))
```

Output:

```text
True str True
```

### VENV-B08 · Upgrade pip

Upgrade pip inside the venv (and explain why `python -m pip` is preferred over plain `pip`).

```bash
python -m pip install --upgrade pip
# `python -m pip` guarantees you use the pip that belongs to the active interpreter/venv
```

### VENV-B09 · Uninstall

Uninstall `pandas` from the venv without a confirmation prompt, and show how to check that it is gone.

```bash
python -m pip uninstall -y pandas
python -m pip show pandas   # prints a warning: Package(s) not found
```

### VENV-B10 · Remove a venv

Delete the `.venv` folder completely on Windows and on macOS/Linux (a venv is just a folder).

```bash
# Windows PowerShell
deactivate
Remove-Item -Recurse -Force .venv

# macOS / Linux
deactivate
rm -rf .venv
```

### VENV-B11 · .gitignore

Write the `.gitignore` lines that keep the venv and Python caches out of git, and explain why `requirements.txt` IS committed.

```bash
# .gitignore
.venv/
__pycache__/
*.pyc
# requirements.txt is committed: it lets everyone recreate the same environment
```

### VENV-B12 · Create a venv from Python

Create a venv from Python with `venv.create("demo_env", with_pip=False)` in a temp folder and list the top-level items it created.

```python
import os
import venv
venv.create("demo_env", with_pip=False)
print(sorted(os.listdir("demo_env")))
```

Output:

```text
['Include', 'Lib', 'Scripts', 'pyvenv.cfg']
```

### VENV-B13 · pyvenv.cfg

Read the `pyvenv.cfg` file of a freshly created venv and print its keys (home, include-system-site-packages, version...).

```python
import venv
venv.create("cfg_env", with_pip=False)
keys = [line.split("=")[0].strip() for line in open("cfg_env/pyvenv.cfg") if "=" in line]
print(sorted(keys))
```

Output:

```text
['command', 'executable', 'home', 'include-system-site-packages', 'version']
```

### VENV-B14 · Run without activating

Run a script with the venv's Python WITHOUT activating it (useful in scheduled tasks), on Windows and on macOS/Linux.

```bash
# Windows
.venv\Scripts\python.exe billing_job.py
# macOS / Linux
.venv/bin/python billing_job.py
```

### VENV-B15 · Installed version from code

Print the installed version of `requests` and `pandas` from Python with `importlib.metadata.version`, and handle a package that isn't installed.

```python
from importlib import metadata
for name in ("requests", "pandas", "not-a-real-package"):
    try:
        print(name, metadata.version(name)[:1].isdigit())
    except metadata.PackageNotFoundError:
        print(name, "not installed")
```

Output:

```text
requests True
pandas True
not-a-real-package not installed
```

## Intermediate

### VENV-I01 · Execution policy

On Windows PowerShell, `Activate.ps1` may fail with "running scripts is disabled". Write the safe fix for the current user only.

```bash
Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned
# then
.venv\Scripts\Activate.ps1
```

### VENV-I02 · Separating dev dependencies

Split dependencies into `requirements.txt` (runtime) and `requirements-dev.txt` (pytest, ruff) where the dev file includes the runtime file. Show the
files and the install command for developers.

```bash
# requirements.txt
requests==2.32.3
pandas==2.2.3

# requirements-dev.txt
-r requirements.txt
pytest==8.3.3
ruff==0.6.9

# developers install everything with
python -m pip install -r requirements-dev.txt
```

### VENV-I03 · Freeze parsing

Parse a `pip freeze`-style text into a dict `{package: version}` (ignoring comments, `-e` editable lines and blank lines), and find packages pinned
below a minimum version table.

```python
freeze = """# generated 2024-03-01
requests==2.31.0
pandas==2.2.1
-e git+https://example.com/amerimed/tools.git#egg=amerimed_tools
urllib3==1.26.18

numpy==1.26.4
"""
    pins = dict(line.split("==") for line in freeze.splitlines() if "==" in line and not line.startswith(("#", "-e")))
    minimum = {"requests": (2, 32, 0), "urllib3": (2, 0, 0), "pandas": (2, 2, 0)}
    old = [p for p, v in pins.items() if p in minimum and tuple(int(x) for x in v.split(".")) < minimum[p]]
    print(pins, old)
```

Output:

```text
{'requests': '2.31.0', 'pandas': '2.2.1', 'urllib3': '1.26.18', 'numpy': '1.26.4'} ['requests', 'urllib3']
```

### VENV-I04 · Compare environments

Compare two `requirements.txt` files (dev laptop vs server) and report packages missing on either side and version mismatches.

```python
laptop = "requests==2.32.3\npandas==2.2.3\npytest==8.3.3\n"
server = "requests==2.31.0\npandas==2.2.3\npsycopg2-binary==2.9.9\n"

def parse(text):
    return dict(line.split("==") for line in text.splitlines() if "==" in line)

a, b = parse(laptop), parse(server)
print("only laptop:", sorted(a.keys() - b.keys()), "| only server:", sorted(b.keys() - a.keys()))
print("mismatch:", {p: (a[p], b[p]) for p in a.keys() & b.keys() if a[p] != b[p]})
```

Output:

```text
only laptop: ['pytest'] | only server: ['psycopg2-binary']
mismatch: {'requests': ('2.32.3', '2.31.0')}
```

### VENV-I05 · Multiple Python versions

Create a venv with a specific Python version (3.12) when several are installed: use the Windows `py` launcher and, on macOS/Linux, the versioned
binary. Verify the version.

```bash
# Windows
py -3.12 -m venv .venv312
.venv312\Scripts\python --version

# macOS / Linux
python3.12 -m venv .venv312
.venv312/bin/python --version
```

### VENV-I06 · Detect missing requirements

Write a check that reads a requirements list and reports which packages are not installed in the current environment (using
`importlib.metadata`). Use `["requests", "pandas", "amerimed-nonexistent"]`.

```python
from importlib import metadata

def missing(requirements):
    out = []
    for req in requirements:
        name = req.split("==")[0].split(">=")[0].strip()
        try:
            metadata.version(name)
        except metadata.PackageNotFoundError:
            out.append(name)
    return out

print(missing(["requests", "pandas>=2.0", "amerimed-nonexistent==1.0"]))
```

Output:

```text
['amerimed-nonexistent']
```

### VENV-I07 · Installing from a local project

Install your own package (folder `amerimed_tools/` with a `pyproject.toml`) into the venv in editable mode so code changes are picked up without
reinstalling.

```bash
python -m pip install -e ./amerimed_tools
python -c "import amerimed_tools; print(amerimed_tools.__file__)"   # points to your source folder
```

### VENV-I08 · Constraints files

Use a constraints file to cap versions of transitive dependencies (e.g. `urllib3<2`) without adding them as direct requirements.

```bash
# constraints.txt
urllib3<2

python -m pip install -r requirements.txt -c constraints.txt
```

### VENV-I09 · Environment report

Print a short environment report for support tickets: Python version, platform, whether inside a venv, and the versions of a list of key packages.

```python
import platform
import sys
from importlib import metadata
report = {"python": ".".join(map(str, sys.version_info[:2])), "platform": platform.system() in ("Windows", "Linux", "Darwin"),
          "venv": sys.prefix != sys.base_prefix}
for pkg in ("requests", "pandas", "pytest"):
    try:
        report[pkg] = "installed"
        metadata.version(pkg)
    except metadata.PackageNotFoundError:
        report[pkg] = "missing"
print(report)
```

Output:

```text
{'python': '3.14', 'platform': True, 'venv': True, 'requests': 'installed', 'pandas': 'installed', 'pytest': 'installed'}
```

### VENV-I10 · pip check and outdated

Show the commands to (a) check installed packages have compatible dependencies and (b) list outdated packages.

```bash
python -m pip check
python -m pip list --outdated
```

### VENV-I11 · Site packages location

Print where third-party packages are installed for the current environment (`sysconfig.get_paths()["purelib"]`) and whether `requests` lives there.

```python
import sysconfig
from pathlib import Path
import requests
purelib = Path(sysconfig.get_paths()["purelib"])
print(purelib.name, Path(requests.__file__).resolve().is_relative_to(purelib.resolve()))
```

Output:

```text
site-packages True
```

### VENV-I12 · Reproducible installs with hashes

Generate a fully pinned requirements file with hashes using pip-tools and install with `--require-hashes` so tampered packages are rejected.

```bash
python -m pip install pip-tools
# requirements.in contains only top-level packages: requests, pandas
pip-compile --generate-hashes requirements.in -o requirements.txt
python -m pip install --require-hashes -r requirements.txt
```

### VENV-I13 · Running a command in another venv

Create a venv with `venv.create(..., with_pip=False)` and run a one-line Python command with ITS interpreter via `subprocess`, printing that
interpreter's `sys.prefix` folder name.

```python
import os
import subprocess
import venv
venv.create("job_env", with_pip=False)
exe = os.path.join("job_env", "Scripts" if os.name == "nt" else "bin", "python.exe" if os.name == "nt" else "python")
out = subprocess.run([exe, "-c", "import sys, os; print(os.path.basename(sys.prefix), sys.prefix != sys.base_prefix)"],
                     capture_output=True, text=True)
print(out.stdout.strip())
```

Output:

```text
job_env True
```

### VENV-I14 · Offline installs

The hospital's production servers have no internet. Download wheels for `requirements.txt` on a connected machine into a `wheelhouse/` folder and install
from it offline on the server.

```bash
# connected machine (same OS/Python version as the server)
python -m pip download -r requirements.txt -d wheelhouse

# server (no internet)
python -m pip install --no-index --find-links wheelhouse -r requirements.txt
```

### VENV-I15 · Private package index

Configure pip to use AmeriMed's private package index (with PyPI as a fallback) via a `pip.ini`/`pip.conf` file and via environment variables, without
putting passwords in the file.

```bash
# Windows: %APPDATA%\pip\pip.ini   macOS/Linux: ~/.config/pip/pip.conf
[global]
index-url = https://pypi.amerimed.example/simple
extra-index-url = https://pypi.org/simple

# or per shell session
export PIP_INDEX_URL=https://pypi.amerimed.example/simple      # PowerShell: $env:PIP_INDEX_URL = "..."
# credentials come from a keyring or ~/.netrc, never from the committed config
```

## Advanced

### VENV-A01 · Security audits

Scan the environment for packages with known vulnerabilities using `pip-audit`, fail CI when any are found, and audit a requirements file without
installing it.

```bash
python -m pip install pip-audit
pip-audit                       # audits the active environment, exits non-zero on findings
pip-audit -r requirements.txt   # audits a requirements file
# in CI: run `pip-audit --strict` as a required step
```

### VENV-A02 · Verifying package hashes

Verify a downloaded package file against the `--hash=sha256:...` value in a requirements line (as `pip --require-hashes` does): compute the SHA-256 of a
file in chunks and compare. Simulate with a fake wheel file and a tampered copy.

```python
import hashlib

def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()

open("amerimed_tools-1.0-py3-none-any.whl", "wb").write(b"PK fake wheel contents")
line = f"amerimed-tools==1.0 --hash=sha256:{sha256('amerimed_tools-1.0-py3-none-any.whl')}"
expected = line.split("--hash=sha256:")[1]
print(sha256("amerimed_tools-1.0-py3-none-any.whl") == expected)
open("amerimed_tools-1.0-py3-none-any.whl", "ab").write(b"malware")
print(sha256("amerimed_tools-1.0-py3-none-any.whl") == expected)
```

Output:

```text
True
False
```

### VENV-A03 · Automating setup

Write a PowerShell script `setup.ps1` and a bash script `setup.sh` that create `.venv` if missing, upgrade pip, install `requirements-dev.txt` and run
the tests.

```bash
# setup.ps1
if (-not (Test-Path .venv)) { py -3.12 -m venv .venv }
.venv\Scripts\python -m pip install --upgrade pip
.venv\Scripts\python -m pip install -r requirements-dev.txt
.venv\Scripts\python -m pytest -q

# setup.sh
#!/usr/bin/env bash
set -euo pipefail
[ -d .venv ] || python3.12 -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -r requirements-dev.txt
.venv/bin/python -m pytest -q
```

### VENV-A04 · Programmatic environment builder

Subclass `venv.EnvBuilder` to create an environment and, in `post_setup`, write a marker file `AMERIMED_ENV.txt` with the creation details. Create one
and read the marker.

```python
import os
import venv

class AmeriMedEnvBuilder(venv.EnvBuilder):
    def post_setup(self, context):
        with open(os.path.join(context.env_dir, "AMERIMED_ENV.txt"), "w") as f:
            f.write(f"name={os.path.basename(context.env_dir)}\npython={context.python_exe}\n")

AmeriMedEnvBuilder(with_pip=False).create("billing_env")
print(open("billing_env/AMERIMED_ENV.txt").read().splitlines()[0])
```

Output:

```text
name=billing_env
```

### VENV-A05 · Isolated script execution

Show that packages installed in the current environment are NOT visible in a fresh venv created without system site packages: run `import requests`
with the new venv's interpreter and capture the ModuleNotFoundError.

```python
import os
import subprocess
import venv
venv.create("clean_env", with_pip=False, system_site_packages=False)
exe = os.path.join("clean_env", "Scripts" if os.name == "nt" else "bin", "python.exe" if os.name == "nt" else "python")
out = subprocess.run([exe, "-c", "import requests"], capture_output=True, text=True)
print(out.returncode != 0, "ModuleNotFoundError" in out.stderr)
```

Output:

```text
True True
```

### VENV-A06 · Lock-step deployments

Describe (as commented commands) a safe deployment of the AmeriMed billing service to a server: build a fresh venv next to the old one, install pinned
requirements with hashes, run smoke tests, then switch a symlink/folder and keep the old venv for rollback.

```bash
# on the server (Linux)
python3.12 -m venv /opt/amerimed/venvs/billing-2024-03-01
/opt/amerimed/venvs/billing-2024-03-01/bin/pip install --require-hashes -r requirements.txt
/opt/amerimed/venvs/billing-2024-03-01/bin/python -m pytest tests/smoke -q
ln -sfn /opt/amerimed/venvs/billing-2024-03-01 /opt/amerimed/venvs/current   # atomic switch
systemctl restart amerimed-billing
# rollback: point `current` back to the previous venv folder and restart
```

### VENV-A07 · Dependency tree

Build a dependency tree for an installed package (`requests`) from `importlib.metadata.requires`, recursively, ignoring extras/markers, printing it with
indentation (depth limit 2).

```python
import re
from importlib import metadata

def deps(name):
    try:
        reqs = metadata.requires(name) or []
    except metadata.PackageNotFoundError:
        return []
    return sorted({re.split(r"[ ;<>=!~\[(]", r, maxsplit=1)[0] for r in reqs if "extra ==" not in r})

def show(name, depth=0, seen=None):
    seen = seen or set()
    print("  " * depth + name)
    if depth < 2:
        for d in deps(name):
            if d not in seen:
                seen.add(d)
                show(d, depth + 1, seen)

show("requests")
```

Output:

```text
requests
  certifi
  charset_normalizer
  idna
  urllib3
```

### VENV-A08 · Docker vs venv

Write a minimal `Dockerfile` for the AmeriMed billing job that still uses a virtual environment inside the image (multi-stage build), and explain in a
comment why a venv inside Docker is still useful.

```bash
FROM python:3.12-slim AS build
RUN python -m venv /opt/venv
COPY requirements.txt .
RUN /opt/venv/bin/pip install --no-cache-dir -r requirements.txt

FROM python:3.12-slim
COPY --from=build /opt/venv /opt/venv
COPY . /app
WORKDIR /app
ENV PATH="/opt/venv/bin:$PATH"
CMD ["python", "billing_job.py"]
# the venv keeps app packages separate from OS/python packages and makes copying them between stages trivial
```

### VENV-A09 · Validate pinned requirements

Write a CI check that fails when `requirements.txt` contains unpinned lines (no `==`), duplicates, or packages with known-bad versions from a deny list.
Return a list of problems for a sample file.

```python
text = """requests==2.32.3
pandas>=2.0
urllib3==1.26.5
requests==2.31.0
# comment
pytest
"""
    deny = {("urllib3", "1.26.5"): "CVE-2021-33503"}
    problems, seen = [], {}
    for n, line in enumerate(text.splitlines(), 1):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if "==" not in line:
            problems.append(f"line {n}: not pinned: {line}")
            continue
        name, version = line.split("==")
        if name in seen:
            problems.append(f"line {n}: duplicate {name} (also line {seen[name]})")
        seen[name] = n
        if (name, version) in deny:
            problems.append(f"line {n}: {name} {version} has {deny[(name, version)]}")
    print("\n".join(problems))
```

Output:

```text
line 2: not pinned: pandas>=2.0
line 3: urllib3 1.26.5 has CVE-2021-33503
line 4: duplicate requests (also line 1)
line 6: not pinned: pytest
```

### VENV-A10 · uv as a faster alternative

Show the equivalent commands with `uv` (a fast Rust-based tool): create a venv, install requirements, and run a script with a temporary
environment.

```bash
uv venv .venv
uv pip install -r requirements.txt
uv run --with requests python fetch_claims.py
```

### VENV-A11 · Requirements from imports

Find third-party packages a script needs by parsing its imports with `ast` and removing standard-library modules (`sys.stdlib_module_names`). Use a
sample billing script.

```python
import ast
    import sys
    script = '''import os, json
import requests
from pandas import DataFrame
from datetime import date
import psycopg2.extras
from .local_module import helper
'''
    tree = ast.parse(script)
    names = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names |= {a.name.split(".")[0] for a in node.names}
        elif isinstance(node, ast.ImportFrom) and node.level == 0:
            names.add(node.module.split(".")[0])
    print(sorted(n for n in names if n not in sys.stdlib_module_names))
```

Output:

```text
['pandas', 'psycopg2', 'requests']
```

### VENV-A12 · Troubleshooting

A teammate runs `python billing_job.py` and gets `ModuleNotFoundError: No module named 'pandas'` although they "installed pandas". Write the
diagnostic commands you'd ask them to run and the most likely fix.

```bash
# which interpreter runs the script vs which pip installed pandas?
python -c "import sys; print(sys.executable)"
python -m pip show pandas
where python          # Windows (which python on macOS/Linux)
# likely cause: pandas was installed with a different Python (or outside the venv)
# fix: activate the project venv, then
python -m pip install pandas
```

### VENV-A13 · Comparing two environments programmatically

Create two venvs with different system-site-packages settings and compare what each can import (`requests`, `json`), running a probe script with each
interpreter via subprocess.

```python
import os
import subprocess
import venv

def exe(env):
    return os.path.join(env, "Scripts" if os.name == "nt" else "bin", "python.exe" if os.name == "nt" else "python")

venv.create("iso_env", with_pip=False, system_site_packages=False)
venv.create("sys_env", with_pip=False, system_site_packages=True)
probe = "import importlib.util as u; print([m for m in ('json', 'requests') if u.find_spec(m)])"
for env in ("iso_env", "sys_env"):
    print(env, subprocess.run([exe(env), "-c", probe], capture_output=True, text=True).stdout.strip())
```

Output:

```text
iso_env ['json']
sys_env ['json', 'requests']
```

### VENV-A14 · Pinning Python itself

Pin the Python version for a project in three ways: a `.python-version` file (pyenv/uv), `requires-python` in `pyproject.toml`, and a CI matrix
entry. Show each.

```text
# .python-version
3.12

# pyproject.toml
[project]
requires-python = ">=3.12,<3.13"

# .github/workflows/test.yml (excerpt)
strategy:
  matrix:
    python-version: ["3.12"]
```

### VENV-A15 · Environment snapshot

Write a function that snapshots the current environment to JSON (python version, platform, list of installed distributions with versions sorted) and a
diff function comparing two snapshots. Compare the real snapshot with a modified copy.

```python
import copy
import json
import platform
import sys
from importlib import metadata

def snapshot():
    dists = sorted({(d.metadata["Name"].lower(), d.version) for d in metadata.distributions() if d.metadata["Name"]})
    return {"python": platform.python_version(), "packages": dict(dists)}

def diff(a, b):
    pa, pb = a["packages"], b["packages"]
    return {"added": sorted(pb.keys() - pa.keys()), "removed": sorted(pa.keys() - pb.keys()),
            "changed": sorted(k for k in pa.keys() & pb.keys() if pa[k] != pb[k])}

snap = snapshot()
other = copy.deepcopy(snap)
other["packages"]["requests"] = "0.0.1"
other["packages"]["amerimed-tools"] = "1.0"
other["packages"].pop("pandas", None)
print(len(json.dumps(snap)) > 0, diff(snap, other))
```

Output:

```text
True {'added': ['amerimed-tools'], 'removed': ['pandas'], 'changed': ['requests']}
```
