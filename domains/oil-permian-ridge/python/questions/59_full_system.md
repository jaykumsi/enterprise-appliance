# 59 · Full Source System (all 18 tables)

[All topics](README.md) · [Practice data](FULL_DATA_GUIDE.md)

These questions use the whole Permian Ridge Energy source system: origin sites with their details and storage capacity, carriers with their vehicles and drivers, the vehicle and driver of every shipment, products with specs and quarterly list prices, shipment lines, where each shipment was delivered, customers with their invoices and payments, the inventory snapshot of 1 January 2025, safety incidents and the shipment status history, about 3,400 rows. You join tables through dict indexes, parse dates, reconcile money and build report-ready outputs. Use only the standard library.

Rules the data follows (the questions rely on them):

- `shipment_type` A = contract delivery, B = spot delivery, C = terminal transfer. Transfers are delivered to another site (`destination_site_id`), contract and spot shipments to a customer.
- `shipment_value` is the sum of the lines (`quantity * price_per_unit`) and `unit_count` the sum of quantities (containers). Only Closed shipments are delivered.
- Each shipment gets the smallest vehicle of its carrier that holds its containers, and a driver of the same carrier.
- List prices change quarterly (`effective_date` 2024-01-01, 04-01, 07-01, 10-01); a line is compared with the list price **in effect on the ship date**. `PRODUCTS.price_per_unit` is today's price.
- Invoices are raised on delivery for customer shipments: `invoice_amount` = `shipment_value`, `due_date` = `invoice_date` + the customer's `payment_terms_days`. Paid: payments sum to the amount; PartiallyPaid: less; Unpaid: none.

Put [permian_full.py](permian_full.py) in the same folder as your answer file and start with `from permian_full import *`. The [full data guide](FULL_DATA_GUIDE.md) lists every table, column and join.

## Beginner

### FULL-B01 · Exploring the tables

Import the module and print every table name with its row count, largest first, and the total. Use
`vars(permian_full)` and keep only the upper-case names that hold a list.

### FULL-B02 · Lookups by key

Build `product_by_code` from PRODUCTS and `spec` from PRODUCT_SPECS (product_id -> row). Print the name, product line,
grade, pack size and current price of `LUBE-00001`, `LUBE-00025` and `LUBE-00050`.

### FULL-B03 · Counting

Count SHIPMENTS per `status` with `collections.Counter`, then per (`status`, `shipment_type`) pair.

### FULL-B04 · Code lookups

Translate `shipment_type` with `TYPE = {"A": "Contract", "B": "Spot", "C": "Transfer"}` and print, per type name,
the shipments, containers and value.

### FULL-B05 · Dates

Count the shipments per month of `ship_date` and print each month as `Jan 2024`, ... with `datetime.strptime` and
`strftime("%b %Y")`, in calendar order.

### FULL-B06 · One-to-one joins

SITE_DETAILS has one row per site. Join it to SITES with a dict and print, per (`region`, `site_type`), the sites and
total storage capacity.

### FULL-B07 · Grouping

Per `vehicle_type` in VEHICLES: vehicles, capacity and the average `model_year` (one decimal). Then check that every
carrier has exactly one vehicle of each type.

### FULL-B08 · Booleans

For DRIVERS, print per `license_class` the drivers and the share with `hazmat_endorsed` in percent (one decimal).
`sum()` over booleans counts the True values.

### FULL-B09 · Text output

Print a bar chart of SAFETY_INCIDENTS per `category`: the category, the count, the lost work days and one `*` per
incident, most incidents first.

### FULL-B10 · Money

Per `invoice_status` in INVOICES: invoices and amount, then the total invoiced. Round only when printing.

### FULL-B11 · Min and max

Per `payment_method` in INVOICE_PAYMENTS: payments, total, smallest and largest payment.

### FULL-B12 · Strings

`invoice_number` looks like `INV-2024-00001` and `shipment_reference` like `OIL-20240101-00001`. Check that the
invoice number's sequence equals `invoice_id` and that the reference's date part equals `ship_date`. Print the rows
checked and the mismatches of each.

### FULL-B13 · Filtering

