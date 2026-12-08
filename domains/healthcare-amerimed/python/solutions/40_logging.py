import sys; sys.path.insert(0, __file__.rsplit("solutions", 1)[0])  # noqa: E702
from bank import Topic, B, I, A, E

T = Topic("LOG", "40 · logging Module", "python-libraries/logging",
          "Subtopics: logging to the console, logging to a file, logging to email (SMTPHandler), levels, formatters, "
          "handlers, named loggers, configuration and good practices.\n\n"
          "Answers create their own named loggers and remove handlers at the end, so examples don't affect each other. "
          "Console examples log to `sys.stdout` so the output appears in the instructor notes.")


def _fresh(name):
    """Return a logger with no handlers that doesn't propagate (helper used by the answers)."""
    import logging
    log = logging.getLogger(name)
    log.handlers.clear()
    log.propagate = False
    log.setLevel(logging.DEBUG)
    return log


# ---------------- Beginner ----------------
@T.q(B, "Log to console", """
Create a logger `amerimed.demo` with a `StreamHandler(sys.stdout)` and log one message at each level: debug, info, warning, error, critical.""")
def _():
    import logging
    import sys
    log = _fresh("amerimed.demo")
    log.addHandler(logging.StreamHandler(sys.stdout))
    log.debug("debug: loaded 8 patients")
    log.info("info: patient 101 checked in")
    log.warning("warning: ER wait above 45 minutes")
    log.error("error: claim C-5003 denied")
    log.critical("critical: EHR database unreachable")

@T.q(B, "Levels", """
Set the logger level to WARNING and show that debug and info messages are filtered out.""")
def _():
    import logging
    import sys
    log = _fresh("amerimed.levels")
    log.addHandler(logging.StreamHandler(sys.stdout))
    log.setLevel(logging.WARNING)
    log.info("not shown")
    log.warning("shown: low stock of Warfarin")

@T.q(B, "Formatter", """
Add a `Formatter("%(levelname)s | %(name)s | %(message)s")` to the console handler and log two messages.""")
def _():
    import logging
    import sys
    log = _fresh("amerimed.fmt")
    h = logging.StreamHandler(sys.stdout)
    h.setFormatter(logging.Formatter("%(levelname)s | %(name)s | %(message)s"))
    log.addHandler(h)
    log.info("vitals recorded for 101")
    log.error("lab interface timeout")

@T.q(B, "Log to file", """
Log three messages to `app.log` with a `FileHandler`, close the handler, then print the file contents.""")
def _():
    import logging
    log = _fresh("amerimed.file")
    h = logging.FileHandler("app.log", encoding="utf-8")
    h.setFormatter(logging.Formatter("%(levelname)s %(message)s"))
    log.addHandler(h)
    for pid in (101, 102, 103):
        log.info("patient %s admitted", pid)
    h.close()
    print(open("app.log").read(), end="")

@T.q(B, "Lazy formatting", """
Use `%s` placeholders with arguments (`log.info("patient %s in %s", pid, ward)`) instead of f-strings, and explain in a comment why.""")
def _():
    import logging
    import sys
    log = _fresh("amerimed.lazy")
    log.addHandler(logging.StreamHandler(sys.stdout))
    log.info("patient %s moved to %s", 101, "ICU")
    log.debug("expensive detail %s", "only formatted if DEBUG is enabled")
    # the message is only formatted if the record passes the level/filters; aggregators can also group by template

@T.q(B, "Logging exceptions", """
Inside `except`, use `log.exception("...")` to log the error with its traceback. Print only the first and last lines of the captured output.""")
def _():
    import io
    import logging
    log = _fresh("amerimed.exc")
    buf = io.StringIO()
    log.addHandler(logging.StreamHandler(buf))
    try:
        1250.5 / 0
    except ZeroDivisionError:
        log.exception("failed to compute collection rate for %s", "C-5003")
    lines = buf.getvalue().strip().splitlines()
    print(lines[0])
    print(lines[-1])

@T.q(B, "basicConfig", """
Explain `logging.basicConfig`: it configures the ROOT logger once. Call it with `force=True`, a format and `stream=sys.stdout`, log a message
from the root logger, then reset with another `basicConfig(force=True)` to default.""")
def _():
    import logging
    import sys
    logging.basicConfig(level=logging.INFO, format="[root] %(levelname)s %(message)s", stream=sys.stdout, force=True)
    logging.info("census report started")
    logging.basicConfig(force=True, handlers=[logging.NullHandler()])

@T.q(B, "Named loggers", """
Create loggers `amerimed.billing` and `amerimed.clinical` and show their names and that `getLogger` with the same name returns the same object.""")
def _():
    import logging
    a = logging.getLogger("amerimed.billing")
    b = logging.getLogger("amerimed.billing")
    c = logging.getLogger("amerimed.clinical")
    print(a.name, c.name, a is b, a.parent.name)

@T.q(B, "Format fields", """
Use a formatter with `%(asctime)s`, `%(funcName)s` and `%(lineno)d`, with `datefmt="%Y-%m-%d"`. Log from inside a function `admit()` and print
only the parts that don't change between runs (levelname, funcName).""")
def _():
    import io
    import logging
    log = _fresh("amerimed.fields")
    buf = io.StringIO()
    h = logging.StreamHandler(buf)
    h.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(funcName)s:%(lineno)d %(message)s", datefmt="%Y-%m-%d"))
    log.addHandler(h)

    def admit(pid):
        log.info("admitting %s", pid)

    admit(101)
    parts = buf.getvalue().split()
    print(parts[1], parts[2].split(":")[0], " ".join(parts[3:]))

