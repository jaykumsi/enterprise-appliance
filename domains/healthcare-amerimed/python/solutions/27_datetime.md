# 27 · datetime Module — instructor solutions

[Instructor index](README.md) · [Student questions](../questions/27_datetime.md) · Source: [27_datetime.py](27_datetime.py)

Reference answers only: any answer that produces the same result is acceptable. Output shown is from an actual run against `amerimed.py`.

## Beginner

### DT-B01 · Date objects

Create `date(2024, 1, 5)` and print its year, month, day and weekday name (`strftime("%A")`).

```python
from datetime import date
d = date(2024, 1, 5)
print(d.year, d.month, d.day, d.strftime("%A"))
```

Output:

```text
2024 1 5 Friday
```

### DT-B02 · Date objects

Convert the ISO string `ENCOUNTERS[0]["date"]` to a `date` with `date.fromisoformat` and print its type.

```python
from datetime import date
from amerimed import ENCOUNTERS
d = date.fromisoformat(ENCOUNTERS[0]["date"])
print(d, type(d).__name__)
```

Output:

```text
2024-01-05 date
```

### DT-B03 · Date objects

Create a `datetime` for a check-in at 2024-03-01 08:45 and print the date part and the time part separately.

```python
from datetime import datetime
dt = datetime(2024, 3, 1, 8, 45)
print(dt.date(), dt.time())
```

Output:

```text
2024-03-01 08:45:00
```

### DT-B04 · Date comparison

Compare two encounter dates: is 2024-02-02 after 2024-01-05? Are they equal?

```python
from datetime import date
a, b = date(2024, 1, 5), date(2024, 2, 2)
print(b > a, a == b)
```

Output:

```text
True False
```

### DT-B05 · Date difference

How many days passed between encounter 1001 (2024-01-05) and 1004 (2024-02-02)?

```python
from datetime import date
print((date(2024, 2, 2) - date(2024, 1, 5)).days)
```

Output:

```text
28
```

### DT-B06 · timedelta

A prescription of 30 days starts on 2024-01-05. Print the end date using `timedelta(days=30)`.

```python
from datetime import date, timedelta
print(date(2024, 1, 5) + timedelta(days=30))
```

Output:

```text
2024-02-04
```

### DT-B07 · timedelta

A follow-up is due 2 weeks after 2024-03-07. Print the follow-up date and its weekday.

```python
from datetime import date, timedelta
d = date(2024, 3, 7) + timedelta(weeks=2)
print(d, d.strftime("%a"))
```

Output:

```text
2024-03-21 Thu
```

### DT-B08 · strftime

Format `date(1984, 3, 12)` as `03/12/1984`, `12-Mar-1984` and `March 12, 1984`.

```python
from datetime import date
d = date(1984, 3, 12)
print(d.strftime("%m/%d/%Y"), d.strftime("%d-%b-%Y"), d.strftime("%B %d, %Y"))
```

Output:

```text
03/12/1984 12-Mar-1984 March 12, 1984
```

### DT-B09 · strptime

Parse `"03/12/1984"` with `datetime.strptime(..., "%m/%d/%Y")` and print the ISO date.

```python
from datetime import datetime
print(datetime.strptime("03/12/1984", "%m/%d/%Y").date().isoformat())
```

Output:

```text
1984-03-12
```

### DT-B10 · strptime

Parse the timestamp `"2024-03-01 08:45:30"` and print hour, minute and second.

```python
from datetime import datetime
dt = datetime.strptime("2024-03-01 08:45:30", "%Y-%m-%d %H:%M:%S")
print(dt.hour, dt.minute, dt.second)
```

Output:

```text
8 45 30
```

### DT-B11 · Date objects

Print today's date type and use `date.today().year` to check it is at least 2024 (don't print the actual date so output is stable).

```python
from datetime import date
print(type(date.today()).__name__, date.today().year >= 2024)
```

Output:

```text
date True
```

### DT-B12 · Date comparison

Find the earliest and latest encounter dates using `min`/`max` on `date` objects.

```python
from datetime import date
from amerimed import ENCOUNTERS
dates = [date.fromisoformat(e["date"]) for e in ENCOUNTERS]
print(min(dates), max(dates))
```

Output:

```text
2024-01-05 2024-03-25
```

### DT-B13 · Date difference

Compute the age in days of Maria Lopez (dob 1984-03-12) on 2024-01-05.

```python
from datetime import date
print((date(2024, 1, 5) - date(1984, 3, 12)).days)
```

Output:

```text
14543
```

### DT-B14 · timedelta

A nurse shift starts at 07:00 and lasts 12 hours 30 minutes. Print the end time using `datetime` + `timedelta`.

```python
from datetime import datetime, timedelta
start = datetime(2024, 3, 1, 7, 0)
print((start + timedelta(hours=12, minutes=30)).strftime("%H:%M"))
```

Output:

```text
19:30
```

### DT-B15 · Date objects

Use `date.replace` to get the first day of the month for 2024-02-20, and check whether 2024 is a leap year with `calendar.isleap`.

```python
import calendar
from datetime import date
print(date(2024, 2, 20).replace(day=1), calendar.isleap(2024))
```

Output:

```text
2024-02-01 True
```

## Intermediate

### DT-I01 · Age calculation

Write `age_on(dob, on)` that returns completed years (accounting for whether the birthday has passed). Print each patient's age on
2024-03-12.

```python
from datetime import date
from amerimed import PATIENTS

def age_on(dob, on):
    return on.year - dob.year - ((on.month, on.day) < (dob.month, dob.day))

on = date(2024, 3, 12)
print([(p["name"], age_on(date.fromisoformat(p["dob"]), on)) for p in PATIENTS])
```

