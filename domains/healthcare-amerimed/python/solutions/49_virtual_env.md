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

## Expert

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

```python
import json
import os
import subprocess
import venv
from pathlib import Path

def venv_python(env_dir):
    env_dir = Path(env_dir)
    return env_dir / ("Scripts/python.exe" if os.name == "nt" else "bin/python")

def make_and_probe(env_dir):
    venv.EnvBuilder(with_pip=False, clear=True).create(env_dir)
    py = venv_python(env_dir)
    probe = ("import importlib.util, json, sys; print(json.dumps({'prefix': sys.prefix, "
             "'in_venv': sys.prefix != sys.base_prefix, "
             "'has_requests': importlib.util.find_spec('requests') is not None}))")
    out = json.loads(subprocess.run([str(py), "-c", probe], capture_output=True, text=True, check=True).stdout)
    return {**out, "python": str(py), "cfg_exists": (Path(env_dir) / "pyvenv.cfg").exists()}

info = make_and_probe("envs/clinic")
print({k: v for k, v in info.items() if k not in ("python", "prefix")}, Path(info["python"]).name)
assert info["in_venv"] and info["cfg_exists"] and not info["has_requests"]
assert Path(info["python"]).exists() and info["prefix"].endswith("clinic")
```

Output:

```text
{'in_venv': True, 'has_requests': False, 'cfg_exists': True} python.exe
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

```python
import re
import sys
from importlib import metadata

def vkey(v):
    parts = [int(p) for p in re.findall(r"\d+", v.split("+")[0])[:4]]
    while parts and parts[-1] == 0:
        parts.pop()
    return tuple(parts)

def marker_ok(marker):
    if not marker:
        return True
    m = re.fullmatch(r"\s*(python_version|sys_platform)\s*(==|!=|>=|<=|>|<)\s*['\"]([^'\"]+)['\"]\s*", marker)
    if not m:
        return True  # unknown markers: keep the requirement
    var, op, value = m.groups()
    left = vkey(f"{sys.version_info.major}.{sys.version_info.minor}") if var == "python_version" else sys.platform
    right = vkey(value) if var == "python_version" else value
    return {"==": left == right, "!=": left != right, ">=": left >= right, "<=": left <= right,
            ">": left > right, "<": left < right}[op]

def parse_requirements(name, files):
    reqs = []
    for raw in files[name].splitlines():
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue
        if line.startswith("-r "):
            reqs += parse_requirements(line[3:].strip(), files)
            continue
        spec, _, marker = line.partition(";")
        if not marker_ok(marker):
            continue
        m = re.fullmatch(r"([A-Za-z0-9_.-]+)(?:\[([^\]]+)\])?\s*(?:(==|>=)\s*([\w.]+))?", spec.strip())
        reqs.append({"name": m[1], "extras": m[2].split(",") if m[2] else [], "op": m[3], "version": m[4]})
    return reqs

def audit(reqs):
    report = {}
    for r in reqs:
        try:
            have = metadata.version(r["name"])
        except metadata.PackageNotFoundError:
            report[r["name"]] = "missing"
            continue
        if r["op"] == "==" and vkey(have) != vkey(r["version"]):
            report[r["name"]] = "wrong_pin"
        elif r["op"] == ">=" and vkey(have) < vkey(r["version"]):
            report[r["name"]] = "too_old"
        else:
            report[r["name"]] = "ok"
    return report

files = {"requirements.txt": "# app\nrequests[socks]>=2.0\npandas==0.0.1  # wrong on purpose\n-r dev.txt\n"
                             "pywin32>=1; sys_platform == 'never'\n",
         "dev.txt": "pytest>=999\nnot-a-real-package-xyz\n"}
reqs = parse_requirements("requirements.txt", files)
assert [r["name"] for r in reqs] == ["requests", "pandas", "pytest", "not-a-real-package-xyz"]
assert reqs[0]["extras"] == ["socks"]
report = audit(reqs)
print(report)
assert report == {"requests": "ok", "pandas": "wrong_pin", "pytest": "too_old", "not-a-real-package-xyz": "missing"}
assert vkey("1.10") > vkey("1.9") and vkey("2.0") == vkey("2.0.0")
```

Output:

```text
{'requests': 'ok', 'pandas': 'wrong_pin', 'pytest': 'too_old', 'not-a-real-package-xyz': 'missing'}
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

```python
import hashlib
import re
from importlib import metadata
from pathlib import Path

def normalise(name):
    return re.sub(r"[-_.]+", "-", name).lower()

def freeze():
    seen = {}
    for dist in metadata.distributions():
        name = dist.metadata["Name"]
        if name:
            seen[normalise(name)] = dist.version
    return sorted(f"{n}=={v}" for n, v in seen.items())

def write_lock(path, lines):
    body = "\n".join(lines) + "\n"
    Path(path).write_text(f"# sha256: {hashlib.sha256(body.encode()).hexdigest()}\n{body}")

def verify_lock(path):
    first, _, body = Path(path).read_text().partition("\n")
    return first == f"# sha256: {hashlib.sha256(body.encode()).hexdigest()}"

def diff_locks(old, new):
    o = dict(l.split("==") for l in old)
    n = dict(l.split("==") for l in new)
    return {"added": [f"{k}=={n[k]}" for k in sorted(n.keys() - o.keys())],
            "removed": [f"{k}=={o[k]}" for k in sorted(o.keys() - n.keys())],
            "changed": [f"{k}: {o[k]} -> {n[k]}" for k in sorted(o.keys() & n.keys()) if o[k] != n[k]]}

lines = freeze()
print(len(lines), "packages, e.g.", [l for l in lines if l.startswith(("pandas", "requests"))])
assert lines == sorted(lines) and any(l.startswith("requests==") for l in lines)
write_lock("env.lock", lines)
assert verify_lock("env.lock")
Path("env.lock").write_text(Path("env.lock").read_text().replace("requests==", "requests==0"))
assert not verify_lock("env.lock")
d = diff_locks(["a==1.0", "b==2.0", "c==1.0"], ["b==2.1", "c==1.0", "d==0.1"])
assert d == {"added": ["d==0.1"], "removed": ["a==1.0"], "changed": ["b: 2.0 -> 2.1"]}
assert normalise("Zope.Interface__x") == "zope-interface-x"
```

