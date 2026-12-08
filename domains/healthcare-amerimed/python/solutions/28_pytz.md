# 28 · Time Zones with pytz (and zoneinfo) — instructor solutions

[Instructor index](README.md) · [Student questions](../questions/28_pytz.md) · Source: [28_pytz.py](28_pytz.py)

Reference answers only: any answer that produces the same result is acceptable. Output shown is from an actual run against `amerimed.py`.

## Beginner

### TZ-B01 · Create date at a timezone

Use `pytz.timezone("America/Chicago").localize(...)` to create 2024-03-01 08:00 in Austin and print it with its UTC offset.

```python
from datetime import datetime
import pytz
austin = pytz.timezone("America/Chicago")
dt = austin.localize(datetime(2024, 3, 1, 8, 0))
print(dt, dt.strftime("%Z %z"))
```

Output:

```text
2024-03-01 08:00:00-06:00 CST -0600
```

### TZ-B02 · Convert timezone

Convert the Austin 08:00 appointment to New York time with `astimezone`.

```python
from datetime import datetime
import pytz
dt = pytz.timezone("America/Chicago").localize(datetime(2024, 3, 1, 8, 0))
print(dt.astimezone(pytz.timezone("America/New_York")))
```

Output:

```text
2024-03-01 09:00:00-05:00
```

### TZ-B03 · Convert timezone

Convert the same appointment to UTC with `astimezone(pytz.utc)`.

```python
from datetime import datetime
import pytz
dt = pytz.timezone("America/Chicago").localize(datetime(2024, 3, 1, 8, 0))
print(dt.astimezone(pytz.utc))
```

Output:

```text
2024-03-01 14:00:00+00:00
```

### TZ-B04 · Create date at a timezone

Get the current time in UTC with `datetime.now(pytz.utc)` and print only its tzinfo name (so output is stable).

```python
from datetime import datetime
import pytz
print(datetime.now(pytz.utc).tzinfo)
```

Output:

```text
UTC
```

### TZ-B05 · Timezone names

Print how many timezones `pytz.all_timezones` has (more than 400?) and the US zones in `pytz.country_timezones["us"]` that start with
`America/C`.

```python
import pytz
print(len(pytz.all_timezones) > 400, [z for z in pytz.country_timezones["us"] if z.startswith("America/C")])
```

Output:

```text
True ['America/Chicago']
```

### TZ-B06 · Naive vs aware

Show that `datetime(2024, 3, 1, 8)` is naive (`tzinfo is None`) and the localized one is aware.

```python
from datetime import datetime
import pytz
naive = datetime(2024, 3, 1, 8)
aware = pytz.timezone("America/Chicago").localize(naive)
print(naive.tzinfo is None, aware.tzinfo is not None)
```

Output:

```text
True True
```

### TZ-B07 · Site timezones

Map each patient state to a timezone (`TX`->Chicago, `NY`/`FL`->New_York, `CA`->Los_Angeles, `IL`->Chicago) and print each patient's
timezone.

```python
from amerimed import PATIENTS
tz_for = {"TX": "America/Chicago", "IL": "America/Chicago", "NY": "America/New_York", "FL": "America/New_York",
          "CA": "America/Los_Angeles"}
print([(p["name"], tz_for[p["state"]]) for p in PATIENTS])
```

Output:

```text
[('Maria Lopez', 'America/Chicago'), ('James Carter', 'America/New_York'), ('Aisha Khan', 'America/Chicago'), ('Robert Chen', 'America/Los_Angeles'), ('Emily Davis', 'America/Chicago'), ('David Wilson', 'America/New_York'), ('Sofia Rossi', 'America/Los_Angeles'), ('Michael Brown', 'America/New_York')]
```

### TZ-B08 · Convert timezone

A telehealth call is at 14:00 New York time on 2024-03-01. Print the time for the patient in Los Angeles.

```python
from datetime import datetime
import pytz
ny = pytz.timezone("America/New_York").localize(datetime(2024, 3, 1, 14, 0))
print(ny.astimezone(pytz.timezone("America/Los_Angeles")).strftime("%H:%M %Z"))
```

Output:

```text
11:00 PST
```

### TZ-B09 · Formatting

Format a localized datetime as `2024-03-01 08:00 CST (-0600)` with `strftime("%Y-%m-%d %H:%M %Z (%z)")`.

```python
from datetime import datetime
import pytz
dt = pytz.timezone("America/Chicago").localize(datetime(2024, 3, 1, 8, 0))
print(dt.strftime("%Y-%m-%d %H:%M %Z (%z)"))
```

Output:

```text
2024-03-01 08:00 CST (-0600)
```

### TZ-B10 · zoneinfo

Do the same Austin -> New York conversion with the standard library `zoneinfo.ZoneInfo` (no localize needed: pass `tzinfo=`).

```python
from datetime import datetime
from zoneinfo import ZoneInfo
dt = datetime(2024, 3, 1, 8, 0, tzinfo=ZoneInfo("America/Chicago"))
print(dt.astimezone(ZoneInfo("America/New_York")))
```

Output:

```text
2024-03-01 09:00:00-05:00
```

### TZ-B11 · UTC storage

Store an appointment in UTC: localize 2024-03-01 08:00 Chicago, convert to UTC and print the ISO string you would save in a database.

```python
from datetime import datetime
import pytz
dt = pytz.timezone("America/Chicago").localize(datetime(2024, 3, 1, 8, 0))
print(dt.astimezone(pytz.utc).isoformat())
```

Output:

```text
2024-03-01T14:00:00+00:00
```

### TZ-B12 · Convert timezone

Convert the UTC string `"2024-03-01T14:00:00+00:00"` back to Austin local time.

```python
from datetime import datetime
import pytz
print(datetime.fromisoformat("2024-03-01T14:00:00+00:00").astimezone(pytz.timezone("America/Chicago")))
```

Output:

```text
2024-03-01 08:00:00-06:00
```

### TZ-B13 · Offsets

Print the UTC offset in hours for Chicago, New York and Los Angeles on 2024-01-15 noon.