Output:

```text
[('Maria Lopez', 40), ('James Carter', 64), ('Aisha Khan', 31), ('Robert Chen', 49), ('Emily Davis', 22), ('David Wilson', 75), ('Sofia Rossi', 35), ('Michael Brown', 57)]
```

### DT-I02 · Date difference

For each patient with 2+ encounters, print the gap in days between consecutive visits.

```python
from datetime import date
from amerimed import ENCOUNTERS
by_pid = {}
for e in ENCOUNTERS:
    by_pid.setdefault(e["patient_id"], []).append(date.fromisoformat(e["date"]))
for pid, dates in by_pid.items():
    if len(dates) > 1:
        dates.sort()
        print(pid, [(b - a).days for a, b in zip(dates, dates[1:])])
```

Output:

```text
101 [28]
102 [69]
103 [70]
```

### DT-I03 · Date comparison

Filter encounters that happened in February 2024 using date comparison (`start <= d < end`).

```python
from datetime import date
from amerimed import ENCOUNTERS
start, end = date(2024, 2, 1), date(2024, 3, 1)
print([e["encounter_id"] for e in ENCOUNTERS if start <= date.fromisoformat(e["date"]) < end])
```

Output:

```text
[1004, 1005, 1006]
```

### DT-I04 · timedelta

Compute the refill date for every prescription assuming it started on the patient's first encounter date (`date + days`). Print
`rx_id drug refill_date`.

```python
from datetime import date, timedelta
from amerimed import ENCOUNTERS, PRESCRIPTIONS
first = {}
for e in ENCOUNTERS:
    d = date.fromisoformat(e["date"])
    first[e["patient_id"]] = min(first.get(e["patient_id"], d), d)
for r in PRESCRIPTIONS:
    print(r["rx_id"], r["drug"], first[r["patient_id"]] + timedelta(days=r["days"]))
```

Output:

```text
9001 Metformin 2024-04-04
9002 Atorvastatin 2024-02-08
9003 Lisinopril 2024-02-08
9004 Ibuprofen 2024-02-21
9005 Warfarin 2024-04-30
9006 Amoxicillin 2024-03-14
9007 Lisinopril 2024-04-04
```

### DT-I05 · strftime

Print a clinic schedule header for the week of 2024-03-04 with each day formatted as `Mon 03/04`.

```python
from datetime import date, timedelta
start = date(2024, 3, 4)
print(" | ".join((start + timedelta(days=i)).strftime("%a %m/%d") for i in range(5)))
```

Output:

```text
Mon 03/04 | Tue 03/05 | Wed 03/06 | Thu 03/07 | Fri 03/08
```

### DT-I06 · strptime

Parse dates in several formats from different systems (`"2024-03-01"`, `"03/01/2024"`, `"01-Mar-2024"`, `"20240301"`) by trying a
list of formats. Raise ValueError for unknown formats.

```python
from datetime import datetime
formats = ["%Y-%m-%d", "%m/%d/%Y", "%d-%b-%Y", "%Y%m%d"]

def parse_any(text):
    for fmt in formats:
        try:
            return datetime.strptime(text, fmt).date()
        except ValueError:
            pass
    raise ValueError(f"unknown date format: {text!r}")

for t in ["2024-03-01", "03/01/2024", "01-Mar-2024", "20240301", "March 1st"]:
    try:
        print(t, "->", parse_any(t))
    except ValueError as e:
        print(e)
```

Output:

```text
2024-03-01 -> 2024-03-01
03/01/2024 -> 2024-03-01
01-Mar-2024 -> 2024-03-01
20240301 -> 2024-03-01
unknown date format: 'March 1st'
```

### DT-I07 · timedelta

Compute the length of stay in hours and in days+hours for an admission from 2024-02-11 14:30 to 2024-02-15 09:15. Use
`total_seconds()`.

```python
from datetime import datetime
stay = datetime(2024, 2, 15, 9, 15) - datetime(2024, 2, 11, 14, 30)
print(stay, round(stay.total_seconds() / 3600, 2), stay.days, stay.seconds // 3600)
```

Output:

```text
3 days, 18:45:00 90.75 3 18
```

### DT-I08 · Date objects

Group encounters by ISO week number (`isocalendar().week`) and print the count per week.

```python
from collections import Counter
from datetime import date
from amerimed import ENCOUNTERS
print(sorted(Counter(date.fromisoformat(e["date"]).isocalendar().week for e in ENCOUNTERS).items()))
```

Output:

```text
[(1, 1), (2, 1), (3, 1), (5, 1), (6, 1), (8, 1), (9, 1), (10, 1), (12, 1), (13, 1)]
```

### DT-I09 · Business days

Write `add_business_days(d, n)` that skips Saturdays and Sundays. Find the date 10 business days after 2024-03-07 (claim filing
deadline).

```python
from datetime import date, timedelta

def add_business_days(d, n):
    while n > 0:
        d += timedelta(days=1)
        if d.weekday() < 5:
            n -= 1
    return d

print(add_business_days(date(2024, 3, 7), 10))
```

Output:

```text
2024-03-21
```

### DT-I10 · Month arithmetic

`timedelta` has no months. Write `add_months(d, n)` that keeps the day when possible and clamps to the month's last day (Jan 31 + 1
month = Feb 29 in 2024). Test several dates.

