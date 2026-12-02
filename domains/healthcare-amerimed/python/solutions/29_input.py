import sys; sys.path.insert(0, __file__.rsplit("solutions", 1)[0])  # noqa: E702
from bank import Topic, B, I, A

T = Topic("INP", "29 · User Input", "python-libraries/input",
          "Subtopics: the input() function, single-line input, multi-line input, handling numeric input, safe input "
          "validation and command-line arguments (sys.argv).\n\n"
          "The instructor build feeds the shown answers with simulated keyboard input; the typed values appear after each "
          "prompt in the output.")

# ---------------- Beginner ----------------
@T.q(B, "input function", """
Ask `Patient name: ` with `input()` and print `Welcome, <name>`. (Test input: `Maria Lopez`.)""", inputs=["Maria Lopez"])
def _():
    name = input("Patient name: ")
    print(f"Welcome, {name}")

@T.q(B, "Handling numeric input", """
Ask for age with `input()`, convert with `int()` and print the age next year. (Test input: `40`.)""", inputs=["40"])
def _():
    age = int(input("Age: "))
    print("Next year you will be", age + 1)

@T.q(B, "Handling numeric input", """
Ask for a temperature in °F, convert it to float and print the Celsius value (1 decimal). (Test input: `101.3`.)""", inputs=["101.3"])
def _():
    f = float(input("Temperature F: "))
    print(round((f - 32) * 5 / 9, 1))

@T.q(B, "Single-line input", """
Read blood pressure on one line like `128/82` and split it into two ints. (Test input: `128/82`.)""", inputs=["128/82"])
def _():
    systolic, diastolic = map(int, input("BP (sys/dia): ").split("/"))
    print(systolic, diastolic)

@T.q(B, "Single-line input", """
Read several drug names separated by commas on one line and print them as a cleaned list. (Test: `Metformin, Lisinopril ,Warfarin`.)""",
     inputs=["Metformin, Lisinopril ,Warfarin"])
def _():
    drugs = [d.strip() for d in input("Drugs: ").split(",")]
    print(drugs)

@T.q(B, "Single-line input", """
Read a patient id, strip spaces, and look up the patient in PATIENTS. (Test input: ` 103 `.)""", inputs=[" 103 "])
def _():
    from amerimed import PATIENTS
    pid = int(input("Patient id: ").strip())
    print(next((p["name"] for p in PATIENTS if p["patient_id"] == pid), "not found"))

@T.q(B, "input function", """
Ask a yes/no question `Is the patient insured? (y/n) ` and print a message depending on the answer (case-insensitive). (Test: `Y`.)""",
     inputs=["Y"])
def _():
    answer = input("Is the patient insured? (y/n) ").strip().lower()
    print("Check insurance card" if answer == "y" else "Self-pay process")

@T.q(B, "Multi-line input", """
Read 3 lines of symptoms with a loop of `input()` calls and print them numbered. (Test: `fever`, `cough`, `fatigue`.)""",
     inputs=["fever", "cough", "fatigue"])
def _():
    symptoms = [input(f"Symptom {i}: ") for i in range(1, 4)]
    for i, s in enumerate(symptoms, 1):
        print(i, s)

@T.q(B, "Handling numeric input", """
Read weight (kg) and height (m) on two prompts and print the BMI. (Test: `82`, `1.78`.)""", inputs=["82", "1.78"])
def _():
    kg = float(input("Weight kg: "))
    m = float(input("Height m: "))
    print(round(kg / m ** 2, 1))

@T.q(B, "Command-line arguments", """
Write a script that prints `sys.argv` and the number of arguments. Simulate running `python census.py ICU 2024-03-01` by setting
`sys.argv` in your test.""")
def _():
    import sys
    saved = sys.argv
    sys.argv = ["census.py", "ICU", "2024-03-01"]
    try:
        print(sys.argv, len(sys.argv) - 1)
    finally:
        sys.argv = saved

@T.q(B, "Command-line arguments", """
Read a ward name from `sys.argv[1]`, defaulting to `"ER"` when no argument is given. Test both cases.""")
def _():
    import sys
    saved = sys.argv
    for argv in (["census.py"], ["census.py", "ICU"]):
        sys.argv = argv
        print(sys.argv[1] if len(sys.argv) > 1 else "ER")
    sys.argv = saved

@T.q(B, "input function", """
Show that `input()` always returns a string: read `5` and print its type, then `int` it and print the new type. (Test: `5`.)""",
     inputs=["5"])
