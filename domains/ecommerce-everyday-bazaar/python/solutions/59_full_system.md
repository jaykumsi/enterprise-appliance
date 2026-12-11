# 59 · Full Source System (all 17 tables) — instructor solutions

[Instructor index](README.md) · [Student questions](../questions/59_full_system.md) · Source: [59_full_system.py](59_full_system.py)

Reference answers only: any answer that produces the same result is acceptable. Output shown is from an actual run against `bazaar_full.py`.

## Beginner

### FULL-B01 · Exploring the tables

Import the module and print every table name with its row count, largest first, and the total. Use
`vars(bazaar_full)` and keep only the upper-case names that hold a list.

```python
import bazaar_full
tables = {n: rows for n, rows in vars(bazaar_full).items() if n.isupper() and isinstance(rows, list)}
for name, rows in sorted(tables.items(), key=lambda kv: -len(kv[1])):
    print(f"{name:22} {len(rows):>7,}")
print("total", f"{sum(len(r) for r in tables.values()):,}")
```

Output:

```text
ORDER_STATUS_HISTORY    92,114
ORDER_ITEMS             58,025
PAYMENTS                32,171
ORDERS                  31,973
SHIPMENTS               30,082
SELLER_PRODUCTS          3,996
PRODUCT_REVIEWS          3,722
ORDER_COUPONS            3,583
CUSTOMER_ADDRESSES       2,593
CUSTOMERS                2,000
RETURNS                  1,503
SELLER_PAYOUTS             960
PRODUCTS                   400
PRODUCT_LISTINGS           400
CATEGORIES                  88
SELLERS                     80
COUPONS                     10
total 263,700
```

### FULL-B02 · Lookups by key

Build `customer_by_code` from CUSTOMERS (customer_code -> row) and print the name and region of `EBC-000001`,
`EBC-000052` and `EBC-002000`. Then print what `.get()` returns for the unknown code `EBC-999999`.

```python
from bazaar_full import CUSTOMERS
customer_by_code = {c["customer_code"]: c for c in CUSTOMERS}
for code in ("EBC-000001", "EBC-000052", "EBC-002000"):
    c = customer_by_code[code]
    print(code, c["customer_name"], c["region"])
print("EBC-999999 ->", customer_by_code.get("EBC-999999"))
```

Output:

```text
EBC-000001 Olivia Bennett North
EBC-000052 Mason Morgan South
EBC-002000 Julian Morris East
EBC-999999 -> None
```

### FULL-B03 · Counting

Count ORDERS per `order_status` with `collections.Counter` and print each status with its count and its share of
all orders in percent (one decimal), most common first.

```python
from collections import Counter
from bazaar_full import ORDERS
counts = Counter(o["order_status"] for o in ORDERS)
for status, n in counts.most_common():
    print(f"{status:8} {n:>6,} {100 * n / len(ORDERS):5.1f}%")
```

Output:

```text
Closed   29,244  91.5%
Open      1,653   5.2%
Pending   1,076   3.4%
```

### FULL-B04 · Code lookups

`sales_channel` holds codes. Use a dict `CHANNEL = {"A": "Mobile app", "B": "Website", "C": "Voice assistant"}` to
print the orders and the total `order_total` per channel name, largest total first.

```python
from collections import defaultdict
from bazaar_full import ORDERS
CHANNEL = {"A": "Mobile app", "B": "Website", "C": "Voice assistant"}
orders, total = defaultdict(int), defaultdict(float)
for o in ORDERS:
    orders[CHANNEL[o["sales_channel"]]] += 1
    total[CHANNEL[o["sales_channel"]]] += o["order_total"]
for name in sorted(total, key=total.get, reverse=True):
    print(f"{name:16} {orders[name]:>6,} {total[name]:>12,.2f}")
```

Output:

```text
Mobile app       18,541 1,196,774.98
Website          10,873   705,221.84
Voice assistant   2,559   166,964.74
```

### FULL-B05 · Dates

Print the coupon calendar from COUPONS: code, percent, start, end and the number of days the coupon runs (both ends
included), ordered by start date. Parse the ISO strings with `date.fromisoformat`.

```python
from datetime import date
from bazaar_full import COUPONS
for c in sorted(COUPONS, key=lambda c: (c["start_date"], c["coupon_code"])):
    days = (date.fromisoformat(c["end_date"]) - date.fromisoformat(c["start_date"])).days + 1
    print(f"{c['coupon_code']:11} {c['discount_percent']:5.1f}% {c['start_date']} {c['end_date']} {days:>3} days")
```

Output:

```text
NEWYEAR15    15.0% 2024-01-01 2024-01-07   7 days
WELCOME10    10.0% 2024-01-01 2024-12-31 366 days
LOVE10       10.0% 2024-02-07 2024-02-14   8 days
SPRING12     12.0% 2024-03-20 2024-04-03  15 days
MOM15        15.0% 2024-05-05 2024-05-12   8 days
BAZAAR20     20.0% 2024-07-16 2024-07-17   2 days
SCHOOL10     10.0% 2024-08-05 2024-08-25  21 days
FALL10       10.0% 2024-10-01 2024-10-14  14 days
BLACKFRI25   25.0% 2024-11-29 2024-12-02   4 days
HOLIDAY15    15.0% 2024-12-03 2024-12-24  22 days
```

### FULL-B06 · Trees

CATEGORIES is a tree: departments have `parent_category_id` None and every product category points to its
department. Build `children` (parent id -> list of names) and print each department with its number of categories
and its first three category names in alphabetical order.

```python
from collections import defaultdict
from bazaar_full import CATEGORIES
children = defaultdict(list)
for c in CATEGORIES:
    if c["parent_category_id"] is not None:
        children[c["parent_category_id"]].append(c["category_name"])
for d in sorted((c for c in CATEGORIES if c["parent_category_id"] is None), key=lambda c: c["category_name"]):
    names = sorted(children[d["category_id"]])
    print(f"{d['category_name']:18} {len(names)}  {', '.join(names[:3])}")
```

Output:

```text
Beauty             10  Body Wash 500ml, Daily Moisturizer 50ml, Electric Toothbrush
Books              10  Biography Hardcover, Coloring Book, Cookbook Paperback
Electronics        10  Bluetooth Speaker, Fitness Tracker Band, HD Webcam
Fashion            10  Ankle Socks 6-Pack, Canvas Backpack, Crew Neck T-Shirt
Grocery            10  Almonds 1kg, Basmati Rice 5kg, Dark Chocolate 6-Pack
Home & Kitchen     10  Bamboo Cutting Board, Chef Knife 20cm, Cotton Bath Towel
Sports & Outdoors  10  Adjustable Dumbbells, Camping Lantern, Cycling Gloves
Toys & Games       10  Art Set 80pc, Board Game Classic, Building Blocks 500pc
```

### FULL-B07 · Grouping

Group SELLERS by `department` into a dict of lists and print each department with its number of sellers and their
codes joined by commas, departments in alphabetical order.

```python
from collections import defaultdict
from bazaar_full import SELLERS
by_dept = defaultdict(list)
for s in SELLERS:
    by_dept[s["department"]].append(s["seller_code"])
for dept in sorted(by_dept):
    print(f"{dept:18} {len(by_dept[dept]):>2}  {', '.join(sorted(by_dept[dept])[:4])}, ...")
```

Output:

```text
Beauty             10  SEL-0004, SEL-0012, SEL-0020, SEL-0028, ...
Books              10  SEL-0007, SEL-0015, SEL-0023, SEL-0031, ...
Electronics        10  SEL-0001, SEL-0009, SEL-0017, SEL-0025, ...
Fashion            10  SEL-0003, SEL-0011, SEL-0019, SEL-0027, ...
Grocery            10  SEL-0006, SEL-0014, SEL-0022, SEL-0030, ...
Home & Kitchen     10  SEL-0002, SEL-0010, SEL-0018, SEL-0026, ...
Sports & Outdoors  10  SEL-0008, SEL-0016, SEL-0024, SEL-0032, ...
Toys & Games       10  SEL-0005, SEL-0013, SEL-0021, SEL-0029, ...
```

### FULL-B08 · Addresses

From CUSTOMER_ADDRESSES: how many customers have a Billing address, how many addresses have a second line
(`line2` not None), and the five states with the most Shipping addresses.

```python
from collections import Counter
from bazaar_full import CUSTOMER_ADDRESSES
billing = {a["customer_id"] for a in CUSTOMER_ADDRESSES if a["address_type"] == "Billing"}
print("customers with billing:", len(billing))
print("addresses with line2:", sum(a["line2"] is not None for a in CUSTOMER_ADDRESSES))
states = Counter(a["state"] for a in CUSTOMER_ADDRESSES if a["address_type"] == "Shipping")
print("top states:", states.most_common(5))
```

Output:

```text
customers with billing: 593
addresses with line2: 665
top states: [('NC', 169), ('TX', 154), ('FL', 141), ('GA', 96), ('OK', 93)]
```

### FULL-B09 · Text output

Print a text histogram of PRODUCT_REVIEWS ratings: one line per rating 1 to 5 with the count and a bar of `#`, one
`#` per 50 reviews (rounded down).

```python
from collections import Counter
from bazaar_full import PRODUCT_REVIEWS
counts = Counter(r["rating"] for r in PRODUCT_REVIEWS)
for rating in range(1, 6):
    print(f"{rating} {counts[rating]:>5} {'#' * (counts[rating] // 50)}")
```

Output:

```text
1   235 ####
2   286 #####
3   437 ########
4  1059 #####################
5  1705 ##################################
```

### FULL-B10 · Money

Per `payment_method` in PAYMENTS: payments, amount and average payment, largest amount first. Round only when you
print.

```python
from collections import defaultdict
from bazaar_full import PAYMENTS
n, amount = defaultdict(int), defaultdict(float)
for p in PAYMENTS:
    n[p["payment_method"]] += 1
    amount[p["payment_method"]] += p["paid_amount"]
for m in sorted(amount, key=amount.get, reverse=True):
    print(f"{m:9} {n[m]:>6,} {amount[m]:>13,.2f} avg {amount[m] / n[m]:.2f}")
```

Output:

```text
Card      21,917  1,404,645.15 avg 64.09
Wallet     7,219    452,321.81 avg 62.66
COD        1,680    102,385.71 avg 60.94
GiftCard   1,355     35,968.44 avg 26.54
```

### FULL-B11 · Counting pairs

