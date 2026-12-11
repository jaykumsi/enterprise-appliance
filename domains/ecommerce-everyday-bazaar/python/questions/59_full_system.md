# 59 · Full Source System (all 17 tables)

[All topics](README.md) · [Practice data](FULL_DATA_GUIDE.md)

These questions use the whole Everyday Bazaar marketplace: customers and their addresses, sellers and what they list, the product catalogue with its category tree, orders with their lines, payments, coupons, shipments, returns and reviews, monthly seller payouts and the order status history, about 264,000 rows for 2024. You join tables through dict indexes, parse timestamps, reconcile money and build report-ready outputs. At this size the way you join matters: build each lookup once and never scan a table inside a loop over another one. Use only the standard library.

Rules the data follows (the questions rely on them):

- `sales_channel` A = mobile app, B = website, C = voice assistant.
- `order_total` is the sum of the order's lines (`quantity * unit_price`) and is already **after** any coupon: pre-discount value = `order_total + discount_amount`. `item_count` is the sum of quantities.
- Closed orders are delivered and paid; Open orders are in progress (cash-on-delivery ones are unpaid until delivery); Pending orders await payment. An order can be split between a gift card and a card.
- `order_date` is the UTC date of `placed_at`; `recorded_at` is when the order reached the warehouse database, a time-zone-aware UTC timestamp.
- Order line `unit_price` is the price charged; `PRODUCTS.unit_price` is the list price.
- Status history runs Pending → Open → Closed; the Closed time is the delivery time.
- Seller payouts: gross = the seller's Closed `order_total` in the month, commission = gross × department rate rounded half-up to cents, net = gross − commission.

Put [bazaar_full.py](bazaar_full.py) in the same folder as your answer file and start with `from bazaar_full import *`. The [full data guide](FULL_DATA_GUIDE.md) lists every table, column and join.

## Beginner

### FULL-B01 · Exploring the tables

Import the module and print every table name with its row count, largest first, and the total. Use
`vars(bazaar_full)` and keep only the upper-case names that hold a list.

### FULL-B02 · Lookups by key

Build `customer_by_code` from CUSTOMERS (customer_code -> row) and print the name and region of `EBC-000001`,
`EBC-000052` and `EBC-002000`. Then print what `.get()` returns for the unknown code `EBC-999999`.

### FULL-B03 · Counting

Count ORDERS per `order_status` with `collections.Counter` and print each status with its count and its share of
all orders in percent (one decimal), most common first.

### FULL-B04 · Code lookups

`sales_channel` holds codes. Use a dict `CHANNEL = {"A": "Mobile app", "B": "Website", "C": "Voice assistant"}` to
print the orders and the total `order_total` per channel name, largest total first.

### FULL-B05 · Dates

Print the coupon calendar from COUPONS: code, percent, start, end and the number of days the coupon runs (both ends
included), ordered by start date. Parse the ISO strings with `date.fromisoformat`.

### FULL-B06 · Trees

CATEGORIES is a tree: departments have `parent_category_id` None and every product category points to its
department. Build `children` (parent id -> list of names) and print each department with its number of categories
and its first three category names in alphabetical order.

### FULL-B07 · Grouping

Group SELLERS by `department` into a dict of lists and print each department with its number of sellers and their
codes joined by commas, departments in alphabetical order.

### FULL-B08 · Addresses

From CUSTOMER_ADDRESSES: how many customers have a Billing address, how many addresses have a second line
(`line2` not None), and the five states with the most Shipping addresses.

### FULL-B09 · Text output

Print a text histogram of PRODUCT_REVIEWS ratings: one line per rating 1 to 5 with the count and a bar of `#`, one
`#` per 50 reviews (rounded down).

### FULL-B10 · Money

Per `payment_method` in PAYMENTS: payments, amount and average payment, largest amount first. Round only when you
print.

### FULL-B11 · Counting pairs

Count RETURNS per (`return_reason`, `return_status`) with a Counter keyed by tuples and print a small table: one row
per reason, one column per status (Refunded, Rejected, Requested).

### FULL-B12 · Sets

From PRODUCT_LISTINGS: the five brands with the most products, each with its number of products and the set of colors
it comes in (sorted).

### FULL-B13 · Filtering

From SELLER_PRODUCTS: the total stock units, the number of listings with zero stock, and the `seller_sku` of every
listing with fewer than 3 units, sorted.

### FULL-B14 · Strings

