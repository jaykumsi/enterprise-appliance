# 59 · Full Source System (all 18 tables) — instructor solutions

[Instructor index](README.md) · [Student questions](../questions/59_full_system.md) · Source: [59_full_system.py](59_full_system.py)

Reference answers only: any answer that produces the same result is acceptable. Output shown is from an actual run against `maplemain_stores_full.py`.

## Beginner

### FULL-B01 · Exploring the tables

Import the module and print every table name with its row count, largest first, and the total. Use
`vars(maplemain_stores_full)` and keep only the upper-case names that hold a list.

```python
import maplemain_stores_full
tables = {n: rows for n, rows in vars(maplemain_stores_full).items() if n.isupper() and isinstance(rows, list)}
for name, rows in sorted(tables.items(), key=lambda kv: -len(kv[1])):
    print(f"{name:22} {len(rows):>4}")
print("total", sum(len(r) for r in tables.values()))
```

Output:

```text
ORDER_STATUS_HISTORY    672
ORDER_ITEMS             524
STORE_INVENTORY         500
PAYMENTS                260
ORDERS                  240
ORDER_FULFILLMENTS      228
CUSTOMER_ADDRESSES      130
EMPLOYEES               125
CUSTOMERS               100
PRODUCTS                100
PRODUCT_ATTRIBUTES      100
ORDER_PROMOTIONS         95
PRODUCT_REVIEWS          68
LOYALTY_MEMBERS          63
STORES                   25
RETURNS                  22
PRODUCT_CATEGORIES       12
PROMOTIONS               12
total 3276
```

### FULL-B02 · Lookups by key

Build `product_by_sku` from PRODUCTS, `attributes` from PRODUCT_ATTRIBUTES (product_id -> row) and `category` from
PRODUCT_CATEGORIES (category_id -> row). Print name, price, brand, color, category and department of `HOME-00001`,
`HOME-00050` and `HOME-00100`.

```python
from maplemain_stores_full import PRODUCT_ATTRIBUTES, PRODUCT_CATEGORIES, PRODUCTS
product_by_sku = {p["sku"]: p for p in PRODUCTS}
attributes = {a["product_id"]: a for a in PRODUCT_ATTRIBUTES}
category = {c["category_id"]: c for c in PRODUCT_CATEGORIES}
for sku in ("HOME-00001", "HOME-00050", "HOME-00100"):
    p = product_by_sku[sku]
    a = attributes[p["product_id"]]
    c = category[a["category_id"]]
    print(sku, p["product_name"], p["unit_price"], "|", a["brand"], a["color"], "|", c["category_name"], "<",
          category[c["parent_category_id"]]["category_name"])
```

Output:

```text
HOME-00001 Cotton Bath Towel - Navy 18.5 | Prairie Creek Navy | Bath & Towels < Home
HOME-00050 Lunch Tote 8L - Terracotta 22.95 | Laurel Creek Terracotta | Kitchen & Dining < Kitchen
HOME-00100 Cotton Table Runner - Terracotta 23.5 | Summit Ridge Terracotta | Kitchen & Dining < Kitchen
```

### FULL-B03 · Counting

Count ORDERS per `order_status` with `collections.Counter`, then per (`order_status`, `sales_channel`).

```python
from collections import Counter
from maplemain_stores_full import ORDERS
print(Counter(o["order_status"] for o in ORDERS).most_common())
for key, n in sorted(Counter((o["order_status"], o["sales_channel"]) for o in ORDERS).items()):
    print(*key, n)
```

Output:

```text
[('Closed', 204), ('Open', 24), ('Pending', 12)]
Closed A 125
Closed B 56
Closed C 23
Open A 12
Open B 10
Open C 2
Pending A 10
Pending B 1
Pending C 1
```

### FULL-B04 · Code lookups

Translate `sales_channel` with `CHANNEL = {"A": "Web", "B": "Store", "C": "Phone"}` and print per channel the
orders, value and average order value.

```python
from collections import defaultdict
from maplemain_stores_full import ORDERS
CHANNEL = {"A": "Web", "B": "Store", "C": "Phone"}
values = defaultdict(list)
for o in ORDERS:
    values[CHANNEL.get(o["sales_channel"], o["sales_channel"])].append(o["order_total"])
for name, v in sorted(values.items(), key=lambda kv: -sum(kv[1])):
    print(f"{name:6} {len(v):>3} orders {sum(v):>9,.2f} avg {sum(v) / len(v):.2f}")
```

Output:

```text
Web    147 orders  9,053.00 avg 61.59
Store   67 orders  5,071.37 avg 75.69
Phone   26 orders  1,898.96 avg 73.04
```

### FULL-B05 · Dates

Count the orders per month of `order_date`, printed as `January 2024`, ... (`strftime("%B %Y")`), with a `*` per
order.

```python
from collections import Counter
from datetime import date
from maplemain_stores_full import ORDERS
months = Counter(o["order_date"][:7] for o in ORDERS)
for m in sorted(months):
    print(f"{date.fromisoformat(m + '-01'):%B %Y}".ljust(15), "*" * months[m])
```

Output:

```text
January 2024    *********************
February 2024   *******************
March 2024      ********************
April 2024      ********************
May 2024        ********************
June 2024       ********************
July 2024       ********************
August 2024     ********************
September 2024  ********************
October 2024    ********************
November 2024   ********************
December 2024   ********************
```

### FULL-B06 · Sets

Build the set of brands of each department (product → category → parent). Print the brands sold in every
department, those in only one department, and how many brands each department has.

```python
from collections import defaultdict
from maplemain_stores_full import PRODUCT_ATTRIBUTES, PRODUCT_CATEGORIES
cat = {c["category_id"]: c for c in PRODUCT_CATEGORIES}
brands = defaultdict(set)
for a in PRODUCT_ATTRIBUTES:
    brands[cat[cat[a["category_id"]]["parent_category_id"]]["category_name"]].add(a["brand"])
print("in every department:", sorted(set.intersection(*brands.values())))
for dept, bs in sorted(brands.items()):
    others = set().union(*(b for d, b in brands.items() if d != dept))
    print(f"{dept:9} {len(bs)} brands, only here: {sorted(bs - others)}")
```

Output:

```text
in every department: ['Prairie Creek']
Home      5 brands, only here: ['Aspen Crest', 'Elm Grove', 'Riverbend']
Kitchen   5 brands, only here: ['Laurel Creek', 'Summit Ridge', 'Willow Brook']
Lifestyle 7 brands, only here: ['Cedar Grove', 'Juniper Hill', 'Redwood', 'Silver Birch']
```

### FULL-B07 · Grouping

Count EMPLOYEES per `job_title` and, within each title, per `employment_status`. Print one line per title, largest
first.

```python
from collections import Counter, defaultdict
from maplemain_stores_full import EMPLOYEES
by_title = defaultdict(Counter)
for e in EMPLOYEES:
    by_title[e["job_title"]][e["employment_status"]] += 1
for title, c in sorted(by_title.items(), key=lambda kv: -sum(kv[1].values())):
    print(f"{title:20} {sum(c.values()):>3}  {dict(c)}")
```

Output:

```text
Sales Associate       34  {'Active': 30, 'Terminated': 4}
Store Manager         25  {'Active': 25}
Stock Associate       18  {'Active': 18}
Visual Merchandiser   17  {'Active': 14, 'OnLeave': 1, 'Terminated': 2}
Cashier               16  {'Active': 15, 'OnLeave': 1}
Assistant Manager     15  {'Active': 13, 'Terminated': 2}
```

### FULL-B08 · Booleans

From CUSTOMER_ADDRESSES: how many addresses are primary (`sum()` of the booleans), how many customers have a Billing
address, and check that every customer has exactly one primary address.

```python
from collections import Counter
from maplemain_stores_full import CUSTOMER_ADDRESSES, CUSTOMERS
print("addresses", len(CUSTOMER_ADDRESSES), "primary", sum(a["is_primary"] for a in CUSTOMER_ADDRESSES))
print("customers with billing:", len({a["customer_id"] for a in CUSTOMER_ADDRESSES if a["address_type"] == "Billing"}))
primary = Counter(a["customer_id"] for a in CUSTOMER_ADDRESSES if a["is_primary"])
print("customers without exactly one primary:", sum(primary[c["customer_id"]] != 1 for c in CUSTOMERS))
```

Output:

```text
addresses 130 primary 100
customers with billing: 30
customers without exactly one primary: 0
```

### FULL-B09 · Text output

Print the rating distribution of PRODUCT_REVIEWS: rating, title, count, share in percent and a bar of `#`, from 5
stars down.

```python
from collections import Counter
from maplemain_stores_full import PRODUCT_REVIEWS
counts = Counter((r["rating"], r["review_title"]) for r in PRODUCT_REVIEWS)
for (rating, title), n in sorted(counts.items(), reverse=True):
    print(f"{rating} {title:20} {n:>3} {100 * n / len(PRODUCT_REVIEWS):5.1f}% {'#' * n}")
```

Output:

```text
5 Love it               32  47.1% ################################
4 Very good             17  25.0% #################
3 It is fine            10  14.7% ##########
2 Disappointed           3   4.4% ###
1 Would not buy again    6   8.8% ######
```

### FULL-B10 · Joining two tables

Count the orders fulfilled per store region: join ORDER_FULFILLMENTS to STORES through a dict, and split in-store and
shipped.

```python
from collections import Counter
from maplemain_stores_full import ORDER_FULFILLMENTS, STORES
region = {s["store_id"]: s["region"] for s in STORES}
c = Counter((region[f["store_id"]], f["fulfillment_type"]) for f in ORDER_FULFILLMENTS)
for r in sorted({k[0] for k in c}):
    print(f"{r:6} in store {c[(r, 'InStore')]:>3} shipped {c[(r, 'Ship')]:>3}")
```

Output:

```text
East   in store   8 shipped  23
North  in store  13 shipped  38
South  in store  29 shipped  59
West   in store  16 shipped  42
```

### FULL-B11 · Reading records

Print the PROMOTIONS calendar: code, discount, start, end, length in days (both ends included) and the orders that
used it (from ORDER_PROMOTIONS).

