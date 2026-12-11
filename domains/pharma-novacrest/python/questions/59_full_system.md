# 59 · Full Source System (all 17 tables)

[All topics](README.md) · [Practice data](FULL_DATA_GUIDE.md)

These questions use the whole Novacrest Pharmaceuticals source system: suppliers, products with their active ingredient, strength and shelf life, batches with QC tests, QA releases and recalls, warehouse stock and staff, weekly temperature logs, customers with their sales orders, and the batch status history, about 6,500 rows. You join tables through dict indexes, do date arithmetic, audit quality rules and build report-ready outputs. Use only the standard library.

Rules the data follows (the questions rely on them):

- `batch_type` A = scheduled run, B = contract run. `batch_cost` = `pack_count` × the product's `standard_cost`.
- Closed batches passed all four QC tests (Assay, Content Uniformity, Dissolution, Microbial Limits) and have a release signed by a QA Manager. `expiry_date` = `manufacture_date` + `shelf_life_months`, with the day of the month capped at 28.
- Only released batches hold inventory (snapshot of 2025-01-10). Recalled stock is quarantined and never picked.
- Sales orders run from 11 January to 31 March 2025; Shipped and Open lines draw on the counted stock of the batch at the order's warehouse.
- `is_excursion` is true when the temperature is outside 15-25 °C.

Put [novacrest_full.py](novacrest_full.py) in the same folder as your answer file and start with `from novacrest_full import *`. The [full data guide](FULL_DATA_GUIDE.md) lists every table, column and join.

## Beginner

### FULL-B01 · Exploring the tables

Import the module and print every table name with its row count, largest first, and the total. Use
`vars(novacrest_full)` and keep only the upper-case names that hold a list.

### FULL-B02 · Lookups by key

Build `product_by_code` from PRODUCTS, `formulation` from PRODUCT_FORMULATIONS (product_id -> row) and `ingredient`
from ACTIVE_INGREDIENTS (ingredient_id -> row). Print the name, ingredient, strength and therapeutic class of
`PH-00001`, `PH-00020` and `PH-00050`.

### FULL-B03 · Counting

Count BATCHES per `status` with `collections.Counter`, then per (`status`, `batch_type`).

### FULL-B04 · Code lookups

Translate `batch_type` with `RUN = {"A": "Scheduled", "B": "Contract"}` and print per run type the
batches, packs and cost. Use `RUN.get(code, code)` so an unknown code still prints.

### FULL-B05 · Dates

Count the BATCH_RELEASES per month of `release_date`, printed as `January 2024`, ... (`strftime("%B %Y")`).

### FULL-B06 · Sets

From ACTIVE_INGREDIENTS build two sets of therapeutic classes: those with a prescription ingredient and those with
an over-the-counter one. Print both, their intersection and the classes that are only OTC.

### FULL-B07 · Grouping

Count EMPLOYEES per `job_title` and, within each title, per `employment_status`. Print one line per title.

### FULL-B08 · Booleans

From TEMPERATURE_LOGS: readings, excursions (`sum()` of the booleans) and the share in percent, then check the flag:
count readings whose flag disagrees with the 15-25 °C rule.

### FULL-B09 · Text output

For QUALITY_TESTS print one line per `test_type`: tests, passes, failures and a bar with one `#` per 10 tests and
one `!` per failure.

### FULL-B10 · Joining two tables

Total `batch_cost` per supplier region: join BATCHES to SUPPLIERS through a dict and print regions by cost.

### FULL-B11 · Reading records

Print the RECALLS register: date, class, status, reason and the `batch_code` (through BATCHES), oldest first.

### FULL-B12 · Strings

`batch_code` looks like `PHA-20240821-00154`. Check that its date part is the `manufacture_date` and its number the
`batch_id`; check also that every `order_reference` in SALES_ORDERS starts with `SO-` and is unique. Print the
mismatches.

### FULL-B13 · Filtering

List the WAREHOUSES with a capacity of at least 55,000 packs, largest first, and count them.

### FULL-B14 · Counting distinct values