def _():
    value = input("Number of visitors: ")
    print(type(value).__name__, type(int(value)).__name__)

@T.q(B, "Safe input validation", """
Read a pain score; if it is not a digit string print `Please enter a number` (no crash). (Test: `seven`.)""", inputs=["seven"])
def _():
    raw = input("Pain score 0-10: ")
    if raw.isdigit():
        print("score", int(raw))
    else:
        print("Please enter a number")

@T.q(B, "Single-line input", """
Read a full name and print `Last, First` with title case. (Test: `  maria   LOPEZ `.)""", inputs=["  maria   LOPEZ "])
def _():
    first, last = input("Full name: ").split()
    print(f"{last.title()}, {first.title()}")

@T.q(B, "Multi-line input", """
Read lines until the user enters an empty line, collecting notes. (Test: `BP stable`, `ate lunch`, empty.)""",
     inputs=["BP stable", "ate lunch", ""])
def _():
    notes = []
    while line := input("Note (blank to finish): "):
        notes.append(line)
    print(notes)

# ---------------- Intermediate ----------------
@T.q(I, "Safe input validation", """
Keep asking for a heart rate until a valid integer between 30 and 220 is entered, giving a specific message for each mistake.
(Test: `abc`, `-5`, `300`, `88`.)""", inputs=["abc", "-5", "300", "88"])
def _():
    while True:
        raw = input("Heart rate: ").strip()
        try:
            hr = int(raw)
        except ValueError:
            print("  not a whole number")
            continue
        if 30 <= hr <= 220:
            break
        print("  must be between 30 and 220")
    print("saved", hr)

@T.q(I, "Safe input validation", """
Write `ask_float(prompt, lo, hi)` that returns a validated float and reuse it for temperature (90-110) and weight (1-400).
(Test: `98.6`, `heavy`, `68.5`.)""", inputs=["98.6", "heavy", "68.5"])
def _():
    def ask_float(prompt, lo, hi):
        while True:
            try:
                value = float(input(prompt))
            except ValueError:
                print("  enter a number")
                continue
            if lo <= value <= hi:
                return value
            print(f"  must be {lo}-{hi}")

    print(ask_float("Temp F: ", 90, 110), ask_float("Weight kg: ", 1, 400))

@T.q(I, "Menu input", """
Build a small text menu: `1) Find patient 2) List open encounters 3) Quit`. Loop until 3 is chosen. (Test: `1`, `104`, `2`, `9`, `3`.)""",
     inputs=["1", "104", "2", "9", "3"])
def _():
    from amerimed import ENCOUNTERS, PATIENTS
    while True:
        choice = input("1) Find patient 2) List open encounters 3) Quit: ").strip()
        if choice == "1":
            pid = int(input("  id: "))
            print("  ", next((p["name"] for p in PATIENTS if p["patient_id"] == pid), "not found"))
        elif choice == "2":
            print("  ", [e["encounter_id"] for e in ENCOUNTERS if e["status"] == "Open"])
        elif choice == "3":
            print("bye")
            break
        else:
            print("  invalid choice")

@T.q(I, "Date input", """
Ask for a date of birth in `YYYY-MM-DD` format, re-ask on invalid or future dates (today = 2024-06-01), and print the age.
(Test: `03/12/1984`, `2030-01-01`, `1984-03-12`.)""", inputs=["03/12/1984", "2030-01-01", "1984-03-12"])
def _():
    from datetime import date
    today = date(2024, 6, 1)
    while True:
        try:
            dob = date.fromisoformat(input("DOB (YYYY-MM-DD): "))
        except ValueError:
            print("  use YYYY-MM-DD")
            continue
        if dob > today:
            print("  date is in the future")
            continue
        break
    print("age", today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day)))

@T.q(I, "Choice validation", """
Ask for insurance and only accept values from a list (case-insensitive), returning the canonical spelling. (Test: `blue cross`,
`aetna`.)""", inputs=["blue cross", "aetna"])
def _():
    plans = ["Medicare", "Medicaid", "Aetna", "Cigna", "Self-Pay"]
    lookup = {p.lower(): p for p in plans}
    while (plan := lookup.get(input(f"Insurance {plans}: ").strip().lower())) is None:
        print("  unknown plan")
    print(plan)