```python
from datetime import datetime
import pytz
for name in ("America/Chicago", "America/New_York", "America/Los_Angeles"):
    dt = pytz.timezone(name).localize(datetime(2024, 1, 15, 12))
    print(name, dt.utcoffset().total_seconds() / 3600)
```

Output:

```text
America/Chicago -6.0
America/New_York -5.0
America/Los_Angeles -8.0
```

### TZ-B14 · Unknown timezone

Catch `pytz.UnknownTimeZoneError` for a typo like `"America/Austin"`.

```python
import pytz
try:
    pytz.timezone("America/Austin")
except pytz.UnknownTimeZoneError as e:
    print("UnknownTimeZoneError:", e)
```

Output:

```text
UnknownTimeZoneError: 'America/Austin'
```

### TZ-B15 · Comparison

Show that two aware datetimes for the same instant in different zones compare equal (Austin 08:00 vs New York 09:00 on 2024-03-01).

```python
from datetime import datetime
import pytz
a = pytz.timezone("America/Chicago").localize(datetime(2024, 3, 1, 8))
b = pytz.timezone("America/New_York").localize(datetime(2024, 3, 1, 9))
print(a == b, a.hour, b.hour)
```

Output:

```text
True 8 9
```

## Intermediate

### TZ-I01 · localize vs replace

Show the classic pytz bug: `datetime(..., tzinfo=pytz.timezone("America/Chicago"))` uses LMT (-5:51) instead of CST. Compare with
`localize` and with `zoneinfo`.

```python
from datetime import datetime
from zoneinfo import ZoneInfo
import pytz
chicago = pytz.timezone("America/Chicago")
wrong = datetime(2024, 3, 1, 8, tzinfo=chicago)
right = chicago.localize(datetime(2024, 3, 1, 8))
zi = datetime(2024, 3, 1, 8, tzinfo=ZoneInfo("America/Chicago"))
print(wrong.utcoffset(), right.utcoffset(), zi.utcoffset())
```

Output:

```text
-1 day, 18:09:00 -1 day, 18:00:00 -1 day, 18:00:00
```

### TZ-I02 · DST transitions

Daylight saving started on 2024-03-10 at 02:00 in Chicago. Show the offsets for 01:30 and 03:30 that day, and that 6 hours of wall clock
time between 00:00 and 06:00 is only 5 real hours.

```python
from datetime import datetime
import pytz
tz = pytz.timezone("America/Chicago")
a, b = tz.localize(datetime(2024, 3, 10, 1, 30)), tz.localize(datetime(2024, 3, 10, 3, 30))
print(a.strftime("%H:%M %Z"), b.strftime("%H:%M %Z"))
start, end = tz.localize(datetime(2024, 3, 10, 0)), tz.localize(datetime(2024, 3, 10, 6))
print((end - start).total_seconds() / 3600)
```

Output:

```text
01:30 CST 03:30 CDT
5.0
```

### TZ-I03 · Non-existent times

02:30 on 2024-03-10 does not exist in Chicago. Use `localize(..., is_dst=None)` to raise `NonExistentTimeError` and handle it by
moving to 03:30.

```python
from datetime import datetime, timedelta
import pytz
tz = pytz.timezone("America/Chicago")
naive = datetime(2024, 3, 10, 2, 30)
try:
    tz.localize(naive, is_dst=None)
except pytz.NonExistentTimeError:
    fixed = tz.localize(naive + timedelta(hours=1))
    print("non-existent; moved to", fixed.strftime("%H:%M %Z"))
```

Output:

```text
non-existent; moved to 03:30 CDT
```

### TZ-I04 · Ambiguous times

01:30 on 2024-11-03 happens twice in Chicago. Use `is_dst=None` to raise `AmbiguousTimeError`, then show both interpretations
(`is_dst=True/False`).

```python
from datetime import datetime
import pytz
tz = pytz.timezone("America/Chicago")
naive = datetime(2024, 11, 3, 1, 30)
try:
    tz.localize(naive, is_dst=None)
except pytz.AmbiguousTimeError:
    print("ambiguous:", tz.localize(naive, is_dst=True).strftime("%Z"), tz.localize(naive, is_dst=False).strftime("%Z"))
```

Output:

```text
ambiguous: CDT CST
```

### TZ-I05 · normalize

Adding a timedelta across a DST change with pytz needs `tz.normalize()`. Add 2 hours to 2024-03-10 01:00 CST and show the result
before and after normalize.

```python
from datetime import datetime, timedelta
import pytz
tz = pytz.timezone("America/Chicago")
dt = tz.localize(datetime(2024, 3, 10, 1, 0)) + timedelta(hours=2)
print(dt.strftime("%H:%M %Z"), "->", tz.normalize(dt).strftime("%H:%M %Z"))
```

Output:

```text
03:00 CST -> 04:00 CDT
```

### TZ-I06 · Scheduling across sites

A multi-site huddle is at 09:00 Chicago time on 2024-03-04. Print the local time for each AmeriMed site (Chicago, New York, Los
Angeles) and flag sites where it falls outside 08:00-17:00.

```python
from datetime import datetime
import pytz
meeting = pytz.timezone("America/Chicago").localize(datetime(2024, 3, 4, 9, 0))
for site in ("America/Chicago", "America/New_York", "America/Los_Angeles"):
    local = meeting.astimezone(pytz.timezone(site))
    print(site, local.strftime("%H:%M"), "" if 8 <= local.hour < 17 else "outside hours")
```

Output:

```text
America/Chicago 09:00 
America/New_York 10:00 
America/Los_Angeles 07:00 outside hours
```

### TZ-I07 · Patient local times

Encounter dates in ENCOUNTERS are stored as UTC noon. Convert each to the patient's local date/time based on their state and print it.

```python
from datetime import datetime
import pytz
from amerimed import ENCOUNTERS, PATIENTS
tz_for = {"TX": "America/Chicago", "IL": "America/Chicago", "NY": "America/New_York", "FL": "America/New_York",
          "CA": "America/Los_Angeles"}
state = {p["patient_id"]: p["state"] for p in PATIENTS}
for e in ENCOUNTERS[:5]:
    utc = pytz.utc.localize(datetime.fromisoformat(e["date"]).replace(hour=12))
    print(e["encounter_id"], utc.astimezone(pytz.timezone(tz_for[state[e["patient_id"]]])).strftime("%Y-%m-%d %H:%M %Z"))
```