@T.q(B, "Handler levels", """
Use two handlers: console shows WARNING and above, file gets everything (DEBUG). Log 3 messages and show what each destination received.""")
def _():
    import io
    import logging
    log = _fresh("amerimed.handlers")
    console = io.StringIO()
    ch = logging.StreamHandler(console)
    ch.setLevel(logging.WARNING)
    fh = logging.FileHandler("all.log")
    fh.setLevel(logging.DEBUG)
    log.addHandler(ch)
    log.addHandler(fh)
    log.debug("query took 12 ms")
    log.info("patient 102 discharged")
    log.warning("bed occupancy 95%")
    fh.close()
    print("console:", console.getvalue().splitlines(), "| file:", len(open("all.log").read().splitlines()), "lines")

@T.q(B, "Log to email", """
Configure an `SMTPHandler` that would email ERROR messages to the on-call team (mailhost `localhost`, fromaddr, toaddrs, subject). Don't send:
print the handler's settings instead.""")
def _():
    import logging.handlers
    h = logging.handlers.SMTPHandler(mailhost=("localhost", 25), fromaddr="alerts@amerimed.example",
                                     toaddrs=["oncall@amerimed.example"], subject="AmeriMed ERROR")
    h.setLevel(logging.ERROR)
    print(h.mailhost, h.mailport, h.fromaddr, h.toaddrs, h.subject, logging.getLevelName(h.level))

@T.q(B, "Appending vs overwriting", """
Show the FileHandler `mode="a"` (append, default) vs `mode="w"` (overwrite) by logging twice with each mode.""")
def _():
    import logging
    for mode in ("a", "a", "w"):
        log = _fresh("amerimed.mode")
        h = logging.FileHandler("mode.log", mode=mode)
        log.addHandler(h)
        log.info("run with mode %s", mode)
        h.close()
    print(open("mode.log").read().splitlines())

@T.q(B, "Level names", """
Print the numeric values of the standard levels and convert names to numbers with `logging.getLevelNamesMapping()`.""")
def _():
    import logging
    print({n: logging.getLevelNamesMapping()[n] for n in ("DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL")})

@T.q(B, "isEnabledFor", """
Use `log.isEnabledFor(logging.DEBUG)` to skip building an expensive debug message (e.g. a full JSON dump of PATIENTS) when DEBUG is off.""")
def _():
    import json
    import logging
    import sys
    from amerimed import PATIENTS
    log = _fresh("amerimed.guard")
    log.addHandler(logging.StreamHandler(sys.stdout))
    log.setLevel(logging.INFO)
    if log.isEnabledFor(logging.DEBUG):
        log.debug("patients: %s", json.dumps(PATIENTS))
    log.info("debug dump skipped: %s", not log.isEnabledFor(logging.DEBUG))

@T.q(B, "print vs logging", """
Rewrite three `print` statements of a small billing script with logging calls at appropriate levels, and log the totals at INFO.""")
def _():
    import logging
    import sys
    from amerimed import CLAIMS
    log = _fresh("amerimed.billing_job")
    h = logging.StreamHandler(sys.stdout)
    h.setFormatter(logging.Formatter("%(levelname)-7s %(message)s"))
    log.addHandler(h)
    log.info("billing job started with %d claims", len(CLAIMS))
    for c in CLAIMS:
        if c["status"] == "Denied":
            log.warning("claim %s denied (billed %.2f)", c["claim_id"], c["billed"])
    log.info("total paid %.2f", sum(c["paid"] for c in CLAIMS))

# ---------------- Intermediate ----------------
@T.q(I, "Logger hierarchy", """
Show propagation: a handler on `amerimed` receives records from `amerimed.billing` and `amerimed.billing.claims`. Then set `propagate=False` on
the child and show it stops.""")
def _():
    import io
    import logging
    parent = _fresh("amerimed")
    buf = io.StringIO()
    h = logging.StreamHandler(buf)
    h.setFormatter(logging.Formatter("%(name)s: %(message)s"))
    parent.addHandler(h)
    for name in ("amerimed.billing", "amerimed.billing.claims"):
        child = logging.getLogger(name)
        child.handlers.clear()
        child.propagate = True
        child.setLevel(logging.NOTSET)
        child.info("hello from %s", name)
    claims_log = logging.getLogger("amerimed.billing.claims")
    claims_log.propagate = False
    claims_log.addHandler(logging.NullHandler())  # without any handler, Python's "last resort" would print it to stderr
    claims_log.warning("not propagated")
    claims_log.handlers.clear()
    print(buf.getvalue().splitlines())
    parent.handlers.clear()

@T.q(I, "Rotating file handler", """
Use `RotatingFileHandler(maxBytes=300, backupCount=2)` and write 40 log lines; list the files created and their sizes.""")
def _():
    import logging.handlers
    import os
    log = _fresh("amerimed.rotate")
    h = logging.handlers.RotatingFileHandler("rot.log", maxBytes=300, backupCount=2)
    log.addHandler(h)
    for i in range(40):
        log.info("event %02d patient %d", i, 100 + i % 8)
    h.close()
    print(sorted((f, os.path.getsize(f) <= 300) for f in os.listdir(".") if f.startswith("rot.log")))

@T.q(I, "Timed rotation", """
Configure a `TimedRotatingFileHandler(when="midnight", backupCount=7)` and print its rollover settings (interval in seconds, suffix). Don't wait for
a real rollover.""")
def _():
    import logging.handlers
    h = logging.handlers.TimedRotatingFileHandler("daily.log", when="midnight", backupCount=7)
    print(h.when, h.interval, h.backupCount, h.suffix)
    h.close()