@T.q(I, "Multi-line input", """
Read a multi-line vitals block from `sys.stdin` (simulate with `io.StringIO`) where each line is `key: value`, and build a dict.""")
def _():
    import io
    import sys
    saved = sys.stdin
    sys.stdin = io.StringIO("BP: 128/82\nHR: 72\nTemp: 98.6\n")
    try:
        data = dict(line.split(":", 1) for line in sys.stdin.read().splitlines() if ":" in line)
    finally:
        sys.stdin = saved
    print({k.strip(): v.strip() for k, v in data.items()})

@T.q(I, "Command-line arguments", """
Parse `sys.argv` manually for `--ward ICU --date 2024-03-01 --verbose` into a dict (flags without a value become True).""")
def _():
    def parse(argv):
        opts, i = {}, 0
        while i < len(argv):
            key = argv[i].lstrip("-")
            if i + 1 < len(argv) and not argv[i + 1].startswith("--"):
                opts[key] = argv[i + 1]
                i += 2
            else:
                opts[key] = True
                i += 1
        return opts

    print(parse(["--ward", "ICU", "--date", "2024-03-01", "--verbose"]))

@T.q(I, "Handling numeric input", """
Read a list of charges on one line separated by spaces, ignore invalid tokens (report them) and print the total. (Test:
`180 320 abc 150.5 -`.)""", inputs=["180 320 abc 150.5 -"])
def _():
    total, bad = 0.0, []
    for token in input("Charges: ").split():
        try:
            total += float(token)
        except ValueError:
            bad.append(token)
    print(total, "ignored:", bad)

@T.q(I, "Confirmation prompts", """
Write `confirm(question, default=False)` that accepts y/yes/n/no (any case), uses the default on empty input and re-asks otherwise.
(Test: `maybe`, empty, `YES`.)""", inputs=["maybe", "", "YES"])
def _():
    def confirm(question, default=False):
        suffix = " [Y/n] " if default else " [y/N] "
        while True:
            ans = input(question + suffix).strip().lower()
            if not ans:
                return default
            if ans in ("y", "yes"):
                return True
            if ans in ("n", "no"):
                return False
            print("  please answer y or n")

    print(confirm("Discharge patient?"), confirm("Print summary?"))

@T.q(I, "Safe input validation", """
Validate a phone number input with a regex, normalising `(512) 555-0101` and `512.555.0101` to `512-555-0101`. (Test: `555-01`,
`(512) 555-0101`.)""", inputs=["555-01", "(512) 555-0101"])
def _():
    import re
    while True:
        digits = re.sub(r"\D", "", input("Phone: "))
        if len(digits) == 10:
            print(f"{digits[:3]}-{digits[3:6]}-{digits[6:]}")
            break
        print("  need 10 digits")

@T.q(I, "Testing input code", """
Make input-based code testable by passing the input function as a parameter: `register(read=input)`. Test it with a fake reader that
returns values from a list.""")
def _():
    def register(read=input):
        name = read("Name: ").strip().title()
        age = int(read("Age: "))
        return {"name": name, "age": age}

    answers = iter(["  emily davis", "22"])
    print(register(read=lambda prompt: next(answers)))

@T.q(I, "Multi-line input", """
Read a CSV block typed by the user until a line `END`, then parse it with the csv module. (Test: `id,name`, `101,Maria`, `102,James`,
`END`.)""", inputs=["id,name", "101,Maria", "102,James", "END"])
def _():
    import csv
    lines = []
    while (line := input()) != "END":
        lines.append(line)
    print(list(csv.DictReader(lines)))

@T.q(I, "Command-line arguments", """
Write `main(argv)` that sums numbers given as arguments, printing a usage message and returning exit code 2 when an argument is not a
number. Call it with good and bad argv lists.""")
def _():
    def main(argv):
        try:
            values = [float(a) for a in argv[1:]]
        except ValueError:
            print(f"usage: {argv[0]} NUMBER [NUMBER ...]")
            return 2
        print(sum(values))
        return 0

    print(main(["sum.py", "180", "320.5"]), main(["sum.py", "180", "x"]))

@T.q(I, "Password input", """
Use `getpass.getpass` for passwords (it doesn't echo). Write `login(read_password=getpass.getpass)` and test it with a fake function.""")
def _():
    import getpass

    def login(user, read_password=getpass.getpass):
        password = read_password(f"Password for {user}: ")
        return "welcome" if password == "Nurse!2024" else "denied"

    print(login("nurse01", lambda prompt: "Nurse!2024"), login("nurse01", lambda prompt: "guess"))

@T.q(I, "Default values", """
Ask for the follow-up interval in days showing a default `[14]`; empty input uses the default. (Test: empty, then `30`.)""",
     inputs=["", "30"])