`order_reference` looks like `EB-20240101-000001`: prefix, the order date as `YYYYMMDD`, a sequence number. Split it
and check, for every order, that the date part equals `order_date` and the number equals `order_id`. Print the number
of orders checked and of mismatches.

### FULL-B15 · Summing by key

Total SELLER_PAYOUTS per `payout_month`: gross sales, commission and net payout. Print one line per month, in month
order, and the yearly totals.

## Intermediate

### FULL-I01 · Joining through indexes

The ten products with the highest revenue on Closed orders, with their category name. Build `status` (order_id ->
status), `product` and `listing` (product_id -> row) and `category` (category_id -> name) once, then make one pass over
ORDER_ITEMS.

### FULL-I02 · Reconciling headers and lines

Check that every order's `order_total` equals the sum of its lines (`quantity * unit_price`) and `item_count` the sum
of quantities. Compare money with a tolerance of half a cent, not `==`. Print the orders checked and the mismatches
of each kind.

### FULL-I03 · Set differences

Which orders have no payment at all? Build the set of paid order ids from PAYMENTS and print the unpaid orders per
status with their value. Then explain the Open ones by counting how many of them have already shipped.

### FULL-I04 · Split payments

Group PAYMENTS by order. For the orders paid in more than one payment: how many, the methods they combine (as a
sorted tuple, counted), and the average share paid by gift card in percent (one decimal).

### FULL-I05 · Datetimes

For delivered SHIPMENTS, compute per `delivery_method` the average hours from the order's `placed_at` to
`shipped_at`, the average hours in transit and the longest transit. Parse with `datetime.fromisoformat` and use
`timedelta.total_seconds()`.

### FULL-I06 · Status history

Pivot ORDER_STATUS_HISTORY into `{order_id: {status: changed_at}}`. For Closed orders, print per sales channel the
average hours Pending → Open and Open → Closed (one decimal).

### FULL-I07 · Coupons

Per coupon code: redemptions, total discount and the average order value **before** the discount (two decimals).
Join ORDER_COUPONS to COUPONS and ORDERS with dict indexes. Most discount first.

### FULL-I08 · Rates

Return rate per department on Closed orders: units sold, units returned (any return status) and the rate in percent
(two decimals), highest first. RETURNS points to ORDER_ITEMS, not to products.

### FULL-I09 · Membership tests

Compare the reviews of order lines that were returned with those that were kept: number of reviews and average
rating. Use a set of returned `order_item_id`s.

### FULL-I10 · Anti-joins

List the customers who never placed an order, with their code, name, region and Shipping city.

### FULL-I11 · Sorting with keys

Rank the sellers by Closed revenue inside each department and print the top two of each department with their share
of the department revenue (one decimal).

### FULL-I12 · CSV files

Write `monthly_revenue.csv` with one row per month (`month`, `orders`, `revenue`) for Closed orders, using
`csv.DictWriter`. Read it back with `csv.DictReader` and print the busiest month and the yearly total.

### FULL-I13 · Weekdays and hours

From `placed_at`, count the orders per weekday (Monday first, with `calendar.day_name`) and print the three busiest
hours of the day (UTC).

### FULL-I14 · Comparing periods

The Bazaar Days sale ran on 16 and 17 July 2024. For each day from 13 to 20 July print the orders, the revenue and the
average discount of the lines against list price in percent (one decimal).

### FULL-I15 · Joining on two keys

List the SELLER_PRODUCTS listings with zero `stock_units`: seller name, `seller_sku`, product name and the units of
that product the seller sold on Closed orders. Key the sales by the tuple `(seller_id, product_id)`. Most sold first.

## Advanced

### FULL-A01 · Reconciliation with Decimal

Recompute every SELLER_PAYOUTS row from ORDERS: gross = the seller's Closed `order_total` in the payout month,
commission = gross × rate / 100 rounded **half-up** to cents, net = gross − commission. Do it twice: once with floats
and `round()`, once with `Decimal` and `ROUND_HALF_UP`. Print the mismatches of each approach and the row that differs.

### FULL-A02 · Functions and tests

The delivery promise is 48 hours from shipping for Express and 96 hours for Standard and Locker. Write
`promise_hours(method)` and `is_late(shipment)` (False for shipments not delivered yet), test the edges with asserts
(exactly 48 hours is on time), then print the late share per carrier.

### FULL-A03 · Generators

Write a generator `closed_lines()` that yields one enriched dict per line of a Closed order (`order_date`,
`department`, `product`, `quantity`, `revenue`) without building a list. Print the first three lines with
`itertools.islice`, then compute the revenue per department from a second call of the generator.