Count RETURNS per (`return_reason`, `return_status`) with a Counter keyed by tuples and print a small table: one row
per reason, one column per status (Refunded, Rejected, Requested).

```python
from collections import Counter
from bazaar_full import RETURNS
counts = Counter((r["return_reason"], r["return_status"]) for r in RETURNS)
statuses = ("Refunded", "Rejected", "Requested")
print(f"{'reason':18}" + "".join(f"{s:>10}" for s in statuses))
for reason in sorted({r for r, _ in counts}):
    print(f"{reason:18}" + "".join(f"{counts[(reason, s)]:>10}" for s in statuses))
```

Output:

```text
reason              Refunded  Rejected Requested
Arrived late             247        13        39
Damaged                  221        14        26
No longer needed         272        19        27
Not as described         285        18        29
Wrong item               258        14        21
```

### FULL-B12 · Sets

From PRODUCT_LISTINGS: the five brands with the most products, each with its number of products and the set of colors
it comes in (sorted).

```python
from collections import defaultdict
from bazaar_full import PRODUCT_LISTINGS
products, colors = defaultdict(int), defaultdict(set)
for l in PRODUCT_LISTINGS:
    products[l["brand"]] += 1
    colors[l["brand"]].add(l["color"])
for brand in sorted(products, key=lambda b: (-products[b], b))[:5]:
    print(f"{brand:14} {products[brand]:>3} {sorted(colors[brand])}")
```

Output:

```text
Granite Peak    40 ['Black', 'Blue', 'Gray', 'Green', 'White']
Summit Ridge    30 ['Black', 'Blue', 'Gray', 'Green', 'White']
Copper Trail    25 ['Black', 'Blue', 'Gray', 'Green', 'White']
Maple Ridge     25 ['Black', 'Blue', 'Gray', 'Green', 'White']
Willow Brook    25 ['Black', 'Blue', 'Gray', 'Green', 'White']
```

### FULL-B13 · Filtering

From SELLER_PRODUCTS: the total stock units, the number of listings with zero stock, and the `seller_sku` of every
listing with fewer than 3 units, sorted.

```python
from bazaar_full import SELLER_PRODUCTS
print("total stock:", f"{sum(s['stock_units'] for s in SELLER_PRODUCTS):,}")
print("zero stock:", sum(s["stock_units"] == 0 for s in SELLER_PRODUCTS))
print("under 3:", sorted(s["seller_sku"] for s in SELLER_PRODUCTS if s["stock_units"] < 3))
```

Output:

```text
total stock: 819,873
zero stock: 11
under 3: ['S003-P0115', 'S007-P0313', 'S010-P0072', 'S019-P0131', 'S026-P0099', 'S028-P0199', 'S036-P0184', 'S038-P0276', 'S041-P0033', 'S041-P0035', 'S042-P0091', 'S042-P0098', 'S043-P0102', 'S044-P0162', 'S045-P0214', 'S045-P0240', 'S047-P0304', 'S049-P0026', 'S049-P0043', 'S049-P0045', 'S050-P0086', 'S051-P0128', 'S063-P0302', 'S064-P0368', 'S068-P0197', 'S071-P0316', 'S071-P0323', 'S074-P0069', 'S075-P0150', 'S076-P0183', 'S078-P0296']
```

### FULL-B14 · Strings

`order_reference` looks like `EB-20240101-000001`: prefix, the order date as `YYYYMMDD`, a sequence number. Split it
and check, for every order, that the date part equals `order_date` and the number equals `order_id`. Print the number
of orders checked and of mismatches.

```python
from bazaar_full import ORDERS
bad = 0
for o in ORDERS:
    prefix, day, seq = o["order_reference"].split("-")
    if day != o["order_date"].replace("-", "") or int(seq) != o["order_id"]:
        bad += 1
print("checked", len(ORDERS), "mismatches", bad)
```

Output:

```text
checked 31973 mismatches 0
```

### FULL-B15 · Summing by key

Total SELLER_PAYOUTS per `payout_month`: gross sales, commission and net payout. Print one line per month, in month
order, and the yearly totals.

```python
from collections import defaultdict
from bazaar_full import SELLER_PAYOUTS
tot = defaultdict(lambda: [0.0, 0.0, 0.0])
for p in SELLER_PAYOUTS:
    t = tot[p["payout_month"]]
    t[0] += p["gross_sales"]
    t[1] += p["commission_amount"]
    t[2] += p["net_payout"]
for month in sorted(tot):
    g, c, n = tot[month]
    print(f"{month} {g:>11,.2f} {c:>10,.2f} {n:>11,.2f}")
print("year", *(f"{sum(t[i] for t in tot.values()):,.2f}" for i in range(3)))
```

Output:

```text
2024-01-01  142,748.74  16,904.62  125,844.12
2024-02-01  138,945.15  16,416.42  122,528.73
2024-03-01  152,029.11  17,866.97  134,162.14
2024-04-01  138,380.14  16,539.68  121,840.46
2024-05-01  146,988.22  17,424.41  129,563.81
2024-06-01  152,923.24  18,006.16  134,917.08
2024-07-01  174,665.47  20,647.69  154,017.78
2024-08-01  154,991.57  18,241.46  136,750.11
2024-09-01  147,053.75  17,396.86  129,656.89
2024-10-01  153,632.70  18,171.92  135,460.78
2024-11-01  176,876.11  20,808.38  156,067.73
2024-12-01  209,412.25  23,977.31  185,434.94
year 1,888,646.45 222,401.88 1,666,244.57
```

## Intermediate

### FULL-I01 · Joining through indexes

The ten products with the highest revenue on Closed orders, with their category name. Build `status` (order_id ->
status), `product` and `listing` (product_id -> row) and `category` (category_id -> name) once, then make one pass over
ORDER_ITEMS.

```python
from collections import defaultdict
from bazaar_full import CATEGORIES, ORDER_ITEMS, ORDERS, PRODUCT_LISTINGS, PRODUCTS
status = {o["order_id"]: o["order_status"] for o in ORDERS}
product = {p["product_id"]: p for p in PRODUCTS}
listing = {l["product_id"]: l for l in PRODUCT_LISTINGS}
category = {c["category_id"]: c["category_name"] for c in CATEGORIES}
revenue, units = defaultdict(float), defaultdict(int)
for i in ORDER_ITEMS:
    if status[i["order_id"]] == "Closed":
        revenue[i["product_id"]] += i["quantity"] * i["unit_price"]
        units[i["product_id"]] += i["quantity"]
for pid in sorted(revenue, key=revenue.get, reverse=True)[:10]:
    print(f"{product[pid]['product_name']:32} {category[listing[pid]['category_id']]:22} "
          f"{units[pid]:>4} {revenue[pid]:>10,.2f}")
```

**Note:** One pass over 58,000 lines with dict lookups; a nested scan of ORDERS per line would be about 1.8 billion comparisons.

Output:

```text
Tent 2-Person - White            Tent 2-Person           232  22,722.68
Tent 2-Person - Gray             Tent 2-Person           198  21,041.02
Adjustable Dumbbells - White     Adjustable Dumbbells    229  20,031.71
Tent 2-Person - Blue             Tent 2-Person           195  18,943.05
Adjustable Dumbbells - Blue      Adjustable Dumbbells    184  17,798.36
Adjustable Dumbbells - Black     Adjustable Dumbbells    221  17,461.39
Tent 2-Person - Green            Tent 2-Person           198  17,336.52
Adjustable Dumbbells - Gray      Adjustable Dumbbells    197  17,224.03
Tent 2-Person - Black            Tent 2-Person           181  15,743.69
Mechanical Keyboard - White      Mechanical Keyboard     203  15,741.97
```

### FULL-I02 · Reconciling headers and lines

Check that every order's `order_total` equals the sum of its lines (`quantity * unit_price`) and `item_count` the sum
of quantities. Compare money with a tolerance of half a cent, not `==`. Print the orders checked and the mismatches
of each kind.

```python
from collections import defaultdict
from bazaar_full import ORDER_ITEMS, ORDERS
total, units = defaultdict(float), defaultdict(int)
for i in ORDER_ITEMS:
    total[i["order_id"]] += i["quantity"] * i["unit_price"]
    units[i["order_id"]] += i["quantity"]
bad_total = sum(abs(o["order_total"] - total[o["order_id"]]) >= 0.005 for o in ORDERS)
bad_count = sum(o["item_count"] != units[o["order_id"]] for o in ORDERS)
exact = sum(o["order_total"] != total[o["order_id"]] for o in ORDERS)
print("checked", len(ORDERS), "total mismatches", bad_total, "item_count mismatches", bad_count)
print("orders where == on floats would wrongly fail:", exact)
```

**Note:** Summing floats such as 12.59 + 34.99 does not give exactly 47.58, so == on money fails randomly; compare with abs(a - b) < 0.005 or work in cents or Decimal.

Output:

```text
checked 31973 total mismatches 0 item_count mismatches 0
orders where == on floats would wrongly fail: 4223
```

### FULL-I03 · Set differences

Which orders have no payment at all? Build the set of paid order ids from PAYMENTS and print the unpaid orders per
status with their value. Then explain the Open ones by counting how many of them have already shipped.

```python
from collections import defaultdict
from bazaar_full import ORDERS, PAYMENTS, SHIPMENTS
paid = {p["order_id"] for p in PAYMENTS}
shipped = {s["order_id"] for s in SHIPMENTS}
n, value = defaultdict(int), defaultdict(float)
for o in ORDERS:
    if o["order_id"] not in paid:
        n[o["order_status"]] += 1
        value[o["order_status"]] += o["order_total"]
for s in sorted(n):
    print(f"{s:8} {n[s]:>5} {value[s]:>10,.2f}")
open_unpaid = [o for o in ORDERS if o["order_status"] == "Open" and o["order_id"] not in paid]
print("Open unpaid already shipped:", sum(o["order_id"] in shipped for o in open_unpaid))
```

Output:

```text
Open        81   5,016.73
Pending   1076  68,623.72
Open unpaid already shipped: 46
```

### FULL-I04 · Split payments

Group PAYMENTS by order. For the orders paid in more than one payment: how many, the methods they combine (as a
sorted tuple, counted), and the average share paid by gift card in percent (one decimal).