Output:

```text
1001 2024-01-05 06:00 CST
1002 2024-01-09 07:00 EST
1003 2024-01-15 06:00 CST
1004 2024-02-02 06:00 CST
1005 2024-02-11 04:00 PST
```

### TZ-I08 · Day boundaries

A Los Angeles patient checks in at 22:30 on 2024-03-01. In UTC it is already the next day. Show both dates and explain in a comment
why "daily census" must use the site's local date.

```python
from datetime import datetime
import pytz
la = pytz.timezone("America/Los_Angeles").localize(datetime(2024, 3, 1, 22, 30))
print(la.date(), la.astimezone(pytz.utc).date())  # counting by UTC date would put this visit in the wrong day's census
```

Output:

```text
2024-03-01 2024-03-02
```

### TZ-I09 · zoneinfo

Repeat the DST arithmetic with `zoneinfo`: add `timedelta(hours=24)` vs `timedelta(days=1)` to 2024-03-09 12:00 Chicago and compare
wall-clock results with an exact UTC-based calculation.

```python
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo
tz = ZoneInfo("America/Chicago")
dt = datetime(2024, 3, 9, 12, tzinfo=tz)
wall = dt + timedelta(days=1)
exact = (dt.astimezone(timezone.utc) + timedelta(hours=24)).astimezone(tz)
print(wall.strftime("%H:%M %Z"), exact.strftime("%H:%M %Z"))
```

Output:

```text
12:00 CDT 13:00 CDT
```

### TZ-I10 · Sorting across zones

Sort appointments given in different local zones by their real instant (convert to UTC), and print them in New York time.

```python
from datetime import datetime
import pytz
appts = [("America/Los_Angeles", datetime(2024, 3, 4, 7, 0)), ("America/New_York", datetime(2024, 3, 4, 9, 30)),
         ("America/Chicago", datetime(2024, 3, 4, 8, 15))]
aware = [pytz.timezone(z).localize(dt) for z, dt in appts]
ny = pytz.timezone("America/New_York")
print([a.astimezone(ny).strftime("%H:%M") for a in sorted(aware, key=lambda a: a.astimezone(pytz.utc))])
```

Output:

```text
['09:15', '09:30', '10:00']
```

### TZ-I11 · Fixed offsets

Parse an HL7-style timestamp with offset `"20240301084500-0600"` with `strptime("%Y%m%d%H%M%S%z")` and convert it to UTC and
New York.

```python
from datetime import datetime
import pytz
dt = datetime.strptime("20240301084500-0600", "%Y%m%d%H%M%S%z")
print(dt.astimezone(pytz.utc), dt.astimezone(pytz.timezone("America/New_York")))
```

Output:

```text
2024-03-01 14:45:00+00:00 2024-03-01 09:45:00-05:00
```

### TZ-I12 · Business hours check

Write `is_open(utc_dt, site_tz)` that returns True when a UTC datetime falls within 08:00-18:00 local time on a weekday at the site.
Test 4 UTC times for the Los Angeles clinic.

```python
from datetime import datetime
import pytz

def is_open(utc_dt, site_tz):
    local = utc_dt.astimezone(pytz.timezone(site_tz))
    return local.weekday() < 5 and 8 <= local.hour < 18

for h in (14, 16, 1, 2):
    utc = pytz.utc.localize(datetime(2024, 3, 4 if h > 3 else 5, h, 0))
    print(utc.strftime("%a %H:%M UTC"), is_open(utc, "America/Los_Angeles"))
```

Output:

```text
Mon 14:00 UTC False
Mon 16:00 UTC True
Tue 01:00 UTC True
Tue 02:00 UTC False
```

### TZ-I13 · Duration across zones

A transfer leaves Los Angeles at 08:00 local and arrives in New York at 16:30 local on 2024-03-04. Compute the real travel time.

```python
from datetime import datetime
import pytz
depart = pytz.timezone("America/Los_Angeles").localize(datetime(2024, 3, 4, 8, 0))
arrive = pytz.timezone("America/New_York").localize(datetime(2024, 3, 4, 16, 30))
print(arrive - depart)
```

Output:

```text
5:30:00
```

### TZ-I14 · Timestamps

Convert a Unix timestamp `1709301600` to aware datetimes in UTC and Chicago, and convert a Chicago-localized datetime back to a
timestamp.

```python
from datetime import datetime
import pytz
utc = datetime.fromtimestamp(1709301600, tz=pytz.utc)
print(utc, utc.astimezone(pytz.timezone("America/Chicago")))
print(int(pytz.timezone("America/Chicago").localize(datetime(2024, 3, 1, 8, 0)).timestamp()))
```

Output:

```text
2024-03-01 14:00:00+00:00 2024-03-01 08:00:00-06:00
1709301600
```

### TZ-I15 · Naive input handling

Write `to_utc(naive_dt, site_tz)` that localizes a naive local datetime from a site system (handling DST gaps by shifting forward and
ambiguous times by choosing standard time) and returns UTC. Test normal, gap and ambiguous times.

```python
from datetime import datetime, timedelta
import pytz

def to_utc(naive, tz_name):
    tz = pytz.timezone(tz_name)
    try:
        local = tz.localize(naive, is_dst=None)
    except pytz.NonExistentTimeError:
        local = tz.localize(naive + timedelta(hours=1), is_dst=True)
    except pytz.AmbiguousTimeError:
        local = tz.localize(naive, is_dst=False)
    return local.astimezone(pytz.utc)

for naive in (datetime(2024, 3, 1, 8), datetime(2024, 3, 10, 2, 30), datetime(2024, 11, 3, 1, 30)):
    print(naive, "->", to_utc(naive, "America/Chicago"))
```

Output:

```text
2024-03-01 08:00:00 -> 2024-03-01 14:00:00+00:00
2024-03-10 02:30:00 -> 2024-03-10 08:30:00+00:00
2024-11-03 01:30:00 -> 2024-11-03 07:30:00+00:00
```