Output:

```text
41 packages, e.g. ['pandas==3.1.2', 'requests==2.34.2']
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

```python
import re
from importlib.metadata import PackageNotFoundError, requires, version

def vkey(v):
    parts = [int(p) for p in re.findall(r"\d+", v.split("+")[0])[:4]]
    while parts and parts[-1] == 0:
        parts.pop()
    return tuple(parts)

def satisfies(have, spec):
    h = vkey(have)
    for clause in filter(None, (c.strip() for c in spec.split(","))):
        op, want = re.fullmatch(r"(~=|==|!=|>=|<=|>|<)\s*([\w.*]+)", clause).groups()
        w = vkey(want)
        if op == "~=":  # compatible release: >= want and same prefix minus the last part
            prefix = vkey(".".join(want.split(".")[:-1]))
            ok = h >= w and h[:len(prefix)] == prefix
        else:
            ok = {"==": h == w, "!=": h != w, ">=": h >= w, "<=": h <= w, ">": h > w, "<": h < w}[op]
        if not ok:
            return False
    return True

def parse(req):
    spec, _, marker = req.partition(";")
    m = re.fullmatch(r"\s*([A-Za-z0-9_.-]+)\s*(?:\[[^\]]*\])?\s*\(?([^)]*)\)?\s*", spec)
    return re.sub(r"[-_.]+", "-", m[1]).lower(), m[2].strip(), marker

def check_requirements(package, visited=None, problems=None):
    visited = set() if visited is None else visited
    problems = [] if problems is None else problems
    name = re.sub(r"[-_.]+", "-", package).lower()
    if name in visited:
        return problems, visited
    visited.add(name)
    for req in requires(package) or []:
        dep, spec, marker = parse(req)
        if "extra ==" in marker:
            continue
        try:
            have = version(dep)
        except PackageNotFoundError:
            problems.append(f"{name} needs {dep}, which is not installed")
            continue
        if spec and not satisfies(have, spec):
            problems.append(f"{name} needs {dep}{spec}, found {have}")
        check_requirements(dep, visited, problems)
    return problems, visited

def check_list(reqs):
    out = []
    for req in reqs:
        dep, spec, _ = parse(req)
        try:
            have = version(dep)
        except PackageNotFoundError:
            out.append(f"{dep} is not installed")
            continue
        if spec and not satisfies(have, spec):
            out.append(f"{dep} {have} does not satisfy {spec}")
    return out

problems, visited = check_requirements("requests")
print(problems, sorted(visited))
assert problems == [] and {"requests", "urllib3", "idna", "certifi", "charset-normalizer"} <= visited
assert satisfies("2.31.0", ">=2.0,<3") and not satisfies("3.0", ">=2.0,<3") and satisfies("1.4.2", "~=1.4")
assert not satisfies("1.5", "!=1.5") and not satisfies("2.0", "~=1.4")
assert check_list(["requests>=99", "no-such-pkg-xyz"]) == [f"requests {version('requests')} does not satisfy >=99",
                                                           "no-such-pkg-xyz is not installed"]
```

Output:

```text
[] ['certifi', 'charset-normalizer', 'idna', 'requests', 'urllib3']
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

```python
import platform
import site
import sys
from importlib.metadata import PackageNotFoundError, version

def env_report(packages):
    pkgs = {}
    for p in packages:
        try:
            pkgs[p] = version(p)
        except PackageNotFoundError:
            pkgs[p] = "not installed"
    return {"python": platform.python_version(), "implementation": platform.python_implementation(),
            "executable": sys.executable, "in_venv": sys.prefix != sys.base_prefix,
            "platform": platform.platform(terse=True),
            "site_packages": [p for p in site.getsitepackages() if "site-packages" in p],
            "packages": pkgs}

def to_markdown(report):
    rows = [(k, v) for k, v in report.items() if k not in ("packages", "executable", "site_packages")]
    rows += [(name, v) for name, v in report["packages"].items()]
    return "\n".join(["| Item | Value |", "|---|---|"] + [f"| {k} | {v} |" for k, v in rows])

r = env_report(["requests", "pandas", "no-such-pkg-xyz"])
print(to_markdown(r))
assert r["python"].startswith("3.") and r["packages"]["no-such-pkg-xyz"] == "not installed"
assert r["in_venv"] == (sys.prefix != sys.base_prefix) and r["site_packages"]
md = to_markdown(r)
assert md.splitlines()[0] == "| Item | Value |" and "| requests |" in md
```

Output:

```text
| Item | Value |
|---|---|
| python | 3.14.7 |
| implementation | CPython |
| in_venv | True |
| platform | Windows-11 |
| requests | 2.34.2 |
| pandas | 3.1.2 |
| no-such-pkg-xyz | not installed |
```