```python
from collections import Counter
from datetime import date
from maplemain_stores_full import ORDER_PROMOTIONS, PROMOTIONS
used = Counter(op["promotion_id"] for op in ORDER_PROMOTIONS)
for p in sorted(PROMOTIONS, key=lambda p: (p["start_date"], p["promotion_code"])):
    days = (date.fromisoformat(p["end_date"]) - date.fromisoformat(p["start_date"])).days + 1
    print(f"{p['promotion_code']:12} {p['discount_percent']:>4}% {p['start_date']} .. {p['end_date']} "
          f"{days:>3} days {used[p['promotion_id']]:>3} orders")
```

Output:

```text
LOYAL524      5.0% 2024-01-01 .. 2024-12-31 366 days  68 orders
NEWYEAR24    10.0% 2024-01-01 .. 2024-01-14  14 days   2 orders
VALENTINE24  15.0% 2024-02-05 .. 2024-02-14  10 days   1 orders
SPRING24     15.0% 2024-03-15 .. 2024-04-07  24 days   2 orders
MOTHERS24    10.0% 2024-05-01 .. 2024-05-12  12 days   3 orders
SUMMER24     20.0% 2024-06-15 .. 2024-07-07  23 days   4 orders
BTS24        15.0% 2024-08-01 .. 2024-08-31  31 days   7 orders
LABORDAY24   20.0% 2024-08-30 .. 2024-09-02   4 days   1 orders
FALL24       10.0% 2024-10-01 .. 2024-10-20  20 days   4 orders
BLACKFRI24   25.0% 2024-11-29 .. 2024-12-02   4 days   0 orders
HOLIDAY24    15.0% 2024-12-05 .. 2024-12-24  20 days   3 orders
CLEARANCE24  30.0% 2024-12-26 .. 2024-12-31   6 days   0 orders
```

### FULL-B12 · Strings

`order_reference` looks like `RET-20240101-00001`. Check that its date part is the `order_date` and its number the
`order_id`. Check also that every `tracking_number` in ORDER_FULFILLMENTS is unique (ignore None) and print an
example.

```python
from maplemain_stores_full import ORDER_FULFILLMENTS, ORDERS
bad = sum(o["order_reference"].split("-")[1] != o["order_date"].replace("-", "")
          or int(o["order_reference"].split("-")[2]) != o["order_id"] for o in ORDERS)
tracking = [f["tracking_number"] for f in ORDER_FULFILLMENTS if f["tracking_number"]]
print("reference mismatches:", bad)
print("tracking numbers", len(tracking), "duplicates", len(tracking) - len(set(tracking)), "example", tracking[0])
```

Output:

```text
reference mismatches: 0
tracking numbers 162 duplicates 0 example 1MM000000001
```

### FULL-B13 · Filtering

List the empty shelves in STORE_INVENTORY (`quantity_on_hand == 0`) with store name, product name and reorder level.

```python
from maplemain_stores_full import PRODUCTS, STORE_INVENTORY, STORES
store = {s["store_id"]: s["store_name"] for s in STORES}
product = {p["product_id"]: p["product_name"] for p in PRODUCTS}
empty = [i for i in STORE_INVENTORY if i["quantity_on_hand"] == 0]
for i in sorted(empty, key=lambda i: (store[i["store_id"]], product[i["product_id"]])):
    print(f"{store[i['store_id']]:24} {product[i['product_id']]:40} reorder at {i['reorder_level']}")
print(len(empty), "empty shelves")
```

Output:

```text
Maple & Main Atlanta     Insulated Water Bottle 750ml - Slate     reorder at 19
Maple & Main Boise       Linen Cushion Cover 45cm - Navy          reorder at 7
Maple & Main Boston      Reusable Shopping Bag - Terracotta       reorder at 16
Maple & Main Phoenix     Garden Tool Pouch - Navy                 reorder at 18
Maple & Main Raleigh     Garden Tool Pouch - Sage                 reorder at 12
Maple & Main Raleigh     Yoga Mat 6mm - Navy                      reorder at 11
Maple & Main Seattle     Insulated Water Bottle 750ml - Terracotta reorder at 17
Maple & Main Tulsa       Reusable Shopping Bag - Navy             reorder at 15
8 empty shelves
```

### FULL-B14 · Counting distinct values

Per customer `region`: customers and the number of distinct states of their primary address (a set per region).

```python
from collections import defaultdict
from maplemain_stores_full import CUSTOMER_ADDRESSES, CUSTOMERS
state = {a["customer_id"]: a["state"] for a in CUSTOMER_ADDRESSES if a["is_primary"]}
states, n = defaultdict(set), defaultdict(int)
for c in CUSTOMERS:
    n[c["region"]] += 1
    states[c["region"]].add(state[c["customer_id"]])
for r in sorted(n, key=n.get, reverse=True):
    print(f"{r:6} {n[r]} customers in {len(states[r])} states: {sorted(states[r])}")
```

Output:

```text
South  36 customers in 6 states: ['FL', 'GA', 'NC', 'OK', 'TN', 'TX']
North  24 customers in 6 states: ['IL', 'KS', 'MI', 'NE', 'OH', 'WI']
West   24 customers in 6 states: ['AZ', 'CA', 'CO', 'ID', 'OR', 'WA']
East   16 customers in 4 states: ['MA', 'MD', 'PA', 'VA']
```

### FULL-B15 · One-to-one joins

PRODUCT_ATTRIBUTES has one row per product. Print per launch year: products and their average current price (join
to PRODUCTS).

```python
from collections import defaultdict
from maplemain_stores_full import PRODUCT_ATTRIBUTES, PRODUCTS
price = {p["product_id"]: p["unit_price"] for p in PRODUCTS}
by_year = defaultdict(list)
for a in PRODUCT_ATTRIBUTES:
    by_year[a["launch_date"][:4]].append(price[a["product_id"]])
for year, prices in sorted(by_year.items()):
    print(f"{year}: {len(prices):>2} products, avg price {sum(prices) / len(prices):.2f}")
```

Output:

```text
2019: 19 products, avg price 20.57
2020: 19 products, avg price 23.30
2021: 22 products, avg price 19.63
2022: 19 products, avg price 22.97
2023: 21 products, avg price 23.92
```

## Intermediate

### FULL-I01 · Reconciling with Decimal

Check that every `order_total` equals the sum of its lines. Add the lines with `Decimal(str(x))` so cents add up
exactly, and print the orders checked, the mismatches and the grand total.

```python
from collections import defaultdict
from decimal import Decimal
from maplemain_stores_full import ORDER_ITEMS, ORDERS
lines = defaultdict(Decimal)
for i in ORDER_ITEMS:
    lines[i["order_id"]] += i["quantity"] * Decimal(str(i["unit_price"]))
bad = [o for o in ORDERS if Decimal(str(o["order_total"])) != lines[o["order_id"]]]
print("checked", len(ORDERS), "mismatches", len(bad), "total", sum(lines.values()))
```

**Note:** With floats, `sum(q * p)` can end in ...0000001 and an equality check fails for no real reason.

Output:

```text
checked 240 mismatches 0 total 16023.33
```

### FULL-I02 · Joining through indexes

Per `order_status`: orders, value, paid, outstanding and orders with no payment. Sum PAYMENTS per order in a dict
first.

```python
from collections import defaultdict
from decimal import Decimal
from maplemain_stores_full import ORDERS, PAYMENTS
paid = defaultdict(Decimal)
for p in PAYMENTS:
    paid[p["order_id"]] += Decimal(str(p["paid_amount"]))
acc = defaultdict(lambda: [0, Decimal(0), Decimal(0), 0])
for o in ORDERS:
    a = acc[o["order_status"]]
    a[0] += 1
    a[1] += Decimal(str(o["order_total"]))
    a[2] += paid[o["order_id"]]
    a[3] += o["order_id"] not in paid
for s, (n, v, p, unpaid) in sorted(acc.items(), key=lambda kv: -kv[1][0]):
    print(f"{s:8} {n:>3} orders value {v:>9} paid {p:>9} outstanding {v - p:>7} unpaid {unpaid}")
```

Output:

```text
Closed   204 orders value  13841.31 paid  13841.31 outstanding    0.00 unpaid 0
Open      24 orders value   1327.44 paid    663.80 outstanding  663.64 unpaid 0
Pending   12 orders value    854.58 paid         0 outstanding  854.58 unpaid 0
```

### FULL-I03 · Counting per order

How quickly are orders paid, and in how many payments? Print per days from `order_date` to `payment_date` the
payments and amount, then per order status the orders paid in one payment and in two.

```python
from collections import Counter, defaultdict
from datetime import date
from maplemain_stores_full import ORDERS, PAYMENTS
order = {o["order_id"]: o for o in ORDERS}
lag, amount = Counter(), defaultdict(float)
per_order = Counter()
for p in PAYMENTS:
    d = (date.fromisoformat(p["payment_date"]) - date.fromisoformat(order[p["order_id"]]["order_date"])).days
    lag[d] += 1
    amount[d] += p["paid_amount"]
    per_order[p["order_id"]] += 1
for d in sorted(lag):
    print(f"{d} day(s): {lag[d]} payments {amount[d]:>9,.2f}")
print(Counter((order[oid]["order_status"], n) for oid, n in per_order.items()))
```

Output:

```text
1 day(s): 228 payments 13,142.88
2 day(s): 32 payments  1,362.23
Counter({('Closed', 1): 175, ('Closed', 2): 29, ('Open', 1): 21, ('Open', 2): 3})
```

### FULL-I04 · Chains of lookups

For Closed orders: units and sales per department and category. Follow ORDER_ITEMS → PRODUCT_ATTRIBUTES →
PRODUCT_CATEGORIES (category) → PRODUCT_CATEGORIES (parent) with one dict per step.

```python
from collections import defaultdict
from maplemain_stores_full import ORDER_ITEMS, ORDERS, PRODUCT_ATTRIBUTES, PRODUCT_CATEGORIES
closed = {o["order_id"] for o in ORDERS if o["order_status"] == "Closed"}
cat_of = {a["product_id"]: a["category_id"] for a in PRODUCT_ATTRIBUTES}
cat = {c["category_id"]: c for c in PRODUCT_CATEGORIES}
units, sales = defaultdict(int), defaultdict(float)
for i in ORDER_ITEMS:
    if i["order_id"] in closed:
        c = cat[cat_of[i["product_id"]]]
        key = (cat[c["parent_category_id"]]["category_name"], c["category_name"])
        units[key] += i["quantity"]
        sales[key] += i["quantity"] * i["unit_price"]
for key in sorted(sales, key=lambda k: (k[0], -sales[k])):
    print(f"{key[0]:9} {key[1]:18} {units[key]:>4} units {sales[key]:>9,.2f}")
```