```python
from collections import Counter, defaultdict
from bazaar_full import PAYMENTS
by_order = defaultdict(list)
for p in PAYMENTS:
    by_order[p["order_id"]].append(p)
split = {oid: ps for oid, ps in by_order.items() if len(ps) > 1}
print("split orders:", len(split))
print(Counter(tuple(sorted(p["payment_method"] for p in ps)) for ps in split.values()))
shares = [100 * sum(p["paid_amount"] for p in ps if p["payment_method"] == "GiftCard")
          / sum(p["paid_amount"] for p in ps) for ps in split.values()]
print(f"average gift card share {sum(shares) / len(shares):.1f}%")
```

Output:

```text
split orders: 1355
Counter({('Card', 'GiftCard'): 1355})
average gift card share 33.6%
```

### FULL-I05 · Datetimes

For delivered SHIPMENTS, compute per `delivery_method` the average hours from the order's `placed_at` to
`shipped_at`, the average hours in transit and the longest transit. Parse with `datetime.fromisoformat` and use
`timedelta.total_seconds()`.

```python
from collections import defaultdict
from datetime import datetime
from bazaar_full import ORDERS, SHIPMENTS
placed = {o["order_id"]: datetime.fromisoformat(o["placed_at"]) for o in ORDERS}
to_ship, transit = defaultdict(list), defaultdict(list)
for s in SHIPMENTS:
    if s["shipment_status"] != "Delivered":
        continue
    shipped = datetime.fromisoformat(s["shipped_at"])
    to_ship[s["delivery_method"]].append((shipped - placed[s["order_id"]]).total_seconds() / 3600)
    transit[s["delivery_method"]].append(
        (datetime.fromisoformat(s["delivered_at"]) - shipped).total_seconds() / 3600)
for m in sorted(transit, key=lambda m: sum(transit[m]) / len(transit[m])):
    print(f"{m:9} n={len(transit[m]):>6,} to ship {sum(to_ship[m]) / len(to_ship[m]):5.1f} h  "
          f"transit {sum(transit[m]) / len(transit[m]):5.1f} h  longest {max(transit[m]):.0f} h")
```

Output:

```text
Express   n= 5,361 to ship  17.0 h  transit  32.9 h  longest 48 h
Locker    n= 1,513 to ship  17.1 h  transit  77.7 h  longest 120 h
Standard  n=22,370 to ship  17.0 h  transit  78.0 h  longest 120 h
```

### FULL-I06 · Status history

Pivot ORDER_STATUS_HISTORY into `{order_id: {status: changed_at}}`. For Closed orders, print per sales channel the
average hours Pending → Open and Open → Closed (one decimal).

```python
from collections import defaultdict
from datetime import datetime
from bazaar_full import ORDER_STATUS_HISTORY, ORDERS
CHANNEL = {"A": "Mobile app", "B": "Website", "C": "Voice assistant"}
when = defaultdict(dict)
for h in ORDER_STATUS_HISTORY:
    when[h["order_id"]][h["to_status"]] = datetime.fromisoformat(h["changed_at"])
pending, open_ = defaultdict(list), defaultdict(list)
for o in ORDERS:
    w = when[o["order_id"]]
    if "Closed" in w:
        pending[o["sales_channel"]].append((w["Open"] - w["Pending"]).total_seconds() / 3600)
        open_[o["sales_channel"]].append((w["Closed"] - w["Open"]).total_seconds() / 3600)
for ch in sorted(pending):
    print(f"{CHANNEL[ch]:16} {len(pending[ch]):>6,} pending {sum(pending[ch]) / len(pending[ch]):.1f} h  "
          f"open {sum(open_[ch]) / len(open_[ch]):.1f} h")
```

Output:

```text
Mobile app       16,936 pending 43.5 h  open 43.3 h
Website           9,955 pending 43.2 h  open 43.4 h
Voice assistant   2,353 pending 44.0 h  open 42.8 h
```

### FULL-I07 · Coupons

Per coupon code: redemptions, total discount and the average order value **before** the discount (two decimals).
Join ORDER_COUPONS to COUPONS and ORDERS with dict indexes. Most discount first.

```python
from collections import defaultdict
from bazaar_full import COUPONS, ORDER_COUPONS, ORDERS
code = {c["coupon_id"]: c["coupon_code"] for c in COUPONS}
total = {o["order_id"]: o["order_total"] for o in ORDERS}
n, disc, pre = defaultdict(int), defaultdict(float), defaultdict(float)
for oc in ORDER_COUPONS:
    k = code[oc["coupon_id"]]
    n[k] += 1
    disc[k] += oc["discount_amount"]
    pre[k] += total[oc["order_id"]] + oc["discount_amount"]
for k in sorted(disc, key=disc.get, reverse=True):
    print(f"{k:11} {n[k]:>4} {disc[k]:>10,.2f} avg pre-discount {pre[k] / n[k]:.2f}")
```

Output:

```text
HOLIDAY15    884  10,863.08 avg pre-discount 81.92
WELCOME10    792   5,910.89 avg pre-discount 74.63
BAZAAR20     329   3,782.50 avg pre-discount 57.48
SCHOOL10     439   3,128.95 avg pre-discount 71.27
BLACKFRI25   179   2,795.95 avg pre-discount 62.48
SPRING12     285   2,579.22 avg pre-discount 75.41
FALL10       298   2,225.81 avg pre-discount 74.69
MOM15        150   1,723.67 avg pre-discount 76.61
NEWYEAR15     87   1,121.37 avg pre-discount 85.93
LOVE10       140   1,002.53 avg pre-discount 71.60
```

### FULL-I08 · Rates

Return rate per department on Closed orders: units sold, units returned (any return status) and the rate in percent
(two decimals), highest first. RETURNS points to ORDER_ITEMS, not to products.

```python
from collections import defaultdict
from bazaar_full import ORDER_ITEMS, ORDERS, PRODUCTS, RETURNS
closed = {o["order_id"] for o in ORDERS if o["order_status"] == "Closed"}
dept = {p["product_id"]: p["department"] for p in PRODUCTS}
returned = {r["order_item_id"]: r["return_quantity"] for r in RETURNS}
sold, back = defaultdict(int), defaultdict(int)
for i in ORDER_ITEMS:
    if i["order_id"] in closed:
        d = dept[i["product_id"]]
        sold[d] += i["quantity"]
        back[d] += returned.get(i["order_item_id"], 0)
for d in sorted(sold, key=lambda d: back[d] / sold[d], reverse=True):
    print(f"{d:18} {sold[d]:>6,} {back[d]:>4} {100 * back[d] / sold[d]:.2f}%")
```

Output:

```text
Beauty              8,831  230 2.60%
Toys & Games       10,678  277 2.59%
Sports & Outdoors  10,050  259 2.58%
Books               8,632  206 2.39%
Grocery             9,180  215 2.34%
Home & Kitchen      9,138  213 2.33%
Fashion             8,664  195 2.25%
Electronics         9,115  202 2.22%
```

### FULL-I09 · Membership tests

Compare the reviews of order lines that were returned with those that were kept: number of reviews and average
rating. Use a set of returned `order_item_id`s.

```python
from bazaar_full import PRODUCT_REVIEWS, RETURNS
returned = {r["order_item_id"] for r in RETURNS}
groups = {"kept": [], "returned": []}
for r in PRODUCT_REVIEWS:
    groups["returned" if r["order_item_id"] in returned else "kept"].append(r["rating"])
for name, ratings in groups.items():
    print(f"{name:8} {len(ratings):>5} avg {sum(ratings) / len(ratings):.2f}")
```

Output:

```text
kept      3622 avg 4.07
returned   100 avg 1.46
```

### FULL-I10 · Anti-joins

List the customers who never placed an order, with their code, name, region and Shipping city.

```python
from bazaar_full import CUSTOMER_ADDRESSES, CUSTOMERS, ORDERS
ordered = {o["customer_id"] for o in ORDERS}
city = {a["customer_id"]: a["city"] for a in CUSTOMER_ADDRESSES if a["address_type"] == "Shipping"}
for c in CUSTOMERS:
    if c["customer_id"] not in ordered:
        print(c["customer_code"], c["customer_name"], c["region"], city[c["customer_id"]])
```

Output:

```text
EBC-000052 Mason Morgan South Nashville
EBC-000074 Wyatt Robinson East Baltimore
EBC-001973 Mia Lewis West Seattle
```

### FULL-I11 · Sorting with keys

Rank the sellers by Closed revenue inside each department and print the top two of each department with their share
of the department revenue (one decimal).

```python
from collections import defaultdict
from bazaar_full import ORDERS, SELLERS
revenue = defaultdict(float)
for o in ORDERS:
    if o["order_status"] == "Closed":
        revenue[o["seller_id"]] += o["order_total"]
by_dept = defaultdict(list)
for s in SELLERS:
    by_dept[s["department"]].append((revenue[s["seller_id"]], s["seller_name"]))
for dept in sorted(by_dept):
    rows = sorted(by_dept[dept], reverse=True)
    total = sum(r for r, _ in rows)
    for rank, (rev, name) in enumerate(rows[:2], 1):
        print(f"{dept:18} {rank} {name:22} {rev:>10,.2f} {100 * rev / total:5.1f}%")
```

Output:

```text
Beauty             1 Summit Ridge Outlet     49,234.94  29.7%
Beauty             2 Clearwater Direct       26,905.49  16.2%
Books              1 Blue Heron Outlet       41,706.83  30.3%
Books              2 Stonebridge Direct      23,759.34  17.3%
Electronics        1 Cedar Grove Outlet     109,569.57  31.4%
Electronics        2 Granite Peak Direct     54,569.12  15.7%
Fashion            1 Riverbend Outlet        79,717.35  30.6%
Fashion            2 Silver Birch Direct     42,056.59  16.1%
Grocery            1 Prairie Creek Outlet    35,543.85  31.6%
Grocery            2 Copper Trail Direct     19,334.11  17.2%
Home & Kitchen     1 Northstar Outlet        73,975.62  32.1%
Home & Kitchen     2 Meadow Glen Direct      37,448.87  16.3%
Sports & Outdoors  1 Willow Brook Outlet    107,723.84  30.4%
Sports & Outdoors  2 Pine Valley Direct      60,017.45  16.9%
Toys & Games       1 Oak Harbor Outlet       87,635.08  31.4%
Toys & Games       2 Maple Ridge Direct      46,739.27  16.8%
```

### FULL-I12 · CSV files

Write `monthly_revenue.csv` with one row per month (`month`, `orders`, `revenue`) for Closed orders, using
`csv.DictWriter`. Read it back with `csv.DictReader` and print the busiest month and the yearly total.

