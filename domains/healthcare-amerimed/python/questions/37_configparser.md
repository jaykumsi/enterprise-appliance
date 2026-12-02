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