Per `customer_type` in CUSTOMERS: customers and the number of distinct states (a set per type).

### FULL-B15 · One-to-one joins

PRODUCT_DETAILS has one row per product. Print per `shelf_life_months`: products and their average `standard_cost`
(join to PRODUCTS).

## Intermediate

### FULL-I01 · Reconciling

Check that every batch's `batch_cost` equals `pack_count` × the product's `standard_cost` (to the cent). Print the
batches checked and the mismatches.

### FULL-I02 · Joining through indexes

Per `customer_type`: Shipped orders, lines, packs and value (`quantity_packs * unit_price`). Index SALES_ORDERS and
CUSTOMERS by id and make one pass over SALES_ORDER_LINES.

### FULL-I03 · Set differences

Which batches have no QA release? Use a set of released batch ids and count the others per `status`.

### FULL-I04 · Conditional expressions

List the failed QUALITY_TESTS with batch code, product name, test type, result, limits and how far outside the limits
the result is, largest first.

### FULL-I05 · Date differences

For released batches: per run type, the average, shortest and longest days from `manufacture_date` to
`release_date` (`date.fromisoformat`, then subtract).

### FULL-I06 · Chains of lookups

Per therapeutic class: packs on hand and their value at standard cost. Follow INVENTORY → BATCHES →
PRODUCT_FORMULATIONS → ACTIVE_INGREDIENTS with one dict per step.

### FULL-I07 · Pivot with two keys

Pivot the Shipped order value by customer type (rows) and Rx / OTC (columns) into a dict of dicts and print it with
the Rx share.

### FULL-I08 · Ratios

Per warehouse: packs on hand, capacity and fill in percent. Print the five fullest and the average fill.

### FULL-I09 · Grouping with conditions

List the warehouses with two or more temperature excursions: excursions, lowest and highest temperature and the date
of the last excursion.

### FULL-I10 · Self-joins

Each warehouse has one Site Director (`manager_employee_id` None); the others report to them. Count the direct reports
of each director and print the five largest teams with the warehouse name, plus the number of employees whose
manager works in another warehouse.

### FULL-I11 · Margins

For Shipped lines, per product: packs, revenue, cost at `standard_cost` and gross margin in percent. Print the five
products with the most revenue.

### FULL-I12 · Status history

Pivot BATCH_STATUS_HISTORY into `{batch_id: {status: changed_at}}` and print, for Closed batches, the average hours
Pending → Open and Open → Closed per run type.

### FULL-I13 · Rates

Per customer type: orders, cancelled orders, the cancellation rate and the value of the cancelled orders (sum the
lines per order first).

### FULL-I14 · Adding months

A line is short-dated when its batch expires less than 12 months after the order date. Write
`one_year_later(d)` with `date.replace(year=...)` and print per customer type the lines and the short-dated share.

### FULL-I15 · Quarters

Per quarter of 2024 (`(month - 1) // 3 + 1`): readings, excursions below 15 °C, above 25 °C, and the average
temperature and humidity.

## Advanced

### FULL-A01 · Auditing rules

Audit every BATCH_RELEASES row: the batch passed all four test types with no failure, the release date is on or after
the last test, and the signer is a QA Manager. Collect the problems per release in a dict of lists and print the
releases checked and the problems counted by kind.

### FULL-A02 · Functions and tests

Write `add_months(d, n)` that clamps to the end of the month (31 Jan + 1 month = 29 Feb 2024) using
`calendar.monthrange`, and `expiry(d, n)` that caps the day at 28 as Novacrest does. Test both with asserts, then
count the releases whose `expiry_date` differs from each rule.

### FULL-A03 · Data quality findings

A QC result is only valid if the analyst was employed on the test date. For each analyst, count the tests run before
their `hire_date` and after their `termination_date` (None means still employed). Print the analysts with such tests
and the totals.

### FULL-A04 · Sets for quarantine

For each recall: the packs of the batch still in stock (quarantined), their value at cost, and the order lines that
picked the batch (must be none). Use a set of recalled batch ids for the line check.

### FULL-A05 · Tuple keys