Output:

```text
Home      Home Decor          104 units  2,531.86
Home      Bath & Towels        27 units    492.10
Home      Cleaning             38 units    327.64
Kitchen   Kitchen & Dining    199 units  3,912.19
Lifestyle Bags & Travel       129 units  3,387.34
Lifestyle Office & Lighting    58 units  1,390.25
Lifestyle Fitness              32 units    937.47
Lifestyle Garden               29 units    623.41
Lifestyle Pet                  21 units    239.05
```

### FULL-I05 · Ratios

Order lines keep their historical price. Per department: lines, lines sold below today's `unit_price`, their share
and the average ratio line price / today's price of those lines.

```python
from collections import defaultdict
from maplemain_stores_full import ORDER_ITEMS, PRODUCT_ATTRIBUTES, PRODUCT_CATEGORIES, PRODUCTS
cat = {c["category_id"]: c for c in PRODUCT_CATEGORIES}
dept = {a["product_id"]: cat[cat[a["category_id"]]["parent_category_id"]]["category_name"] for a in PRODUCT_ATTRIBUTES}
today = {p["product_id"]: p["unit_price"] for p in PRODUCTS}
lines, ratios = defaultdict(int), defaultdict(list)
for i in ORDER_ITEMS:
    d = dept[i["product_id"]]
    lines[d] += 1
    if i["unit_price"] < today[i["product_id"]]:
        ratios[d].append(i["unit_price"] / today[i["product_id"]])
for d in sorted(lines, key=lambda d: -len(ratios[d]) / lines[d]):
    r = ratios[d]
    print(f"{d:9} lines {lines[d]:>3} below today {len(r):>3} ({100 * len(r) / lines[d]:.1f}%) avg ratio {sum(r) / len(r):.3f}")
```

Output:

```text
Kitchen   lines 171 below today  50 (29.2%) avg ratio 0.900
Lifestyle lines 227 below today  57 (25.1%) avg ratio 0.900
Home      lines 126 below today  28 (22.2%) avg ratio 0.900
```

### FULL-I06 · Set differences

Which customers never ordered? Use set difference between all customer ids and the ids in ORDERS, then print them with
region and whether they are loyalty members or have a Billing address.

```python
from maplemain_stores_full import CUSTOMER_ADDRESSES, CUSTOMERS, LOYALTY_MEMBERS, ORDERS
never = {c["customer_id"] for c in CUSTOMERS} - {o["customer_id"] for o in ORDERS}
members = {m["customer_id"] for m in LOYALTY_MEMBERS}
billing = {a["customer_id"] for a in CUSTOMER_ADDRESSES if a["address_type"] == "Billing"}
for c in sorted((c for c in CUSTOMERS if c["customer_id"] in never), key=lambda c: c["customer_code"]):
    print(c["customer_code"], f"{c['customer_name']:18}", c["region"], "member" if c["customer_id"] in members else "-",
          "billing" if c["customer_id"] in billing else "-")
print(len(never), "customers;", len(never & members), "members")
```

Output:

```text
CUS-000002 Liam Shah          South - -
CUS-000005 Amelia Kim         South - -
CUS-000018 Benjamin Davis     West - -
CUS-000045 Evelyn Nguyen      South - -
CUS-000047 Harper Clark       East - -
CUS-000086 Joseph Martinez    North - -
CUS-000096 Elijah Wilson      North - billing
CUS-000097 Sophia Bennett     East - -
CUS-000098 James Shah         West - billing
CUS-000099 Charlotte Hughes   East - billing
CUS-000100 Lucas Turner       East - -
11 customers; 0 members
```

### FULL-I07 · Date differences

For delivered shipments: per carrier, the average days from `shipped_date` to `delivered_date`, the longest, and the
late ones (more than 5 days) with their share.

```python
from collections import defaultdict
from datetime import date
from maplemain_stores_full import ORDER_FULFILLMENTS
days = defaultdict(list)
for f in ORDER_FULFILLMENTS:
    if f["fulfillment_status"] == "Delivered":
        days[f["carrier_name"]].append((date.fromisoformat(f["delivered_date"]) - date.fromisoformat(f["shipped_date"])).days)
for c, d in sorted(days.items(), key=lambda kv: sum(x > 5 for x in kv[1]) / len(kv[1])):
    late = sum(x > 5 for x in d)
    print(f"{c:16} {len(d):>3} delivered avg {sum(d) / len(d):.2f} days, max {max(d)}, late {late} ({100 * late / len(d):.1f}%)")
```

Output:

```text
Harbor Parcel     39 delivered avg 3.85 days, max 6, late 3 (7.7%)
Prairie Express   53 delivered avg 4.02 days, max 6, late 10 (18.9%)
Summit Courier    56 delivered avg 4.20 days, max 6, late 15 (26.8%)
```

### FULL-I08 · Pivot with two keys

Pivot the Closed order value by customer region (rows) and channel (columns) into a dict of dicts and print it with
the row total and the web share.

```python
from collections import defaultdict
from maplemain_stores_full import CUSTOMERS, ORDERS
CHANNEL = {"A": "Web", "B": "Store", "C": "Phone"}
region = {c["customer_id"]: c["region"] for c in CUSTOMERS}
pivot = defaultdict(lambda: dict.fromkeys(CHANNEL.values(), 0.0))
for o in ORDERS:
    if o["order_status"] == "Closed":
        pivot[region[o["customer_id"]]][CHANNEL[o["sales_channel"]]] += o["order_total"]
for r, v in sorted(pivot.items(), key=lambda kv: -sum(kv[1].values())):
    total = sum(v.values())
    print(f"{r:6} " + " ".join(f"{k} {x:>8,.2f}" for k, x in v.items()) + f" total {total:>9,.2f} web {100 * v['Web'] / total:.1f}%")
```

Output:

```text
South  Web 3,067.53 Store 1,755.20 Phone   411.43 total  5,234.16 web 58.6%
North  Web 1,974.20 Store   917.14 Phone   573.81 total  3,465.15 web 57.0%
West   Web 1,574.57 Store 1,174.08 Phone   332.22 total  3,080.87 web 51.1%
East   Web 1,168.88 Store   431.35 Phone   460.90 total  2,061.13 web 56.7%
```

### FULL-I09 · Rates

For Closed orders: per category, units sold, units returned and the return rate. Sum RETURNS per order line first;
order by rate.

```python
from collections import Counter, defaultdict
from maplemain_stores_full import ORDER_ITEMS, ORDERS, PRODUCT_ATTRIBUTES, PRODUCT_CATEGORIES, RETURNS
closed = {o["order_id"] for o in ORDERS if o["order_status"] == "Closed"}
cat = {c["category_id"]: c["category_name"] for c in PRODUCT_CATEGORIES}
category = {a["product_id"]: cat[a["category_id"]] for a in PRODUCT_ATTRIBUTES}
returned = Counter()
for r in RETURNS:
    returned[r["order_item_id"]] += r["return_quantity"]
sold, back = defaultdict(int), defaultdict(int)
for i in ORDER_ITEMS:
    if i["order_id"] in closed:
        c = category[i["product_id"]]
        sold[c] += i["quantity"]
        back[c] += returned[i["order_item_id"]]
for c in sorted(sold, key=lambda c: (-back[c] / sold[c], c)):
    print(f"{c:18} sold {sold[c]:>4} returned {back[c]:>2} ({100 * back[c] / sold[c]:.1f}%)")
```

Output:

```text
Fitness            sold   32 returned  4 (12.5%)
Bath & Towels      sold   27 returned  2 (7.4%)
Garden             sold   29 returned  2 (6.9%)
Kitchen & Dining   sold  199 returned 12 (6.0%)
Cleaning           sold   38 returned  2 (5.3%)
Bags & Travel      sold  129 returned  5 (3.9%)
Office & Lighting  sold   58 returned  1 (1.7%)
Home Decor         sold  104 returned  0 (0.0%)
Pet                sold   21 returned  0 (0.0%)
```

### FULL-I10 · Functions and tests

Write `tier(points)` (Gold ≥ 1,000, Silver ≥ 400, else Bronze) and test it on the edges. Then recompute every
member's points (`math.floor` of their Closed order totals) and print the members per tier and the points and tier
mismatches.

```python
import math
from collections import Counter, defaultdict
from maplemain_stores_full import LOYALTY_MEMBERS, ORDERS

def tier(points):
    return "Gold" if points >= 1000 else "Silver" if points >= 400 else "Bronze"

assert [tier(p) for p in (0, 399, 400, 999, 1000)] == ["Bronze", "Bronze", "Silver", "Silver", "Gold"]
spend = defaultdict(float)
for o in ORDERS:
    if o["order_status"] == "Closed":
        spend[o["customer_id"]] += o["order_total"]
points_bad = tier_bad = 0
for m in LOYALTY_MEMBERS:
    points = math.floor(round(spend[m["customer_id"]], 2))
    points_bad += m["points_balance"] != points
    tier_bad += m["tier"] != tier(points)
print(Counter(m["tier"] for m in LOYALTY_MEMBERS), "points mismatches", points_bad, "tier mismatches", tier_bad)
```

Output:

```text
Counter({'Bronze': 61, 'Silver': 2}) points mismatches 0 tier mismatches 0
```

### FULL-I11 · Self-joins

Each store has one Store Manager (`manager_employee_id` None). Count the direct reports and the active ones per
manager and print the stores whose manager has fewer than 5 active reports.

```python
from collections import Counter
from maplemain_stores_full import EMPLOYEES, STORES
store = {s["store_id"]: s["store_name"] for s in STORES}
reports, active = Counter(), Counter()
for e in EMPLOYEES:
    if e["manager_employee_id"]:
        reports[e["manager_employee_id"]] += 1
        active[e["manager_employee_id"]] += e["employment_status"] == "Active"
managers = [e for e in EMPLOYEES if e["manager_employee_id"] is None]
for m in sorted(managers, key=lambda m: (active[m["employee_id"]], store[m["store_id"]])):
    if active[m["employee_id"]] < 5:
        print(f"{store[m['store_id']]:24} {m['first_name'] + ' ' + m['last_name']:18} reports {reports[m['employee_id']]} "
              f"active {active[m['employee_id']]}")
print(len(managers), "managers")
```