@T.q(I, "dictConfig", """
Configure logging with `logging.config.dictConfig`: a formatter, a stdout console handler (INFO) and the `amerimed.dict` logger. Log two messages.""")
def _():
    import logging
    import logging.config
    logging.config.dictConfig({
        "version": 1, "disable_existing_loggers": False,
        "formatters": {"simple": {"format": "%(levelname)s [%(name)s] %(message)s"}},
        "handlers": {"console": {"class": "logging.StreamHandler", "stream": "ext://sys.stdout", "formatter": "simple",
                                 "level": "INFO"}},
        "loggers": {"amerimed.dict": {"handlers": ["console"], "level": "DEBUG", "propagate": False}},
    })
    log = logging.getLogger("amerimed.dict")
    log.debug("hidden by handler level")
    log.info("configured via dictConfig")
    log.handlers.clear()

@T.q(I, "Filters", """
Write a `logging.Filter` that only lets records from the ICU through (records carry `extra={"ward": ...}`). Log messages for several wards.""")
def _():
    import logging
    import sys
    log = _fresh("amerimed.filter")
    h = logging.StreamHandler(sys.stdout)

    class WardFilter(logging.Filter):
        def filter(self, record):
            return getattr(record, "ward", None) == "ICU"

    h.addFilter(WardFilter())
    log.addHandler(h)
    for ward, pid in (("ICU", 101), ("ER", 102), ("ICU", 106)):
        log.info("vitals alert for %s", pid, extra={"ward": ward})

@T.q(I, "Extra context", """
Add contextual fields with `extra={"patient_id": ..., "user": ...}` and use them in the format string `%(user)s %(patient_id)s`.""")
def _():
    import logging
    import sys
    log = _fresh("amerimed.extra")
    h = logging.StreamHandler(sys.stdout)
    h.setFormatter(logging.Formatter("%(levelname)s user=%(user)s patient=%(patient_id)s %(message)s"))
    log.addHandler(h)
    log.info("chart opened", extra={"user": "nurse01", "patient_id": 101})
    log.info("note signed", extra={"user": "dr_reed", "patient_id": 101})

@T.q(I, "LoggerAdapter", """
Use `logging.LoggerAdapter` to attach a request id to every message in a request without passing `extra` each time.""")
def _():
    import logging
    import sys
    base = _fresh("amerimed.adapter")
    h = logging.StreamHandler(sys.stdout)
    h.setFormatter(logging.Formatter("[req=%(request_id)s] %(message)s"))
    base.addHandler(h)
    log = logging.LoggerAdapter(base, {"request_id": "r-7f3a"})
    log.info("GET /patients/101")
    log.info("200 OK in 35 ms")

@T.q(I, "Logging in a module", """
Show the standard pattern `log = logging.getLogger(__name__)` in a module (create `billing_mod.py`), configure the handler in the "app", and call
the module function.""")
def _():
    import importlib
    import logging
    import os
    import sys
    with open("billing_mod.py", "w") as f:
        f.write("import logging\nlog = logging.getLogger(__name__)\n\ndef run(claims):\n"
                "    log.info('processing %d claims', len(claims))\n    return len(claims)\n")
    sys.path.insert(0, os.getcwd())
    importlib.invalidate_caches()
    import billing_mod
    log = _fresh("billing_mod")
    log.addHandler(logging.StreamHandler(sys.stdout))
    from amerimed import CLAIMS
    print(billing_mod.run(CLAIMS), billing_mod.log.name)

@T.q(I, "Library best practice", """
In a library package, add a `NullHandler` to the package logger so applications that don't configure logging see no "No handlers" warnings, and
the application can still enable output.""")
def _():
    import io
    import logging
    lib = logging.getLogger("amerimed_lib")
    lib.handlers.clear()
    lib.addHandler(logging.NullHandler())
    lib.propagate = False
    lib.warning("silent unless the app adds a handler")
    buf = io.StringIO()
    lib.addHandler(logging.StreamHandler(buf))
    lib.warning("now visible")
    print(buf.getvalue().strip())
    lib.handlers.clear()

@T.q(I, "Custom formatter", """
Write a formatter subclass that masks phone numbers and emails in messages (`512-555-0101` -> `***-***-0101`) before output.""")
def _():
    import logging
    import re
    import sys

    class MaskingFormatter(logging.Formatter):
        def format(self, record):
            text = super().format(record)
            text = re.sub(r"\b\d{3}-\d{3}-(\d{4})\b", r"***-***-\1", text)
            return re.sub(r"[\w.+-]+@([\w-]+\.[\w.]+)", r"***@\1", text)

    log = _fresh("amerimed.mask")
    h = logging.StreamHandler(sys.stdout)
    h.setFormatter(MaskingFormatter("%(levelname)s %(message)s"))
    log.addHandler(h)
    log.info("callback requested at %s / %s", "512-555-0101", "maria.lopez@example.com")

@T.q(I, "JSON logs", """
Write a formatter that outputs one JSON object per line (`ts`, `level`, `logger`, `msg`, plus any `extra` fields) for log aggregation tools.""")
def _():
    import json
    import logging
    import sys

    class JsonFormatter(logging.Formatter):
        standard = set(vars(logging.makeLogRecord({})))

        def format(self, record):
            data = {"level": record.levelname, "logger": record.name, "msg": record.getMessage()}
            data.update({k: v for k, v in vars(record).items() if k not in self.standard and k != "message"})
            return json.dumps(data)

    log = _fresh("amerimed.json")
    h = logging.StreamHandler(sys.stdout)
    h.setFormatter(JsonFormatter())
    log.addHandler(h)
    log.info("claim submitted", extra={"claim_id": "C-5005", "payer": "Medicaid"})

@T.q(I, "Capturing logs in tests", """
Use `unittest`'s `assertLogs` to test that `submit_claim` logs a WARNING for denied claims.""")
def _():
    import logging
    import unittest
    log = _fresh("amerimed.submit")

    def submit_claim(claim):
        if claim["status"] == "Denied":
            log.warning("claim %s denied", claim["claim_id"])

    class T(unittest.TestCase):
        def test_denied_logs_warning(self):
            with self.assertLogs("amerimed.submit", level="WARNING") as cm:
                submit_claim({"claim_id": "C-5003", "status": "Denied"})
            self.assertIn("C-5003", cm.output[0])

    import io
    result = unittest.TextTestRunner(stream=io.StringIO()).run(unittest.defaultTestLoader.loadTestsFromTestCase(T))
    print(result.wasSuccessful())

