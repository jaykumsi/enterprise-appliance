# 41 · argparse (Command-Line Interfaces) — instructor solutions

[Instructor index](README.md) · [Student questions](../questions/41_argparse.md) · Source: [41_argparse.py](41_argparse.py)

Reference answers only: any answer that produces the same result is acceptable. Output shown is from an actual run against `amerimed.py`.

## Helpers used in these answers

Some answers call these small helpers (sample files, setup). Define them first when running an answer on its own.

```python
def _run(parser, argv):
    """Parse argv; return the namespace, or the error text when argparse exits (helper used by the answers)."""
    import contextlib
    import io
    err = io.StringIO()
    try:
        with contextlib.redirect_stderr(err):
            return parser.parse_args(argv)
    except SystemExit as e:
        return f"exit {e.code}: " + (err.getvalue().strip().splitlines()[-1] if err.getvalue().strip() else "")
```

## Beginner

### ARG-B01 · Positional argument

Create a parser with one positional argument `patient_id` (type int) and parse `["101"]`. Print the value and its type.

```python
import argparse
p = argparse.ArgumentParser(description="Look up a patient")
p.add_argument("patient_id", type=int)
args = p.parse_args(["101"])
print(args.patient_id, type(args.patient_id).__name__)
```

Output:

```text
101 int
```

### ARG-B02 · Optional argument

Add an optional `--ward` argument with default `"ER"` and parse `[]` and `["--ward", "ICU"]`.

```python
import argparse
p = argparse.ArgumentParser()
p.add_argument("--ward", default="ER")
print(p.parse_args([]).ward, p.parse_args(["--ward", "ICU"]).ward)
```

Output:

```text
ER ICU
```

### ARG-B03 · Flags

Add a `--verbose` flag (`action="store_true"`) and a short alias `-v`. Parse with and without it.

```python
import argparse
p = argparse.ArgumentParser()
p.add_argument("-v", "--verbose", action="store_true")
print(p.parse_args([]).verbose, p.parse_args(["-v"]).verbose)
```

Output:

```text
False True
```

### ARG-B04 · Choices

Restrict `--status` to `Paid`, `Denied`, `Pending` with `choices`. Parse a valid and an invalid value (catch the exit).

```python
import argparse
p = argparse.ArgumentParser(prog="claims")
p.add_argument("--status", choices=["Paid", "Denied", "Pending"])
print(_run(p, ["--status", "Denied"]).status)
print(_run(p, ["--status", "Lost"]))
```

Output:

```text
Denied
exit 2: claims: error: argument --status: invalid choice: 'Lost' (choose from 'Paid', 'Denied', 'Pending')
```

### ARG-B05 · Type conversion

Add `--min-charge` with `type=float`. Show that argparse converts `"1000"` to 1000.0 and rejects `"abc"`. Note the attribute name `min_charge`.

```python
import argparse
p = argparse.ArgumentParser(prog="report")
p.add_argument("--min-charge", type=float, default=0.0)
print(_run(p, ["--min-charge", "1000"]).min_charge)
print(_run(p, ["--min-charge", "abc"]))
```

Output:

```text
1000.0
exit 2: report: error: argument --min-charge: invalid float value: 'abc'
```

### ARG-B06 · Required options

Make `--date` a required option and show the error when it's missing.

```python
import argparse
p = argparse.ArgumentParser(prog="census")
p.add_argument("--date", required=True)
print(_run(p, []))
```

Output:

```text
exit 2: census: error: the following arguments are required: --date
```

### ARG-B07 · Help text

Write help strings for each argument and print the generated help with `format_help()`.

```python
import argparse
p = argparse.ArgumentParser(prog="census", description="Print the AmeriMed daily census")
p.add_argument("ward", help="ward name, e.g. ICU")
p.add_argument("--date", help="census date YYYY-MM-DD (default: today)")
print(p.format_help())
```

Output:

```text
usage: census [-h] [--date DATE] ward

Print the AmeriMed daily census

positional arguments:
  ward         ward name, e.g. ICU

options:
  -h, --help   show this help message and exit
  --date DATE  census date YYYY-MM-DD (default: today)
```

### ARG-B08 · nargs

Accept one or more patient ids with `nargs="+"` and type int: parse `["101", "103", "105"]`.

```python
import argparse
p = argparse.ArgumentParser()
p.add_argument("patient_ids", nargs="+", type=int)
print(p.parse_args(["101", "103", "105"]).patient_ids)
```

Output:

```text
[101, 103, 105]
```

### ARG-B09 · Optional positional

Use `nargs="?"` with a default so a positional `ward` is optional. Parse `[]` and `["ICU"]`.

```python
import argparse
p = argparse.ArgumentParser()
p.add_argument("ward", nargs="?", default="ER")
print(p.parse_args([]).ward, p.parse_args(["ICU"]).ward)
```

Output:

```text
ER ICU
```

### ARG-B10 · Using the arguments

Write a CLI `find_patients` with `--state` and `--insurance` filters (both optional). Parse `["--state", "TX"]` and print matching names from
PATIENTS.

```python
import argparse
from amerimed import PATIENTS
p = argparse.ArgumentParser()
p.add_argument("--state")
p.add_argument("--insurance")
args = p.parse_args(["--state", "TX"])
print([x["name"] for x in PATIENTS if args.state in (None, x["state"]) and args.insurance in (None, x["insurance"])])
```

Output:

```text
['Maria Lopez', 'Emily Davis']
```

### ARG-B11 · Count action

Use `action="count"` for `-v` so `-vv` means verbosity 2. Parse `[]`, `["-v"]` and `["-vvv"]`.

```python
import argparse
p = argparse.ArgumentParser()
p.add_argument("-v", action="count", default=0)
print([p.parse_args(a).v for a in ([], ["-v"], ["-vvv"])])
```

Output:

```text
[0, 1, 3]
```

### ARG-B12 · Append action

Use `action="append"` so `--code I10 --code E11.9` collects a list of diagnosis codes.

```python
import argparse
p = argparse.ArgumentParser()
p.add_argument("--code", action="append", default=[])
print(p.parse_args(["--code", "I10", "--code", "E11.9"]).code)
```

Output:

```text
['I10', 'E11.9']
```

### ARG-B13 · dest and metavar

Use `dest="pid"` and `metavar="ID"` for an option `--patient` and show both in parsing and in the usage line.

```python
import argparse
p = argparse.ArgumentParser(prog="chart")
p.add_argument("--patient", dest="pid", metavar="ID", type=int)
print(p.parse_args(["--patient", "104"]).pid, p.format_usage().strip())
```

Output:

```text
104 usage: chart [-h] [--patient ID]
```

### ARG-B14 · Namespace to dict

Convert the parsed arguments to a dict with `vars(args)`.