Output:

```text
Maple & Main Phoenix     Isabella Morgan    reports 3 active 2
Maple & Main Pittsburgh  Scarlett Rivera    reports 3 active 2
Maple & Main Baltimore   Avery Singh        reports 4 active 3
Maple & Main Boston      Sophia Carter      reports 3 active 3
Maple & Main Madison     Noah Shah          reports 3 active 3
Maple & Main Nashville   Olivia Kim         reports 4 active 3
Maple & Main Omaha       Benjamin Rivera    reports 4 active 3
Maple & Main Raleigh     Joseph Reed        reports 3 active 3
Maple & Main Richmond    Leo Ahmed          reports 3 active 3
Maple & Main Sacramento  Mia Patel          reports 3 active 3
Maple & Main Tampa       David Martinez     reports 3 active 3
Maple & Main Wichita     Mason Morgan       reports 3 active 3
Maple & Main Atlanta     Evelyn Robinson    reports 5 active 4
Maple & Main Boise       Evelyn Singh       reports 5 active 4
Maple & Main Chicago     Mia Nguyen         reports 4 active 4
Maple & Main Dallas      Sophia Chen        reports 4 active 4
Maple & Main Denver      Alexander Parker   reports 5 active 4
Maple & Main Detroit     Ella Foster        reports 4 active 4
Maple & Main Miami       Isabella Hughes    reports 5 active 4
Maple & Main Portland    Noah Shah          reports 4 active 4
Maple & Main Seattle     Emma Martinez      reports 5 active 4
25 managers
```

### FULL-I12 · Status history

Pivot ORDER_STATUS_HISTORY into `{order_id: {status: changed_at}}` and print, for Closed orders, the average hours
Pending → Open and Open → Closed per channel.

```python
from collections import defaultdict
from datetime import datetime
from maplemain_stores_full import ORDER_STATUS_HISTORY, ORDERS
CHANNEL = {"A": "Web", "B": "Store", "C": "Phone"}
when = defaultdict(dict)
for h in ORDER_STATUS_HISTORY:
    when[h["order_id"]][h["to_status"]] = datetime.fromisoformat(h["changed_at"])
pending, open_ = defaultdict(list), defaultdict(list)
for o in ORDERS:
    w = when[o["order_id"]]
    if "Closed" in w:
        ch = CHANNEL[o["sales_channel"]]
        pending[ch].append((w["Open"] - w["Pending"]).total_seconds() / 3600)
        open_[ch].append((w["Closed"] - w["Open"]).total_seconds() / 3600)
for ch in sorted(pending):
    print(f"{ch:6} {len(pending[ch]):>3} orders pending {sum(pending[ch]) / len(pending[ch]):.1f} h "
          f"open {sum(open_[ch]) / len(open_[ch]):.1f} h")
```

Output:

```text
Phone   23 orders pending 19.2 h open 19.4 h
Store   56 orders pending 19.0 h open 17.2 h
Web    125 orders pending 18.1 h open 16.7 h
```

### FULL-I13 · Grouping with conditions

For shelves below their reorder level: per store region, the shelves, the units needed to reach the reorder level
and their value at today's price.

```python
from collections import defaultdict
from maplemain_stores_full import PRODUCTS, STORE_INVENTORY, STORES
region = {s["store_id"]: s["region"] for s in STORES}
price = {p["product_id"]: p["unit_price"] for p in PRODUCTS}
acc = defaultdict(lambda: [0, 0, 0.0])
for i in STORE_INVENTORY:
    short = i["reorder_level"] - i["quantity_on_hand"]
    if short > 0:
        a = acc[region[i["store_id"]]]
        a[0] += 1
        a[1] += short
        a[2] += short * price[i["product_id"]]
for r, (n, units, value) in sorted(acc.items(), key=lambda kv: -kv[1][1]):
    print(f"{r:6} shelves {n:>2} units short {units:>3} value {value:>9,.2f}")
print("shelves below reorder:", sum(a[0] for a in acc.values()))
```

Output:

```text
South  shelves 29 units short 227 value  5,379.80
West   shelves 24 units short 184 value  3,993.80
North  shelves 13 units short  73 value  1,861.30
East   shelves  8 units short  50 value    803.95
shelves below reorder: 74
```

### FULL-I14 · Averages with a threshold

Per brand with at least three reviews: reviews, average rating and the 1- and 2-star reviews, lowest average
first.

```python
from collections import defaultdict
from maplemain_stores_full import PRODUCT_ATTRIBUTES, PRODUCT_REVIEWS
brand = {a["product_id"]: a["brand"] for a in PRODUCT_ATTRIBUTES}
ratings = defaultdict(list)
for r in PRODUCT_REVIEWS:
    ratings[brand[r["product_id"]]].append(r["rating"])
keep = {b: r for b, r in ratings.items() if len(r) >= 3}
for b, r in sorted(keep.items(), key=lambda kv: (sum(kv[1]) / len(kv[1]), kv[0])):
    print(f"{b:14} {len(r):>2} reviews avg {sum(r) / len(r):.2f} low {sum(x <= 2 for x in r)}")
```

Output:

```text
Laurel Creek    5 reviews avg 3.20 low 1
Juniper Hill    7 reviews avg 3.57 low 2
Prairie Creek  12 reviews avg 3.67 low 3
Aspen Crest     3 reviews avg 4.00 low 0
Copper Trail    8 reviews avg 4.00 low 1
Elm Grove       5 reviews avg 4.00 low 1
Willow Brook    4 reviews avg 4.00 low 0
Cedar Grove     4 reviews avg 4.25 low 0
Riverbend       6 reviews avg 4.33 low 1
Meadow Glen     8 reviews avg 4.38 low 0
Redwood         3 reviews avg 4.67 low 0
```

### FULL-I15 · Bucketing

Bucket the customers by number of orders: `0`, `1`, `2-3`, `4+`. Print per bucket the customers and the value they
ordered. Write a small `bucket(n)` function.

```python
from collections import Counter, defaultdict
from maplemain_stores_full import CUSTOMERS, ORDERS

def bucket(n):
    return "0" if n == 0 else "1" if n == 1 else "2-3" if n <= 3 else "4+"

orders, value = Counter(), defaultdict(float)
for o in ORDERS:
    orders[o["customer_id"]] += 1
    value[o["customer_id"]] += o["order_total"]
customers, total = Counter(), defaultdict(float)
for c in CUSTOMERS:
    b = bucket(orders[c["customer_id"]])
    customers[b] += 1
    total[b] += value[c["customer_id"]]
for b in ("0", "1", "2-3", "4+"):
    print(f"{b:3} {customers[b]:>3} customers {total[b]:>9,.2f}")
```

Output:

```text
0    11 customers      0.00
1    20 customers    911.06
2-3  47 customers  7,688.53
4+   22 customers  7,423.74
```

## Advanced

### FULL-A01 · Auditing rules

`LOYAL524` is for loyalty members only. Find the orders that used it although the customer is not a member, and
print reference, date, customer and total, with the count and the value.

```python
from maplemain_stores_full import CUSTOMERS, LOYALTY_MEMBERS, ORDER_PROMOTIONS, ORDERS, PROMOTIONS
loyal = next(p["promotion_id"] for p in PROMOTIONS if p["promotion_code"] == "LOYAL524")
members = {m["customer_id"] for m in LOYALTY_MEMBERS}
name = {c["customer_id"]: c["customer_name"] for c in CUSTOMERS}
order = {o["order_id"]: o for o in ORDERS}
bad = sorted((order[op["order_id"]] for op in ORDER_PROMOTIONS
              if op["promotion_id"] == loyal and order[op["order_id"]]["customer_id"] not in members),
             key=lambda o: (o["order_date"], o["order_reference"]))
for o in bad:
    print(o["order_reference"], o["order_date"], f"{name[o['customer_id']]:18}", o["order_total"])
print(len(bad), "orders", round(sum(o["order_total"] for o in bad), 2))
```

**Note:** A real finding in the data: 14 orders got the member discount without a membership.

Output:

```text
RET-20240107-00005 2024-01-07 Samuel Singh       74.0
RET-20240303-00042 2024-03-03 Charlotte Brooks   82.45
RET-20240309-00046 2024-03-09 Scarlett Lewis     30.0
RET-20240312-00048 2024-03-12 Grace Wilson       17.55
RET-20240601-00101 2024-06-01 Scarlett Lewis     73.45
RET-20240623-00115 2024-06-23 Noah Turner        85.21
RET-20240705-00123 2024-07-05 James Turner       72.35
RET-20240711-00127 2024-07-11 James Turner       8.95
RET-20240824-00156 2024-08-24 Chloe Wilson       86.06
RET-20240901-00161 2024-09-01 Olivia Reed        48.45
RET-20240907-00165 2024-09-07 Harper Nguyen      19.5
RET-20241030-00200 2024-10-30 Ethan Rivera       49.9
RET-20241102-00202 2024-11-02 James Turner       199.8
RET-20241212-00228 2024-12-12 Ella Lewis         78.3
14 orders 925.97
```

### FULL-A02 · Data quality findings

Find the employees hired before their store opened. Per store: the employees and the largest gap in days, and the
total.

```python
from collections import defaultdict
from datetime import date
from maplemain_stores_full import EMPLOYEES, STORES
store = {s["store_id"]: s for s in STORES}
gaps = defaultdict(list)
for e in EMPLOYEES:
    s = store[e["store_id"]]
    if e["hire_date"] < s["opened_date"]:
        gaps[s["store_name"]].append((date.fromisoformat(s["opened_date"]) - date.fromisoformat(e["hire_date"])).days)
for s, g in sorted(gaps.items(), key=lambda kv: (-len(kv[1]), kv[0]))[:8]:
    print(f"{s:24} {len(g)} employees, up to {max(g)} days early")
print("total", sum(len(g) for g in gaps.values()), "in", len(gaps), "stores")
```

**Note:** Either staff moved from another store and kept their first hire date, or the hire dates are wrong: a question for HR.

Output:

```text
Maple & Main Baltimore   5 employees, up to 2345 days early
Maple & Main Portland    4 employees, up to 2787 days early
Maple & Main Seattle     4 employees, up to 2089 days early
Maple & Main Tulsa       4 employees, up to 1444 days early
Maple & Main Detroit     3 employees, up to 3748 days early
Maple & Main Nashville   3 employees, up to 2469 days early
Maple & Main Atlanta     2 employees, up to 2227 days early
Maple & Main Austin      2 employees, up to 1081 days early
total 41 in 18 stores
```