@T.q(I, "Counting log records", """
Write a handler that counts records per level (useful for a job summary) and print the counts at the end of a billing run.""")
def _():
    import logging
    from collections import Counter
    from amerimed import CLAIMS

    class CountingHandler(logging.Handler):
        def __init__(self):
            super().__init__()
            self.counts = Counter()

        def emit(self, record):
            self.counts[record.levelname] += 1

    log = _fresh("amerimed.count")
    counter = CountingHandler()
    log.addHandler(counter)
    for c in CLAIMS:
        (log.warning if c["status"] != "Paid" else log.info)("claim %s %s", c["claim_id"], c["status"])
    print(dict(counter.counts))

@T.q(I, "Warnings integration", """
Route Python `warnings` into logging with `logging.captureWarnings(True)` and show a DeprecationWarning appearing as a log record on the
`py.warnings` logger.""")
def _():
    import io
    import logging
    import warnings
    logging.captureWarnings(True)
    wl = _fresh("py.warnings")
    buf = io.StringIO()
    wl.addHandler(logging.StreamHandler(buf))
    with warnings.catch_warnings():
        warnings.simplefilter("always")
        warnings.warn("get_pt() is deprecated", DeprecationWarning)
    logging.captureWarnings(False)
    print("DeprecationWarning" in buf.getvalue(), "get_pt" in buf.getvalue())
    wl.handlers.clear()

@T.q(I, "Performance", """
Measure the cost of 100,000 `log.debug` calls when DEBUG is disabled vs enabled with a NullHandler. Print whether disabled logging was much
cheaper.""")
def _():
    import logging
    import timeit
    log = _fresh("amerimed.perf")
    log.addHandler(logging.NullHandler())
    log.setLevel(logging.INFO)
    off = timeit.timeit(lambda: log.debug("patient %s", 101), number=100_000)
    log.setLevel(logging.DEBUG)
    on = timeit.timeit(lambda: log.debug("patient %s", 101), number=100_000)
    print("disabled much cheaper:", off * 2 < on)

# ---------------- Advanced ----------------
@T.q(A, "Audit logging", """
Build an audit logger for PHI access that writes JSON lines to `audit.log` with user, action, patient_id, timestamp (from a fake clock for stable
output) and a sequence number; it must never be filtered by level (use a dedicated logger with its own handler).""")
def _():
    import itertools
    import json
    import logging
    seq = itertools.count(1)
    clock = iter(f"2024-03-01T08:{m:02d}:00Z" for m in range(60))

    class AuditFormatter(logging.Formatter):
        def format(self, record):
            return json.dumps({"seq": next(seq), "ts": next(clock), "user": record.user, "action": record.action,
                               "patient_id": record.patient_id})

    audit = _fresh("amerimed.audit")
    h = logging.FileHandler("audit.log")
    h.setFormatter(AuditFormatter())
    audit.addHandler(h)

    def record_access(user, action, pid):
        audit.critical("phi access", extra={"user": user, "action": action, "patient_id": pid})

    record_access("nurse01", "view", 101)
    record_access("dr_reed", "edit", 101)
    record_access("billing7", "export", 104)
    h.close()
    print(open("audit.log").read(), end="")

@T.q(A, "QueueHandler", """
Use `QueueHandler` + `QueueListener` so slow handlers (e.g. file/email) run in a background thread and application threads never block on I/O.
Log from 3 threads and show all records arrived.""")
def _():
    import logging.handlers
    import queue
    import threading
    q = queue.Queue()
    received = []

    class Collect(logging.Handler):
        def emit(self, record):
            received.append(record.getMessage())

    listener = logging.handlers.QueueListener(q, Collect())
    listener.start()
    log = _fresh("amerimed.queue")
    log.addHandler(logging.handlers.QueueHandler(q))

    def worker(ward):
        for i in range(5):
            log.info("%s event %d", ward, i)

    threads = [threading.Thread(target=worker, args=(w,)) for w in ("ICU", "ER", "Ward")]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    listener.stop()
    print(len(received), sorted({m.split()[0] for m in received}))

@T.q(A, "Correlation ids with contextvars", """
Inject a correlation id into every log record automatically using `contextvars.ContextVar` and a logging Filter, so concurrent async requests
keep their own ids. Run two asyncio tasks.""")
def _():
    import asyncio
    import contextvars
    import io
    import logging
    request_id = contextvars.ContextVar("request_id", default="-")

    class ContextFilter(logging.Filter):
        def filter(self, record):
            record.request_id = request_id.get()
            return True

    log = _fresh("amerimed.ctx")
    buf = io.StringIO()
    h = logging.StreamHandler(buf)
    h.addFilter(ContextFilter())
    h.setFormatter(logging.Formatter("[%(request_id)s] %(message)s"))
    log.addHandler(h)

    async def handle(rid, pid):
        request_id.set(rid)
        log.info("start patient %s", pid)
        await asyncio.sleep(0)
        log.info("end patient %s", pid)

    async def main():
        await asyncio.gather(handle("req-A", 101), handle("req-B", 102))

    asyncio.run(main())
    print(sorted(buf.getvalue().splitlines()))