```python
import calendar
from datetime import date

def add_months(d, n):
    m = d.month - 1 + n
    y, m = d.year + m // 12, m % 12 + 1
    return date(y, m, min(d.day, calendar.monthrange(y, m)[1]))

print([add_months(date(2024, 1, 31), 1), add_months(date(2024, 3, 15), 12), add_months(date(2024, 11, 30), 3)])
```

Output:

```text
[datetime.date(2024, 2, 29), datetime.date(2025, 3, 15), datetime.date(2025, 2, 28)]
```

### DT-I11 · Date comparison

Find Open encounters older than 14 days as of 2024-03-25 (overdue for closing).

```python
from datetime import date
from amerimed import ENCOUNTERS
today = date(2024, 3, 25)
print([(e["encounter_id"], (today - date.fromisoformat(e["date"])).days) for e in ENCOUNTERS
       if e["status"] == "Open" and (today - date.fromisoformat(e["date"])).days > 14])
```

Output:

```text
[(1005, 43), (1008, 18)]
```

### DT-I12 · datetime.combine

Combine an appointment date and time strings into datetimes with `datetime.combine`, sort them and print `YYYY-MM-DD HH:MM`.

```python
from datetime import date, datetime, time
appts = [("2024-03-05", "14:00"), ("2024-03-04", "09:30"), ("2024-03-04", "08:00")]
dts = sorted(datetime.combine(date.fromisoformat(d), time.fromisoformat(t)) for d, t in appts)
print([dt.strftime("%Y-%m-%d %H:%M") for dt in dts])
```

Output:

```text
['2024-03-04 08:00', '2024-03-04 09:30', '2024-03-05 14:00']
```

### DT-I13 · timedelta arithmetic

Average the time between consecutive encounters across all of ENCOUNTERS (sum of timedeltas / count) and print it in days.

```python
from datetime import date, timedelta
from amerimed import ENCOUNTERS
dates = sorted(date.fromisoformat(e["date"]) for e in ENCOUNTERS)
gaps = [b - a for a, b in zip(dates, dates[1:])]
avg = sum(gaps, timedelta()) / len(gaps)
print(avg, round(avg.total_seconds() / 86400, 2))
```

Output:

```text
8 days, 21:20:00 8.89
```

### DT-I14 · calendar

Use the `calendar` module to print the March 2024 month calendar and count how many Mondays it has.

```python
import calendar
print(calendar.month(2024, 3))
print(sum(1 for week in calendar.monthcalendar(2024, 3) if week[0] != 0))
```

Output:

```text
     March 2024
Mo Tu We Th Fr Sa Su
             1  2  3
 4  5  6  7  8  9 10
11 12 13 14 15 16 17
18 19 20 21 22 23 24
25 26 27 28 29 30 31

4
```

### DT-I15 · ISO formats

Convert datetimes to ISO 8601 strings with `isoformat(timespec="minutes")` and back with `datetime.fromisoformat`, including a
UTC offset.

```python
from datetime import datetime, timedelta, timezone
dt = datetime(2024, 3, 1, 8, 45, 30, tzinfo=timezone(timedelta(hours=-6)))
s = dt.isoformat(timespec="minutes")
print(s, datetime.fromisoformat(s) == dt.replace(second=0))
```

Output:

```text
2024-03-01T08:45-06:00 True
```

## Advanced

### DT-A01 · Scheduling

Generate all 30-minute appointment slots for a provider for the week of 2024-03-04 (Mon-Fri, 09:00-12:00 and 13:00-16:00), remove
booked slots, and print the first 5 free slots and the count.

```python
from datetime import datetime, timedelta

def slots(day):
    for start_h, end_h in ((9, 12), (13, 16)):
        t = day.replace(hour=start_h, minute=0)
        while t.hour < end_h:
            yield t
            t += timedelta(minutes=30)

monday = datetime(2024, 3, 4)
booked = {datetime(2024, 3, 4, 9, 0), datetime(2024, 3, 4, 9, 30), datetime(2024, 3, 5, 13, 0)}
free = [s for d in range(5) for s in slots(monday + timedelta(days=d)) if s not in booked]
print([s.strftime("%a %H:%M") for s in free[:5]], len(free))
```

Output:

```text
['Mon 10:00', 'Mon 10:30', 'Mon 11:00', 'Mon 11:30', 'Mon 13:00'] 57
```

### DT-A02 · Overlap detection

Detect overlapping appointments for a provider: given `(start, minutes)` pairs, sort by start and report every overlapping pair with
the overlap in minutes.

```python
from datetime import datetime, timedelta
appts = [(datetime(2024, 3, 4, 9, 0), 30), (datetime(2024, 3, 4, 9, 20), 20), (datetime(2024, 3, 4, 10, 0), 60),
         (datetime(2024, 3, 4, 10, 45), 15), (datetime(2024, 3, 4, 12, 0), 30)]
spans = sorted((s, s + timedelta(minutes=m)) for s, m in appts)
for i, (s1, e1) in enumerate(spans):
    for s2, e2 in spans[i + 1:]:
        if s2 >= e1:
            break
        overlap = (min(e1, e2) - s2).seconds // 60
        print(f"{s1:%H:%M}-{e1:%H:%M} overlaps {s2:%H:%M}-{e2:%H:%M} by {overlap} min")
```

Output:

```text
09:00-09:30 overlaps 09:20-09:40 by 10 min
10:00-11:00 overlaps 10:45-11:00 by 15 min
```

### DT-A03 · Readmissions

Find 30-day readmissions: for each patient, an encounter (any type) within 30 days AFTER a previous Inpatient or Emergency
encounter counts as a readmission. Print the pairs and the days between.

