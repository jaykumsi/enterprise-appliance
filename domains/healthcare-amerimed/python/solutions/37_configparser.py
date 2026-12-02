import sys; sys.path.insert(0, __file__.rsplit("solutions", 1)[0])  # noqa: E702
from bank import Topic, B, I, A

T = Topic("CFG", "37 · configparser (INI files)", "python-libraries/configparser",
          "Subtopics: reading a config file, writing a config file, sections and options, typed getters "
          "(getint/getfloat/getboolean), fallbacks, the DEFAULT section and interpolation (basic and extended).")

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


T.intro += "\n\nMost questions use this file as `amerimed.ini`:\n\n```ini\n" + SAMPLE_INI + "```"

# ---------------- Beginner ----------------
@T.q(B, "Read config file", """
Read `amerimed.ini` with `ConfigParser().read(...)` and print the list of sections.""")
def _():
    import configparser
    cfg = configparser.ConfigParser()
    cfg.read(_sample())
    print(cfg.sections())

@T.q(B, "Read config file", """
Print the database `host` and `port` using `cfg["database"]["host"]` and `cfg.get("database", "port")`.""")
def _():
    import configparser
    cfg = configparser.ConfigParser()
    cfg.read(_sample())
    print(cfg["database"]["host"], cfg.get("database", "port"))

@T.q(B, "Typed getters", """
Read `port` as int, `tax_rate` as float and `divert_when_full` as bool with `getint`, `getfloat` and `getboolean`.""")
def _():
    import configparser
    cfg = configparser.ConfigParser()
    cfg.read(_sample())
    print(cfg.getint("database", "port"), cfg.getfloat("billing", "tax_rate"), cfg.getboolean("er", "divert_when_full"))

@T.q(B, "DEFAULT section", """
Show that `hospital` from `[DEFAULT]` is available in every section (`cfg["er"]["hospital"]`).""")
def _():
    import configparser
    cfg = configparser.ConfigParser()
    cfg.read(_sample())
    print(cfg["er"]["hospital"], cfg["billing"]["timezone"])

@T.q(B, "Options", """
List all options of the `[er]` section with `cfg.options("er")` (note: DEFAULT keys are included) and the items with `cfg.items("er")`.""")
def _():
    import configparser
    cfg = configparser.ConfigParser()
    cfg.read(_sample())
    print(cfg.options("er"))
    print(dict(cfg.items("er")))

@T.q(B, "Fallbacks", """
Read a missing option `cfg.get("er", "max_wait", fallback="60")` and a missing section with fallback, without errors.""")
def _():
    import configparser
    cfg = configparser.ConfigParser()
    cfg.read(_sample())
    print(cfg.get("er", "max_wait", fallback="60"), cfg.get("pharmacy", "hours", fallback="24/7"))

@T.q(B, "Missing keys", """
Catch `configparser.NoOptionError` and `NoSectionError` when reading missing values without fallback.""")
def _():
    import configparser
    cfg = configparser.ConfigParser()
    cfg.read(_sample())
    for sec, opt in (("er", "max_wait"), ("pharmacy", "hours")):
        try:
            cfg.get(sec, opt)
        except (configparser.NoOptionError, configparser.NoSectionError) as e:
            print(type(e).__name__, "-", e)

@T.q(B, "Write config file", """
Create a new config with sections `[icu]` (beds=12) and `[lab]` (open=07:00, close=19:00) and write it to `wards.ini`. Print the file.""")
def _():
    import configparser
    cfg = configparser.ConfigParser()
    cfg["icu"] = {"beds": "12"}
    cfg["lab"] = {"open": "07:00", "close": "19:00"}
    with open("wards.ini", "w") as f:
        cfg.write(f)
    print(open("wards.ini").read().strip())

@T.q(B, "Modify config", """
Change the ER bed count to 24, add a new option `triage_nurses = 3`, and save the file. Re-read to confirm.""")
def _():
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

@T.q(B, "Sections", """
Check `has_section("billing")`, `has_option("er", "beds")`, add a section `[pharmacy]` and remove `[billing]`.""")
def _():
    import configparser
    cfg = configparser.ConfigParser()
    cfg.read(_sample())
    print(cfg.has_section("billing"), cfg.has_option("er", "beds"))
    cfg.add_section("pharmacy")
    cfg.remove_section("billing")
    print(cfg.sections())

