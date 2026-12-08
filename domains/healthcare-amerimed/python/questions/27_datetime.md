# 27 · datetime Module

[All topics](README.md) · [Practice data](DATA_GUIDE.md) · Study material: [python-libraries/datetime](https://github.com/tinitiateprime/python/tree/main/python-libraries/datetime)

Subtopics: date objects, date comparison, date difference, strftime (formatting), strptime (parsing) and timedelta.

Put `amerimed.py` in the same folder as your answer file and start with `from amerimed import *` whenever a question uses PATIENTS, ENCOUNTERS, CLAIMS or the other practice data.

## Beginner

### DT-B01 · Date objects

Create `date(2024, 1, 5)` and print its year, month, day and weekday name (`strftime("%A")`).

### DT-B02 · Date objects

Convert the ISO string `ENCOUNTERS[0]["date"]` to a `date` with `date.fromisoformat` and print its type.

### DT-B03 · Date objects

Create a `datetime` for a check-in at 2024-03-01 08:45 and print the date part and the time part separately.

### DT-B04 · Date comparison

Compare two encounter dates: is 2024-02-02 after 2024-01-05? Are they equal?

### DT-B05 · Date difference

How many days passed between encounter 1001 (2024-01-05) and 1004 (2024-02-02)?

### DT-B06 · timedelta

A prescription of 30 days starts on 2024-01-05. Print the end date using `timedelta(days=30)`.

### DT-B07 · timedelta

A follow-up is due 2 weeks after 2024-03-07. Print the follow-up date and its weekday.

### DT-B08 · strftime

Format `date(1984, 3, 12)` as `03/12/1984`, `12-Mar-1984` and `March 12, 1984`.

### DT-B09 · strptime

Parse `"03/12/1984"` with `datetime.strptime(..., "%m/%d/%Y")` and print the ISO date.

### DT-B10 · strptime

Parse the timestamp `"2024-03-01 08:45:30"` and print hour, minute and second.

### DT-B11 · Date objects

Print today's date type and use `date.today().year` to check it is at least 2024 (don't print the actual date so output is stable).

### DT-B12 · Date comparison

Find the earliest and latest encounter dates using `min`/`max` on `date` objects.

### DT-B13 · Date difference

Compute the age in days of Maria Lopez (dob 1984-03-12) on 2024-01-05.

### DT-B14 · timedelta

A nurse shift starts at 07:00 and lasts 12 hours 30 minutes. Print the end time using `datetime` + `timedelta`.

### DT-B15 · Date objects

Use `date.replace` to get the first day of the month for 2024-02-20, and check whether 2024 is a leap year with `calendar.isleap`.

## Intermediate

### DT-I01 · Age calculation

Write `age_on(dob, on)` that returns completed years (accounting for whether the birthday has passed). Print each patient's age on
2024-03-12.

### DT-I02 · Date difference

For each patient with 2+ encounters, print the gap in days between consecutive visits.

### DT-I03 · Date comparison

Filter encounters that happened in February 2024 using date comparison (`start <= d < end`).

### DT-I04 · timedelta

Compute the refill date for every prescription assuming it started on the patient's first encounter date (`date + days`). Print
`rx_id drug refill_date`.

### DT-I05 · strftime

Print a clinic schedule header for the week of 2024-03-04 with each day formatted as `Mon 03/04`.

### DT-I06 · strptime

Parse dates in several formats from different systems (`"2024-03-01"`, `"03/01/2024"`, `"01-Mar-2024"`, `"20240301"`) by trying a
list of formats. Raise ValueError for unknown formats.

### DT-I07 · timedelta

Compute the length of stay in hours and in days+hours for an admission from 2024-02-11 14:30 to 2024-02-15 09:15. Use
`total_seconds()`.

### DT-I08 · Date objects

Group encounters by ISO week number (`isocalendar().week`) and print the count per week.

### DT-I09 · Business days

Write `add_business_days(d, n)` that skips Saturdays and Sundays. Find the date 10 business days after 2024-03-07 (claim filing
deadline).

### DT-I10 · Month arithmetic

`timedelta` has no months. Write `add_months(d, n)` that keeps the day when possible and clamps to the month's last day (Jan 31 + 1
month = Feb 29 in 2024). Test several dates.

### DT-I11 · Date comparison

Find Open encounters older than 14 days as of 2024-03-25 (overdue for closing).

