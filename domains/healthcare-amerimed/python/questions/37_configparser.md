# 37 · configparser (INI files)

[All topics](README.md) · [Practice data](DATA_GUIDE.md) · Study material: [python-libraries/configparser](https://github.com/tinitiateprime/python/tree/main/python-libraries/configparser)

Subtopics: reading a config file, writing a config file, sections and options, typed getters (getint/getfloat/getboolean), fallbacks, the DEFAULT section and interpolation (basic and extended).

Most questions use this file as `amerimed.ini`:

```ini
[DEFAULT]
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
```

Put `amerimed.py` in the same folder as your answer file and start with `from amerimed import *` whenever a question uses PATIENTS, ENCOUNTERS, CLAIMS or the other practice data.

## Beginner

### CFG-B01 · Read config file

Read `amerimed.ini` with `ConfigParser().read(...)` and print the list of sections.

### CFG-B02 · Read config file

Print the database `host` and `port` using `cfg["database"]["host"]` and `cfg.get("database", "port")`.

### CFG-B03 · Typed getters

Read `port` as int, `tax_rate` as float and `divert_when_full` as bool with `getint`, `getfloat` and `getboolean`.

### CFG-B04 · DEFAULT section

Show that `hospital` from `[DEFAULT]` is available in every section (`cfg["er"]["hospital"]`).

### CFG-B05 · Options

List all options of the `[er]` section with `cfg.options("er")` (note: DEFAULT keys are included) and the items with `cfg.items("er")`.

### CFG-B06 · Fallbacks

Read a missing option `cfg.get("er", "max_wait", fallback="60")` and a missing section with fallback, without errors.

### CFG-B07 · Missing keys

Catch `configparser.NoOptionError` and `NoSectionError` when reading missing values without fallback.

### CFG-B08 · Write config file

Create a new config with sections `[icu]` (beds=12) and `[lab]` (open=07:00, close=19:00) and write it to `wards.ini`. Print the file.

### CFG-B09 · Modify config

Change the ER bed count to 24, add a new option `triage_nurses = 3`, and save the file. Re-read to confirm.

### CFG-B10 · Sections

Check `has_section("billing")`, `has_option("er", "beds")`, add a section `[pharmacy]` and remove `[billing]`.

### CFG-B11 · Values are strings

Show that values are always stored as strings: set `cfg["er"]["beds"] = "30"` works but `cfg.set("er", "beds", 30)` raises TypeError.

### CFG-B12 · Booleans

Show which strings `getboolean` accepts: `yes/no`, `true/false`, `on/off`, `1/0`, and catch the ValueError for `maybe`.

### CFG-B13 · Read from string

Read configuration from a string with `read_string` and print a value.

### CFG-B14 · Missing file

`cfg.read()` silently ignores missing files. Show that it returns the list of files actually read, and detect the missing one.

### CFG-B15 · Case sensitivity

Option names are case-insensitive by default. Show `cfg["database"]["HOST"]` works, and that written keys are lower-cased.

## Intermediate

### CFG-I01 · Basic interpolation

Use `%(name)s` interpolation: `[paths]` with `base = /data/amerimed`, `exports = %(base)s/exports`, `reports = %(exports)s/reports`. Print
the resolved reports path and the raw value with `raw=True`.

### CFG-I02 · Extended interpolation

Use `ExtendedInterpolation` to reference values from other sections: `${database:host}` in a `[urls]` section.

### CFG-I03 · Literal percent signs

A value contains `%` (e.g. `discount = 10%`). Show the interpolation error and fix it with `%%` or `interpolation=None`.

### CFG-I04 · Config to typed dataclass

Load the `[er]` section into a dataclass `ErSettings(wait_limit_minutes: int, beds: int, divert_when_full: bool)` with proper types.

### CFG-I05 · Layered configs

Read a base config and a site override (`austin.ini` with `[er] beds = 32`) in one `read([...])` call — later files override earlier ones.

### CFG-I06 · Environment overrides

Override config values from environment variables named `AMERIMED_<SECTION>_<OPTION>` (e.g. `AMERIMED_DATABASE_HOST`). Apply overrides after
reading the file.

### CFG-I07 · Config to dict

Convert the whole config into a nested dict `{section: {option: value}}` (excluding DEFAULT keys from each section) for JSON logging.

### CFG-I08 · Validation

Validate required settings: each section must contain listed keys, and ports must be 1-65535. Report all problems instead of failing on the
first.

### CFG-I09 · Custom converters

Register custom converters with `ConfigParser(converters={"list": ..., "time": ...})` so you can call `cfg.getlist("lab", "tests")` and
`cfg.gettime("lab", "open")`.

### CFG-I10 · Comments and formatting

Read a config with `#` and `;` comments and inline comments (`inline_comment_prefixes=("#",)`), and show the inline comment is stripped.

### CFG-I11 · Preserving case

Preserve option-name case (e.g. for keys like `ICD10_Map`) by setting `cfg.optionxform = str` before reading.

### CFG-I12 · Multi-line values

Store a multi-line value (a list of allowed payers, one per indented line) and read it back as a list.

### CFG-I13 · Writing safely

Write the config atomically (write to a temp file then `os.replace`) and keep a `.bak` copy of the previous version.

### CFG-I14 · Iterating

Iterate over all sections and options with types guessed (int, float, bool, str) using a helper `guess(value)`.

### CFG-I15 · Defaults in code

Pass defaults to the constructor (`ConfigParser(defaults={...})`) and also use `cfg.read_dict` for code-level defaults that a file can override.

## Advanced

### CFG-A01 · Typed settings object

Build a `Settings` class that loads an INI file, validates it against a schema `{section: {option: (type, default, required)}}`, and exposes
attributes like `settings.database.port` (typed). Missing required values raise a clear error.

### CFG-A02 · Secrets handling

Never store passwords in INI files. Load DB credentials where the INI has `password_env = AMERIMED_DB_PASSWORD` (the NAME of an env var) and
the code resolves it; mask the password when printing the config.

### CFG-A03 · Hot reload

Implement a `ConfigWatcher` that reloads the INI file only when its modification time changes, and notifies callbacks with the changed keys
(`section.option`).

### CFG-A04 · Config diff

Compare two INI files (production vs staging) and report added/removed/changed options per section, ignoring keys listed as secrets.

### CFG-A05 · Generating config from templates

Generate per-site INI files (Austin, Houston, Dallas) from a template ConfigParser and a dict of site-specific overrides; each file must include
a header comment with the site name. Verify by reading them back.

### CFG-A06 · INI vs TOML vs JSON

Load the same settings from INI (configparser), TOML (`tomllib`) and JSON. Show that TOML/JSON keep types (int, bool, lists) while INI returns
strings, and convert all three into the same typed dict.

### CFG-A07 · Feature flags

Implement feature flags in a `[features]` section with rollout percentages (`new_portal = 25`), and a deterministic function
`enabled(feature, user_id)` that hashes the user id so the same user always gets the same answer. Show rollout counts for 1,000 users.

### CFG-A08 · Custom interpolation

Subclass `configparser.Interpolation` to support `${ENV:VAR_NAME}` placeholders that read from environment variables (with an error when the
variable is missing).

### CFG-A09 · Config documentation

Document every option automatically: parse comment lines that precede each option (`# beds: number of ER beds`) and print a table of
section, option, value and description.

### CFG-A10 · Strict mode

Show `strict=True` (default) rejecting duplicate sections/options, and `strict=False` merging them (last value wins). Explain which is safer.

### CFG-A11 · Testing with configs

Write a function `make_dsn(cfg)` and test it with several in-memory configs (no files) using `read_dict`, including a missing-port case that
uses the default port.

### CFG-A12 · Migrating config formats

Migrate an old flat INI (`[settings]` with keys like `db_host`, `db_port`, `er_beds`) into the new sectioned format (`[database] host`,
`[er] beds`) based on key prefixes, keeping unknown keys under `[misc]`. Write and print the new file.

### CFG-A13 · Concurrency-safe updates

Two processes might update the same INI. Implement `update_config(path, section, option, value)` that takes an exclusive lock file, re-reads
the latest file, applies the change and writes atomically. Simulate two sequential updates and show neither is lost.

### CFG-A14 · Precedence with argparse

Combine argparse and configparser with clear precedence: command-line flag > environment variable > INI file > built-in default. Implement
`resolve(argv, env, ini_text)` for the ER `beds` setting and test all four levels.

### CFG-A15 · Profiles

Support named profiles in one INI (`[profile dev]`, `[profile prod]`) like the AWS CLI does, with a `[default]`-style fallback section, and a
function `get(profile, key)` that falls back from the profile to the defaults.

## Expert

Expert questions are job-ready challenges: each one combines several ideas, has traps in the data and ends with **acceptance checks**. Paste the checks under your answer and run it: if every `assert` passes, your answer is correct.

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