```python
import csv
from collections import defaultdict
from bazaar_full import ORDERS
orders, revenue = defaultdict(int), defaultdict(float)
for o in ORDERS:
    if o["order_status"] == "Closed":
        m = o["order_date"][:7]
        orders[m] += 1
        revenue[m] += o["order_total"]
with open("monthly_revenue.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=["month", "orders", "revenue"])
    w.writeheader()
    w.writerows({"month": m, "orders": orders[m], "revenue": round(revenue[m], 2)} for m in sorted(orders))
with open("monthly_revenue.csv", newline="", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))
best = max(rows, key=lambda r: int(r["orders"]))
print("rows", len(rows), "busiest", best["month"], best["orders"])
print("year", f"{sum(float(r['revenue']) for r in rows):,.2f}")
```

Output:

```text
rows 12 busiest 2024-12 3233
year 1,888,646.45
```

### FULL-I13 · Weekdays and hours

From `placed_at`, count the orders per weekday (Monday first, with `calendar.day_name`) and print the three busiest
hours of the day (UTC).

```python
import calendar
from collections import Counter
from datetime import datetime
from bazaar_full import ORDERS
times = [datetime.fromisoformat(o["placed_at"]) for o in ORDERS]
days = Counter(t.weekday() for t in times)
for d in range(7):
    print(f"{calendar.day_name[d]:9} {days[d]:>5,}")
print("busiest hours:", Counter(t.hour for t in times).most_common(3))
```

Output:

```text
Monday    4,181
Tuesday   4,470
Wednesday 4,277
Thursday  4,189
Friday    4,203
Saturday  5,299
Sunday    5,354
busiest hours: [(20, 2954), (19, 2872), (21, 2572)]
```

### FULL-I14 · Comparing periods

The Bazaar Days sale ran on 16 and 17 July 2024. For each day from 13 to 20 July print the orders, the revenue and the
average discount of the lines against list price in percent (one decimal).

```python
from collections import defaultdict
from bazaar_full import ORDER_ITEMS, ORDERS, PRODUCTS
day = {o["order_id"]: o["order_date"] for o in ORDERS if "2024-07-13" <= o["order_date"] <= "2024-07-20"}
price = {p["product_id"]: p["unit_price"] for p in PRODUCTS}
orders, revenue, disc = defaultdict(set), defaultdict(float), defaultdict(list)
for i in ORDER_ITEMS:
    d = day.get(i["order_id"])
    if d:
        orders[d].add(i["order_id"])
        revenue[d] += i["quantity"] * i["unit_price"]
        disc[d].append(100 * (price[i["product_id"]] - i["unit_price"]) / price[i["product_id"]])
for d in sorted(orders):
    print(f"{d} {len(orders[d]):>4} {revenue[d]:>9,.2f} {sum(disc[d]) / len(disc[d]):5.1f}%")
```

Output:

```text
2024-07-13   88  5,478.01   2.0%
2024-07-14   97  6,839.88   1.5%
2024-07-15   72  4,151.63   2.0%
2024-07-16  284 13,633.53  24.9%
2024-07-17  256 12,323.25  25.0%
2024-07-18   70  5,253.90   1.8%
2024-07-19   70  4,995.08   2.2%
2024-07-20  109  7,429.03   1.6%
```

### FULL-I15 · Joining on two keys

List the SELLER_PRODUCTS listings with zero `stock_units`: seller name, `seller_sku`, product name and the units of
that product the seller sold on Closed orders. Key the sales by the tuple `(seller_id, product_id)`. Most sold first.

```python
from collections import Counter
from bazaar_full import ORDER_ITEMS, ORDERS, PRODUCTS, SELLER_PRODUCTS, SELLERS
seller_of = {o["order_id"]: o["seller_id"] for o in ORDERS if o["order_status"] == "Closed"}
sold = Counter()
for i in ORDER_ITEMS:
    if i["order_id"] in seller_of:
        sold[(seller_of[i["order_id"]], i["product_id"])] += i["quantity"]
seller = {s["seller_id"]: s["seller_name"] for s in SELLERS}
product = {p["product_id"]: p["product_name"] for p in PRODUCTS}
empty = [sp for sp in SELLER_PRODUCTS if sp["stock_units"] == 0]
for sp in sorted(empty, key=lambda sp: (-sold[(sp["seller_id"], sp["product_id"])], sp["seller_sku"])):
    print(f"{seller[sp['seller_id']]:22} {sp['seller_sku']} {product[sp['product_id']]:30} "
          f"{sold[(sp['seller_id'], sp['product_id'])]:>4}")
```

Output:

```text
Blue Heron Outlet      S007-P0313 Science Fiction Novel - Blue     74
Maple Ridge Market     S038-P0276 Basmati Rice 5kg - Black         23
Pine Valley Depot      S041-P0035 Wireless Mouse - Green           12
Juniper Hill Depot     S043-P0102 Crew Neck T-Shirt - White        12
Sage Valley Store      S049-P0026 HD Webcam - Black                11
Aspen Crest Depot      S044-P0162 Mineral Sunscreen SPF50 - White   10
Redwood Shop           S071-P0323 Travel Guide - Blue              10
Laurel Creek Depot     S045-P0240 Science Kit - Green               9
Redwood Shop           S071-P0316 Kids Picture Book - Black         9
Sage Valley Store      S049-P0045 HDMI Cable 2m - Green             8
Riverbend Hub          S078-P0296 Sparkling Water 24-Pack - Black    8
```

## Advanced

### FULL-A01 · Reconciliation with Decimal

Recompute every SELLER_PAYOUTS row from ORDERS: gross = the seller's Closed `order_total` in the payout month,
commission = gross × rate / 100 rounded **half-up** to cents, net = gross − commission. Do it twice: once with floats
and `round()`, once with `Decimal` and `ROUND_HALF_UP`. Print the mismatches of each approach and the row that differs.

```python
from collections import defaultdict
from decimal import ROUND_HALF_UP, Decimal
from bazaar_full import ORDERS, SELLER_PAYOUTS
gross = defaultdict(Decimal)
for o in ORDERS:
    if o["order_status"] == "Closed":
        gross[(o["seller_id"], o["order_date"][:7] + "-01")] += Decimal(str(o["order_total"]))
float_bad, dec_bad = [], []
for p in SELLER_PAYOUTS:
    g = gross[(p["seller_id"], p["payout_month"])]
    if g != Decimal(str(p["gross_sales"])):
        dec_bad.append(("gross", p["payout_id"]))
    rate = Decimal(str(p["commission_percent"]))
    c = (g * rate / 100).quantize(Decimal("0.01"), ROUND_HALF_UP)
    if c != Decimal(str(p["commission_amount"])) or g - c != Decimal(str(p["net_payout"])):
        dec_bad.append(("commission", p["payout_id"]))
    if round(p["gross_sales"] * p["commission_percent"] / 100, 2) != p["commission_amount"]:
        float_bad.append(p)
print("Decimal mismatches:", dec_bad)
print("float mismatches:", len(float_bad))
for p in float_bad:
    print(" ", p["seller_id"], p["payout_month"], p["gross_sales"], p["commission_percent"], p["commission_amount"],
          "float gives", round(p["gross_sales"] * p["commission_percent"] / 100, 2))
```

**Note:** Seller 75 in January: 905.50 × 15% = 135.825 exactly. As a float it is 135.82499999..., so round() gives 135.82 while the payout system stored 135.83. Build Decimals from str(), never from the float itself.

Output:

```text
Decimal mismatches: []
float mismatches: 4
  54 2024-01-01 688.45 10.0 68.85 float gives 68.84
  54 2024-08-01 418.15 10.0 41.82 float gives 41.81
  75 2024-01-01 905.5 15.0 135.83 float gives 135.82
  79 2024-03-01 334.7 15.0 50.21 float gives 50.2
```

### FULL-A02 · Functions and tests

The delivery promise is 48 hours from shipping for Express and 96 hours for Standard and Locker. Write
`promise_hours(method)` and `is_late(shipment)` (False for shipments not delivered yet), test the edges with asserts
(exactly 48 hours is on time), then print the late share per carrier.

```python
from collections import Counter
from datetime import datetime
from bazaar_full import SHIPMENTS

def promise_hours(method):
    return 48 if method == "Express" else 96

def is_late(s):
    if s["delivered_at"] is None:
        return False
    hours = (datetime.fromisoformat(s["delivered_at"]) - datetime.fromisoformat(s["shipped_at"])).total_seconds() / 3600
    return hours > promise_hours(s["delivery_method"])

t = {"delivery_method": "Express", "shipped_at": "2024-01-01T10:00:00", "delivered_at": "2024-01-03T10:00:00"}
assert not is_late(t) and is_late({**t, "delivered_at": "2024-01-03T10:00:01"})
assert not is_late({**t, "delivery_method": "Locker", "delivered_at": "2024-01-05T10:00:00"})
assert not is_late({**t, "delivered_at": None})

delivered = Counter(s["carrier_name"] for s in SHIPMENTS if s["delivered_at"])
late = Counter(s["carrier_name"] for s in SHIPMENTS if is_late(s))
for carrier in sorted(delivered):
    print(f"{carrier:17} {delivered[carrier]:>6,} late {late[carrier]:>5,} {100 * late[carrier] / delivered[carrier]:.1f}%")
```

Output:

```text
Bazaar Logistics   9,677 late 2,207 22.8%
Harbor Parcel      9,839 late 2,268 23.1%
Summit Courier     9,728 late 2,245 23.1%
```

### FULL-A03 · Generators

Write a generator `closed_lines()` that yields one enriched dict per line of a Closed order (`order_date`,
`department`, `product`, `quantity`, `revenue`) without building a list. Print the first three lines with
`itertools.islice`, then compute the revenue per department from a second call of the generator.

```python
from collections import defaultdict
from itertools import islice
from bazaar_full import ORDER_ITEMS, ORDERS, PRODUCTS
order = {o["order_id"]: o for o in ORDERS if o["order_status"] == "Closed"}
product = {p["product_id"]: p for p in PRODUCTS}

def closed_lines():
    for i in ORDER_ITEMS:
        o = order.get(i["order_id"])
        if o is not None:
            p = product[i["product_id"]]
            yield {"order_date": o["order_date"], "department": p["department"], "product": p["product_name"],
                   "quantity": i["quantity"], "revenue": i["quantity"] * i["unit_price"]}

for line in islice(closed_lines(), 3):
    print(line)
revenue = defaultdict(float)
for line in closed_lines():
    revenue[line["department"]] += line["revenue"]
for d in sorted(revenue, key=revenue.get, reverse=True):
    print(f"{d:18} {revenue[d]:>11,.2f}")
```