Shipped and Open lines draw on the counted stock of the batch at the order's warehouse. Sum the allocated packs per
`(batch_id, warehouse_id)` in a Counter, compare with INVENTORY and print the pairs, the over-allocated ones (must be
0), the fully used ones and the packs remaining.

### FULL-A06 · Bucketing with bisect

As of 2025-01-10, put the non-recalled packs on hand into buckets by whole months left to expiry: `< 12`, `12-17`,
`18-23`, `24+`. Compute the months like SQL's `DATEDIFF(month, ...)` (calendar months between the two dates) and
pick the bucket with `bisect.bisect_right([12, 18, 24], months)`.

### FULL-A07 · Half-open time ranges

Find the warehouses with an excursion in Q4 2024 (`"2024-10-01" <= reading_at < "2025-01-01"`) and print for each
the excursions and the stock it holds (batches, packs, value at cost). Aggregate the excursions and the stock
separately before combining them.

### FULL-A08 · Nested JSON

Write `batch_document(batch_id)` returning one batch as a nested dict: code, product, ingredient, supplier, status,
`tests` (type, result, value), `release` (date, expiry, signer), `recall` (or None), `stock` (warehouse, packs) and
`orders` (reference, customer, packs, status). Dump the batch with the most order lines to `batch.json`, load it back
and check that the order packs never exceed the stock.

### FULL-A09 · Running totals

Number the weeks of Q1 2025 from Monday 30 December 2024 (`(order_date - date(2024, 12, 30)).days // 7 + 1`) and print
per week the Shipped value and the running total with `itertools.accumulate`.

### FULL-A10 · Top N per group

Rank the products inside their therapeutic class by Shipped value and print the top two of each class. Group into a
dict of lists, sort each list once.

### FULL-A11 · Pairs in sequence

Sort each customer's orders by date and use `itertools.pairwise` for the days between consecutive orders. Print per
customer type the customers with 2+ orders, the average gap and the shortest gap.

### FULL-A12 · Heaps

Near misses: for passed tests, the margin is the distance to the limit as a percent of the specification width;
one-sided tests (`lower_limit == 0`) only count the upper limit. Print the five smallest margins with
`heapq.nsmallest`.

### FULL-A13 · Recursion

Write a recursive `chain(employee_id)` that returns the list of managers above an employee (nearest first), and
`level(employee_id)` = 1 + the length of the chain. Print the employees per level with the job titles found at each
level, and check that every chain ends at a Site Director.

### FULL-A14 · Dataclasses

Define a `@dataclass Batch` with `code`, `product`, `made` (date), `expiry` (date or None), `packs_on_hand` and
`recalled`, and the property `sellable` (released, not recalled, stock > 0) and method `months_left(as_of)`. Build
them for all batches and print how many are sellable on 2025-01-10, the sellable packs, and the three sellable
batches closest to expiry.

### FULL-A15 · Generators

First-expired-first-out: write a generator `fefo_breaks()` that yields each order line for which the same warehouse
held another non-recalled batch of the same product, with stock, that expires earlier. Count the yielded lines per
order status against all lines.

## Expert

Expert questions are job-ready challenges: each one combines several ideas, has traps in the data and ends with **acceptance checks**. Paste the checks under your answer and run it: if every `assert` passes, your answer is correct.

### FULL-E01 · Reporting layer: a batch fact table

Build `batch_facts()` returning **one dict per batch** with: `batch_id`, `code`, `product`, `ingredient`,
`therapeutic_class`, `rx`, `supplier`, `run_type`, `status`, `pack_count`, `batch_cost`, `tests`, `failed_tests`,
`release_date`, `expiry_date`, `recalled`, `packs_on_hand`, `warehouses`, `packs_sold` (Shipped), `revenue` and
`packs_allocated` (Open). Build each lookup once. Write it to `batch_facts.csv` and print per therapeutic class the
batches, packs on hand, packs sold and revenue.

Acceptance checks:

