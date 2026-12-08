# 42 · Sending Email (smtplib + email) — instructor solutions

[Instructor index](README.md) · [Student questions](../questions/42_email.md) · Source: [42_email.py](42_email.py)

Reference answers only: any answer that produces the same result is acceptable. Output shown is from an actual run against `amerimed.py`.

## Helpers used in these answers

Some answers call these small helpers (sample files, setup). Define them first when running an answer on its own.

```python
class FakeSMTP:
    """Stand-in for smtplib.SMTP that records messages instead of sending them (used by the answers)."""
    sent = []

    def __init__(self, host="localhost", port=25, timeout=10):
        self.host, self.port, self.logged_in, self.tls = host, port, None, False

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def starttls(self, context=None):
        self.tls = True

    def login(self, user, password):
        self.logged_in = user

    def send_message(self, msg, from_addr=None, to_addrs=None):
        FakeSMTP.sent.append(msg)
        return {}


def _fake_smtp_server(user="clinic", password="s3cret"):
    """Helper used by the Expert answers: a tiny local SMTP server (no TLS) that records what it receives.

    Recipients at invalid.example are refused permanently (550); addresses starting with "busy" get a temporary
    451 the first time and are accepted on the next attempt. Returns (host, port, inbox, stop)."""
    import base64
    import socketserver
    import threading

    inbox, busy_seen = [], set()

    class Handler(socketserver.StreamRequestHandler):
        def send(self, line):
            self.wfile.write((line + "\r\n").encode())

        def handle(self):
            self.send("220 fake.amerimed.example ESMTP")
            sender, rcpts, authed = None, [], False
            while True:
                raw = self.rfile.readline()
                if not raw:
                    return
                line = raw.decode().rstrip("\r\n")
                cmd = line[:4].upper()
                if cmd in ("EHLO", "HELO"):
                    self.send("250-fake.amerimed.example")
                    self.send("250 AUTH PLAIN")
                elif cmd == "AUTH":
                    _, user_, pw = base64.b64decode(line.split()[2]).decode().split("\0")
                    authed = (user_, pw) == (user, password)
                    self.send("235 OK" if authed else "535 authentication failed")
                elif cmd == "MAIL":
                    if not authed:
                        self.send("530 authentication required")
                        continue
                    sender, rcpts = line[10:].strip("<> "), []
                    self.send("250 OK")
                elif cmd == "RCPT":
                    addr = line[8:].strip("<> ")
                    if addr.endswith("@invalid.example"):
                        self.send("550 no such user")
                    elif addr.startswith("busy") and addr not in busy_seen:
                        busy_seen.add(addr)
                        self.send("451 mailbox busy, try later")
                    else:
                        rcpts.append(addr)
                        self.send("250 OK")
                elif cmd == "DATA":
                    self.send("354 end with <CRLF>.<CRLF>")
                    data = []
                    while (chunk := self.rfile.readline()) not in (b".\r\n", b""):
                        data.append(chunk[1:] if chunk.startswith(b"..") else chunk)
                    inbox.append({"from": sender, "to": list(rcpts), "data": b"".join(data)})
                    self.send("250 queued")
                elif cmd == "RSET":
                    sender, rcpts = None, []
                    self.send("250 OK")
                elif cmd == "NOOP":
                    self.send("250 OK")
                elif cmd == "QUIT":
                    self.send("221 bye")
                    return
                else:
                    self.send("502 not implemented")

    server = socketserver.ThreadingTCPServer(("127.0.0.1", 0), Handler)
    server.daemon_threads = True
    threading.Thread(target=server.serve_forever, daemon=True).start()

    def stop():
        server.shutdown()
        server.server_close()

    return "127.0.0.1", server.server_address[1], inbox, stop
```

## Beginner

### MAIL-B01 · Plain text email

Build a plain-text `EmailMessage` from `noreply@amerimed.example` to `maria.lopez@example.com` with subject `Appointment reminder` and a short
body. Print the headers and body.

```python
from email.message import EmailMessage
msg = EmailMessage()
msg["From"] = "noreply@amerimed.example"
msg["To"] = "maria.lopez@example.com"
msg["Subject"] = "Appointment reminder"
msg.set_content("Hello Maria,\nYour appointment is on 2024-03-07 at 09:00.\nAmeriMed Healthcare")
print(msg["Subject"], "|", msg["To"])
print(msg.get_content().strip())
```

Output:

```text
Appointment reminder | maria.lopez@example.com
Hello Maria,
Your appointment is on 2024-03-07 at 09:00.
AmeriMed Healthcare
```

### MAIL-B02 · Sending with smtplib

Send the reminder with `smtplib.SMTP("localhost", 25)` inside a `with` block using `send_message`. (Needs a local mail server — shown, not run.)

```python
import smtplib
from email.message import EmailMessage
msg = EmailMessage()
msg["From"], msg["To"], msg["Subject"] = "noreply@amerimed.example", "maria.lopez@example.com", "Appointment reminder"
msg.set_content("Your appointment is on 2024-03-07 at 09:00.")
with smtplib.SMTP("localhost", 25, timeout=10) as server:
    server.send_message(msg)
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### MAIL-B03 · Sending to a fake server

Send the same message through the `FakeSMTP` class (same interface as `smtplib.SMTP`) and print how many messages were "sent" and to whom.

```python
from email.message import EmailMessage
FakeSMTP.sent.clear()
msg = EmailMessage()
msg["From"], msg["To"], msg["Subject"] = "noreply@amerimed.example", "maria.lopez@example.com", "Appointment reminder"
msg.set_content("Your appointment is on 2024-03-07 at 09:00.")
with FakeSMTP("localhost", 25) as server:
    server.send_message(msg)
print(len(FakeSMTP.sent), FakeSMTP.sent[0]["To"])
```

Output:

```text
1 maria.lopez@example.com
```

### MAIL-B04 · Multiple recipients

Send one message to two recipients and CC the clinic manager; print the `To` and `Cc` headers.

```python
from email.message import EmailMessage
msg = EmailMessage()
msg["From"] = "billing@amerimed.example"
msg["To"] = ", ".join(["jcarter@example.com", "emily.d@example.com"])
msg["Cc"] = "manager@amerimed.example"
msg["Subject"] = "Statement available"
msg.set_content("Your statement is ready in the patient portal.")
print(msg["To"], "|", msg["Cc"])
```

Output:

```text
jcarter@example.com, emily.d@example.com | manager@amerimed.example
```

### MAIL-B05 · Body from data

Build a reminder body for patient 104 from PATIENTS and ENCOUNTERS (name and open encounter date) using an f-string template.

```python
from email.message import EmailMessage
from amerimed import ENCOUNTERS, PATIENTS
p = next(x for x in PATIENTS if x["patient_id"] == 104)
e = next(x for x in ENCOUNTERS if x["patient_id"] == 104 and x["status"] == "Open")
msg = EmailMessage()
msg["Subject"] = "Your visit"
msg.set_content(f"Dear {p['name']},\nYour {e['type'].lower()} visit from {e['date']} is still open.\nAmeriMed Healthcare")
print(msg.get_content().strip())
```

Output:

```text
Dear Robert Chen,
Your inpatient visit from 2024-02-11 is still open.
AmeriMed Healthcare
```

### MAIL-B06 · HTML email

Create an email with a plain-text body and an HTML alternative (`add_alternative(..., subtype="html")`). Print the content types of the parts.

```python
from email.message import EmailMessage
msg = EmailMessage()
msg["Subject"] = "Lab results available"
msg.set_content("Your lab results are available in the portal.")
msg.add_alternative("<p>Your <b>lab results</b> are available in the <a href='https://portal.example'>portal</a>.</p>",
                    subtype="html")