## Advanced

### TZ-A01 · Shift hours with DST

Compute the real worked hours for night shifts 19:00-07:00 in Chicago starting 2024-03-09 (spring forward) and 2024-11-02 (fall back),
and a normal night. Payroll must pay real hours.

```python
from datetime import datetime, timedelta
import pytz
tz = pytz.timezone("America/Chicago")
for start_day in (datetime(2024, 3, 9), datetime(2024, 11, 2), datetime(2024, 6, 1)):
    start = tz.localize(start_day.replace(hour=19))
    end = tz.localize((start_day + timedelta(days=1)).replace(hour=7))
    print(start_day.date(), (end - start).total_seconds() / 3600, "hours")
```

Output:

```text
2024-03-09 11.0 hours
2024-11-02 13.0 hours
2024-06-01 12.0 hours
```

### TZ-A02 · Recurring appointments across DST

A patient has a weekly 09:00 Chicago appointment starting 2024-02-26 for 4 weeks. Generate occurrences correctly (always 09:00 local)
and show that naively adding 7×24h in UTC gives 10:00 after the DST change.

```python
from datetime import datetime, timedelta
import pytz
tz = pytz.timezone("America/Chicago")
first = tz.localize(datetime(2024, 2, 26, 9))
correct = [tz.localize(datetime(2024, 2, 26, 9) + timedelta(weeks=i)) for i in range(4)]
naive_utc = [(first.astimezone(pytz.utc) + timedelta(weeks=i)).astimezone(tz) for i in range(4)]
print([d.strftime("%m-%d %H:%M %Z") for d in correct])
print([d.strftime("%m-%d %H:%M %Z") for d in naive_utc])
```

Output:

```text
['02-26 09:00 CST', '03-04 09:00 CST', '03-11 09:00 CDT', '03-18 09:00 CDT']
['02-26 09:00 CST', '03-04 09:00 CST', '03-11 10:00 CDT', '03-18 10:00 CDT']
```

### TZ-A03 · pytz vs zoneinfo migration

Write a helper `make_aware(naive, tz_name, lib)` that works with both pytz (localize) and zoneinfo (replace + fold for ambiguous
times), and show both libraries agree on offsets for 5 tricky datetimes around 2024 DST changes.

```python
from datetime import datetime
from zoneinfo import ZoneInfo
import pytz

def make_aware(naive, tz_name, lib):
    if lib == "pytz":
        return pytz.timezone(tz_name).localize(naive, is_dst=False)
    return naive.replace(tzinfo=ZoneInfo(tz_name), fold=1)

tricky = [datetime(2024, 3, 10, 1, 59), datetime(2024, 3, 10, 3, 0), datetime(2024, 11, 3, 0, 59),
          datetime(2024, 11, 3, 1, 30), datetime(2024, 11, 3, 2, 0)]
for n in tricky:
    a, b = make_aware(n, "America/Chicago", "pytz"), make_aware(n, "America/Chicago", "zoneinfo")
    print(n, a.utcoffset() == b.utcoffset(), a.strftime("%Z"))
```

Output:

```text
2024-03-10 01:59:00 True CST
2024-03-10 03:00:00 True CDT
2024-11-03 00:59:00 True CDT
2024-11-03 01:30:00 True CST
2024-11-03 02:00:00 True CST
```

### TZ-A04 · Reporting by local day

Count encounters per local calendar day for each site, given UTC timestamps that cross midnight in some zones. Show how counts differ
from naive UTC-day counting.

```python
from collections import Counter
from datetime import datetime
import pytz
events = [("America/Los_Angeles", "2024-03-02T05:30:00+00:00"), ("America/Los_Angeles", "2024-03-02T07:59:00+00:00"),
          ("America/New_York", "2024-03-02T04:30:00+00:00"), ("America/New_York", "2024-03-02T05:30:00+00:00")]
local, utc = Counter(), Counter()
for tz, ts in events:
    dt = datetime.fromisoformat(ts)
    local[(tz.split("/")[1], dt.astimezone(pytz.timezone(tz)).date().isoformat())] += 1
    utc[(tz.split("/")[1], dt.date().isoformat())] += 1
print(dict(local))
print(dict(utc))
```

Output:

```text
{('Los_Angeles', '2024-03-01'): 2, ('New_York', '2024-03-01'): 1, ('New_York', '2024-03-02'): 1}
{('Los_Angeles', '2024-03-02'): 2, ('New_York', '2024-03-02'): 2}
```

### TZ-A05 · Medication timing

A drug must be taken every 8 hours. A patient took the first dose at 2024-11-02 22:00 Chicago. Compute the next 4 doses as exact 8-hour
intervals (UTC math) and show their local times across the fall-back change.

```python
from datetime import datetime, timedelta
import pytz
tz = pytz.timezone("America/Chicago")
first = tz.localize(datetime(2024, 11, 2, 22, 0)).astimezone(pytz.utc)
for i in range(1, 5):
    print((first + timedelta(hours=8 * i)).astimezone(tz).strftime("%m-%d %H:%M %Z"))
```

Output:

```text
11-03 05:00 CST
11-03 13:00 CST
11-03 21:00 CST
11-04 05:00 CST
```

### TZ-A06 · Validation

Validate a batch of appointment requests in local time for a site: reject times that don't exist (DST gap), warn on ambiguous times,
and accept the rest — returning the UTC instant for accepted ones.

```python
from datetime import datetime
import pytz
tz = pytz.timezone("America/New_York")
requests = [datetime(2024, 3, 10, 2, 15), datetime(2024, 3, 10, 9, 0), datetime(2024, 11, 3, 1, 15), datetime(2024, 7, 4, 10, 0)]
for r in requests:
    try:
        print(r, "accepted", tz.localize(r, is_dst=None).astimezone(pytz.utc).strftime("%H:%M UTC"))
    except pytz.NonExistentTimeError:
        print(r, "rejected: time does not exist")
    except pytz.AmbiguousTimeError:
        print(r, "warning: ambiguous, assuming standard time",
              tz.localize(r, is_dst=False).astimezone(pytz.utc).strftime("%H:%M UTC"))
```

Output:

```text
2024-03-10 02:15:00 rejected: time does not exist
2024-03-10 09:00:00 accepted 13:00 UTC
2024-11-03 01:15:00 warning: ambiguous, assuming standard time 06:15 UTC
2024-07-04 10:00:00 accepted 14:00 UTC
```

### TZ-A07 · Overlap of local windows

Find the common working window (09:00-17:00 local) for staff in Los Angeles, Chicago and New York on 2024-03-04, expressed in UTC and
in each local time.

```python
from datetime import datetime
import pytz
zones = ["America/Los_Angeles", "America/Chicago", "America/New_York"]
starts, ends = [], []
for z in zones:
    tz = pytz.timezone(z)
    starts.append(tz.localize(datetime(2024, 3, 4, 9)).astimezone(pytz.utc))
    ends.append(tz.localize(datetime(2024, 3, 4, 17)).astimezone(pytz.utc))
s, e = max(starts), min(ends)
print(s.strftime("%H:%M"), "-", e.strftime("%H:%M"), "UTC")
for z in zones:
    tz = pytz.timezone(z)
    print(z, s.astimezone(tz).strftime("%H:%M"), "-", e.astimezone(tz).strftime("%H:%M"))
```

Output:

```text
17:00 - 22:00 UTC
America/Los_Angeles 09:00 - 14:00
America/Chicago 11:00 - 16:00
America/New_York 12:00 - 17:00
```

### TZ-A08 · Serialization

Serialize aware datetimes to JSON as ISO strings with offsets plus the IANA zone name (`{"utc": ..., "tz": ...}`) and deserialize them
back to the original local datetime. Explain why storing only an offset loses DST information.

```python
import json
from datetime import datetime
import pytz
tz = pytz.timezone("America/Chicago")
dt = tz.localize(datetime(2024, 3, 9, 9, 0))
payload = json.dumps({"utc": dt.astimezone(pytz.utc).isoformat(), "tz": tz.zone})
data = json.loads(payload)
back = datetime.fromisoformat(data["utc"]).astimezone(pytz.timezone(data["tz"]))
print(payload, back == dt, back.strftime("%H:%M %Z"))
```

Output:

```text
{"utc": "2024-03-09T15:00:00+00:00", "tz": "America/Chicago"} True 09:00 CST
```

### TZ-A09 · Time-zone aware age

A baby is born at 2024-03-01 23:30 in Los Angeles. Compute the birth date as recorded in Los Angeles vs New York vs UTC, and the age in
hours at 2024-03-02 12:00 New York time.

```python
from datetime import datetime
import pytz
birth = pytz.timezone("America/Los_Angeles").localize(datetime(2024, 3, 1, 23, 30))
for z in ("America/Los_Angeles", "America/New_York", "UTC"):
    print(z, birth.astimezone(pytz.timezone(z)).date())
now = pytz.timezone("America/New_York").localize(datetime(2024, 3, 2, 12, 0))
print((now - birth).total_seconds() / 3600, "hours")
```

Output:

```text
America/Los_Angeles 2024-03-01
America/New_York 2024-03-02
UTC 2024-03-02
9.5 hours
```

### TZ-A10 · Bulk conversion

Convert 100,000 UTC timestamps to Chicago local time with pytz and with zoneinfo; check results are identical and time both.

```python
import timeit
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
import pytz
base = datetime(2024, 1, 1, tzinfo=pytz.utc)
stamps = [base + timedelta(minutes=37 * i) for i in range(100_000)]
p, z = pytz.timezone("America/Chicago"), ZoneInfo("America/Chicago")
a = [s.astimezone(p).replace(tzinfo=None) for s in stamps[:2000]]
b = [s.astimezone(z).replace(tzinfo=None) for s in stamps[:2000]]
print(a == b)
print("timed:", timeit.timeit(lambda: [s.astimezone(p) for s in stamps], number=1) > 0,
      timeit.timeit(lambda: [s.astimezone(z) for s in stamps], number=1) > 0)
```

Output:

```text
True
timed: True True
```

### TZ-A11 · SLA calculation

Lab results must be reviewed within 4 business hours (08:00-18:00 local, Mon-Fri) at the receiving site. Given a result arriving at a
UTC time, compute the local deadline. Test Friday 16:00 local in Chicago and Monday 07:00 local.

```python
from datetime import datetime, timedelta
import pytz
tz = pytz.timezone("America/Chicago")

def deadline(arrival_utc, hours=4):
    t = arrival_utc.astimezone(tz).replace(tzinfo=None)
    remaining = timedelta(hours=hours)
    while remaining > timedelta():
        if t.weekday() >= 5 or t.hour >= 18:
            t = (t + timedelta(days=1)).replace(hour=8, minute=0)
            continue
        if t.hour < 8:
            t = t.replace(hour=8, minute=0)
        step = min(remaining, t.replace(hour=18, minute=0) - t)
        t += step
        remaining -= step
    return tz.localize(t)

for local in (datetime(2024, 3, 8, 16, 0), datetime(2024, 3, 11, 7, 0)):
    arrival = tz.localize(local).astimezone(pytz.utc)
    print(local.strftime("%a %H:%M"), "->", deadline(arrival).strftime("%a %H:%M %Z"))
```

Output:

```text
Fri 16:00 -> Mon 10:00 CDT
Mon 07:00 -> Mon 12:00 CDT
```

### TZ-A12 · Testing with fixed time

Make code that uses "now" testable: write `is_due(dose_time, now_fn)` comparing with `now_fn()`; test it with a fake clock returning
fixed aware datetimes before and after the due time.

```python
from datetime import datetime
import pytz
tz = pytz.timezone("America/Chicago")

def is_due(dose_time, now_fn=lambda: datetime.now(pytz.utc)):
    return now_fn() >= dose_time

dose = tz.localize(datetime(2024, 3, 4, 8, 0))
print(is_due(dose, lambda: tz.localize(datetime(2024, 3, 4, 7, 59))),
      is_due(dose, lambda: pytz.utc.localize(datetime(2024, 3, 4, 14, 0))))
```

Output:

```text
False True
```

### TZ-A13 · Historical offsets

