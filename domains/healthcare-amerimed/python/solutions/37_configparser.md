# 37 · configparser (INI files) — instructor solutions

[Instructor index](README.md) · [Student questions](../questions/37_configparser.md) · Source: [37_configparser.py](37_configparser.py)

Reference answers only: any answer that produces the same result is acceptable. Output shown is from an actual run against `amerimed.py`.

## Helpers used in these answers

Some answers call these small helpers (sample files, setup). Define them first when running an answer on its own.

```python
SAMPLE_INI = """[DEFAULT]
hospital = AmeriMed Healthcare
timezone = America/Chicago

[database]
host = localhost
port = 5432
name = amerimed
user = app_user

[er]
wait_limit_minutes = 45
beds = 20
divert_when_full = yes

[billing]
tax_rate = 0.0825
currency = USD
"""


def _sample(path="amerimed.ini"):
    with open(path, "w") as f:
        f.write(SAMPLE_INI)
    return path
```

## Beginner

### CFG-B01 · Read config file

Read `amerimed.ini` with `ConfigParser().read(...)` and print the list of sections.

```python
import configparser
cfg = configparser.ConfigParser()
cfg.read(_sample())
print(cfg.sections())
```

Output:

```text
['database', 'er', 'billing']
```

### CFG-B02 · Read config file

Print the database `host` and `port` using `cfg["database"]["host"]` and `cfg.get("database", "port")`.

```python
import configparser
cfg = configparser.ConfigParser()
cfg.read(_sample())
print(cfg["database"]["host"], cfg.get("database", "port"))
```

Output:

```text
localhost 5432
```

### CFG-B03 · Typed getters

Read `port` as int, `tax_rate` as float and `divert_when_full` as bool with `getint`, `getfloat` and `getboolean`.

```python
import configparser
cfg = configparser.ConfigParser()
cfg.read(_sample())
print(cfg.getint("database", "port"), cfg.getfloat("billing", "tax_rate"), cfg.getboolean("er", "divert_when_full"))
```

Output:

```text
5432 0.0825 True
```

### CFG-B04 · DEFAULT section

Show that `hospital` from `[DEFAULT]` is available in every section (`cfg["er"]["hospital"]`).

```python
import configparser
cfg = configparser.ConfigParser()
cfg.read(_sample())
print(cfg["er"]["hospital"], cfg["billing"]["timezone"])
```

Output:

```text
AmeriMed Healthcare America/Chicago
```

### CFG-B05 · Options

List all options of the `[er]` section with `cfg.options("er")` (note: DEFAULT keys are included) and the items with `cfg.items("er")`.

```python
import configparser
cfg = configparser.ConfigParser()
cfg.read(_sample())
print(cfg.options("er"))
print(dict(cfg.items("er")))
```

Output:

```text
['wait_limit_minutes', 'beds', 'divert_when_full', 'hospital', 'timezone']
{'hospital': 'AmeriMed Healthcare', 'timezone': 'America/Chicago', 'wait_limit_minutes': '45', 'beds': '20', 'divert_when_full': 'yes'}
```

### CFG-B06 · Fallbacks

Read a missing option `cfg.get("er", "max_wait", fallback="60")` and a missing section with fallback, without errors.

```python
import configparser
cfg = configparser.ConfigParser()
cfg.read(_sample())
print(cfg.get("er", "max_wait", fallback="60"), cfg.get("pharmacy", "hours", fallback="24/7"))
```

Output:

```text
60 24/7
```

### CFG-B07 · Missing keys

Catch `configparser.NoOptionError` and `NoSectionError` when reading missing values without fallback.

```python
import configparser
cfg = configparser.ConfigParser()
cfg.read(_sample())
for sec, opt in (("er", "max_wait"), ("pharmacy", "hours")):
    try:
        cfg.get(sec, opt)
    except (configparser.NoOptionError, configparser.NoSectionError) as e:
        print(type(e).__name__, "-", e)
```

Output:

```text
NoOptionError - No option 'max_wait' in section: 'er'
NoSectionError - No section: 'pharmacy'
```

### CFG-B08 · Write config file

Create a new config with sections `[icu]` (beds=12) and `[lab]` (open=07:00, close=19:00) and write it to `wards.ini`. Print the file.

```python
import configparser
cfg = configparser.ConfigParser()
cfg["icu"] = {"beds": "12"}
cfg["lab"] = {"open": "07:00", "close": "19:00"}
with open("wards.ini", "w") as f:
    cfg.write(f)
print(open("wards.ini").read().strip())
```

Output:

```text
[icu]
beds = 12

[lab]
open = 07:00
close = 19:00
```

### CFG-B09 · Modify config

Change the ER bed count to 24, add a new option `triage_nurses = 3`, and save the file. Re-read to confirm.

```python
import configparser
cfg = configparser.ConfigParser()
cfg.read(_sample())
cfg.set("er", "beds", "24")
cfg["er"]["triage_nurses"] = "3"
with open("amerimed.ini", "w") as f:
    cfg.write(f)
check = configparser.ConfigParser()
check.read("amerimed.ini")
print(check["er"]["beds"], check["er"]["triage_nurses"])
```

Output:

```text
24 3
```

### CFG-B10 · Sections

Check `has_section("billing")`, `has_option("er", "beds")`, add a section `[pharmacy]` and remove `[billing]`.

```python
import configparser
cfg = configparser.ConfigParser()
cfg.read(_sample())
print(cfg.has_section("billing"), cfg.has_option("er", "beds"))
cfg.add_section("pharmacy")
cfg.remove_section("billing")
print(cfg.sections())
```

Output:

```text
True True
['database', 'er', 'pharmacy']
```

### CFG-B11 · Values are strings

Show that values are always stored as strings: set `cfg["er"]["beds"] = "30"` works but `cfg.set("er", "beds", 30)` raises TypeError.

```python
import configparser
cfg = configparser.ConfigParser()
cfg.read(_sample())
cfg["er"]["beds"] = "30"
try:
    cfg.set("er", "beds", 30)
except TypeError as e:
    print("TypeError:", e)
print(type(cfg["er"]["beds"]).__name__)
```

Output:

```text
TypeError: option values must be strings
str
```

### CFG-B12 · Booleans

Show which strings `getboolean` accepts: `yes/no`, `true/false`, `on/off`, `1/0`, and catch the ValueError for `maybe`.

```python
import configparser
cfg = configparser.ConfigParser()
cfg["flags"] = {v: v for v in ("yes", "no", "true", "OFF", "1", "maybe")}
for key in cfg["flags"]:
    try:
        print(key, cfg.getboolean("flags", key))
    except ValueError as e:
        print(key, "ValueError")
```