print(msg.get_content_type(), [part.get_content_type() for part in msg.iter_parts()])
```

Output:

```text
multipart/alternative ['text/plain', 'text/html']
```

### MAIL-B07 · Attachments

Attach a small CSV file (`statement.csv`, created from CLAIMS for one patient) to an email with `add_attachment`. Print the attachment's filename
and content type.

```python
import csv
from email.message import EmailMessage
from amerimed import CLAIMS
with open("statement.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["claim_id", "billed", "paid"])
    w.writerow([CLAIMS[0]["claim_id"], CLAIMS[0]["billed"], CLAIMS[0]["paid"]])
msg = EmailMessage()
msg["Subject"] = "Your statement"
msg.set_content("Please find your statement attached.")
with open("statement.csv", "rb") as f:
    msg.add_attachment(f.read(), maintype="text", subtype="csv", filename="statement.csv")
att = next(msg.iter_attachments())
print(att.get_filename(), att.get_content_type())
```

Output:

```text
statement.csv text/csv
```

### MAIL-B08 · Message as text

Print the full raw message (`msg.as_string()`) of a simple email and count its lines.

```python
from email.message import EmailMessage
msg = EmailMessage()
msg["From"], msg["To"], msg["Subject"] = "a@amerimed.example", "b@example.com", "Test"
msg.set_content("Hello")
raw = msg.as_string()
print(raw.splitlines()[:4], len(raw.splitlines()))
```

Output:

```text
['From: a@amerimed.example', 'To: b@example.com', 'Subject: Test', 'Content-Type: text/plain; charset="utf-8"'] 8
```

### MAIL-B09 · Date and Message-ID

Add a `Date` header with `email.utils.formatdate(localtime=False)` and a `Message-ID` with `email.utils.make_msgid(domain="amerimed.example")`.
Print whether both look right (without printing the changing values).

```python
from email.message import EmailMessage
from email.utils import formatdate, make_msgid
msg = EmailMessage()
msg["Date"] = formatdate(localtime=False)
msg["Message-ID"] = make_msgid(domain="amerimed.example")
print(msg["Date"].endswith("-0000"), msg["Message-ID"].endswith("@amerimed.example>"))
```

Output:

```text
True True
```

### MAIL-B10 · Display names

Use `email.headerregistry.Address` / `email.utils.formataddr` to build `"AmeriMed Billing" <billing@amerimed.example>`.

```python
from email.utils import formataddr, parseaddr
addr = formataddr(("AmeriMed Billing", "billing@amerimed.example"))
print(addr, parseaddr(addr))
```

Output:

```text
AmeriMed Billing <billing@amerimed.example> ('AmeriMed Billing', 'billing@amerimed.example')
```

### MAIL-B11 · Non-ASCII content

Send a message whose subject and body contain accents (`Recordatorio de cita — José`). Show that `EmailMessage` encodes it correctly (print the
decoded subject).

```python
from email import message_from_string, policy
from email.message import EmailMessage
msg = EmailMessage()
msg["Subject"] = "Recordatorio de cita — José"
msg.set_content("Hola José, su cita es mañana.")
back = message_from_string(msg.as_string(), policy=policy.default)
print(back["Subject"], back.get_content().strip())
```

Output:

```text
Recordatorio de cita — José Hola José, su cita es mañana.
```

### MAIL-B12 · Email validation

Before sending, skip patients with no email or an invalid one (no `@`). Print who would be emailed from PATIENTS.

```python
from amerimed import PATIENTS
print([p["email"] for p in PATIENTS if p["email"] and "@" in p["email"]])
```

Output:

```text
['maria.lopez@example.com', 'jcarter@example.com', 'aisha.khan@example.com', 'emily.d@example.com', 'dwilson@example.com', 'sofia.rossi@example.com', 'mbrown@example.com']
```

### MAIL-B13 · Subject templates

Create subjects for different claim statuses with a dict of templates (`"Paid": "Payment received for {claim_id}"`, ...) for every claim.

```python
from amerimed import CLAIMS
templates = {"Paid": "Payment received for {claim_id}", "Denied": "Action needed: claim {claim_id} denied",
             "Pending": "Claim {claim_id} is being processed"}
for c in CLAIMS[:4]:
    print(templates[c["status"]].format(**c))
```

Output:

```text
Payment received for C-5001
Payment received for C-5002
Action needed: claim C-5003 denied
Payment received for C-5004
```

### MAIL-B14 · Reading a message

Parse a raw email string with `email.message_from_string(..., policy=policy.default)` and print the sender, subject and body.

```python
from email import message_from_string, policy
raw = "From: lab@amerimed.example\nTo: dr.reed@amerimed.example\nSubject: Critical value\n\nPatient 103 potassium 6.2"
msg = message_from_string(raw, policy=policy.default)
print(msg["From"], "|", msg["Subject"], "|", msg.get_content().strip())
```

Output:

```text
lab@amerimed.example | Critical value | Patient 103 potassium 6.2
```

### MAIL-B15 · Login and TLS

Show the steps to send through an authenticated server with STARTTLS: `ehlo`, `starttls(context=ssl.create_default_context())`, `login`,
`send_message`. Use the FakeSMTP to verify TLS was started before login.

```python
import ssl
from email.message import EmailMessage
msg = EmailMessage()
msg["From"], msg["To"], msg["Subject"] = "noreply@amerimed.example", "x@example.com", "Hi"
msg.set_content("Hi")
with FakeSMTP("smtp.amerimed.example", 587) as server:
    server.starttls(context=ssl.create_default_context())
    server.login("noreply@amerimed.example", "app-password")
    server.send_message(msg)
    print(server.port, server.tls, server.logged_in)
```

Output:

```text
587 True noreply@amerimed.example
```

## Intermediate

### MAIL-I01 · Mail merge

Send an appointment reminder to every patient who has an Open encounter and an email address (mail merge). Use FakeSMTP and print the recipients and
subjects of the sent messages.

```python
from email.message import EmailMessage
from amerimed import ENCOUNTERS, PATIENTS
FakeSMTP.sent.clear()
patients = {p["patient_id"]: p for p in PATIENTS}
with FakeSMTP() as server:
    for e in ENCOUNTERS:
        p = patients[e["patient_id"]]
        if e["status"] == "Open" and p["email"]:
            msg = EmailMessage()
            msg["From"] = "reminders@amerimed.example"
            msg["To"] = p["email"]
            msg["Subject"] = f"Follow-up for your visit on {e['date']}"
            msg.set_content(f"Dear {p['name']},\nPlease complete your visit #{e['encounter_id']}.")
            server.send_message(msg)
print([(m["To"], m["Subject"]) for m in FakeSMTP.sent])
```

Output:

```text
[('sofia.rossi@example.com', 'Follow-up for your visit on 2024-03-07'), ('aisha.khan@example.com', 'Follow-up for your visit on 2024-03-25')]
```

### MAIL-I02 · HTML templates

Render an HTML statement table for a patient's claims with `string.Template`, escaping values with `html.escape`, and add it as the HTML alternative
of an email.

```python
import html
from email.message import EmailMessage
from string import Template
from amerimed import CLAIMS, ENCOUNTERS
enc_pid = {e["encounter_id"]: e["patient_id"] for e in ENCOUNTERS}
rows = "".join(f"<tr><td>{html.escape(c['claim_id'])}</td><td>${c['billed']:,.2f}</td><td>{html.escape(c['status'])}</td></tr>"
               for c in CLAIMS if enc_pid[c["encounter_id"]] == 102)
tpl = Template("<h2>Statement for $name</h2><table><tr><th>Claim</th><th>Billed</th><th>Status</th></tr>$rows</table>")
msg = EmailMessage()
msg["Subject"] = "Your AmeriMed statement"
msg.set_content("Your statement is attached as HTML.")
msg.add_alternative(tpl.substitute(name=html.escape("James Carter"), rows=rows), subtype="html")
print(msg.get_body(preferencelist=("html",)).get_content()[:120])
```

Output:

```text
<h2>Statement for James Carter</h2><table><tr><th>Claim</th><th>Billed</th><th>Status</th></tr><tr><td>C-5002</td><td>$5
```

### MAIL-I03 · Inline images

Embed an inline image (a tiny PNG) in an HTML email using a `cid:` reference (`make_msgid` + `add_related`). Print the structure of the parts.

```python
import base64
from email.message import EmailMessage
from email.utils import make_msgid
png = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg==")
cid = make_msgid(domain="amerimed.example")
msg = EmailMessage()
msg["Subject"] = "Newsletter"
msg.set_content("AmeriMed newsletter")
msg.add_alternative(f'<p>Welcome!</p><img src="cid:{cid[1:-1]}">', subtype="html")
msg.get_payload()[1].add_related(png, maintype="image", subtype="png", cid=cid)
print([p.get_content_type() for p in msg.walk()])
```

Output:

```text
['multipart/alternative', 'text/plain', 'multipart/related', 'text/html', 'image/png']
```

### MAIL-I04 · Multiple attachments

Attach a PDF-like binary file, a CSV and a JSON file, guessing the MIME types with `mimetypes.guess_type`. Print the attachments.

```python
import json
import mimetypes
from email.message import EmailMessage
from pathlib import Path
from amerimed import CLAIMS
Path("report.pdf").write_bytes(b"%PDF-1.4 fake")
Path("claims.csv").write_text("claim_id,status\nC-5001,Paid\n")
Path("claims.json").write_text(json.dumps(CLAIMS[:2]))
msg = EmailMessage()
msg["Subject"] = "Monthly billing pack"
msg.set_content("Attached: monthly reports.")
for name in ("report.pdf", "claims.csv", "claims.json"):
    ctype, _ = mimetypes.guess_type(name)
    maintype, subtype = (ctype or "application/octet-stream").split("/")
    msg.add_attachment(Path(name).read_bytes(), maintype=maintype, subtype=subtype, filename=name)
print([(a.get_filename(), a.get_content_type()) for a in msg.iter_attachments()])
```

Output:

```text
[('report.pdf', 'application/pdf'), ('claims.csv', 'application/vnd.ms-excel'), ('claims.json', 'application/json')]
```

### MAIL-I05 · Extracting attachments

Parse a received email (build one with an attachment first, convert to bytes, parse back with `BytesParser`) and save each attachment to an
`inbox/` folder.

```python
import os
from email import policy
from email.message import EmailMessage
from email.parser import BytesParser
msg = EmailMessage()
msg["Subject"] = "Lab report"
msg.set_content("See attached.")
msg.add_attachment(b"GLU,105\nA1C,6.1\n", maintype="text", subtype="csv", filename="labs_103.csv")
received = BytesParser(policy=policy.default).parsebytes(msg.as_bytes())
os.makedirs("inbox", exist_ok=True)
for att in received.iter_attachments():
    with open(os.path.join("inbox", att.get_filename()), "wb") as f:
        f.write(att.get_payload(decode=True))
print(os.listdir("inbox"), open("inbox/labs_103.csv").read().split())
```

Output:

```text
['labs_103.csv'] ['GLU,105', 'A1C,6.1']
```

### MAIL-I06 · Error handling

Handle SMTP errors when sending a batch: a fake server that raises `smtplib.SMTPRecipientsRefused` for one address. Continue sending the others and
report failures.

```python
import smtplib
from email.message import EmailMessage

class FlakySMTP(FakeSMTP):
    def send_message(self, msg, from_addr=None, to_addrs=None):
        if "bad" in msg["To"]:
            raise smtplib.SMTPRecipientsRefused({msg["To"]: (550, b"mailbox unavailable")})
        return super().send_message(msg)

FakeSMTP.sent.clear()
failures = []
with FlakySMTP() as server:
    for to in ("maria.lopez@example.com", "bad.address@example.com", "jcarter@example.com"):
        msg = EmailMessage()
        msg["To"], msg["Subject"] = to, "Reminder"
        msg.set_content("Reminder")
        try:
            server.send_message(msg)
        except smtplib.SMTPRecipientsRefused as e:
            failures.append((to, list(e.recipients.values())[0][0]))
print(len(FakeSMTP.sent), failures)
```

Output:

```text
2 [('bad.address@example.com', 550)]
```

### MAIL-I07 · Configuration

Read SMTP settings (host, port, user, use_tls) from environment variables with defaults, and the password from an env var, then print the
connection plan without the password.

```python
import os
os.environ.update({"SMTP_HOST": "smtp.amerimed.example", "SMTP_PORT": "587", "SMTP_USER": "noreply@amerimed.example",
                   "SMTP_PASSWORD": "app-password"})
cfg = {"host": os.environ.get("SMTP_HOST", "localhost"), "port": int(os.environ.get("SMTP_PORT", "25")),
       "user": os.environ.get("SMTP_USER"), "use_tls": os.environ.get("SMTP_TLS", "yes") == "yes"}
password = os.environ.get("SMTP_PASSWORD")
print(cfg, "password set:", bool(password))
for k in ("SMTP_HOST", "SMTP_PORT", "SMTP_USER", "SMTP_PASSWORD"):
    del os.environ[k]
```

Output:

```text
{'host': 'smtp.amerimed.example', 'port': 587, 'user': 'noreply@amerimed.example', 'use_tls': True} password set: True
```

### MAIL-I08 · SMTP_SSL

Show how to send via implicit TLS on port 465 with `smtplib.SMTP_SSL(host, 465, context=ssl.create_default_context())`. (Needs a real server —
shown, not run.)

```python
import os
import smtplib
import ssl
from email.message import EmailMessage
msg = EmailMessage()
msg["From"], msg["To"], msg["Subject"] = "noreply@amerimed.example", "oncall@amerimed.example", "Test"
msg.set_content("Test message")
with smtplib.SMTP_SSL("smtp.amerimed.example", 465, context=ssl.create_default_context(), timeout=10) as server:
    server.login("noreply@amerimed.example", os.environ["SMTP_PASSWORD"])
    server.send_message(msg)
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### MAIL-I09 · Bulk send with BCC

Send one announcement to many patients without exposing addresses to each other: put them in `Bcc` (or pass `to_addrs` explicitly) and show the
`Bcc` header is removed by `send_message` but recipients are still used.

```python
from email.message import EmailMessage
from amerimed import PATIENTS
recipients = [p["email"] for p in PATIENTS if p["email"]]
msg = EmailMessage()
msg["From"] = "news@amerimed.example"
msg["To"] = "news@amerimed.example"
msg["Bcc"] = ", ".join(recipients)
msg["Subject"] = "Flu shots available"
msg.set_content("Flu shots are available at all AmeriMed clinics.")
raw = msg.as_string()
print(len(recipients), "Bcc:" in raw)  # smtplib.send_message strips Bcc from the transmitted copy but delivers to those addresses
```

Output:

```text
7 True
```

### MAIL-I10 · Plain-text fallback

Generate a plain-text version of an HTML body automatically by stripping tags with `html.parser.HTMLParser`, and use both in a multipart email.

```python
from email.message import EmailMessage
from html.parser import HTMLParser

class TextExtractor(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []

    def handle_data(self, data):
        self.parts.append(data)

    def handle_starttag(self, tag, attrs):
        if tag in ("p", "br", "tr", "li"):
            self.parts.append("\n")

html_body = "<p>Dear Maria,</p><p>Your results for <b>A1C</b> are ready.</p><ul><li>Login</li><li>Open Labs</li></ul>"
ex = TextExtractor()
ex.feed(html_body)
text = "".join(ex.parts).strip()
msg = EmailMessage()
msg.set_content(text)
msg.add_alternative(html_body, subtype="html")
print(text)
```

Output:

```text
Dear Maria,
Your results for A1C are ready.
Login
Open Labs
```

### MAIL-I11 · Size limits

Before attaching files, enforce a 10 MB total limit; skip files that would exceed it and mention them in the body. Simulate with three files of
4 MB, 5 MB and 3 MB.

```python
from email.message import EmailMessage
files = {"scan1.bin": 4, "scan2.bin": 5, "scan3.bin": 3}
limit, used, chosen, skipped = 10 * 1024 * 1024, 0, [], []
for name, mb in files.items():
    data = bytes(mb * 1024 * 1024)
    if used + len(data) > limit:
        skipped.append(name)
        continue
    chosen.append((name, data))
    used += len(data)
msg = EmailMessage()
msg["Subject"] = "Imaging files"
msg.set_content("Attached imaging files." + (f" Not attached (too large): {', '.join(skipped)}" if skipped else ""))
for name, data in chosen:  # the body must be set before attachments turn the message into multipart
    msg.add_attachment(data, maintype="application", subtype="octet-stream", filename=name)
print([a.get_filename() for a in msg.iter_attachments()], skipped)
```

Output:

```text
['scan1.bin', 'scan2.bin'] ['scan3.bin']
```

### MAIL-I12 · Testing email code

Write `send_denial_notice(claim, smtp_factory)` that sends a notice for denied claims. Test it by passing `FakeSMTP` as the factory and asserting on
the captured message (recipient, subject contains the claim id).

```python
from email.message import EmailMessage

def send_denial_notice(claim, to, smtp_factory):
    if claim["status"] != "Denied":
        return False
    msg = EmailMessage()
    msg["From"], msg["To"] = "billing@amerimed.example", to
    msg["Subject"] = f"Claim {claim['claim_id']} was denied"
    msg.set_content(f"Your claim of ${claim['billed']:,.2f} was denied by {claim['payer']}.")
    with smtp_factory() as s:
        s.send_message(msg)
    return True

from amerimed import CLAIMS
FakeSMTP.sent.clear()
assert send_denial_notice(CLAIMS[2], "aisha.khan@example.com", FakeSMTP)
assert not send_denial_notice(CLAIMS[0], "maria.lopez@example.com", FakeSMTP)
m = FakeSMTP.sent[0]
assert m["To"] == "aisha.khan@example.com" and "C-5003" in m["Subject"]
print("email tests passed")
```

Output:

```text
email tests passed
```

### MAIL-I13 · Local debugging server

Explain how to test against a real SMTP protocol locally without sending mail: run a debugging server such as `python -m aiosmtpd -n -l
localhost:1025` (prints messages) and point smtplib at port 1025. Write the send code for that server.

```python
import smtplib
from email.message import EmailMessage
msg = EmailMessage()
msg["From"], msg["To"], msg["Subject"] = "dev@amerimed.example", "test@example.com", "Local test"
msg.set_content("This goes to the local debugging server, not the internet.")
with smtplib.SMTP("localhost", 1025) as server:
    server.send_message(msg)
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### MAIL-I14 · Reply and forward

Create a reply to a received message: set `In-Reply-To` and `References` to the original `Message-ID`, prefix the subject with `Re:` once, and quote the
original body with `> `.

```python
from email.message import EmailMessage
original = EmailMessage()
original["Message-ID"] = "<abc123@portal.amerimed.example>"
original["From"], original["Subject"] = "maria.lopez@example.com", "Question about my bill"
original.set_content("Why was I charged $36?\nThanks")
reply = EmailMessage()
reply["To"] = original["From"]
subject = original["Subject"]
reply["Subject"] = subject if subject.lower().startswith("re:") else f"Re: {subject}"
reply["In-Reply-To"] = reply["References"] = original["Message-ID"]
quoted = "\n".join("> " + line for line in original.get_content().splitlines())
reply.set_content(f"Hello Maria,\nThe $36 is your copay balance.\n\n{quoted}")
print(reply["Subject"], reply["In-Reply-To"])
print(reply.get_content().strip())
```

Output:

```text
Re: Question about my bill <abc123@portal.amerimed.example>
Hello Maria,
The $36 is your copay balance.

> Why was I charged $36?
> Thanks
```

### MAIL-I15 · Calendar invites

Attach an iCalendar (`.ics`) appointment invite (`text/calendar; method=REQUEST`) for patient 101's visit at 09:00 on 2024-03-07 with a 30-minute
duration, so email clients show an "Add to calendar" button. Print the attachment's content type and DTSTART line.

```python
from email.message import EmailMessage
ics = "\r\n".join(["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//AmeriMed//Scheduling//EN", "METHOD:REQUEST", "BEGIN:VEVENT",
                   "UID:appt-1011@amerimed.example", "DTSTAMP:20240301T080000Z", "DTSTART:20240307T150000Z",
                   "DTEND:20240307T153000Z", "SUMMARY:AmeriMed appointment", "LOCATION:AmeriMed Austin Clinic",
                   "END:VEVENT", "END:VCALENDAR", ""])
msg = EmailMessage()
msg["To"], msg["Subject"] = "maria.lopez@example.com", "Appointment on 2024-03-07"
msg.set_content("Your appointment is attached as a calendar invite.")
msg.add_attachment(ics.encode(), maintype="text", subtype="calendar", filename="appointment.ics", params={"method": "REQUEST"})
att = next(msg.iter_attachments())
print(att.get_content_type(), att.get_param("method"), [l for l in ics.splitlines() if l.startswith("DTSTART")][0])
```

Output:

```text
text/calendar REQUEST DTSTART:20240307T150000Z
```

## Advanced

### MAIL-A01 · Email address validation

Validate patient email addresses more strictly before sending: parse with `email.headerregistry.Address`, require a dot in the domain, reject
consecutive dots and spaces, and lower-case the domain. Return cleaned addresses or reasons for a list of tricky inputs.

```python
from email.errors import HeaderParseError
from email.headerregistry import Address

def clean(raw):
    raw = raw.strip()
    if " " in raw or ".." in raw:
        return None, "spaces or consecutive dots"
    try:
        addr = Address(addr_spec=raw)
    except (ValueError, IndexError, HeaderParseError) as e:
        return None, f"unparseable ({type(e).__name__})"
    if "." not in addr.domain:
        return None, "domain has no dot"
    return f"{addr.username}@{addr.domain.lower()}", "ok"

for raw in ["Maria.Lopez@Example.COM", "jcarter@localhost", "a..b@example.com", "no-at-sign", " emily.d@example.com "]:
    print(repr(raw), clean(raw))
```

Output:

```text
'Maria.Lopez@Example.COM' ('Maria.Lopez@example.com', 'ok')
'jcarter@localhost' (None, 'domain has no dot')
'a..b@example.com' (None, 'spaces or consecutive dots')
'no-at-sign' (None, 'unparseable (InvalidHeaderDefect)')
' emily.d@example.com ' ('emily.d@example.com', 'ok')
```

### MAIL-A02 · Notification service

Design a `Notifier` class that renders templates per event type (`appointment`, `denied_claim`, `lab_ready`), respects patient opt-outs, retries
transient SMTP failures (`SMTPServerDisconnected`) up to 3 times and records an audit log. Send a batch through a flaky fake server.

```python
import smtplib
from email.message import EmailMessage

class FlakySMTP(FakeSMTP):
    attempts = 0

    def send_message(self, msg, from_addr=None, to_addrs=None):
        FlakySMTP.attempts += 1
        if FlakySMTP.attempts % 3 == 1:
            raise smtplib.SMTPServerDisconnected("connection lost")
        return super().send_message(msg)

class Notifier:
    TEMPLATES = {"appointment": ("Appointment on {date}", "Dear {name}, see you on {date}."),
                 "denied_claim": ("Claim {claim_id} denied", "Dear {name}, claim {claim_id} was denied."),
                 "lab_ready": ("Lab results ready", "Dear {name}, your results are in the portal.")}

    def __init__(self, smtp_factory, opt_out):
        self.smtp_factory, self.opt_out, self.audit = smtp_factory, opt_out, []

    def send(self, event, to, **data):
        if to in self.opt_out:
            self.audit.append((event, to, "opted out"))
            return
        subject, body = (t.format(**data) for t in self.TEMPLATES[event])
        msg = EmailMessage()
        msg["From"], msg["To"], msg["Subject"] = "noreply@amerimed.example", to, subject
        msg.set_content(body)
        for attempt in range(1, 4):
            try:
                with self.smtp_factory() as s:
                    s.send_message(msg)
                self.audit.append((event, to, f"sent (attempt {attempt})"))
                return
            except smtplib.SMTPServerDisconnected:
                continue
        self.audit.append((event, to, "failed"))

FakeSMTP.sent.clear()
n = Notifier(FlakySMTP, opt_out={"dwilson@example.com"})
n.send("appointment", "maria.lopez@example.com", name="Maria", date="2024-03-07")
n.send("denied_claim", "aisha.khan@example.com", name="Aisha", claim_id="C-5003")
n.send("lab_ready", "dwilson@example.com", name="David")
for row in n.audit:
    print(row)
```

Output:

```text
('appointment', 'maria.lopez@example.com', 'sent (attempt 2)')
('denied_claim', 'aisha.khan@example.com', 'sent (attempt 1)')
('lab_ready', 'dwilson@example.com', 'opted out')
```

### MAIL-A03 · PHI-safe emails

Healthcare emails must not contain PHI in the subject or body unless encrypted. Write `make_secure_notice(patient, kind)` that produces a generic
message with a portal link and no diagnosis/charges, and a check `contains_phi(msg)` that flags names of drugs, ICD-10 codes or dollar amounts.

```python
import re
from email.message import EmailMessage
from amerimed import ICD10_CODES, PRESCRIPTIONS
drugs = {r["drug"].lower() for r in PRESCRIPTIONS}

def make_secure_notice(patient, kind):
    msg = EmailMessage()
    msg["To"] = patient["email"]
    msg["Subject"] = "You have a new message from AmeriMed"
    msg.set_content(f"Hello {patient['name'].split()[0]},\nYou have a new {kind} in the secure patient portal: "
                    "https://portal.amerimed.example\nPlease do not reply to this email.")
    return msg

def contains_phi(msg):
    text = f"{msg['Subject']} {msg.get_content()}".lower()
    return (any(d in text for d in drugs) or any(c.lower() in text for c in ICD10_CODES)
            or bool(re.search(r"\$\s?\d", text)))

from amerimed import PATIENTS
safe = make_secure_notice(PATIENTS[0], "lab result")
unsafe = EmailMessage()
unsafe["Subject"] = "Your Metformin refill"
unsafe.set_content("Dx E11.9, balance $36")
print(contains_phi(safe), contains_phi(unsafe))
```

Output:

```text
False True
```

### MAIL-A04 · Bounce processing

Parse delivery-failure (bounce) messages: given a few raw DSN-like emails, extract the failed recipient and status code with regex, and mark those
patients' emails as invalid in a copy of PATIENTS.

```python
import copy
import re
from email import message_from_string, policy
from amerimed import PATIENTS
bounces = [
    "From: MAILER-DAEMON@mx.example\nSubject: Undelivered Mail Returned to Sender\n\n"
    "Final-Recipient: rfc822; jcarter@example.com\nStatus: 5.1.1\nDiagnostic-Code: smtp; 550 user unknown",
    "From: MAILER-DAEMON@mx.example\nSubject: Delivery Status Notification (Failure)\n\n"
    "Final-Recipient: rfc822; emily.d@example.com\nStatus: 4.2.2\nDiagnostic-Code: smtp; 452 mailbox full",
]
patients = copy.deepcopy(PATIENTS)
for raw in bounces:
    body = message_from_string(raw, policy=policy.default).get_content()
    rcpt = re.search(r"Final-Recipient: rfc822; (\S+)", body).group(1)
    status = re.search(r"Status: (\d\.\d\.\d)", body).group(1)
    permanent = status.startswith("5")
    for p in patients:
        if p["email"] == rcpt and permanent:
            p["email_invalid"] = True
    print(rcpt, status, "permanent" if permanent else "temporary")
print([p["patient_id"] for p in patients if p.get("email_invalid")])
```

Output:

```text
jcarter@example.com 5.1.1 permanent
emily.d@example.com 4.2.2 temporary
[102]
```

### MAIL-A05 · Queue and throttle

Send 50 emails with a rate limit of at most 10 per "second" (fake clock) and batch them into SMTP sessions of 20 messages per connection. Print how
many connections were opened and the timeline of seconds used.

```python
from email.message import EmailMessage
FakeSMTP.sent.clear()
connections, clock, sent_this_second, timeline = 0, 0, 0, {}
messages = []
for i in range(50):
    m = EmailMessage()
    m["To"], m["Subject"] = f"patient{i}@example.com", "Reminder"
    m.set_content("Reminder")
    messages.append(m)
for start in range(0, len(messages), 20):
    connections += 1
    with FakeSMTP() as s:
        for m in messages[start:start + 20]:
            if sent_this_second == 10:
                clock += 1
                sent_this_second = 0
            s.send_message(m)
            sent_this_second += 1
            timeline[clock] = timeline.get(clock, 0) + 1
print(connections, timeline, len(FakeSMTP.sent))
```

Output:

```text
3 {0: 10, 1: 10, 2: 10, 3: 10, 4: 10} 50
```

### MAIL-A06 · Digest emails

Instead of one email per event, build a daily digest per provider: group the day's Open encounters and Denied claims by provider and send one email
each with a plain-text table.

```python
from email.message import EmailMessage
from amerimed import CLAIMS, ENCOUNTERS, PROVIDERS
FakeSMTP.sent.clear()
denied = {c["encounter_id"] for c in CLAIMS if c["status"] == "Denied"}
items = {}
for e in ENCOUNTERS:
    if e["status"] == "Open" or e["encounter_id"] in denied:
        items.setdefault(e["provider_id"], []).append(
            f"{e['encounter_id']:<6}{e['date']:<12}{'open' if e['status'] == 'Open' else 'claim denied'}")
with FakeSMTP() as s:
    for prov in PROVIDERS:
        if prov["provider_id"] in items:
            msg = EmailMessage()
            msg["To"] = f"provider{prov['provider_id']}@amerimed.example"
            msg["Subject"] = f"Daily digest: {len(items[prov['provider_id']])} items"
            msg.set_content(f"{prov['name']}\n" + "\n".join(items[prov["provider_id"]]))
            s.send_message(msg)
for m in FakeSMTP.sent:
    print(m["Subject"], "|", m.get_content().strip().replace("\n", " / "))
```

Output:

```text
Daily digest: 2 items | Dr. Thomas Reed / 1008  2024-03-07  open / 1010  2024-03-25  open
Daily digest: 2 items | Dr. Laura Kim / 1003  2024-01-15  claim denied / 1009  2024-03-18  claim denied
Daily digest: 1 items | Dr. Samuel Ortiz / 1005  2024-02-11  open
```

### MAIL-A07 · Signing for integrity

Add a simple integrity header to outgoing system emails: an HMAC-SHA256 of the subject+body with a secret key in `X-AmeriMed-Signature`, and a
receiver-side verification that detects tampering.

```python
import hashlib
import hmac
from email.message import EmailMessage
key = b"internal-mail-key"

def sign(msg):
    digest = hmac.new(key, (msg["Subject"] + msg.get_content()).encode(), hashlib.sha256).hexdigest()
    msg["X-AmeriMed-Signature"] = digest

def verify(msg):
    expected = hmac.new(key, (msg["Subject"] + msg.get_content()).encode(), hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, msg["X-AmeriMed-Signature"])

msg = EmailMessage()
msg["Subject"] = "Critical lab value"
msg.set_content("Patient 103: potassium 6.2")
sign(msg)
print(verify(msg))
msg.set_content("Patient 103: potassium 4.2")
print(verify(msg))
```

Output:

```text
True
False
```

### MAIL-A08 · MIME structure inspection

Write `describe(msg)` that prints the MIME tree of a complex message (multipart/mixed containing multipart/alternative with text+html and two
attachments) with indentation, content types and filenames.

```python
from email.message import EmailMessage
msg = EmailMessage()
msg["Subject"] = "Discharge packet"
msg.set_content("Your discharge packet is attached.")
msg.add_alternative("<p>Your <b>discharge packet</b> is attached.</p>", subtype="html")
msg.add_attachment(b"%PDF-1.4", maintype="application", subtype="pdf", filename="discharge.pdf")
msg.add_attachment("Take Lisinopril 10 mg daily", filename="meds.txt")

def describe(part, depth=0):
    name = part.get_filename()
    print("  " * depth + part.get_content_type() + (f" ({name})" if name else ""))
    if part.is_multipart():
        for child in part.iter_parts():
            describe(child, depth + 1)

describe(msg)
```

Output:

```text
multipart/mixed
  multipart/alternative
    text/plain
    text/html
  application/pdf (discharge.pdf)
  text/plain (meds.txt)
```

### MAIL-A09 · Email from logs

Use `logging.handlers.SMTPHandler` with a custom `emit` (subclass) that sends through FakeSMTP, and verify that only CRITICAL logs from the billing job
generate emails, with the log message in the body.

```python
import logging
import logging.handlers
FakeSMTP.sent.clear()

class FakeSMTPHandler(logging.handlers.SMTPHandler):
    def emit(self, record):
        from email.message import EmailMessage
        msg = EmailMessage()
        msg["From"], msg["To"] = self.fromaddr, ", ".join(self.toaddrs)
        msg["Subject"] = self.getSubject(record)
        msg.set_content(self.format(record))
        with FakeSMTP() as s:
            s.send_message(msg)

log = logging.getLogger("amerimed.mailjob")
log.handlers.clear()
log.propagate = False
h = FakeSMTPHandler("localhost", "jobs@amerimed.example", ["oncall@amerimed.example"], "Billing job alert")
h.setLevel(logging.CRITICAL)
log.addHandler(h)
log.error("2 claims denied")
log.critical("payer feed missing for 2024-03-01")
print([(m["Subject"], m.get_content().strip()) for m in FakeSMTP.sent])
log.handlers.clear()
```

Output:

```text
[('Billing job alert', 'payer feed missing for 2024-03-01')]
```

### MAIL-A10 · Async sending

Send many emails concurrently without blocking: wrap a blocking `send` (FakeSMTP with a small sleep) with `asyncio.to_thread` and run 10 sends with a
concurrency limit of 3 (`asyncio.Semaphore`). Show the max concurrency observed.

```python
import asyncio
import threading
import time
from email.message import EmailMessage
FakeSMTP.sent.clear()
active, peak, lock = 0, 0, threading.Lock()

def blocking_send(i):
    nonlocal active, peak
    with lock:
        active += 1
        peak = max(peak, active)
    time.sleep(0.02)
    msg = EmailMessage()
    msg["To"], msg["Subject"] = f"p{i}@example.com", "Reminder"
    msg.set_content("x")
    with FakeSMTP() as s:
        s.send_message(msg)
    with lock:
        active -= 1

async def main():
    sem = asyncio.Semaphore(3)

    async def send(i):
        async with sem:
            await asyncio.to_thread(blocking_send, i)

    await asyncio.gather(*(send(i) for i in range(10)))

asyncio.run(main())
print(len(FakeSMTP.sent), "peak concurrency:", peak)
```

Output:

```text
10 peak concurrency: 3
```

### MAIL-A11 · Unsubscribe headers

Add `List-Unsubscribe` and `List-Unsubscribe-Post` headers to marketing emails (flu shot campaign) with a per-patient signed token, and write the
token verification used by the unsubscribe endpoint.

```python
import base64
import hashlib
import hmac
from email.message import EmailMessage
key = b"unsubscribe-secret"

def token(pid):
    sig = hmac.new(key, str(pid).encode(), hashlib.sha256).digest()[:12]
    return base64.urlsafe_b64encode(f"{pid}:".encode() + sig).decode()

def verify(tok):
    raw = base64.urlsafe_b64decode(tok)
    pid, sig = raw.split(b":", 1)
    ok = hmac.compare_digest(sig, hmac.new(key, pid, hashlib.sha256).digest()[:12])
    return int(pid) if ok else None

msg = EmailMessage()
msg["Subject"] = "Flu shots available"
msg["List-Unsubscribe"] = f"<https://portal.amerimed.example/unsub?t={token(101)}>"
msg["List-Unsubscribe-Post"] = "List-Unsubscribe=One-Click"
msg.set_content("Get your flu shot at any AmeriMed clinic.")
tok = msg["List-Unsubscribe"].split("t=")[1].rstrip(">")
print(verify(tok), verify(token(102)[:-4] + "AAAA"))
```

Output:

```text
101 None
```

### MAIL-A12 · Testing MIME output

Golden-file test an email: build a deterministic message (fixed Date/Message-ID, fixed boundary via `msg.set_boundary`), write it to
`expected.eml` once, then rebuild and compare byte-for-byte.

```python
from email.message import EmailMessage

def build():
    msg = EmailMessage()
    msg["From"], msg["To"] = "noreply@amerimed.example", "maria.lopez@example.com"
    msg["Subject"], msg["Date"] = "Statement", "Fri, 01 Mar 2024 08:00:00 -0000"
    msg["Message-ID"] = "<stmt-101@amerimed.example>"
    msg.set_content("Your statement is attached.")
    msg.add_attachment(b"claim,paid\nC-5001,144\n", maintype="text", subtype="csv", filename="statement.csv")
    msg.set_boundary("====AMERIMED-BOUNDARY====")
    return msg.as_bytes()

open("expected.eml", "wb").write(build())
print(build() == open("expected.eml", "rb").read(), len(build()))
```

Output:

```text
True 601
```

### MAIL-A13 · Parsing a mailbox

Create an `mbox` mailbox with 3 messages (patient questions), then read it with `mailbox.mbox` and route each message to a queue based on keywords
in the subject (billing/appointments/other).

```python
import mailbox
from email.message import EmailMessage
box = mailbox.mbox("questions.mbox")
for subj in ("Question about my bill", "Reschedule appointment", "Thank you"):
    m = EmailMessage()
    m["From"], m["Subject"] = "patient@example.com", subj
    m.set_content("...")
    box.add(m)
box.flush()
box.close()
routes = {"billing": ("bill", "charge", "payment"), "appointments": ("appointment", "reschedule", "cancel")}
for msg in mailbox.mbox("questions.mbox"):
    subj = msg["Subject"].lower()
    queue = next((q for q, words in routes.items() if any(w in subj for w in words)), "other")
    print(msg["Subject"], "->", queue)
```

Output:

```text
Question about my bill -> billing
Reschedule appointment -> appointments
Thank you -> other
```

### MAIL-A14 · Delivery report

After a batch send, produce a delivery report CSV (`recipient, status, attempts, error`) from results gathered during sending (mix of success,
refused and transient errors through a scripted fake server).

```python
import csv
import smtplib
from email.message import EmailMessage
script = {"a@example.com": ["ok"], "b@example.com": ["refused"], "c@example.com": ["disconnect", "ok"],
          "d@example.com": ["disconnect", "disconnect", "disconnect"]}

class ScriptedSMTP(FakeSMTP):
    def send_message(self, msg, from_addr=None, to_addrs=None):
        outcome = script[msg["To"]].pop(0)
        if outcome == "refused":
            raise smtplib.SMTPRecipientsRefused({msg["To"]: (550, b"no such user")})
        if outcome == "disconnect":
            raise smtplib.SMTPServerDisconnected("lost")
        return {}

report = []
for to in list(script):
    msg = EmailMessage()
    msg["To"], msg["Subject"] = to, "Reminder"
    msg.set_content("x")
    status, error = "failed", ""
    for attempt in range(1, 4):
        try:
            with ScriptedSMTP() as s:
                s.send_message(msg)
            status, error = "sent", ""
            break
        except smtplib.SMTPRecipientsRefused:
            status, error = "refused", "550"
            break
        except smtplib.SMTPServerDisconnected as e:
            error = str(e)
    report.append([to, status, attempt, error])
with open("delivery.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["recipient", "status", "attempts", "error"])
    w.writerows(report)
print(open("delivery.csv").read().splitlines())
```

Output:

```text
['recipient,status,attempts,error', 'a@example.com,sent,1,', 'b@example.com,refused,1,550', 'c@example.com,sent,2,', 'd@example.com,failed,3,lost']
```

### MAIL-A15 · Header injection

Show why user input must not go into headers unchecked: a subject like `"Hi\nBcc: everyone@example.com"`. Demonstrate that `EmailMessage` rejects
header values containing newlines, and write a sanitiser that collapses whitespace for display names/subjects.

```python
import re
from email.message import EmailMessage
msg = EmailMessage()
try:
    msg["Subject"] = "Hi\nBcc: everyone@example.com"
except ValueError as e:
    print("rejected:", str(e)[:60])

def sanitise(value, max_len=120):
    return re.sub(r"[\r\n\t]+", " ", value).strip()[:max_len]

msg["Subject"] = sanitise("Hi\nBcc: everyone@example.com")
print(msg["Subject"])
```

Output:

```text
rejected: Header values may not contain linefeed or carriage return ch
Hi Bcc: everyone@example.com
```

## Expert

### MAIL-E01 · Sending with smtplib (one connection, partial failures)

Write `send_batch(messages, host, port, user, password)` that opens **one** SMTP connection (`with smtplib.SMTP(...)`),
logs in, sends every `EmailMessage`, and returns a report: `sent` (message ids), `partially_refused`
(`{message_id: [addresses]}` from the dict that `send_message` returns when **some** recipients fail) and `failed`
(`{message_id: reason}` when **all** recipients are refused, `SMTPRecipientsRefused`). A wrong password must raise
`smtplib.SMTPAuthenticationError` before anything is sent. Test against the local fake server `_fake_smtp_server()` from the helpers section, with a small
`make_msg(message_id, recipients)` function that builds the messages.

Acceptance checks:

```python
import smtplib
host, port, inbox, stop = _fake_smtp_server()
msgs = [make_msg("m1", ["maria.lopez@example.com"]), make_msg("m2", ["jcarter@example.com", "ghost@invalid.example"]),
        make_msg("m3", ["nobody@invalid.example"])]
r = send_batch(msgs, host, port, "clinic", "s3cret")
assert r["sent"] == ["m1", "m2"] and r["partially_refused"] == {"m2": ["ghost@invalid.example"]}
assert list(r["failed"]) == ["m3"] and len(inbox) == 2 and inbox[1]["to"] == ["jcarter@example.com"]
try:
    send_batch(msgs, host, port, "clinic", "wrong"); raise AssertionError
except smtplib.SMTPAuthenticationError:
    pass
stop()
```

```python
import smtplib
from email.message import EmailMessage

def make_msg(mid, to):
    m = EmailMessage()
    m["From"] = "reminders@amerimed.example"
    m["To"] = ", ".join(to)
    m["Subject"] = "Appointment reminder"
    m["Message-ID"] = f"<{mid}@amerimed.example>"
    m.set_content("Please remember your appointment tomorrow at 10:00.")
    return m

def send_batch(messages, host, port, user, password):
    report = {"sent": [], "partially_refused": {}, "failed": {}}
    with smtplib.SMTP(host, port, timeout=10) as smtp:
        smtp.login(user, password)  # raises SMTPAuthenticationError before sending
        for msg in messages:
            mid = msg["Message-ID"].strip("<>").split("@")[0]
            try:
                refused = smtp.send_message(msg)
            except smtplib.SMTPRecipientsRefused as e:
                report["failed"][mid] = {addr: code for addr, (code, _) in e.recipients.items()}
                smtp.rset()
                continue
            report["sent"].append(mid)
            if refused:
                report["partially_refused"][mid] = sorted(refused)
    return report

host, port, inbox, stop = _fake_smtp_server()
try:
    msgs = [make_msg("m1", ["maria.lopez@example.com"]),
            make_msg("m2", ["jcarter@example.com", "ghost@invalid.example"]),
            make_msg("m3", ["nobody@invalid.example"])]
    r = send_batch(msgs, host, port, "clinic", "s3cret")
    print(r)
    assert r["sent"] == ["m1", "m2"] and r["partially_refused"] == {"m2": ["ghost@invalid.example"]}
    assert list(r["failed"]) == ["m3"] and len(inbox) == 2 and inbox[1]["to"] == ["jcarter@example.com"]
    try:
        send_batch(msgs, host, port, "clinic", "wrong")
        raise AssertionError
    except smtplib.SMTPAuthenticationError as e:
        print("SMTPAuthenticationError:", e.smtp_code)
finally:
    stop()
```

Output:

```text
{'sent': ['m1', 'm2'], 'partially_refused': {'m2': ['ghost@invalid.example']}, 'failed': {'m3': {'nobody@invalid.example': 550}}}
SMTPAuthenticationError: 535
```

### MAIL-E02 · HTML emails with attachments (MIME structure)

Build a statement email with the exact MIME tree below using `EmailMessage` (`set_content`, `add_alternative`,
`add_related`, `add_attachment`): a plain-text body, an HTML alternative that shows the AmeriMed logo **inline** via a
`cid:` reference, and a CSV of the patient's claims as an attachment. Walk the message to prove the structure, check
the `Content-ID` matches the HTML reference, and that the CSV decodes back to the same rows.

```text
multipart/mixed
├── multipart/alternative
│   ├── text/plain
│   └── multipart/related
│       ├── text/html
│       └── image/png   (inline, Content-ID)
└── text/csv            (attachment: claims_101.csv)
```

Acceptance checks:

```python
msg = build_statement(101)
assert [p.get_content_type() for p in msg.walk()] == ["multipart/mixed", "multipart/alternative", "text/plain",
    "multipart/related", "text/html", "image/png", "text/csv"]
html = msg.get_body(("html",)).get_content(); logo = next(p for p in msg.walk() if p.get_content_type() == "image/png")
assert f'cid:{logo["Content-ID"][1:-1]}' in html
att = next(msg.iter_attachments())
assert att.get_filename() == "claims_101.csv" and att.get_content().splitlines()[1].startswith("C-5001,")
```

```python
import csv
import io
from email.message import EmailMessage
from email.utils import make_msgid
from amerimed import CLAIMS, ENCOUNTERS, PATIENTS

PNG = (b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x06\x00\x00\x00\x1f\x15\xc4\x89"
       b"\x00\x00\x00\rIDATx\x9cc\xf8\x0f\x00\x00\x01\x01\x00\x05\x18\xd8N\x00\x00\x00\x00IEND\xaeB`\x82")

def build_statement(pid):
    patient = next(p for p in PATIENTS if p["patient_id"] == pid)
    encs = {e["encounter_id"] for e in ENCOUNTERS if e["patient_id"] == pid}
    claims = [c for c in CLAIMS if c["encounter_id"] in encs]
    msg = EmailMessage()
    msg["From"], msg["To"] = "billing@amerimed.example", patient["email"]
    msg["Subject"] = f"Your AmeriMed statement ({len(claims)} claims)"
    msg.set_content(f"Hello {patient['name']},\nYour statement is attached.\n")
    logo_cid = make_msgid(domain="amerimed.example")
    msg.add_alternative(f'<p>Hello {patient["name"]},</p><img src="cid:{logo_cid[1:-1]}" alt="AmeriMed">',
                        subtype="html")
    msg.get_payload()[1].add_related(PNG, maintype="image", subtype="png", cid=logo_cid)
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=list(CLAIMS[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(claims)
    msg.add_attachment(buf.getvalue(), subtype="csv", filename=f"claims_{pid}.csv")
    return msg

msg = build_statement(101)
types = [p.get_content_type() for p in msg.walk()]
print(types)
assert types == ["multipart/mixed", "multipart/alternative", "text/plain", "multipart/related", "text/html",
                 "image/png", "text/csv"]
html = msg.get_body(("html",)).get_content()
logo = next(p for p in msg.walk() if p.get_content_type() == "image/png")
assert f'cid:{logo["Content-ID"][1:-1]}' in html
att = next(msg.iter_attachments())
assert att.get_filename() == "claims_101.csv" and att.get_content().splitlines()[1].startswith("C-5001,")
```

Output:

```text
['multipart/mixed', 'multipart/alternative', 'text/plain', 'multipart/related', 'text/html', 'image/png', 'text/csv']
```

### MAIL-E03 · Reading messages back (parsing .eml files)

Patients reply to statements and the replies are saved as `.eml` files. Write `read_reply(path)` with
`email.parser.BytesParser(policy=email.policy.default)` that returns: the sender's address (from `From`, display name
removed), the decoded subject (it may be RFC 2047 encoded, e.g. accents), the **plain-text** body (prefer
`text/plain`; if only HTML exists, strip the tags), the claim ids mentioned (`C-\d{4}`), and saves every attachment into a
folder with a **sanitised** file name (no path separators). Generate the sample `.eml` files from your code.

Acceptance checks:

```python
from pathlib import Path
make_samples()
r = read_reply("reply1.eml")
assert r["from"] == "maria.lopez@example.com" and r["subject"] == "Re: Relevé C-5001 / C-5004"
assert r["claims"] == ["C-5001", "C-5004"] and r["body"].startswith("Hola, I paid")
assert r["saved"] == ["receipt.pdf"] and Path("attachments/receipt.pdf").read_bytes().startswith(b"%PDF")
r2 = read_reply("reply2.eml")
assert r2["body"] == "Please call me about claim C-5003." and r2["saved"] == ["etc_passwd"]
```

```python
import re
from email import policy
from email.message import EmailMessage
from email.parser import BytesParser
from email.utils import parseaddr
from pathlib import Path

def make_samples():
    m = EmailMessage()
    m["From"] = "María López <maria.lopez@example.com>"
    m["To"] = "billing@amerimed.example"
    m["Subject"] = "Re: Relevé C-5001 / C-5004"
    m.set_content("Hola, I paid C-5001 and C-5004 last week.\nThanks, María\n")
    m.add_attachment(b"%PDF-1.4 fake receipt", maintype="application", subtype="pdf", filename="receipt.pdf")
    Path("reply1.eml").write_bytes(bytes(m))
    m2 = EmailMessage()
    m2["From"] = "jcarter@example.com"
    m2["Subject"] = "question"
    m2.set_content("<html><body><p>Please call me about <b>claim C-5003</b>.</p></body></html>", subtype="html")
    m2.add_attachment(b"root:x:0:0", maintype="text", subtype="plain", filename="../../etc/passwd")
    Path("reply2.eml").write_bytes(bytes(m2))

def safe_name(name):
    name = name.replace("\\", "/").strip("/")
    return re.sub(r"[^\w.-]+", "_", "_".join(p for p in name.split("/") if p not in ("", ".", ".."))) or "file"

def read_reply(path, folder="attachments"):
    with open(path, "rb") as f:
        msg = BytesParser(policy=policy.default).parse(f)
    part = msg.get_body(preferencelist=("plain", "html"))
    body = part.get_content() if part else ""
    if part and part.get_content_type() == "text/html":
        body = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", body)).strip().replace(" .", ".")
    saved = []
    Path(folder).mkdir(exist_ok=True)
    for att in msg.iter_attachments():
        name = safe_name(att.get_filename() or "file")
        Path(folder, name).write_bytes(att.get_payload(decode=True))
        saved.append(name)
    return {"from": parseaddr(msg["From"])[1], "subject": str(msg["Subject"]), "body": body.strip(),
            "claims": sorted(set(re.findall(r"C-\d{4}", f"{msg['Subject']} {body}"))), "saved": saved}

make_samples()
r = read_reply("reply1.eml")
print(r)
assert r["from"] == "maria.lopez@example.com" and r["subject"] == "Re: Relevé C-5001 / C-5004"
assert r["claims"] == ["C-5001", "C-5004"] and r["body"].startswith("Hola, I paid")
assert r["saved"] == ["receipt.pdf"] and Path("attachments/receipt.pdf").read_bytes().startswith(b"%PDF")
r2 = read_reply("reply2.eml")
print(r2)
assert r2["body"] == "Please call me about claim C-5003." and r2["saved"] == ["etc_passwd"]
```

Output:

```text
{'from': 'maria.lopez@example.com', 'subject': 'Re: Relevé C-5001 / C-5004', 'body': 'Hola, I paid C-5001 and C-5004 last week.\nThanks, María', 'claims': ['C-5001', 'C-5004'], 'saved': ['receipt.pdf']}
{'from': 'jcarter@example.com', 'subject': 'question', 'body': 'Please call me about claim C-5003.', 'claims': ['C-5003'], 'saved': ['etc_passwd']}
```

### MAIL-E04 · Building plain-text emails (personalisation and header injection)

Write `reminder(patient, appointment)` that builds a personalised reminder for every PATIENT with an email. It must:
use a `string.Template` body (`$name`, `$when`, `$clinic`) with `safe_substitute`; format the display name properly
with `email.headerregistry.Address` so names with commas or accents are quoted/encoded; and **refuse** any header value
containing a newline (header injection, e.g. a name like `"Eve\r\nBcc: all@x.com"`), raising `ValueError`. Show that
`email.policy.default` already blocks it and that your check gives a clearer message.

Acceptance checks:

```python
from amerimed import PATIENTS
msgs = [reminder(p, "2024-04-02 10:00") for p in PATIENTS if p["email"]]
assert len(msgs) == 7 and msgs[0]["To"] == "Maria Lopez <maria.lopez@example.com>"
assert "Dear Maria Lopez," in msgs[0].get_content()
odd = reminder({"name": "Chen, Robert", "email": "rchen@example.com"}, "2024-04-02 10:00")
assert odd["To"] == '"Chen, Robert" <rchen@example.com>'
try:
    reminder({"name": "Eve\r\nBcc: all@x.com", "email": "eve@example.com"}, "x"); raise AssertionError
except ValueError as e:
    assert "newline" in str(e)
```

```python
from email.headerregistry import Address
from email.message import EmailMessage
from string import Template
from amerimed import PATIENTS

BODY = Template("Dear $name,\n\nThis is a reminder of your appointment on $when at $clinic.\n"
                "Reply to this email if you need to reschedule.\n")

def clean_header(value, field):
    if "\r" in value or "\n" in value:
        raise ValueError(f"{field} contains a newline (possible header injection): {value!r}")
    return value

def reminder(patient, when, clinic="AmeriMed Austin"):
    name = clean_header(patient["name"], "name")
    user, domain = clean_header(patient["email"], "email").split("@")
    msg = EmailMessage()
    msg["From"] = Address("AmeriMed Reminders", "reminders", "amerimed.example")
    msg["To"] = Address(name, user, domain)
    msg["Subject"] = clean_header(f"Appointment reminder: {when}", "subject")
    msg.set_content(BODY.safe_substitute(name=name, when=when, clinic=clinic))
    return msg

try:  # the default policy refuses it too, with a less specific message
    EmailMessage()["Subject"] = "Hi\r\nBcc: all@x.com"
except ValueError as e:
    print("policy.default:", e)

msgs = [reminder(p, "2024-04-02 10:00") for p in PATIENTS if p["email"]]
assert len(msgs) == 7 and msgs[0]["To"] == "Maria Lopez <maria.lopez@example.com>"
assert "Dear Maria Lopez," in msgs[0].get_content()
odd = reminder({"name": "Chen, Robert", "email": "rchen@example.com"}, "2024-04-02 10:00")
print(odd["To"])
assert odd["To"] == '"Chen, Robert" <rchen@example.com>'
try:
    reminder({"name": "Eve\r\nBcc: all@x.com", "email": "eve@example.com"}, "x")
    raise AssertionError
except ValueError as e:
    print("ours:", e)
    assert "newline" in str(e)
```

Output:

```text
policy.default: Header values may not contain linefeed or carriage return characters
"Chen, Robert" <rchen@example.com>
ours: name contains a newline (possible header injection): 'Eve\r\nBcc: all@x.com'
```

### MAIL-E05 · Sending reliably (an outbox with retries and a dead-letter list)

Write an `Outbox` that stores pending emails as files (`outbox/*.eml`, so nothing is lost if the process dies) and a
`deliver(host, port, user, password)` method that sends each one: on success the file is deleted; on a **temporary**
error (4xx, e.g. `451`) the message stays for the next run with an attempt counter in a sidecar JSON; on a
**permanent** error (5xx) or after 3 attempts it moves to `dead/`. Run `deliver` twice against the fake server
(where `busy...` addresses fail once with 451 and `@invalid.example` fails with 550). `simple_msg(to)` builds a
one-line statement notice.

Acceptance checks:

```python
from pathlib import Path
host, port, inbox, stop = _fake_smtp_server()
box = Outbox("outbox")
for to in ("maria.lopez@example.com", "busy.desk@example.com", "ghost@invalid.example"):
    box.add(simple_msg(to))
first = box.deliver(host, port, "clinic", "s3cret")
assert first == {"sent": 1, "retry": 1, "dead": 1}
second = box.deliver(host, port, "clinic", "s3cret")
assert second == {"sent": 1, "retry": 0, "dead": 0}
assert len(inbox) == 2 and len(list(Path("outbox").glob("*.eml"))) == 0 and len(list(Path("dead").glob("*.eml"))) == 1
stop()
```

```python
import json
import smtplib
import uuid
from email import policy
from email.message import EmailMessage
from email.parser import BytesParser
from pathlib import Path

def simple_msg(to):
    m = EmailMessage()
    m["From"], m["To"], m["Subject"] = "billing@amerimed.example", to, "Statement ready"
    m.set_content("Your statement is ready in the patient portal.")
    return m

class Outbox:
    def __init__(self, folder, dead="dead", max_attempts=3):
        self.folder, self.dead, self.max_attempts = Path(folder), Path(dead), max_attempts
        self.folder.mkdir(exist_ok=True)
        self.dead.mkdir(exist_ok=True)

    def add(self, msg):
        path = self.folder / f"{uuid.uuid4().hex}.eml"
        path.write_bytes(bytes(msg))
        return path

    def _attempts(self, path):
        meta = path.with_suffix(".json")
        return json.loads(meta.read_text())["attempts"] if meta.exists() else 0

    def _bury(self, path):
        path.replace(self.dead / path.name)
        path.with_suffix(".json").unlink(missing_ok=True)

    def deliver(self, host, port, user, password):
        counts = {"sent": 0, "retry": 0, "dead": 0}
        with smtplib.SMTP(host, port, timeout=10) as smtp:
            smtp.login(user, password)
            for path in sorted(self.folder.glob("*.eml")):
                msg = BytesParser(policy=policy.default).parsebytes(path.read_bytes())
                try:
                    smtp.send_message(msg)
                except smtplib.SMTPRecipientsRefused as e:
                    smtp.rset()
                    code = min(c for c, _ in e.recipients.values())
                    attempts = self._attempts(path) + 1
                    if 400 <= code < 500 and attempts < self.max_attempts:
                        path.with_suffix(".json").write_text(json.dumps({"attempts": attempts, "last": code}))
                        counts["retry"] += 1
                    else:
                        self._bury(path)
                        counts["dead"] += 1
                    continue
                path.unlink()
                path.with_suffix(".json").unlink(missing_ok=True)
                counts["sent"] += 1
        return counts

host, port, inbox, stop = _fake_smtp_server()
try:
    box = Outbox("outbox")
    for to in ("maria.lopez@example.com", "busy.desk@example.com", "ghost@invalid.example"):
        box.add(simple_msg(to))
    first = box.deliver(host, port, "clinic", "s3cret")
    second = box.deliver(host, port, "clinic", "s3cret")
    print(first, second)
    assert first == {"sent": 1, "retry": 1, "dead": 1}
    assert second == {"sent": 1, "retry": 0, "dead": 0}
    assert len(inbox) == 2 and len(list(Path("outbox").glob("*.eml"))) == 0
    assert len(list(Path("dead").glob("*.eml"))) == 1
finally:
    stop()
```

Output:

```text
{'sent': 1, 'retry': 1, 'dead': 1} {'sent': 1, 'retry': 0, 'dead': 0}
```
