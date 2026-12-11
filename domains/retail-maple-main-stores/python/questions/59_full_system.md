# 59 · Full Source System (all 18 tables)

[All topics](README.md) · [Practice data](FULL_DATA_GUIDE.md)

These questions use the whole Maple & Main Stores source system: the 25 stores and their staff, the category tree and product attributes, customers with addresses and loyalty membership, orders with lines, payments, fulfillment, returns, reviews and promotions, the store shelf stock and the order status history, about 3,300 rows. You join tables through dict indexes, reconcile money with `Decimal`, audit business rules and build report-ready outputs. Use only the standard library.

Rules the data follows (the questions rely on them):

- `sales_channel` A = web, B = store, C = phone. `order_total` is the sum of its lines.
- Closed orders are fully paid, Open partly, Pending not at all.
- Store orders (B) are completed in store; web and phone orders ship from a store in the customer's region.
- Line prices are historical and already include any promotion; `products.unit_price` is today's price.
- `points_balance` is the whole dollars of the member's Closed order totals; the tier is Gold from 1,000 points, Silver from 400, else Bronze.
- `refund_amount` = `return_quantity` × the line's `unit_price`.

Put [maplemain_stores_full.py](maplemain_stores_full.py) in the same folder as your answer file and start with `from maplemain_stores_full import *`. The [full data guide](FULL_DATA_GUIDE.md) lists every table, column and join.

## Beginner

### FULL-B01 · Exploring the tables

Import the module and print every table name with its row count, largest first, and the total. Use
`vars(maplemain_stores_full)` and keep only the upper-case names that hold a list.

### FULL-B02 · Lookups by key

Build `product_by_sku` from PRODUCTS, `attributes` from PRODUCT_ATTRIBUTES (product_id -> row) and `category` from
PRODUCT_CATEGORIES (category_id -> row). Print name, price, brand, color, category and department of `HOME-00001`,
`HOME-00050` and `HOME-00100`.

### FULL-B03 · Counting

Count ORDERS per `order_status` with `collections.Counter`, then per (`order_status`, `sales_channel`).

### FULL-B04 · Code lookups

Translate `sales_channel` with `CHANNEL = {"A": "Web", "B": "Store", "C": "Phone"}` and print per channel the
orders, value and average order value.

### FULL-B05 · Dates

Count the orders per month of `order_date`, printed as `January 2024`, ... (`strftime("%B %Y")`), with a `*` per
order.

### FULL-B06 · Sets

Build the set of brands of each department (product → category → parent). Print the brands sold in every
department, those in only one department, and how many brands each department has.

### FULL-B07 · Grouping

Count EMPLOYEES per `job_title` and, within each title, per `employment_status`. Print one line per title, largest
first.

### FULL-B08 · Booleans

From CUSTOMER_ADDRESSES: how many addresses are primary (`sum()` of the booleans), how many customers have a Billing
address, and check that every customer has exactly one primary address.

### FULL-B09 · Text output

Print the rating distribution of PRODUCT_REVIEWS: rating, title, count, share in percent and a bar of `#`, from 5
stars down.

### FULL-B10 · Joining two tables

Count the orders fulfilled per store region: join ORDER_FULFILLMENTS to STORES through a dict, and split in-store and
shipped.

### FULL-B11 · Reading records

Print the PROMOTIONS calendar: code, discount, start, end, length in days (both ends included) and the orders that
used it (from ORDER_PROMOTIONS).

### FULL-B12 · Strings

`order_reference` looks like `RET-20240101-00001`. Check that its date part is the `order_date` and its number the
`order_id`. Check also that every `tracking_number` in ORDER_FULFILLMENTS is unique (ignore None) and print an
example.

### FULL-B13 · Filtering

List the empty shelves in STORE_INVENTORY (`quantity_on_hand == 0`) with store name, product name and reorder level.

### FULL-B14 · Counting distinct values

Per customer `region`: customers and the number of distinct states of their primary address (a set per region).

### FULL-B15 · One-to-one joins

PRODUCT_ATTRIBUTES has one row per product. Print per launch year: products and their average current price (join
to PRODUCTS).

## Intermediate

### FULL-I01 · Reconciling with Decimal

Check that every `order_total` equals the sum of its lines. Add the lines with `Decimal(str(x))` so cents add up
exactly, and print the orders checked, the mismatches and the grand total.

### FULL-I02 · Joining through indexes

Per `order_status`: orders, value, paid, outstanding and orders with no payment. Sum PAYMENTS per order in a dict
first.

### FULL-I03 · Counting per order

How quickly are orders paid, and in how many payments? Print per days from `order_date` to `payment_date` the
payments and amount, then per order status the orders paid in one payment and in two.

### FULL-I04 · Chains of lookups

For Closed orders: units and sales per department and category. Follow ORDER_ITEMS → PRODUCT_ATTRIBUTES →
PRODUCT_CATEGORIES (category) → PRODUCT_CATEGORIES (parent) with one dict per step.

### FULL-I05 · Ratios

Order lines keep their historical price. Per department: lines, lines sold below today's `unit_price`, their share
and the average ratio line price / today's price of those lines.

