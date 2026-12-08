import sys; sys.path.insert(0, __file__.rsplit("solutions", 1)[0])  # noqa: E702
from bank import Topic, B, I, A, E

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


# ---------------- Expert ----------------
@T.q(E, "Safe input validation (re-prompting with a retry limit)", """
Write `ask(prompt, convert, validate=None, attempts=3, input_fn=input)` that keeps asking until `convert` succeeds and
`validate` returns True, printing a helpful error each time, and raises `ValueError` after `attempts` failures. Empty
input means "use the default" when a `default=` is given. Use it to collect a patient's systolic BP (int 70-250),
temperature (float 90-110, default 98.6) and insurance (one of the payers, case-insensitive, returned in canonical
case). Inject `input_fn` so it can be tested without a keyboard.

Acceptance checks:

```python
answers = iter(["abc", "300", "142", "", "medicare"])
fake = lambda prompt: next(answers)
assert ask("Systolic: ", int, lambda v: 70 <= v <= 250, input_fn=fake) == 142
assert ask("Temp: ", float, lambda v: 90 <= v <= 110, default=98.6, input_fn=fake) == 98.6
assert ask("Insurance: ", payer, input_fn=fake) == "Medicare"
try:
    ask("Systolic: ", int, input_fn=lambda p: "x", attempts=2); raise AssertionError
except ValueError:
    pass
```""")
def _():
    PAYERS = ["Medicare", "Medicaid", "Aetna", "Cigna", "Self-Pay"]

    def payer(text):
        for p in PAYERS:
            if p.casefold() == text.strip().casefold():
                return p
        raise ValueError(f"unknown payer; choose one of {', '.join(PAYERS)}")

    _no_default = object()

    def ask(prompt, convert, validate=None, attempts=3, default=_no_default, input_fn=input):
        for attempt in range(1, attempts + 1):
            raw = input_fn(prompt).strip()
            if raw == "" and default is not _no_default:
                return default
            try:
                value = convert(raw)
            except ValueError as e:
                print(f"  invalid ({e}); attempt {attempt}/{attempts}")
                continue
            if validate is None or validate(value):
                return value
            print(f"  {value} is out of range; attempt {attempt}/{attempts}")
        raise ValueError(f"no valid answer after {attempts} attempts")

    answers = iter(["abc", "300", "142", "", "medicare"])

    def fake(prompt):
        value = next(answers)
        print(f"{prompt}{value}")
        return value

    assert ask("Systolic: ", int, lambda v: 70 <= v <= 250, input_fn=fake) == 142
    assert ask("Temp: ", float, lambda v: 90 <= v <= 110, default=98.6, input_fn=fake) == 98.6
    assert ask("Insurance: ", payer, input_fn=fake) == "Medicare"
    try:
        ask("Systolic: ", int, input_fn=lambda p: "x", attempts=2)
        raise AssertionError
    except ValueError as e:
        print("ValueError:", e)


@T.q(E, "Multi-line input (a small REPL)", """
Build an interactive "triage desk" loop using real `input()`: commands `add <pid> <priority 1-5>`, `next` (serve the
highest priority, FIFO within a priority), `list`, `help` and `quit`. Unknown commands and bad arguments print an error
and continue; `EOFError` (Ctrl+D / Ctrl+Z) ends the loop like `quit`. Use `heapq` with a counter for FIFO order.
Return the list of served patient ids.

Acceptance checks (the build feeds these lines to `input()`):

```text
add 101 3
add 102 1
add 103 1
add oops
next
list
next
jump
quit
```

The function returns `[102, 103]` and `list` prints `101 (priority 3)`.""", inputs=["add 101 3", "add 102 1", "add 103 1", "add oops", "next", "list", "next", "jump", "quit"])
def _():
    import heapq
    import itertools

    def triage_desk():
        queue, order, served = [], itertools.count(), []
        while True:
            try:
                line = input("triage> ").strip()
            except EOFError:
                break
            cmd, *args = line.split() or [""]
            if cmd == "quit":
                break
            elif cmd == "add":
                try:
                    pid, prio = int(args[0]), int(args[1])
                    if not 1 <= prio <= 5:
                        raise ValueError("priority must be 1-5")
                except (IndexError, ValueError) as e:
                    print(f"  usage: add <pid> <priority 1-5> ({e})")
                    continue
                heapq.heappush(queue, (prio, next(order), pid))
            elif cmd == "next":
                if queue:
                    _, _, pid = heapq.heappop(queue)
                    served.append(pid)
                    print(f"  serving {pid}")
                else:
                    print("  queue empty")
            elif cmd == "list":
                for prio, _, pid in sorted(queue):
                    print(f"  {pid} (priority {prio})")
            elif cmd == "help":
                print("  add <pid> <prio> | next | list | quit")
            else:
                print(f"  unknown command {cmd!r}, type help")
        return served

    served = triage_desk()
    print(served)
    assert served == [102, 103]


