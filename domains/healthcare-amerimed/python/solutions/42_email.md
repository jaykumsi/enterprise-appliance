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
['maria.lopez@example.com', 'jcarter@example.com', 'aisha.khan@example.com', 'rchen@example.com', 'emily.d@example.com', 'dwilson@example.com', 'sofia.rossi@example.com', 'mbrown@example.com']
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
[('rchen@example.com', 'Follow-up for your visit on 2024-02-11'), ('sofia.rossi@example.com', 'Follow-up for your visit on 2024-03-07'), ('aisha.khan@example.com', 'Follow-up for your visit on 2024-03-25')]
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
8 True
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