```python
from datetime import date
from amerimed import ENCOUNTERS
by_pid = {}
for e in sorted(ENCOUNTERS, key=lambda e: e["date"]):
    by_pid.setdefault(e["patient_id"], []).append(e)
for pid, encs in by_pid.items():
    for prev, nxt in zip(encs, encs[1:]):
        gap = (date.fromisoformat(nxt["date"]) - date.fromisoformat(prev["date"])).days
        if prev["type"] in ("Inpatient", "Emergency") and gap <= 30:
            print(pid, prev["encounter_id"], "->", nxt["encounter_id"], gap, "days")
print("checked", len(by_pid), "patients")
```

Output:

```text
checked 7 patients
```

### DT-A04 · Date ranges

Write `months_between(start, end)` yielding the first day of every month in a range, and build a month-by-month revenue table for
2024-01..2024-04 (months without encounters show 0).

```python
from datetime import date
from amerimed import ENCOUNTERS

def months_between(start, end):
    y, m = start.year, start.month
    while (y, m) <= (end.year, end.month):
        yield date(y, m, 1)
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)

revenue = {}
for e in ENCOUNTERS:
    revenue[e["date"][:7]] = revenue.get(e["date"][:7], 0) + (e["charge"] or 0)
for d in months_between(date(2024, 1, 1), date(2024, 4, 30)):
    print(d.strftime("%b %Y"), f"{revenue.get(d.strftime('%Y-%m'), 0):>10,.2f}")
```

Output:

```text
Jan 2024   6,830.50
Feb 2024   9,370.00
Mar 2024   3,290.00
Apr 2024       0.00
```

### DT-A05 · Holidays

Compute US observed holidays for 2024 that affect the clinic: New Year's Day, Memorial Day (last Monday of May), Independence Day,
Labor Day (first Monday of September), Thanksgiving (fourth Thursday of November), Christmas. If a fixed holiday falls on Saturday it is
observed Friday, on Sunday observed Monday.

```python
import calendar
from datetime import date, timedelta

def nth_weekday(year, month, weekday, n):
    days = [d for d in calendar.Calendar().itermonthdates(year, month) if d.month == month and d.weekday() == weekday]
    return days[n] if n >= 0 else days[n]

def observed(d):
    return d - timedelta(days=1) if d.weekday() == 5 else d + timedelta(days=1) if d.weekday() == 6 else d

y = 2024
holidays = {
    "New Year": observed(date(y, 1, 1)), "Memorial Day": nth_weekday(y, 5, calendar.MONDAY, -1),
    "Independence Day": observed(date(y, 7, 4)), "Labor Day": nth_weekday(y, 9, calendar.MONDAY, 0),
    "Thanksgiving": nth_weekday(y, 11, calendar.THURSDAY, 3), "Christmas": observed(date(y, 12, 25)),
}
for name, d in holidays.items():
    print(f"{name:17} {d} {d:%a}")
```

Output:

```text
New Year          2024-01-01 Mon
Memorial Day      2024-05-27 Mon
Independence Day  2024-07-04 Thu
Labor Day         2024-09-02 Mon
Thanksgiving      2024-11-28 Thu
Christmas         2024-12-25 Wed
```

### DT-A06 · Parsing messy timestamps

Normalise messy device timestamps into `datetime`: `"2024-03-01T08:45:30Z"`, `"2024-03-01 08:45"`, `"1709282730"` (Unix seconds),
`"03/01/24 8:45 AM"`. Return UTC-aware datetimes where possible (assume naive = UTC).

```python
from datetime import datetime, timezone

def normalise(raw):
    if raw.isdigit():
        return datetime.fromtimestamp(int(raw), tz=timezone.utc)
    for fmt in ("%Y-%m-%dT%H:%M:%S%z", "%Y-%m-%d %H:%M", "%m/%d/%y %I:%M %p"):
        try:
            dt = datetime.strptime(raw.replace("Z", "+0000"), fmt)
            return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)
        except ValueError:
            continue
    raise ValueError(raw)

for raw in ["2024-03-01T08:45:30Z", "2024-03-01 08:45", "1709282730", "03/01/24 8:45 AM"]:
    print(f"{raw:22} -> {normalise(raw).isoformat()}")
```

Output:

```text
2024-03-01T08:45:30Z   -> 2024-03-01T08:45:30+00:00
2024-03-01 08:45       -> 2024-03-01T08:45:00+00:00
1709282730             -> 2024-03-01T08:45:30+00:00
03/01/24 8:45 AM       -> 2024-03-01T08:45:00+00:00
```

### DT-A07 · Shift overlap

Compute how many hours of each nurse shift fall into the night differential window (19:00-07:00), including shifts that cross
midnight. Shifts: 07:00-19:00, 15:00-23:30, 19:00-07:00, 23:00-11:00.

```python
from datetime import datetime, timedelta

def night_hours(start_str, end_str):
    day = datetime(2024, 3, 4)
    start = datetime.combine(day, datetime.strptime(start_str, "%H:%M").time())
    end = datetime.combine(day, datetime.strptime(end_str, "%H:%M").time())
    if end <= start:
        end += timedelta(days=1)
    total = timedelta()
    for offset in (-1, 0, 1):
        n_start = datetime.combine(day + timedelta(days=offset), datetime.strptime("19:00", "%H:%M").time())
        n_end = n_start + timedelta(hours=12)
        overlap = min(end, n_end) - max(start, n_start)
        if overlap > timedelta():
            total += overlap
    return total.total_seconds() / 3600

for s, e in [("07:00", "19:00"), ("15:00", "23:30"), ("19:00", "07:00"), ("23:00", "11:00")]:
    print(s, e, night_hours(s, e))
```

