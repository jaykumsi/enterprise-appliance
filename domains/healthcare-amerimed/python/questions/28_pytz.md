# 28 · Time Zones with pytz (and zoneinfo)

[All topics](README.md) · [Practice data](DATA_GUIDE.md) · Study material: [python-libraries/pytz](https://github.com/tinitiateprime/python/tree/main/python-libraries/pytz)

Subtopics: creating a date at a time zone (localize), converting a time zone to another (astimezone), plus the standard-library `zoneinfo` equivalent. AmeriMed has sites in Texas (America/Chicago), New York (America/New_York), California (America/Los_Angeles) and Florida (America/New_York).

Put `amerimed.py` in the same folder as your answer file and start with `from amerimed import *` whenever a question uses PATIENTS, ENCOUNTERS, CLAIMS or the other practice data.

Install first: `pip install pytz`

## Beginner

### TZ-B01 · Create date at a timezone

Use `pytz.timezone("America/Chicago").localize(...)` to create 2024-03-01 08:00 in Austin and print it with its UTC offset.

### TZ-B02 · Convert timezone

Convert the Austin 08:00 appointment to New York time with `astimezone`.

### TZ-B03 · Convert timezone

Convert the same appointment to UTC with `astimezone(pytz.utc)`.

### TZ-B04 · Create date at a timezone

Get the current time in UTC with `datetime.now(pytz.utc)` and print only its tzinfo name (so output is stable).

### TZ-B05 · Timezone names

Print how many timezones `pytz.all_timezones` has (more than 400?) and the US zones in `pytz.country_timezones["us"]` that start with
`America/C`.

### TZ-B06 · Naive vs aware

Show that `datetime(2024, 3, 1, 8)` is naive (`tzinfo is None`) and the localized one is aware.

### TZ-B07 · Site timezones

Map each patient state to a timezone (`TX`->Chicago, `NY`/`FL`->New_York, `CA`->Los_Angeles, `IL`->Chicago) and print each patient's
timezone.

### TZ-B08 · Convert timezone

A telehealth call is at 14:00 New York time on 2024-03-01. Print the time for the patient in Los Angeles.

### TZ-B09 · Formatting

Format a localized datetime as `2024-03-01 08:00 CST (-0600)` with `strftime("%Y-%m-%d %H:%M %Z (%z)")`.

### TZ-B10 · zoneinfo

Do the same Austin -> New York conversion with the standard library `zoneinfo.ZoneInfo` (no localize needed: pass `tzinfo=`).

### TZ-B11 · UTC storage

Store an appointment in UTC: localize 2024-03-01 08:00 Chicago, convert to UTC and print the ISO string you would save in a database.

### TZ-B12 · Convert timezone

Convert the UTC string `"2024-03-01T14:00:00+00:00"` back to Austin local time.

### TZ-B13 · Offsets

Print the UTC offset in hours for Chicago, New York and Los Angeles on 2024-01-15 noon.

### TZ-B14 · Unknown timezone

Catch `pytz.UnknownTimeZoneError` for a typo like `"America/Austin"`.

### TZ-B15 · Comparison

Show that two aware datetimes for the same instant in different zones compare equal (Austin 08:00 vs New York 09:00 on 2024-03-01).

## Intermediate

### TZ-I01 · localize vs replace

Show the classic pytz bug: `datetime(..., tzinfo=pytz.timezone("America/Chicago"))` uses LMT (-5:51) instead of CST. Compare with
`localize` and with `zoneinfo`.

### TZ-I02 · DST transitions

Daylight saving started on 2024-03-10 at 02:00 in Chicago. Show the offsets for 01:30 and 03:30 that day, and that 6 hours of wall clock
time between 00:00 and 06:00 is only 5 real hours.

### TZ-I03 · Non-existent times

02:30 on 2024-03-10 does not exist in Chicago. Use `localize(..., is_dst=None)` to raise `NonExistentTimeError` and handle it by
moving to 03:30.

### TZ-I04 · Ambiguous times

01:30 on 2024-11-03 happens twice in Chicago. Use `is_dst=None` to raise `AmbiguousTimeError`, then show both interpretations
(`is_dst=True/False`).

### TZ-I05 · normalize

Adding a timedelta across a DST change with pytz needs `tz.normalize()`. Add 2 hours to 2024-03-10 01:00 CST and show the result
before and after normalize.

### TZ-I06 · Scheduling across sites

A multi-site huddle is at 09:00 Chicago time on 2024-03-04. Print the local time for each AmeriMed site (Chicago, New York, Los
Angeles) and flag sites where it falls outside 08:00-17:00.

### TZ-I07 · Patient local times

Encounter dates in ENCOUNTERS are stored as UTC noon. Convert each to the patient's local date/time based on their state and print it.

### TZ-I08 · Day boundaries

A Los Angeles patient checks in at 22:30 on 2024-03-01. In UTC it is already the next day. Show both dates and explain in a comment
why "daily census" must use the site's local date.

### TZ-I09 · zoneinfo

Repeat the DST arithmetic with `zoneinfo`: add `timedelta(hours=24)` vs `timedelta(days=1)` to 2024-03-09 12:00 Chicago and compare
wall-clock results with an exact UTC-based calculation.

### TZ-I10 · Sorting across zones

Sort appointments given in different local zones by their real instant (convert to UTC), and print them in New York time.

### TZ-I11 · Fixed offsets

Parse an HL7-style timestamp with offset `"20240301084500-0600"` with `strptime("%Y%m%d%H%M%S%z")` and convert it to UTC and
New York.

### TZ-I12 · Business hours check

Write `is_open(utc_dt, site_tz)` that returns True when a UTC datetime falls within 08:00-18:00 local time on a weekday at the site.
Test 4 UTC times for the Los Angeles clinic.

### TZ-I13 · Duration across zones

A transfer leaves Los Angeles at 08:00 local and arrives in New York at 16:30 local on 2024-03-04. Compute the real travel time.

### TZ-I14 · Timestamps

Convert a Unix timestamp `1709301600` to aware datetimes in UTC and Chicago, and convert a Chicago-localized datetime back to a
timestamp.

### TZ-I15 · Naive input handling

Write `to_utc(naive_dt, site_tz)` that localizes a naive local datetime from a site system (handling DST gaps by shifting forward and
ambiguous times by choosing standard time) and returns UTC. Test normal, gap and ambiguous times.

## Advanced

### TZ-A01 · Shift hours with DST

Compute the real worked hours for night shifts 19:00-07:00 in Chicago starting 2024-03-09 (spring forward) and 2024-11-02 (fall back),
and a normal night. Payroll must pay real hours.

### TZ-A02 · Recurring appointments across DST

A patient has a weekly 09:00 Chicago appointment starting 2024-02-26 for 4 weeks. Generate occurrences correctly (always 09:00 local)
and show that naively adding 7×24h in UTC gives 10:00 after the DST change.

### TZ-A03 · pytz vs zoneinfo migration

Write a helper `make_aware(naive, tz_name, lib)` that works with both pytz (localize) and zoneinfo (replace + fold for ambiguous
times), and show both libraries agree on offsets for 5 tricky datetimes around 2024 DST changes.

### TZ-A04 · Reporting by local day

Count encounters per local calendar day for each site, given UTC timestamps that cross midnight in some zones. Show how counts differ
from naive UTC-day counting.

### TZ-A05 · Medication timing

A drug must be taken every 8 hours. A patient took the first dose at 2024-11-02 22:00 Chicago. Compute the next 4 doses as exact 8-hour
intervals (UTC math) and show their local times across the fall-back change.

### TZ-A06 · Validation

Validate a batch of appointment requests in local time for a site: reject times that don't exist (DST gap), warn on ambiguous times,
and accept the rest — returning the UTC instant for accepted ones.

### TZ-A07 · Overlap of local windows

Find the common working window (09:00-17:00 local) for staff in Los Angeles, Chicago and New York on 2024-03-04, expressed in UTC and
in each local time.

### TZ-A08 · Serialization

Serialize aware datetimes to JSON as ISO strings with offsets plus the IANA zone name (`{"utc": ..., "tz": ...}`) and deserialize them
back to the original local datetime. Explain why storing only an offset loses DST information.

### TZ-A09 · Time-zone aware age

A baby is born at 2024-03-01 23:30 in Los Angeles. Compute the birth date as recorded in Los Angeles vs New York vs UTC, and the age in
hours at 2024-03-02 12:00 New York time.

### TZ-A10 · Bulk conversion

Convert 100,000 UTC timestamps to Chicago local time with pytz and with zoneinfo; check results are identical and time both.

### TZ-A11 · SLA calculation

Lab results must be reviewed within 4 business hours (08:00-18:00 local, Mon-Fri) at the receiving site. Given a result arriving at a
UTC time, compute the local deadline. Test Friday 16:00 local in Chicago and Monday 07:00 local.

### TZ-A12 · Testing with fixed time

Make code that uses "now" testable: write `is_due(dose_time, now_fn)` comparing with `now_fn()`; test it with a fake clock returning
fixed aware datetimes before and after the due time.

### TZ-A13 · Historical offsets

Time zone rules change over time. Show Chicago's UTC offset on 1970-01-01, 2006-04-01 and 2024-04-01 (DST rules changed in 2007) and the
LMT offset pytz uses for 1880.

### TZ-A14 · Daily batch window

A nightly billing job must run at 02:30 local in each site. On DST-change nights this time may not exist or may occur twice. Compute
the run instant (UTC) for Chicago on 2024-03-09/10/11 and 2024-11-02/03/04, running once at the first valid instant.

### TZ-A15 · Timezone-aware dataclass

Create a frozen dataclass `Appointment(start_utc, site_tz, minutes)` that validates `start_utc` is aware and in UTC, with properties
`local_start`, `local_end` and `__str__` showing local times. Build two appointments.

## Expert

Expert questions are job-ready challenges: each one combines several ideas, has traps in the data and ends with **acceptance checks**. Paste the checks under your answer and run it: if every `assert` passes, your answer is correct.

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