### FULL-A04 · Running totals

Monthly Closed revenue with `itertools.accumulate` for the running total and the month-over-month growth in percent
(blank for January).

### FULL-A05 · Pairs in sequence

Group the orders per customer, sort each customer's orders by `placed_at` and use `itertools.pairwise` to get the days
between consecutive orders (by `order_date`). Print the count and share of gaps in the buckets `same day`, `1-7`,
`8-30`, `31-90`, `90+`.

### FULL-A06 · Recursion and caching

Write a recursive `path(category_id)` that returns `Department > Category` by following `parent_category_id`, cached
with `functools.cache`. Print the five categories with the most Closed revenue with their path.

### FULL-A07 · Avoiding fan-out

Per seller, compare Closed revenue with refunds paid (Refunded returns on its lines). First do it the wrong way: loop
over the returned lines and add the order's `order_total` for each one, as a join would. Then do it right, with
revenue and refunds aggregated separately. Print the overstatement of the wrong way and the five sellers with the
highest refund percent.

### FULL-A08 · Time zones

`placed_at` is a naive UTC string, `recorded_at` an aware one (`+00:00`). Subtracting them raises `TypeError`: show
it, then fix it by making `placed_at` aware with `.replace(tzinfo=timezone.utc)`. Print the min, max and average lag
in seconds between placing an order and recording it, and the number of orders recorded after midnight of the next
day in New York time (`zoneinfo` if available).

### FULL-A09 · Data validation

Write `check_coupon(redemption)` that returns a list of problems for one ORDER_COUPONS row: order date outside the
coupon window, WELCOME10 on an order that is not the customer's first, or a `discount_amount` that is not
`discount_percent` % of the pre-discount value (Decimal, half-up to cents). Run it on every redemption and print the
number checked and the problems found, counted by kind.

### FULL-A10 · Dataclasses

Define a frozen `@dataclass Shipment` with `shipment_id`, `carrier`, `method`, `shipped`, `delivered` (datetimes or
None) and properties `hours` and `late` (promise 48 h Express, 96 h otherwise). Build them from SHIPMENTS with a
classmethod `from_row`, then print per method the delivered shipments, the late ones and the slowest shipment.

### FULL-A11 · Combinations

Basket analysis: for every order with two or more products, count each pair of products bought together with
`itertools.combinations` over the sorted product ids. Print the five most frequent pairs with product names.

### FULL-A12 · Heaps

Use `heapq.nlargest` to print the five customers with the highest Closed spend (name, region, orders, spend) and
`heapq.nsmallest` for the five products with the lowest average rating among those with at least 10 reviews.

### FULL-A13 · Nested JSON

Write `order_document(order_id)` that returns one order as a nested dict: the order with its customer, seller,
`lines` (with product names), `payments`, `coupon`, `shipment` and `returns`. Dump the order with the most lines to
`order.json`, load it back and check that the line totals add up to `order_total`.

### FULL-A14 · Rule-based segments

As of 2025-01-01, segment the customers who ordered: `Champion` (10+ Closed orders and last order within 30 days),
`Loyal` (10+ Closed orders), `At risk` (last order more than 90 days ago), `Regular` (everyone else); the first rule
that matches wins. Write `segment(closed_orders, days_since)` and print per segment the customers, average Closed
orders and average Closed spend.

### FULL-A15 · Risk flags

`backup_note` = `Flagged for fraud review` marks orders sent to the fraud team. Per sales channel print the orders,
the flagged ones and their share (two decimals), and how many flagged orders later had a return request. Then print
the five customers with the most flagged orders.

## Expert

Expert questions are job-ready challenges: each one combines several ideas, has traps in the data and ends with **acceptance checks**. Paste the checks under your answer and run it: if every `assert` passes, your answer is correct.

### FULL-E01 · Reporting layer: an order fact table