def _():
    def ask_int(prompt, default):
        raw = input(f"{prompt} [{default}]: ").strip()
        return int(raw) if raw else default

    print(ask_int("Follow-up days", 14), ask_int("Follow-up days", 14))

# ---------------- Advanced ----------------
@T.q(A, "Form input", """
Build a data-driven intake form: a list of field specs `(name, prompt, parser, validator, error)` drives the prompting loop; collect a
validated patient record. (Test: `maria lopez`, `1984-13-01`, `1984-03-12`, `tx`, `x@`, `maria@example.com`.)""",
     inputs=["maria lopez", "1984-13-01", "1984-03-12", "tx", "x@", "maria@example.com"])
def _():
    import re
    from datetime import date
    fields = [
        ("name", "Name: ", lambda s: s.strip().title(), lambda v: len(v.split()) >= 2, "first and last name"),
        ("dob", "DOB: ", date.fromisoformat, lambda v: v < date(2024, 6, 1), "valid past date YYYY-MM-DD"),
        ("state", "State: ", lambda s: s.strip().upper(), lambda v: re.fullmatch(r"[A-Z]{2}", v), "2 letters"),
        ("email", "Email: ", str.strip, lambda v: re.fullmatch(r"[^@\s]+@[^@\s]+\.\w+", v), "valid email"),
    ]
    record = {}
    for name, prompt, parse, valid, err in fields:
        while True:
            try:
                value = parse(input(prompt))
                if valid(value):
                    record[name] = value
                    break
            except ValueError:
                pass
            print(f"  invalid: {err}")
    print(record)

@T.q(A, "Reading stdin streams", """
Write a filter program that reads patient rows from stdin (`id|name|state` per line), writes valid rows to stdout as CSV and errors to
stderr. Test it by redirecting `sys.stdin`/`sys.stdout`/`sys.stderr` to StringIO objects.""")
def _():
    import io
    import sys

    def run():
        for n, line in enumerate(sys.stdin, 1):
            parts = [p.strip() for p in line.split("|")]
            if len(parts) == 3 and parts[0].isdigit():
                sys.stdout.write(",".join(parts) + "\n")
            else:
                sys.stderr.write(f"line {n}: bad row {line.strip()!r}\n")

    saved = sys.stdin, sys.stdout, sys.stderr
    sys.stdin = io.StringIO("101|Maria Lopez|TX\nbad\n102 | James Carter | NY\n")
    out, err = io.StringIO(), io.StringIO()
    sys.stdout, sys.stderr = out, err
    try:
        run()
    finally:
        sys.stdin, sys.stdout, sys.stderr = saved
    print("stdout:", out.getvalue().splitlines(), "stderr:", err.getvalue().splitlines())

@T.q(A, "Interactive state machine", """
Implement an interactive triage questionnaire as a state machine (a dict of states with question, transitions on yes/no and outcomes).
Walk through it with simulated answers and print the outcome ESI level. (Test: `n`, `y`, `y`.)""", inputs=["n", "y", "y"])
def _():
    flow = {
        "breathing": ("Is the patient NOT breathing? ", {"y": "ESI 1", "n": "pain"}),
        "pain": ("Severe pain (8+)? ", {"y": "vitals", "n": "ESI 4"}),
        "vitals": ("Abnormal vitals (HR>120 or SpO2<92)? ", {"y": "ESI 2", "n": "ESI 3"}),
    }
    state = "breathing"
    while state in flow:
        question, transitions = flow[state]
        ans = input(question).strip().lower()[:1]
        state = transitions.get(ans, state)
    print("Outcome:", state)

@T.q(A, "Bulk paste input", """
Accept a pasted block of lab results (multi-line, mixed separators, blank lines, `#` comments) from stdin and parse it into
`{test: float}` while reporting unparseable lines with their line numbers.""")
def _():
    import io
    import re
    import sys
    pasted = "# labs 2024-03-01\nGlucose: 105\n\nA1C = 6.1\nK+ 4.2\nHgb thirteen\nLDL\t130\n"
    saved = sys.stdin
    sys.stdin = io.StringIO(pasted)
    try:
        results, errors = {}, []
        for n, line in enumerate(sys.stdin, 1):
            line = line.split("#", 1)[0].strip()
            if not line:
                continue
            if m := re.fullmatch(r"([A-Za-z0-9+]+)\s*[:=\t ]\s*(\d+(?:\.\d+)?)", line):
                results[m.group(1)] = float(m.group(2))
            else:
                errors.append((n, line))
    finally:
        sys.stdin = saved
    print(results, errors)