@T.q(B, "Values are strings", """
Show that values are always stored as strings: set `cfg["er"]["beds"] = "30"` works but `cfg.set("er", "beds", 30)` raises TypeError.""")
def _():
    import configparser
    cfg = configparser.ConfigParser()
    cfg.read(_sample())
    cfg["er"]["beds"] = "30"
    try:
        cfg.set("er", "beds", 30)
    except TypeError as e:
        print("TypeError:", e)
    print(type(cfg["er"]["beds"]).__name__)

@T.q(B, "Booleans", """
Show which strings `getboolean` accepts: `yes/no`, `true/false`, `on/off`, `1/0`, and catch the ValueError for `maybe`.""")
def _():
    import configparser
    cfg = configparser.ConfigParser()
    cfg["flags"] = {v: v for v in ("yes", "no", "true", "OFF", "1", "maybe")}
    for key in cfg["flags"]:
        try:
            print(key, cfg.getboolean("flags", key))
        except ValueError as e:
            print(key, "ValueError")

@T.q(B, "Read from string", """
Read configuration from a string with `read_string` and print a value.""")
def _():
    import configparser
    cfg = configparser.ConfigParser()
    cfg.read_string("[portal]\nurl = https://portal.amerimed.example\nsession_minutes = 15\n")
    print(cfg["portal"]["url"], cfg.getint("portal", "session_minutes"))

@T.q(B, "Missing file", """
`cfg.read()` silently ignores missing files. Show that it returns the list of files actually read, and detect the missing one.""")
def _():
    import configparser
    cfg = configparser.ConfigParser()
    read = cfg.read([_sample(), "missing.ini"])
    print(read, "missing.ini" not in read)

@T.q(B, "Case sensitivity", """
Option names are case-insensitive by default. Show `cfg["database"]["HOST"]` works, and that written keys are lower-cased.""")
def _():
    import configparser
    cfg = configparser.ConfigParser()
    cfg.read(_sample())
    cfg["database"]["Timeout"] = "30"
    print(cfg["database"]["HOST"], "timeout" in cfg["database"], list(cfg["database"])[-1])

# ---------------- Intermediate ----------------
@T.q(I, "Basic interpolation", """
Use `%(name)s` interpolation: `[paths]` with `base = /data/amerimed`, `exports = %(base)s/exports`, `reports = %(exports)s/reports`. Print
the resolved reports path and the raw value with `raw=True`.""")
def _():
    import configparser
    cfg = configparser.ConfigParser()
    cfg.read_string("[paths]\nbase = /data/amerimed\nexports = %(base)s/exports\nreports = %(exports)s/reports\n")
    print(cfg["paths"]["reports"], cfg.get("paths", "reports", raw=True))

@T.q(I, "Extended interpolation", """
Use `ExtendedInterpolation` to reference values from other sections: `${database:host}` in a `[urls]` section.""")
def _():
    import configparser
    cfg = configparser.ConfigParser(interpolation=configparser.ExtendedInterpolation())
    cfg.read_string(SAMPLE_INI + "\n[urls]\ndsn = postgresql://${database:user}@${database:host}:${database:port}/${database:name}\n")
    print(cfg["urls"]["dsn"])

@T.q(I, "Literal percent signs", """
A value contains `%` (e.g. `discount = 10%`). Show the interpolation error and fix it with `%%` or `interpolation=None`.""")
def _():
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

@T.q(I, "Config to typed dataclass", """
Load the `[er]` section into a dataclass `ErSettings(wait_limit_minutes: int, beds: int, divert_when_full: bool)` with proper types.""")
def _():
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

@T.q(I, "Layered configs", """
Read a base config and a site override (`austin.ini` with `[er] beds = 32`) in one `read([...])` call — later files override earlier ones.""")
def _():
    import configparser
    with open("austin.ini", "w") as f:
        f.write("[er]\nbeds = 32\n[database]\nhost = db.austin.amerimed.local\n")
    cfg = configparser.ConfigParser()
    cfg.read([_sample(), "austin.ini"])
    print(cfg["er"]["beds"], cfg["er"]["wait_limit_minutes"], cfg["database"]["host"])