@T.q(E, "Command-line arguments (sys.argv without argparse)", """
Write `parse_argv(argv)` for a script `report.py` **without argparse**: it accepts `--from YYYY-MM-DD`, `--to
YYYY-MM-DD` (both optional, also as `--from=...`), a repeatable `--type` filter, a `-v` flag that may be stacked
(`-vv` = verbosity 2) and positional output file names. `--` ends option parsing. Errors raise `SystemExit` with
code 2 and a usage message. Then run the real script with `subprocess` to check `sys.argv` handling end to end.

Acceptance checks:

```python
o = parse_argv(["--from=2024-02-01", "--type", "Emergency", "-vv", "--type", "Inpatient", "out.csv", "--", "-odd.csv"])
assert o == {"from": "2024-02-01", "to": None, "types": ["Emergency", "Inpatient"], "verbose": 2, "files": ["out.csv", "-odd.csv"]}
for bad in (["--from"], ["--from", "2024-13-01"], ["--colour", "red"]):
    try:
        parse_argv(bad); raise AssertionError
    except SystemExit as e:
        assert e.code == 2
```""")
def _():
    import subprocess
    import sys
    from datetime import date
    from pathlib import Path

    USAGE = "usage: report.py [--from DATE] [--to DATE] [--type T]... [-v...] [--] FILE..."

    def fail(msg):
        print(f"error: {msg}\n{USAGE}", file=sys.stderr)
        raise SystemExit(2)

    def parse_argv(argv):
        opts = {"from": None, "to": None, "types": [], "verbose": 0, "files": []}
        args = list(argv)
        while args:
            arg = args.pop(0)
            if arg == "--":
                opts["files"] += args
                break
            if arg.startswith("--"):
                name, eq, value = arg[2:].partition("=")
                if name not in ("from", "to", "type"):
                    fail(f"unknown option --{name}")
                if not eq:
                    if not args:
                        fail(f"--{name} needs a value")
                    value = args.pop(0)
                if name == "type":
                    opts["types"].append(value)
                else:
                    try:
                        date.fromisoformat(value)
                    except ValueError:
                        fail(f"--{name}: {value!r} is not a date")
                    opts[name] = value
            elif arg.startswith("-") and len(arg) > 1 and set(arg[1:]) == {"v"}:
                opts["verbose"] += len(arg) - 1
            else:
                opts["files"].append(arg)
        return opts

    o = parse_argv(["--from=2024-02-01", "--type", "Emergency", "-vv", "--type", "Inpatient", "out.csv", "--",
                    "-odd.csv"])
    print(o)
    assert o == {"from": "2024-02-01", "to": None, "types": ["Emergency", "Inpatient"], "verbose": 2,
                 "files": ["out.csv", "-odd.csv"]}
    for bad in (["--from"], ["--from", "2024-13-01"], ["--colour", "red"]):
        try:
            parse_argv(bad)
            raise AssertionError
        except SystemExit as e:
            assert e.code == 2

    Path("report.py").write_text("import sys\nprint(sys.argv[1:])\n")
    r = subprocess.run([sys.executable, "report.py", "--type", "Emergency Room", "-v"], capture_output=True, text=True)
    print("script saw:", r.stdout.strip())


