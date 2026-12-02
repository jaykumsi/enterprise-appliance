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