### FULL-A03 · Money rules with Decimal

Check every return: `refund_amount` = `return_quantity` × the line `unit_price` (with `Decimal`), the quantity never
exceeds the line quantity, and the order is Closed. Print the returns checked and the problems by kind, then the
refunds per reason.

```python
from collections import Counter, defaultdict
from decimal import Decimal
from maplemain_stores_full import ORDER_ITEMS, ORDERS, RETURNS
line = {i["order_item_id"]: i for i in ORDER_ITEMS}
status = {o["order_id"]: o["order_status"] for o in ORDERS}
problems = Counter()
refunds = defaultdict(Decimal)
for r in RETURNS:
    i = line[r["order_item_id"]]
    problems["refund"] += Decimal(str(r["refund_amount"])) != r["return_quantity"] * Decimal(str(i["unit_price"]))
    problems["quantity"] += r["return_quantity"] > i["quantity"]
    problems["not closed"] += status[i["order_id"]] != "Closed"
    refunds[r["return_reason"]] += Decimal(str(r["refund_amount"]))
print("returns", len(RETURNS), dict(problems))
for reason, v in sorted(refunds.items(), key=lambda kv: -kv[1]):
    print(f"  {reason:20} {v}")
```

Output:

```text
returns 22 {'refund': 0, 'quantity': 0, 'not closed': 0}
  Not as described     192.16
  Defective            168.81
  Wrong size           146.25
  Changed mind         102.86
  Damaged in transit   49.91
```

### FULL-A04 · Top N per group

For Closed orders, rank the products inside their department by sales and print the top three of each department.
Group into a dict of lists and sort each list once.

```python
from collections import defaultdict
from maplemain_stores_full import ORDER_ITEMS, ORDERS, PRODUCT_ATTRIBUTES, PRODUCT_CATEGORIES, PRODUCTS
closed = {o["order_id"] for o in ORDERS if o["order_status"] == "Closed"}
cat = {c["category_id"]: c for c in PRODUCT_CATEGORIES}
dept = {a["product_id"]: cat[cat[a["category_id"]]["parent_category_id"]]["category_name"] for a in PRODUCT_ATTRIBUTES}
name = {p["product_id"]: p["product_name"] for p in PRODUCTS}
sales = defaultdict(float)
for i in ORDER_ITEMS:
    if i["order_id"] in closed:
        sales[i["product_id"]] += i["quantity"] * i["unit_price"]
groups = defaultdict(list)
for pid, v in sales.items():
    groups[dept[pid]].append((-v, name[pid]))
for d in sorted(groups):
    for rank, (v, n) in enumerate(sorted(groups[d])[:3], 1):
        print(f"{d:9} {rank} {n:36} {-v:>7,.2f}")
```

Output:

```text
Home      1 Fleece Throw 150cm - Sage             514.05
Home      2 Fleece Throw 150cm - Slate            345.00
Home      3 Linen Cushion Cover 45cm - Sage       250.87
Kitchen   1 Lunch Tote 8L - Sand                  263.95
Kitchen   2 Lunch Tote 8L - Sage                  241.00
Kitchen   3 Cotton Table Runner - Sand            232.65
Lifestyle 1 Canvas Daypack 20L - Slate            484.53
Lifestyle 2 LED Desk Lamp - Slate                 399.50
Lifestyle 3 Canvas Daypack 20L - Sand             394.61
```

### FULL-A05 · Running totals

Per month: Closed and Open order value, the running total with `itertools.accumulate` and the change from the
previous month in percent (`None` for the first).

```python
from collections import defaultdict
from itertools import accumulate
from maplemain_stores_full import ORDERS
value = defaultdict(float)
for o in ORDERS:
    if o["order_status"] in ("Closed", "Open"):
        value[o["order_date"][:7]] += o["order_total"]
months = sorted(value)
prev = None
for m, run in zip(months, accumulate(value[m] for m in months)):
    change = None if prev is None else f"{100 * (value[m] - prev) / prev:+.1f}%"
    print(f"{m} {value[m]:>8,.2f} {run:>10,.2f} {change}")
    prev = value[m]
```

Output:

```text
2024-01 1,297.92   1,297.92 None
2024-02 1,356.51   2,654.43 +4.5%
2024-03 1,218.10   3,872.53 -10.2%
2024-04 1,294.45   5,166.98 +6.3%
2024-05 1,334.07   6,501.05 +3.1%
2024-06 1,771.64   8,272.69 +32.8%
2024-07 1,414.13   9,686.82 -20.2%
2024-08 1,416.20  11,103.02 +0.1%
2024-09   934.22  12,037.24 -34.0%
2024-10 1,437.78  13,475.02 +53.9%
2024-11 1,243.04  14,718.06 -13.5%
2024-12   450.69  15,168.75 -63.7%
```

### FULL-A06 · Pairs in sequence

Sort each customer's orders by date and use `itertools.pairwise` for the days between consecutive orders. Per region:
customers with a repeat order, the average gap and the shortest and longest gap.

```python
from collections import defaultdict
from datetime import date
from itertools import pairwise
from maplemain_stores_full import CUSTOMERS, ORDERS
dates = defaultdict(list)
for o in ORDERS:
    dates[o["customer_id"]].append((o["order_date"], o["order_id"]))
region = {c["customer_id"]: c["region"] for c in CUSTOMERS}
gaps, who = defaultdict(list), defaultdict(set)
for cid, ds in dates.items():
    for (a, _), (b, _) in pairwise(sorted(ds)):
        gaps[region[cid]].append((date.fromisoformat(b) - date.fromisoformat(a)).days)
        who[region[cid]].add(cid)
for r in sorted(gaps, key=lambda r: sum(gaps[r]) / len(gaps[r])):
    g = gaps[r]
    print(f"{r:6} customers {len(who[r]):>2} avg gap {sum(g) / len(g):.1f} days, {min(g)}..{max(g)}")
```

Output:

```text
West   customers 16 avg gap 72.4 days, 2..281
North  customers 18 avg gap 76.3 days, 5..284
East   customers 10 avg gap 76.7 days, 5..243
South  customers 25 avg gap 87.5 days, 2..320
```

### FULL-A07 · Combinations

Which categories are bought together? For each order take the set of its categories and count every pair with
`itertools.combinations(sorted(cats), 2)`. Print the ten most frequent pairs.

```python
from collections import Counter, defaultdict
from itertools import combinations
from maplemain_stores_full import ORDER_ITEMS, PRODUCT_ATTRIBUTES, PRODUCT_CATEGORIES
cat = {c["category_id"]: c["category_name"] for c in PRODUCT_CATEGORIES}
category = {a["product_id"]: cat[a["category_id"]] for a in PRODUCT_ATTRIBUTES}
baskets = defaultdict(set)
for i in ORDER_ITEMS:
    baskets[i["order_id"]].add(category[i["product_id"]])
pairs = Counter(p for cats in baskets.values() for p in combinations(sorted(cats), 2))
for (a, b), n in sorted(pairs.items(), key=lambda kv: (-kv[1], kv[0]))[:10]:
    print(f"{a:18} + {b:18} {n}")
```

Output:

```text
Bags & Travel      + Kitchen & Dining   36
Home Decor         + Kitchen & Dining   35
Bags & Travel      + Home Decor         26
Kitchen & Dining   + Office & Lighting  19
Garden             + Kitchen & Dining   12
Fitness            + Kitchen & Dining   11
Kitchen & Dining   + Pet                11
Cleaning           + Kitchen & Dining   10
Bags & Travel      + Garden             9
Bags & Travel      + Office & Lighting  9
```

### FULL-A08 · Heaps

Use `heapq.nlargest` for the five customers with the most Closed value and print their region, orders, value and
loyalty tier (or `-`).

```python
import heapq
from collections import Counter, defaultdict
from maplemain_stores_full import CUSTOMERS, LOYALTY_MEMBERS, ORDERS
value, orders = defaultdict(float), Counter()
for o in ORDERS:
    if o["order_status"] == "Closed":
        value[o["customer_id"]] += o["order_total"]
        orders[o["customer_id"]] += 1
customer = {c["customer_id"]: c for c in CUSTOMERS}
tier = {m["customer_id"]: m["tier"] for m in LOYALTY_MEMBERS}
for cid in heapq.nlargest(5, value, key=lambda k: (value[k], -k)):
    c = customer[cid]
    print(f"{c['customer_name']:18} {c['region']:6} orders {orders[cid]} value {value[cid]:7.2f} {tier.get(cid, '-')}")
```

Output:

```text
Evelyn Robinson    East   orders 6 value  548.66 Silver
Grace Morgan       North  orders 5 value  464.36 Silver
Lucas Garcia       South  orders 5 value  395.35 Bronze
Grace Shah         South  orders 7 value  394.32 Bronze
Lucas Walker       South  orders 4 value  390.96 Bronze
```

### FULL-A09 · Bucketing with bisect

On-time delivery: per quarter of `shipped_date` and carrier, the share of delivered shipments that arrived within 5
days. Find the quarter with `bisect.bisect_right([4, 7, 10], month) + 1`.

```python
from bisect import bisect_right
from collections import defaultdict
from datetime import date
from maplemain_stores_full import ORDER_FULFILLMENTS
on_time = defaultdict(list)
for f in ORDER_FULFILLMENTS:
    if f["fulfillment_status"] == "Delivered":
        q = bisect_right([4, 7, 10], int(f["shipped_date"][5:7])) + 1
        days = (date.fromisoformat(f["delivered_date"]) - date.fromisoformat(f["shipped_date"])).days
        on_time[(q, f["carrier_name"])].append(days <= 5)
carriers = sorted({c for _, c in on_time})
print("   ", "  ".join(f"{c:>15}" for c in carriers))
for q in range(1, 5):
    print(f"Q{q} ", "  ".join(f"{100 * sum(on_time[(q, c)]) / len(on_time[(q, c)]):>14.1f}%" for c in carriers))
```

Output:

```text
      Harbor Parcel  Prairie Express   Summit Courier
Q1           100.0%            92.9%            76.2%
Q2           100.0%            70.6%            66.7%
Q3            90.9%            76.9%            83.3%
Q4            66.7%            88.9%             0.0%
```