@T.q(I, "Environment overrides", """
Override config values from environment variables named `AMERIMED_<SECTION>_<OPTION>` (e.g. `AMERIMED_DATABASE_HOST`). Apply overrides after
reading the file.""")
def _():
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

@T.q(I, "Config to dict", """
Convert the whole config into a nested dict `{section: {option: value}}` (excluding DEFAULT keys from each section) for JSON logging.""")
def _():
    import configparser
    import json
    cfg = configparser.ConfigParser()
    cfg.read(_sample())
    defaults = set(cfg.defaults())
    print(json.dumps({s: {k: v for k, v in cfg[s].items() if k not in defaults} for s in cfg.sections()}))

@T.q(I, "Validation", """
Validate required settings: each section must contain listed keys, and ports must be 1-65535. Report all problems instead of failing on the
first.""")
def _():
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

@T.q(I, "Custom converters", """
Register custom converters with `ConfigParser(converters={"list": ..., "time": ...})` so you can call `cfg.getlist("lab", "tests")` and
`cfg.gettime("lab", "open")`.""")
def _():
    import configparser
    from datetime import time
    cfg = configparser.ConfigParser(converters={"list": lambda v: [x.strip() for x in v.split(",")],
                                                "time": time.fromisoformat})
    cfg.read_string("[lab]\ntests = CBC, A1C, Lipid Panel\nopen = 07:00\n")
    print(cfg.getlist("lab", "tests"), cfg.gettime("lab", "open"))

@T.q(I, "Comments and formatting", """
Read a config with `#` and `;` comments and inline comments (`inline_comment_prefixes=("#",)`), and show the inline comment is stripped.""")
def _():
    import configparser
    text = "# AmeriMed config\n[er]\n; ER settings\nbeds = 20  # updated March\n"
    plain = configparser.ConfigParser()
    plain.read_string(text)
    inline = configparser.ConfigParser(inline_comment_prefixes=("#",))
    inline.read_string(text)
    print(repr(plain["er"]["beds"]), repr(inline["er"]["beds"]))

@T.q(I, "Preserving case", """
Preserve option-name case (e.g. for keys like `ICD10_Map`) by setting `cfg.optionxform = str` before reading.""")
def _():
    import configparser
    cfg = configparser.ConfigParser()
    cfg.optionxform = str
    cfg.read_string("[codes]\nICD10_Map = enabled\n")
    print(list(cfg["codes"]))

@T.q(I, "Multi-line values", """
Store a multi-line value (a list of allowed payers, one per indented line) and read it back as a list.""")
def _():
    import configparser
    cfg = configparser.ConfigParser()
    cfg.read_string("[billing]\npayers =\n    Medicare\n    Medicaid\n    Aetna\n    Cigna\n")
    print([p for p in cfg["billing"]["payers"].splitlines() if p])

@T.q(I, "Writing safely", """
Write the config atomically (write to a temp file then `os.replace`) and keep a `.bak` copy of the previous version.""")
def _():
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

@T.q(I, "Iterating", """
Iterate over all sections and options with types guessed (int, float, bool, str) using a helper `guess(value)`.""")
def _():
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

@T.q(I, "Defaults in code", """
Pass defaults to the constructor (`ConfigParser(defaults={...})`) and also use `cfg.read_dict` for code-level defaults that a file can override.""")
def _():
    import configparser
    cfg = configparser.ConfigParser(defaults={"log_level": "INFO"})
    cfg.read_dict({"er": {"beds": "20", "wait_limit_minutes": "45"}})
    cfg.read_string("[er]\nbeds = 28\n")
    print(cfg["er"]["beds"], cfg["er"]["wait_limit_minutes"], cfg["er"]["log_level"])

# ---------------- Advanced ----------------
@T.q(A, "Typed settings object", """
Build a `Settings` class that loads an INI file, validates it against a schema `{section: {option: (type, default, required)}}`, and exposes
attributes like `settings.database.port` (typed). Missing required values raise a clear error.""")
def _():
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