Output:

```text
yes True
no False
true True
off False
1 True
maybe ValueError
```

### CFG-B13 · Read from string

Read configuration from a string with `read_string` and print a value.

```python
import configparser
cfg = configparser.ConfigParser()
cfg.read_string("[portal]\nurl = https://portal.amerimed.example\nsession_minutes = 15\n")
print(cfg["portal"]["url"], cfg.getint("portal", "session_minutes"))
```

Output:

```text
https://portal.amerimed.example 15
```

### CFG-B14 · Missing file

`cfg.read()` silently ignores missing files. Show that it returns the list of files actually read, and detect the missing one.

```python
import configparser
cfg = configparser.ConfigParser()
read = cfg.read([_sample(), "missing.ini"])
print(read, "missing.ini" not in read)
```

Output:

```text
['amerimed.ini'] True
```

### CFG-B15 · Case sensitivity

Option names are case-insensitive by default. Show `cfg["database"]["HOST"]` works, and that written keys are lower-cased.

```python
import configparser
cfg = configparser.ConfigParser()
cfg.read(_sample())
cfg["database"]["Timeout"] = "30"
print(cfg["database"]["HOST"], "timeout" in cfg["database"], list(cfg["database"])[-1])
```

Output:

```text
localhost True timezone
```

## Intermediate

### CFG-I01 · Basic interpolation

Use `%(name)s` interpolation: `[paths]` with `base = /data/amerimed`, `exports = %(base)s/exports`, `reports = %(exports)s/reports`. Print
the resolved reports path and the raw value with `raw=True`.

```python
import configparser
cfg = configparser.ConfigParser()
cfg.read_string("[paths]\nbase = /data/amerimed\nexports = %(base)s/exports\nreports = %(exports)s/reports\n")
print(cfg["paths"]["reports"], cfg.get("paths", "reports", raw=True))
```

Output:

```text
/data/amerimed/exports/reports %(exports)s/reports
```

### CFG-I02 · Extended interpolation

Use `ExtendedInterpolation` to reference values from other sections: `${database:host}` in a `[urls]` section.

```python
import configparser
cfg = configparser.ConfigParser(interpolation=configparser.ExtendedInterpolation())
cfg.read_string(SAMPLE_INI + "\n[urls]\ndsn = postgresql://${database:user}@${database:host}:${database:port}/${database:name}\n")
print(cfg["urls"]["dsn"])
```

Output:

```text
postgresql://app_user@localhost:5432/amerimed
```

### CFG-I03 · Literal percent signs

A value contains `%` (e.g. `discount = 10%`). Show the interpolation error and fix it with `%%` or `interpolation=None`.

```python
import configparser
cfg = configparser.ConfigParser()
cfg.read_string("[billing]\ndiscount = 10%\nescaped = 10%%\n")
try:
    cfg["billing"]["discount"]
except configparser.InterpolationSyntaxError as e:
    print("InterpolationSyntaxError")
print(cfg["billing"]["escaped"])
raw = configparser.ConfigParser(interpolation=None)
raw.read_string("[billing]\ndiscount = 10%\n")
print(raw["billing"]["discount"])
```

Output:

```text
InterpolationSyntaxError
10%
10%
```

### CFG-I04 · Config to typed dataclass

Load the `[er]` section into a dataclass `ErSettings(wait_limit_minutes: int, beds: int, divert_when_full: bool)` with proper types.

```python
import configparser
from dataclasses import dataclass

@dataclass
class ErSettings:
    wait_limit_minutes: int
    beds: int
    divert_when_full: bool

cfg = configparser.ConfigParser()
cfg.read(_sample())
s = cfg["er"]
print(ErSettings(s.getint("wait_limit_minutes"), s.getint("beds"), s.getboolean("divert_when_full")))
```

Output:

```text
_.<locals>.ErSettings(wait_limit_minutes=45, beds=20, divert_when_full=True)
```

### CFG-I05 · Layered configs

Read a base config and a site override (`austin.ini` with `[er] beds = 32`) in one `read([...])` call — later files override earlier ones.

```python
import configparser
with open("austin.ini", "w") as f:
    f.write("[er]\nbeds = 32\n[database]\nhost = db.austin.amerimed.local\n")
cfg = configparser.ConfigParser()
cfg.read([_sample(), "austin.ini"])
print(cfg["er"]["beds"], cfg["er"]["wait_limit_minutes"], cfg["database"]["host"])
```

Output:

```text
32 45 db.austin.amerimed.local
```

### CFG-I06 · Environment overrides

Override config values from environment variables named `AMERIMED_<SECTION>_<OPTION>` (e.g. `AMERIMED_DATABASE_HOST`). Apply overrides after
reading the file.

```python
import configparser
import os
os.environ["AMERIMED_DATABASE_HOST"] = "prod-db.internal"
os.environ["AMERIMED_ER_BEDS"] = "40"
cfg = configparser.ConfigParser()
cfg.read(_sample())
for key, value in os.environ.items():
    if key.startswith("AMERIMED_"):
        _, section, option = key.lower().split("_", 2)
        if cfg.has_section(section):
            cfg.set(section, option, value)
print(cfg["database"]["host"], cfg["er"]["beds"])
del os.environ["AMERIMED_DATABASE_HOST"], os.environ["AMERIMED_ER_BEDS"]
```

Output:

```text
prod-db.internal 40
```

### CFG-I07 · Config to dict

Convert the whole config into a nested dict `{section: {option: value}}` (excluding DEFAULT keys from each section) for JSON logging.

```python
import configparser
import json
cfg = configparser.ConfigParser()
cfg.read(_sample())
defaults = set(cfg.defaults())
print(json.dumps({s: {k: v for k, v in cfg[s].items() if k not in defaults} for s in cfg.sections()}))
```

Output:

```text
{"database": {"host": "localhost", "port": "5432", "name": "amerimed", "user": "app_user"}, "er": {"wait_limit_minutes": "45", "beds": "20", "divert_when_full": "yes"}, "billing": {"tax_rate": "0.0825", "currency": "USD"}}
```

### CFG-I08 · Validation

Validate required settings: each section must contain listed keys, and ports must be 1-65535. Report all problems instead of failing on the
first.

```python
import configparser
cfg = configparser.ConfigParser()
cfg.read_string("[database]\nhost = localhost\nport = 99999\n[er]\nbeds = twenty\n")
required = {"database": ["host", "port", "name"], "er": ["beds", "wait_limit_minutes"], "billing": ["currency"]}
problems = []
for section, keys in required.items():
    if not cfg.has_section(section):
        problems.append(f"missing section [{section}]")
        continue
    problems += [f"[{section}] missing {k}" for k in keys if not cfg.has_option(section, k)]
try:
    if not 1 <= cfg.getint("database", "port") <= 65535:
        problems.append("[database] port out of range")
except ValueError:
    problems.append("[database] port not a number")
try:
    cfg.getint("er", "beds")
except ValueError:
    problems.append("[er] beds not a number")
print(problems)
```