### FULL-A10 · Recursion

Write a recursive `path(category_id)` that returns `Home > Bath & Towels` by walking up `parent_category_id`. Print
the path of every leaf category with its products and their Closed sales.

```python
from collections import defaultdict
from maplemain_stores_full import ORDER_ITEMS, ORDERS, PRODUCT_ATTRIBUTES, PRODUCT_CATEGORIES
cat = {c["category_id"]: c for c in PRODUCT_CATEGORIES}

def path(cid):
    c = cat[cid]
    return c["category_name"] if c["parent_category_id"] is None else path(c["parent_category_id"]) + " > " + c["category_name"]

closed = {o["order_id"] for o in ORDERS if o["order_status"] == "Closed"}
sales = defaultdict(float)
for i in ORDER_ITEMS:
    if i["order_id"] in closed:
        sales[i["product_id"]] += i["quantity"] * i["unit_price"]
products, total = defaultdict(int), defaultdict(float)
for a in PRODUCT_ATTRIBUTES:
    products[path(a["category_id"])] += 1
    total[path(a["category_id"])] += sales[a["product_id"]]
for p in sorted(products):
    print(f"{p:30} {products[p]:>2} products {total[p]:>9,.2f}")
```

Output:

```text
Home > Bath & Towels            5 products    492.10
Home > Cleaning                 5 products    327.64
Home > Home Decor              15 products  2,531.86
Kitchen > Kitchen & Dining     30 products  3,912.19
Lifestyle > Bags & Travel      20 products  3,387.34
Lifestyle > Fitness             5 products    937.47
Lifestyle > Garden              5 products    623.41
Lifestyle > Office & Lighting  10 products  1,390.25
Lifestyle > Pet                 5 products    239.05
```

### FULL-A11 · Dataclasses

Define a `@dataclass Order` with `reference`, `status`, `channel`, `total` (Decimal), `paid` (Decimal) and
`promotion` (code or None), and the properties `outstanding` and `fully_paid`. Build one per order and print the Open
orders with the most outstanding (top five), and check that every Closed order is fully paid and no Pending order is.

```python
from collections import defaultdict
from dataclasses import dataclass
from decimal import Decimal
from maplemain_stores_full import ORDER_PROMOTIONS, ORDERS, PAYMENTS, PROMOTIONS

@dataclass
class Order:
    reference: str
    status: str
    channel: str
    total: Decimal
    paid: Decimal
    promotion: str | None

    @property
    def outstanding(self):
        return self.total - self.paid

    @property
    def fully_paid(self):
        return self.outstanding == 0

paid = defaultdict(Decimal)
for p in PAYMENTS:
    paid[p["order_id"]] += Decimal(str(p["paid_amount"]))
code = {p["promotion_id"]: p["promotion_code"] for p in PROMOTIONS}
promo = {op["order_id"]: code[op["promotion_id"]] for op in ORDER_PROMOTIONS}
orders = [Order(o["order_reference"], o["order_status"], o["sales_channel"], Decimal(str(o["order_total"])),
                paid[o["order_id"]], promo.get(o["order_id"])) for o in ORDERS]
for o in sorted((o for o in orders if o.status == "Open"), key=lambda o: -o.outstanding)[:5]:
    print(o.reference, o.channel, o.total, "paid", o.paid, "outstanding", o.outstanding, o.promotion)
assert all(o.fully_paid for o in orders if o.status == "Closed")
assert not any(o.fully_paid for o in orders if o.status == "Pending")
print("open outstanding", sum(o.outstanding for o in orders if o.status == "Open"))
```

Output:

```text
RET-20241112-00208 B 122.85 paid 61.43 outstanding 61.42 None
RET-20241121-00214 B 117.83 paid 58.92 outstanding 58.91 None
RET-20241115-00210 A 91.91 paid 45.96 outstanding 45.95 None
RET-20241127-00218 B 84.45 paid 42.23 outstanding 42.22 None
RET-20241212-00228 A 78.3 paid 39.15 outstanding 39.15 LOYAL524
open outstanding 663.64
```

### FULL-A12 · Generators

Write a generator `missed(promotions, orders)` that yields `(code, order)` for every order placed inside a seasonal
promotion window (all but `LOYAL524`) that used no promotion. Count the missed orders and their value per code.

```python
from collections import defaultdict
from maplemain_stores_full import ORDER_PROMOTIONS, ORDERS, PROMOTIONS

def missed(promotions, orders):
    used = {op["order_id"] for op in ORDER_PROMOTIONS}
    for p in promotions:
        if p["promotion_code"] == "LOYAL524":
            continue
        for o in orders:
            if p["start_date"] <= o["order_date"] <= p["end_date"] and o["order_id"] not in used:
                yield p["promotion_code"], o

n, value = defaultdict(int), defaultdict(float)
for code, o in missed(sorted(PROMOTIONS, key=lambda p: p["start_date"]), ORDERS):
    n[code] += 1
    value[code] += o["order_total"]
for code in n:
    print(f"{code:12} {n[code]:>2} orders {value[code]:>8,.2f}")
```

Output:

```text
NEWYEAR24     7 orders   512.41
VALENTINE24   5 orders   395.88
SPRING24     11 orders   453.88
MOTHERS24     3 orders   300.31
SUMMER24      9 orders 1,063.44
BTS24        10 orders   663.31
LABORDAY24    1 orders    62.47
FALL24        8 orders   763.06
BLACKFRI24    1 orders    35.85
HOLIDAY24     6 orders   302.17
CLEARANCE24   4 orders   386.13
```

### FULL-A13 · Nested JSON

Write `order_document(order_id)` returning one order as a nested dict: reference, date, channel, status, `customer`
(name, region, tier), `lines` (sku, product, quantity, price, `returned`), `payments`, `promotion`, `fulfillment`
(type, store, carrier, shipped, delivered) and `reviews`. Dump the order with the most lines (ties: the lowest id) to
`order.json`, load it back and check the lines add up to the total.

```python
import json
from collections import defaultdict
from decimal import Decimal
from maplemain_stores_full import (CUSTOMERS, LOYALTY_MEMBERS, ORDER_FULFILLMENTS, ORDER_ITEMS, ORDER_PROMOTIONS,
                                   ORDERS, PAYMENTS, PRODUCT_REVIEWS, PRODUCTS, PROMOTIONS, RETURNS, STORES)
order = {o["order_id"]: o for o in ORDERS}
customer = {c["customer_id"]: c for c in CUSTOMERS}
tier = {m["customer_id"]: m["tier"] for m in LOYALTY_MEMBERS}
product = {p["product_id"]: p for p in PRODUCTS}
returned = defaultdict(int)
for r in RETURNS:
    returned[r["order_item_id"]] += r["return_quantity"]
lines, pays, reviews = defaultdict(list), defaultdict(list), defaultdict(list)
for i in ORDER_ITEMS:
    lines[i["order_id"]].append(i)
for p in PAYMENTS:
    pays[p["order_id"]].append({"date": p["payment_date"], "amount": p["paid_amount"]})
line_order = {i["order_item_id"]: i["order_id"] for i in ORDER_ITEMS}
for r in PRODUCT_REVIEWS:
    reviews[line_order[r["order_item_id"]]].append({"sku": product[r["product_id"]]["sku"], "rating": r["rating"]})
code = {p["promotion_id"]: p["promotion_code"] for p in PROMOTIONS}
promo = {op["order_id"]: code[op["promotion_id"]] for op in ORDER_PROMOTIONS}
fulfil = {f["order_id"]: f for f in ORDER_FULFILLMENTS}
store = {s["store_id"]: s["store_name"] for s in STORES}

def order_document(oid):
    o, c, f = order[oid], customer[order[oid]["customer_id"]], fulfil.get(oid)
    return {"reference": o["order_reference"], "date": o["order_date"], "channel": o["sales_channel"],
            "status": o["order_status"], "total": o["order_total"],
            "customer": {"name": c["customer_name"], "region": c["region"], "tier": tier.get(c["customer_id"])},
            "lines": [{"sku": product[i["product_id"]]["sku"], "product": product[i["product_id"]]["product_name"],
                       "quantity": i["quantity"], "price": i["unit_price"], "returned": returned[i["order_item_id"]]}
                      for i in lines[oid]],
            "payments": pays[oid], "promotion": promo.get(oid),
            "fulfillment": f and {"type": f["fulfillment_type"], "store": store[f["store_id"]],
                                  "carrier": f["carrier_name"], "shipped": f["shipped_date"],
                                  "delivered": f["delivered_date"]},
            "reviews": reviews[oid]}

biggest = max(lines, key=lambda k: (len(lines[k]), -k))
with open("order.json", "w", encoding="utf-8") as fh:
    json.dump(order_document(biggest), fh, indent=2)
with open("order.json", encoding="utf-8") as fh:
    doc = json.load(fh)
print(doc["reference"], doc["customer"], len(doc["lines"]), "lines", doc["fulfillment"]["type"], doc["promotion"])
assert sum(Decimal(str(l["price"])) * l["quantity"] for l in doc["lines"]) == Decimal(str(doc["total"]))
print(json.dumps(doc["payments"]))
```

Output:

```text
RET-20240110-00007 {'name': 'Amelia Hughes', 'region': 'South', 'tier': 'Bronze'} 4 lines InStore None
[{"date": "2024-01-11", "amount": 66.04}, {"date": "2024-01-12", "amount": 99.06}]
```

### FULL-A14 · Splitting into quartiles

Rank the customers with a Closed order by their Closed value and split them into four groups like SQL's `NTILE(4)`
(the first groups take the extra customers). Per quartile: customers, value, share of all value, average orders and
loyalty members.

```python
from collections import Counter, defaultdict
from maplemain_stores_full import LOYALTY_MEMBERS, ORDERS
value, orders = defaultdict(float), Counter()
for o in ORDERS:
    if o["order_status"] == "Closed":
        value[o["customer_id"]] += o["order_total"]
        orders[o["customer_id"]] += 1
ranked = sorted(value, key=lambda k: (-value[k], k))
size, extra = divmod(len(ranked), 4)
members = {m["customer_id"] for m in LOYALTY_MEMBERS}
total, start = sum(value.values()), 0
for q in range(1, 5):
    group = ranked[start:start + size + (q <= extra)]
    start += len(group)
    v = sum(value[c] for c in group)
    print(f"Q{q} {len(group)} customers {v:>8,.2f} ({100 * v / total:.1f}%) avg orders "
          f"{sum(orders[c] for c in group) / len(group):.2f} members {len(set(group) & members)}")
```