### FULL-I06 · Set differences

Which customers never ordered? Use set difference between all customer ids and the ids in ORDERS, then print them with
region and whether they are loyalty members or have a Billing address.

### FULL-I07 · Date differences

For delivered shipments: per carrier, the average days from `shipped_date` to `delivered_date`, the longest, and the
late ones (more than 5 days) with their share.

### FULL-I08 · Pivot with two keys

Pivot the Closed order value by customer region (rows) and channel (columns) into a dict of dicts and print it with
the row total and the web share.

### FULL-I09 · Rates

For Closed orders: per category, units sold, units returned and the return rate. Sum RETURNS per order line first;
order by rate.

### FULL-I10 · Functions and tests

Write `tier(points)` (Gold ≥ 1,000, Silver ≥ 400, else Bronze) and test it on the edges. Then recompute every
member's points (`math.floor` of their Closed order totals) and print the members per tier and the points and tier
mismatches.

### FULL-I11 · Self-joins

Each store has one Store Manager (`manager_employee_id` None). Count the direct reports and the active ones per
manager and print the stores whose manager has fewer than 5 active reports.

### FULL-I12 · Status history

Pivot ORDER_STATUS_HISTORY into `{order_id: {status: changed_at}}` and print, for Closed orders, the average hours
Pending → Open and Open → Closed per channel.

### FULL-I13 · Grouping with conditions

For shelves below their reorder level: per store region, the shelves, the units needed to reach the reorder level
and their value at today's price.

### FULL-I14 · Averages with a threshold

Per brand with at least three reviews: reviews, average rating and the 1- and 2-star reviews, lowest average
first.

### FULL-I15 · Bucketing

Bucket the customers by number of orders: `0`, `1`, `2-3`, `4+`. Print per bucket the customers and the value they
ordered. Write a small `bucket(n)` function.

## Advanced

### FULL-A01 · Auditing rules

`LOYAL524` is for loyalty members only. Find the orders that used it although the customer is not a member, and
print reference, date, customer and total, with the count and the value.

### FULL-A02 · Data quality findings

Find the employees hired before their store opened. Per store: the employees and the largest gap in days, and the
total.

### FULL-A03 · Money rules with Decimal

Check every return: `refund_amount` = `return_quantity` × the line `unit_price` (with `Decimal`), the quantity never
exceeds the line quantity, and the order is Closed. Print the returns checked and the problems by kind, then the
refunds per reason.

### FULL-A04 · Top N per group

For Closed orders, rank the products inside their department by sales and print the top three of each department.
Group into a dict of lists and sort each list once.

### FULL-A05 · Running totals

Per month: Closed and Open order value, the running total with `itertools.accumulate` and the change from the
previous month in percent (`None` for the first).

### FULL-A06 · Pairs in sequence

Sort each customer's orders by date and use `itertools.pairwise` for the days between consecutive orders. Per region:
customers with a repeat order, the average gap and the shortest and longest gap.

### FULL-A07 · Combinations

Which categories are bought together? For each order take the set of its categories and count every pair with
`itertools.combinations(sorted(cats), 2)`. Print the ten most frequent pairs.

### FULL-A08 · Heaps

Use `heapq.nlargest` for the five customers with the most Closed value and print their region, orders, value and
loyalty tier (or `-`).

### FULL-A09 · Bucketing with bisect

On-time delivery: per quarter of `shipped_date` and carrier, the share of delivered shipments that arrived within 5
days. Find the quarter with `bisect.bisect_right([4, 7, 10], month) + 1`.

### FULL-A10 · Recursion

Write a recursive `path(category_id)` that returns `Home > Bath & Towels` by walking up `parent_category_id`. Print
the path of every leaf category with its products and their Closed sales.

### FULL-A11 · Dataclasses

Define a `@dataclass Order` with `reference`, `status`, `channel`, `total` (Decimal), `paid` (Decimal) and
`promotion` (code or None), and the properties `outstanding` and `fully_paid`. Build one per order and print the Open
orders with the most outstanding (top five), and check that every Closed order is fully paid and no Pending order is.

### FULL-A12 · Generators

Write a generator `missed(promotions, orders)` that yields `(code, order)` for every order placed inside a seasonal
promotion window (all but `LOYAL524`) that used no promotion. Count the missed orders and their value per code.

### FULL-A13 · Nested JSON

Write `order_document(order_id)` returning one order as a nested dict: reference, date, channel, status, `customer`
(name, region, tier), `lines` (sku, product, quantity, price, `returned`), `payments`, `promotion`, `fulfillment`
(type, store, carrier, shipped, delivered) and `reviews`. Dump the order with the most lines (ties: the lowest id) to
`order.json`, load it back and check the lines add up to the total.

### FULL-A14 · Splitting into quartiles

Rank the customers with a Closed order by their Closed value and split them into four groups like SQL's `NTILE(4)`
(the first groups take the extra customers). Per quartile: customers, value, share of all value, average orders and
loyalty members.

### FULL-A15 · Merging two event lists