Output:

```text
['[database] missing name', '[er] missing wait_limit_minutes', 'missing section [billing]', '[database] port out of range', '[er] beds not a number']
```

### CFG-I09 · Custom converters

Register custom converters with `ConfigParser(converters={"list": ..., "time": ...})` so you can call `cfg.getlist("lab", "tests")` and
`cfg.gettime("lab", "open")`.

```python
import configparser
from datetime import time
cfg = configparser.ConfigParser(converters={"list": lambda v: [x.strip() for x in v.split(",")],
                                            "time": time.fromisoformat})
cfg.read_string("[lab]\ntests = CBC, A1C, Lipid Panel\nopen = 07:00\n")
print(cfg.getlist("lab", "tests"), cfg.gettime("lab", "open"))
```

Output:

```text
['CBC', 'A1C', 'Lipid Panel'] 07:00:00
```

### CFG-I10 · Comments and formatting

Read a config with `#` and `;` comments and inline comments (`inline_comment_prefixes=("#",)`), and show the inline comment is stripped.

```python
import configparser
text = "# AmeriMed config\n[er]\n; ER settings\nbeds = 20  # updated March\n"
plain = configparser.ConfigParser()
plain.read_string(text)
inline = configparser.ConfigParser(inline_comment_prefixes=("#",))
inline.read_string(text)
print(repr(plain["er"]["beds"]), repr(inline["er"]["beds"]))
```

Output:

```text
'20  # updated March' '20'
```

### CFG-I11 · Preserving case

Preserve option-name case (e.g. for keys like `ICD10_Map`) by setting `cfg.optionxform = str` before reading.

```python
import configparser
cfg = configparser.ConfigParser()
cfg.optionxform = str
cfg.read_string("[codes]\nICD10_Map = enabled\n")
print(list(cfg["codes"]))
```

Output:

```text
['ICD10_Map']
```

### CFG-I12 · Multi-line values

Store a multi-line value (a list of allowed payers, one per indented line) and read it back as a list.

```python
import configparser
cfg = configparser.ConfigParser()
cfg.read_string("[billing]\npayers =\n    Medicare\n    Medicaid\n    Aetna\n    Cigna\n")
print([p for p in cfg["billing"]["payers"].splitlines() if p])
```

Output:

```text
['Medicare', 'Medicaid', 'Aetna', 'Cigna']
```

### CFG-I13 · Writing safely

Write the config atomically (write to a temp file then `os.replace`) and keep a `.bak` copy of the previous version.

```python
import configparser
import os
import shutil
path = _sample()
cfg = configparser.ConfigParser()
cfg.read(path)
cfg["er"]["beds"] = "26"
shutil.copy(path, path + ".bak")
with open(path + ".tmp", "w") as f:
    cfg.write(f)
os.replace(path + ".tmp", path)
print(sorted(p for p in os.listdir(".") if p.startswith("amerimed")), "beds = 26" in open(path).read())
```

Output:

```text
['amerimed.ini', 'amerimed.ini.bak'] True
```

### CFG-I14 · Iterating

Iterate over all sections and options with types guessed (int, float, bool, str) using a helper `guess(value)`.

```python
import configparser
cfg = configparser.ConfigParser()
cfg.read(_sample())

def guess(v):
    for cast in (int, float):
        try:
            return cast(v)
        except ValueError:
            pass
    if v.lower() in ("yes", "no", "true", "false", "on", "off"):
        return v.lower() in ("yes", "true", "on")
    return v

for section in cfg.sections():
    print(section, {k: guess(v) for k, v in cfg[section].items() if k not in cfg.defaults()})
```

Output:

```text
database {'host': 'localhost', 'port': 5432, 'name': 'amerimed', 'user': 'app_user'}
er {'wait_limit_minutes': 45, 'beds': 20, 'divert_when_full': True}
billing {'tax_rate': 0.0825, 'currency': 'USD'}
```

### CFG-I15 · Defaults in code

Pass defaults to the constructor (`ConfigParser(defaults={...})`) and also use `cfg.read_dict` for code-level defaults that a file can override.

```python
import configparser
cfg = configparser.ConfigParser(defaults={"log_level": "INFO"})
cfg.read_dict({"er": {"beds": "20", "wait_limit_minutes": "45"}})
cfg.read_string("[er]\nbeds = 28\n")
print(cfg["er"]["beds"], cfg["er"]["wait_limit_minutes"], cfg["er"]["log_level"])
```

Output:

```text
28 45 INFO
```

## Advanced

### CFG-A01 · Typed settings object

Build a `Settings` class that loads an INI file, validates it against a schema `{section: {option: (type, default, required)}}`, and exposes
attributes like `settings.database.port` (typed). Missing required values raise a clear error.

```python
import configparser
from types import SimpleNamespace
schema = {"database": {"host": (str, None, True), "port": (int, 5432, False), "ssl": (bool, False, False)},
          "er": {"beds": (int, None, True), "wait_limit_minutes": (int, 30, False)}}

def load(path):
    cfg = configparser.ConfigParser()
    cfg.read(path)
    out = {}
    for section, opts in schema.items():
        values = {}
        for name, (typ, default, required) in opts.items():
            if not cfg.has_option(section, name):
                if required:
                    raise KeyError(f"[{section}] {name} is required")
                values[name] = default
            elif typ is bool:
                values[name] = cfg.getboolean(section, name)
            else:
                values[name] = typ(cfg.get(section, name))
        out[section] = SimpleNamespace(**values)
    return SimpleNamespace(**out)

s = load(_sample())
print(s.database.host, s.database.port, s.database.ssl, s.er.beds)
open("bad.ini", "w").write("[database]\nport = 1\n[er]\n")
try:
    load("bad.ini")
except KeyError as e:
    print("error:", e)
```

Output:

```text
localhost 5432 False 20
error: '[database] host is required'
```

### CFG-A02 · Secrets handling

Never store passwords in INI files. Load DB credentials where the INI has `password_env = AMERIMED_DB_PASSWORD` (the NAME of an env var) and
the code resolves it; mask the password when printing the config.