Time zone rules change over time. Show Chicago's UTC offset on 1970-01-01, 2006-04-01 and 2024-04-01 (DST rules changed in 2007) and the
LMT offset pytz uses for 1880.

```python
from datetime import datetime
import pytz
tz = pytz.timezone("America/Chicago")
for d in (datetime(1880, 1, 1), datetime(1970, 1, 1), datetime(2006, 4, 1, 12), datetime(2024, 4, 1, 12)):
    dt = tz.localize(d)
    print(d.date(), dt.utcoffset(), dt.tzname())
```

Output:

```text
1880-01-01 -1 day, 18:09:00 LMT
1970-01-01 -1 day, 18:00:00 CST
2006-04-01 -1 day, 18:00:00 CST
2024-04-01 -1 day, 19:00:00 CDT
```

### TZ-A14 · Daily batch window

A nightly billing job must run at 02:30 local in each site. On DST-change nights this time may not exist or may occur twice. Compute
the run instant (UTC) for Chicago on 2024-03-09/10/11 and 2024-11-02/03/04, running once at the first valid instant.

```python
from datetime import datetime, timedelta
import pytz
tz = pytz.timezone("America/Chicago")
for d in ("2024-03-09", "2024-03-10", "2024-03-11", "2024-11-02", "2024-11-03", "2024-11-04"):
    naive = datetime.fromisoformat(d).replace(hour=2, minute=30)
    try:
        local = tz.localize(naive, is_dst=None)
    except pytz.NonExistentTimeError:
        local = tz.localize(naive + timedelta(hours=1), is_dst=True)
    except pytz.AmbiguousTimeError:
        local = tz.localize(naive, is_dst=True)  # first occurrence
    print(d, local.strftime("%H:%M %Z"), local.astimezone(pytz.utc).strftime("%H:%M UTC"))
```

Output:

```text
2024-03-09 02:30 CST 08:30 UTC
2024-03-10 03:30 CDT 08:30 UTC
2024-03-11 02:30 CDT 07:30 UTC
2024-11-02 02:30 CDT 07:30 UTC
2024-11-03 02:30 CST 08:30 UTC
2024-11-04 02:30 CST 08:30 UTC
```

### TZ-A15 · Timezone-aware dataclass

Create a frozen dataclass `Appointment(start_utc, site_tz, minutes)` that validates `start_utc` is aware and in UTC, with properties
`local_start`, `local_end` and `__str__` showing local times. Build two appointments.

```python
from dataclasses import dataclass
from datetime import datetime, timedelta
import pytz

@dataclass(frozen=True)
class Appointment:
    start_utc: datetime
    site_tz: str
    minutes: int

    def __post_init__(self):
        if self.start_utc.tzinfo is None or self.start_utc.utcoffset() != timedelta(0):
            raise ValueError("start_utc must be an aware UTC datetime")

    @property
    def local_start(self):
        return self.start_utc.astimezone(pytz.timezone(self.site_tz))

    @property
    def local_end(self):
        return self.local_start + timedelta(minutes=self.minutes)

    def __str__(self):
        return f"{self.local_start:%Y-%m-%d %H:%M}-{self.local_end:%H:%M} {self.local_start:%Z}"

print(Appointment(pytz.utc.localize(datetime(2024, 3, 4, 15)), "America/Chicago", 30))
try:
    Appointment(datetime(2024, 3, 4, 15), "America/Chicago", 30)
except ValueError as e:
    print(e)
```

Output:

```text
2024-03-04 09:00-09:30 CST
start_utc must be an aware UTC datetime
```

## Expert

### TZ-E01 · Creating a date at a time zone (DST gaps and overlaps)

Daylight saving time creates local times that **do not exist** (2024-03-10 02:30 in Chicago) and times that happen
**twice** (2024-11-03 01:30). Write `localize_strict(naive, tz_name)` with pytz that raises
`pytz.NonExistentTimeError` / `pytz.AmbiguousTimeError` (`is_dst=None`), and `localize_safe(naive, tz_name)` that
shifts a non-existent time forward by the gap and picks the **first** (DST) occurrence of an ambiguous time. Show the
same with `zoneinfo` using `fold`.

Acceptance checks:

```python
import pytz
from datetime import datetime
gap, dup = datetime(2024, 3, 10, 2, 30), datetime(2024, 11, 3, 1, 30)
for naive, err in ((gap, pytz.NonExistentTimeError), (dup, pytz.AmbiguousTimeError)):
    try:
        localize_strict(naive, "America/Chicago"); raise AssertionError
    except err:
        pass
assert localize_safe(gap, "America/Chicago").isoformat() == "2024-03-10T03:30:00-05:00"
assert localize_safe(dup, "America/Chicago").isoformat() == "2024-11-03T01:30:00-05:00"
assert zone_both(dup, "America/Chicago") == ("-05:00", "-06:00")
```

```python
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
import pytz

def localize_strict(naive, tz_name):
    return pytz.timezone(tz_name).localize(naive, is_dst=None)

def localize_safe(naive, tz_name):
    tz = pytz.timezone(tz_name)
    try:
        return tz.localize(naive, is_dst=None)
    except pytz.NonExistentTimeError:
        before = tz.localize(naive - timedelta(hours=1), is_dst=False)
        gap = tz.normalize(before + timedelta(hours=1)).utcoffset() - before.utcoffset()
        return tz.localize(naive + gap, is_dst=True)
    except pytz.AmbiguousTimeError:
        return tz.localize(naive, is_dst=True)  # first occurrence (still daylight time)

def zone_both(naive, tz_name):
    z = ZoneInfo(tz_name)
    first, second = naive.replace(tzinfo=z, fold=0), naive.replace(tzinfo=z, fold=1)
    fmt = lambda d: d.isoformat()[-6:]  # noqa: E731
    return fmt(first), fmt(second)

gap, dup = datetime(2024, 3, 10, 2, 30), datetime(2024, 11, 3, 1, 30)
for naive, err in ((gap, pytz.NonExistentTimeError), (dup, pytz.AmbiguousTimeError)):
    try:
        localize_strict(naive, "America/Chicago")
        raise AssertionError
    except err as e:
        print(type(e).__name__, e)
print(localize_safe(gap, "America/Chicago"), localize_safe(dup, "America/Chicago"))
assert localize_safe(gap, "America/Chicago").isoformat() == "2024-03-10T03:30:00-05:00"
assert localize_safe(dup, "America/Chicago").isoformat() == "2024-11-03T01:30:00-05:00"
assert zone_both(dup, "America/Chicago") == ("-05:00", "-06:00")
```