Output:

```text
Q1 22 customers 7,107.44 (51.3%) avg orders 3.82 members 19
Q2 22 customers 3,719.75 (26.9%) avg orders 2.55 members 17
Q3 21 customers 2,147.60 (15.5%) avg orders 1.90 members 12
Q4 21 customers   866.52 (6.3%) avg orders 1.14 members 15
```

### FULL-A15 · Merging two event lists

Measure the days from delivery (`delivered_date`; in-store orders are delivered on the day) to each review and each
return. Build one list of `(event, fulfillment_type, days)` from both tables and print per event and type: events,
average, fastest, slowest, and how many came before delivery.

```python
from collections import defaultdict
from datetime import date
from maplemain_stores_full import ORDER_FULFILLMENTS, ORDER_ITEMS, PRODUCT_REVIEWS, RETURNS
order_of = {i["order_item_id"]: i["order_id"] for i in ORDER_ITEMS}
fulfil = {f["order_id"]: f for f in ORDER_FULFILLMENTS}

def days(item_id, when):
    f = fulfil[order_of[item_id]]
    return f["fulfillment_type"], (date.fromisoformat(when) - date.fromisoformat(f["delivered_date"])).days

events = [("Review", *days(r["order_item_id"], r["review_date"])) for r in PRODUCT_REVIEWS] + \
         [("Return", *days(r["order_item_id"], r["return_date"])) for r in RETURNS]
groups = defaultdict(list)
for ev, kind, d in events:
    groups[(ev, kind)].append(d)
for (ev, kind), d in sorted(groups.items()):
    print(f"{ev:6} {kind:7} {len(d):>2} events avg {sum(d) / len(d):.1f} days, {min(d)}..{max(d)}, "
          f"before delivery {sum(x < 0 for x in d)}")
```

Output:

```text
Return InStore  7 events avg 16.9 days, 7..25, before delivery 0
Return Ship    15 events avg 17.4 days, 8..28, before delivery 0
Review InStore 20 events avg 17.9 days, 1..36, before delivery 0
Review Ship    48 events avg 21.5 days, 1..40, before delivery 0
```

## Expert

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

```python
import csv
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal
from maplemain_stores_full import (CUSTOMERS, LOYALTY_MEMBERS, ORDER_FULFILLMENTS, ORDER_ITEMS, ORDER_PROMOTIONS,
                                   ORDERS, PAYMENTS, PROMOTIONS, RETURNS, STORES)
CHANNEL = {"A": "Web", "B": "Store", "C": "Phone"}

def order_facts():
    customer = {c["customer_id"]: c for c in CUSTOMERS}
    tier = {m["customer_id"]: m["tier"] for m in LOYALTY_MEMBERS}
    lines, units = Counter(), Counter()
    order_of = {}
    for i in ORDER_ITEMS:
        lines[i["order_id"]] += 1
        units[i["order_id"]] += i["quantity"]
        order_of[i["order_item_id"]] = i["order_id"]
    paid = defaultdict(Decimal)
    for p in PAYMENTS:
        paid[p["order_id"]] += Decimal(str(p["paid_amount"]))
    returned, refunded = Counter(), defaultdict(Decimal)
    for r in RETURNS:
        returned[order_of[r["order_item_id"]]] += r["return_quantity"]
        refunded[order_of[r["order_item_id"]]] += Decimal(str(r["refund_amount"]))
    code = {p["promotion_id"]: p["promotion_code"] for p in PROMOTIONS}
    promo = {op["order_id"]: code[op["promotion_id"]] for op in ORDER_PROMOTIONS}
    fulfil = {f["order_id"]: f for f in ORDER_FULFILLMENTS}
    store = {s["store_id"]: s["store_name"] for s in STORES}
    rows = []
    for o in ORDERS:
        oid, c, f = o["order_id"], customer[o["customer_id"]], fulfil.get(o["order_id"])
        total = Decimal(str(o["order_total"]))
        delivered = f and f["delivered_date"]
        rows.append({"order_id": oid, "reference": o["order_reference"], "order_date": o["order_date"],
                     "channel": CHANNEL[o["sales_channel"]], "status": o["order_status"],
                     "customer": c["customer_name"], "region": c["region"], "loyalty_tier": tier.get(c["customer_id"]),
                     "lines": lines[oid], "units": units[oid], "total": total, "paid": paid[oid],
                     "outstanding": total - paid[oid], "promotion": promo.get(oid),
                     "fulfillment_type": f and f["fulfillment_type"], "store": f and store[f["store_id"]],
                     "carrier": f and f["carrier_name"],
                     "delivery_days": (date.fromisoformat(delivered) - date.fromisoformat(f["shipped_date"])).days
                     if delivered else None,
                     "units_returned": returned[oid], "refunded": refunded[oid]})
    return rows

rows = order_facts()
with open("order_facts.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
per = defaultdict(lambda: [0, Decimal(0), Decimal(0), Decimal(0), 0])
for r in rows:
    p = per[r["channel"]]
    p[0] += 1
    p[1] += r["total"]
    p[2] += r["paid"]
    p[3] += r["refunded"]
    p[4] += r["promotion"] is not None
for ch, (n, v, pd, rf, pr) in sorted(per.items(), key=lambda kv: -kv[1][1]):
    print(f"{ch:6} orders {n:>3} value {v:>8} paid {pd:>8} refunded {rf:>6} promo {100 * pr / n:.1f}%")

assert len(rows) == 240
assert sum(r["total"] for r in rows) == Decimal("16023.33")
assert sum(r["outstanding"] for r in rows) == Decimal("1518.22")
assert sum(r["outstanding"] for r in rows if r["status"] == "Closed") == 0
assert sum(r["refunded"] for r in rows) == Decimal("659.99")
print("all checks passed")
```

Output:

```text
Web    orders 147 value  9053.00 paid  8032.51 refunded 444.38 promo 40.1%
Store  orders  67 value  5071.37 paid  4652.39 refunded 215.61 promo 40.3%
Phone  orders  26 value  1898.96 paid  1820.21 refunded      0 promo 34.6%
all checks passed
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

```python
from collections import Counter, defaultdict
from datetime import date
from maplemain_stores_full import EMPLOYEES, ORDER_FULFILLMENTS, ORDERS, PRODUCTS, STORE_INVENTORY, STORES

def flag(s):
    if s["below_reorder"] >= 5:
        return "Restock"
    if s["late_deliveries"] >= 3:
        return "Delivery"
    return "OK"

def scorecard():
    total = {o["order_id"]: o["order_total"] for o in ORDERS}
    orders, value, late = Counter(), defaultdict(float), Counter()
    for f in ORDER_FULFILLMENTS:
        orders[f["store_id"]] += 1
        value[f["store_id"]] += total[f["order_id"]]
        if f["delivered_date"]:
            late[f["store_id"]] += (date.fromisoformat(f["delivered_date"]) - date.fromisoformat(f["shipped_date"])).days > 5
    staff = Counter(e["store_id"] for e in EMPLOYEES if e["employment_status"] == "Active")
    price = {p["product_id"]: p["unit_price"] for p in PRODUCTS}
    ranged, units, shelf_value, below = Counter(), Counter(), defaultdict(float), Counter()
    for i in STORE_INVENTORY:
        sid = i["store_id"]
        ranged[sid] += 1
        units[sid] += i["quantity_on_hand"]
        shelf_value[sid] += i["quantity_on_hand"] * price[i["product_id"]]
        below[sid] += i["quantity_on_hand"] < i["reorder_level"]
    cards = []
    for s in STORES:
        sid = s["store_id"]
        c = {"store": s["store_name"], "region": s["region"], "format": s["store_format"],
             "orders_fulfilled": orders[sid], "value": round(value[sid], 2), "active_staff": staff[sid],
             "ranged": ranged[sid], "shelf_units": units[sid], "shelf_value": round(shelf_value[sid], 2),
             "below_reorder": below[sid], "late_deliveries": late[sid]}
        c["flag"] = flag(c)
        cards.append(c)
    return cards

cards = scorecard()
print(Counter(c["flag"] for c in cards))
flagged = sorted((c for c in cards if c["flag"] != "OK"), key=lambda c: (c["flag"] != "Restock", -c["value"]))
for c in flagged:
    print(f"{c['store']:24} {c['flag']:8} below reorder {c['below_reorder']} late {c['late_deliveries']} "
          f"value {c['value']:>7,.2f} staff {c['active_staff']}")

assert len(cards) == 25 and sum(c["below_reorder"] for c in cards) == 74
assert sum(c["orders_fulfilled"] for c in cards) == len(ORDER_FULFILLMENTS)
assert len(flagged) == 6 and flagged[0]["store"] == "Maple & Main Denver"
assert flag({"below_reorder": 4, "late_deliveries": 3}) == "Delivery"
print("all checks passed")
```

Output:

```text
Counter({'OK': 19, 'Restock': 4, 'Delivery': 2})
Maple & Main Denver      Restock  below reorder 5 late 2 value  773.54 staff 5
Maple & Main Dallas      Restock  below reorder 5 late 1 value  622.79 staff 5
Maple & Main Tulsa       Restock  below reorder 6 late 0 value  545.53 staff 6
Maple & Main Phoenix     Restock  below reorder 5 late 1 value  217.79 staff 3
Maple & Main Atlanta     Delivery below reorder 1 late 3 value  527.73 staff 5
Maple & Main Seattle     Delivery below reorder 4 late 3 value  460.31 staff 5
all checks passed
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