```python
import argparse
p = argparse.ArgumentParser()
p.add_argument("--ward", default="ER")
p.add_argument("--beds", type=int, default=20)
print(vars(p.parse_args(["--beds", "24"])))
```

Output:

```text
{'ward': 'ER', 'beds': 24}
```

### ARG-B15 · Version option

Add `--version` with `action="version"`, and show it prints the version and exits.

```python
import argparse
import contextlib
import io
p = argparse.ArgumentParser(prog="amerimed-cli")
p.add_argument("--version", action="version", version="%(prog)s 1.2.0")
out = io.StringIO()
try:
    with contextlib.redirect_stdout(out):
        p.parse_args(["--version"])
except SystemExit as e:
    print(out.getvalue().strip(), "| exit code", e.code)
```

Output:

```text
amerimed-cli 1.2.0 | exit code 0
```

## Intermediate

### ARG-I01 · Custom types

Write a custom type function `iso_date(text)` that returns a `date` or raises `argparse.ArgumentTypeError`. Use it for `--from` and `--to` options
(note `from` is a keyword: use `dest="start"`).

```python
import argparse
from datetime import date

def iso_date(text):
    try:
        return date.fromisoformat(text)
    except ValueError:
        raise argparse.ArgumentTypeError(f"not a date: {text!r} (use YYYY-MM-DD)")

p = argparse.ArgumentParser(prog="report")
p.add_argument("--from", dest="start", type=iso_date)
p.add_argument("--to", dest="end", type=iso_date)
a = _run(p, ["--from", "2024-01-01", "--to", "2024-03-31"])
print(a.start, a.end, "|", _run(p, ["--from", "01/01/2024"]))
```

Output:

```text
2024-01-01 2024-03-31 | exit 2: report: error: argument --from: not a date: '01/01/2024' (use YYYY-MM-DD)
```

### ARG-I02 · Validation after parsing

After parsing `--from` and `--to` dates, check `start <= end` and call `parser.error(...)` otherwise. Show the error.

```python
import argparse
from datetime import date
p = argparse.ArgumentParser(prog="report")
p.add_argument("--from", dest="start", type=date.fromisoformat, required=True)
p.add_argument("--to", dest="end", type=date.fromisoformat, required=True)

def parse(argv):
    args = p.parse_args(argv)
    if args.start > args.end:
        p.error("--from must be on or before --to")
    return args

import contextlib
import io
err = io.StringIO()
try:
    with contextlib.redirect_stderr(err):
        parse(["--from", "2024-03-31", "--to", "2024-01-01"])
except SystemExit:
    print(err.getvalue().strip().splitlines()[-1])
```

Output:

```text
report: error: --from must be on or before --to
```

### ARG-I03 · Mutually exclusive

Add a mutually exclusive group so the user gives either `--patient ID` or `--all`, not both (and one is required).

```python
import argparse
p = argparse.ArgumentParser(prog="export")
g = p.add_mutually_exclusive_group(required=True)
g.add_argument("--patient", type=int)
g.add_argument("--all", action="store_true")
print(_run(p, ["--all"]), "|", _run(p, ["--patient", "101", "--all"]), "|", _run(p, []))
```

Output:

```text
Namespace(patient=None, all=True) | exit 2: export: error: argument --all: not allowed with argument --patient | exit 2: export: error: one of the arguments --patient --all is required
```

### ARG-I04 · Subcommands

Build a CLI with subcommands `patients` (with `--state`) and `claims` (with `--status`) using `add_subparsers(dest="command", required=True)`.
Parse examples for each.

```python
import argparse
p = argparse.ArgumentParser(prog="amerimed")
sub = p.add_subparsers(dest="command", required=True)
pp = sub.add_parser("patients", help="list patients")
pp.add_argument("--state")
pc = sub.add_parser("claims", help="list claims")
pc.add_argument("--status", choices=["Paid", "Denied", "Pending"])
print(vars(p.parse_args(["patients", "--state", "NY"])), vars(p.parse_args(["claims", "--status", "Denied"])))
```

Output:

```text
{'command': 'patients', 'state': 'NY'} {'command': 'claims', 'status': 'Denied'}
```

### ARG-I05 · Dispatching subcommands

Attach a handler function to each subparser with `set_defaults(func=...)` and call `args.func(args)` after parsing. Implement handlers that query
PATIENTS and CLAIMS.

```python
import argparse
from amerimed import CLAIMS, PATIENTS

def cmd_patients(args):
    return [p["name"] for p in PATIENTS if args.state in (None, p["state"])]

def cmd_claims(args):
    return [c["claim_id"] for c in CLAIMS if args.status in (None, c["status"])]

p = argparse.ArgumentParser(prog="amerimed")
sub = p.add_subparsers(dest="command", required=True)
sp = sub.add_parser("patients")
sp.add_argument("--state")
sp.set_defaults(func=cmd_patients)
sc = sub.add_parser("claims")
sc.add_argument("--status")
sc.set_defaults(func=cmd_claims)
for argv in (["patients", "--state", "CA"], ["claims", "--status", "Denied"]):
    args = p.parse_args(argv)
    print(argv[0], args.func(args))
```

Output:

```text
patients ['Robert Chen', 'Sofia Rossi']
claims ['C-5003', 'C-5008']
```

### ARG-I06 · File arguments

Use `type=argparse.FileType("r")` for an input file argument (create the file first) and read it. Then show the modern alternative
`type=pathlib.Path` and opening it yourself.

```python
import argparse
from pathlib import Path
Path("ids.txt").write_text("101\n104\n")
p = argparse.ArgumentParser()
p.add_argument("infile", type=argparse.FileType("r"))
args = p.parse_args(["ids.txt"])
print(args.infile.read().split())
args.infile.close()
p2 = argparse.ArgumentParser()
p2.add_argument("infile", type=Path)
print(p2.parse_args(["ids.txt"]).infile.read_text().split())
```

Output:

```text
['101', '104']
['101', '104']
```

### ARG-I07 · Boolean options

Support `--divert/--no-divert` with `argparse.BooleanOptionalAction` (default None meaning "use config"). Parse three cases.

```python
import argparse
p = argparse.ArgumentParser()
p.add_argument("--divert", action=argparse.BooleanOptionalAction, default=None)
print([p.parse_args(a).divert for a in ([], ["--divert"], ["--no-divert"])])
```

Output:

```text
[None, True, False]
```

### ARG-I08 · Argument groups

Organise help output with `add_argument_group`: a "filters" group and an "output" group. Print the help.

```python
import argparse
p = argparse.ArgumentParser(prog="claims-report")
filters = p.add_argument_group("filters")
filters.add_argument("--payer")
filters.add_argument("--status")
output = p.add_argument_group("output")
output.add_argument("--format", choices=["csv", "json"], default="csv")
print(p.format_help())
```

Output:

```text
usage: claims-report [-h] [--payer PAYER] [--status STATUS]
                     [--format {csv,json}]

options:
  -h, --help           show this help message and exit

filters:
  --payer PAYER
  --status STATUS

output:
  --format {csv,json}
```

### ARG-I09 · Environment defaults

Use environment variables as defaults: `--db-host` defaults to `os.environ.get("AMERIMED_DB_HOST", "localhost")`. Show default, env and CLI
precedence.

```python
import argparse
import os

def build():
    p = argparse.ArgumentParser()
    p.add_argument("--db-host", default=os.environ.get("AMERIMED_DB_HOST", "localhost"))
    return p

print(build().parse_args([]).db_host)
os.environ["AMERIMED_DB_HOST"] = "env-db"
print(build().parse_args([]).db_host, build().parse_args(["--db-host", "cli-db"]).db_host)
del os.environ["AMERIMED_DB_HOST"]
```

Output:

```text
localhost
env-db cli-db
```

### ARG-I10 · parse_known_args

Use `parse_known_args` to accept your own options and pass unknown ones through to another tool (e.g. extra `--sql-debug` flags).

```python
import argparse
p = argparse.ArgumentParser()
p.add_argument("--ward")
args, rest = p.parse_known_args(["--ward", "ICU", "--sql-debug", "--timeout=5"])
print(args.ward, rest)
```

Output:

```text
ICU ['--sql-debug', '--timeout=5']
```

### ARG-I11 · Testing a CLI

Write `main(argv=None) -> int` for a `copay` CLI (`charge`, `--rate` default 0.2) that prints the copay and returns 0, or returns 2 on invalid
input. Call it with several argv lists.

```python
import argparse
import contextlib
import io

def main(argv=None):
    p = argparse.ArgumentParser(prog="copay")
    p.add_argument("charge", type=float)
    p.add_argument("--rate", type=float, default=0.2)
    try:
        with contextlib.redirect_stderr(io.StringIO()):
            args = p.parse_args(argv)
    except SystemExit as e:
        return e.code
    print(round(args.charge * args.rate, 2))
    return 0

print([main(["180"]), main(["5400", "--rate", "0.1"]), main(["lots"])])
```

Output:

```text
36.0
540.0
[0, 0, 2]
```

### ARG-I12 · Fromfile arguments

Let users put long argument lists in a file using `fromfile_prefix_chars="@"` (`@args.txt`). Create the file and parse it.

```python
import argparse
with open("args.txt", "w") as f:
    f.write("--state\nTX\n--insurance\nAetna\n")
p = argparse.ArgumentParser(fromfile_prefix_chars="@")
p.add_argument("--state")
p.add_argument("--insurance")
print(vars(p.parse_args(["@args.txt"])))
```

Output:

```text
{'state': 'TX', 'insurance': 'Aetna'}
```

### ARG-I13 · Custom actions

Write a custom `argparse.Action` that splits a comma-separated value into a list of upper-case codes (`--codes i10,e11.9`).

```python
import argparse

class CsvList(argparse.Action):
    def __call__(self, parser, namespace, values, option_string=None):
        setattr(namespace, self.dest, [v.strip().upper() for v in values.split(",") if v.strip()])

p = argparse.ArgumentParser()
p.add_argument("--codes", action=CsvList, default=[])
print(p.parse_args(["--codes", "i10, e11.9,,r50.9"]).codes)
```

Output:

```text
['I10', 'E11.9', 'R50.9']
```

### ARG-I14 · Range-checked types

Write a type factory `int_range(lo, hi)` returning a type function that validates the range. Use it for `--beds` (1-500) and `--pain` (0-10).

```python
import argparse

def int_range(lo, hi):
    def check(text):
        value = int(text)
        if not lo <= value <= hi:
            raise argparse.ArgumentTypeError(f"must be between {lo} and {hi}")
        return value
    return check

p = argparse.ArgumentParser(prog="x")
p.add_argument("--beds", type=int_range(1, 500))
p.add_argument("--pain", type=int_range(0, 10))
print(vars(_run(p, ["--beds", "20", "--pain", "7"])), "|", _run(p, ["--pain", "11"]))
```

Output:

```text
{'beds': 20, 'pain': 7} | exit 2: x: error: argument --pain: must be between 0 and 10
```

### ARG-I15 · Help formatting

Use `formatter_class=argparse.ArgumentDefaultsHelpFormatter` so defaults appear automatically in the help, and add an `epilog` with an example.

```python
import argparse
p = argparse.ArgumentParser(prog="census", formatter_class=argparse.ArgumentDefaultsHelpFormatter,
                            epilog="example: census ICU --days 7")
p.add_argument("ward", help="ward name")
p.add_argument("--days", type=int, default=1, help="number of days")
print(p.format_help())
```

Output:

```text
usage: census [-h] [--days DAYS] ward

positional arguments:
  ward         ward name

options:
  -h, --help   show this help message and exit
  --days DAYS  number of days (default: 1)

example: census ICU --days 7
```

## Advanced

### ARG-A01 · Complete CLI

Build a complete `amerimed` CLI with subcommands: `patients list [--state] [--format csv|json]`, `patients show ID`, `claims summary [--by payer|status]`.
Implement handlers, output CSV/JSON, return exit codes (0 ok, 1 not found), and run several commands.

```python
import sys
import argparse
import contextlib
import csv
import io
import json
from amerimed import CLAIMS, PATIENTS

def emit(rows, fmt):
    if fmt == "json":
        print(json.dumps(rows))
    else:
        w = csv.DictWriter(sys.stdout, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)

def patients_list(a):
    emit([{"id": p["patient_id"], "name": p["name"]} for p in PATIENTS if a.state in (None, p["state"])], a.format)
    return 0

def patients_show(a):
    p = next((x for x in PATIENTS if x["patient_id"] == a.id), None)
    if p is None:
        print(f"patient {a.id} not found")
        return 1
    print(json.dumps(p))
    return 0

def claims_summary(a):
    totals = {}
    for c in CLAIMS:
        totals[c[a.by]] = round(totals.get(c[a.by], 0) + c["billed"], 2)
    print(json.dumps(totals))
    return 0

def build():
    p = argparse.ArgumentParser(prog="amerimed")
    sub = p.add_subparsers(dest="area", required=True)
    pat = sub.add_parser("patients").add_subparsers(dest="action", required=True)
    pl = pat.add_parser("list")
    pl.add_argument("--state")
    pl.add_argument("--format", choices=["csv", "json"], default="csv")
    pl.set_defaults(func=patients_list)
    ps = pat.add_parser("show")
    ps.add_argument("id", type=int)
    ps.set_defaults(func=patients_show)
    cl = sub.add_parser("claims").add_subparsers(dest="action", required=True)
    cs = cl.add_parser("summary")
    cs.add_argument("--by", choices=["payer", "status"], default="payer")
    cs.set_defaults(func=claims_summary)
    return p

def main(argv):
    args = build().parse_args(argv)
    return args.func(args)

for argv in (["patients", "list", "--state", "TX"], ["patients", "show", "999"], ["claims", "summary", "--by", "status"]):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = main(argv)
    print(" ".join(argv), "->", code, out.getvalue().strip().replace("\n", " / "))
```