@T.q(A, "Timeouts on input", """
Input can block forever. Show how to read with a timeout by running `input()` in a daemon thread with a `queue.Queue`, returning a
default if nothing arrives within 0.2 s. (Simulate a user who never types by blocking the fake input on an Event.)""")
def _():
    import builtins
    import queue
    import threading

    def input_with_timeout(prompt, timeout, default):
        q = queue.Queue()
        threading.Thread(target=lambda: q.put(builtins.input(prompt)), daemon=True).start()
        try:
            return q.get(timeout=timeout)
        except queue.Empty:
            return default

    never = threading.Event()
    real = builtins.input
    builtins.input = lambda prompt="": never.wait() or ""
    try:
        print(input_with_timeout("Confirm discharge? ", 0.2, "no answer - auto cancel"))
    finally:
        builtins.input = real
        never.set()

@T.q(A, "Command-line arguments", """
Implement a tiny subcommand CLI by hand over `sys.argv`: `amerimed patients list [--state TX]`, `amerimed claims denied`, with help text
for unknown commands. Run several argument lists.""")
def _():
    from amerimed import CLAIMS, PATIENTS

    def cli(argv):
        match argv:
            case ["patients", "list"]:
                return [p["name"] for p in PATIENTS]
            case ["patients", "list", "--state", st]:
                return [p["name"] for p in PATIENTS if p["state"] == st.upper()]
            case ["claims", "denied"]:
                return [c["claim_id"] for c in CLAIMS if c["status"] == "Denied"]
            case _:
                return "usage: amerimed (patients list [--state ST] | claims denied)"

    for argv in (["patients", "list", "--state", "tx"], ["claims", "denied"], ["billing"]):
        print(argv, "->", cli(argv))

@T.q(A, "Security", """
Explain why `eval(input())` is dangerous, then safely parse a user-typed Python-like literal (list of drug doses) with
`ast.literal_eval`, rejecting anything that isn't a list of numbers. (Test: `__import__('os').system('rm -rf /')`, `[500, 10, 5]`.)""",
     inputs=["__import__('os').system('rm -rf /')", "[500, 10, 5]"])
def _():
    import ast
    for _ in range(2):
        raw = input("Doses list: ")
        try:
            value = ast.literal_eval(raw)
            if not (isinstance(value, list) and all(isinstance(v, (int, float)) for v in value)):
                raise ValueError("not a list of numbers")
            print("  ok", value)
        except (ValueError, SyntaxError) as e:
            print("  rejected:", type(e).__name__)  # eval() would have executed the attacker's code

@T.q(A, "Input normalisation", """
Users type medication names inconsistently. Normalise input with `difflib.get_close_matches` against the formulary (from
PRESCRIPTIONS) and ask for confirmation when the match isn't exact. (Test: `metphormin`, `y`, `lisinoprill`, `n`.)""",
     inputs=["metphormin", "y", "lisinoprill", "n"])
def _():
    import difflib
    from amerimed import PRESCRIPTIONS
    formulary = sorted({r["drug"] for r in PRESCRIPTIONS})
    for _ in range(2):
        typed = input("Drug: ").strip()
        match = difflib.get_close_matches(typed.title(), formulary, n=1, cutoff=0.6)
        if not match:
            print("  not in formulary")
        elif match[0].lower() == typed.lower():
            print("  ok", match[0])
        elif input(f"  Did you mean {match[0]}? ").lower().startswith("y"):
            print("  using", match[0])
        else:
            print("  please re-enter")

@T.q(A, "Batch from file or stdin", """
Write a program that reads patient ids from a file given as `sys.argv[1]`, or from stdin when the argument is `-` or missing (like many
Unix tools). Test both modes.""")
def _():
    import io
    import sys
    from amerimed import PATIENTS
    names = {p["patient_id"]: p["name"] for p in PATIENTS}

    def main(argv, stdin):
        if len(argv) < 2 or argv[1] == "-":
            lines = stdin.read().splitlines()
        else:
            with open(argv[1]) as f:
                lines = f.read().splitlines()
        return [names.get(int(line), "?") for line in lines if line.strip()]

    with open("ids.txt", "w") as f:
        f.write("101\n104\n")
    print(main(["lookup.py", "ids.txt"], sys.stdin), main(["lookup.py", "-"], io.StringIO("103\n999\n")))