List the CARRIERS whose `active` flag is False, with their code, and count their vehicles and drivers.

### FULL-B14 · Sets

From PRODUCT_SPECS: per `product_line`, the set of grades and the set of pack sizes (sorted).

### FULL-B15 · Summing by key

From SITE_INVENTORY (snapshot of 2025-01-01): containers on hand per site; print the five sites with the most, with
their names, and the grand total.

## Intermediate

### FULL-I01 · Reconciling headers and lines

Check that every shipment's `shipment_value` equals the sum of its lines (to the cent) and `unit_count` the sum of
quantities. Print the shipments checked and the mismatches of each kind.

### FULL-I02 · Joining through indexes

Per `product_line`: containers shipped, litres (`quantity * pack_size_litres`) and value, most litres first.

### FULL-I03 · Set differences

Which carriers carried nothing in 2024? Use a set difference between all carrier ids and those in SHIPMENTS, and
print each with its `active` flag.

### FULL-I04 · Business rules

Check SHIPMENT_DELIVERIES against the rules: transfers (C) go to a site, contract and spot shipments to a customer;
exactly one of `customer_id` and `destination_site_id` is set; only Closed shipments have `delivered_at`. Print the
deliveries checked and the breaks of each rule.

### FULL-I05 · Datetimes

For delivered shipments, compute per type the average, shortest and longest hours from `dispatched_at` to
`delivered_at` with `datetime.fromisoformat`.

### FULL-I06 · Top N

The five customers with the highest invoiced amount: name, industry, credit limit, invoices and amount.

### FULL-I07 · Aggregate before you join

Per `invoice_status`: invoices, invoiced, paid (sum INVOICE_PAYMENTS per invoice **first**) and the open balance.

### FULL-I08 · Ratios

Join SHIPMENT_ASSIGNMENTS to VEHICLES and SHIPMENTS. Per `vehicle_type`: shipments, average containers and average
fill rate (`unit_count / capacity_containers`) in percent.

### FULL-I09 · Formatting names

The five drivers with the most shipments: `First Last`, carrier, licence class and shipments. Break ties by name.

### FULL-I10 · Including zeros

Per `site_type`: sites, sites with incidents, incidents, lost days and incidents per site. Start from SITE_DETAILS so
sites without incidents still count.

### FULL-I11 · Status history

Pivot SHIPMENT_STATUS_HISTORY into `{shipment_id: {status: changed_at}}` and, for Closed shipments, print per type the
average hours Pending → Open and Open → Closed.

### FULL-I12 · Counting pairs

For terminal transfers, count the flows per (origin region, destination region) with a Counter keyed by tuples and
print them, most frequent first, with the containers moved.

### FULL-I13 · Comparing periods

Per `product_line`: the average list price on 2024-01-01 and on 2024-10-01 from PRODUCT_PRICE_HISTORY and the change
in percent (one decimal).

### FULL-I14 · Capacity checks

Compare each site's containers on hand (SITE_INVENTORY) with its `storage_capacity_containers`. Print the sites over
capacity with their fill in percent, fullest first, and how many there are.

### FULL-I15 · CSV files

Write the Open shipments to `open_shipments.csv` (`reference`, `site`, `carrier`, `value`, `days_open` as of
2025-01-01) with `csv.writer`, then read it back and print the number of rows and the oldest one.

## Advanced

### FULL-A01 · As-of lookups with bisect

Price realization: compare each line's `price_per_unit` with the list price **in effect on the ship date**. Build per
product a sorted list of effective dates and prices, find the right one with `bisect.bisect_right`, and print per
product line the lines at, below and above list and the average deviation in percent.

### FULL-A02 · Functions and tests

Write `smallest_vehicle(fleet, containers)` that returns the smallest vehicle of a fleet able to hold the containers
(None if none can). Test it with asserts, then audit SHIPMENT_ASSIGNMENTS: the vehicle and driver belong to the
shipment's carrier and the vehicle is the one `smallest_vehicle` picks. Print the assignments checked and the breaks.

### FULL-A03 · Exact money with Decimal