Output:

```text
07:00 19:00 0.0
15:00 23:30 4.5
19:00 07:00 12.0
23:00 11:00 8.0
```

### DT-A08 · Age bands

Compute each patient's exact age as years, months and days on 2024-06-01 (like `40y 2m 20d`), handling month-end borrow correctly.

```python
import calendar
from datetime import date
from amerimed import PATIENTS

def ymd(dob, on):
    y, m, d = on.year - dob.year, on.month - dob.month, on.day - dob.day
    if d < 0:
        m -= 1
        pm, py = (on.month - 1, on.year) if on.month > 1 else (12, on.year - 1)
        d += calendar.monthrange(py, pm)[1]
    if m < 0:
        y -= 1
        m += 12
    return f"{y}y {m}m {d}d"

on = date(2024, 6, 1)
for p in PATIENTS[:4]:
    print(p["name"], ymd(date.fromisoformat(p["dob"]), on))
```

Output:

```text
Maria Lopez 40y 2m 20d
James Carter 64y 6m 30d
Aisha Khan 31y 10m 7d
Robert Chen 49y 4m 2d
```

### DT-A09 · Time bucketing

Bucket a list of ER arrival timestamps into 15-minute intervals (floor each time to the interval start) and print counts per bucket.

```python
from collections import Counter
from datetime import datetime, timedelta
arrivals = ["08:01", "08:07", "08:14", "08:15", "08:29", "08:31", "09:02", "09:14"]

def floor15(dt):
    return dt - timedelta(minutes=dt.minute % 15, seconds=dt.second, microseconds=dt.microsecond)

base = datetime(2024, 3, 4)
counts = Counter(floor15(datetime.combine(base, datetime.strptime(a, "%H:%M").time())) for a in arrivals)
for bucket, n in sorted(counts.items()):
    print(bucket.strftime("%H:%M"), "#" * n)
```

Output:

```text
08:00 ###
08:15 ##
08:30 #
09:00 ##
```

### DT-A10 · Due date engine

Build a rule-based due-date engine for preventive care: A1C every 90 days for diabetics (E11.9), BP check every 30 days for
hypertensives (I10), annual visit for everyone (365 days) — based on each patient's last relevant encounter. List items overdue as of
2024-06-01.

```python
from datetime import date, timedelta
from amerimed import DIAGNOSES, ENCOUNTERS, PATIENTS
enc = {e["encounter_id"]: e for e in ENCOUNTERS}
today = date(2024, 6, 1)
rules = [("A1C", "E11.9", 90), ("BP check", "I10", 30)]
last_visit = {}
for e in ENCOUNTERS:
    d = date.fromisoformat(e["date"])
    last_visit[e["patient_id"]] = max(last_visit.get(e["patient_id"], d), d)
for p in PATIENTS:
    pid = p["patient_id"]
    items = []
    for name, code, days in rules:
        dates = [date.fromisoformat(enc[eid]["date"]) for eid, c in DIAGNOSES if c == code and enc[eid]["patient_id"] == pid]
        if dates and max(dates) + timedelta(days=days) < today:
            items.append(f"{name} (due {max(dates) + timedelta(days=days)})")
    last = last_visit.get(pid)
    if last is None or last + timedelta(days=365) < today:
        items.append("annual visit")
    if items:
        print(pid, items)
```

Output:

```text
101 ['A1C (due 2024-05-02)', 'BP check (due 2024-03-03)']
102 ['BP check (due 2024-02-08)']
106 ['BP check (due 2024-03-31)']
108 ['annual visit']
```

### DT-A11 · Performance and immutability

Show that `date`/`datetime` objects are immutable and hashable (use as dict keys and in sets), that `replace` returns new objects,
and benchmark parsing 50,000 ISO strings with `date.fromisoformat` vs `strptime` (print which is faster).

```python
import timeit
from datetime import date, datetime
d = date(2024, 3, 1)
print(d.replace(day=2) is not d, {d: "census"}[date(2024, 3, 1)], len({d, date(2024, 3, 1)}))
strings = [f"2024-{m:02d}-{dd:02d}" for m in range(1, 13) for dd in range(1, 29)] * 150
t_iso = timeit.timeit(lambda: [date.fromisoformat(s) for s in strings], number=1)
t_strp = timeit.timeit(lambda: [datetime.strptime(s, "%Y-%m-%d") for s in strings], number=1)
print("fromisoformat faster:", t_iso < t_strp)
```

Output:

```text
True census 1
fromisoformat faster: True
```

### DT-A12 · Recurring schedules

Generate the next 6 occurrences of a recurring dialysis schedule (Mon/Wed/Fri at 07:00) starting from 2024-03-06 10:00 (so the
Wednesday 07:00 slot that day has already passed).

```python
from datetime import datetime, timedelta

def occurrences(start, weekdays, hour, count):
    d = start.replace(hour=hour, minute=0, second=0, microsecond=0)
    out = []
    while len(out) < count:
        if d.weekday() in weekdays and d > start:
            out.append(d)
        d += timedelta(days=1)
    return out

for dt in occurrences(datetime(2024, 3, 6, 10, 0), {0, 2, 4}, 7, 6):
    print(dt.strftime("%a %Y-%m-%d %H:%M"))
```

Output:

```text
Fri 2024-03-08 07:00
Mon 2024-03-11 07:00
Wed 2024-03-13 07:00
Fri 2024-03-15 07:00
Mon 2024-03-18 07:00
Wed 2024-03-20 07:00
```

### DT-A13 · Fiscal periods