Measure the days from delivery (`delivered_date`; in-store orders are delivered on the day) to each review and each
return. Build one list of `(event, fulfillment_type, days)` from both tables and print per event and type: events,
average, fastest, slowest, and how many came before delivery.

## Expert

Expert questions are job-ready challenges: each one combines several ideas, has traps in the data and ends with **acceptance checks**. Paste the checks under your answer and run it: if every `assert` passes, your answer is correct.

### FULL-E01 · Reporting layer: an order fact table

Build `order_facts()` returning **one dict per order** with: `order_id`, `reference`, `order_date`, `channel`,
`status`, `customer`, `region`, `loyalty_tier`, `lines`, `units`, `total`, `paid`, `outstanding`, `promotion`,
`fulfillment_type`, `store`, `carrier`, `delivery_days`, `units_returned` and `refunded`. Use `Decimal` for money and
build each lookup once. Write it to `order_facts.csv` and print per channel the orders, value, paid, refunded and the
share with a promotion.

Acceptance checks:

```python
rows = order_facts()
assert len(rows) == 240
assert sum(r["total"] for r in rows) == Decimal("16023.33")
assert sum(r["outstanding"] for r in rows) == Decimal("1518.22")
assert sum(r["outstanding"] for r in rows if r["status"] == "Closed") == 0
assert sum(r["refunded"] for r in rows) == Decimal("659.99")
```

### FULL-E02 · Store scorecard with flags

Build `scorecard()` with one dict per store (all 25): `region`, `format`, `orders_fulfilled`, `value`,
`active_staff`, `ranged`, `shelf_units`, `shelf_value` (today's price), `below_reorder`, `late_deliveries` (shipped
from it, delivered after more than 5 days) and `flag` from a function `flag(s)`: `Restock` with 5 or more shelves below
reorder, else `Delivery` with 3 or more late deliveries, else `OK`. Print the counts per flag and the flagged stores,
Restock first, then by value.

Acceptance checks:

```python
cards = scorecard()
assert len(cards) == 25 and sum(c["below_reorder"] for c in cards) == 74
assert sum(c["orders_fulfilled"] for c in cards) == len(ORDER_FULFILLMENTS)
flagged = sorted((c for c in cards if c["flag"] != "OK"), key=lambda c: (c["flag"] != "Restock", -c["value"]))
assert len(flagged) == 6 and flagged[0]["store"] == "Maple & Main Denver"
assert flag({"below_reorder": 4, "late_deliveries": 3}) == "Delivery"
```

### FULL-E03 · Customer 360 export

Build `customer_360()` with **one row per customer** (all 100): `code`, `name`, `region`, `state` (primary address),
`has_billing`, `tier` (`None` for non-members), `points`, `orders`, `closed_value`, `open_value`, `outstanding`,
`returns`, `refunded`, `reviews`, `avg_rating` (None without reviews), `first_order` and `last_order`. Write it to
`customer_360.csv`, read it back with `csv.DictReader` and print per tier the customers, those without orders, the
Closed value and the refund rate.

Acceptance checks:

```python
rows = customer_360()
assert len(rows) == 100 and sum(r["orders"] == 0 for r in rows) == 11
assert sum(r["orders"] for r in rows) == len(ORDERS)
assert round(sum(r["outstanding"] for r in rows), 2) == 1518.22
assert {r["tier"] for r in rows if r["orders"] == 0} == {"None"}
```

### FULL-E04 · Product performance review

Write `product_review()` returning one dict per product (all 100) with `sku`, `name`, `department`, `brand`,
`units_sold` (Closed), `sales`, `units_returned`, `return_pct` (None when nothing sold), `reviews`, `avg_rating`
(None without reviews), `stores_ranging`, `shelf_units` and `flag`: `Quality` when the return rate is at least 15% or
the average rating is below 3, else `Slow` when fewer than 3 units sold although at least 3 stores range it, else
`OK`. Print the counts per flag and the ten flagged products with the most sales.

Acceptance checks:

```python
rows = product_review()
flagged = sorted((r for r in rows if r["flag"] != "OK"), key=lambda r: (r["flag"] != "Quality", -r["sales"], r["sku"]))
assert len(rows) == 100 and len(flagged) == 29
assert flagged[0]["sku"] == "HOME-00040" and flagged[0]["return_pct"] == 18.2
assert sum(r["units_returned"] for r in rows) == sum(r["return_quantity"] for r in RETURNS)
```

### FULL-E05 · Monthly cash and receivable bridge

Write `cash_bridge()` returning one dict per month (the union of order, payment and return months): `ordered` (by
order date), `collected` (by payment date), `refunded` (by return date), `net_cash` and `receivable` (running total of
ordered − collected). Use `Decimal` and print it as a table.

Acceptance checks:

```python
rows = cash_bridge()
assert len(rows) == 12 and rows[0]["month"] == "2024-01"
assert rows[0]["receivable"] == Decimal("25.61") and rows[-1]["receivable"] == Decimal("1518.22")
assert sum(r["ordered"] for r in rows) - sum(r["collected"] for r in rows) == rows[-1]["receivable"]
```
