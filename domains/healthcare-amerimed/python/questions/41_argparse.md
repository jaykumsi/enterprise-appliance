# 41 · argparse (Command-Line Interfaces)

[All topics](README.md) · [Practice data](DATA_GUIDE.md) · Study material: [python-libraries/argparse](https://github.com/tinitiateprime/python/tree/main/python-libraries/argparse)

Subtopics: positional and optional arguments, types, defaults, choices, flags (store_true), nargs, help text, mutually exclusive groups, subcommands, validation and testing CLIs.

Answers call `parser.parse_args([...])` with a list so they are testable; your script would call `parser.parse_args()` to read `sys.argv`. argparse prints errors/help and raises `SystemExit`; answers catch it.

Put `amerimed.py` in the same folder as your answer file and start with `from amerimed import *` whenever a question uses PATIENTS, ENCOUNTERS, CLAIMS or the other practice data.

## Beginner

### ARG-B01 · Positional argument

Create a parser with one positional argument `patient_id` (type int) and parse `["101"]`. Print the value and its type.

### ARG-B02 · Optional argument

Add an optional `--ward` argument with default `"ER"` and parse `[]` and `["--ward", "ICU"]`.

### ARG-B03 · Flags

Add a `--verbose` flag (`action="store_true"`) and a short alias `-v`. Parse with and without it.

### ARG-B04 · Choices

Restrict `--status` to `Paid`, `Denied`, `Pending` with `choices`. Parse a valid and an invalid value (catch the exit).

### ARG-B05 · Type conversion

Add `--min-charge` with `type=float`. Show that argparse converts `"1000"` to 1000.0 and rejects `"abc"`. Note the attribute name `min_charge`.

### ARG-B06 · Required options

Make `--date` a required option and show the error when it's missing.

### ARG-B07 · Help text

Write help strings for each argument and print the generated help with `format_help()`.

### ARG-B08 · nargs

Accept one or more patient ids with `nargs="+"` and type int: parse `["101", "103", "105"]`.

### ARG-B09 · Optional positional

Use `nargs="?"` with a default so a positional `ward` is optional. Parse `[]` and `["ICU"]`.

### ARG-B10 · Using the arguments

Write a CLI `find_patients` with `--state` and `--insurance` filters (both optional). Parse `["--state", "TX"]` and print matching names from
PATIENTS.

### ARG-B11 · Count action

Use `action="count"` for `-v` so `-vv` means verbosity 2. Parse `[]`, `["-v"]` and `["-vvv"]`.

### ARG-B12 · Append action

Use `action="append"` so `--code I10 --code E11.9` collects a list of diagnosis codes.

### ARG-B13 · dest and metavar

Use `dest="pid"` and `metavar="ID"` for an option `--patient` and show both in parsing and in the usage line.

### ARG-B14 · Namespace to dict

Convert the parsed arguments to a dict with `vars(args)`.

### ARG-B15 · Version option

Add `--version` with `action="version"`, and show it prints the version and exits.

## Intermediate

### ARG-I01 · Custom types

Write a custom type function `iso_date(text)` that returns a `date` or raises `argparse.ArgumentTypeError`. Use it for `--from` and `--to` options
(note `from` is a keyword: use `dest="start"`).

### ARG-I02 · Validation after parsing

After parsing `--from` and `--to` dates, check `start <= end` and call `parser.error(...)` otherwise. Show the error.

### ARG-I03 · Mutually exclusive

Add a mutually exclusive group so the user gives either `--patient ID` or `--all`, not both (and one is required).

### ARG-I04 · Subcommands

Build a CLI with subcommands `patients` (with `--state`) and `claims` (with `--status`) using `add_subparsers(dest="command", required=True)`.
Parse examples for each.

### ARG-I05 · Dispatching subcommands

Attach a handler function to each subparser with `set_defaults(func=...)` and call `args.func(args)` after parsing. Implement handlers that query
PATIENTS and CLAIMS.

### ARG-I06 · File arguments

Use `type=argparse.FileType("r")` for an input file argument (create the file first) and read it. Then show the modern alternative
`type=pathlib.Path` and opening it yourself.

### ARG-I07 · Boolean options

Support `--divert/--no-divert` with `argparse.BooleanOptionalAction` (default None meaning "use config"). Parse three cases.

### ARG-I08 · Argument groups

Organise help output with `add_argument_group`: a "filters" group and an "output" group. Print the help.

### ARG-I09 · Environment defaults

Use environment variables as defaults: `--db-host` defaults to `os.environ.get("AMERIMED_DB_HOST", "localhost")`. Show default, env and CLI
precedence.

### ARG-I10 · parse_known_args

Use `parse_known_args` to accept your own options and pass unknown ones through to another tool (e.g. extra `--sql-debug` flags).

### ARG-I11 · Testing a CLI

Write `main(argv=None) -> int` for a `copay` CLI (`charge`, `--rate` default 0.2) that prints the copay and returns 0, or returns 2 on invalid
input. Call it with several argv lists.

### ARG-I12 · Fromfile arguments

Let users put long argument lists in a file using `fromfile_prefix_chars="@"` (`@args.txt`). Create the file and parse it.

### ARG-I13 · Custom actions

Write a custom `argparse.Action` that splits a comma-separated value into a list of upper-case codes (`--codes i10,e11.9`).

### ARG-I14 · Range-checked types

Write a type factory `int_range(lo, hi)` returning a type function that validates the range. Use it for `--beds` (1-500) and `--pain` (0-10).

### ARG-I15 · Help formatting

Use `formatter_class=argparse.ArgumentDefaultsHelpFormatter` so defaults appear automatically in the help, and add an `epilog` with an example.

## Advanced

### ARG-A01 · Complete CLI

Build a complete `amerimed` CLI with subcommands: `patients list [--state] [--format csv|json]`, `patients show ID`, `claims summary [--by payer|status]`.
Implement handlers, output CSV/JSON, return exit codes (0 ok, 1 not found), and run several commands.

### ARG-A02 · Config file + CLI

Combine a JSON config file with CLI args: `--config path` is parsed first with a minimal parser (`parse_known_args`), its values become defaults via
`parser.set_defaults(**config)`, then the full parse lets CLI flags override. Demonstrate the precedence.

### ARG-A03 · Parent parsers

Share common options (`--verbose`, `--db-host`) across several subcommands with a parent parser (`add_help=False`, then `parents=[common]`). Show
each subcommand accepts the common options.

### ARG-A04 · Interactive fallback

If a required value isn't given on the command line, prompt for it interactively (but only when stdin is a TTY; otherwise error). Simulate with a
fake `isatty` and a fake input function.

### ARG-A05 · Dry-run and confirmation

Implement a destructive command `purge-old-encounters --before DATE [--dry-run] [--yes]`: list what would be deleted; without `--yes` ask for
confirmation (fake input); with `--dry-run` never delete. Run three scenarios on a copy of ENCOUNTERS.

### ARG-A06 · Exit codes and errors

Design consistent exit codes for a CLI (0 success, 1 not found, 2 usage error, 3 external failure) and a top-level `main` that maps exceptions to
codes and prints user-friendly messages to stderr. Test each path.

### ARG-A07 · Generating docs from the parser

Walk a parser's actions (`parser._actions`) to generate Markdown documentation listing each option, its type, default, choices and help. (Private
attribute: acceptable for tooling.)