Output:

```text
patients list --state TX -> 0 id,name / 101,Maria Lopez / 105,Emily Davis
patients show 999 -> 1 patient 999 not found
claims summary --by status -> 0 {"Paid": 8150.0, "Denied": 2230.5, "Pending": 8900.0}
```

### ARG-A02 · Config file + CLI

Combine a JSON config file with CLI args: `--config path` is parsed first with a minimal parser (`parse_known_args`), its values become defaults via
`parser.set_defaults(**config)`, then the full parse lets CLI flags override. Demonstrate the precedence.

```python
import argparse
import json
json.dump({"ward": "ICU", "days": 7}, open("report.json", "w"))

def parse(argv):
    pre = argparse.ArgumentParser(add_help=False)
    pre.add_argument("--config")
    known, rest = pre.parse_known_args(argv)
    p = argparse.ArgumentParser(parents=[pre])
    p.add_argument("--ward", default="ER")
    p.add_argument("--days", type=int, default=1)
    if known.config:
        p.set_defaults(**json.load(open(known.config)))
    return p.parse_args(argv)

print(vars(parse([])), vars(parse(["--config", "report.json"])), vars(parse(["--config", "report.json", "--days", "30"])))
```

Output:

```text
{'config': None, 'ward': 'ER', 'days': 1} {'config': 'report.json', 'ward': 'ICU', 'days': 7} {'config': 'report.json', 'ward': 'ICU', 'days': 30}
```

### ARG-A03 · Parent parsers

Share common options (`--verbose`, `--db-host`) across several subcommands with a parent parser (`add_help=False`, then `parents=[common]`). Show
each subcommand accepts the common options.

```python
import argparse
common = argparse.ArgumentParser(add_help=False)
common.add_argument("-v", "--verbose", action="store_true")
common.add_argument("--db-host", default="localhost")
p = argparse.ArgumentParser(prog="amerimed")
sub = p.add_subparsers(dest="cmd", required=True)
for name in ("import", "export", "audit"):
    sub.add_parser(name, parents=[common])
print(vars(p.parse_args(["import", "-v"])), vars(p.parse_args(["audit", "--db-host", "prod"])))
```

Output:

```text
{'cmd': 'import', 'verbose': True, 'db_host': 'localhost'} {'cmd': 'audit', 'verbose': False, 'db_host': 'prod'}
```

### ARG-A04 · Interactive fallback

If a required value isn't given on the command line, prompt for it interactively (but only when stdin is a TTY; otherwise error). Simulate with a
fake `isatty` and a fake input function.

```python
import argparse

def parse(argv, isatty, ask):
    p = argparse.ArgumentParser(prog="discharge")
    p.add_argument("--patient", type=int)
    args = p.parse_args(argv)
    if args.patient is None:
        if not isatty():
            return "error: --patient is required in non-interactive mode"
        args.patient = int(ask("Patient id: "))
    return args.patient

print(parse(["--patient", "101"], lambda: False, None), parse([], lambda: True, lambda prompt: "104"),
      parse([], lambda: False, None))
```

Output:

```text
101 104 error: --patient is required in non-interactive mode
```

### ARG-A05 · Dry-run and confirmation

Implement a destructive command `purge-old-encounters --before DATE [--dry-run] [--yes]`: list what would be deleted; without `--yes` ask for
confirmation (fake input); with `--dry-run` never delete. Run three scenarios on a copy of ENCOUNTERS.

```python
import argparse
import copy
from datetime import date
from amerimed import ENCOUNTERS

def run(argv, answer="n"):
    p = argparse.ArgumentParser(prog="purge")
    p.add_argument("--before", type=date.fromisoformat, required=True)
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--yes", action="store_true")
    a = p.parse_args(argv)
    data = copy.deepcopy(ENCOUNTERS)
    doomed = [e["encounter_id"] for e in data if date.fromisoformat(e["date"]) < a.before and e["status"] == "Closed"]
    if a.dry_run:
        return f"would delete {doomed}"
    if not a.yes and answer.lower() != "y":
        return "cancelled"
    data = [e for e in data if e["encounter_id"] not in doomed]
    return f"deleted {len(doomed)}, {len(data)} left"

print(run(["--before", "2024-02-01", "--dry-run"]))
print(run(["--before", "2024-02-01"], answer="n"))
print(run(["--before", "2024-02-01", "--yes"]))
```

Output:

```text
would delete [1001, 1002, 1003]
cancelled
deleted 3, 7 left
```

### ARG-A06 · Exit codes and errors

Design consistent exit codes for a CLI (0 success, 1 not found, 2 usage error, 3 external failure) and a top-level `main` that maps exceptions to
codes and prints user-friendly messages to stderr. Test each path.

```python
import sys
import argparse
import contextlib
import io

class NotFound(Exception):
    pass

class ExternalFailure(Exception):
    pass

def lookup(pid):
    if pid == 999:
        raise NotFound(f"patient {pid} not found")
    if pid == 500:
        raise ExternalFailure("EHR service unavailable")
    return f"patient {pid}"

def main(argv):
    p = argparse.ArgumentParser(prog="lookup")
    p.add_argument("pid", type=int)
    err = io.StringIO()
    with contextlib.redirect_stderr(err):
        try:
            args = p.parse_args(argv)
            print(lookup(args.pid))
            return 0, ""
        except SystemExit as e:
            return e.code, "usage error"
        except NotFound as e:
            print(f"error: {e}", file=sys.stderr)
            return 1, err.getvalue().strip()
        except ExternalFailure as e:
            print(f"error: {e} (try again later)", file=sys.stderr)
            return 3, err.getvalue().strip()

for argv in (["101"], ["999"], ["abc"], ["500"]):
    print(argv, main(argv))
```

Output:

```text
patient 101
['101'] (0, '')
['999'] (1, 'error: patient 999 not found')
['abc'] (2, 'usage error')
['500'] (3, 'error: EHR service unavailable (try again later)')
```

### ARG-A07 · Generating docs from the parser

Walk a parser's actions (`parser._actions`) to generate Markdown documentation listing each option, its type, default, choices and help. (Private
attribute: acceptable for tooling.)

```python
import argparse
p = argparse.ArgumentParser(prog="claims-report")
p.add_argument("--payer", help="filter by payer")
p.add_argument("--status", choices=["Paid", "Denied", "Pending"], help="filter by status")
p.add_argument("--min", type=float, default=0.0, help="minimum billed amount")
print("| Option | Type | Default | Choices | Help |\n|---|---|---|---|---|")
for act in p._actions:
    if isinstance(act, argparse._HelpAction):
        continue
    typ = getattr(act.type, "__name__", "str")
    print(f"| {', '.join(act.option_strings)} | {typ} | {act.default} | {act.choices or ''} | {act.help} |")
```