@T.q(A, "Wizard with back/undo", """
Build a multi-step input wizard where typing `back` returns to the previous question and `quit` cancels. Steps: name, ward, bed.
(Test: `Maria Lopez`, `ICU`, `back`, `ER`, `E-3`.)""", inputs=["Maria Lopez", "ICU", "back", "ER", "E-3"])
def _():
    steps = [("name", "Name: "), ("ward", "Ward: "), ("bed", "Bed: ")]
    answers, i = {}, 0
    while i < len(steps):
        key, prompt = steps[i]
        raw = input(prompt).strip()
        if raw == "quit":
            print("cancelled")
            break
        if raw == "back":
            i = max(0, i - 1)
            continue
        answers[key] = raw
        i += 1
    print(answers)

@T.q(A, "Locale-aware numbers", """
Parse numbers typed with thousands separators or a European decimal comma (`"1,250.50"`, `"1.250,50"`, `"1250"`) into floats with a
heuristic, rejecting ambiguous inputs like `"1,250"` unless the user confirms the format. (Test inputs supplied as a list.)""")
def _():
    import re

    def parse_amount(text):
        t = text.strip().replace(" ", "")
        if re.fullmatch(r"\d{1,3}(,\d{3})*\.\d+", t):
            return float(t.replace(",", ""))
        if re.fullmatch(r"\d{1,3}(\.\d{3})*,\d+", t):
            return float(t.replace(".", "").replace(",", "."))
        if re.fullmatch(r"\d+(\.\d+)?", t):
            return float(t)
        raise ValueError(f"ambiguous or invalid amount: {text!r}")

    for t in ["1,250.50", "1.250,50", "1250", "1,250", "abc"]:
        try:
            print(t, "->", parse_amount(t))
        except ValueError as e:
            print(e)

@T.q(A, "Retry limits and lockout", """
Implement a PIN entry with at most 3 attempts; after 3 failures the account locks. Attempts are compared with `hmac.compare_digest` to
avoid timing leaks. (Test: `1111`, `2222`, `3333`.)""", inputs=["1111", "2222", "3333"])
def _():
    import hmac
    correct = "4921"
    for attempt in range(1, 4):
        if hmac.compare_digest(input("PIN: "), correct):
            print("unlocked")
            break
        print(f"  wrong PIN ({3 - attempt} left)")
    else:
        print("account locked")

@T.q(A, "Structured input", """
Read a JSON object from input and validate it against required keys and types for a lab order, giving precise error messages.
(Test: `{"patient_id": "101", "test": "CBC"}`, `{"patient_id": 101, "test": "CBC", "stat": true}`.)""",
     inputs=['{"patient_id": "101", "test": "CBC"}', '{"patient_id": 101, "test": "CBC", "stat": true}'])
def _():
    import json
    schema = {"patient_id": int, "test": str, "stat": bool}
    for _ in range(2):
        try:
            order = json.loads(input("Order JSON: "))
        except json.JSONDecodeError as e:
            print("  bad JSON:", e)
            continue
        errors = [f"{k}: missing" for k in schema if k not in order]
        errors += [f"{k}: expected {t.__name__}" for k, t in schema.items() if k in order and not isinstance(order[k], t)]
        print("  errors:", errors) if errors else print("  accepted", order)

@T.q(A, "Echo-safe logging", """
Log what the user typed for auditing but mask sensitive fields: write `audited_input(prompt, sensitive=False)` that records
`(prompt, value or "***")` in an audit list. Collect a username and an SSN. (Test: `nurse01`, `123-45-6789`.)""",
     inputs=["nurse01", "123-45-6789"])
def _():
    audit = []

    def audited_input(prompt, sensitive=False):
        value = input(prompt)
        audit.append((prompt.strip(), "***" if sensitive else value))
        return value

    user = audited_input("User: ")
    ssn = audited_input("SSN: ", sensitive=True)
    print(audit, len(ssn))

@T.q(A, "Command-line arguments", """
Use `shlex.split` to parse a command line string with quotes (`'admit --name "Maria Lopez" --ward ICU'`) the way a shell would, then
build a dict of options. Compare with naive `str.split`.""")
def _():
    import shlex
    line = 'admit --name "Maria Lopez" --ward ICU'
    print(line.split())
    tokens = shlex.split(line)
    cmd, rest = tokens[0], tokens[1:]
    print(cmd, dict(zip((t.lstrip("-") for t in rest[::2]), rest[1::2])))