```python
import configparser
import os
os.environ["AMERIMED_DB_PASSWORD"] = "s3cr3t!"
cfg = configparser.ConfigParser()
cfg.read_string("[database]\nhost = localhost\nuser = app_user\npassword_env = AMERIMED_DB_PASSWORD\n")
db = dict(cfg["database"])
password = os.environ.get(db.pop("password_env"))
if password is None:
    raise RuntimeError("database password not provided")
print({**db, "password": "*" * len(password)}, len(password) > 0)
del os.environ["AMERIMED_DB_PASSWORD"]
```

Output:

```text
{'host': 'localhost', 'user': 'app_user', 'password': '*******'} True
```

### CFG-A03 · Hot reload

Implement a `ConfigWatcher` that reloads the INI file only when its modification time changes, and notifies callbacks with the changed keys
(`section.option`).

```python
import configparser
import os

class ConfigWatcher:
    def __init__(self, path):
        self.path, self.mtime, self.values, self.callbacks = path, None, {}, []

    def _snapshot(self):
        cfg = configparser.ConfigParser()
        cfg.read(self.path)
        return {f"{s}.{k}": v for s in cfg.sections() for k, v in cfg[s].items()}

    def check(self):
        mtime = os.stat(self.path).st_mtime_ns
        if mtime == self.mtime:
            return
        self.mtime, new = mtime, self._snapshot()
        changed = sorted(k for k in new.keys() | self.values.keys() if new.get(k) != self.values.get(k))
        self.values = new
        for cb in self.callbacks:
            cb(changed)

path = _sample()
w = ConfigWatcher(path)
w.callbacks.append(lambda changed: print("changed:", changed[:3], "..." if len(changed) > 3 else ""))
w.check()
w.check()
text = open(path).read().replace("beds = 20", "beds = 22")
open(path, "w").write(text)
st = os.stat(path)
os.utime(path, ns=(st.st_atime_ns, st.st_mtime_ns + 10**9))
w.check()
```

Output:

```text
changed: ['billing.currency', 'billing.hospital', 'billing.tax_rate'] ...
changed: ['er.beds']
```

### CFG-A04 · Config diff

Compare two INI files (production vs staging) and report added/removed/changed options per section, ignoring keys listed as secrets.

```python
import configparser
prod, stage = configparser.ConfigParser(), configparser.ConfigParser()
prod.read_string("[database]\nhost = prod-db\nport = 5432\npassword = x\n[er]\nbeds = 20\n")
stage.read_string("[database]\nhost = stage-db\nport = 5432\npassword = y\npool = 5\n[portal]\nurl = https://stage\n")
secrets = {"password"}
for section in sorted(set(prod.sections()) | set(stage.sections())):
    a = dict(prod[section]) if prod.has_section(section) else {}
    b = dict(stage[section]) if stage.has_section(section) else {}
    for key in sorted((a.keys() | b.keys()) - secrets):
        if a.get(key) != b.get(key):
            print(f"[{section}] {key}: {a.get(key)} -> {b.get(key)}")
```

Output:

```text
[database] host: prod-db -> stage-db
[database] pool: None -> 5
[er] beds: 20 -> None
[portal] url: None -> https://stage
```

### CFG-A05 · Generating config from templates

Generate per-site INI files (Austin, Houston, Dallas) from a template ConfigParser and a dict of site-specific overrides; each file must include
a header comment with the site name. Verify by reading them back.

```python
import configparser
template = {"database": {"port": "5432", "name": "amerimed"}, "er": {"wait_limit_minutes": "45", "beds": "20"}}
sites = {"austin": {"database": {"host": "db-aus"}, "er": {"beds": "32"}},
         "houston": {"database": {"host": "db-hou"}},
         "dallas": {"database": {"host": "db-dal"}, "er": {"wait_limit_minutes": "30"}}}
for site, overrides in sites.items():
    cfg = configparser.ConfigParser()
    cfg.read_dict(template)
    cfg.read_dict(overrides)
    with open(f"{site}.ini", "w") as f:
        f.write(f"# AmeriMed {site.title()} site configuration (generated)\n")
        cfg.write(f)
for site in sites:
    c = configparser.ConfigParser()
    c.read(f"{site}.ini")
    print(site, c["database"]["host"], c["er"]["beds"], c["er"]["wait_limit_minutes"])
```

Output:

```text
austin db-aus 32 45
houston db-hou 20 45
dallas db-dal 20 30
```

### CFG-A06 · INI vs TOML vs JSON

Load the same settings from INI (configparser), TOML (`tomllib`) and JSON. Show that TOML/JSON keep types (int, bool, lists) while INI returns
strings, and convert all three into the same typed dict.

```python
import configparser
import json
import tomllib
ini = "[er]\nbeds = 20\ndivert = yes\npayers = Medicare,Aetna\n"
toml = '[er]\nbeds = 20\ndivert = true\npayers = ["Medicare", "Aetna"]\n'
js = '{"er": {"beds": 20, "divert": true, "payers": ["Medicare", "Aetna"]}}'
c = configparser.ConfigParser()
c.read_string(ini)
from_ini = {"beds": c.getint("er", "beds"), "divert": c.getboolean("er", "divert"), "payers": c["er"]["payers"].split(",")}
from_toml = tomllib.loads(toml)["er"]
from_json = json.loads(js)["er"]
print(dict(c["er"]), from_toml)
print(from_ini == from_toml == from_json)
```

Output:

```text
{'beds': '20', 'divert': 'yes', 'payers': 'Medicare,Aetna'} {'beds': 20, 'divert': True, 'payers': ['Medicare', 'Aetna']}
True
```

### CFG-A07 · Feature flags

Implement feature flags in a `[features]` section with rollout percentages (`new_portal = 25`), and a deterministic function
`enabled(feature, user_id)` that hashes the user id so the same user always gets the same answer. Show rollout counts for 1,000 users.

```python
import configparser
import hashlib
cfg = configparser.ConfigParser()
cfg.read_string("[features]\nnew_portal = 25\ne_prescribing = 100\nai_triage = 0\n")

def enabled(feature, user_id):
    pct = cfg.getint("features", feature, fallback=0)
    bucket = int(hashlib.sha256(f"{feature}:{user_id}".encode()).hexdigest(), 16) % 100
    return bucket < pct

for f in cfg["features"]:
    print(f, sum(enabled(f, u) for u in range(1000)), enabled(f, 42) == enabled(f, 42))
```

Output:

```text
new_portal 253 True
e_prescribing 1000 True
ai_triage 0 True
```

### CFG-A08 · Custom interpolation

Subclass `configparser.Interpolation` to support `${ENV:VAR_NAME}` placeholders that read from environment variables (with an error when the
variable is missing).