Output:

```text
| Option | Type | Default | Choices | Help |
|---|---|---|---|---|
| --payer | str | None |  | filter by payer |
| --status | str | None | ['Paid', 'Denied', 'Pending'] | filter by status |
| --min | float | 0.0 |  | minimum billed amount |
```

### ARG-A08 · Plugin subcommands

Discover subcommands from a registry populated by a decorator `@command("name", help=...)` where each command function also declares its arguments
via a `configure(parser)` attribute. Build the parser dynamically and run two commands.

```python
import argparse
from amerimed import ENCOUNTERS, PROVIDERS
COMMANDS = {}

def command(name, help=""):
    def deco(fn):
        COMMANDS[name] = (fn, help)
        return fn
    return deco

@command("open-encounters", help="list open encounters")
def open_encounters(args):
    return [e["encounter_id"] for e in ENCOUNTERS if e["status"] == "Open" and args.type in (None, e["type"])]

open_encounters.configure = lambda p: p.add_argument("--type")

@command("providers", help="list providers")
def providers(args):
    return [p["name"] for p in PROVIDERS if args.specialty in (None, p["specialty"])]

providers.configure = lambda p: p.add_argument("--specialty")

parser = argparse.ArgumentParser(prog="amerimed")
sub = parser.add_subparsers(dest="cmd", required=True)
for name, (fn, help_text) in COMMANDS.items():
    sp = sub.add_parser(name, help=help_text)
    fn.configure(sp)
    sp.set_defaults(func=fn)
for argv in (["open-encounters", "--type", "Outpatient"], ["providers", "--specialty", "Cardiology"]):
    args = parser.parse_args(argv)
    print(argv[0], args.func(args))
```

Output:

```text
open-encounters [1008, 1010]
providers ['Dr. Priya Nair']
```

### ARG-A09 · Typed arguments with dataclass

Generate an argparse parser automatically from a dataclass (`ReportOptions` with typed fields and defaults; `bool` fields become flags), parse
argv into a dataclass instance.

```python
import argparse
from dataclasses import MISSING, dataclass, fields

@dataclass
class ReportOptions:
    ward: str
    days: int = 7
    include_discharged: bool = False
    min_charge: float = 0.0

def parser_for(cls):
    p = argparse.ArgumentParser(prog=cls.__name__.lower())
    for f in fields(cls):
        flag = "--" + f.name.replace("_", "-")
        if f.type is bool:
            p.add_argument(flag, action="store_true")
        elif f.default is MISSING:
            p.add_argument(flag, type=f.type, required=True)
        else:
            p.add_argument(flag, type=f.type, default=f.default)
    return p

def parse(cls, argv):
    return cls(**vars(parser_for(cls).parse_args(argv)))

print(parse(ReportOptions, ["--ward", "ICU", "--include-discharged", "--min-charge", "500"]))
```

Output:

```text
_.<locals>.ReportOptions(ward='ICU', days=7, include_discharged=True, min_charge=500.0)
```

### ARG-A10 · Shell completion data

Produce data a shell completion script could use: for a parser with subcommands, return a dict mapping each subcommand to its option strings, and a
function `complete(words)` that suggests the next options for a partial command line.

```python
import argparse
p = argparse.ArgumentParser(prog="amerimed")
sub = p.add_subparsers(dest="cmd")
a = sub.add_parser("patients")
a.add_argument("--state")
a.add_argument("--insurance")
b = sub.add_parser("claims")
b.add_argument("--status")
tree = {name: [o for act in sp._actions for o in act.option_strings if o.startswith("--")]
        for name, sp in sub.choices.items()}

def complete(words):
    if not words:
        return sorted(tree)
    cmd, *rest = words
    if cmd not in tree:
        return [c for c in tree if c.startswith(cmd)]
    prefix = rest[-1] if rest and rest[-1].startswith("-") else "--"
    return [o for o in tree[cmd] if o.startswith(prefix) and o not in rest]

print(tree)
print(complete([]), complete(["pat"]), complete(["patients", "--st"]), complete(["claims"]))
```

Output:

```text
{'patients': ['--help', '--state', '--insurance'], 'claims': ['--help', '--status']}
['claims', 'patients'] ['patients'] ['--state'] ['--help', '--status']
```

### ARG-A11 · Batch mode

Make a CLI that accepts patient ids either as arguments or from stdin (when no ids are given and `-` or nothing is passed), processes each, and
prints a summary line. Test both modes with a fake stdin.

```python
import argparse
import io
from amerimed import PATIENTS
names = {p["patient_id"]: p["name"] for p in PATIENTS}

def main(argv, stdin):
    p = argparse.ArgumentParser(prog="names")
    p.add_argument("ids", nargs="*")
    args = p.parse_args(argv)
    raw = args.ids if args.ids and args.ids != ["-"] else stdin.read().split()
    found = [names.get(int(i), "?") for i in raw]
    return f"{len(found)} ids, {found.count('?')} unknown: {found}"

print(main(["101", "999"], io.StringIO("")))
print(main([], io.StringIO("103\n104\n")))
```

Output:

```text
2 ids, 1 unknown: ['Maria Lopez', '?']
2 ids, 0 unknown: ['Aisha Khan', 'Robert Chen']
```

### ARG-A12 · Deprecating options

Rename `--payer-name` to `--payer` while keeping the old flag working with a deprecation warning (custom Action that warns and stores to the new
dest). Hide the old flag from help with `help=argparse.SUPPRESS`.

```python
import argparse
import warnings

class Deprecated(argparse.Action):
    def __call__(self, parser, namespace, values, option_string=None):
        warnings.warn(f"{option_string} is deprecated; use --payer", DeprecationWarning, stacklevel=2)
        setattr(namespace, self.dest, values)

p = argparse.ArgumentParser(prog="claims")
p.add_argument("--payer")
p.add_argument("--payer-name", dest="payer", action=Deprecated, help=argparse.SUPPRESS)
with warnings.catch_warnings(record=True) as w:
    warnings.simplefilter("always")
    args = p.parse_args(["--payer-name", "Aetna"])
print(args.payer, w[0].message, "--payer-name" in p.format_help())
```

Output:

```text
Aetna --payer-name is deprecated; use --payer False
```

### ARG-A13 · Testing many cases

Table-test a CLI parser: for a list of `(argv, expected_namespace_or_error)` cases, run them all and report pass/fail. Include defaults, type
errors, choices and missing required arguments.