AmeriMed's fiscal year starts October 1. Write `fiscal_period(d)` returning `("FY2024", "Q2")` style labels and label every encounter.

```python
from datetime import date
from amerimed import ENCOUNTERS

def fiscal_period(d):
    fy = d.year + 1 if d.month >= 10 else d.year
    q = ((d.month - 10) % 12) // 3 + 1
    return f"FY{fy}", f"Q{q}"

print(fiscal_period(date(2023, 10, 1)), fiscal_period(date(2024, 9, 30)))
print({e["encounter_id"]: fiscal_period(date.fromisoformat(e["date"])) for e in ENCOUNTERS[:4]})
```

Output:

```text
('FY2024', 'Q1') ('FY2024', 'Q4')
{1001: ('FY2024', 'Q2'), 1002: ('FY2024', 'Q2'), 1003: ('FY2024', 'Q2'), 1004: ('FY2024', 'Q2')}
```

### DT-A14 · Durations formatting

Write `humanize(td)` that formats a timedelta as `"2d 3h 15m"` (omit zero parts, show `"0m"` for under a minute) and `"overdue
by ..."` for negative durations. Test several values.

```python
from datetime import timedelta

def humanize(td):
    prefix = "overdue by " if td < timedelta() else ""
    secs = int(abs(td).total_seconds())
    d, rem = divmod(secs, 86400)
    h, rem = divmod(rem, 3600)
    m = rem // 60
    parts = [f"{v}{u}" for v, u in ((d, "d"), (h, "h"), (m, "m")) if v]
    return prefix + (" ".join(parts) or "0m")

for td in (timedelta(days=2, hours=3, minutes=15), timedelta(seconds=30), timedelta(hours=-5), timedelta(minutes=90)):
    print(humanize(td))
```

Output:

```text
2d 3h 15m
0m
overdue by 5h
1h 30m
```

### DT-A15 · Claims aging

Build an accounts-receivable aging report as of 2024-04-30: for every unpaid claim (Pending or Denied) bucket the days since the
encounter into 0-30, 31-60, 61-90, 90+ and total the billed amounts per bucket.

```python
from datetime import date
from amerimed import CLAIMS, ENCOUNTERS
enc_date = {e["encounter_id"]: date.fromisoformat(e["date"]) for e in ENCOUNTERS}
as_of = date(2024, 4, 30)
buckets = {"0-30": 0.0, "31-60": 0.0, "61-90": 0.0, "90+": 0.0}
for c in CLAIMS:
    if c["status"] == "Paid":
        continue
    age = (as_of - enc_date[c["encounter_id"]]).days
    key = "0-30" if age <= 30 else "31-60" if age <= 60 else "61-90" if age <= 90 else "90+"
    buckets[key] += c["billed"]
    print(c["claim_id"], age, key)
print(buckets)
```

Output:

```text
C-5003 106 90+
C-5005 79 61-90
C-5008 43 31-60
{'0-30': 0.0, '31-60': 980.0, '61-90': 8900.0, '90+': 1250.5}
```

## Expert

### DT-E01 · timedelta (business days and SLAs)

Claims must be paid within **10 business days** of the encounter (weekends and the holidays below do not count).
Write `add_business_days(start, n, holidays)` and `business_days_between(a, b, holidays)` (exclusive of `a`, inclusive
of `b`), then list every CLAIMS row whose encounter was more than 10 business days before `2024-03-29` and is not yet
paid (`status != "Paid"`), with its business-day age. Holidays: 2024-01-01, 2024-01-15, 2024-02-19.

Acceptance checks:

```python
from datetime import date
H = {date(2024, 1, 1), date(2024, 1, 15), date(2024, 2, 19)}
assert add_business_days(date(2024, 1, 12), 1, H) == date(2024, 1, 16)      # Fri + 1 skips weekend and MLK day
assert add_business_days(date(2024, 2, 16), 3, H) == date(2024, 2, 22)
assert business_days_between(date(2024, 1, 5), date(2024, 1, 19), H) == 9
assert overdue_claims(date(2024, 3, 29), H) == [("C-5003", 53), ("C-5005", 34)]
```

```python
from datetime import date, timedelta
from amerimed import CLAIMS, ENCOUNTERS

def is_business(d, holidays):
    return d.weekday() < 5 and d not in holidays

def add_business_days(start, n, holidays):
    d = start
    while n > 0:
        d += timedelta(days=1)
        if is_business(d, holidays):
            n -= 1
    return d

def business_days_between(a, b, holidays):
    return sum(is_business(a + timedelta(days=i), holidays) for i in range(1, (b - a).days + 1))

def overdue_claims(today, holidays, limit=10):
    enc = {e["encounter_id"]: date.fromisoformat(e["date"]) for e in ENCOUNTERS}
    out = []
    for c in CLAIMS:
        age = business_days_between(enc[c["encounter_id"]], today, holidays)
        if c["status"] != "Paid" and age > limit:
            out.append((c["claim_id"], age))
    return out

H = {date(2024, 1, 1), date(2024, 1, 15), date(2024, 2, 19)}
assert add_business_days(date(2024, 1, 12), 1, H) == date(2024, 1, 16)
assert add_business_days(date(2024, 2, 16), 3, H) == date(2024, 2, 22)
assert business_days_between(date(2024, 1, 5), date(2024, 1, 19), H) == 9
print(overdue_claims(date(2024, 3, 29), H))
assert overdue_claims(date(2024, 3, 29), H) == [("C-5003", 53), ("C-5005", 34)]
```

Output:

```text
[('C-5003', 53), ('C-5005', 34)]
```

### DT-E02 · strptime (parsing messy dates)