Output:

```text
{'order_date': '2024-01-01', 'department': 'Books', 'product': 'Self-Help Paperback - White', 'quantity': 1, 'revenue': 12.59}
{'order_date': '2024-01-01', 'department': 'Grocery', 'product': 'Olive Oil 1L - Gray', 'quantity': 1, 'revenue': 14.29}
{'order_date': '2024-01-01', 'department': 'Toys & Games', 'product': 'Toy Train Set - Gray', 'quantity': 1, 'revenue': 34.99}
Sports & Outdoors   354,473.83
Electronics         348,405.43
Toys & Games        278,983.77
Fashion             260,819.81
Home & Kitchen      230,173.84
Beauty              165,787.77
Books               137,517.50
Grocery             112,484.50
```

### FULL-A04 · Running totals

Monthly Closed revenue with `itertools.accumulate` for the running total and the month-over-month growth in percent
(blank for January).

```python
from collections import defaultdict
from itertools import accumulate
from bazaar_full import ORDERS
revenue = defaultdict(float)
for o in ORDERS:
    if o["order_status"] == "Closed":
        revenue[o["order_date"][:7]] += o["order_total"]
months = sorted(revenue)
values = [revenue[m] for m in months]
for i, (m, v, run) in enumerate(zip(months, values, accumulate(values))):
    growth = "" if i == 0 else f"{100 * (v - values[i - 1]) / values[i - 1]:+.1f}%"
    print(f"{m} {v:>11,.2f} {run:>13,.2f} {growth}")
```

Output:

```text
2024-01  142,748.74    142,748.74 
2024-02  138,945.15    281,693.89 -2.7%
2024-03  152,029.11    433,723.00 +9.4%
2024-04  138,380.14    572,103.14 -9.0%
2024-05  146,988.22    719,091.36 +6.2%
2024-06  152,923.24    872,014.60 +4.0%
2024-07  174,665.47  1,046,680.07 +14.2%
2024-08  154,991.57  1,201,671.64 -11.3%
2024-09  147,053.75  1,348,725.39 -5.1%
2024-10  153,632.70  1,502,358.09 +4.5%
2024-11  176,876.11  1,679,234.20 +15.1%
2024-12  209,412.25  1,888,646.45 +18.4%
```

### FULL-A05 · Pairs in sequence

Group the orders per customer, sort each customer's orders by `placed_at` and use `itertools.pairwise` to get the days
between consecutive orders (by `order_date`). Print the count and share of gaps in the buckets `same day`, `1-7`,
`8-30`, `31-90`, `90+`.

```python
from collections import Counter, defaultdict
from datetime import date
from itertools import pairwise
from bazaar_full import ORDERS
by_customer = defaultdict(list)
for o in ORDERS:
    by_customer[o["customer_id"]].append((o["placed_at"], o["order_id"], date.fromisoformat(o["order_date"])))

def bucket(days):
    return "same day" if days == 0 else "1-7" if days <= 7 else "8-30" if days <= 30 else \
        "31-90" if days <= 90 else "90+"

gaps = Counter()
for orders in by_customer.values():
    orders.sort()
    for (_, _, a), (_, _, b) in pairwise(orders):
        gaps[bucket((b - a).days)] += 1
total = sum(gaps.values())
for k in ("same day", "1-7", "8-30", "31-90", "90+"):
    print(f"{k:9} {gaps[k]:>6,} {100 * gaps[k] / total:5.1f}%")
```

Output:

```text
same day   4,245  14.2%
1-7       12,085  40.3%
8-30       8,082  27.0%
31-90      4,351  14.5%
90+        1,213   4.0%
```

### FULL-A06 · Recursion and caching

Write a recursive `path(category_id)` that returns `Department > Category` by following `parent_category_id`, cached
with `functools.cache`. Print the five categories with the most Closed revenue with their path.

```python
from collections import defaultdict
from functools import cache
from bazaar_full import CATEGORIES, ORDER_ITEMS, ORDERS, PRODUCT_LISTINGS
cat = {c["category_id"]: c for c in CATEGORIES}

@cache
def path(category_id):
    c = cat[category_id]
    if c["parent_category_id"] is None:
        return c["category_name"]
    return f"{path(c['parent_category_id'])} > {c['category_name']}"

closed = {o["order_id"] for o in ORDERS if o["order_status"] == "Closed"}
category_of = {l["product_id"]: l["category_id"] for l in PRODUCT_LISTINGS}
revenue = defaultdict(float)
for i in ORDER_ITEMS:
    if i["order_id"] in closed:
        revenue[category_of[i["product_id"]]] += i["quantity"] * i["unit_price"]
for cid in sorted(revenue, key=revenue.get, reverse=True)[:5]:
    print(f"{path(cid):42} {revenue[cid]:>10,.2f}")
print("cache:", path.cache_info())
```

Output:

```text
Sports & Outdoors > Tent 2-Person           95,786.96
Sports & Outdoors > Adjustable Dumbbells    87,926.22
Electronics > Mechanical Keyboard           72,017.94
Fashion > Running Sneakers                  54,794.67
Electronics > Wireless Earbuds              53,260.04
cache: CacheInfo(hits=2, misses=8, maxsize=None, currsize=8)
```

### FULL-A07 · Avoiding fan-out

Per seller, compare Closed revenue with refunds paid (Refunded returns on its lines). First do it the wrong way: loop
over the returned lines and add the order's `order_total` for each one, as a join would. Then do it right, with
revenue and refunds aggregated separately. Print the overstatement of the wrong way and the five sellers with the
highest refund percent.

```python
from collections import defaultdict
from bazaar_full import ORDER_ITEMS, ORDERS, RETURNS, SELLERS
order = {o["order_id"]: o for o in ORDERS}
line = {i["order_item_id"]: i for i in ORDER_ITEMS}
revenue, refunds = defaultdict(float), defaultdict(float)
for o in ORDERS:
    if o["order_status"] == "Closed":
        revenue[o["seller_id"]] += o["order_total"]
wrong = 0.0
orders_with_returns = set()
for r in RETURNS:
    o = order[line[r["order_item_id"]]["order_id"]]
    wrong += o["order_total"]
    orders_with_returns.add(o["order_id"])
    if r["return_status"] == "Refunded":
        refunds[o["seller_id"]] += r["refund_amount"]
right = sum(order[oid]["order_total"] for oid in orders_with_returns)
print(f"value of orders with returns: joined {wrong:,.2f} vs distinct {right:,.2f} "
      f"(overstated by {wrong - right:,.2f})")
name = {s["seller_id"]: s["seller_name"] for s in SELLERS}
for sid in sorted(revenue, key=lambda s: refunds[s] / revenue[s], reverse=True)[:5]:
    print(f"{name[sid]:22} {revenue[sid]:>10,.2f} {refunds[sid]:>8,.2f} {100 * refunds[sid] / revenue[sid]:.2f}%")
```

Output:

```text
value of orders with returns: joined 128,477.75 vs distinct 126,119.98 (overstated by 2,357.77)
Clearwater Traders       5,196.32   200.05 3.85%
Silver Birch Traders    14,433.53   543.39 3.76%
Aspen Crest Shop        12,067.42   448.94 3.72%
Maple Ridge Traders      6,946.81   241.84 3.48%
Lakeview Depot          22,369.45   749.77 3.35%
```

### FULL-A08 · Time zones

`placed_at` is a naive UTC string, `recorded_at` an aware one (`+00:00`). Subtracting them raises `TypeError`: show
it, then fix it by making `placed_at` aware with `.replace(tzinfo=timezone.utc)`. Print the min, max and average lag
in seconds between placing an order and recording it, and the number of orders recorded after midnight of the next
day in New York time (`zoneinfo` if available).

```python
from datetime import datetime, timezone
from bazaar_full import ORDERS
o = ORDERS[0]
try:
    datetime.fromisoformat(o["recorded_at"]) - datetime.fromisoformat(o["placed_at"])
except TypeError as e:
    print("TypeError:", e)
lags = []
for o in ORDERS:
    placed = datetime.fromisoformat(o["placed_at"]).replace(tzinfo=timezone.utc)
    lags.append((datetime.fromisoformat(o["recorded_at"]) - placed).total_seconds())
print(f"lag seconds min {min(lags):.0f} max {max(lags):.0f} avg {sum(lags) / len(lags):.1f}")
try:
    from zoneinfo import ZoneInfo
    ny = ZoneInfo("America/New_York")
except Exception:        # no tz database on this machine
    ny = None
if ny:
    other_day = sum(datetime.fromisoformat(o["placed_at"]).replace(tzinfo=timezone.utc).astimezone(ny).date()
                    .isoformat() != o["order_date"] for o in ORDERS)
    print("orders on a different calendar day in New York:", other_day)
```

**Note:** Never mix naive and aware datetimes. Decide that naive means UTC, attach the zone once at the boundary, and convert to local time only for display or for local-calendar questions.

Output:

```text
TypeError: can't subtract offset-naive and offset-aware datetimes
lag seconds min 1 max 45 avg 22.9
orders on a different calendar day in New York: 969
```

### FULL-A09 · Data validation

Write `check_coupon(redemption)` that returns a list of problems for one ORDER_COUPONS row: order date outside the
coupon window, WELCOME10 on an order that is not the customer's first, or a `discount_amount` that is not
`discount_percent` % of the pre-discount value (Decimal, half-up to cents). Run it on every redemption and print the
number checked and the problems found, counted by kind.

```python
from collections import Counter
from decimal import ROUND_HALF_UP, Decimal
from bazaar_full import COUPONS, ORDER_COUPONS, ORDERS
coupon = {c["coupon_id"]: c for c in COUPONS}
order = {o["order_id"]: o for o in ORDERS}
first = {}
for o in ORDERS:
    if o["customer_id"] not in first or o["placed_at"] < first[o["customer_id"]]:
        first[o["customer_id"]] = o["placed_at"]

def check_coupon(r):
    c, o, problems = coupon[r["coupon_id"]], order[r["order_id"]], []
    if not c["start_date"] <= o["order_date"] <= c["end_date"]:
        problems.append("outside window")
    if c["coupon_code"] == "WELCOME10" and o["placed_at"] != first[o["customer_id"]]:
        problems.append("welcome not first")
    pre = Decimal(str(o["order_total"])) + Decimal(str(r["discount_amount"]))
    due = (pre * Decimal(str(c["discount_percent"])) / 100).quantize(Decimal("0.01"), ROUND_HALF_UP)
    if due != Decimal(str(r["discount_amount"])):
        problems.append("wrong amount")
    return problems

problems = Counter(p for r in ORDER_COUPONS for p in check_coupon(r))
print("checked", len(ORDER_COUPONS), "problems", dict(problems))
```