Output:

```text
NonExistentTimeError 2024-03-10 02:30:00
AmbiguousTimeError 2024-11-03 01:30:00
2024-03-10 03:30:00-05:00 2024-11-03 01:30:00-05:00
```

### TZ-E02 · Converting a time zone to another (shift handover across sites)

AmeriMed sites are in `America/New_York` (NY, FL), `America/Chicago` (TX, IL) and `America/Los_Angeles` (CA). A
telehealth doctor in New York covers every site from 07:00 to 19:00 **New York time**. For a given date, write
`coverage(date)` returning, per site time zone, the local start and end times of that shift as `"HH:MM"` strings and
the UTC offsets. Then check which ENCOUNTERS dates (treat each encounter as 10:00 local time at the **patient's state**
zone) fall inside that doctor's shift with `inside_shift(encounter)`.

Acceptance checks:

```python
from datetime import date
from amerimed import ENCOUNTERS
c = coverage(date(2024, 3, 7))
assert c["America/Chicago"] == ("06:00", "18:00", "-06:00")
assert c["America/Los_Angeles"] == ("04:00", "16:00", "-08:00")
c2 = coverage(date(2024, 3, 11))
assert c2["America/New_York"] == ("07:00", "19:00", "-04:00")
assert all(inside_shift(e) for e in ENCOUNTERS)
```

```python
from datetime import date, datetime, time
from zoneinfo import ZoneInfo
from amerimed import ENCOUNTERS, PATIENTS

STATE_TZ = {"NY": "America/New_York", "FL": "America/New_York", "TX": "America/Chicago",
            "IL": "America/Chicago", "CA": "America/Los_Angeles"}
NY = ZoneInfo("America/New_York")

def coverage(day):
    start = datetime.combine(day, time(7), NY)
    end = datetime.combine(day, time(19), NY)
    out = {}
    for tz_name in sorted(set(STATE_TZ.values())):
        z = ZoneInfo(tz_name)
        s, e = start.astimezone(z), end.astimezone(z)
        out[tz_name] = (s.strftime("%H:%M"), e.strftime("%H:%M"), s.isoformat()[-6:])
    return out

state = {p["patient_id"]: p["state"] for p in PATIENTS}

def inside_shift(enc):
    z = ZoneInfo(STATE_TZ[state[enc["patient_id"]]])
    local = datetime.combine(date.fromisoformat(enc["date"]), time(10), z)
    day = date.fromisoformat(enc["date"])
    return datetime.combine(day, time(7), NY) <= local <= datetime.combine(day, time(19), NY)

for k, v in coverage(date(2024, 3, 7)).items():
    print(k, v)
c = coverage(date(2024, 3, 7))
assert c["America/Chicago"] == ("06:00", "18:00", "-06:00")
assert c["America/Los_Angeles"] == ("04:00", "16:00", "-08:00")
c2 = coverage(date(2024, 3, 11))
assert c2["America/New_York"] == ("07:00", "19:00", "-04:00")
assert all(inside_shift(e) for e in ENCOUNTERS)
```

Output:

```text
America/Chicago ('06:00', '18:00', '-06:00')
America/Los_Angeles ('04:00', '16:00', '-08:00')
America/New_York ('07:00', '19:00', '-05:00')
```

### TZ-E03 · pytz pitfalls (never pass a pytz zone to the datetime constructor)

`datetime(2024, 1, 5, 9, 0, tzinfo=pytz.timezone("America/Chicago"))` gives the strange offset `-05:51` (Local Mean
Time from the 1800s). Demonstrate the bug, then show the three correct ways: `tz.localize(naive)`, zoneinfo in the
constructor, and building from UTC with `astimezone`. Also show that adding `timedelta(days=1)` across a DST change to a
pytz-aware datetime needs `tz.normalize`, while zoneinfo datetimes do wall-clock arithmetic.

Acceptance checks:

```python
r = pitfalls()
assert r["bug_offset"] == "-05:51"
assert r["localize"] == r["zoneinfo"] == r["from_utc"] == "2024-01-05T09:00:00-06:00"
assert r["pytz_plus_day_raw"] == "2024-03-10T09:00:00-06:00"
assert r["pytz_plus_day_normalized"] == "2024-03-10T10:00:00-05:00"
assert r["zoneinfo_plus_day"] == "2024-03-10T09:00:00-05:00"
```

```python
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo
import pytz

def pitfalls():
    tz = pytz.timezone("America/Chicago")
    bug = datetime(2024, 1, 5, 9, 0, tzinfo=tz)
    localize = tz.localize(datetime(2024, 1, 5, 9, 0))
    zi = datetime(2024, 1, 5, 9, 0, tzinfo=ZoneInfo("America/Chicago"))
    from_utc = datetime(2024, 1, 5, 15, 0, tzinfo=timezone.utc).astimezone(tz)
    before_dst = tz.localize(datetime(2024, 3, 9, 9, 0))
    raw = before_dst + timedelta(days=1)  # keeps the old -06:00 offset: wrong
    zi_before = datetime(2024, 3, 9, 9, 0, tzinfo=ZoneInfo("America/Chicago"))
    return {"bug_offset": bug.isoformat()[-6:], "localize": localize.isoformat(), "zoneinfo": zi.isoformat(),
            "from_utc": from_utc.isoformat(), "pytz_plus_day_raw": raw.isoformat(),
            "pytz_plus_day_normalized": tz.normalize(raw).isoformat(),
            "zoneinfo_plus_day": (zi_before + timedelta(days=1)).isoformat()}

r = pitfalls()
for k, v in r.items():
    print(f"{k:26} {v}")
assert r["bug_offset"] == "-05:51"
assert r["localize"] == r["zoneinfo"] == r["from_utc"] == "2024-01-05T09:00:00-06:00"
assert r["pytz_plus_day_raw"] == "2024-03-10T09:00:00-06:00"
assert r["pytz_plus_day_normalized"] == "2024-03-10T10:00:00-05:00"
assert r["zoneinfo_plus_day"] == "2024-03-10T09:00:00-05:00"
```