### DT-I12 · datetime.combine

Combine an appointment date and time strings into datetimes with `datetime.combine`, sort them and print `YYYY-MM-DD HH:MM`.

### DT-I13 · timedelta arithmetic

Average the time between consecutive encounters across all of ENCOUNTERS (sum of timedeltas / count) and print it in days.

### DT-I14 · calendar

Use the `calendar` module to print the March 2024 month calendar and count how many Mondays it has.

### DT-I15 · ISO formats

Convert datetimes to ISO 8601 strings with `isoformat(timespec="minutes")` and back with `datetime.fromisoformat`, including a
UTC offset.

## Advanced

### DT-A01 · Scheduling

Generate all 30-minute appointment slots for a provider for the week of 2024-03-04 (Mon-Fri, 09:00-12:00 and 13:00-16:00), remove
booked slots, and print the first 5 free slots and the count.

### DT-A02 · Overlap detection

Detect overlapping appointments for a provider: given `(start, minutes)` pairs, sort by start and report every overlapping pair with
the overlap in minutes.

### DT-A03 · Readmissions

Find 30-day readmissions: for each patient, an encounter (any type) within 30 days AFTER a previous Inpatient or Emergency
encounter counts as a readmission. Print the pairs and the days between.

### DT-A04 · Date ranges

Write `months_between(start, end)` yielding the first day of every month in a range, and build a month-by-month revenue table for
2024-01..2024-04 (months without encounters show 0).

### DT-A05 · Holidays

Compute US observed holidays for 2024 that affect the clinic: New Year's Day, Memorial Day (last Monday of May), Independence Day,
Labor Day (first Monday of September), Thanksgiving (fourth Thursday of November), Christmas. If a fixed holiday falls on Saturday it is
observed Friday, on Sunday observed Monday.

### DT-A06 · Parsing messy timestamps

Normalise messy device timestamps into `datetime`: `"2024-03-01T08:45:30Z"`, `"2024-03-01 08:45"`, `"1709282730"` (Unix seconds),
`"03/01/24 8:45 AM"`. Return UTC-aware datetimes where possible (assume naive = UTC).

### DT-A07 · Shift overlap

Compute how many hours of each nurse shift fall into the night differential window (19:00-07:00), including shifts that cross
midnight. Shifts: 07:00-19:00, 15:00-23:30, 19:00-07:00, 23:00-11:00.

### DT-A08 · Age bands

Compute each patient's exact age as years, months and days on 2024-06-01 (like `40y 2m 20d`), handling month-end borrow correctly.

### DT-A09 · Time bucketing

Bucket a list of ER arrival timestamps into 15-minute intervals (floor each time to the interval start) and print counts per bucket.

### DT-A10 · Due date engine

Build a rule-based due-date engine for preventive care: A1C every 90 days for diabetics (E11.9), BP check every 30 days for
hypertensives (I10), annual visit for everyone (365 days) — based on each patient's last relevant encounter. List items overdue as of
2024-06-01.

### DT-A11 · Performance and immutability

Show that `date`/`datetime` objects are immutable and hashable (use as dict keys and in sets), that `replace` returns new objects,
and benchmark parsing 50,000 ISO strings with `date.fromisoformat` vs `strptime` (print which is faster).

### DT-A12 · Recurring schedules

Generate the next 6 occurrences of a recurring dialysis schedule (Mon/Wed/Fri at 07:00) starting from 2024-03-06 10:00 (so the
Wednesday 07:00 slot that day has already passed).

### DT-A13 · Fiscal periods

AmeriMed's fiscal year starts October 1. Write `fiscal_period(d)` returning `("FY2024", "Q2")` style labels and label every encounter.

### DT-A14 · Durations formatting

Write `humanize(td)` that formats a timedelta as `"2d 3h 15m"` (omit zero parts, show `"0m"` for under a minute) and `"overdue
by ..."` for negative durations. Test several values.

### DT-A15 · Claims aging

Build an accounts-receivable aging report as of 2024-04-30: for every unpaid claim (Pending or Denied) bucket the days since the
encounter into 0-30, 31-60, 61-90, 90+ and total the billed amounts per bucket.

## Expert

Expert questions are job-ready challenges: each one combines several ideas, has traps in the data and ends with **acceptance checks**. Paste the checks under your answer and run it: if every `assert` passes, your answer is correct.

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