Output:

```text
checked 3583 problems {}
```

### FULL-A10 · Dataclasses

Define a frozen `@dataclass Shipment` with `shipment_id`, `carrier`, `method`, `shipped`, `delivered` (datetimes or
None) and properties `hours` and `late` (promise 48 h Express, 96 h otherwise). Build them from SHIPMENTS with a
classmethod `from_row`, then print per method the delivered shipments, the late ones and the slowest shipment.

```python
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime
from bazaar_full import SHIPMENTS

@dataclass(frozen=True)
class Shipment:
    shipment_id: int
    carrier: str
    method: str
    shipped: datetime
    delivered: datetime | None

    @classmethod
    def from_row(cls, r):
        return cls(r["shipment_id"], r["carrier_name"], r["delivery_method"],
                   datetime.fromisoformat(r["shipped_at"]),
                   datetime.fromisoformat(r["delivered_at"]) if r["delivered_at"] else None)

    @property
    def hours(self):
        return None if self.delivered is None else (self.delivered - self.shipped).total_seconds() / 3600

    @property
    def late(self):
        return self.hours is not None and self.hours > (48 if self.method == "Express" else 96)

shipments = [Shipment.from_row(r) for r in SHIPMENTS]
by_method = defaultdict(list)
for s in shipments:
    if s.delivered:
        by_method[s.method].append(s)
for m, rows in sorted(by_method.items()):
    slow = max(rows, key=lambda s: s.hours)
    print(f"{m:9} {len(rows):>6,} late {sum(s.late for s in rows):>5,}  slowest #{slow.shipment_id} "
          f"{slow.carrier} {slow.hours:.0f} h")
```

Output:

```text
Express    5,361 late     0  slowest #26 Bazaar Logistics 48 h
Locker     1,513 late   417  slowest #133 Bazaar Logistics 120 h
Standard  22,370 late 6,303  slowest #32 Bazaar Logistics 120 h
```

### FULL-A11 · Combinations

Basket analysis: for every order with two or more products, count each pair of products bought together with
`itertools.combinations` over the sorted product ids. Print the five most frequent pairs with product names.

```python
from collections import Counter, defaultdict
from itertools import combinations
from bazaar_full import ORDER_ITEMS, PRODUCTS
basket = defaultdict(set)
for i in ORDER_ITEMS:
    basket[i["order_id"]].add(i["product_id"])
pairs = Counter(p for items in basket.values() if len(items) > 1 for p in combinations(sorted(items), 2))
name = {p["product_id"]: p["product_name"] for p in PRODUCTS}
print("orders with 2+ products:", sum(len(b) > 1 for b in basket.values()))
for (a, b), n in sorted(pairs.items(), key=lambda kv: (-kv[1], name[kv[0][0]], name[kv[0][1]]))[:5]:
    print(f"{n:>3}  {name[a]} + {name[b]}")
```

Output:

```text
orders with 2+ products: 15384
 15  Plush Bear 30cm - Green + Kids Scooter - Blue
 14  Jigsaw Puzzle 1000pc - Black + Kids Scooter - Black
 14  USB-C Charger 65W - Blue + Wireless Mouse - White
 14  Yoga Mat 6mm - Blue + Cycling Gloves - Gray
 13  Building Blocks 500pc - Gray + Science Kit - Black
```

### FULL-A12 · Heaps

Use `heapq.nlargest` to print the five customers with the highest Closed spend (name, region, orders, spend) and
`heapq.nsmallest` for the five products with the lowest average rating among those with at least 10 reviews.

```python
import heapq
from collections import defaultdict
from bazaar_full import CUSTOMERS, ORDERS, PRODUCT_REVIEWS, PRODUCTS
spend, orders = defaultdict(float), defaultdict(int)
for o in ORDERS:
    if o["order_status"] == "Closed":
        spend[o["customer_id"]] += o["order_total"]
        orders[o["customer_id"]] += 1
customer = {c["customer_id"]: c for c in CUSTOMERS}
for cid in heapq.nlargest(5, spend, key=spend.get):
    c = customer[cid]
    print(f"{c['customer_name']:20} {c['region']:6} {orders[cid]:>5} {spend[cid]:>10,.2f}")
ratings = defaultdict(list)
for r in PRODUCT_REVIEWS:
    ratings[r["product_id"]].append(r["rating"])
avg = {p: sum(v) / len(v) for p, v in ratings.items() if len(v) >= 10}
name = {p["product_id"]: p["product_name"] for p in PRODUCTS}
for pid in heapq.nsmallest(5, avg, key=lambda p: (avg[p], p)):
    print(f"{name[pid]:32} {avg[pid]:.2f} ({len(ratings[pid])} reviews)")
```

Output:

```text
Mason Patel          West    1299  79,876.97
Layla Green          West     749  49,044.08
Layla Lewis          West     540  35,942.56
Isaac Morgan         West     456  30,340.47
Julian Singh         East     395  24,387.55
Biography Hardcover - Black      3.00 (12 reviews)
Daily Moisturizer 50ml - Blue    3.09 (11 reviews)
Adjustable Dumbbells - White     3.09 (11 reviews)
Jigsaw Puzzle 1000pc - Black     3.33 (12 reviews)
Slim Fit Jeans - Gray            3.40 (10 reviews)
```

### FULL-A13 · Nested JSON

Write `order_document(order_id)` that returns one order as a nested dict: the order with its customer, seller,
`lines` (with product names), `payments`, `coupon`, `shipment` and `returns`. Dump the order with the most lines to
`order.json`, load it back and check that the line totals add up to `order_total`.

```python
import json
from collections import defaultdict
from bazaar_full import (COUPONS, CUSTOMERS, ORDER_COUPONS, ORDER_ITEMS, ORDERS, PAYMENTS, PRODUCTS, RETURNS,
                         SELLERS, SHIPMENTS)
order = {o["order_id"]: o for o in ORDERS}
customer = {c["customer_id"]: c for c in CUSTOMERS}
seller = {s["seller_id"]: s for s in SELLERS}
product = {p["product_id"]: p["product_name"] for p in PRODUCTS}
lines, pays = defaultdict(list), defaultdict(list)
for i in ORDER_ITEMS:
    lines[i["order_id"]].append(i)
for p in PAYMENTS:
    pays[p["order_id"]].append(p)
coupon_code = {c["coupon_id"]: c["coupon_code"] for c in COUPONS}
coupon = {oc["order_id"]: oc for oc in ORDER_COUPONS}
shipment = {s["order_id"]: s for s in SHIPMENTS}
ret = {r["order_item_id"]: r for r in RETURNS}

def order_document(order_id):
    o = order[order_id]
    oc = coupon.get(order_id)
    return {**{k: o[k] for k in ("order_id", "order_reference", "order_status", "order_date", "order_total")},
            "customer": customer[o["customer_id"]]["customer_name"],
            "seller": seller[o["seller_id"]]["seller_name"],
            "lines": [{"product": product[i["product_id"]], "quantity": i["quantity"],
                       "unit_price": i["unit_price"]} for i in lines[order_id]],
            "payments": [{"method": p["payment_method"], "amount": p["paid_amount"]} for p in pays[order_id]],
            "coupon": oc and {"code": coupon_code[oc["coupon_id"]], "discount": oc["discount_amount"]},
            "shipment": shipment.get(order_id),
            "returns": [ret[i["order_item_id"]] for i in lines[order_id] if i["order_item_id"] in ret]}

biggest = max(lines, key=lambda k: (len(lines[k]), -k))
with open("order.json", "w", encoding="utf-8") as f:
    json.dump(order_document(biggest), f, indent=2)
with open("order.json", encoding="utf-8") as f:
    doc = json.load(f)
print(doc["order_reference"], doc["customer"], "lines", len(doc["lines"]), "payments", len(doc["payments"]))
assert abs(sum(l["quantity"] * l["unit_price"] for l in doc["lines"]) - doc["order_total"]) < 0.005
print(json.dumps(doc["lines"][:2]))
```

Output:

```text
EB-20240101-000004 Alexander Collins lines 5 payments 1
[{"product": "Electric Kettle 1.7L - Green", "quantity": 1, "unit_price": 34.99}, {"product": "LED Desk Lamp - Green", "quantity": 1, "unit_price": 26.99}]
```

### FULL-A14 · Rule-based segments

As of 2025-01-01, segment the customers who ordered: `Champion` (10+ Closed orders and last order within 30 days),
`Loyal` (10+ Closed orders), `At risk` (last order more than 90 days ago), `Regular` (everyone else); the first rule
that matches wins. Write `segment(closed_orders, days_since)` and print per segment the customers, average Closed
orders and average Closed spend.

```python
from collections import defaultdict
from datetime import date
from bazaar_full import ORDERS

def segment(closed_orders, days_since):
    if closed_orders >= 10 and days_since <= 30:
        return "Champion"
    if closed_orders >= 10:
        return "Loyal"
    if days_since > 90:
        return "At risk"
    return "Regular"

closed, spend, last = defaultdict(int), defaultdict(float), {}
for o in ORDERS:
    c = o["customer_id"]
    last[c] = max(last.get(c, ""), o["order_date"])
    if o["order_status"] == "Closed":
        closed[c] += 1
        spend[c] += o["order_total"]
groups = defaultdict(list)
for c, d in last.items():
    groups[segment(closed[c], (date(2025, 1, 1) - date.fromisoformat(d)).days)].append(c)
for seg, cs in sorted(groups.items(), key=lambda kv: -sum(spend[c] for c in kv[1]) / len(kv[1])):
    print(f"{seg:9} {len(cs):>5} avg orders {sum(closed[c] for c in cs) / len(cs):6.2f} "
          f"avg spend {sum(spend[c] for c in cs) / len(cs):9,.2f}")
```

Output:

