# 42 · Sending Email (smtplib + email)

[All topics](README.md) · [Practice data](DATA_GUIDE.md) · Study material: [python-libraries/email](https://github.com/tinitiateprime/python/tree/main/python-libraries/email)

Subtopics: building plain-text emails, HTML emails, emails with attachments (`email.message.EmailMessage`), sending with `smtplib.SMTP` / `SMTP_SSL` / STARTTLS, and reading messages back.

Answers never contact a real mail server: they build messages and either print them or send them to a fake SMTP class (`FakeSMTP`) that records what would be sent. Answers that need a real server are marked not executed.

Put `amerimed.py` in the same folder as your answer file and start with `from amerimed import *` whenever a question uses PATIENTS, ENCOUNTERS, CLAIMS or the other practice data.

## Beginner

### MAIL-B01 · Plain text email

Build a plain-text `EmailMessage` from `noreply@amerimed.example` to `maria.lopez@example.com` with subject `Appointment reminder` and a short
body. Print the headers and body.

### MAIL-B02 · Sending with smtplib

Send the reminder with `smtplib.SMTP("localhost", 25)` inside a `with` block using `send_message`. (Needs a local mail server — shown, not run.)

### MAIL-B03 · Sending to a fake server

Send the same message through the `FakeSMTP` class (same interface as `smtplib.SMTP`) and print how many messages were "sent" and to whom.

### MAIL-B04 · Multiple recipients

Send one message to two recipients and CC the clinic manager; print the `To` and `Cc` headers.

### MAIL-B05 · Body from data

Build a reminder body for patient 104 from PATIENTS and ENCOUNTERS (name and open encounter date) using an f-string template.

### MAIL-B06 · HTML email

Create an email with a plain-text body and an HTML alternative (`add_alternative(..., subtype="html")`). Print the content types of the parts.

### MAIL-B07 · Attachments

Attach a small CSV file (`statement.csv`, created from CLAIMS for one patient) to an email with `add_attachment`. Print the attachment's filename
and content type.

### MAIL-B08 · Message as text

Print the full raw message (`msg.as_string()`) of a simple email and count its lines.

### MAIL-B09 · Date and Message-ID

Add a `Date` header with `email.utils.formatdate(localtime=False)` and a `Message-ID` with `email.utils.make_msgid(domain="amerimed.example")`.
Print whether both look right (without printing the changing values).

### MAIL-B10 · Display names

Use `email.headerregistry.Address` / `email.utils.formataddr` to build `"AmeriMed Billing" <billing@amerimed.example>`.

### MAIL-B11 · Non-ASCII content

Send a message whose subject and body contain accents (`Recordatorio de cita — José`). Show that `EmailMessage` encodes it correctly (print the
decoded subject).

### MAIL-B12 · Email validation

Before sending, skip patients with no email or an invalid one (no `@`). Print who would be emailed from PATIENTS.

### MAIL-B13 · Subject templates

Create subjects for different claim statuses with a dict of templates (`"Paid": "Payment received for {claim_id}"`, ...) for every claim.

### MAIL-B14 · Reading a message

Parse a raw email string with `email.message_from_string(..., policy=policy.default)` and print the sender, subject and body.

### MAIL-B15 · Login and TLS

Show the steps to send through an authenticated server with STARTTLS: `ehlo`, `starttls(context=ssl.create_default_context())`, `login`,
`send_message`. Use the FakeSMTP to verify TLS was started before login.

## Intermediate

### MAIL-I01 · Mail merge

Send an appointment reminder to every patient who has an Open encounter and an email address (mail merge). Use FakeSMTP and print the recipients and
subjects of the sent messages.

### MAIL-I02 · HTML templates

Render an HTML statement table for a patient's claims with `string.Template`, escaping values with `html.escape`, and add it as the HTML alternative
of an email.

### MAIL-I03 · Inline images

Embed an inline image (a tiny PNG) in an HTML email using a `cid:` reference (`make_msgid` + `add_related`). Print the structure of the parts.

### MAIL-I04 · Multiple attachments

Attach a PDF-like binary file, a CSV and a JSON file, guessing the MIME types with `mimetypes.guess_type`. Print the attachments.

### MAIL-I05 · Extracting attachments

Parse a received email (build one with an attachment first, convert to bytes, parse back with `BytesParser`) and save each attachment to an
`inbox/` folder.

### MAIL-I06 · Error handling

Handle SMTP errors when sending a batch: a fake server that raises `smtplib.SMTPRecipientsRefused` for one address. Continue sending the others and
report failures.

### MAIL-I07 · Configuration

Read SMTP settings (host, port, user, use_tls) from environment variables with defaults, and the password from an env var, then print the
connection plan without the password.

### MAIL-I08 · SMTP_SSL

Show how to send via implicit TLS on port 465 with `smtplib.SMTP_SSL(host, 465, context=ssl.create_default_context())`. (Needs a real server —
shown, not run.)

### MAIL-I09 · Bulk send with BCC

Send one announcement to many patients without exposing addresses to each other: put them in `Bcc` (or pass `to_addrs` explicitly) and show the
`Bcc` header is removed by `send_message` but recipients are still used.

### MAIL-I10 · Plain-text fallback

Generate a plain-text version of an HTML body automatically by stripping tags with `html.parser.HTMLParser`, and use both in a multipart email.

### MAIL-I11 · Size limits

Before attaching files, enforce a 10 MB total limit; skip files that would exceed it and mention them in the body. Simulate with three files of
4 MB, 5 MB and 3 MB.

### MAIL-I12 · Testing email code

Write `send_denial_notice(claim, smtp_factory)` that sends a notice for denied claims. Test it by passing `FakeSMTP` as the factory and asserting on
the captured message (recipient, subject contains the claim id).

### MAIL-I13 · Local debugging server

Explain how to test against a real SMTP protocol locally without sending mail: run a debugging server such as `python -m aiosmtpd -n -l
localhost:1025` (prints messages) and point smtplib at port 1025. Write the send code for that server.

### MAIL-I14 · Reply and forward

Create a reply to a received message: set `In-Reply-To` and `References` to the original `Message-ID`, prefix the subject with `Re:` once, and quote the
original body with `> `.

### MAIL-I15 · Calendar invites

Attach an iCalendar (`.ics`) appointment invite (`text/calendar; method=REQUEST`) for patient 101's visit at 09:00 on 2024-03-07 with a 30-minute
duration, so email clients show an "Add to calendar" button. Print the attachment's content type and DTSTART line.

## Advanced

### MAIL-A01 · Email address validation

Validate patient email addresses more strictly before sending: parse with `email.headerregistry.Address`, require a dot in the domain, reject
consecutive dots and spaces, and lower-case the domain. Return cleaned addresses or reasons for a list of tricky inputs.

### MAIL-A02 · Notification service

Design a `Notifier` class that renders templates per event type (`appointment`, `denied_claim`, `lab_ready`), respects patient opt-outs, retries
transient SMTP failures (`SMTPServerDisconnected`) up to 3 times and records an audit log. Send a batch through a flaky fake server.

### MAIL-A03 · PHI-safe emails

Healthcare emails must not contain PHI in the subject or body unless encrypted. Write `make_secure_notice(patient, kind)` that produces a generic
message with a portal link and no diagnosis/charges, and a check `contains_phi(msg)` that flags names of drugs, ICD-10 codes or dollar amounts.

### MAIL-A04 · Bounce processing

Parse delivery-failure (bounce) messages: given a few raw DSN-like emails, extract the failed recipient and status code with regex, and mark those
patients' emails as invalid in a copy of PATIENTS.

### MAIL-A05 · Queue and throttle

Send 50 emails with a rate limit of at most 10 per "second" (fake clock) and batch them into SMTP sessions of 20 messages per connection. Print how
many connections were opened and the timeline of seconds used.

### MAIL-A06 · Digest emails

Instead of one email per event, build a daily digest per provider: group the day's Open encounters and Denied claims by provider and send one email
each with a plain-text table.

### MAIL-A07 · Signing for integrity

Add a simple integrity header to outgoing system emails: an HMAC-SHA256 of the subject+body with a secret key in `X-AmeriMed-Signature`, and a
receiver-side verification that detects tampering.

### MAIL-A08 · MIME structure inspection

Write `describe(msg)` that prints the MIME tree of a complex message (multipart/mixed containing multipart/alternative with text+html and two
attachments) with indentation, content types and filenames.

### MAIL-A09 · Email from logs

Use `logging.handlers.SMTPHandler` with a custom `emit` (subclass) that sends through FakeSMTP, and verify that only CRITICAL logs from the billing job
generate emails, with the log message in the body.

### MAIL-A10 · Async sending

Send many emails concurrently without blocking: wrap a blocking `send` (FakeSMTP with a small sleep) with `asyncio.to_thread` and run 10 sends with a
concurrency limit of 3 (`asyncio.Semaphore`). Show the max concurrency observed.

### MAIL-A11 · Unsubscribe headers

Add `List-Unsubscribe` and `List-Unsubscribe-Post` headers to marketing emails (flu shot campaign) with a per-patient signed token, and write the
token verification used by the unsubscribe endpoint.

### MAIL-A12 · Testing MIME output

Golden-file test an email: build a deterministic message (fixed Date/Message-ID, fixed boundary via `msg.set_boundary`), write it to
`expected.eml` once, then rebuild and compare byte-for-byte.

### MAIL-A13 · Parsing a mailbox

Create an `mbox` mailbox with 3 messages (patient questions), then read it with `mailbox.mbox` and route each message to a queue based on keywords
in the subject (billing/appointments/other).

### MAIL-A14 · Delivery report

After a batch send, produce a delivery report CSV (`recipient, status, attempts, error`) from results gathered during sending (mix of success,
refused and transient errors through a scripted fake server).

### MAIL-A15 · Header injection

Show why user input must not go into headers unchecked: a subject like `"Hi\nBcc: everyone@example.com"`. Demonstrate that `EmailMessage` rejects
header values containing newlines, and write a sanitiser that collapses whitespace for display names/subjects.

## Expert

Expert questions are job-ready challenges: each one combines several ideas, has traps in the data and ends with **acceptance checks**. Paste the checks under your answer and run it: if every `assert` passes, your answer is correct.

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