```python
import argparse
p = argparse.ArgumentParser(prog="census")
p.add_argument("ward", choices=["ICU", "ER", "Ward"])
p.add_argument("--days", type=int, default=1)
p.add_argument("--json", action="store_true")
cases = [(["ICU"], {"ward": "ICU", "days": 1, "json": False}), (["ER", "--days", "7", "--json"], {"ward": "ER", "days": 7, "json": True}),
         (["Lab"], "error"), (["ICU", "--days", "x"], "error"), ([], "error")]
for argv, expected in cases:
    result = _run(p, argv)
    got = "error" if isinstance(result, str) else vars(result)
    print("PASS" if got == expected else "FAIL", argv)
```

Output:

```text
PASS ['ICU']
PASS ['ER', '--days', '7', '--json']
PASS ['Lab']
PASS ['ICU', '--days', 'x']
PASS []
```

### ARG-A14 · Intermixed arguments

Use `parse_intermixed_args` to allow options between positional values (`report ICU --days 7 ER Ward`) which plain `parse_args` can't handle with
`nargs="*"`.

```python
import argparse
p = argparse.ArgumentParser(prog="report")
p.add_argument("wards", nargs="*")
p.add_argument("--days", type=int, default=1)
argv = ["ICU", "--days", "7", "ER", "Ward"]
print(_run(p, argv))
print(vars(p.parse_intermixed_args(argv)))
```

Output:

```text
exit 2: report: error: unrecognized arguments: ER Ward
{'wards': ['ICU', 'ER', 'Ward'], 'days': 7}
```

### ARG-A15 · Secrets on the command line

Explain why passwords must not be passed as CLI arguments (visible in process lists/shell history). Implement `--password-file PATH` and
`--password-env VAR` alternatives, rejecting a raw `--password`, and resolve the secret.

```python
import argparse
import os
from pathlib import Path
Path("pw.txt").write_text("s3cr3t\n")
os.environ["AMR_PW"] = "fromenv"

def resolve(argv):
    p = argparse.ArgumentParser(prog="sync")
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--password-file", type=Path)
    g.add_argument("--password-env")
    p.add_argument("--password", help=argparse.SUPPRESS)
    a = p.parse_args(argv)
    if a.password:
        return "rejected: never pass passwords on the command line"
    secret = a.password_file.read_text().strip() if a.password_file else os.environ[a.password_env]
    return f"ok ({len(secret)} chars)"

print(resolve(["--password-file", "pw.txt"]), resolve(["--password-env", "AMR_PW"]),
      resolve(["--password-env", "AMR_PW", "--password", "x"]))
del os.environ["AMR_PW"]
```

Output:

```text
ok (6 chars) ok (7 chars) rejected: never pass passwords on the command line
```

## Expert

### ARG-E01 · Subcommands (a complete CLI with shared options)

Build `amerimed` CLI with subcommands using a **parent parser** for shared options (`--format {table,csv,json}`,
`--verbose/-v` counting): `patients list [--state ST ...] [--insurance NAME]`, `claims summary --by {payer,status}`,
`claims show CLAIM_ID`. Each subcommand sets `func` with `set_defaults`. `main(argv)` returns an exit code and prints
the result; an unknown claim id prints an error to stderr and returns 3. Test it entirely by calling `main([...])`
and capturing stdout with `run(argv) -> (exit_code, stdout_text)`.

Acceptance checks:

```python
import json
code, out = run(["patients", "list", "--state", "TX", "CA", "--format", "csv"])
assert code == 0 and out.splitlines() == ["patient_id,name,state", "101,Maria Lopez,TX", "104,Robert Chen,CA", "105,Emily Davis,TX", "107,Sofia Rossi,CA"]
code, out = run(["claims", "summary", "--by", "payer", "--format", "json"])
assert json.loads(out)["Aetna"] == {"claims": 3, "billed": 6530.0, "paid": 4980.0}
assert run(["claims", "show", "C-9999"])[0] == 3
assert run(["claims", "show", "C-5003", "-vv"])[1].startswith("C-5003 Cigna Denied 1250.50")
```

```python
import argparse
import contextlib
import csv
import io
import json
import sys
from amerimed import PATIENTS, CLAIMS

def render(rows, fmt):
    if fmt == "json":
        return json.dumps(rows, indent=2)
    if not rows:
        return ""
    if fmt == "csv":
        buf = io.StringIO()
        w = csv.DictWriter(buf, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
        return buf.getvalue().rstrip("\n")
    cols = list(rows[0])
    widths = [max(len(c), *(len(str(r[c])) for r in rows)) for c in cols]
    lines = ["  ".join(c.ljust(w) for c, w in zip(cols, widths))]
    lines += ["  ".join(str(r[c]).ljust(w) for c, w in zip(cols, widths)) for r in rows]
    return "\n".join(lines)

def patients_list(args):
    rows = [{"patient_id": p["patient_id"], "name": p["name"], "state": p["state"]} for p in PATIENTS
            if (not args.state or p["state"] in args.state)
            and (not args.insurance or p["insurance"] == args.insurance)]
    print(render(rows, args.format))
    return 0

def claims_summary(args):
    out = {}
    for c in CLAIMS:
        t = out.setdefault(c[args.by], {"claims": 0, "billed": 0.0, "paid": 0.0})
        t["claims"] += 1
        t["billed"] += c["billed"]
        t["paid"] += c["paid"]
    if args.format == "json":
        print(json.dumps(out, indent=2))
    else:
        print(render([{args.by: k, **v} for k, v in out.items()], args.format))
    return 0

def claims_show(args):
    claim = next((c for c in CLAIMS if c["claim_id"] == args.claim_id), None)
    if claim is None:
        print(f"error: no claim {args.claim_id}", file=sys.stderr)
        return 3
    line = f"{claim['claim_id']} {claim['payer']} {claim['status']} {claim['billed']:.2f}"
    if args.verbose >= 2:
        line += f" (encounter {claim['encounter_id']}, paid {claim['paid']:.2f})"
    print(line)
    return 0

def build_parser():
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--format", choices=["table", "csv", "json"], default="table")
    common.add_argument("-v", "--verbose", action="count", default=0)
    parser = argparse.ArgumentParser(prog="amerimed")
    sub = parser.add_subparsers(dest="command", required=True)
    patients = sub.add_parser("patients").add_subparsers(dest="action", required=True)
    pl = patients.add_parser("list", parents=[common])
    pl.add_argument("--state", nargs="+", type=str.upper)
    pl.add_argument("--insurance")
    pl.set_defaults(func=patients_list)
    claims = sub.add_parser("claims").add_subparsers(dest="action", required=True)
    cs = claims.add_parser("summary", parents=[common])
    cs.add_argument("--by", choices=["payer", "status"], required=True)
    cs.set_defaults(func=claims_summary)
    sh = claims.add_parser("show", parents=[common])
    sh.add_argument("claim_id")
    sh.set_defaults(func=claims_show)
    return parser

def main(argv=None):
    args = build_parser().parse_args(argv)
    return args.func(args)

def run(argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = main(argv)
    return code, out.getvalue()

code, out = run(["patients", "list", "--state", "TX", "CA", "--format", "csv"])
print(out)
assert code == 0 and out.splitlines() == ["patient_id,name,state", "101,Maria Lopez,TX", "104,Robert Chen,CA",
                                          "105,Emily Davis,TX", "107,Sofia Rossi,CA"]
code, out = run(["claims", "summary", "--by", "payer", "--format", "json"])
assert json.loads(out)["Aetna"] == {"claims": 3, "billed": 6530.0, "paid": 4980.0}
assert run(["claims", "show", "C-9999"])[0] == 3
print(run(["claims", "show", "C-5003", "-vv"])[1])
assert run(["claims", "show", "C-5003", "-vv"])[1].startswith("C-5003 Cigna Denied 1250.50")
```