@T.q(A, "Rate-limited alerts", """
Write a handler that forwards ERROR records to an "alert" function at most once per 60 seconds per message template (deduplicate floods), using a
fake clock. Simulate 5 identical errors over 70 seconds.""")
def _():
    import logging
    alerts, now = [], [0]

    class RateLimitedAlertHandler(logging.Handler):
        def __init__(self, interval):
            super().__init__(level=logging.ERROR)
            self.interval, self.last = interval, {}

        def emit(self, record):
            key = record.msg
            if now[0] - self.last.get(key, -10**9) >= self.interval:
                self.last[key] = now[0]
                alerts.append(f"t={now[0]} {record.getMessage()}")

    log = _fresh("amerimed.alerts")
    log.addHandler(RateLimitedAlertHandler(60))
    for t in (0, 10, 30, 61, 70):
        now[0] = t
        log.error("lab interface down (%s)", "HL7 feed")
    print(alerts)

@T.q(A, "Structured logging pipeline", """
Implement structured logging: log calls pass a dict as the message (`log.info({"event": "admit", "pid": 101})`); a formatter renders dict messages
as `key=value` pairs (logfmt) and plain strings unchanged.""")
def _():
    import logging
    import sys

    class LogfmtFormatter(logging.Formatter):
        def format(self, record):
            if isinstance(record.msg, dict):
                body = " ".join(f"{k}={v!r}" if isinstance(v, str) and " " in v else f"{k}={v}" for k, v in record.msg.items())
            else:
                body = record.getMessage()
            return f"level={record.levelname.lower()} {body}"

    log = _fresh("amerimed.logfmt")
    h = logging.StreamHandler(sys.stdout)
    h.setFormatter(LogfmtFormatter())
    log.addHandler(h)
    log.info({"event": "admit", "pid": 101, "ward": "ICU"})
    log.warning({"event": "wait_time", "minutes": 52, "note": "above limit"})
    log.info("plain message still works")

@T.q(A, "Testing log output", """
Write a pytest-style helper that captures records with a custom handler (not caplog) and asserts on levels and structured fields; use it to test a
`discharge(pid)` function that must log INFO "discharged" and WARNING when the patient has an open claim.""")
def _():
    import logging
    from contextlib import contextmanager
    from amerimed import CLAIMS, ENCOUNTERS
    log = _fresh("amerimed.discharge")

    def discharge(pid):
        log.info("discharged", extra={"pid": pid})
        enc = {e["encounter_id"] for e in ENCOUNTERS if e["patient_id"] == pid}
        if any(c["encounter_id"] in enc and c["status"] == "Pending" for c in CLAIMS):
            log.warning("open claim at discharge", extra={"pid": pid})

    @contextmanager
    def captured(logger):
        records = []
        h = logging.Handler()
        h.emit = records.append
        logger.addHandler(h)
        try:
            yield records
        finally:
            logger.removeHandler(h)

    with captured(log) as recs:
        discharge(104)
    assert [(r.levelname, r.getMessage(), r.pid) for r in recs] == [("INFO", "discharged", 104),
                                                                    ("WARNING", "open claim at discharge", 104)]
    with captured(log) as recs:
        discharge(101)
    assert len(recs) == 1
    print("log tests passed")

@T.q(A, "Logging config from file", """
Load logging configuration from a JSON file with `dictConfig`, including a rotating file handler and a console handler with different formatters,
then log and inspect the file.""")
def _():
    import json
    import logging
    import logging.config
    config = {
        "version": 1, "disable_existing_loggers": False,
        "formatters": {"brief": {"format": "%(levelname)s %(message)s"}, "full": {"format": "%(levelname)s %(name)s %(message)s"}},
        "handlers": {"console": {"class": "logging.StreamHandler", "stream": "ext://sys.stdout", "formatter": "brief",
                                 "level": "WARNING"},
                     "file": {"class": "logging.handlers.RotatingFileHandler", "filename": "amerimed.log", "maxBytes": 10000,
                              "backupCount": 3, "formatter": "full"}},
        "loggers": {"amerimed.cfg": {"handlers": ["console", "file"], "level": "DEBUG", "propagate": False}},
    }
    json.dump(config, open("logging.json", "w"))
    logging.config.dictConfig(json.load(open("logging.json")))
    log = logging.getLogger("amerimed.cfg")
    log.info("job started")
    log.warning("2 claims denied")
    for h in log.handlers:
        h.close()
    print(open("amerimed.log").read().splitlines())
    log.handlers.clear()

@T.q(A, "Sampling debug logs", """
High-volume debug logs can be sampled: write a Filter that lets through only 1 in N DEBUG records (deterministic counter) but all INFO+ records.
Log 1,000 debug + 3 warnings and count what passed.""")
def _():
    import logging

    class SampleDebug(logging.Filter):
        def __init__(self, n):
            super().__init__()
            self.n, self.i = n, 0

        def filter(self, record):
            if record.levelno > logging.DEBUG:
                return True
            self.i += 1
            return self.i % self.n == 0

    passed = []
    log = _fresh("amerimed.sample")
    h = logging.Handler()
    h.emit = passed.append
    h.addFilter(SampleDebug(100))
    log.addHandler(h)
    for i in range(1000):
        log.debug("heartbeat %d", i)
    for _ in range(3):
        log.warning("spike")
    print(sum(r.levelno == logging.DEBUG for r in passed), sum(r.levelno == logging.WARNING for r in passed))

@T.q(A, "Email alerts (fake SMTP)", """
Test an `SMTPHandler` without a mail server: subclass it to capture the email (subject, to, body) instead of sending, and verify only ERROR+
records produce emails.""")
def _():
    import logging
    import logging.handlers
    sent = []

    class FakeSMTPHandler(logging.handlers.SMTPHandler):
        def emit(self, record):
            sent.append({"to": self.toaddrs, "subject": self.getSubject(record), "body": self.format(record)})

    log = _fresh("amerimed.mail")
    h = FakeSMTPHandler("localhost", "alerts@amerimed.example", ["oncall@amerimed.example"], "AmeriMed alert")
    h.setLevel(logging.ERROR)
    h.setFormatter(logging.Formatter("%(levelname)s: %(message)s"))
    log.addHandler(h)
    log.warning("bed occupancy 92%")
    log.error("pharmacy robot offline")
    log.critical("EHR database unreachable")
    print([(m["subject"], m["body"]) for m in sent])

