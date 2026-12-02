# 29 · User Input

[All topics](README.md) · [Practice data](DATA_GUIDE.md) · Study material: [python-libraries/input](https://github.com/tinitiateprime/python/tree/main/python-libraries/input)

Subtopics: the input() function, single-line input, multi-line input, handling numeric input, safe input validation and command-line arguments (sys.argv).

The instructor build feeds the shown answers with simulated keyboard input; the typed values appear after each prompt in the output.

Put `amerimed.py` in the same folder as your answer file and start with `from amerimed import *` whenever a question uses PATIENTS, ENCOUNTERS, CLAIMS or the other practice data.

## Beginner

### INP-B01 · input function

Ask `Patient name: ` with `input()` and print `Welcome, <name>`. (Test input: `Maria Lopez`.)

### INP-B02 · Handling numeric input

Ask for age with `input()`, convert with `int()` and print the age next year. (Test input: `40`.)

### INP-B03 · Handling numeric input

Ask for a temperature in °F, convert it to float and print the Celsius value (1 decimal). (Test input: `101.3`.)

### INP-B04 · Single-line input

Read blood pressure on one line like `128/82` and split it into two ints. (Test input: `128/82`.)

### INP-B05 · Single-line input

Read several drug names separated by commas on one line and print them as a cleaned list. (Test: `Metformin, Lisinopril ,Warfarin`.)

### INP-B06 · Single-line input

Read a patient id, strip spaces, and look up the patient in PATIENTS. (Test input: ` 103 `.)

### INP-B07 · input function

Ask a yes/no question `Is the patient insured? (y/n) ` and print a message depending on the answer (case-insensitive). (Test: `Y`.)

### INP-B08 · Multi-line input

Read 3 lines of symptoms with a loop of `input()` calls and print them numbered. (Test: `fever`, `cough`, `fatigue`.)

### INP-B09 · Handling numeric input

Read weight (kg) and height (m) on two prompts and print the BMI. (Test: `82`, `1.78`.)

### INP-B10 · Command-line arguments

Write a script that prints `sys.argv` and the number of arguments. Simulate running `python census.py ICU 2024-03-01` by setting
`sys.argv` in your test.

### INP-B11 · Command-line arguments

Read a ward name from `sys.argv[1]`, defaulting to `"ER"` when no argument is given. Test both cases.

### INP-B12 · input function

Show that `input()` always returns a string: read `5` and print its type, then `int` it and print the new type. (Test: `5`.)

### INP-B13 · Safe input validation

Read a pain score; if it is not a digit string print `Please enter a number` (no crash). (Test: `seven`.)

### INP-B14 · Single-line input

Read a full name and print `Last, First` with title case. (Test: `  maria   LOPEZ `.)

### INP-B15 · Multi-line input

Read lines until the user enters an empty line, collecting notes. (Test: `BP stable`, `ate lunch`, empty.)

## Intermediate

### INP-I01 · Safe input validation

Keep asking for a heart rate until a valid integer between 30 and 220 is entered, giving a specific message for each mistake.
(Test: `abc`, `-5`, `300`, `88`.)

### INP-I02 · Safe input validation

Write `ask_float(prompt, lo, hi)` that returns a validated float and reuse it for temperature (90-110) and weight (1-400).
(Test: `98.6`, `heavy`, `68.5`.)

### INP-I03 · Menu input

Build a small text menu: `1) Find patient 2) List open encounters 3) Quit`. Loop until 3 is chosen. (Test: `1`, `104`, `2`, `9`, `3`.)

### INP-I04 · Date input

Ask for a date of birth in `YYYY-MM-DD` format, re-ask on invalid or future dates (today = 2024-06-01), and print the age.
(Test: `03/12/1984`, `2030-01-01`, `1984-03-12`.)

### INP-I05 · Choice validation

Ask for insurance and only accept values from a list (case-insensitive), returning the canonical spelling. (Test: `blue cross`,
`aetna`.)

### INP-I06 · Multi-line input

Read a multi-line vitals block from `sys.stdin` (simulate with `io.StringIO`) where each line is `key: value`, and build a dict.

### INP-I07 · Command-line arguments

Parse `sys.argv` manually for `--ward ICU --date 2024-03-01 --verbose` into a dict (flags without a value become True).

### INP-I08 · Handling numeric input

Read a list of charges on one line separated by spaces, ignore invalid tokens (report them) and print the total. (Test:
`180 320 abc 150.5 -`.)

### INP-I09 · Confirmation prompts

Write `confirm(question, default=False)` that accepts y/yes/n/no (any case), uses the default on empty input and re-asks otherwise.
(Test: `maybe`, empty, `YES`.)

### INP-I10 · Safe input validation

Validate a phone number input with a regex, normalising `(512) 555-0101` and `512.555.0101` to `512-555-0101`. (Test: `555-01`,
`(512) 555-0101`.)

### INP-I11 · Testing input code

Make input-based code testable by passing the input function as a parameter: `register(read=input)`. Test it with a fake reader that
returns values from a list.

### INP-I12 · Multi-line input

Read a CSV block typed by the user until a line `END`, then parse it with the csv module. (Test: `id,name`, `101,Maria`, `102,James`,
`END`.)

### INP-I13 · Command-line arguments

Write `main(argv)` that sums numbers given as arguments, printing a usage message and returning exit code 2 when an argument is not a
number. Call it with good and bad argv lists.

### INP-I14 · Password input

Use `getpass.getpass` for passwords (it doesn't echo). Write `login(read_password=getpass.getpass)` and test it with a fake function.

### INP-I15 · Default values

Ask for the follow-up interval in days showing a default `[14]`; empty input uses the default. (Test: empty, then `30`.)

## Advanced

### INP-A01 · Form input

Build a data-driven intake form: a list of field specs `(name, prompt, parser, validator, error)` drives the prompting loop; collect a
validated patient record. (Test: `maria lopez`, `1984-13-01`, `1984-03-12`, `tx`, `x@`, `maria@example.com`.)

### INP-A02 · Reading stdin streams

Write a filter program that reads patient rows from stdin (`id|name|state` per line), writes valid rows to stdout as CSV and errors to
stderr. Test it by redirecting `sys.stdin`/`sys.stdout`/`sys.stderr` to StringIO objects.

### INP-A03 · Interactive state machine

Implement an interactive triage questionnaire as a state machine (a dict of states with question, transitions on yes/no and outcomes).
Walk through it with simulated answers and print the outcome ESI level. (Test: `n`, `y`, `y`.)

### INP-A04 · Bulk paste input

Accept a pasted block of lab results (multi-line, mixed separators, blank lines, `#` comments) from stdin and parse it into
`{test: float}` while reporting unparseable lines with their line numbers.

### INP-A05 · Timeouts on input

Input can block forever. Show how to read with a timeout by running `input()` in a daemon thread with a `queue.Queue`, returning a
default if nothing arrives within 0.2 s. (Simulate a user who never types by blocking the fake input on an Event.)

### INP-A06 · Command-line arguments

Implement a tiny subcommand CLI by hand over `sys.argv`: `amerimed patients list [--state TX]`, `amerimed claims denied`, with help text
for unknown commands. Run several argument lists.

### INP-A07 · Security

Explain why `eval(input())` is dangerous, then safely parse a user-typed Python-like literal (list of drug doses) with
`ast.literal_eval`, rejecting anything that isn't a list of numbers. (Test: `__import__('os').system('rm -rf /')`, `[500, 10, 5]`.)

### INP-A08 · Input normalisation

Users type medication names inconsistently. Normalise input with `difflib.get_close_matches` against the formulary (from
PRESCRIPTIONS) and ask for confirmation when the match isn't exact. (Test: `metphormin`, `y`, `lisinoprill`, `n`.)

### INP-A09 · Batch from file or stdin

Write a program that reads patient ids from a file given as `sys.argv[1]`, or from stdin when the argument is `-` or missing (like many
Unix tools). Test both modes.

### INP-A10 · Wizard with back/undo

Build a multi-step input wizard where typing `back` returns to the previous question and `quit` cancels. Steps: name, ward, bed.
(Test: `Maria Lopez`, `ICU`, `back`, `ER`, `E-3`.)

### INP-A11 · Locale-aware numbers

Parse numbers typed with thousands separators or a European decimal comma (`"1,250.50"`, `"1.250,50"`, `"1250"`) into floats with a
heuristic, rejecting ambiguous inputs like `"1,250"` unless the user confirms the format. (Test inputs supplied as a list.)

### INP-A12 · Retry limits and lockout

Implement a PIN entry with at most 3 attempts; after 3 failures the account locks. Attempts are compared with `hmac.compare_digest` to
avoid timing leaks. (Test: `1111`, `2222`, `3333`.)

### INP-A13 · Structured input

Read a JSON object from input and validate it against required keys and types for a lab order, giving precise error messages.
(Test: `{"patient_id": "101", "test": "CBC"}`, `{"patient_id": 101, "test": "CBC", "stat": true}`.)

### INP-A14 · Echo-safe logging

Log what the user typed for auditing but mask sensitive fields: write `audited_input(prompt, sensitive=False)` that records
`(prompt, value or "***")` in an audit list. Collect a username and an SSN. (Test: `nurse01`, `123-45-6789`.)

### INP-A15 · Command-line arguments

Use `shlex.split` to parse a command line string with quotes (`'admit --name "Maria Lopez" --ward ICU'`) the way a shell would, then
build a dict of options. Compare with naive `str.split`.