```python
import configparser
import os
import re

class EnvInterpolation(configparser.BasicInterpolation):
    pattern = re.compile(r"\$\{ENV:([A-Z0-9_]+)\}")

    def before_get(self, parser, section, option, value, defaults):
        def repl(m):
            if m.group(1) not in os.environ:
                raise configparser.InterpolationError(option, section, f"environment variable {m.group(1)} not set")
            return os.environ[m.group(1)]
        return super().before_get(parser, section, option, self.pattern.sub(repl, value), defaults)

os.environ["AMR_DB_HOST"] = "db.internal"
cfg = configparser.ConfigParser(interpolation=EnvInterpolation())
cfg.read_string("[database]\nhost = ${ENV:AMR_DB_HOST}\nurl = postgres://%(host)s/amerimed\nuser = ${ENV:AMR_DB_USER}\n")
print(cfg["database"]["url"])
try:
    cfg["database"]["user"]
except configparser.InterpolationError as e:
    print("error:", e.message)
del os.environ["AMR_DB_HOST"]
```

Output:

```text
postgres://${ENV:AMR_DB_HOST}/amerimed
error: environment variable AMR_DB_USER not set
```

### CFG-A09 · Config documentation

Document every option automatically: parse comment lines that precede each option (`# beds: number of ER beds`) and print a table of
section, option, value and description.

```python
text = """[er]
# number of staffed ER beds
beds = 20
# minutes before a waiting patient is escalated
wait_limit_minutes = 45
[billing]
# sales tax for retail pharmacy items
tax_rate = 0.0825
"""
    section, comment, rows = None, [], []
    for line in text.splitlines():
        s = line.strip()
        if s.startswith("[") and s.endswith("]"):
            section, comment = s[1:-1], []
        elif s.startswith("#"):
            comment.append(s[1:].strip())
        elif "=" in s:
            key, value = (p.strip() for p in s.split("=", 1))
            rows.append((section, key, value, " ".join(comment) or "-"))
            comment = []
    for r in rows:
        print(f"{r[0]:8} {r[1]:20} {r[2]:8} {r[3]}")
```

Output:

```text
er       beds                 20       number of staffed ER beds
er       wait_limit_minutes   45       minutes before a waiting patient is escalated
billing  tax_rate             0.0825   sales tax for retail pharmacy items
```

### CFG-A10 · Strict mode

Show `strict=True` (default) rejecting duplicate sections/options, and `strict=False` merging them (last value wins). Explain which is safer.

```python
import configparser
text = "[er]\nbeds = 20\nbeds = 24\n[er]\nwait = 45\n"
try:
    configparser.ConfigParser().read_string(text)
except (configparser.DuplicateOptionError, configparser.DuplicateSectionError) as e:
    print(type(e).__name__)
loose = configparser.ConfigParser(strict=False)
loose.read_string(text)
print(dict(loose["er"]))  # strict mode is safer: duplicate keys usually mean a copy-paste mistake
```

Output:

```text
DuplicateOptionError
{'beds': '24', 'wait': '45'}
```

### CFG-A11 · Testing with configs

Write a function `make_dsn(cfg)` and test it with several in-memory configs (no files) using `read_dict`, including a missing-port case that
uses the default port.

```python
import configparser

def make_dsn(cfg):
    db = cfg["database"]
    return f"postgresql://{db.get('user', 'app')}@{db['host']}:{db.getint('port', fallback=5432)}/{db.get('name', 'amerimed')}"

cases = [({"database": {"host": "h1", "port": "6543", "user": "u", "name": "n"}}, "postgresql://u@h1:6543/n"),
         ({"database": {"host": "h2"}}, "postgresql://app@h2:5432/amerimed")]
for data, expected in cases:
    cfg = configparser.ConfigParser()
    cfg.read_dict(data)
    print(make_dsn(cfg) == expected, make_dsn(cfg))
```

Output:

```text
True postgresql://u@h1:6543/n
True postgresql://app@h2:5432/amerimed
```

### CFG-A12 · Migrating config formats

Migrate an old flat INI (`[settings]` with keys like `db_host`, `db_port`, `er_beds`) into the new sectioned format (`[database] host`,
`[er] beds`) based on key prefixes, keeping unknown keys under `[misc]`. Write and print the new file.

```python
import configparser
old = configparser.ConfigParser()
old.read_string("[settings]\ndb_host = localhost\ndb_port = 5432\ner_beds = 20\ner_wait = 45\ntheme = dark\n")
prefixes = {"db_": "database", "er_": "er"}
new = configparser.ConfigParser()
for key, value in old["settings"].items():
    section, option = next(((s, key[len(p):]) for p, s in prefixes.items() if key.startswith(p)), ("misc", key))
    if not new.has_section(section):
        new.add_section(section)
    new.set(section, option, value)
with open("new.ini", "w") as f:
    new.write(f)
print(open("new.ini").read().strip())
```

Output:

```text
[database]
host = localhost
port = 5432

[er]
beds = 20
wait = 45

[misc]
theme = dark
```

### CFG-A13 · Concurrency-safe updates

Two processes might update the same INI. Implement `update_config(path, section, option, value)` that takes an exclusive lock file, re-reads
the latest file, applies the change and writes atomically. Simulate two sequential updates and show neither is lost.

```python
import configparser
import os
import time
from contextlib import contextmanager

@contextmanager
def lock(path):
    for _ in range(50):
        try:
            fd = os.open(path + ".lock", os.O_CREAT | os.O_EXCL)
            break
        except FileExistsError:
            time.sleep(0.01)
    else:
        raise TimeoutError("config locked")
    try:
        yield
    finally:
        os.close(fd)
        os.remove(path + ".lock")

def update_config(path, section, option, value):
    with lock(path):
        cfg = configparser.ConfigParser()
        cfg.read(path)
        if not cfg.has_section(section):
            cfg.add_section(section)
        cfg.set(section, option, value)
        with open(path + ".tmp", "w") as f:
            cfg.write(f)
        os.replace(path + ".tmp", path)

path = _sample()
update_config(path, "er", "beds", "25")
update_config(path, "pharmacy", "hours", "24/7")
cfg = configparser.ConfigParser()
cfg.read(path)
print(cfg["er"]["beds"], cfg["pharmacy"]["hours"])
```

Output:

```text
25 24/7
```

### CFG-A14 · Precedence with argparse

Combine argparse and configparser with clear precedence: command-line flag > environment variable > INI file > built-in default. Implement
`resolve(argv, env, ini_text)` for the ER `beds` setting and test all four levels.