```python
rows = batch_facts()
assert len(rows) == 240
assert sum(r["packs_on_hand"] for r in rows) == sum(i["quantity_on_hand"] for i in INVENTORY) == 87135
assert sum(r["failed_tests"] for r in rows) == 5 and sum(r["recalled"] for r in rows) == 4
assert sum(r["release_date"] is not None for r in rows) == 204
assert sum(r["packs_on_hand"] for r in rows if r["recalled"]) == 1876
```

### FULL-E02 · Warehouse scorecard with flags

Build `scorecard()` with one dict per warehouse (all 50): `capacity`, `packs_on_hand`, `fill_pct`, `excursions`,
`max_temp`, `active_staff`, `qa_staff` (active staff whose title starts with `QA`), `orders_shipped`,
`shipped_value`, `quarantined_packs` and `flag` from a function `flag(w)`: `Quarantine` when it holds recalled stock,
else `Cold chain` with 2+ excursions, else `No QA` without active QA staff, else `OK`. Print the counts per flag and
the flagged warehouses, in flag order, then by shipped value.

Acceptance checks:

```python
cards = scorecard()
assert len(cards) == 50 and sum(c["quarantined_packs"] for c in cards) == 1876
assert sum(c["excursions"] for c in cards) == 41
assert sum(c["flag"] == "Quarantine" for c in cards) == len({i["warehouse_id"] for i in INVENTORY if i["batch_id"] in recalled})
assert flag({"quarantined_packs": 0, "excursions": 2, "qa_staff": 0}) == "Cold chain"
```

### FULL-E03 · Supplier quality ranking

Write `supplier_quality()` returning one dict per supplier with `batches`, `tested_batches`, `first_pass_yield`
(percent of tested batches with no failure; None when none tested), `failed_tests`, `avg_days_to_release`,
`recalls` and `near_misses` (passed tests within 10% of the specification width from a limit, upper limit only for
one-sided tests), and `score = (first_pass_yield or 100) - 20 * recalls - 2 * near_misses`. Print the ten worst.

Acceptance checks:

```python
rows = supplier_quality()
assert len(rows) == 50 and sum(r["batches"] for r in rows) == 240
worst = min(rows, key=lambda r: (r["score"], r["supplier"]))
assert worst["supplier"] == "Maple Ridge Pharmaceuticals" and worst["score"] == 58
assert sum(r["recalls"] for r in rows) == 4 and sum(r["failed_tests"] for r in rows) == 5
```

### FULL-E04 · Available to promise

Write `available_to_promise()` returning one dict per product in stock: `on_hand` (non-recalled), `quarantined`,
`shipped`, `open_allocated`, `available = on_hand - shipped - open_allocated`, `per_month` (shipped / 3) and
`months_of_supply` (available / per_month, None when nothing shipped). Print the ten products with the least supply.

Acceptance checks:

```python
atp = available_to_promise()
tight = sorted((r for r in atp if r["months_of_supply"] is not None), key=lambda r: r["months_of_supply"])
assert tight[0]["code"] == "PH-00032" and round(tight[0]["months_of_supply"], 1) == 1.4
assert sum(r["on_hand"] + r["quarantined"] for r in atp) == 87135
assert all(r["available"] >= 0 for r in atp)
```

### FULL-E05 · Customer 360 export

Build `customer_360()` with **one row per customer** (all 80): `customer`, `customer_type`, `state`, `orders`,
`shipped_orders`, `shipped_value`, `open_value`, `cancelled_orders`, `rx_share` (percent of shipped value that is
prescription; None when nothing shipped), `products` (distinct products ordered), `short_dated_lines`, `first_order`
and `last_order`. Write it to `customer_360.csv`, read it back and print per customer type the customers, those with
no order and the shipped value.

Acceptance checks:

```python
rows = customer_360()
assert len(rows) == 80 and sum(r["orders"] == 0 for r in rows) == 2
assert sum(r["orders"] for r in rows) == len(SALES_ORDERS)
assert sum(r["short_dated_lines"] for r in rows) == 50
assert len(list(csv.DictReader(open("customer_360.csv", newline="", encoding="utf-8")))) == 80
```