```text
Champion    653 avg orders  32.60 avg spend  2,113.59
Loyal        92 avg orders  12.14 avg spend    739.59
Regular    1069 avg orders   5.72 avg spend    369.02
At risk     183 avg orders   3.97 avg spend    251.07
```

### FULL-A15 · Risk flags

`backup_note` = `Flagged for fraud review` marks orders sent to the fraud team. Per sales channel print the orders,
the flagged ones and their share (two decimals), and how many flagged orders later had a return request. Then print
the five customers with the most flagged orders.

```python
from collections import Counter
from bazaar_full import CUSTOMERS, ORDER_ITEMS, ORDERS, RETURNS
CHANNEL = {"A": "Mobile app", "B": "Website", "C": "Voice assistant"}
flagged = [o for o in ORDERS if o["backup_note"] == "Flagged for fraud review"]
line_order = {i["order_item_id"]: i["order_id"] for i in ORDER_ITEMS}
with_return = {line_order[r["order_item_id"]] for r in RETURNS}
total = Counter(o["sales_channel"] for o in ORDERS)
flags = Counter(o["sales_channel"] for o in flagged)
returned = Counter(o["sales_channel"] for o in flagged if o["order_id"] in with_return)
for ch in sorted(total):
    print(f"{CHANNEL[ch]:16} {total[ch]:>6,} flagged {flags[ch]:>3} {100 * flags[ch] / total[ch]:.2f}% "
          f"with return {returned[ch]}")
name = {c["customer_id"]: c["customer_name"] for c in CUSTOMERS}
print([(name[c], n) for c, n in Counter(o["customer_id"] for o in flagged).most_common(5)])
```

Output:

```text
Mobile app       18,541 flagged 185 1.00% with return 7
Website          10,873 flagged 124 1.14% with return 3
Voice assistant   2,559 flagged  20 0.78% with return 0
[('Mason Patel', 13), ('Julian Singh', 8), ('Layla Green', 8), ('Isaac Morgan', 7), ('Layla Lewis', 5)]
```

## Expert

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

```python
import csv
from collections import defaultdict
from datetime import datetime
from bazaar_full import (CUSTOMERS, ORDER_COUPONS, ORDER_ITEMS, ORDERS, PAYMENTS, PRODUCT_REVIEWS, RETURNS,
                         SELLERS, SHIPMENTS)

def order_facts():
    region = {c["customer_id"]: c["region"] for c in CUSTOMERS}
    dept = {s["seller_id"]: s["department"] for s in SELLERS}
    lines, units, line_order = defaultdict(int), defaultdict(int), {}
    for i in ORDER_ITEMS:
        lines[i["order_id"]] += 1
        units[i["order_id"]] += i["quantity"]
        line_order[i["order_item_id"]] = i["order_id"]
    discount = {c["order_id"]: c["discount_amount"] for c in ORDER_COUPONS}
    paid, gift = defaultdict(float), defaultdict(float)
    for p in PAYMENTS:
        paid[p["order_id"]] += p["paid_amount"]
        if p["payment_method"] == "GiftCard":
            gift[p["order_id"]] += p["paid_amount"]
    ship = {s["order_id"]: s for s in SHIPMENTS}
    refunds = defaultdict(float)
    for r in RETURNS:
        if r["return_status"] == "Refunded":
            refunds[line_order[r["order_item_id"]]] += r["refund_amount"]
    ratings = defaultdict(list)
    for r in PRODUCT_REVIEWS:
        ratings[line_order[r["order_item_id"]]].append(r["rating"])
    rows = []
    for o in ORDERS:
        oid, s = o["order_id"], ship.get(o["order_id"])
        hours = None
        if s and s["delivered_at"]:
            hours = (datetime.fromisoformat(s["delivered_at"])
                     - datetime.fromisoformat(s["shipped_at"])).total_seconds() / 3600
        rows.append({"order_id": oid, "order_date": o["order_date"], "channel": o["sales_channel"],
                     "status": o["order_status"], "customer_id": o["customer_id"],
                     "region": region[o["customer_id"]], "seller_id": o["seller_id"],
                     "department": dept[o["seller_id"]], "lines": lines[oid], "units": units[oid],
                     "order_total": o["order_total"], "discount": discount.get(oid, 0.0),
                     "paid": round(paid[oid], 2), "gift_card_paid": round(gift[oid], 2),
                     "delivery_method": s and s["delivery_method"], "hours_to_deliver": hours,
                     "refunds": round(refunds[oid], 2),
                     "rating": sum(ratings[oid]) / len(ratings[oid]) if ratings[oid] else None})
    return rows

rows = order_facts()
with open("order_facts.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
agg = defaultdict(lambda: {"orders": 0, "revenue": 0.0, "discount": 0.0, "refunds": 0.0, "ratings": []})
for r in rows:
    a = agg[r["department"]]
    a["orders"] += 1
    a["revenue"] += r["order_total"] if r["status"] == "Closed" else 0
    a["discount"] += r["discount"]
    a["refunds"] += r["refunds"]
    if r["rating"] is not None:
        a["ratings"].append(r["rating"])
for d, a in sorted(agg.items(), key=lambda kv: -kv[1]["revenue"]):
    print(f"{d:18} {a['orders']:>5} {a['revenue']:>11,.2f} {a['discount']:>9,.2f} {a['refunds']:>9,.2f} "
          f"{sum(a['ratings']) / len(a['ratings']):.2f}")

assert len(rows) == 31973 and len({r["order_id"] for r in rows}) == 31973
assert round(sum(r["paid"] for r in rows), 2) == round(sum(p["paid_amount"] for p in PAYMENTS), 2)
assert round(sum(r["discount"] for r in rows), 2) == round(sum(c["discount_amount"] for c in ORDER_COUPONS), 2)
assert sum(r["units"] for r in rows) == sum(o["item_count"] for o in ORDERS)
assert sum(r["hours_to_deliver"] is not None for r in rows) == 29244
print("all checks passed")
```

Output:

```text
Sports & Outdoors   4322  354,473.83  6,414.60  7,870.54 4.07
Electronics         4100  348,405.43  7,612.63  6,824.40 3.94
Toys & Games        4668  278,983.77  5,874.81  6,609.35 4.02
Fashion             3706  260,819.81  4,016.31  5,008.87 3.93
Home & Kitchen      3811  230,173.84  3,901.35  4,433.86 3.92
Beauty              3791  165,787.77  2,931.65  3,380.24 4.02
Books               3729  137,517.50  2,343.08  2,837.07 4.02
Grocery             3846  112,484.50  2,039.54  2,260.78 4.00
all checks passed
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

```python
from collections import defaultdict
from datetime import datetime
from bazaar_full import (ORDER_ITEMS, ORDERS, PRODUCT_REVIEWS, RETURNS, SELLER_PAYOUTS, SELLER_PRODUCTS, SELLERS,
                         SHIPMENTS)

def scorecard():
    order = {o["order_id"]: o for o in ORDERS}
    orders, revenue = defaultdict(int), defaultdict(float)
    for o in ORDERS:
        orders[o["seller_id"]] += 1
        if o["order_status"] == "Closed":
            revenue[o["seller_id"]] += o["order_total"]
    delivered, on_time = defaultdict(int), defaultdict(int)
    for s in SHIPMENTS:
        if s["shipment_status"] == "Delivered":
            sid = order[s["order_id"]]["seller_id"]
            hours = (datetime.fromisoformat(s["delivered_at"])
                     - datetime.fromisoformat(s["shipped_at"])).total_seconds() / 3600
            delivered[sid] += 1
            on_time[sid] += hours <= (48 if s["delivery_method"] == "Express" else 96)
    returned = {r["order_item_id"]: r["return_quantity"] for r in RETURNS}
    line_seller, sold, back = {}, defaultdict(int), defaultdict(int)
    for i in ORDER_ITEMS:
        o = order[i["order_id"]]
        line_seller[i["order_item_id"]] = o["seller_id"]
        if o["order_status"] == "Closed":
            sold[o["seller_id"]] += i["quantity"]
            back[o["seller_id"]] += returned.get(i["order_item_id"], 0)
    ratings = defaultdict(list)
    for r in PRODUCT_REVIEWS:
        ratings[line_seller[r["order_item_id"]]].append(r["rating"])
    payout = defaultdict(float)
    for p in SELLER_PAYOUTS:
        payout[p["seller_id"]] += p["net_payout"]
    listings, empty = defaultdict(int), defaultdict(int)
    for sp in SELLER_PRODUCTS:
        listings[sp["seller_id"]] += 1
        empty[sp["seller_id"]] += sp["stock_units"] == 0
    cards = []
    for s in SELLERS:
        sid = s["seller_id"]
        c = {"name": s["seller_name"], "department": s["department"], "orders": orders[sid],
             "closed_revenue": round(revenue[sid], 2), "on_time_pct": 100 * on_time[sid] / delivered[sid],
             "return_rate_pct": 100 * back[sid] / sold[sid],
             "avg_rating": sum(ratings[sid]) / len(ratings[sid]), "net_payout": round(payout[sid], 2),
             "listings": listings[sid], "out_of_stock": empty[sid]}
        c["score"] = c["on_time_pct"] - 10 * c["return_rate_pct"] + 10 * c["avg_rating"]
        cards.append(c)
    return cards

cards = scorecard()
for c in sorted(cards, key=lambda c: (-c["score"], c["name"]))[:10]:
    print(f"{c['name']:22} {c['department']:18} on time {c['on_time_pct']:5.1f}% returns "
          f"{c['return_rate_pct']:4.2f}% rating {c['avg_rating']:.2f} score {c['score']:.2f}")

assert len(cards) == 80
best = max(cards, key=lambda c: c["score"])
assert best["name"] == "Summit Ridge Hub" and round(best["score"], 2) == 108.14
assert sum(c["listings"] for c in cards) == 3996 and sum(c["out_of_stock"] for c in cards) == 11
assert round(sum(c["net_payout"] for c in cards), 2) == round(sum(p["net_payout"] for p in SELLER_PAYOUTS), 2)
print("all checks passed")
```

Output:

```text
Summit Ridge Hub       Books              on time  78.6% returns 0.85% rating 3.81 score 108.14
Sage Valley Hub        Home & Kitchen     on time  79.9% returns 1.43% rating 4.23 score 107.83
Stonebridge Shop       Electronics        on time  83.7% returns 1.62% rating 3.91 score 106.57
Aspen Crest Depot      Beauty             on time  81.2% returns 1.70% rating 4.04 score 104.58
Granite Peak Traders   Fashion            on time  82.5% returns 1.85% rating 4.00 score 104.03
Elm Grove Depot        Books              on time  77.0% returns 1.51% rating 4.15 score 103.41
Harbor Point Shop      Fashion            on time  80.9% returns 1.52% rating 3.76 score 103.37
Pine Valley Depot      Electronics        on time  76.6% returns 1.50% rating 4.15 score 103.08
Oak Harbor Goods       Grocery            on time  77.5% returns 1.50% rating 4.03 score 102.75
Juniper Hill Shop      Beauty             on time  79.4% returns 1.40% rating 3.73 score 102.66
all checks passed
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