```python
import argparse
import configparser

def resolve(argv, env, ini_text, default=10):
    parser = argparse.ArgumentParser()
    parser.add_argument("--beds", type=int)
    args = parser.parse_args(argv)
    cfg = configparser.ConfigParser()
    cfg.read_string(ini_text)
    if args.beds is not None:
        return args.beds, "cli"
    if "AMERIMED_ER_BEDS" in env:
        return int(env["AMERIMED_ER_BEDS"]), "env"
    if cfg.has_option("er", "beds"):
        return cfg.getint("er", "beds"), "ini"
    return default, "default"

ini = "[er]\nbeds = 20\n"
print(resolve(["--beds", "40"], {"AMERIMED_ER_BEDS": "30"}, ini), resolve([], {"AMERIMED_ER_BEDS": "30"}, ini),
      resolve([], {}, ini), resolve([], {}, "[er]\n"))
```

Output:

```text
(40, 'cli') (30, 'env') (20, 'ini') (10, 'default')
```

### CFG-A15 · Profiles

Support named profiles in one INI (`[profile dev]`, `[profile prod]`) like the AWS CLI does, with a `[default]`-style fallback section, and a
function `get(profile, key)` that falls back from the profile to the defaults.

```python
import configparser
cfg = configparser.ConfigParser(default_section="common")
cfg.read_string("[common]\nregion = us-central\nlog_level = INFO\n[profile dev]\ndb = localhost\nlog_level = DEBUG\n"
                "[profile prod]\ndb = prod-db.internal\n")

def get(profile, key):
    return cfg.get(f"profile {profile}", key)

print(get("dev", "db"), get("dev", "log_level"), get("prod", "log_level"), get("prod", "region"))
print([s.split()[1] for s in cfg.sections() if s.startswith("profile ")])
```

Output:

```text
localhost DEBUG INFO us-central
['dev', 'prod']
```

## Expert

### CFG-E01 · Typed getters and fallbacks (a validated settings class)

Write `load_settings(*paths)` that reads several INI files in order (later files override earlier ones, missing files
are skipped and reported), then builds a frozen dataclass `Settings` with typed fields: `db.host` (str), `db.port`
(int 1-65535), `db.ssl` (bool), `billing.late_fee_rate` (float 0-1), `billing.payers` (comma-separated list, stripped)
and `alerts.recipients` (newline-separated list). Collect **all** problems and raise one `ValueError` listing them.

Acceptance checks:

```python
from pathlib import Path
Path("base.ini").write_text("[db]\nhost = db.local\nport = 5432\nssl = no\n[billing]\nlate_fee_rate = 0.015\n"
                            "payers = Medicare, Aetna ,Cigna\n[alerts]\nrecipients =\n  ops@amerimed.example\n  billing@amerimed.example\n")
Path("prod.ini").write_text("[db]\nhost = db.prod\nssl = yes\n")
s, missing = load_settings("base.ini", "prod.ini", "local.ini")
assert (s.db_host, s.db_port, s.db_ssl) == ("db.prod", 5432, True) and missing == ["local.ini"]
assert s.payers == ("Medicare", "Aetna", "Cigna") and s.recipients == ("ops@amerimed.example", "billing@amerimed.example")
Path("bad.ini").write_text("[db]\nport = 99999\nssl = maybe\n[billing]\nlate_fee_rate = 2\n")
try:
    load_settings("base.ini", "bad.ini"); raise AssertionError
except ValueError as e:
    assert str(e).count(";") == 2 and "db.port" in str(e) and "db.ssl" in str(e) and "late_fee_rate" in str(e)
```

```python
import configparser
from dataclasses import dataclass
from pathlib import Path

@dataclass(frozen=True)
class Settings:
    db_host: str
    db_port: int
    db_ssl: bool
    late_fee_rate: float
    payers: tuple
    recipients: tuple

def load_settings(*paths):
    cp = configparser.ConfigParser()
    read = cp.read(paths)
    missing = [p for p in paths if str(Path(p)) not in {str(Path(r)) for r in read}]
    problems, values = [], {}

    def get(name, fn, check=None, msg=""):
        section, option = name.split(".")
        try:
            v = fn(section, option)
        except (ValueError, configparser.Error) as e:
            problems.append(f"{name}: {e}")
            return None
        if check and not check(v):
            problems.append(f"{name}: {v!r} {msg}")
        return v

    values["db_host"] = get("db.host", cp.get)
    values["db_port"] = get("db.port", cp.getint, lambda v: 1 <= v <= 65535, "is not a valid port")
    values["db_ssl"] = get("db.ssl", cp.getboolean)
    values["late_fee_rate"] = get("billing.late_fee_rate", cp.getfloat, lambda v: 0 <= v <= 1, "must be 0-1")
    values["payers"] = tuple(p.strip() for p in (get("billing.payers", cp.get) or "").split(",") if p.strip())
    values["recipients"] = tuple(r.strip() for r in (get("alerts.recipients", cp.get) or "").splitlines()
                                 if r.strip())
    if problems:
        raise ValueError("; ".join(problems))
    return Settings(**values), missing

Path("base.ini").write_text("[db]\nhost = db.local\nport = 5432\nssl = no\n[billing]\nlate_fee_rate = 0.015\n"
                            "payers = Medicare, Aetna ,Cigna\n[alerts]\nrecipients =\n  ops@amerimed.example\n"
                            "  billing@amerimed.example\n")
Path("prod.ini").write_text("[db]\nhost = db.prod\nssl = yes\n")
s, missing = load_settings("base.ini", "prod.ini", "local.ini")
print(s, missing)
assert (s.db_host, s.db_port, s.db_ssl) == ("db.prod", 5432, True) and missing == ["local.ini"]
assert s.payers == ("Medicare", "Aetna", "Cigna")
assert s.recipients == ("ops@amerimed.example", "billing@amerimed.example")
Path("bad.ini").write_text("[db]\nport = 99999\nssl = maybe\n[billing]\nlate_fee_rate = 2\n")
try:
    load_settings("base.ini", "bad.ini")
    raise AssertionError
except ValueError as e:
    print("ValueError:", e)
    assert str(e).count(";") == 2 and "db.port" in str(e) and "db.ssl" in str(e) and "late_fee_rate" in str(e)
```

Output:

```text
_.<locals>.Settings(db_host='db.prod', db_port=5432, db_ssl=True, late_fee_rate=0.015, payers=('Medicare', 'Aetna', 'Cigna'), recipients=('ops@amerimed.example', 'billing@amerimed.example')) ['local.ini']
ValueError: db.port: 99999 is not a valid port; db.ssl: Not a boolean: maybe; billing.late_fee_rate: 2.0 must be 0-1
```

### CFG-E02 · Interpolation (extended, cross-section and environment)