@T.q(A, "Secrets handling", """
Never store passwords in INI files. Load DB credentials where the INI has `password_env = AMERIMED_DB_PASSWORD` (the NAME of an env var) and
the code resolves it; mask the password when printing the config.""")
def _():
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

@T.q(A, "Hot reload", """
Implement a `ConfigWatcher` that reloads the INI file only when its modification time changes, and notifies callbacks with the changed keys
(`section.option`).""")
def _():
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

@T.q(A, "Config diff", """
Compare two INI files (production vs staging) and report added/removed/changed options per section, ignoring keys listed as secrets.""")
def _():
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

@T.q(A, "Generating config from templates", """
Generate per-site INI files (Austin, Houston, Dallas) from a template ConfigParser and a dict of site-specific overrides; each file must include
a header comment with the site name. Verify by reading them back.""")
def _():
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

@T.q(A, "INI vs TOML vs JSON", """
Load the same settings from INI (configparser), TOML (`tomllib`) and JSON. Show that TOML/JSON keep types (int, bool, lists) while INI returns
strings, and convert all three into the same typed dict.""")
def _():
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

@T.q(A, "Feature flags", """
Implement feature flags in a `[features]` section with rollout percentages (`new_portal = 25`), and a deterministic function
`enabled(feature, user_id)` that hashes the user id so the same user always gets the same answer. Show rollout counts for 1,000 users.""")
def _():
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

@T.q(A, "Custom interpolation", """
Subclass `configparser.Interpolation` to support `${ENV:VAR_NAME}` placeholders that read from environment variables (with an error when the
variable is missing).""")
def _():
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

@T.q(A, "Config documentation", """
Document every option automatically: parse comment lines that precede each option (`# beds: number of ER beds`) and print a table of
section, option, value and description.""")
def _():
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

@T.q(A, "Strict mode", """
Show `strict=True` (default) rejecting duplicate sections/options, and `strict=False` merging them (last value wins). Explain which is safer.""")
def _():
    import configparser
    text = "[er]\nbeds = 20\nbeds = 24\n[er]\nwait = 45\n"
    try:
        configparser.ConfigParser().read_string(text)
    except (configparser.DuplicateOptionError, configparser.DuplicateSectionError) as e:
        print(type(e).__name__)
    loose = configparser.ConfigParser(strict=False)
    loose.read_string(text)
    print(dict(loose["er"]))  # strict mode is safer: duplicate keys usually mean a copy-paste mistake

@T.q(A, "Testing with configs", """
Write a function `make_dsn(cfg)` and test it with several in-memory configs (no files) using `read_dict`, including a missing-port case that
uses the default port.""")
def _():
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

@T.q(A, "Migrating config formats", """
Migrate an old flat INI (`[settings]` with keys like `db_host`, `db_port`, `er_beds`) into the new sectioned format (`[database] host`,
`[er] beds`) based on key prefixes, keeping unknown keys under `[misc]`. Write and print the new file.""")
def _():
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

@T.q(A, "Concurrency-safe updates", """
Two processes might update the same INI. Implement `update_config(path, section, option, value)` that takes an exclusive lock file, re-reads
the latest file, applies the change and writes atomically. Simulate two sequential updates and show neither is lost.""")
def _():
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

@T.q(A, "Precedence with argparse", """
Combine argparse and configparser with clear precedence: command-line flag > environment variable > INI file > built-in default. Implement
`resolve(argv, env, ini_text)` for the ER `beds` setting and test all four levels.""")
def _():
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

@T.q(A, "Profiles", """
Support named profiles in one INI (`[profile dev]`, `[profile prod]`) like the AWS CLI does, with a `[default]`-style fallback section, and a
function `get(profile, key)` that falls back from the profile to the defaults.""")
def _():
    import configparser
    cfg = configparser.ConfigParser(default_section="common")
    cfg.read_string("[common]\nregion = us-central\nlog_level = INFO\n[profile dev]\ndb = localhost\nlog_level = DEBUG\n"
                    "[profile prod]\ndb = prod-db.internal\n")

    def get(profile, key):
        return cfg.get(f"profile {profile}", key)

    print(get("dev", "db"), get("dev", "log_level"), get("prod", "log_level"), get("prod", "region"))
    print([s.split()[1] for s in cfg.sections() if s.startswith("profile ")])