Build `order_facts()` returning **one dict per order** with: `order_id`, `order_date`, `channel`, `status`,
`customer_id`, `region`, `seller_id`, `department`, `lines`, `units`, `order_total`, `discount` (0 when no coupon),
`paid` (0 when unpaid), `gift_card_paid`, `delivery_method`, `hours_to_deliver` (None when not delivered),
`refunds` (Refunded returns) and `rating` (average of the order's reviews, None when none). Aggregate each child table
into a dict first; never scan a table inside the loop. Write it to `order_facts.csv` and print per department the
orders, Closed revenue, discount, refunds and average rating.

Acceptance checks:

```python
rows = order_facts()
assert len(rows) == 31973 and len({r["order_id"] for r in rows}) == 31973
assert round(sum(r["paid"] for r in rows), 2) == round(sum(p["paid_amount"] for p in PAYMENTS), 2)
assert round(sum(r["discount"] for r in rows), 2) == round(sum(c["discount_amount"] for c in ORDER_COUPONS), 2)
assert sum(r["units"] for r in rows) == sum(o["item_count"] for o in ORDERS)
assert sum(r["hours_to_deliver"] is not None for r in rows) == 29244
```

### FULL-E02 · Seller scorecard

Write `scorecard()` returning one dict per seller with `orders`, `closed_revenue`, `on_time_pct` (delivered
shipments inside the promise: 48 h Express, 96 h otherwise), `return_rate_pct` (returned units / units sold on Closed
orders), `avg_rating`, `net_payout` (from SELLER_PAYOUTS), `listings` and `out_of_stock` (SELLER_PRODUCTS with zero
stock), and `score = on_time_pct - 10 * return_rate_pct + 10 * avg_rating`. Print the ten best sellers.

Acceptance checks:

```python
cards = scorecard()
assert len(cards) == 80
best = max(cards, key=lambda c: c["score"])
assert best["name"] == "Summit Ridge Hub" and round(best["score"], 2) == 108.14
assert sum(c["listings"] for c in cards) == 3996 and sum(c["out_of_stock"] for c in cards) == 11
assert round(sum(c["net_payout"] for c in cards), 2) == round(sum(p["net_payout"] for p in SELLER_PAYOUTS), 2)
```

### FULL-E03 · Month-end cash bridge

Write `cash_bridge()` returning `{month: {...}}` (month as `YYYY-MM`, every month from the first to the last that has
any event) with `closed_sales` (Closed `order_total` by order date), `coupon_discount` (by order date), `cash_in`
(payments by `paid_at`), `refunds` (Refunded returns by `requested_at`), `commission` (SELLER_PAYOUTS by
`payout_month`) and `paid_to_sellers` (`net_payout` by `paid_date`). Each measure has its own date. Use Decimal so
the totals are exact, and print the bridge as a table.

Acceptance checks:

```python
bridge = cash_bridge()
assert list(bridge)[0] == "2024-01" and list(bridge)[-1] == "2025-01"
assert sum(m["cash_in"] for m in bridge.values()) == sum(Decimal(str(p["paid_amount"])) for p in PAYMENTS)
assert sum(m["commission"] for m in bridge.values()) == sum(Decimal(str(p["commission_amount"])) for p in SELLER_PAYOUTS)
assert bridge["2024-01"]["paid_to_sellers"] == 0 and bridge["2025-01"]["closed_sales"] == 0
```

### FULL-E04 · Customer 360 export

Build `customer_360()` with **one row per customer**, including the ones who never ordered: `customer_id`, `name`,
`region`, `home_state` (Shipping address), `has_billing`, `orders`, `closed_spend`, `first_order`, `last_order`,
`coupons_used`, `return_requests`, `refunds_received`, `reviews` and `avg_rating_given`. Write it to
`customer_360.csv`, read it back and print per region the customers, those who never ordered and the Closed spend.

Acceptance checks:

```python
rows = customer_360()
assert len(rows) == 2000 and sum(r["orders"] == 0 for r in rows) == 3
assert sum(r["orders"] for r in rows) == len(ORDERS) and sum(r["has_billing"] for r in rows) == 593
assert sum(r["coupons_used"] for r in rows) == len(ORDER_COUPONS)
assert sum(r["return_requests"] for r in rows) == len(RETURNS) and sum(r["reviews"] for r in rows) == len(PRODUCT_REVIEWS)
assert len(list(csv.DictReader(open("customer_360.csv", newline="", encoding="utf-8")))) == 2000
```

### FULL-E05 · Cohort retention matrix

Write `retention(max_offset=5)` returning `{cohort: [size, pct_m0, ..., pct_m5]}`: a customer's cohort is the month
(`YYYY-MM`) of their first order; month k is k calendar months after the cohort month; the percent (one decimal) is
the share of the cohort that ordered at least once in that month. Print it as a matrix.

Acceptance checks:

```python
m = retention()
assert len(m) == 12 and all(row[1] == 100.0 for row in m.values())
assert m["2024-01"][0] == 973 and m["2024-01"][2] == 56.8
assert sum(row[0] for row in m.values()) == 1997
assert m["2024-12"][2:] == [0.0] * 5
```