@T.q(E, "Handling numeric input (units and locales)", """
Nurses type weights and temperatures in different units. Write `parse_measure(text, kind)` that accepts
`"72 kg"`, `"158.7 lb"`, `"158.7lbs"`, `"11 st 4 lb"` (stone + pounds) for weight (returns kg rounded to 1 decimal)
and `"38.2 C"`, `"100.8°F"`, `"100,8 F"` (comma decimal) for temperature (returns °F rounded to 1 decimal). A bare
number is assumed to be kg / °F. Reject negative values, unknown units and impossible values (weight 0.5-400 kg,
temperature 85-115 °F) with `ValueError`.

Acceptance checks:

```python
assert parse_measure("72 kg", "weight") == 72.0 and parse_measure("158.7 lb", "weight") == 72.0
assert parse_measure("158.7lbs", "weight") == 72.0 and parse_measure("11 st 4 lb", "weight") == 71.7
assert parse_measure("38.2 C", "temp") == 100.8 and parse_measure("100,8 F", "temp") == 100.8
assert parse_measure("100.8°F", "temp") == 100.8 and parse_measure("98.6", "temp") == 98.6
for bad in [("-5 kg", "weight"), ("72 furlongs", "weight"), ("50 C", "temp"), ("", "temp")]:
    try:
        parse_measure(*bad); raise AssertionError(bad)
    except ValueError:
        pass
```""")
def _():
    import re

    NUMBER = r"(-?\d+(?:[.,]\d+)?)"

    def num(s):
        return float(s.replace(",", "."))

    def parse_measure(text, kind):
        t = text.strip().lower().replace("°", "")
        if kind == "weight":
            if m := re.fullmatch(rf"{NUMBER}\s*st\s*{NUMBER}\s*lbs?", t):
                kg = (num(m[1]) * 14 + num(m[2])) * 0.45359237
            elif m := re.fullmatch(rf"{NUMBER}\s*(kg|lbs?)?", t):
                value = num(m[1])
                kg = value * 0.45359237 if m[2] and m[2].startswith("lb") else value
            else:
                raise ValueError(f"cannot read weight {text!r}")
            if not 0.5 <= kg <= 400:
                raise ValueError(f"weight {kg:.1f} kg is impossible")
            return round(kg, 1)
        if kind == "temp":
            m = re.fullmatch(rf"{NUMBER}\s*([cf])?", t)
            if not m:
                raise ValueError(f"cannot read temperature {text!r}")
            value = num(m[1])
            f = value * 9 / 5 + 32 if m[2] == "c" else value
            if not 85 <= f <= 115:
                raise ValueError(f"temperature {f:.1f} F is impossible")
            return round(f, 1)
        raise ValueError(f"unknown kind {kind!r}")

    assert parse_measure("72 kg", "weight") == 72.0 and parse_measure("158.7 lb", "weight") == 72.0
    assert parse_measure("158.7lbs", "weight") == 72.0 and parse_measure("11 st 4 lb", "weight") == 71.7
    assert parse_measure("38.2 C", "temp") == 100.8 and parse_measure("100,8 F", "temp") == 100.8
    assert parse_measure("100.8°F", "temp") == 100.8 and parse_measure("98.6", "temp") == 98.6
    for bad in [("-5 kg", "weight"), ("72 furlongs", "weight"), ("50 C", "temp"), ("", "temp")]:
        try:
            parse_measure(*bad)
            raise AssertionError(bad)
        except ValueError as e:
            print("ValueError:", e)


@T.q(E, "The input() function (testing interactive code)", """
Write an interactive `register_patient()` that asks for name, date of birth and state with `input()`, validates each
answer (re-asking on bad input), and returns a dict. Then test it **three** ways without a keyboard: (1) replace
`builtins.input` with `unittest.mock.patch` and `side_effect`, (2) redirect `sys.stdin` to an `io.StringIO`, and
(3) run it in a subprocess with `input=` text. All three must return the same dict.

Acceptance checks:

```python
expected = {"name": "Maria Lopez", "dob": "1984-03-12", "state": "TX"}
answers = ["  maria lopez ", "12/03/1984", "1984-03-12", "Texas", "tx"]
assert via_mock(answers) == via_stdin(answers) == via_subprocess(answers) == expected
```""")
def _():
    import builtins
    import io
    import json
    import subprocess
    import sys
    from pathlib import Path
    from unittest import mock

    SOURCE = '''
import datetime as dt

def ask(prompt, check):
    while True:
        value = input(prompt).strip()
        try:
            return check(value)
        except ValueError as e:
            print(f"  {e}")

def name_ok(v):
    if not v:
        raise ValueError("name is required")
    return " ".join(v.split()).title()

def dob_ok(v):
    return dt.date.fromisoformat(v).isoformat()

def state_ok(v):
    if len(v) != 2 or not v.isalpha():
        raise ValueError("use a 2-letter state code")
    return v.upper()

def register_patient():
    return {"name": ask("Name: ", name_ok), "dob": ask("DOB (YYYY-MM-DD): ", dob_ok),
            "state": ask("State: ", state_ok)}
'''
    Path("registration.py").write_text(SOURCE + '\nif __name__ == "__main__":\n    import json\n'
                                                '    print(json.dumps(register_patient()))\n')
    ns = {}
    exec(SOURCE, ns)
    register_patient = ns["register_patient"]

    def via_mock(answers):
        with mock.patch.object(builtins, "input", side_effect=answers):
            return register_patient()

    def via_stdin(answers):
        saved = sys.stdin
        sys.stdin = io.StringIO("\n".join(answers) + "\n")  # the real input() reads sys.stdin
        try:
            return register_patient()
        finally:
            sys.stdin = saved

    def via_subprocess(answers):
        r = subprocess.run([sys.executable, "registration.py"], input="\n".join(answers) + "\n",
                           capture_output=True, text=True)
        last = r.stdout.strip().splitlines()[-1]  # prompts have no newline, so the JSON follows the last prompt
        return json.loads(last[last.index("{"):])

    expected = {"name": "Maria Lopez", "dob": "1984-03-12", "state": "TX"}
    answers = ["  maria lopez ", "12/03/1984", "1984-03-12", "Texas", "tx"]
    a, b, c = via_mock(answers), via_stdin(answers), via_subprocess(answers)
    print()
    print(a)
    assert a == b == c == expected