@T.q(A, "Redaction filter", """
Write a Filter that redacts sensitive values inside `record.args` and `extra` fields (any key named ssn/dob/phone) BEFORE formatting, so even JSON
formatters can't leak them.""")
def _():
    import logging
    import sys
    SENSITIVE = {"ssn", "dob", "phone"}

    class RedactFilter(logging.Filter):
        def filter(self, record):
            if isinstance(record.args, dict):
                record.args = {k: ("***" if k in SENSITIVE else v) for k, v in record.args.items()}
            for key in SENSITIVE:
                if hasattr(record, key):
                    setattr(record, key, "***")
            return True

    log = _fresh("amerimed.redact")
    h = logging.StreamHandler(sys.stdout)
    h.addFilter(RedactFilter())
    h.setFormatter(logging.Formatter("%(message)s | phone=%(phone)s"))
    log.addHandler(h)
    log.info("patient %(name)s born %(dob)s", {"name": "Maria Lopez", "dob": "1984-03-12"}, extra={"phone": "512-555-0101"})

@T.q(A, "Timing context manager", """
Write a context manager `log_duration(log, operation)` that logs start and end with elapsed milliseconds (use a fake timer for stable output) and
logs an ERROR with the duration if the block raises.""")
def _():
    import logging
    import sys
    from contextlib import contextmanager
    ticks = iter([0.0, 0.135, 1.0, 1.020])

    @contextmanager
    def log_duration(log, operation, timer=lambda: next(ticks)):
        start = timer()
        log.info("%s started", operation)
        try:
            yield
        except Exception:
            log.error("%s failed after %.0f ms", operation, (timer() - start) * 1000)
            raise
        log.info("%s finished in %.0f ms", operation, (timer() - start) * 1000)

    log = _fresh("amerimed.timing")
    log.addHandler(logging.StreamHandler(sys.stdout))
    with log_duration(log, "census export"):
        pass
    try:
        with log_duration(log, "claims sync"):
            raise ConnectionError("payer API down")
    except ConnectionError:
        pass

@T.q(A, "Multi-destination routing", """
Route logs by logger name: `amerimed.billing.*` to `billing.log`, `amerimed.clinical.*` to `clinical.log`, and everything WARNING+ also to
`errors.log`. Use a common parent and handlers with filters. Show each file's content.""")
def _():
    import logging
    parent = _fresh("amerimed")
    files = {}
    for name, flt, level in (("billing.log", "amerimed.billing", logging.DEBUG), ("clinical.log", "amerimed.clinical", logging.DEBUG),
                             ("errors.log", "", logging.WARNING)):
        h = logging.FileHandler(name, mode="w")
        h.setLevel(level)
        h.addFilter(logging.Filter(flt))
        h.setFormatter(logging.Formatter("%(name)s %(levelname)s %(message)s"))
        parent.addHandler(h)
        files[name] = h
    for name in ("amerimed.billing", "amerimed.clinical"):
        child = logging.getLogger(name)
        child.handlers.clear()
        child.propagate = True
        child.setLevel(logging.NOTSET)
    logging.getLogger("amerimed.billing").info("claim C-5001 paid")
    logging.getLogger("amerimed.billing").error("claim C-5003 denied")
    logging.getLogger("amerimed.clinical").warning("BP 165/100 for 106")
    for h in files.values():
        h.close()
    for name in files:
        print(name, open(name).read().splitlines())
    parent.handlers.clear()

@T.q(A, "Buffered handlers", """
Use `MemoryHandler` to buffer DEBUG/INFO records in memory and only flush them to the target (a file) when an ERROR happens — so the error log
includes the context that led up to it, while normal runs write nothing.""")
def _():
    import logging
    import logging.handlers
    log = _fresh("amerimed.buffer")
    target = logging.FileHandler("incident.log", mode="w")
    target.setFormatter(logging.Formatter("%(levelname)s %(message)s"))
    mem = logging.handlers.MemoryHandler(capacity=100, flushLevel=logging.ERROR, target=target, flushOnClose=False)
    log.addHandler(mem)
    log.info("normal run: census computed")
    mem.buffer.clear()  # end of a successful unit of work: discard the context
    log.debug("loading claims for payer Medicaid")
    log.info("claim C-5005 pending 60 days")
    log.error("payer API returned 503")
    mem.close()
    target.close()
    print(open("incident.log").read().splitlines())

@T.q(A, "Log analysis", """
Parse a log file produced by the application (`LEVEL logger message` lines) and summarise: count by level, the top 3 most frequent error message
templates (numbers replaced by `#`), and the first and last error.""")
def _():
    import re
    from collections import Counter
    lines = ["INFO billing claim C-5001 paid", "ERROR lab timeout after 30 s for order 77", "ERROR lab timeout after 31 s for order 78",
             "WARNING er wait 52 minutes", "ERROR payer 503 for claim C-5005", "ERROR lab timeout after 29 s for order 81",
             "INFO billing claim C-5002 paid"]
    open("app.log", "w").write("\n".join(lines) + "\n")
    levels, templates, errors = Counter(), Counter(), []
    for line in open("app.log"):
        level, logger, msg = line.rstrip("\n").split(" ", 2)
        levels[level] += 1
        if level == "ERROR":
            errors.append(msg)
            templates[re.sub(r"\d+", "#", msg)] += 1
    print(dict(levels))
    print(templates.most_common(3))
    print(errors[0], "|", errors[-1])