Derive each invoice's status from INVOICE_PAYMENTS (Paid when the payments cover the amount, PartiallyPaid when they
cover part, Unpaid when there are none) using `Decimal` sums, and compare with `invoice_status`. Print a table of
stored vs derived status counts.

### FULL-A04 · Date arithmetic

Audit the due dates (`due_date` = `invoice_date` + the customer's `payment_terms_days`, with `timedelta`), then find,
for Paid invoices, the date of the last payment and print per industry the paid invoices, the late ones and the
average days late.

### FULL-A05 · Bucketing with tests

Write `aging_bucket(days_past_due)` returning `Not due`, `1-30`, `31-60`, `61-90` or `90+`; test the edges with asserts.
Then print, as of 2024-12-31, the invoices and open balance per bucket in bucket order.

### FULL-A06 · Heaps

Credit exposure: per customer, the open balance (invoiced − paid) as a share of `credit_limit`. Print the five highest
utilizations with `heapq.nlargest` and the number of customers with any open balance.

### FULL-A07 · Running totals

Per `site_type`: the value shipped per month and the running total with `itertools.accumulate`.

### FULL-A08 · Pairs in sequence

For each customer with two or more deliveries, sort the delivery dates and use `itertools.pairwise` to get the days
between consecutive deliveries. Print per industry the customers, the average gap and the longest gap.

### FULL-A09 · Avoiding fan-out

Incident rate per region = incidents per 100 shipments. First compute it the wrong way: loop over the shipments and,
for each one, add the incidents of its site (as a join would). Then the right way, counting each side separately.
Print both, per region.

### FULL-A10 · Dataclasses

Define `@dataclass Invoice` with `invoice_number`, `customer`, `amount`, `due` (a date) and a `payments` list, and the
properties `paid`, `open_balance` and `days_overdue(as_of)`. Build them from INVOICES and INVOICE_PAYMENTS and print
the five invoices with the largest open balance as of 2024-12-31.

### FULL-A11 · Generators

Write a generator `priced_lines()` that yields each shipment line with its ship date, product line, charged value and
value at the list price in effect (use the as-of lookup from bisect). Sum it per month with a `defaultdict` and print
the realization (charged / list) per month.

### FULL-A12 · Nested JSON

Write `shipment_document(shipment_id)` returning one shipment as a nested dict: reference, type, status, origin site,
carrier, vehicle and driver, `lines` (product name, quantity, price), `delivery` (customer or destination site, time,
condition) and `invoice` (with its payments). Dump the most valuable Closed customer shipment to `shipment.json`,
load it back and check its line values add up to the invoice amount.

### FULL-A13 · Data validation

Write `validate_shipment(s)` that returns a list of problems for one shipment: value or units not matching the lines,
a Closed shipment with no delivery time, an Open or Pending shipment with one, a status history whose last status is
not the current status, or a customer shipment delivered but not invoiced. Run it on all shipments and print the
problems counted by kind.

### FULL-A14 · Pivot tables

Build a pivot as a dict of dicts: origin region (rows) × product line (columns) of value shipped. Print it as an
aligned table with row and column totals.

### FULL-A15 · Time zones

`dispatched_at` is a naive UTC string and `recorded_at` an aware one. Make `dispatched_at` aware with
`.replace(tzinfo=timezone.utc)`, compute the recording lag in seconds and print the min, max and average lag, and the
shipments whose lag exceeded 60 seconds.

## Expert

Expert questions are job-ready challenges: each one combines several ideas, has traps in the data and ends with **acceptance checks**. Paste the checks under your answer and run it: if every `assert` passes, your answer is correct.

### FULL-E01 · Reporting layer: a shipment fact table

Build `shipment_facts()` returning **one dict per shipment** with: `shipment_id`, `ship_date`, `type`, `status`,
`origin`, `region`, `site_type`, `carrier`, `vehicle_type`, `driver`, `lines`, `containers`, `litres`, `value`,
`list_value` (lines at the list price in effect on the ship date), `customer` (None for transfers),
`destination_site` (None for customer shipments), `transit_hours` (None when not delivered), `condition`,
`invoiced` and `paid`. Build every lookup once. Write it to `shipment_facts.csv` and print per type the shipments,
value, list value and realization.

Acceptance checks:

```python
rows = shipment_facts()
assert len(rows) == 240
assert round(sum(r["value"] for r in rows), 2) == round(sum(s["shipment_value"] for s in SHIPMENTS), 2)
assert round(sum(r["list_value"] for r in rows), 2) == 3942950.97
assert round(sum(r["paid"] for r in rows), 2) == round(sum(p["amount"] for p in INVOICE_PAYMENTS), 2)
assert sum(r["customer"] is None for r in rows) == 61 and sum(r["transit_hours"] is not None for r in rows) == 204
```

### FULL-E02 · Customer statement as of year end

Build `statement(as_of)` returning **one dict per customer** (all 80): `customer`, `industry`, `credit_limit`,
`invoices`, `invoiced`, `paid`, `open_balance`, `over_90` (open balance of invoices more than 90 days past due on
`as_of`), `oldest_open_due` and `paid_late` (invoices whose last payment came after the due date). Use `Decimal` for
the money. Print per industry the customers, open balance, the balance over 90 days and its share of open.

Acceptance checks:

```python
rows = statement(date(2024, 12, 31))
assert len(rows) == 80
assert sum(r["open_balance"] for r in rows) == Decimal("150791.75")
assert sum(r["over_90"] for r in rows if r["industry"] == "Mining") == Decimal("33128.90")
assert sum(r["paid_late"] for r in rows) == 64
assert sum(r["invoices"] == 0 for r in rows) == 9
```

### FULL-E03 · Carrier scorecard

Write `scorecard()` returning one dict per carrier that carried shipments, with `shipments`, `value`,
`avg_transit_hours` (delivered; None if none), `damage_pct` (Minor damage / delivered), `fill_pct` (average
`unit_count / capacity_containers`), `drivers_used`, `vehicles_used`, `fleet_size` and `score = fill_pct -
2 * avg_transit_hours / 10 - 5 * damage_pct` (treat a missing transit time or damage rate as 0). Print the ten best.

Acceptance checks:

```python
cards = scorecard()
assert len(cards) == 47 and sum(c["shipments"] for c in cards) == 240
best = max(cards, key=lambda c: c["score"])
assert best["carrier"] == "Juniper Hill Bulk Transport" and round(best["score"], 2) == 70.93
assert sum(c["fleet_size"] for c in cards) == 141
```

### FULL-E04 · Site 360 with flags

Build `site_360()` with one dict per site (all 50): `site`, `region`, `site_type`, `shipments_out`, `value_out`,
`transfers_in` (delivered transfers to it), `on_hand`, `capacity`, `fill_pct`, `incidents`, `lost_days` and `flag`:
`Over capacity` when on hand exceeds capacity, else `Safety review` with 2 or more incidents, else `OK`. Write a
function `flag(site)` and test it. Print the flagged sites, over capacity first, then by fill.

Acceptance checks:

```python
sites = site_360()
assert len(sites) == 50 and sum(s["shipments_out"] for s in sites) == 240
assert sum(s["flag"] == "Over capacity" for s in sites) == 17
assert sum(s["transfers_in"] for s in sites) == 50 and sum(s["incidents"] for s in sites) == 40
assert flag({"on_hand": 10, "capacity": 5, "incidents": 3}) == "Over capacity"
assert flag({"on_hand": 1, "capacity": 5, "incidents": 2}) == "Safety review"
```

### FULL-E05 · Monthly price realization

Write `realization()` returning `{product_line: {month: (charged, at_list)}}` using the as-of list price, then
`worst_month(report)` returning, per product line, the month with the lowest charged / at-list ratio. Print the worst
month of every line, worst first, with the variance and the realization in percent.

Acceptance checks:

```python
report = realization()
worst = worst_month(report)
total = sum(i["quantity"] * i["price_per_unit"] for i in SHIPMENT_ITEMS)
assert len(report) == 6
assert round(sum(c for months in report.values() for c, _ in months.values()), 2) == round(total, 2)
assert worst["Gear Oil"][0] == "2024-11" and round(100 * worst["Gear Oil"][1] / worst["Gear Oil"][2], 2) == 95.20
```