Use `ExtendedInterpolation` so values can reference other sections (`${paths:root}/exports`). Add a custom
`EnvInterpolation` subclass that **also** expands `$ENV{NAME}` from a provided environment dict (default `os.environ`),
leaving the normal `${section:option}` syntax working. (Hint: expanding in `before_get` is not enough, because
nested references are resolved from raw values; expand in `before_read` instead.) Detect interpolation loops and missing references with clear
errors. Write the resolved config to a new file with `raw` values preserved.

Acceptance checks:

```python
import configparser
cfg = load('''
[paths]
root = $ENV{AMERIMED_HOME}
exports = ${root}/exports
[billing]
outbox = ${paths:exports}/claims
[loop]
a = ${b}
b = ${a}
''', env={"AMERIMED_HOME": "/srv/amerimed"})
assert cfg["billing"]["outbox"] == "/srv/amerimed/exports/claims"
assert cfg.get("paths", "exports", raw=True) == "${root}/exports"
try:
    cfg["loop"]["a"]; raise AssertionError
except configparser.InterpolationDepthError:
    pass
try:
    load("[x]\nv = $ENV{NOPE}", env={})["x"]["v"]; raise AssertionError
except configparser.InterpolationMissingOptionError:
    pass
```

```python
import configparser
    import os
    import re

    class EnvInterpolation(configparser.ExtendedInterpolation):
        def __init__(self, env=None):
            super().__init__()
            self.env = os.environ if env is None else env

        def before_read(self, parser, section, option, value):
            # expand $ENV{...} once, while the file is read, so ${section:option} references see the result
            def sub(m):
                if m[1] not in self.env:
                    raise configparser.InterpolationMissingOptionError(option, section, value, f"ENV:{m[1]}")
                return self.env[m[1]].replace("$", "$$")
            return re.sub(r"\$ENV\{(\w+)\}", sub, value)

    def load(text, env=None):
        cp = configparser.ConfigParser(interpolation=EnvInterpolation(env))
        cp.read_string(text)
        return cp

    cfg = load('''
[paths]
root = $ENV{AMERIMED_HOME}
exports = ${root}/exports
[billing]
outbox = ${paths:exports}/claims
[loop]
a = ${b}
b = ${a}
''', env={"AMERIMED_HOME": "/srv/amerimed"})
    assert cfg["billing"]["outbox"] == "/srv/amerimed/exports/claims"
    assert cfg.get("paths", "exports", raw=True) == "${root}/exports"
    try:
        cfg["loop"]["a"]
        raise AssertionError
    except configparser.InterpolationDepthError as e:
        print("loop:", type(e).__name__)
    try:
        load("[x]\nv = $ENV{NOPE}", env={})["x"]["v"]
        raise AssertionError
    except configparser.InterpolationMissingOptionError as e:
        print("missing:", type(e).__name__)
    print(cfg["billing"]["outbox"])
```

Output:

```text
loop: InterpolationDepthError
missing: InterpolationMissingOptionError
/srv/amerimed/exports/claims
```

### CFG-E03 · Writing a config file (safe edits that keep comments)

`ConfigParser.write()` **drops comments**. Write `set_option(path, section, option, value)` that edits an INI file
line by line so comments, blank lines and the original order are preserved: replace the value if the option exists in
that section (keeping its inline comment), append the option at the end of the section if missing, and create the
section at the end of the file if needed. Re-read the result with `configparser` to prove it is still valid.

Acceptance checks:

```python
import configparser
from pathlib import Path
Path("app.ini").write_text("# AmeriMed settings\n[db]\nhost = db.local  ; primary\n\n# billing rules\n[billing]\nrate = 0.8\n")
set_option("app.ini", "db", "host", "db.prod"); set_option("app.ini", "db", "port", "5432")
set_option("app.ini", "alerts", "email", "ops@amerimed.example")
assert Path("app.ini").read_text() == ("# AmeriMed settings\n[db]\nhost = db.prod  ; primary\nport = 5432\n\n"
                                       "# billing rules\n[billing]\nrate = 0.8\n\n[alerts]\nemail = ops@amerimed.example\n")
cp = configparser.ConfigParser(inline_comment_prefixes=(";",)); cp.read("app.ini")
assert cp["db"]["host"] == "db.prod" and cp["db"]["port"] == "5432"
```

```python
import configparser
import re
from pathlib import Path

def set_option(path, section, option, value):
    lines = Path(path).read_text().splitlines()
    current, section_end, done = None, None, False
    for i, line in enumerate(lines):
        m = re.match(r"\s*\[([^\]]+)\]", line)
        if m:
            current = m[1]
            continue
        if current == section:
            opt = re.match(rf"(\s*{re.escape(option)}\s*[=:]\s*)([^;#]*?)(\s*[;#].*)?$", line)
            if opt and not done:
                lines[i] = f"{opt[1]}{value}{opt[3] or ''}"
                done = True
            if line.strip() and not line.lstrip().startswith(("#", ";")):
                section_end = i
    if not done:
        if section_end is None and section in [re.match(r"\s*\[([^\]]+)\]", l)[1]
                                               for l in lines if re.match(r"\s*\[([^\]]+)\]", l)]:
            section_end = next(i for i, l in enumerate(lines) if l.strip() == f"[{section}]")
        if section_end is not None:
            lines.insert(section_end + 1, f"{option} = {value}")
        else:
            if lines and lines[-1].strip():
                lines.append("")
            lines += [f"[{section}]", f"{option} = {value}"]
    Path(path).write_text("\n".join(lines) + "\n")

Path("app.ini").write_text("# AmeriMed settings\n[db]\nhost = db.local  ; primary\n\n# billing rules\n[billing]\n"
                           "rate = 0.8\n")
set_option("app.ini", "db", "host", "db.prod")
set_option("app.ini", "db", "port", "5432")
set_option("app.ini", "alerts", "email", "ops@amerimed.example")
print(Path("app.ini").read_text())
assert Path("app.ini").read_text() == ("# AmeriMed settings\n[db]\nhost = db.prod  ; primary\nport = 5432\n\n"
                                       "# billing rules\n[billing]\nrate = 0.8\n\n[alerts]\n"
                                       "email = ops@amerimed.example\n")
cp = configparser.ConfigParser(inline_comment_prefixes=(";",))
cp.read("app.ini")
assert cp["db"]["host"] == "db.prod" and cp["db"]["port"] == "5432"
```

Output:

```text
# AmeriMed settings
[db]
host = db.prod  ; primary
port = 5432

# billing rules
[billing]
rate = 0.8

[alerts]
email = ops@amerimed.example
```

### CFG-E04 · The DEFAULT section (per-site overrides and converters)