Dates arrive from several systems in different formats. Write `parse_any(text)` that tries, in order:
`%Y-%m-%d`, `%m/%d/%Y`, `%d-%b-%Y` (`05-Jan-2024`), `%B %d, %Y` (`January 5, 2024`), `%Y%m%d` and an ISO timestamp
with time (`2024-01-05T09:30:00`, returns just the date). Whitespace and case are ignored. Ambiguous all-numeric
two-digit years (`01/05/24`) must be **rejected** with `ValueError`, as must impossible dates (`02/30/2024`). Return a
`date`.

Acceptance checks:

```python
from datetime import date
for s in ["2024-01-05", " 01/05/2024", "05-JAN-2024", "january 5, 2024", "20240105", "2024-01-05T09:30:00"]:
    assert parse_any(s) == date(2024, 1, 5), s
for bad in ["01/05/24", "02/30/2024", "yesterday", ""]:
    try:
        parse_any(bad); raise AssertionError(bad)
    except ValueError:
        pass
```

```python
from datetime import date, datetime

FORMATS = ["%Y-%m-%d", "%m/%d/%Y", "%d-%b-%Y", "%B %d, %Y", "%Y%m%d", "%Y-%m-%dT%H:%M:%S"]

def parse_any(text):
    s = " ".join(text.split()).title() if text else ""
    candidates = [s, s.upper()]  # %Y-%m-%dT... needs the upper-case T
    for fmt in FORMATS:
        for c in candidates:
            try:
                return datetime.strptime(c, fmt).date()
            except ValueError:
                continue
    raise ValueError(f"unrecognised or invalid date: {text!r}")

for s in ["2024-01-05", " 01/05/2024", "05-JAN-2024", "january 5, 2024", "20240105", "2024-01-05T09:30:00"]:
    assert parse_any(s) == date(2024, 1, 5), s
for bad in ["01/05/24", "02/30/2024", "yesterday", ""]:
    try:
        parse_any(bad)
        raise AssertionError(bad)
    except ValueError as e:
        print(e)
```

Output:

```text
unrecognised or invalid date: '01/05/24'
unrecognised or invalid date: '02/30/2024'
unrecognised or invalid date: 'yesterday'
unrecognised or invalid date: ''
```

### DT-E03 · Date difference (exact age and length of stay)

Write `age_on(dob, on)` returning `(years, months, days)` exactly as people say it (a patient born 1984-03-12 is
`39y 11m 22d` on 2024-03-05), handling end-of-month births by clamping to the month's last day (born Jan 31 -> on Mar 1 of a leap year is
`0y 1m 1d`; a Feb 29 birthday falls on Feb 28 in other years).
Then write `length_of_stay(admit, discharge)` taking datetimes and returning nights (each midnight crossed counts one
night; same-day discharge = 0) and total hours rounded to 1 decimal.

Acceptance checks:

```python
from datetime import date, datetime
assert age_on(date(1984, 3, 12), date(2024, 3, 5)) == (39, 11, 22)
assert age_on(date(1984, 3, 12), date(2024, 3, 12)) == (40, 0, 0)
assert age_on(date(2024, 1, 31), date(2024, 3, 1)) == (0, 1, 1)
assert age_on(date(2000, 2, 29), date(2023, 2, 28)) == (23, 0, 0)
assert length_of_stay(datetime(2024, 2, 11, 22, 15), datetime(2024, 2, 14, 9, 45)) == (3, 59.5)
assert length_of_stay(datetime(2024, 2, 11, 8, 0), datetime(2024, 2, 11, 17, 0)) == (0, 9.0)
```

```python
import calendar
from datetime import date, datetime

def add_months(d, n):
    y, m = divmod(d.month - 1 + n, 12)
    year, month = d.year + y, m + 1
    return date(year, month, min(d.day, calendar.monthrange(year, month)[1]))  # clamp Jan 31 -> Feb 29

def age_on(dob, on):
    months = (on.year - dob.year) * 12 + on.month - dob.month
    if add_months(dob, months) > on:
        months -= 1
    days = (on - add_months(dob, months)).days
    return months // 12, months % 12, days

def length_of_stay(admit, discharge):
    nights = (discharge.date() - admit.date()).days
    hours = round((discharge - admit).total_seconds() / 3600, 1)
    return nights, hours

print(age_on(date(1984, 3, 12), date(2024, 3, 5)))
assert age_on(date(1984, 3, 12), date(2024, 3, 5)) == (39, 11, 22)
assert age_on(date(1984, 3, 12), date(2024, 3, 12)) == (40, 0, 0)
assert age_on(date(2024, 1, 31), date(2024, 3, 1)) == (0, 1, 1)
assert age_on(date(2000, 2, 29), date(2023, 2, 28)) == (23, 0, 0)
assert length_of_stay(datetime(2024, 2, 11, 22, 15), datetime(2024, 2, 14, 9, 45)) == (3, 59.5)
assert length_of_stay(datetime(2024, 2, 11, 8, 0), datetime(2024, 2, 11, 17, 0)) == (0, 9.0)
```

Output:

```text
(39, 11, 22)
```

### DT-E04 · Date objects and comparison (scheduling)

Write `next_slots(after, count, booked, duration=30)` for a clinic that runs Monday-Friday 09:00-17:00 with lunch
12:00-13:00. Slots start on the hour or half hour; a slot is free if it does not overlap any booked `(start, end)`
datetime pair and fits before lunch or closing. Return the next `count` free slot start times after `after`
(rounded **up** to the next half hour), skipping weekends.

Acceptance checks:

```python
from datetime import datetime as dt
booked = [(dt(2024, 3, 8, 15, 0), dt(2024, 3, 8, 16, 30)), (dt(2024, 3, 11, 9, 0), dt(2024, 3, 11, 9, 45))]
slots = next_slots(dt(2024, 3, 8, 14, 10), 4, booked)
assert slots == [dt(2024, 3, 8, 14, 30), dt(2024, 3, 8, 16, 30), dt(2024, 3, 11, 10, 0), dt(2024, 3, 11, 10, 30)]
assert next_slots(dt(2024, 3, 8, 11, 45), 1, [])[0] == dt(2024, 3, 8, 13, 0)
assert next_slots(dt(2024, 3, 9, 8, 0), 1, [])[0] == dt(2024, 3, 11, 9, 0)
```

```python
from datetime import datetime, time, timedelta

def next_slots(after, count, booked, duration=30):
    step = timedelta(minutes=30)
    length = timedelta(minutes=duration)
    t = after.replace(second=0, microsecond=0)
    extra = (-t.minute) % 30
    t += timedelta(minutes=extra)
    out = []
    while len(out) < count:
        day_open = datetime.combine(t.date(), time(9))
        if t.weekday() >= 5 or t.time() >= time(17):
            t = datetime.combine(t.date() + timedelta(days=1), time(9))
            continue
        if t < day_open:
            t = day_open
        end = t + length
        in_hours = (end.time() <= time(12) or t.time() >= time(13)) and end <= datetime.combine(t.date(), time(17))
        free = all(end <= b_start or t >= b_end for b_start, b_end in booked)
        if in_hours and free:
            out.append(t)
        t += step
    return out

booked = [(datetime(2024, 3, 8, 15, 0), datetime(2024, 3, 8, 16, 30)),
          (datetime(2024, 3, 11, 9, 0), datetime(2024, 3, 11, 9, 45))]
slots = next_slots(datetime(2024, 3, 8, 14, 10), 4, booked)
print([s.strftime("%a %H:%M") for s in slots])
assert slots == [datetime(2024, 3, 8, 14, 30), datetime(2024, 3, 8, 16, 30),
                 datetime(2024, 3, 11, 10, 0), datetime(2024, 3, 11, 10, 30)]
assert next_slots(datetime(2024, 3, 8, 11, 45), 1, [])[0] == datetime(2024, 3, 8, 13, 0)
assert next_slots(datetime(2024, 3, 9, 8, 0), 1, [])[0] == datetime(2024, 3, 11, 9, 0)
```

Output:

```text
['Fri 14:30', 'Fri 16:30', 'Mon 10:00', 'Mon 10:30']
```

### DT-E05 · strftime (calendar report)

Write `month_calendar(year, month, encounters)` that renders a text calendar (Monday first) like `cal`, using
`calendar.monthcalendar` for the grid and `strftime` for the header (`"March 2024"`), where each day with encounters
shows `*` after the day number. Each cell is 4 characters wide (day right-aligned in 3, then the marker or a
space) and lines have no trailing spaces. Then print January to March 2024 for ENCOUNTERS.

Acceptance checks:

```python
from amerimed import ENCOUNTERS
lines = month_calendar(2024, 3, ENCOUNTERS).splitlines()
assert lines[0].strip() == "March 2024"
assert lines[1] == " Mo  Tu  We  Th  Fr  Sa  Su"
assert lines[2] == "                  1*  2   3"
assert lines[-1] == " 25* 26  27  28  29  30  31"
assert "18*" in month_calendar(2024, 3, ENCOUNTERS) and "7*" in lines[3]
```

```python
import calendar
from datetime import date
from amerimed import ENCOUNTERS

def month_calendar(year, month, encounters):
    busy = {int(e["date"][8:]) for e in encounters if e["date"].startswith(f"{year}-{month:02d}")}
    header = date(year, month, 1).strftime("%B %Y")
    lines = [header.center(28), "".join(f"{d:>3} " for d in ("Mo", "Tu", "We", "Th", "Fr", "Sa", "Su")).rstrip()]
    for week in calendar.monthcalendar(year, month):
        cells = ["    " if d == 0 else f"{d:>3}{'*' if d in busy else ' '}" for d in week]
        lines.append("".join(cells).rstrip())
    return "\n".join(lines)

for m in (1, 2, 3):
    print(month_calendar(2024, m, ENCOUNTERS))
    print()
lines = month_calendar(2024, 3, ENCOUNTERS).splitlines()
assert lines[0].strip() == "March 2024"
assert lines[1] == " Mo  Tu  We  Th  Fr  Sa  Su"
assert lines[2] == "                  1*  2   3"
assert lines[-1] == " 25* 26  27  28  29  30  31"
assert "18*" in month_calendar(2024, 3, ENCOUNTERS) and "7*" in lines[3]
```

Output:

```text
        January 2024        
 Mo  Tu  We  Th  Fr  Sa  Su
  1   2   3   4   5*  6   7
  8   9* 10  11  12  13  14
 15* 16  17  18  19  20  21
 22  23  24  25  26  27  28
 29  30  31

       February 2024        
 Mo  Tu  We  Th  Fr  Sa  Su
              1   2*  3   4
  5   6   7   8   9  10  11*
 12  13  14  15  16  17  18
 19  20* 21  22  23  24  25
 26  27  28  29

         March 2024         
 Mo  Tu  We  Th  Fr  Sa  Su
                  1*  2   3
  4   5   6   7*  8   9  10
 11  12  13  14  15  16  17
 18* 19  20  21  22  23  24
 25* 26  27  28  29  30  31
```