Output:

```text
patient_id,name,state
101,Maria Lopez,TX
104,Robert Chen,CA
105,Emily Davis,TX
107,Sofia Rossi,CA

C-5003 Cigna Denied 1250.50 (encounter 1003, paid 0.00)
```

### ARG-E02 · Validation (custom types, actions and cross-argument rules)

Write a CLI parser for a report job with **custom validation**: `--from`/`--to` use a custom type that parses ISO dates
and raises `argparse.ArgumentTypeError`; `--to` must not be before `--from` (checked after parsing with
`parser.error`); `--payer` uses a custom `Action` that accepts a comma-separated list, normalises case against the
known payers and rejects unknown ones; `--limit` must be a positive int. Exit code for bad input is 2 and the message
must name the argument. Write `parse_error(argv) -> (exit_code, stderr_text)` for the tests.

Acceptance checks:

```python
import datetime as dt
a = parse(["--from", "2024-01-01", "--to", "2024-03-31", "--payer", "medicare,AETNA", "--limit", "5"])
assert a.date_from == dt.date(2024, 1, 1) and a.payer == ["Medicare", "Aetna"] and a.limit == 5
for bad, needle in ((["--from", "2024-02-30"], "--from"), (["--from", "2024-03-01", "--to", "2024-02-01"], "--to"),
                    (["--payer", "Humana"], "--payer"), (["--limit", "0"], "--limit")):
    code, err = parse_error(bad)
    assert code == 2 and needle in err, (bad, err)
```

```python
import argparse
import contextlib
import datetime as dt
import io

PAYERS = ["Medicare", "Medicaid", "Aetna", "Cigna"]

def iso_date(text):
    try:
        return dt.date.fromisoformat(text)
    except ValueError:
        raise argparse.ArgumentTypeError(f"{text!r} is not a valid YYYY-MM-DD date") from None

def positive_int(text):
    try:
        value = int(text)
    except ValueError:
        raise argparse.ArgumentTypeError(f"{text!r} is not an integer") from None
    if value <= 0:
        raise argparse.ArgumentTypeError(f"{value} must be > 0")
    return value

class PayerList(argparse.Action):
    def __call__(self, parser, namespace, values, option_string=None):
        known = {p.lower(): p for p in PAYERS}
        out = []
        for name in values.split(","):
            if name.strip().lower() not in known:
                parser.error(f"argument {option_string}: unknown payer {name.strip()!r} (choose from {', '.join(PAYERS)})")
            out.append(known[name.strip().lower()])
        setattr(namespace, self.dest, out)

def build():
    p = argparse.ArgumentParser(prog="report")
    p.add_argument("--from", dest="date_from", type=iso_date)
    p.add_argument("--to", dest="date_to", type=iso_date)
    p.add_argument("--payer", action=PayerList, default=list(PAYERS))
    p.add_argument("--limit", type=positive_int, default=100)
    return p

def parse(argv):
    p = build()
    args = p.parse_args(argv)
    if args.date_from and args.date_to and args.date_to < args.date_from:
        p.error("argument --to: must not be before --from")
    return args

def parse_error(argv):
    err = io.StringIO()
    with contextlib.redirect_stderr(err):
        try:
            parse(argv)
        except SystemExit as e:
            return e.code, err.getvalue()
    return 0, ""

a = parse(["--from", "2024-01-01", "--to", "2024-03-31", "--payer", "medicare,AETNA", "--limit", "5"])
assert a.date_from == dt.date(2024, 1, 1) and a.payer == ["Medicare", "Aetna"] and a.limit == 5
for bad, needle in ((["--from", "2024-02-30"], "--from"), (["--from", "2024-03-01", "--to", "2024-02-01"], "--to"),
                    (["--payer", "Humana"], "--payer"), (["--limit", "0"], "--limit")):
    code, err = parse_error(bad)
    print(err.strip().splitlines()[-1])
    assert code == 2 and needle in err, (bad, err)
```

Output:

```text
report: error: argument --from: '2024-02-30' is not a valid YYYY-MM-DD date
report: error: argument --to: must not be before --from
report: error: argument --payer: unknown payer 'Humana' (choose from Medicare, Medicaid, Aetna, Cigna)
report: error: argument --limit: 0 must be > 0
```

### ARG-E03 · Testing CLIs (config file + environment + CLI precedence)

Real tools read settings from three places. Write `resolve(argv, env, config_text)` that merges defaults < INI config
file (`[report]` section) < environment variables (`AMERIMED_REPORT_<NAME>`) < command-line flags, using
`parser.set_defaults(**...)` with the lower layers so `--help` shows effective defaults, and so a flag given on the
command line always wins. Report where each final value came from.

Acceptance checks:

```python
cfg = "[report]\nformat = csv\nlimit = 50\noutput = /tmp/r.csv\n"
env = {"AMERIMED_REPORT_LIMIT": "75", "AMERIMED_REPORT_FORMAT": "json"}
values, source = resolve(["--format", "table"], env, cfg)
assert values == {"format": "table", "limit": 75, "output": "/tmp/r.csv"}
assert source == {"format": "cli", "limit": "env", "output": "config"}
values, source = resolve([], {}, "")
assert values == {"format": "table", "limit": 100, "output": "report.txt"} and set(source.values()) == {"default"}
```