Each AmeriMed site has a section; shared values live in `[DEFAULT]`. Use `ConfigParser(converters=...)` to add
`getlist` (comma-separated) and `getduration` (`"90s"`, `"15m"`, `"2h"` -> seconds) getters. Write `site_table(cp)`
returning, per site, the effective `timezone`, `open_hours` (list) and `session_timeout` (seconds), and mark which
values came from DEFAULT vs the site itself (compare `cp.items(section, raw=True)` with `cp.defaults()`).

Acceptance checks:

```python
cp = make_parser('''
[DEFAULT]
timezone = America/Chicago
open_hours = Mon, Tue, Wed, Thu, Fri
session_timeout = 15m
[austin]
[newyork]
timezone = America/New_York
session_timeout = 2h
[sandiego]
timezone = America/Los_Angeles
open_hours = Mon, Wed, Fri
''')
t = site_table(cp)
assert t["austin"] == {"timezone": ("America/Chicago", "default"), "open_hours": (["Mon", "Tue", "Wed", "Thu", "Fri"], "default"), "session_timeout": (900, "default")}
assert t["newyork"]["session_timeout"] == (7200, "site") and t["sandiego"]["open_hours"] == (["Mon", "Wed", "Fri"], "site")
assert cp.getduration("newyork", "session_timeout") == 7200 and "DEFAULT" not in cp.sections()
```

```python
import configparser
    import re

    def duration(text):
        m = re.fullmatch(r"\s*(\d+)\s*([smh])\s*", text)
        if not m:
            raise ValueError(f"bad duration {text!r}")
        return int(m[1]) * {"s": 1, "m": 60, "h": 3600}[m[2]]

    def make_parser(text):
        cp = configparser.ConfigParser(converters={"list": lambda v: [x.strip() for x in v.split(",") if x.strip()],
                                                   "duration": duration})
        cp.read_string(text)
        return cp

    def site_table(cp):
        defaults = cp.defaults()
        table = {}
        for site in cp.sections():
            own = {k for k, v in cp.items(site, raw=True) if k not in defaults or defaults[k] != v}
            row = {}
            for key, getter in (("timezone", cp.get), ("open_hours", cp.getlist), ("session_timeout", cp.getduration)):
                row[key] = (getter(site, key), "site" if key in own else "default")
            table[site] = row
        return table

    cp = make_parser('''
[DEFAULT]
timezone = America/Chicago
open_hours = Mon, Tue, Wed, Thu, Fri
session_timeout = 15m
[austin]
[newyork]
timezone = America/New_York
session_timeout = 2h
[sandiego]
timezone = America/Los_Angeles
open_hours = Mon, Wed, Fri
''')
    t = site_table(cp)
    for site, row in t.items():
        print(site, row)
    assert t["austin"] == {"timezone": ("America/Chicago", "default"),
                           "open_hours": (["Mon", "Tue", "Wed", "Thu", "Fri"], "default"),
                           "session_timeout": (900, "default")}
    assert t["newyork"]["session_timeout"] == (7200, "site")
    assert t["sandiego"]["open_hours"] == (["Mon", "Wed", "Fri"], "site")
    assert cp.getduration("newyork", "session_timeout") == 7200 and "DEFAULT" not in cp.sections()
```

Output:

```text
austin {'timezone': ('America/Chicago', 'default'), 'open_hours': (['Mon', 'Tue', 'Wed', 'Thu', 'Fri'], 'default'), 'session_timeout': (900, 'default')}
newyork {'timezone': ('America/New_York', 'site'), 'open_hours': (['Mon', 'Tue', 'Wed', 'Thu', 'Fri'], 'default'), 'session_timeout': (7200, 'site')}
sandiego {'timezone': ('America/Los_Angeles', 'site'), 'open_hours': (['Mon', 'Wed', 'Fri'], 'site'), 'session_timeout': (900, 'default')}
```

### CFG-E05 · Reading a config file (secrets and permissions)

Database passwords must not live in the main INI file. Write `resolve_secrets(cp, secrets_dir)` that replaces any
value of the form `file:NAME` with the stripped contents of `secrets_dir/NAME` (the Docker/Kubernetes secrets
pattern), refuses names containing path separators or `..`, refuses secret files readable by others **on POSIX**
(mode & 0o077, skip this check on Windows), and returns a dict `{section: {option: value}}` with secrets resolved, plus
a `redacted()` copy where resolved secrets show as `"****"` for logging.

Acceptance checks:

```python
import configparser
from pathlib import Path
Path("secrets").mkdir(); Path("secrets/db_password").write_text("s3cr3t\n")
cp = configparser.ConfigParser(); cp.read_string("[db]\nuser = billing\npassword = file:db_password\n")
conf, redacted = resolve_secrets(cp, "secrets")
assert conf["db"] == {"user": "billing", "password": "s3cr3t"} and redacted["db"]["password"] == "****"
cp.read_string("[db]\npassword = file:../etc/passwd\n")
try:
    resolve_secrets(cp, "secrets"); raise AssertionError
except ValueError:
    pass
```

```python
import configparser
import os
import stat
from pathlib import Path

def resolve_secrets(cp, secrets_dir):
    conf, redacted = {}, {}
    base = Path(secrets_dir).resolve()
    for section in cp.sections():
        conf[section], redacted[section] = {}, {}
        for option, value in cp.items(section):
            shown = value
            if value.startswith("file:"):
                name = value[5:]
                if not name or "/" in name or "\\" in name or ".." in name:
                    raise ValueError(f"{section}.{option}: illegal secret name {name!r}")
                path = base / name
                if os.name == "posix" and path.stat().st_mode & 0o077:
                    raise PermissionError(f"{path} must not be readable by group/others "
                                          f"(mode {stat.filemode(path.stat().st_mode)})")
                value, shown = path.read_text().strip(), "****"
            conf[section][option], redacted[section][option] = value, shown
    return conf, redacted

Path("secrets").mkdir()
Path("secrets/db_password").write_text("s3cr3t\n")
if os.name == "posix":
    os.chmod("secrets/db_password", 0o600)
cp = configparser.ConfigParser()
cp.read_string("[db]\nuser = billing\npassword = file:db_password\n")
conf, redacted = resolve_secrets(cp, "secrets")
print(redacted)
assert conf["db"] == {"user": "billing", "password": "s3cr3t"} and redacted["db"]["password"] == "****"
cp.read_string("[db]\npassword = file:../etc/passwd\n")
try:
    resolve_secrets(cp, "secrets")
    raise AssertionError
except ValueError as e:
    print("ValueError:", e)
```

Output:

```text
{'db': {'user': 'billing', 'password': '****'}}
ValueError: db.password: illegal secret name '../etc/passwd'
```