Output:

```text
bug_offset                 -05:51
localize                   2024-01-05T09:00:00-06:00
zoneinfo                   2024-01-05T09:00:00-06:00
from_utc                   2024-01-05T09:00:00-06:00
pytz_plus_day_raw          2024-03-10T09:00:00-06:00
pytz_plus_day_normalized   2024-03-10T10:00:00-05:00
zoneinfo_plus_day          2024-03-10T09:00:00-05:00
```

### TZ-E04 · Storing and comparing aware datetimes (UTC in, local out)

Medication administration times are recorded at different sites. Store every event in UTC (aware), sort them, and
detect **dose interval violations**: Warfarin doses for one patient must be at least 22 hours apart. The events arrive
as local strings with a site zone; one crosses the DST change. Write `to_utc(local_str, tz_name)` and
`violations(events, min_hours)` that returns `(event_a, event_b, hours_apart)` for each violation, reporting local
times back in the site zone.

Acceptance checks:

```python
events = [("2024-03-09 08:00", "America/Chicago"), ("2024-03-10 07:30", "America/Chicago"),
          ("2024-03-11 06:00", "America/New_York"), ("2024-03-12 06:00", "America/Chicago")]
v = violations(events, 22)
assert v == [("2024-03-10 07:30 CDT", "2024-03-11 06:00 EDT", 21.5)]
assert to_utc("2024-03-10 07:30", "America/Chicago").isoformat() == "2024-03-10T12:30:00+00:00"
```

```python
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

def to_utc(local_str, tz_name):
    naive = datetime.strptime(local_str, "%Y-%m-%d %H:%M")
    return naive.replace(tzinfo=ZoneInfo(tz_name)).astimezone(timezone.utc)

def violations(events, min_hours):
    stamped = sorted((to_utc(s, z), z) for s, z in events)
    out = []
    for (a, za), (b, zb) in zip(stamped, stamped[1:]):
        hours = (b - a).total_seconds() / 3600
        if hours < min_hours:
            fmt = lambda t, z: t.astimezone(ZoneInfo(z)).strftime("%Y-%m-%d %H:%M %Z")  # noqa: E731
            out.append((fmt(a, za), fmt(b, zb), round(hours, 2)))
    return out

events = [("2024-03-09 08:00", "America/Chicago"), ("2024-03-10 07:30", "America/Chicago"),
          ("2024-03-11 06:00", "America/New_York"), ("2024-03-12 06:00", "America/Chicago")]
v = violations(events, 22)
print(v)
assert v == [("2024-03-10 07:30 CDT", "2024-03-11 06:00 EDT", 21.5)]
assert to_utc("2024-03-10 07:30", "America/Chicago").isoformat() == "2024-03-10T12:30:00+00:00"
```

Output:

```text
[('2024-03-10 07:30 CDT', '2024-03-11 06:00 EDT', 21.5)]
```

### TZ-E05 · Converting time zones (daily cut-off reports)

Each site's "day" runs midnight to midnight **local** time, but the database stores UTC. Write
`utc_window(day, tz_name)` returning the UTC start and end for that local day (the end is the next local midnight, so
DST days are 23 or 25 hours long), `hours(window)`, and `bucket(utc_events, tz_name)` that groups UTC timestamps into local dates.
Check the window lengths for Chicago on 2024-03-10 and 2024-11-03.

Acceptance checks:

```python
from datetime import date, datetime, timezone
s, e = utc_window(date(2024, 3, 10), "America/Chicago")
assert (s.isoformat(), e.isoformat()) == ("2024-03-10T06:00:00+00:00", "2024-03-11T05:00:00+00:00")
assert hours(utc_window(date(2024, 3, 10), "America/Chicago")) == 23
assert hours(utc_window(date(2024, 11, 3), "America/Chicago")) == 25
ev = [datetime(2024, 3, 10, 5, 59, tzinfo=timezone.utc), datetime(2024, 3, 10, 6, 0, tzinfo=timezone.utc),
      datetime(2024, 3, 11, 4, 59, tzinfo=timezone.utc)]
assert bucket(ev, "America/Chicago") == {"2024-03-09": 1, "2024-03-10": 2}
```

```python
from collections import Counter
from datetime import date, datetime, time, timedelta, timezone
from zoneinfo import ZoneInfo

def utc_window(day, tz_name):
    z = ZoneInfo(tz_name)
    start = datetime.combine(day, time(0), z)
    end = datetime.combine(day + timedelta(days=1), time(0), z)
    return start.astimezone(timezone.utc), end.astimezone(timezone.utc)

def hours(window):
    return (window[1] - window[0]).total_seconds() / 3600

def bucket(utc_events, tz_name):
    z = ZoneInfo(tz_name)
    return dict(Counter(t.astimezone(z).date().isoformat() for t in utc_events))

s, e = utc_window(date(2024, 3, 10), "America/Chicago")
print(s, e, hours((s, e)), hours(utc_window(date(2024, 11, 3), "America/Chicago")))
assert (s.isoformat(), e.isoformat()) == ("2024-03-10T06:00:00+00:00", "2024-03-11T05:00:00+00:00")
assert hours(utc_window(date(2024, 3, 10), "America/Chicago")) == 23
assert hours(utc_window(date(2024, 11, 3), "America/Chicago")) == 25
ev = [datetime(2024, 3, 10, 5, 59, tzinfo=timezone.utc), datetime(2024, 3, 10, 6, 0, tzinfo=timezone.utc),
      datetime(2024, 3, 11, 4, 59, tzinfo=timezone.utc)]
assert bucket(ev, "America/Chicago") == {"2024-03-09": 1, "2024-03-10": 2}
```

Output:

```text
2024-03-10 06:00:00+00:00 2024-03-11 05:00:00+00:00 23.0 25.0
```