```python
import argparse
import configparser

DEFAULTS = {"format": "table", "limit": 100, "output": "report.txt"}

def build():
    p = argparse.ArgumentParser(prog="report")
    p.add_argument("--format", choices=["table", "csv", "json"])
    p.add_argument("--limit", type=int)
    p.add_argument("--output")
    return p

def resolve(argv, env, config_text):
    p = build()
    layers = [("default", dict(DEFAULTS))]
    cp = configparser.ConfigParser()
    cp.read_string(config_text)
    layers.append(("config", dict(cp["report"]) if cp.has_section("report") else {}))
    prefix = "AMERIMED_REPORT_"
    layers.append(("env", {k[len(prefix):].lower(): v for k, v in env.items() if k.startswith(prefix)}))
    values, source = {}, {}
    for name, layer in layers:
        for k, v in layer.items():
            if k in DEFAULTS:
                values[k] = type(DEFAULTS[k])(v)
                source[k] = name
    p.set_defaults(**values)  # --help now shows the effective defaults
    args = vars(p.parse_args(argv))
    for k in DEFAULTS:
        if args[k] != values[k] or any(a == f"--{k}" or a.startswith(f"--{k}=") for a in argv):
            source[k] = "cli"
    return args, source

cfg = "[report]\nformat = csv\nlimit = 50\noutput = /tmp/r.csv\n"
env = {"AMERIMED_REPORT_LIMIT": "75", "AMERIMED_REPORT_FORMAT": "json"}
values, source = resolve(["--format", "table"], env, cfg)
print(values, source)
assert values == {"format": "table", "limit": 75, "output": "/tmp/r.csv"}
assert source == {"format": "cli", "limit": "env", "output": "config"}
values, source = resolve([], {}, "")
assert values == {"format": "table", "limit": 100, "output": "report.txt"} and set(source.values()) == {"default"}
```

Output:

```text
{'format': 'table', 'limit': 75, 'output': '/tmp/r.csv'} {'format': 'cli', 'limit': 'env', 'output': 'config'}
```

### ARG-E04 · nargs, mutually exclusive groups and argument files

Write a parser for a bulk claims tool: positional `files` (`nargs="+"`), a **required** mutually exclusive group
`--submit` / `--validate-only` / `--resubmit-denied`, an optional `--exclude` that can be repeated
(`action="append"`), and support for **argument files**: `fromfile_prefix_chars="@"` so `@args.txt` loads one argument
per line (override `convert_arg_line_to_args` to allow comments with `#` and several args per line).

Acceptance checks:

```python
from pathlib import Path
Path("args.txt").write_text("# nightly run\n--validate-only\nclaims_jan.csv claims_feb.csv  # two files\n--exclude C-5003\n")
a = parse(["@args.txt", "--exclude", "C-5008"])
assert a.files == ["claims_jan.csv", "claims_feb.csv"] and a.mode == "validate" and a.exclude == ["C-5003", "C-5008"]
for bad in (["x.csv"], ["x.csv", "--submit", "--validate-only"], ["--submit"]):
    try:
        parse(bad); raise AssertionError(bad)
    except SystemExit as e:
        assert e.code == 2
```

```python
import argparse
import contextlib
import io
from pathlib import Path

class Parser(argparse.ArgumentParser):
    def convert_arg_line_to_args(self, line):
        return line.split("#", 1)[0].split()  # comments and several args per line

def build():
    p = Parser(prog="claims-bulk", fromfile_prefix_chars="@")
    p.add_argument("files", nargs="+")
    mode = p.add_mutually_exclusive_group(required=True)
    mode.add_argument("--submit", dest="mode", action="store_const", const="submit")
    mode.add_argument("--validate-only", dest="mode", action="store_const", const="validate")
    mode.add_argument("--resubmit-denied", dest="mode", action="store_const", const="resubmit")
    p.add_argument("--exclude", action="append", default=[], metavar="CLAIM_ID")
    return p

def parse(argv):
    with contextlib.redirect_stderr(io.StringIO()):
        return build().parse_args(argv)

Path("args.txt").write_text("# nightly run\n--validate-only\nclaims_jan.csv claims_feb.csv  # two files\n"
                            "--exclude C-5003\n")
a = parse(["@args.txt", "--exclude", "C-5008"])
print(vars(a))
assert a.files == ["claims_jan.csv", "claims_feb.csv"] and a.mode == "validate"
assert a.exclude == ["C-5003", "C-5008"]
for bad in (["x.csv"], ["x.csv", "--submit", "--validate-only"], ["--submit"]):
    try:
        parse(bad)
        raise AssertionError(bad)
    except SystemExit as e:
        assert e.code == 2
```

Output:

```text
{'files': ['claims_jan.csv', 'claims_feb.csv'], 'mode': 'validate', 'exclude': ['C-5003', 'C-5008']}
```

### ARG-E05 · Help text (a CLI that documents itself)

Write a parser whose `--help` is good enough for staff: a description, an epilog with **examples** kept as written
(`RawDescriptionHelpFormatter`), argument groups ("Input", "Output"), `metavar`s, defaults shown automatically
(combine `ArgumentDefaultsHelpFormatter` with the raw formatter through multiple inheritance), and `%(prog)s` in the
examples. Also add a `--version` action. Capture the help text and check it.

Acceptance checks:

```python
h = help_text()
assert "Input:" in h and "Output:" in h and "--out PATH" in h
assert "(default: 30)" in h and "amerimed-export --days 7 --out week.csv" in h
assert version_text() == "amerimed-export 2.1.0"
```

```python
import argparse
    import contextlib
    import io

    class Formatter(argparse.RawDescriptionHelpFormatter, argparse.ArgumentDefaultsHelpFormatter):
        pass

    EPILOG = """examples:
  %(prog)s --days 7 --out week.csv
  %(prog)s --payer Medicare --days 90 --format json
"""

    def build():
        p = argparse.ArgumentParser(prog="amerimed-export", formatter_class=Formatter,
                                    description="Export AmeriMed encounters and claims for reporting.",
                                    epilog=EPILOG)
        p.add_argument("--version", action="version", version="%(prog)s 2.1.0")
        inp = p.add_argument_group("Input")
        inp.add_argument("--days", type=int, default=30, metavar="N", help="how many days back to export")
        inp.add_argument("--payer", metavar="NAME", help="only this payer")
        out = p.add_argument_group("Output")
        out.add_argument("--out", metavar="PATH", default="export.csv", help="file to write")
        out.add_argument("--format", choices=["csv", "json"], default="csv", help="file format")
        return p

    def help_text():
        return build().format_help()

    def version_text():
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            try:
                build().parse_args(["--version"])
            except SystemExit:
                pass
        return buf.getvalue().strip()

    h = help_text()
    print(h)
    assert "Input:" in h and "Output:" in h and "--out PATH" in h
    assert "(default: 30)" in h and "amerimed-export --days 7 --out week.csv" in h
    assert version_text() == "amerimed-export 2.1.0"
```

Output:

```text
usage: amerimed-export [-h] [--version] [--days N] [--payer NAME] [--out PATH]
                       [--format {csv,json}]

Export AmeriMed encounters and claims for reporting.

options:
  -h, --help           show this help message and exit
  --version            show program's version number and exit

Input:
  --days N             how many days back to export (default: 30)
  --payer NAME         only this payer (default: None)

Output:
  --out PATH           file to write (default: export.csv)
  --format {csv,json}  file format (default: csv)

examples:
  amerimed-export --days 7 --out week.csv
  amerimed-export --payer Medicare --days 90 --format json
```