@T.q(A, "Exception context", """
Log exceptions with useful context: catch an error inside a claims loop, log `exc_info=True` with `extra` fields (claim id, payer) and `stack_info`
off, continue processing, and finally print how many failed. Show the traceback's last line for one failure.""")
def _():
    import io
    import logging
    from amerimed import CLAIMS
    log = _fresh("amerimed.exc_ctx")
    buf = io.StringIO()
    h = logging.StreamHandler(buf)
    h.setFormatter(logging.Formatter("%(levelname)s claim=%(claim_id)s payer=%(payer)s %(message)s"))
    log.addHandler(h)
    failed = 0
    for c in CLAIMS:
        try:
            rate = c["paid"] / c["paid"] if c["status"] == "Paid" else c["paid"] / 0
        except ZeroDivisionError:
            failed += 1
            log.error("could not compute rate", exc_info=True, extra={"claim_id": c["claim_id"], "payer": c["payer"]})
    lines = buf.getvalue().splitlines()
    print(failed, lines[0], "|", lines[-1])


# ---------------- Expert ----------------
@T.q(E, "Formatters (structured JSON logs with context)", """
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
```""")
def _():
    import contextvars
    import datetime as dt
    import io
    import json
    import logging

    request_id = contextvars.ContextVar("request_id", default="-")
    STANDARD = set(vars(logging.LogRecord("x", 0, "", 0, "", (), None))) | {"message", "asctime"}

    class RequestIdFilter(logging.Filter):
        def filter(self, record):
            record.request_id = request_id.get()
            return True

    class JsonFormatter(logging.Formatter):
        def format(self, record):
            out = {"ts": dt.datetime.fromtimestamp(record.created, dt.timezone.utc).isoformat(timespec="milliseconds")
                   .replace("+00:00", "Z"),
                   "level": record.levelname, "logger": record.name, "msg": record.getMessage()}
            out.update({k: v for k, v in vars(record).items() if k not in STANDARD})  # extra=... and filter fields
            if record.exc_info:
                out["exc"] = self.formatException(record.exc_info)
            return json.dumps(out, default=str)

    def run_demo():
        buf = io.StringIO()
        handler = logging.StreamHandler(buf)
        handler.setFormatter(JsonFormatter())
        handler.addFilter(RequestIdFilter())
        log = logging.getLogger("amerimed.billing")
        log.handlers[:] = [handler]
        log.setLevel(logging.INFO)
        log.propagate = False
        token = request_id.set("req-42")
        log.info("claim %s submitted", "C-5001", extra={"payer": "Medicare"})
        log.debug("not shown")
        log.warning("slow payer response", extra={"ms": 2300})
        request_id.reset(token)
        request_id.set("req-43")
        try:
            1 / 0
        except ZeroDivisionError:
            log.exception("rate calculation failed")
        return [json.loads(line) for line in buf.getvalue().splitlines()]

    lines = run_demo()
    for line in lines:
        print({k: (v[:40] + "...") if isinstance(v, str) and len(v) > 40 else v for k, v in line.items()})
    assert lines[0]["msg"] == "claim C-5001 submitted" and lines[0]["payer"] == "Medicare"
    assert lines[0]["request_id"] == "req-42"
    assert lines[0]["ts"].endswith("Z") and lines[0]["level"] == "INFO" and lines[0]["logger"] == "amerimed.billing"
    assert lines[2]["level"] == "ERROR" and "ZeroDivisionError" in lines[2]["exc"] and lines[2]["request_id"] == "req-43"


@T.q(E, "Handlers (PHI redaction filter on every handler)", """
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
```""")
def _():
    import io
    import logging
    import re

    PATTERNS = [(re.compile(r"\b\d{3}[-.]\d{3}[-.]\d{4}\b"), "[PHONE]"),
                (re.compile(r"\b[\w.+-]+@[\w-]+(?:\.[\w-]+)+\b"), "[EMAIL]"),
                (re.compile(r"\bMRN[:\s]*\d+", re.I), "MRN [REDACTED]")]

    def scrub(value):
        if not isinstance(value, str):
            return value
        for pattern, repl in PATTERNS:
            value = pattern.sub(repl, value)
        return value

    class RedactPHI(logging.Filter):
        def filter(self, record):
            record.msg = scrub(record.getMessage())  # works for %-args, dict args and f-strings alike
            record.args = None
            return True

    def demo():
        buf = io.StringIO()
        root = logging.getLogger()
        handler = logging.StreamHandler(buf)
        handler.addFilter(RedactPHI())  # on the handler: also sees records that propagate from children
        saved, saved_level = root.handlers[:], root.level
        root.handlers[:] = [handler]
        root.setLevel(logging.INFO)
        try:
            child = logging.getLogger("frontdesk.calls")  # a child of root that propagates
            child.info("patient %s called from %s", 101, "512-555-0101")
            child.info("email %(email)s, MRN: %(mrn)s", {"email": "maria.lopez@example.com", "mrn": "884421"})
            phone = "512-555-0101"
            child.info(f"callback number {phone}")
        finally:
            root.handlers[:] = saved
            root.setLevel(saved_level)
        return buf.getvalue()

    out = demo()
    print(out)
    assert "512-555-0101" not in out and "maria.lopez@example.com" not in out and "884421" not in out
    assert out.count("[PHONE]") == 2 and out.count("[EMAIL]") == 1 and "MRN [REDACTED]" in out
    assert "patient 101 called" in out


