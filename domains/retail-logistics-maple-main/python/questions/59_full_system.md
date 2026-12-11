# 59 · Full Source System (all 16 tables)

[All topics](README.md) · [Practice data](FULL_DATA_GUIDE.md)

These questions use the whole Maple & Main Distribution source system: customers with their addresses, carriers with their vehicles, drivers and rate cards, the pickup stations and sorting hubs, shipments with packages, tracking scans, routes, doorstep attempts, carrier invoices, claims, ratings and the shipment status history, about 4,200 rows. You join tables through dict indexes, work with timestamps, rate packages against a rate card, audit business rules and build report-ready outputs. Use only the standard library.

Rules the data follows (the questions rely on them):

- `shipment_category` A = standard, B = express, C = freight. `declared_packages` equals the package rows.
- Closed shipments are delivered, Open in transit, Pending picked up and waiting for linehaul.
- TRACKING_EVENTS is append-only: one PickedUp, InTransit and Delivered scan per package at most; scans join to HUBS by `location_name` = `hub_name` (except "Recipient address").
- A package is late when the date of its Delivered scan is after `promised_date`.
- The rated cost of a package is `base_charge + per_kg_charge * weight_kg` from its carrier's rate band (`weight_from_kg` inclusive, `weight_to_kg` exclusive).
- Carrier invoices bill the Closed shipments of the ship month at their `freight_charge`.

Put [maplemain_distribution_full.py](maplemain_distribution_full.py) in the same folder as your answer file and start with `from maplemain_distribution_full import *`. The [full data guide](FULL_DATA_GUIDE.md) lists every table, column and join.

## Beginner

### FULL-B01 · Exploring the tables

Import the module and print every table name with its row count, largest first, and the total. Use
`vars(maplemain_distribution_full)` and keep only the upper-case names that hold a list.

### FULL-B02 · Lookups by key

Build `carrier_by_code` from CARRIERS and index VEHICLES and DRIVERS by `carrier_id` (dict of lists). Print for
`CR-0001`, `CR-0025` and `CR-0050` the name, service level, vehicle types with capacity and the number of drivers.

### FULL-B03 · Counting

Count SHIPMENTS per `status` with `collections.Counter`, then per (`status`, `shipment_category`).

### FULL-B04 · Code lookups

Translate `shipment_category` with `CATEGORY = {"A": "Standard", "B": "Express", "C": "Freight"}` and print per
category the shipments, packages and freight.

### FULL-B05 · Dates

Count the shipments per month of `ship_date`, printed as `January 2024`, ... (`strftime("%B %Y")`), with the freight.

### FULL-B06 · Sets

Build the set of cities with a pickup station and the set with a sorting hub. Print how many cities have both, and
the cities that have only one of the two.

### FULL-B07 · Grouping

Count HUBS per `region` and, within each region, per `hub_type`. Print one line per region.

### FULL-B08 · Booleans

From CUSTOMER_ADDRESSES: addresses, primary ones (`sum()` of the booleans), customers with a Billing address, and the
customers whose Billing state differs from their Delivery state.

### FULL-B09 · Text output

Print the DELIVERY_RATINGS distribution: rating, comment, count, share in percent and a bar of `#`, from 5 down.

### FULL-B10 · Joining two tables

Freight per carrier service level: join SHIPMENTS to CARRIERS through a dict and print shipments and freight per
level.

### FULL-B11 · Reading records

Print the claims of type Lost: claim date, status, amount, tracking number and shipment reference (through
SHIPMENT_PACKAGES and SHIPMENTS), oldest first.

### FULL-B12 · Strings

`tracking_number` looks like `TRK24000000000001` and `scan_reference` like `SCN-0000000001`. Check that every
tracking number starts with `TRK24`, has 17 characters and is unique, and that the scan references are unique.

### FULL-B13 · Filtering

List the packages heavier than 85 kg with tracking number, weight, shipment reference and category, heaviest first.

