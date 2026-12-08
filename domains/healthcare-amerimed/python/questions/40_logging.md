# 40 · logging Module

[All topics](README.md) · [Practice data](DATA_GUIDE.md) · Study material: [python-libraries/logging](https://github.com/tinitiateprime/python/tree/main/python-libraries/logging)

Subtopics: logging to the console, logging to a file, logging to email (SMTPHandler), levels, formatters, handlers, named loggers, configuration and good practices.

Answers create their own named loggers and remove handlers at the end, so examples don't affect each other. Console examples log to `sys.stdout` so the output appears in the instructor notes.

Put `amerimed.py` in the same folder as your answer file and start with `from amerimed import *` whenever a question uses PATIENTS, ENCOUNTERS, CLAIMS or the other practice data.

## Beginner

### LOG-B01 · Log to console

Create a logger `amerimed.demo` with a `StreamHandler(sys.stdout)` and log one message at each level: debug, info, warning, error, critical.

### LOG-B02 · Levels

Set the logger level to WARNING and show that debug and info messages are filtered out.

### LOG-B03 · Formatter

Add a `Formatter("%(levelname)s | %(name)s | %(message)s")` to the console handler and log two messages.

### LOG-B04 · Log to file

Log three messages to `app.log` with a `FileHandler`, close the handler, then print the file contents.

### LOG-B05 · Lazy formatting

Use `%s` placeholders with arguments (`log.info("patient %s in %s", pid, ward)`) instead of f-strings, and explain in a comment why.

### LOG-B06 · Logging exceptions

Inside `except`, use `log.exception("...")` to log the error with its traceback. Print only the first and last lines of the captured output.

### LOG-B07 · basicConfig

Explain `logging.basicConfig`: it configures the ROOT logger once. Call it with `force=True`, a format and `stream=sys.stdout`, log a message
from the root logger, then reset with another `basicConfig(force=True)` to default.

### LOG-B08 · Named loggers

Create loggers `amerimed.billing` and `amerimed.clinical` and show their names and that `getLogger` with the same name returns the same object.

### LOG-B09 · Format fields

Use a formatter with `%(asctime)s`, `%(funcName)s` and `%(lineno)d`, with `datefmt="%Y-%m-%d"`. Log from inside a function `admit()` and print
only the parts that don't change between runs (levelname, funcName).

### LOG-B10 · Handler levels

Use two handlers: console shows WARNING and above, file gets everything (DEBUG). Log 3 messages and show what each destination received.

### LOG-B11 · Log to email

Configure an `SMTPHandler` that would email ERROR messages to the on-call team (mailhost `localhost`, fromaddr, toaddrs, subject). Don't send:
print the handler's settings instead.

### LOG-B12 · Appending vs overwriting

Show the FileHandler `mode="a"` (append, default) vs `mode="w"` (overwrite) by logging twice with each mode.

### LOG-B13 · Level names

Print the numeric values of the standard levels and convert names to numbers with `logging.getLevelNamesMapping()`.

### LOG-B14 · isEnabledFor

Use `log.isEnabledFor(logging.DEBUG)` to skip building an expensive debug message (e.g. a full JSON dump of PATIENTS) when DEBUG is off.

### LOG-B15 · print vs logging

Rewrite three `print` statements of a small billing script with logging calls at appropriate levels, and log the totals at INFO.

## Intermediate

### LOG-I01 · Logger hierarchy

Show propagation: a handler on `amerimed` receives records from `amerimed.billing` and `amerimed.billing.claims`. Then set `propagate=False` on
the child and show it stops.

### LOG-I02 · Rotating file handler

Use `RotatingFileHandler(maxBytes=300, backupCount=2)` and write 40 log lines; list the files created and their sizes.

### LOG-I03 · Timed rotation

Configure a `TimedRotatingFileHandler(when="midnight", backupCount=7)` and print its rollover settings (interval in seconds, suffix). Don't wait for
a real rollover.

### LOG-I04 · dictConfig

Configure logging with `logging.config.dictConfig`: a formatter, a stdout console handler (INFO) and the `amerimed.dict` logger. Log two messages.

### LOG-I05 · Filters

Write a `logging.Filter` that only lets records from the ICU through (records carry `extra={"ward": ...}`). Log messages for several wards.

### LOG-I06 · Extra context

Add contextual fields with `extra={"patient_id": ..., "user": ...}` and use them in the format string `%(user)s %(patient_id)s`.

### LOG-I07 · LoggerAdapter

Use `logging.LoggerAdapter` to attach a request id to every message in a request without passing `extra` each time.

### LOG-I08 · Logging in a module

Show the standard pattern `log = logging.getLogger(__name__)` in a module (create `billing_mod.py`), configure the handler in the "app", and call
the module function.

### LOG-I09 · Library best practice

In a library package, add a `NullHandler` to the package logger so applications that don't configure logging see no "No handlers" warnings, and
the application can still enable output.

### LOG-I10 · Custom formatter

Write a formatter subclass that masks phone numbers and emails in messages (`512-555-0101` -> `***-***-0101`) before output.

### LOG-I11 · JSON logs

Write a formatter that outputs one JSON object per line (`ts`, `level`, `logger`, `msg`, plus any `extra` fields) for log aggregation tools.

### LOG-I12 · Capturing logs in tests

Use `unittest`'s `assertLogs` to test that `submit_claim` logs a WARNING for denied claims.

### LOG-I13 · Counting log records

Write a handler that counts records per level (useful for a job summary) and print the counts at the end of a billing run.

### LOG-I14 · Warnings integration

Route Python `warnings` into logging with `logging.captureWarnings(True)` and show a DeprecationWarning appearing as a log record on the
`py.warnings` logger.

### LOG-I15 · Performance

Measure the cost of 100,000 `log.debug` calls when DEBUG is disabled vs enabled with a NullHandler. Print whether disabled logging was much
cheaper.

## Advanced

### LOG-A01 · Audit logging

Build an audit logger for PHI access that writes JSON lines to `audit.log` with user, action, patient_id, timestamp (from a fake clock for stable
output) and a sequence number; it must never be filtered by level (use a dedicated logger with its own handler).

### LOG-A02 · QueueHandler

Use `QueueHandler` + `QueueListener` so slow handlers (e.g. file/email) run in a background thread and application threads never block on I/O.
Log from 3 threads and show all records arrived.

### LOG-A03 · Correlation ids with contextvars

Inject a correlation id into every log record automatically using `contextvars.ContextVar` and a logging Filter, so concurrent async requests
keep their own ids. Run two asyncio tasks.

### LOG-A04 · Rate-limited alerts

Write a handler that forwards ERROR records to an "alert" function at most once per 60 seconds per message template (deduplicate floods), using a
fake clock. Simulate 5 identical errors over 70 seconds.

### LOG-A05 · Structured logging pipeline

Implement structured logging: log calls pass a dict as the message (`log.info({"event": "admit", "pid": 101})`); a formatter renders dict messages
as `key=value` pairs (logfmt) and plain strings unchanged.

### LOG-A06 · Testing log output

Write a pytest-style helper that captures records with a custom handler (not caplog) and asserts on levels and structured fields; use it to test a
`discharge(pid)` function that must log INFO "discharged" and WARNING when the patient has an open claim.

### LOG-A07 · Logging config from file

Load logging configuration from a JSON file with `dictConfig`, including a rotating file handler and a console handler with different formatters,
then log and inspect the file.

### LOG-A08 · Sampling debug logs

High-volume debug logs can be sampled: write a Filter that lets through only 1 in N DEBUG records (deterministic counter) but all INFO+ records.
Log 1,000 debug + 3 warnings and count what passed.

### LOG-A09 · Email alerts (fake SMTP)

Test an `SMTPHandler` without a mail server: subclass it to capture the email (subject, to, body) instead of sending, and verify only ERROR+
records produce emails.

### LOG-A10 · Redaction filter

Write a Filter that redacts sensitive values inside `record.args` and `extra` fields (any key named ssn/dob/phone) BEFORE formatting, so even JSON
formatters can't leak them.

### LOG-A11 · Timing context manager

Write a context manager `log_duration(log, operation)` that logs start and end with elapsed milliseconds (use a fake timer for stable output) and
logs an ERROR with the duration if the block raises.

### LOG-A12 · Multi-destination routing

Route logs by logger name: `amerimed.billing.*` to `billing.log`, `amerimed.clinical.*` to `clinical.log`, and everything WARNING+ also to
`errors.log`. Use a common parent and handlers with filters. Show each file's content.

### LOG-A13 · Buffered handlers

Use `MemoryHandler` to buffer DEBUG/INFO records in memory and only flush them to the target (a file) when an ERROR happens — so the error log
includes the context that led up to it, while normal runs write nothing.

### LOG-A14 · Log analysis

Parse a log file produced by the application (`LEVEL logger message` lines) and summarise: count by level, the top 3 most frequent error message
templates (numbers replaced by `#`), and the first and last error.

### LOG-A15 · Exception context

Log exceptions with useful context: catch an error inside a claims loop, log `exc_info=True` with `extra` fields (claim id, payer) and `stack_info`
off, continue processing, and finally print how many failed. Show the traceback's last line for one failure.

## Expert

Expert questions are job-ready challenges: each one combines several ideas, has traps in the data and ends with **acceptance checks**. Paste the checks under your answer and run it: if every `assert` passes, your answer is correct.

### LOG-E01 · Formatters (structured JSON logs with context)

Write a `JsonFormatter(logging.Formatter)` that outputs one JSON object per line with `ts` (UTC ISO with `Z`),
`level`, `logger`, `msg` (after `%` formatting), any **extra** fields passed with `extra={...}`, and `exc` (the
formatted traceback) when `exc_info` is set. Add a `logging.Filter` that injects a `request_id` from a
`contextvars.ContextVar`, so every line in one request carries the same id without passing it around. `run_demo()` sets request id
`req-42`, logs `info("claim %s submitted", "C-5001", extra={"payer": "Medicare"})`, a DEBUG line (filtered out at
INFO) and a warning, then switches to `req-43` and calls `log.exception(...)` inside an `except ZeroDivisionError`.
It returns the parsed JSON lines.

Acceptance checks:

```python
lines = run_demo()
assert lines[0]["msg"] == "claim C-5001 submitted" and lines[0]["payer"] == "Medicare" and lines[0]["request_id"] == "req-42"
assert lines[0]["ts"].endswith("Z") and lines[0]["level"] == "INFO" and lines[0]["logger"] == "amerimed.billing"
assert lines[2]["level"] == "ERROR" and "ZeroDivisionError" in lines[2]["exc"] and lines[2]["request_id"] == "req-43"
```

### LOG-E02 · Handlers (PHI redaction filter on every handler)

Logs must never contain patient phone numbers, emails or MRNs. Write a `RedactPHI(logging.Filter)` that redacts the
**final** message: scrubbing `record.msg` and `record.args` separately misses `"MRN: %(mrn)s"` (the pattern only
appears after formatting), so merge them with `record.getMessage()`, scrub the result, store it in `record.msg` and set
`record.args = None`. Attach it to the **root logger's handlers** (not the logger), so records from child loggers that
propagate are also redacted. Prove that a child logger's message, args and an f-string all come out clean.

Acceptance checks:

```python
out = demo()
assert "512-555-0101" not in out and "maria.lopez@example.com" not in out and "884421" not in out
assert out.count("[PHONE]") == 2 and out.count("[EMAIL]") == 1 and "MRN [REDACTED]" in out
assert "patient 101 called" in out
```

### LOG-E03 · Configuration (dictConfig for a whole application)

Configure AmeriMed's logging with **one** `logging.config.dictConfig` dict: a console handler at INFO with a short
format, a `RotatingFileHandler` (`app.log`, 1 KB, 3 backups) at DEBUG with a detailed format, a separate
`errors.log` that only receives ERROR and above, logger `amerimed` at INFO (propagating), `amerimed.billing` at DEBUG and `urllib3` silenced at WARNING,
`disable_existing_loggers: False` and `propagate` set **explicitly** (dictConfig leaves it unchanged when omitted,
so code that ran earlier could have turned it off). Log enough to force rotation and check the files: `run_workload()` logs 60 DEBUG
lines from `amerimed.billing`, one ERROR from the same logger and one INFO from `urllib3`.

Acceptance checks:

```python
from pathlib import Path
setup_logging()
run_workload()
assert sorted(p.name for p in Path(".").glob("app.log*")) == ["app.log", "app.log.1", "app.log.2", "app.log.3"]
assert Path("errors.log").read_text().count("ERROR") == 1
assert "urllib3" not in "".join(p.read_text() for p in Path(".").glob("app.log*"))
```

### LOG-E04 · Good practices (non-blocking logging with QueueHandler)

Writing logs to a slow destination blocks request threads. Set up a `QueueHandler` on the logger and a
`QueueListener` that forwards to a deliberately **slow** handler (sleeps 5 ms per record). Log 100 records from 4
threads, measure how long the logging calls take in the threads vs. the total time to flush, and prove that no record
is lost or reordered within a thread.

Acceptance checks:

```python
r = queue_logging_demo()
assert r["received"] == 400 and r["in_order_per_thread"]
assert r["thread_seconds"] < r["flush_seconds"] / 5
```

### LOG-E05 · Logging to email (rate-limited alerts)

`SMTPHandler` sends one email per record, which floods inboxes during an outage. Write a `BufferedAlertHandler`
(subclass `logging.handlers.BufferingHandler`) that collects ERROR records and sends **one** summary message when the
buffer is full or on `flush()`/`close()`, with a cool-down: no more than one email per `cooldown` seconds (extra
records stay buffered). Inject the send function and the clock so it can be tested without a mail server.

Acceptance checks:

```python
sent, now = [], [0.0]
h = BufferedAlertHandler(capacity=3, cooldown=60, send=lambda subject, body: sent.append((subject, body)), clock=lambda: now[0])
log = make_logger(h)
for i in range(3): log.error("payer API down (%d)", i)       # buffer full -> 1 email
for i in range(3): log.error("still down (%d)", i)            # full again but inside cool-down -> no email
assert len(sent) == 1 and sent[0][0] == "[AmeriMed] 3 errors" and "payer API down (2)" in sent[0][1]
now[0] = 61; h.flush()
assert len(sent) == 2 and sent[1][0] == "[AmeriMed] 3 errors"
h.close(); assert len(sent) == 2
```