@T.q(E, "Configuration (dictConfig for a whole application)", """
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
```""")
def _():
    import logging
    import logging.config
    from pathlib import Path

    CONFIG = {
        "version": 1,
        "disable_existing_loggers": False,
        "formatters": {
            "short": {"format": "%(levelname)s %(name)s: %(message)s"},
            "detailed": {"format": "%(asctime)s %(levelname)-8s %(name)s [%(filename)s:%(lineno)d] %(message)s"},
        },
        "handlers": {
            "console": {"class": "logging.StreamHandler", "level": "INFO", "formatter": "short",
                        "stream": "ext://sys.stdout"},
            "file": {"class": "logging.handlers.RotatingFileHandler", "level": "DEBUG", "formatter": "detailed",
                     "filename": "app.log", "maxBytes": 1024, "backupCount": 3, "encoding": "utf-8"},
            "errors": {"class": "logging.FileHandler", "level": "ERROR", "formatter": "detailed",
                       "filename": "errors.log", "encoding": "utf-8"},
        },
        "loggers": {
            "amerimed": {"level": "INFO", "propagate": True},
            "amerimed.billing": {"level": "DEBUG", "propagate": True},
            "urllib3": {"level": "WARNING"},
        },
        "root": {"level": "INFO", "handlers": ["console", "file", "errors"]},
    }

    def setup_logging():
        logging.config.dictConfig(CONFIG)

    def run_workload():
        billing = logging.getLogger("amerimed.billing")
        for i in range(60):
            billing.debug("recalculated claim %d of 60 with the current fee schedule", i)
        billing.error("payer rejected batch 7")
        logging.getLogger("urllib3").info("connection pool is full, discarding connection")

    root = logging.getLogger()
    saved_handlers, saved_level = root.handlers[:], root.level
    try:
        setup_logging()
        run_workload()
    finally:
        for h in root.handlers:
            h.close()
        root.handlers[:] = saved_handlers
        root.setLevel(saved_level)
    names = sorted(p.name for p in Path(".").glob("app.log*"))
    print(names)
    assert names == ["app.log", "app.log.1", "app.log.2", "app.log.3"]
    assert Path("errors.log").read_text().count("ERROR") == 1
    assert "urllib3" not in "".join(p.read_text() for p in Path(".").glob("app.log*"))


@T.q(E, "Good practices (non-blocking logging with QueueHandler)", """
Writing logs to a slow destination blocks request threads. Set up a `QueueHandler` on the logger and a
`QueueListener` that forwards to a deliberately **slow** handler (sleeps 5 ms per record). Log 100 records from 4
threads, measure how long the logging calls take in the threads vs. the total time to flush, and prove that no record
is lost or reordered within a thread.

Acceptance checks:

```python
r = queue_logging_demo()
assert r["received"] == 400 and r["in_order_per_thread"]
assert r["thread_seconds"] < r["flush_seconds"] / 5
```""")
def _():
    import logging
    import logging.handlers
    import queue
    import threading
    import time

    class SlowHandler(logging.Handler):
        def __init__(self):
            super().__init__()
            self.records = []

        def emit(self, record):
            time.sleep(0.005)  # e.g. a remote log service
            self.records.append((record.threadName, record.getMessage()))

    def queue_logging_demo():
        q = queue.SimpleQueue()
        slow = SlowHandler()
        listener = logging.handlers.QueueListener(q, slow)
        log = logging.getLogger("amerimed.async")
        log.handlers[:] = [logging.handlers.QueueHandler(q)]
        log.setLevel(logging.INFO)
        log.propagate = False
        listener.start()
        spent = []

        def worker(n):
            start = time.perf_counter()
            for i in range(100):
                log.info("%d", i)
            spent.append(time.perf_counter() - start)

        t0 = time.perf_counter()
        threads = [threading.Thread(target=worker, args=(n,), name=f"w{n}") for n in range(4)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        listener.stop()  # waits until the queue is drained
        flush = time.perf_counter() - t0
        per_thread = {}
        for name, msg in slow.records:
            per_thread.setdefault(name, []).append(int(msg))
        return {"received": len(slow.records),
                "in_order_per_thread": all(v == list(range(100)) for v in per_thread.values()),
                "thread_seconds": max(spent), "flush_seconds": flush}

    r = queue_logging_demo()
    print({k: round(v, 3) if isinstance(v, float) else v for k, v in r.items()})
    assert r["received"] == 400 and r["in_order_per_thread"]
    assert r["thread_seconds"] < r["flush_seconds"] / 5


@T.q(E, "Logging to email (rate-limited alerts)", """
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
```""")
def _():
    import logging
    import logging.handlers
    import time

    class BufferedAlertHandler(logging.handlers.BufferingHandler):
        def __init__(self, capacity, cooldown, send, clock=time.monotonic):
            super().__init__(capacity)
            self.cooldown, self.send, self.clock = cooldown, send, clock
            self.last_sent = None
            self.setLevel(logging.ERROR)
            self.setFormatter(logging.Formatter("%(levelname)s %(name)s: %(message)s"))

        def flush(self):
            self.acquire()
            try:
                if not self.buffer:
                    return
                now = self.clock()
                if self.last_sent is not None and now - self.last_sent < self.cooldown:
                    return  # keep buffering until the cool-down ends
                body = "\n".join(self.format(r) for r in self.buffer)
                self.send(f"[AmeriMed] {len(self.buffer)} errors", body)
                self.last_sent = now
                self.buffer.clear()
            finally:
                self.release()

    def make_logger(handler):
        log = logging.getLogger("amerimed.alerts")
        log.handlers[:] = [handler]
        log.propagate = False
        return log

    sent, now = [], [0.0]
    h = BufferedAlertHandler(capacity=3, cooldown=60, send=lambda subject, body: sent.append((subject, body)),
                             clock=lambda: now[0])
    log = make_logger(h)
    for i in range(3):
        log.error("payer API down (%d)", i)
    for i in range(3):
        log.error("still down (%d)", i)
    assert len(sent) == 1 and sent[0][0] == "[AmeriMed] 3 errors" and "payer API down (2)" in sent[0][1]
    now[0] = 61
    h.flush()
    assert len(sent) == 2 and sent[1][0] == "[AmeriMed] 3 errors"
    h.close()
    assert len(sent) == 2
    for subject, body in sent:
        print(subject, "|", body.replace("\n", " / "))