### FULL-B14 · Counting distinct values

Per driver hire year: drivers and the number of distinct carriers they work for (a set per year).

### FULL-B15 · One-to-one joins

SHIPMENT_DESTINATIONS has one row per shipment. Count the shipments per origin hub and print the five busiest
pickup stations with their region.

## Intermediate

### FULL-I01 · Reconciling

Check that every shipment's `declared_packages` equals its rows in SHIPMENT_PACKAGES. Print per status the
shipments, declared, rows and mismatches.

### FULL-I02 · Latest record per key

TRACKING_EVENTS is append-only. Keep the latest scan of every package in a dict (replace when `scan_time` is later),
then count packages per shipment status and latest scan.

### FULL-I03 · Date comparisons

For delivered packages: per category, delivered, late (Delivered scan date after `promised_date`) and the late share.
Pivot the scans into `{package_id: {status: scan_time}}` first.

### FULL-I04 · Timestamps

Per category, the average, shortest and longest hours from the PickedUp scan to the Delivered scan
(`datetime.fromisoformat`, then `(b - a).total_seconds() / 3600`).

### FULL-I05 · Lookups in ranges

Write `rated_cost(carrier_id, weight)` that finds the carrier's rate band with `weight_from_kg <= weight <
weight_to_kg` and returns `base_charge + per_kg_charge * weight`. Rate every package and print per category the
freight, the rated cost and the markup (freight / rated cost).

### FULL-I06 · Rebuilding totals

Rebuild the carrier invoices from the Closed shipments (count and freight per carrier and ship month, a dict with a
tuple key) and compare with CARRIER_INVOICES. Print the invoices checked, the mismatches and the months billed.

### FULL-I07 · Pairing records

Pair every failed DELIVERY_ATTEMPTS row with the Delivered attempt of the same package (a dict by package). Per failed
outcome: attempts, those redelivered the next day and those redelivered by the same driver.

### FULL-I08 · Chains of lookups

Per carrier with claims: claims, amount claimed and approved. Follow PACKAGE_CLAIMS → SHIPMENT_PACKAGES → SHIPMENTS →
CARRIERS and print the five with the most claimed.

### FULL-I09 · Comparing two keys

Compare the region of the origin pickup station with the customer's region. Per customer region: shipments, those
picked up in the same region and the share.

### FULL-I10 · Averages per group

Per category: rated shipments, the average rating and the 1- and 2-star ratings.

### FULL-I11 · Bucketing

Bucket the customers by number of shipments: `0`, `1`, `2-3`, `4+`, with a `bucket(n)` function. Print per bucket the
customers and their freight.

### FULL-I12 · Set differences

Which drivers never made a delivery attempt? Use a set difference, then print how many per carrier service level and
the earliest hire date among them.

### FULL-I13 · Most common

Count the attempts per driver with `Counter` and print the ten drivers with the most attempts (`most_common`), with
their carrier and how many of their attempts failed.

### FULL-I14 · Status history

Pivot SHIPMENT_STATUS_HISTORY into `{shipment_id: {status: changed_at}}` and print, for Closed shipments, the average
hours Pending → Open and Open → Closed per category.

### FULL-I15 · Joining on names

Join the InTransit scans to HUBS by name (`location_name` = `hub_name`). Per sorting hub: scans and distinct
shipments; print the five busiest and the scans that match no hub.

## Advanced

### FULL-A01 · Auditing rules

Lost claims are only allowed on packages with no Delivered scan, Late claims only on packages delivered after the
promised date. Check every claim and print per type the claims, the undelivered and late packages among them and the
claims that break the rule.

### FULL-A02 · Top N per group

Rank the carriers inside their service level by on-time share of delivered packages (ties: more packages first),
only carriers with at least 5 delivered packages, and print the top two of each level.

### FULL-A03 · Running totals

Per ship month: freight of Closed and Open shipments, the running total with `itertools.accumulate` and the change
from the previous month (None for the first).

### FULL-A04 · Pairs in sequence

Sort each customer's shipments by date and use `itertools.pairwise` for the days between consecutive shipments. Per
region: customers with a repeat shipment, average, shortest and longest gap.

### FULL-A05 · Sets for completeness

For every package build the set of its scan statuses. Per shipment status: packages and how many have each scan.
Then check the rule: Pending packages have only `{"PickedUp"}`, Open ones no Delivered scan, Closed ones all three.

### FULL-A06 · Bucketing with bisect

For delivered packages, count the days late (0 when on time) and bucket them with `bisect.bisect_right([1, 2, 3],
days)` into `On time`, `1 day`, `2 days`, `3+ days`, per category.

### FULL-A07 · Comparing groups

Mark each rated shipment by whether any package had a failed attempt and whether any package was late. Per
combination: ratings and the average rating. Build the two sets of shipment ids first.

### FULL-A08 · Pivot by month

Pivot the late share of delivered packages by month of the Delivered scan (rows) and category (columns). Print `-`
where a category had no delivery that month.

### FULL-A09 · Statistics

Rate every shipment (sum of its packages' rated cost) and compute its markup (freight / rated cost). With
`statistics.mean` and `statistics.stdev` per category, list the Standard and Express shipments more than two
standard deviations above their category mean.

### FULL-A10 · Comparing amounts

Compare every claim with the `freight_charge` of its shipment. Per claim type: claims, amount claimed, claims larger
than the freight, and the largest claim-to-freight ratio.

### FULL-A11 · Splitting into quartiles

Rank the customers with shipments by freight and split them into four groups like SQL's `NTILE(4)`. Per quartile:
customers, freight, share of all freight and average shipments.

### FULL-A12 · Recursion

Write a recursive `calendar(start, end)` that returns the list of days from `start` to `end` (one day, then the rest).
Use it for 2024 (raise the recursion limit with `sys.setrecursionlimit`) and print per month the days without a
Delivered scan and the busiest day.

### FULL-A13 · Weekdays

For delivered packages, find whether `promised_date` falls on a weekend (`date.weekday() >= 5`). Per category and
weekend/weekday promise: packages and the late share.

### FULL-A14 · Dataclasses

Define a `@dataclass Package` with `tracking`, `category`, `weight`, `promised` (date), `delivered` (date or None)
and `claims` (list), and the properties `late` and `days_late`. Build one per package and print the late packages that
also have a claim, and the share of late packages with a claim against on-time ones.

### FULL-A15 · Nested JSON

Write `shipment_document(shipment_id)` returning one shipment as a nested dict: reference, category, status, customer,
carrier, `route` (origin hub, delivery city and state), and `packages` with their `scans` (status, time, location),
`attempts` and `claims`, plus the `rating`. Dump the shipment with the most scans (ties: lowest id) to
`shipment.json`, load it back and check that every package has a PickedUp scan.

## Expert

Expert questions are job-ready challenges: each one combines several ideas, has traps in the data and ends with **acceptance checks**. Paste the checks under your answer and run it: if every `assert` passes, your answer is correct.

### FULL-E01 · Reporting layer: a shipment fact table

Build `shipment_facts()` returning **one dict per shipment** with: `shipment_id`, `reference`, `ship_date`,
`category`, `status`, `customer`, `customer_region`, `carrier`, `service_level`, `origin_hub`, `delivery_state`,
`packages`, `weight_kg`, `freight`, `rated_cost` (rounded to cents), `late_packages`, `failed_attempts`, `claims`,
`approved_claims`, `rating` and `transit_hours` (first pickup to last delivery; None until every package is
delivered). Build each lookup once, write it to `shipment_facts.csv` and print per category the shipments, freight,
rated cost, margin (freight − rated cost − approved claims), late packages and average rating.

Acceptance checks:

```python
rows = shipment_facts()
assert len(rows) == 240
assert round(sum(r["freight"] for r in rows), 2) == 25217.41
assert sum(r["late_packages"] for r in rows) == 100 and sum(r["failed_attempts"] for r in rows) == 40
assert round(sum(r["approved_claims"] for r in rows), 2) == 4452.96
assert sum(r["transit_hours"] is not None for r in rows) == 204
```

### FULL-E02 · Carrier scorecard

Write `carrier_scorecard()` returning one dict per carrier with at least 5 delivered packages: `carrier`, `level`,
`shipments`, `freight`, `delivered`, `on_time_pct`, `failed_attempt_pct` (of all its drivers' attempts),
`claims_approved`, `avg_rating` (None when unrated), `active_drivers`, `drivers` and `score = on_time_pct − 2 ×
failed_attempt_pct − claims_approved / 50`. Print the ten lowest scores.

Acceptance checks:

```python
cards = carrier_scorecard()
worst = sorted(cards, key=lambda c: (c["score"], c["carrier"]))
assert worst[0]["carrier"] == "Juniper Hill Freight Lines" and round(worst[0]["score"], 2) == -24.45
assert all(c["delivered"] >= 5 for c in cards)
assert sum(c["drivers"] for c in cards) <= len(DRIVERS)
```

### FULL-E03 · Customer 360 export

Build `customer_360()` with **one row per customer** (all 100): `code`, `name`, `region`, `delivery_state`,
`has_billing`, `shipments`, `packages`, `freight`, `open_shipments` (Open or Pending), `delivered_packages`,
`late_packages`, `claims`, `claimed`, `ratings`, `avg_rating`, `first_shipment` and `last_shipment`. Write it to
`customer_360.csv`, read it back and print per region the customers, those without shipments, the freight and the
late share.

Acceptance checks:

```python
rows = customer_360()
assert len(rows) == 100 and sum(r["shipments"] == 0 for r in rows) == 12
assert sum(r["packages"] for r in rows) == len(SHIPMENT_PACKAGES)
assert sum(r["late_packages"] for r in rows) == 100 and sum(r["claims"] for r in rows) == 30
```

### FULL-E04 · Hub scorecard with flags

Build `hub_scorecard()` with one dict per hub (all 50): `hub`, `type`, `region`, `pickups`, `sort_scans`,
`packages_through` (distinct packages scanned there), `late_through` (of those, packages delivered late),
`late_pct` (None when none delivered), `claims` (claims on packages scanned there) and `flag` from `flag(h)`:
`Review` when at least 10 delivered packages went through it and 35% or more were late, else `OK`. Print the flagged
hubs, highest late share first.

Acceptance checks:

```python
cards = hub_scorecard()
flagged = sorted((h for h in cards if h["flag"] == "Review"), key=lambda h: (-h["late_pct"], h["hub"]))
assert len(cards) == 50 and len(flagged) == 14
assert flagged[0]["hub"] == "Chicago pickup station" and round(flagged[0]["late_pct"], 1) == 46.7
assert sum(h["pickups"] for h in cards) == len(SHIPMENT_PACKAGES)
```

### FULL-E05 · Carrier bills against the rate card

The carriers bill the Closed shipments at their `freight_charge`. Write `billing_gap()` returning one dict per month
(the union of invoice, ship and claim months) with `billed` (CARRIER_INVOICES), `rated_cost` (rated cost of the Closed
shipments shipped that month), `claims_paid` (approved claims by claim month), `gap` (billed − rated − claims paid)
and the running gap. Use `Decimal` and print it as a table.

Acceptance checks:

```python
rows = billing_gap()
assert len(rows) == 13 and rows[0]["month"] == "2024-01"
assert sum(r["billed"] for r in rows) == Decimal("21851.16")
assert round(rows[-1]["running_gap"], 2) == Decimal("8581.50")
```