```python
from collections import defaultdict
from decimal import Decimal
from bazaar_full import ORDER_COUPONS, ORDERS, PAYMENTS, RETURNS, SELLER_PAYOUTS

MEASURES = ("closed_sales", "coupon_discount", "cash_in", "refunds", "commission", "paid_to_sellers")

def cash_bridge():
    d = defaultdict(lambda: dict.fromkeys(MEASURES, Decimal("0")))

    def add(when, measure, amount):
        d[when[:7]][measure] += Decimal(str(amount))

    order_date = {}
    for o in ORDERS:
        order_date[o["order_id"]] = o["order_date"]
        if o["order_status"] == "Closed":
            add(o["order_date"], "closed_sales", o["order_total"])
    for c in ORDER_COUPONS:
        add(order_date[c["order_id"]], "coupon_discount", c["discount_amount"])
    for p in PAYMENTS:
        add(p["paid_at"], "cash_in", p["paid_amount"])
    for r in RETURNS:
        if r["return_status"] == "Refunded":
            add(r["requested_at"], "refunds", r["refund_amount"])
    for p in SELLER_PAYOUTS:
        add(p["payout_month"], "commission", p["commission_amount"])
        add(p["paid_date"], "paid_to_sellers", p["net_payout"])
    first, last = min(d), max(d)
    months, y, m = [], int(first[:4]), int(first[5:])
    while f"{y:04}-{m:02}" <= last:
        months.append(f"{y:04}-{m:02}")
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    return {k: d[k] for k in months}

bridge = cash_bridge()
print("month   " + "".join(f"{m:>16}" for m in MEASURES))
for month, row in bridge.items():
    print(month + " " + "".join(f"{row[m]:>16,}" for m in MEASURES))

assert list(bridge)[0] == "2024-01" and list(bridge)[-1] == "2025-01"
assert sum(m["cash_in"] for m in bridge.values()) == sum(Decimal(str(p["paid_amount"])) for p in PAYMENTS)
assert sum(m["commission"] for m in bridge.values()) == sum(Decimal(str(p["commission_amount"])) for p in SELLER_PAYOUTS)
assert bridge["2024-01"]["paid_to_sellers"] == 0 and bridge["2025-01"]["closed_sales"] == 0
print("all checks passed")
```

Output:

```text
month       closed_sales coupon_discount         cash_in         refunds      commission paid_to_sellers
2024-01       142,748.74        4,110.42      145,301.20        1,410.43       16,904.62               0
2024-02       138,945.15        2,295.74      141,618.84        2,791.02       16,416.42      125,844.12
2024-03       152,029.11        2,849.19      156,864.58        2,734.53       17,866.97      122,528.73
2024-04       138,380.14          804.30      141,398.56        2,414.29       16,539.68      134,162.14
2024-05       146,988.22        1,964.06      150,162.09        3,528.85       17,424.41      121,840.46
2024-06       152,923.24          135.57      156,039.50        3,504.74       18,006.16      129,563.81
2024-07       174,665.47        3,832.08      179,463.03        3,041.66       20,647.69      134,917.08
2024-08       154,991.57        3,197.08      158,205.88        3,623.97       18,241.46      154,017.78
2024-09       147,053.75           15.40      151,442.77        2,327.78       17,396.86      136,750.11
2024-10       153,632.70        2,263.92      158,467.68        3,046.73       18,171.92      129,656.89
2024-11       176,876.11        1,266.27      179,713.69        2,956.86       20,808.38      135,460.78
2024-12       209,412.25       12,399.94      275,975.64        5,933.81       23,977.31      156,067.73
2025-01                0               0          667.65        1,910.44               0      185,434.94
all checks passed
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

```python
import csv
from collections import Counter, defaultdict
from bazaar_full import (CUSTOMER_ADDRESSES, CUSTOMERS, ORDER_COUPONS, ORDER_ITEMS, ORDERS, PRODUCT_REVIEWS,
                         RETURNS)

def customer_360():
    home = {a["customer_id"]: a["state"] for a in CUSTOMER_ADDRESSES if a["address_type"] == "Shipping"}
    billing = {a["customer_id"] for a in CUSTOMER_ADDRESSES if a["address_type"] == "Billing"}
    owner = {o["order_id"]: o["customer_id"] for o in ORDERS}
    orders, spend, first, last = Counter(), defaultdict(float), {}, {}
    for o in ORDERS:
        c = o["customer_id"]
        orders[c] += 1
        if o["order_status"] == "Closed":
            spend[c] += o["order_total"]
        first[c] = min(first.get(c, o["order_date"]), o["order_date"])
        last[c] = max(last.get(c, o["order_date"]), o["order_date"])
    coupons = Counter(owner[oc["order_id"]] for oc in ORDER_COUPONS)
    line_customer = {i["order_item_id"]: owner[i["order_id"]] for i in ORDER_ITEMS}
    requests, refunds = Counter(), defaultdict(float)
    for r in RETURNS:
        c = line_customer[r["order_item_id"]]
        requests[c] += 1
        refunds[c] += r["refund_amount"] or 0
    ratings = defaultdict(list)
    for r in PRODUCT_REVIEWS:
        ratings[r["customer_id"]].append(r["rating"])
    return [{"customer_id": c["customer_id"], "name": c["customer_name"], "region": c["region"],
             "home_state": home[c["customer_id"]], "has_billing": c["customer_id"] in billing,
             "orders": orders[c["customer_id"]], "closed_spend": round(spend[c["customer_id"]], 2),
             "first_order": first.get(c["customer_id"]), "last_order": last.get(c["customer_id"]),
             "coupons_used": coupons[c["customer_id"]], "return_requests": requests[c["customer_id"]],
             "refunds_received": round(refunds[c["customer_id"]], 2), "reviews": len(ratings[c["customer_id"]]),
             "avg_rating_given": round(sum(ratings[c["customer_id"]]) / len(ratings[c["customer_id"]]), 2)
             if ratings[c["customer_id"]] else None} for c in CUSTOMERS]

rows = customer_360()
with open("customer_360.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
with open("customer_360.csv", newline="", encoding="utf-8") as f:
    back = list(csv.DictReader(f))
per = defaultdict(lambda: [0, 0, 0.0])
for r in back:                       # everything read from CSV is a string
    p = per[r["region"]]
    p[0] += 1
    p[1] += r["orders"] == "0"
    p[2] += float(r["closed_spend"])
for region, (n, never, spend) in sorted(per.items(), key=lambda kv: -kv[1][2]):
    print(f"{region:6} {n:>4} never ordered {never} spend {spend:>11,.2f}")

assert len(rows) == 2000 and sum(r["orders"] == 0 for r in rows) == 3
assert sum(r["orders"] for r in rows) == len(ORDERS) and sum(r["has_billing"] for r in rows) == 593
assert sum(r["coupons_used"] for r in rows) == len(ORDER_COUPONS)
assert sum(r["return_requests"] for r in rows) == len(RETURNS) and sum(r["reviews"] for r in rows) == len(PRODUCT_REVIEWS)
assert len(list(csv.DictReader(open("customer_360.csv", newline="", encoding="utf-8")))) == 2000
print("all checks passed")
```

Output:

```text
South   720 never ordered 1 spend  596,545.71
West    480 never ordered 1 spend  556,962.55
North   480 never ordered 0 spend  397,941.84
East    320 never ordered 1 spend  337,196.35
all checks passed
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

```python
from collections import defaultdict
from bazaar_full import ORDERS

def month_index(iso):
    return int(iso[:4]) * 12 + int(iso[5:7]) - 1

def retention(max_offset=5):
    first = {}
    for o in ORDERS:
        c = o["customer_id"]
        if c not in first or o["order_date"] < first[c]:
            first[c] = o["order_date"]
    active = defaultdict(set)          # (cohort, k) -> customers
    for o in ORDERS:
        c = o["customer_id"]
        cohort = first[c][:7]
        active[(cohort, month_index(o["order_date"]) - month_index(first[c]))].add(c)
    size = defaultdict(int)
    for d in first.values():
        size[d[:7]] += 1
    return {cohort: [size[cohort]] + [round(100 * len(active[(cohort, k)]) / size[cohort], 1)
                                      for k in range(max_offset + 1)] for cohort in sorted(size)}

m = retention()
print("cohort   size" + "".join(f"{'M' + str(k):>7}" for k in range(6)))
for cohort, row in m.items():
    print(f"{cohort} {row[0]:>6}" + "".join(f"{v:>7}" for v in row[1:]))

assert len(m) == 12 and all(row[1] == 100.0 for row in m.values())
assert m["2024-01"][0] == 973 and m["2024-01"][2] == 56.8
assert sum(row[0] for row in m.values()) == 1997
assert m["2024-12"][2:] == [0.0] * 5
print("all checks passed")
```

Output:

```text
cohort   size     M0     M1     M2     M3     M4     M5
2024-01    973  100.0   56.8   61.7   58.6   60.7   60.0
2024-02    408  100.0   49.3   42.4   47.5   49.3   51.5
2024-03    263  100.0   39.5   38.8   43.7   49.8   44.5
2024-04    129  100.0   38.0   40.3   43.4   34.9   41.9
2024-05     86  100.0   34.9   44.2   38.4   36.0   41.9
2024-06     56  100.0   44.6   41.1   42.9   51.8   39.3
2024-07     27  100.0   33.3   44.4   18.5   37.0   74.1
2024-08     29  100.0   41.4   41.4   41.4   51.7    0.0
2024-09     11  100.0   36.4   27.3   36.4    0.0    0.0
2024-10      7  100.0   42.9   42.9    0.0    0.0    0.0
2024-11      6  100.0   50.0    0.0    0.0    0.0    0.0
2024-12      2  100.0    0.0    0.0    0.0    0.0    0.0
all checks passed
```