```python
import csv
from collections import Counter, defaultdict
from maplemain_stores_full import (CUSTOMER_ADDRESSES, CUSTOMERS, LOYALTY_MEMBERS, ORDER_ITEMS, ORDERS, PAYMENTS,
                                   PRODUCT_REVIEWS, RETURNS)

def customer_360():
    state = {a["customer_id"]: a["state"] for a in CUSTOMER_ADDRESSES if a["is_primary"]}
    billing = {a["customer_id"] for a in CUSTOMER_ADDRESSES if a["address_type"] == "Billing"}
    member = {m["customer_id"]: m for m in LOYALTY_MEMBERS}
    cust_of = {o["order_id"]: o["customer_id"] for o in ORDERS}
    orders, closed, open_, dates = Counter(), defaultdict(float), defaultdict(float), defaultdict(list)
    for o in ORDERS:
        cid = o["customer_id"]
        orders[cid] += 1
        dates[cid].append(o["order_date"])
        if o["order_status"] == "Closed":
            closed[cid] += o["order_total"]
        elif o["order_status"] == "Open":
            open_[cid] += o["order_total"]
    paid = defaultdict(float)
    for p in PAYMENTS:
        paid[cust_of[p["order_id"]]] += p["paid_amount"]
    line_cust = {i["order_item_id"]: cust_of[i["order_id"]] for i in ORDER_ITEMS}
    returns, refunded = Counter(), defaultdict(float)
    for r in RETURNS:
        returns[line_cust[r["order_item_id"]]] += 1
        refunded[line_cust[r["order_item_id"]]] += r["refund_amount"]
    ratings = defaultdict(list)
    for r in PRODUCT_REVIEWS:
        ratings[r["customer_id"]].append(r["rating"])
    rows = []
    for c in CUSTOMERS:
        cid, m = c["customer_id"], member.get(c["customer_id"])
        pending = sum(o["order_total"] for o in ORDERS if o["customer_id"] == cid and o["order_status"] == "Pending")
        rows.append({"code": c["customer_code"], "name": c["customer_name"], "region": c["region"],
                     "state": state[cid], "has_billing": cid in billing, "tier": m["tier"] if m else "None",
                     "points": m["points_balance"] if m else 0, "orders": orders[cid],
                     "closed_value": round(closed[cid], 2), "open_value": round(open_[cid], 2),
                     "outstanding": round(closed[cid] + open_[cid] + pending - paid[cid], 2),
                     "returns": returns[cid], "refunded": round(refunded[cid], 2), "reviews": len(ratings[cid]),
                     "avg_rating": round(sum(ratings[cid]) / len(ratings[cid]), 2) if ratings[cid] else None,
                     "first_order": min(dates[cid], default=None), "last_order": max(dates[cid], default=None)})
    return rows

rows = customer_360()
with open("customer_360.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
per = defaultdict(lambda: [0, 0, 0.0, 0.0])
with open("customer_360.csv", newline="", encoding="utf-8") as fh:
    for r in csv.DictReader(fh):
        p = per[r["tier"]]
        p[0] += 1
        p[1] += r["orders"] == "0"
        p[2] += float(r["closed_value"])
        p[3] += float(r["refunded"])
for t, (n, none, v, rf) in sorted(per.items(), key=lambda kv: -kv[1][2]):
    print(f"{t:7} {n:>3} customers, {none:>2} without orders, closed {v:>9,.2f}, refunds {100 * rf / v:.2f}%")

assert len(rows) == 100 and sum(r["orders"] == 0 for r in rows) == 11
assert sum(r["orders"] for r in rows) == len(ORDERS)
assert round(sum(r["outstanding"] for r in rows), 2) == 1518.22
assert {r["tier"] for r in rows if r["orders"] == 0} == {"None"}
print("all checks passed")
```

Output:

```text
Bronze   61 customers,  0 without orders, closed  9,843.80, refunds 4.59%
None     37 customers, 11 without orders, closed  2,984.49, refunds 6.21%
Silver    2 customers,  0 without orders, closed  1,013.02, refunds 2.22%
all checks passed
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

```python
from collections import Counter, defaultdict
from maplemain_stores_full import (ORDER_ITEMS, ORDERS, PRODUCT_ATTRIBUTES, PRODUCT_CATEGORIES, PRODUCT_REVIEWS,
                                   PRODUCTS, RETURNS, STORE_INVENTORY)

def product_review():
    cat = {c["category_id"]: c for c in PRODUCT_CATEGORIES}
    attr = {a["product_id"]: a for a in PRODUCT_ATTRIBUTES}
    closed = {o["order_id"] for o in ORDERS if o["order_status"] == "Closed"}
    product_of = {i["order_item_id"]: i["product_id"] for i in ORDER_ITEMS}
    sold, sales = Counter(), defaultdict(float)
    for i in ORDER_ITEMS:
        if i["order_id"] in closed:
            sold[i["product_id"]] += i["quantity"]
            sales[i["product_id"]] += i["quantity"] * i["unit_price"]
    returned = Counter()
    for r in RETURNS:
        returned[product_of[r["order_item_id"]]] += r["return_quantity"]
    ratings = defaultdict(list)
    for r in PRODUCT_REVIEWS:
        ratings[r["product_id"]].append(r["rating"])
    stores, shelf = Counter(), Counter()
    for i in STORE_INVENTORY:
        stores[i["product_id"]] += 1
        shelf[i["product_id"]] += i["quantity_on_hand"]
    rows = []
    for p in PRODUCTS:
        pid, a = p["product_id"], attr[p["product_id"]]
        rp = round(100 * returned[pid] / sold[pid], 1) if sold[pid] else None
        avg = sum(ratings[pid]) / len(ratings[pid]) if ratings[pid] else None
        if (rp is not None and rp >= 15) or (avg is not None and avg < 3):
            flag = "Quality"
        elif sold[pid] < 3 and stores[pid] >= 3:
            flag = "Slow"
        else:
            flag = "OK"
        rows.append({"sku": p["sku"], "name": p["product_name"],
                     "department": cat[cat[a["category_id"]]["parent_category_id"]]["category_name"],
                     "brand": a["brand"], "units_sold": sold[pid], "sales": round(sales[pid], 2),
                     "units_returned": returned[pid], "return_pct": rp, "reviews": len(ratings[pid]),
                     "avg_rating": avg and round(avg, 2), "stores_ranging": stores[pid], "shelf_units": shelf[pid],
                     "flag": flag})
    return rows

rows = product_review()
print(Counter(r["flag"] for r in rows))
flagged = sorted((r for r in rows if r["flag"] != "OK"), key=lambda r: (r["flag"] != "Quality", -r["sales"], r["sku"]))
for r in flagged[:10]:
    print(f"{r['sku']} {r['name'][:34]:34} {r['flag']:7} sold {r['units_sold']:>2} returned {r['return_pct']}% "
          f"rating {r['avg_rating']} stores {r['stores_ranging']}")

assert len(rows) == 100 and len(flagged) == 29
assert flagged[0]["sku"] == "HOME-00040" and flagged[0]["return_pct"] == 18.2
assert sum(r["units_returned"] for r in rows) == sum(r["return_quantity"] for r in RETURNS)
print("all checks passed")
```

Output:

```text
Counter({'OK': 71, 'Quality': 18, 'Slow': 11})
HOME-00040 Yoga Mat 6mm - Terracotta          Quality sold 11 returned 18.2% rating 5.0 stores 5
HOME-00030 LED Desk Lamp - Terracotta         Quality sold  8 returned 0.0% rating 2.0 stores 4
HOME-00073 Laptop Sleeve 14in - Sand          Quality sold 10 returned 20.0% rating 4.5 stores 1
HOME-00048 Lunch Tote 8L - Sand               Quality sold 12 returned 8.3% rating 2.5 stores 6
HOME-00010 Insulated Water Bottle 750ml - Ter Quality sold  9 returned 33.3% rating None stores 9
HOME-00028 LED Desk Lamp - Sand               Quality sold  5 returned 20.0% rating None stores 3
HOME-00058 Travel Organizer - Sand            Quality sold 11 returned 0.0% rating 2.67 stores 5
HOME-00077 Garden Tool Pouch - Sage           Quality sold  9 returned 22.2% rating 1.0 stores 4
HOME-00008 Insulated Water Bottle 750ml - San Quality sold  8 returned 25.0% rating None stores 2
HOME-00009 Insulated Water Bottle 750ml - Sla Quality sold  8 returned 25.0% rating None stores 8
all checks passed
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

```python
from collections import defaultdict
from decimal import Decimal
from maplemain_stores_full import ORDERS, PAYMENTS, RETURNS

def cash_bridge():
    ordered, collected, refunded = defaultdict(Decimal), defaultdict(Decimal), defaultdict(Decimal)
    for o in ORDERS:
        ordered[o["order_date"][:7]] += Decimal(str(o["order_total"]))
    for p in PAYMENTS:
        collected[p["payment_date"][:7]] += Decimal(str(p["paid_amount"]))
    for r in RETURNS:
        refunded[r["return_date"][:7]] += Decimal(str(r["refund_amount"]))
    rows, receivable = [], Decimal(0)
    for m in sorted(set(ordered) | set(collected) | set(refunded)):
        receivable += ordered[m] - collected[m]
        rows.append({"month": m, "ordered": ordered[m], "collected": collected[m], "refunded": refunded[m],
                     "net_cash": collected[m] - refunded[m], "receivable": receivable})
    return rows

rows = cash_bridge()
print(f"{'month':8} {'ordered':>9} {'collected':>9} {'refunded':>8} {'net cash':>9} {'receivable':>10}")
for r in rows:
    print(f"{r['month']:8} {r['ordered']:>9} {r['collected']:>9} {r['refunded']:>8} {r['net_cash']:>9} {r['receivable']:>10}")

assert len(rows) == 12 and rows[0]["month"] == "2024-01"
assert rows[0]["receivable"] == Decimal("25.61") and rows[-1]["receivable"] == Decimal("1518.22")
assert sum(r["ordered"] for r in rows) - sum(r["collected"] for r in rows) == rows[-1]["receivable"]
print("all checks passed")
```

Output:

```text
month      ordered collected refunded  net cash receivable
2024-01    1297.92   1272.31     49.9   1222.41      25.61
2024-02    1356.51   1290.87   117.45   1173.42      91.25
2024-03    1218.10   1285.85    26.96   1258.89      23.50
2024-04    1294.45   1195.10    81.40   1113.70     122.85
2024-05    1334.07   1394.06     62.4   1331.66      62.86
2024-06    1771.64   1804.73   128.76   1675.97      29.77
2024-07    1414.13   1369.10    58.85   1310.25      74.80
2024-08    1416.20   1491.00    26.96   1464.04       0.00
2024-09     934.22    922.27    22.46    899.81      11.95
2024-10    1437.78   1449.73    84.85   1364.88       0.00
2024-11    1243.04    786.79        0    786.79     456.25
2024-12    1305.27    243.30        0    243.30    1518.22
all checks passed
```