### ARG-A08 · Plugin subcommands

Discover subcommands from a registry populated by a decorator `@command("name", help=...)` where each command function also declares its arguments
via a `configure(parser)` attribute. Build the parser dynamically and run two commands.

### ARG-A09 · Typed arguments with dataclass

Generate an argparse parser automatically from a dataclass (`ReportOptions` with typed fields and defaults; `bool` fields become flags), parse
argv into a dataclass instance.

### ARG-A10 · Shell completion data

Produce data a shell completion script could use: for a parser with subcommands, return a dict mapping each subcommand to its option strings, and a
function `complete(words)` that suggests the next options for a partial command line.

### ARG-A11 · Batch mode

Make a CLI that accepts patient ids either as arguments or from stdin (when no ids are given and `-` or nothing is passed), processes each, and
prints a summary line. Test both modes with a fake stdin.

### ARG-A12 · Deprecating options

Rename `--payer-name` to `--payer` while keeping the old flag working with a deprecation warning (custom Action that warns and stores to the new
dest). Hide the old flag from help with `help=argparse.SUPPRESS`.

### ARG-A13 · Testing many cases

Table-test a CLI parser: for a list of `(argv, expected_namespace_or_error)` cases, run them all and report pass/fail. Include defaults, type
errors, choices and missing required arguments.

### ARG-A14 · Intermixed arguments

Use `parse_intermixed_args` to allow options between positional values (`report ICU --days 7 ER Ward`) which plain `parse_args` can't handle with
`nargs="*"`.

### ARG-A15 · Secrets on the command line

Explain why passwords must not be passed as CLI arguments (visible in process lists/shell history). Implement `--password-file PATH` and
`--password-env VAR` alternatives, rejecting a raw `--password`, and resolve the secret.
