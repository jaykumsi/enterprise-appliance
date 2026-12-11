# 59 · Full Source System (all 16 tables) — instructor solutions

[Instructor index](README.md) · [Student questions](../questions/59_full_system.md) · Source: [59_full_system.py](59_full_system.py)

Reference answers only: any answer that produces the same result is acceptable. Output shown is from an actual run against `maplemain_distribution_full.py`.

## Beginner

### FULL-B01 · Exploring the tables

Import the module and print every table name with its row count, largest first, and the total. Use
`vars(maplemain_distribution_full)` and keep only the upper-case names that hold a list.

```python
import maplemain_distribution_full
tables = {n: rows for n, rows in vars(maplemain_distribution_full).items() if n.isupper() and isinstance(rows, list)}
for name, rows in sorted(tables.items(), key=lambda kv: -len(kv[1])):
    print(f"{name:24} {len(rows):>5}")
print("total", sum(len(r) for r in tables.values()))
```

Output:

```text
TRACKING_EVENTS           1194
SHIPMENT_STATUS_HISTORY    672
SHIPMENT_PACKAGES          427
DELIVERY_ATTEMPTS          403
SHIPMENTS                  240
SHIPMENT_DESTINATIONS      240
CARRIER_INVOICES           173
VEHICLES                   150
DRIVERS                    150
CARRIER_RATES              150
CUSTOMER_ADDRESSES         128
CUSTOMERS                  100
DELIVERY_RATINGS            69
CARRIERS                    50
HUBS                        50
PACKAGE_CLAIMS              30
total 4226
```

### FULL-B02 · Lookups by key

Build `carrier_by_code` from CARRIERS and index VEHICLES and DRIVERS by `carrier_id` (dict of lists). Print for
`CR-0001`, `CR-0025` and `CR-0050` the name, service level, vehicle types with capacity and the number of drivers.

```python
from collections import defaultdict
from maplemain_distribution_full import CARRIERS, DRIVERS, VEHICLES
carrier_by_code = {c["carrier_code"]: c for c in CARRIERS}
vehicles, drivers = defaultdict(list), defaultdict(list)
for v in VEHICLES:
    vehicles[v["carrier_id"]].append(v)
for d in DRIVERS:
    drivers[d["carrier_id"]].append(d)
for code in ("CR-0001", "CR-0025", "CR-0050"):
    c = carrier_by_code[code]
    fleet = ", ".join(f"{v['vehicle_type']} {v['capacity_kg']:,.0f} kg" for v in vehicles[c["carrier_id"]])
    print(code, c["carrier_name"], c["service_level"], "|", fleet, "|", len(drivers[c["carrier_id"]]), "drivers")
```

Output:

```text
CR-0001 Cedar Grove Parcel Services Ground | Van 900 kg, Box Truck 4,000 kg, Tractor-Trailer 18,000 kg | 3 drivers
CR-0025 Birch Hollow Parcel Services Express | Van 900 kg, Box Truck 4,000 kg, Tractor-Trailer 18,000 kg | 3 drivers
CR-0050 Birch Hollow Freight Lines Freight | Van 900 kg, Box Truck 4,000 kg, Tractor-Trailer 18,000 kg | 3 drivers
```

### FULL-B03 · Counting

Count SHIPMENTS per `status` with `collections.Counter`, then per (`status`, `shipment_category`).

```python
from collections import Counter
from maplemain_distribution_full import SHIPMENTS
print(Counter(s["status"] for s in SHIPMENTS).most_common())
for key, n in sorted(Counter((s["status"], s["shipment_category"]) for s in SHIPMENTS).items()):
    print(*key, n)
```

Output:

```text
[('Closed', 204), ('Open', 24), ('Pending', 12)]
Closed A 81
Closed B 16
Closed C 107
Open A 11
Open B 5
Open C 8
Pending A 4
Pending B 1
Pending C 7
```

### FULL-B04 · Code lookups

Translate `shipment_category` with `CATEGORY = {"A": "Standard", "B": "Express", "C": "Freight"}` and print per
category the shipments, packages and freight.

```python
from collections import defaultdict
from maplemain_distribution_full import SHIPMENTS
CATEGORY = {"A": "Standard", "B": "Express", "C": "Freight"}
tot = defaultdict(lambda: [0, 0, 0.0])
for s in SHIPMENTS:
    t = tot[CATEGORY.get(s["shipment_category"], s["shipment_category"])]
    t[0] += 1
    t[1] += s["declared_packages"]
    t[2] += s["freight_charge"]
for name, (n, p, f) in sorted(tot.items(), key=lambda kv: -kv[1][2]):
    print(f"{name:8} {n:>3} shipments {p:>3} packages {f:>10,.2f}")
```

Output:

```text
Freight  122 shipments 209 packages  21,568.13
Standard  96 shipments 176 packages   2,597.22
Express   22 shipments  42 packages   1,052.06
```

### FULL-B05 · Dates

Count the shipments per month of `ship_date`, printed as `January 2024`, ... (`strftime("%B %Y")`), with the freight.

```python
from collections import defaultdict
from datetime import date
from maplemain_distribution_full import SHIPMENTS
n, freight = defaultdict(int), defaultdict(float)
for s in SHIPMENTS:
    n[s["ship_date"][:7]] += 1
    freight[s["ship_date"][:7]] += s["freight_charge"]
for m in sorted(n):
    print(f"{date.fromisoformat(m + '-01'):%B %Y}".ljust(15), f"{n[m]:>3} {freight[m]:>9,.2f}")
```

Output:

```text
January 2024     21  2,677.66
February 2024    19  2,548.06
March 2024       20  2,584.66
April 2024       20  1,268.38
May 2024         20  2,248.07
June 2024        20  1,696.74
July 2024        20  2,600.72
August 2024      20  1,845.52
September 2024   20  2,385.38
October 2024     20  1,503.44
November 2024    20  1,806.75
December 2024    20  2,052.03
```

### FULL-B06 · Sets

Build the set of cities with a pickup station and the set with a sorting hub. Print how many cities have both, and
the cities that have only one of the two.

```python
from maplemain_distribution_full import HUBS
pickup = {h["city"] for h in HUBS if h["hub_type"] == "Pickup"}
sort = {h["city"] for h in HUBS if h["hub_type"] == "Sort"}
print("both:", len(pickup & sort), "pickup only:", sorted(pickup - sort), "sort only:", sorted(sort - pickup))
```

Output:

```text
both: 25 pickup only: [] sort only: []
```

### FULL-B07 · Grouping

Count HUBS per `region` and, within each region, per `hub_type`. Print one line per region.

```python
from collections import Counter, defaultdict
from maplemain_distribution_full import HUBS
by_region = defaultdict(Counter)
for h in HUBS:
    by_region[h["region"]][h["hub_type"]] += 1
for region, c in sorted(by_region.items()):
    print(f"{region:6} {sum(c.values()):>2}  {dict(c)}")
```

Output:

```text
East    8  {'Pickup': 4, 'Sort': 4}
North  12  {'Pickup': 6, 'Sort': 6}
South  18  {'Pickup': 9, 'Sort': 9}
West   12  {'Pickup': 6, 'Sort': 6}
```

### FULL-B08 · Booleans

From CUSTOMER_ADDRESSES: addresses, primary ones (`sum()` of the booleans), customers with a Billing address, and the
customers whose Billing state differs from their Delivery state.

```python
from maplemain_distribution_full import CUSTOMER_ADDRESSES
print("addresses", len(CUSTOMER_ADDRESSES), "primary", sum(a["is_primary"] for a in CUSTOMER_ADDRESSES))
delivery = {a["customer_id"]: a["state"] for a in CUSTOMER_ADDRESSES if a["address_type"] == "Delivery"}
billing = {a["customer_id"]: a["state"] for a in CUSTOMER_ADDRESSES if a["address_type"] == "Billing"}
print("with billing", len(billing), "billing in another state", sum(billing[c] != delivery[c] for c in billing))
```

Output:

```text
addresses 128 primary 100
with billing 28 billing in another state 28
```

### FULL-B09 · Text output

Print the DELIVERY_RATINGS distribution: rating, comment, count, share in percent and a bar of `#`, from 5 down.

```python
from collections import Counter
from maplemain_distribution_full import DELIVERY_RATINGS
counts = Counter((r["rating"], r["rating_comment"]) for r in DELIVERY_RATINGS)
for (rating, comment), n in sorted(counts.items(), reverse=True):
    print(f"{rating} {comment:30} {n:>2} {100 * n / len(DELIVERY_RATINGS):5.1f}% {'#' * n}")
```

Output:

```text
5 Arrived early, great service   28  40.6% ############################
4 On time, no issues             20  29.0% ####################
3 Fine                           11  15.9% ###########
2 Box was dented                  6   8.7% ######
1 Very late                       4   5.8% ####
```

### FULL-B10 · Joining two tables

Freight per carrier service level: join SHIPMENTS to CARRIERS through a dict and print shipments and freight per
level.

```python
from collections import defaultdict
from maplemain_distribution_full import CARRIERS, SHIPMENTS
level = {c["carrier_id"]: c["service_level"] for c in CARRIERS}
n, freight = defaultdict(int), defaultdict(float)
for s in SHIPMENTS:
    n[level[s["carrier_id"]]] += 1
    freight[level[s["carrier_id"]]] += s["freight_charge"]
for lv in sorted(freight, key=freight.get, reverse=True):
    print(f"{lv:8} {n[lv]:>3} shipments {freight[lv]:>10,.2f}")
```

Output:

```text
Freight  122 shipments  21,568.13
Ground    96 shipments   2,597.22
Express   22 shipments   1,052.06
```

### FULL-B11 · Reading records

Print the claims of type Lost: claim date, status, amount, tracking number and shipment reference (through
SHIPMENT_PACKAGES and SHIPMENTS), oldest first.

```python
from maplemain_distribution_full import PACKAGE_CLAIMS, SHIPMENT_PACKAGES, SHIPMENTS
package = {p["package_id"]: p for p in SHIPMENT_PACKAGES}
ref = {s["shipment_id"]: s["shipment_reference"] for s in SHIPMENTS}
for c in sorted((c for c in PACKAGE_CLAIMS if c["claim_type"] == "Lost"), key=lambda c: c["claim_date"]):
    p = package[c["package_id"]]
    print(c["claim_date"], f"{c['claim_status']:8}", f"{c['claim_amount']:>7.2f}", p["tracking_number"], ref[p["shipment_id"]])
```

Output:

```text
2024-12-01 Approved  282.65 TRK24000000000378 RET-20241116-00211
2024-12-13 Approved  114.14 TRK24000000000389 RET-20241128-00219
2024-12-28 Open        9.66 TRK24000000000403 RET-20241211-00227
2024-12-29 Open      249.68 TRK24000000000409 RET-20241215-00230
2025-01-11 Approved  835.96 TRK24000000000419 RET-20241223-00235
```

### FULL-B12 · Strings

`tracking_number` looks like `TRK24000000000001` and `scan_reference` like `SCN-0000000001`. Check that every
tracking number starts with `TRK24`, has 17 characters and is unique, and that the scan references are unique.

```python
from maplemain_distribution_full import SHIPMENT_PACKAGES, TRACKING_EVENTS
tn = [p["tracking_number"] for p in SHIPMENT_PACKAGES]
print("bad format:", sum(not (t.startswith("TRK24") and len(t) == 17) for t in tn), "duplicates:", len(tn) - len(set(tn)))
refs = [t["scan_reference"] for t in TRACKING_EVENTS]
print("scan references", len(refs), "duplicates", len(refs) - len(set(refs)), "example", refs[-1])
```

Output:

```text
bad format: 0 duplicates: 0
scan references 1194 duplicates 0 example SCN-0000001194
```

### FULL-B13 · Filtering

List the packages heavier than 85 kg with tracking number, weight, shipment reference and category, heaviest first.

```python
from maplemain_distribution_full import SHIPMENT_PACKAGES, SHIPMENTS
ship = {s["shipment_id"]: s for s in SHIPMENTS}
heavy = sorted((p for p in SHIPMENT_PACKAGES if p["weight_kg"] > 85), key=lambda p: -p["weight_kg"])
for p in heavy:
    s = ship[p["shipment_id"]]
    print(p["tracking_number"], f"{p['weight_kg']:6.2f} kg", s["shipment_reference"], s["shipment_category"])
print(len(heavy), "packages")
```

Output:

```text
TRK24000000000195  89.94 kg RET-20240613-00109 C
TRK24000000000373  89.65 kg RET-20241112-00208 C
TRK24000000000285  89.07 kg RET-20240826-00157 C
TRK24000000000146  88.90 kg RET-20240430-00080 C
TRK24000000000410  88.63 kg RET-20241215-00230 C
TRK24000000000242  86.71 kg RET-20240723-00135 C
TRK24000000000065  86.09 kg RET-20240220-00034 C
TRK24000000000070  85.82 kg RET-20240224-00037 C
TRK24000000000165  85.58 kg RET-20240518-00092 C
TRK24000000000068  85.05 kg RET-20240223-00036 C
10 packages
```

### FULL-B14 · Counting distinct values

Per driver hire year: drivers and the number of distinct carriers they work for (a set per year).

```python
from collections import defaultdict
from maplemain_distribution_full import DRIVERS
carriers, n = defaultdict(set), defaultdict(int)
for d in DRIVERS:
    y = d["hire_date"][:4]
    n[y] += 1
    carriers[y].add(d["carrier_id"])
for y in sorted(n):
    print(f"{y}: {n[y]:>2} drivers for {len(carriers[y]):>2} carriers")
```

Output:

```text
2012: 11 drivers for 11 carriers
2013: 10 drivers for 10 carriers
2014: 11 drivers for 10 carriers
2015: 14 drivers for 14 carriers
2016: 20 drivers for 16 carriers
2017: 11 drivers for 11 carriers
2018:  7 drivers for  6 carriers
2019: 20 drivers for 17 carriers
2020: 15 drivers for 15 carriers
2021: 11 drivers for 10 carriers
2022: 14 drivers for 14 carriers
2023:  6 drivers for  6 carriers
```

### FULL-B15 · One-to-one joins

SHIPMENT_DESTINATIONS has one row per shipment. Count the shipments per origin hub and print the five busiest
pickup stations with their region.

```python
from collections import Counter
from maplemain_distribution_full import HUBS, SHIPMENT_DESTINATIONS
hub = {h["hub_id"]: h for h in HUBS}
c = Counter(d["origin_hub_id"] for d in SHIPMENT_DESTINATIONS)
for hid, n in sorted(c.items(), key=lambda kv: (-kv[1], hub[kv[0]]["hub_name"]))[:5]:
    print(f"{hub[hid]['hub_name']:26} {hub[hid]['region']:6} {n}")
```

Output:

```text
Denver pickup station      West   18
Seattle pickup station     West   18
Austin pickup station      South  13
Detroit pickup station     North  12
Madison pickup station     North  12
```

## Intermediate

### FULL-I01 · Reconciling

Check that every shipment's `declared_packages` equals its rows in SHIPMENT_PACKAGES. Print per status the
shipments, declared, rows and mismatches.

```python
from collections import Counter, defaultdict
from maplemain_distribution_full import SHIPMENT_PACKAGES, SHIPMENTS
rows = Counter(p["shipment_id"] for p in SHIPMENT_PACKAGES)
acc = defaultdict(lambda: [0, 0, 0, 0])
for s in SHIPMENTS:
    a = acc[s["status"]]
    a[0] += 1
    a[1] += s["declared_packages"]
    a[2] += rows[s["shipment_id"]]
    a[3] += s["declared_packages"] != rows[s["shipment_id"]]
for st, (n, d, r, bad) in sorted(acc.items(), key=lambda kv: -kv[1][0]):
    print(f"{st:8} {n:>3} shipments declared {d:>3} rows {r:>3} mismatches {bad}")
```

Output:

```text
Closed   204 shipments declared 363 rows 363 mismatches 0
Open      24 shipments declared  41 rows  41 mismatches 0
Pending   12 shipments declared  23 rows  23 mismatches 0
```

### FULL-I02 · Latest record per key

TRACKING_EVENTS is append-only. Keep the latest scan of every package in a dict (replace when `scan_time` is later),
then count packages per shipment status and latest scan.

```python
from collections import Counter
from maplemain_distribution_full import SHIPMENT_PACKAGES, SHIPMENTS, TRACKING_EVENTS
latest = {}
for t in TRACKING_EVENTS:
    if t["package_id"] not in latest or t["scan_time"] > latest[t["package_id"]]["scan_time"]:
        latest[t["package_id"]] = t
status = {s["shipment_id"]: s["status"] for s in SHIPMENTS}
c = Counter((status[p["shipment_id"]], latest[p["package_id"]]["event_status"]) for p in SHIPMENT_PACKAGES)
for key, n in sorted(c.items()):
    print(*key, n)
```

Output:

```text
Closed Delivered 363
Open InTransit 41
Pending PickedUp 23
```

### FULL-I03 · Date comparisons

For delivered packages: per category, delivered, late (Delivered scan date after `promised_date`) and the late share.
Pivot the scans into `{package_id: {status: scan_time}}` first.

```python
from collections import defaultdict
from maplemain_distribution_full import SHIPMENT_PACKAGES, SHIPMENTS, TRACKING_EVENTS
CATEGORY = {"A": "Standard", "B": "Express", "C": "Freight"}
scans = defaultdict(dict)
for t in TRACKING_EVENTS:
    scans[t["package_id"]][t["event_status"]] = t["scan_time"]
cat = {s["shipment_id"]: CATEGORY[s["shipment_category"]] for s in SHIPMENTS}
delivered, late = defaultdict(int), defaultdict(int)
for p in SHIPMENT_PACKAGES:
    d = scans[p["package_id"]].get("Delivered")
    if d:
        delivered[cat[p["shipment_id"]]] += 1
        late[cat[p["shipment_id"]]] += d[:10] > p["promised_date"]
for c in sorted(delivered, key=lambda c: -late[c] / delivered[c]):
    print(f"{c:8} delivered {delivered[c]:>3} late {late[c]:>2} ({100 * late[c] / delivered[c]:.1f}%)")
print("late packages:", sum(late.values()))
```

Output:

```text
Freight  delivered 182 late 59 (32.4%)
Standard delivered 152 late 41 (27.0%)
Express  delivered  29 late  0 (0.0%)
late packages: 100
```

### FULL-I04 · Timestamps

Per category, the average, shortest and longest hours from the PickedUp scan to the Delivered scan
(`datetime.fromisoformat`, then `(b - a).total_seconds() / 3600`).

```python
from collections import defaultdict
from datetime import datetime
from maplemain_distribution_full import SHIPMENT_PACKAGES, SHIPMENTS, TRACKING_EVENTS
CATEGORY = {"A": "Standard", "B": "Express", "C": "Freight"}
scans = defaultdict(dict)
for t in TRACKING_EVENTS:
    scans[t["package_id"]][t["event_status"]] = datetime.fromisoformat(t["scan_time"])
cat = {s["shipment_id"]: CATEGORY[s["shipment_category"]] for s in SHIPMENTS}
hours = defaultdict(list)
for p in SHIPMENT_PACKAGES:
    s = scans[p["package_id"]]
    if "Delivered" in s:
        hours[cat[p["shipment_id"]]].append((s["Delivered"] - s["PickedUp"]).total_seconds() / 3600)
for c, h in sorted(hours.items(), key=lambda kv: sum(kv[1]) / len(kv[1])):
    print(f"{c:8} {len(h):>3} packages avg {sum(h) / len(h):.1f} h, {min(h):.1f}..{max(h):.1f}")
```

Output:

```text
Express   29 packages avg 23.0 h, 23.0..23.0
Standard 152 packages avg 74.8 h, 47.0..119.0
Freight  182 packages avg 79.6 h, 47.0..119.0
```

### FULL-I05 · Lookups in ranges

Write `rated_cost(carrier_id, weight)` that finds the carrier's rate band with `weight_from_kg <= weight <
weight_to_kg` and returns `base_charge + per_kg_charge * weight`. Rate every package and print per category the
freight, the rated cost and the markup (freight / rated cost).

```python
from collections import defaultdict
from maplemain_distribution_full import CARRIER_RATES, SHIPMENT_PACKAGES, SHIPMENTS
CATEGORY = {"A": "Standard", "B": "Express", "C": "Freight"}
bands = defaultdict(list)
for r in CARRIER_RATES:
    bands[r["carrier_id"]].append(r)

def rated_cost(carrier_id, weight):
    r = next(r for r in bands[carrier_id] if r["weight_from_kg"] <= weight < r["weight_to_kg"])
    return r["base_charge"] + r["per_kg_charge"] * weight

ship = {s["shipment_id"]: s for s in SHIPMENTS}
rated = defaultdict(float)
for p in SHIPMENT_PACKAGES:
    rated[p["shipment_id"]] += rated_cost(ship[p["shipment_id"]]["carrier_id"], p["weight_kg"])
freight, cost = defaultdict(float), defaultdict(float)
for sid, rc in rated.items():
    c = CATEGORY[ship[sid]["shipment_category"]]
    freight[c] += ship[sid]["freight_charge"]
    cost[c] += rc
for c in sorted(freight, key=lambda c: -freight[c] / cost[c]):
    print(f"{c:8} freight {freight[c]:>9,.2f} rated {cost[c]:>8,.2f} markup {freight[c] / cost[c]:.2f}")
```

Output:

```text
Freight  freight 21,568.13 rated 7,358.81 markup 2.93
Express  freight  1,052.06 rated   815.66 markup 1.29
Standard freight  2,597.22 rated 2,092.20 markup 1.24
```

### FULL-I06 · Rebuilding totals

Rebuild the carrier invoices from the Closed shipments (count and freight per carrier and ship month, a dict with a
tuple key) and compare with CARRIER_INVOICES. Print the invoices checked, the mismatches and the months billed.

```python
from collections import defaultdict
from decimal import Decimal
from maplemain_distribution_full import CARRIER_INVOICES, SHIPMENTS
rebuilt = defaultdict(lambda: [0, Decimal(0)])
for s in SHIPMENTS:
    if s["status"] == "Closed":
        r = rebuilt[(s["carrier_id"], s["ship_date"][:7] + "-01")]
        r[0] += 1
        r[1] += Decimal(str(s["freight_charge"]))
bad = [i for i in CARRIER_INVOICES
       if rebuilt.get((i["carrier_id"], i["invoice_month"])) != [i["shipment_count"], Decimal(str(i["invoice_amount"]))]]
print("invoices", len(CARRIER_INVOICES), "rebuilt", len(rebuilt), "mismatches", len(bad))
print("months", sorted({i["invoice_month"][:7] for i in CARRIER_INVOICES})[0], "..",
      sorted({i["invoice_month"][:7] for i in CARRIER_INVOICES})[-1])
```

Output:

```text
invoices 173 rebuilt 173 mismatches 0
months 2024-01 .. 2024-11
```

### FULL-I07 · Pairing records

Pair every failed DELIVERY_ATTEMPTS row with the Delivered attempt of the same package (a dict by package). Per failed
outcome: attempts, those redelivered the next day and those redelivered by the same driver.

```python
from collections import defaultdict
from datetime import date
from maplemain_distribution_full import DELIVERY_ATTEMPTS
delivered = {a["package_id"]: a for a in DELIVERY_ATTEMPTS if a["attempt_outcome"] == "Delivered"}
acc = defaultdict(lambda: [0, 0, 0])
for a in DELIVERY_ATTEMPTS:
    if a["attempt_outcome"] != "Delivered":
        d = delivered[a["package_id"]]
        x = acc[a["attempt_outcome"]]
        x[0] += 1
        x[1] += (date.fromisoformat(d["attempt_at"][:10]) - date.fromisoformat(a["attempt_at"][:10])).days == 1
        x[2] += d["driver_id"] == a["driver_id"]
for outcome, (n, next_day, same) in sorted(acc.items(), key=lambda kv: -kv[1][0]):
    print(f"{outcome:15} {n} failed, next day {next_day}, same driver {same}")
```

Output:

```text
CustomerAbsent  22 failed, next day 22, same driver 11
NoAccess        18 failed, next day 18, same driver 9
```

### FULL-I08 · Chains of lookups

Per carrier with claims: claims, amount claimed and approved. Follow PACKAGE_CLAIMS → SHIPMENT_PACKAGES → SHIPMENTS →
CARRIERS and print the five with the most claimed.

```python
from collections import defaultdict
from maplemain_distribution_full import CARRIERS, PACKAGE_CLAIMS, SHIPMENT_PACKAGES, SHIPMENTS
shipment_of = {p["package_id"]: p["shipment_id"] for p in SHIPMENT_PACKAGES}
carrier_of = {s["shipment_id"]: s["carrier_id"] for s in SHIPMENTS}
name = {c["carrier_id"]: c["carrier_name"] for c in CARRIERS}
acc = defaultdict(lambda: [0, 0.0, 0.0])
for c in PACKAGE_CLAIMS:
    a = acc[carrier_of[shipment_of[c["package_id"]]]]
    a[0] += 1
    a[1] += c["claim_amount"]
    a[2] += c["claim_amount"] if c["claim_status"] == "Approved" else 0
for cid, (n, claimed, approved) in sorted(acc.items(), key=lambda kv: -kv[1][1])[:5]:
    print(f"{name[cid]:28} {n} claims {claimed:>8,.2f} approved {approved:>8,.2f}")
```

Output:

```text
Silver Birch Freight Lines   4 claims 2,381.09 approved 1,255.55
Cedar Grove Freight Lines    1 claims   988.26 approved     0.00
Birch Hollow Freight Lines   2 claims   968.12 approved   968.12
Aspen Crest Freight Lines    2 claims   782.90 approved   280.43
Stonebridge Freight Lines    1 claims   552.30 approved   552.30
```

### FULL-I09 · Comparing two keys

Compare the region of the origin pickup station with the customer's region. Per customer region: shipments, those
picked up in the same region and the share.

```python
from collections import defaultdict
from maplemain_distribution_full import CUSTOMERS, HUBS, SHIPMENT_DESTINATIONS, SHIPMENTS
hub_region = {h["hub_id"]: h["region"] for h in HUBS}
cust_region = {c["customer_id"]: c["region"] for c in CUSTOMERS}
origin = {d["shipment_id"]: d["origin_hub_id"] for d in SHIPMENT_DESTINATIONS}
n, same = defaultdict(int), defaultdict(int)
for s in SHIPMENTS:
    r = cust_region[s["customer_id"]]
    n[r] += 1
    same[r] += hub_region[origin[s["shipment_id"]]] == r
for r in sorted(n, key=lambda r: -same[r] / n[r]):
    print(f"{r:6} {n[r]:>3} shipments, same region {same[r]:>2} ({100 * same[r] / n[r]:.1f}%)")
```

Output:

```text
South   87 shipments, same region 21 (24.1%)
North   64 shipments, same region 13 (20.3%)
West    54 shipments, same region  8 (14.8%)
East    35 shipments, same region  3 (8.6%)
```

### FULL-I10 · Averages per group

Per category: rated shipments, the average rating and the 1- and 2-star ratings.

```python
from collections import defaultdict
from maplemain_distribution_full import DELIVERY_RATINGS, SHIPMENTS
CATEGORY = {"A": "Standard", "B": "Express", "C": "Freight"}
cat = {s["shipment_id"]: CATEGORY[s["shipment_category"]] for s in SHIPMENTS}
ratings = defaultdict(list)
for r in DELIVERY_RATINGS:
    ratings[cat[r["shipment_id"]]].append(r["rating"])
for c, r in sorted(ratings.items(), key=lambda kv: sum(kv[1]) / len(kv[1])):
    print(f"{c:8} {len(r):>2} ratings avg {sum(r) / len(r):.2f} low {sum(x <= 2 for x in r)}")
```

Output:

```text
Express   5 ratings avg 3.20 low 1
Freight  31 ratings avg 3.94 low 4
Standard 33 ratings avg 3.97 low 5
```

### FULL-I11 · Bucketing

Bucket the customers by number of shipments: `0`, `1`, `2-3`, `4+`, with a `bucket(n)` function. Print per bucket the
customers and their freight.

```python
from collections import Counter, defaultdict
from maplemain_distribution_full import CUSTOMERS, SHIPMENTS

def bucket(n):
    return "0" if n == 0 else "1" if n == 1 else "2-3" if n <= 3 else "4+"

n, freight = Counter(), defaultdict(float)
for s in SHIPMENTS:
    n[s["customer_id"]] += 1
    freight[s["customer_id"]] += s["freight_charge"]
customers, total = Counter(), defaultdict(float)
for c in CUSTOMERS:
    b = bucket(n[c["customer_id"]])
    customers[b] += 1
    total[b] += freight[c["customer_id"]]
for b in ("0", "1", "2-3", "4+"):
    print(f"{b:3} {customers[b]:>3} customers {total[b]:>10,.2f}")
```

Output:

```text
0    12 customers       0.00
1    21 customers   1,819.03
2-3  42 customers  10,972.86
4+   25 customers  12,425.52
```

### FULL-I12 · Set differences

Which drivers never made a delivery attempt? Use a set difference, then print how many per carrier service level and
the earliest hire date among them.

```python
from collections import Counter
from maplemain_distribution_full import CARRIERS, DELIVERY_ATTEMPTS, DRIVERS
idle = {d["driver_id"] for d in DRIVERS} - {a["driver_id"] for a in DELIVERY_ATTEMPTS}
level = {c["carrier_id"]: c["service_level"] for c in CARRIERS}
idle_drivers = [d for d in DRIVERS if d["driver_id"] in idle]
print(len(idle), "idle drivers", Counter(level[d["carrier_id"]] for d in idle_drivers))
print("earliest hire among them:", min(d["hire_date"] for d in idle_drivers))
```

Output:

```text
20 idle drivers Counter({'Freight': 12, 'Ground': 5, 'Express': 3})
earliest hire among them: 2012-01-30
```

### FULL-I13 · Most common

Count the attempts per driver with `Counter` and print the ten drivers with the most attempts (`most_common`), with
their carrier and how many of their attempts failed.

```python
from collections import Counter
from maplemain_distribution_full import CARRIERS, DELIVERY_ATTEMPTS, DRIVERS
driver = {d["driver_id"]: d for d in DRIVERS}
carrier = {c["carrier_id"]: c["carrier_name"] for c in CARRIERS}
attempts = Counter(a["driver_id"] for a in DELIVERY_ATTEMPTS)
failed = Counter(a["driver_id"] for a in DELIVERY_ATTEMPTS if a["attempt_outcome"] != "Delivered")
for did, n in sorted(attempts.items(), key=lambda kv: (-kv[1], driver[kv[0]]["first_name"], driver[kv[0]]["last_name"]))[:10]:
    d = driver[did]
    print(f"{d['first_name'] + ' ' + d['last_name']:18} {carrier[d['carrier_id']]:30} attempts {n} failed {failed[did]}")
```

Output:

```text
Emma Wilson        Aspen Crest Freight Lines      attempts 9 failed 1
Liam Robinson      Oak Harbor Parcel Services     attempts 8 failed 1
Lucas Wilson       Laurel Creek Parcel Services   attempts 8 failed 1
Noah Parker        Juniper Hill Parcel Services   attempts 8 failed 2
Scarlett Lewis     Riverbend Parcel Services      attempts 8 failed 0
Charlotte Hughes   Copper Trail Freight Lines     attempts 7 failed 0
David Nguyen       Prairie Creek Parcel Services  attempts 7 failed 0
Grace Walker       Riverbend Freight Lines        attempts 7 failed 1
Mason Turner       Harbor Point Freight Lines     attempts 7 failed 2
Alexander Ahmed    Stonebridge Parcel Services    attempts 6 failed 0
```

### FULL-I14 · Status history

Pivot SHIPMENT_STATUS_HISTORY into `{shipment_id: {status: changed_at}}` and print, for Closed shipments, the average
hours Pending → Open and Open → Closed per category.

```python
from collections import defaultdict
from datetime import datetime
from maplemain_distribution_full import SHIPMENT_STATUS_HISTORY, SHIPMENTS
CATEGORY = {"A": "Standard", "B": "Express", "C": "Freight"}
when = defaultdict(dict)
for h in SHIPMENT_STATUS_HISTORY:
    when[h["shipment_id"]][h["to_status"]] = datetime.fromisoformat(h["changed_at"])
pending, open_ = defaultdict(list), defaultdict(list)
for s in SHIPMENTS:
    w = when[s["shipment_id"]]
    if "Closed" in w:
        c = CATEGORY[s["shipment_category"]]
        pending[c].append((w["Open"] - w["Pending"]).total_seconds() / 3600)
        open_[c].append((w["Closed"] - w["Open"]).total_seconds() / 3600)
for c in sorted(pending):
    print(f"{c:8} {len(pending[c]):>3} shipments pending {sum(pending[c]) / len(pending[c]):.1f} h "
          f"open {sum(open_[c]) / len(open_[c]):.1f} h")
```

**Note:** Pending always lasts 8 hours: the first sort scan comes 8 hours after dispatch.

Output:

```text
Express   16 shipments pending 8.0 h open 16.0 h
Freight  107 shipments pending 8.0 h open 84.0 h
Standard  81 shipments pending 8.0 h open 78.2 h
```

### FULL-I15 · Joining on names

Join the InTransit scans to HUBS by name (`location_name` = `hub_name`). Per sorting hub: scans and distinct
shipments; print the five busiest and the scans that match no hub.

```python
from collections import Counter, defaultdict
from maplemain_distribution_full import HUBS, SHIPMENT_PACKAGES, TRACKING_EVENTS
hub = {h["hub_name"]: h for h in HUBS}
shipment_of = {p["package_id"]: p["shipment_id"] for p in SHIPMENT_PACKAGES}
scans, shipments = Counter(), defaultdict(set)
unmatched = Counter()
for t in TRACKING_EVENTS:
    if t["location_name"] not in hub:
        unmatched[t["location_name"]] += 1
    elif t["event_status"] == "InTransit":
        scans[t["location_name"]] += 1
        shipments[t["location_name"]].add(shipment_of[t["package_id"]])
for name, n in sorted(scans.items(), key=lambda kv: (-kv[1], kv[0]))[:5]:
    print(f"{name:24} {hub[name]['region']:6} scans {n} shipments {len(shipments[name])}")
print("no hub:", dict(unmatched))
```

Output:

```text
Seattle sorting hub      West   scans 32 shipments 18
Denver sorting hub       West   scans 25 shipments 18
Wichita sorting hub      North  scans 25 shipments 12
Austin sorting hub       South  scans 22 shipments 12
Omaha sorting hub        North  scans 22 shipments 10
no hub: {'Recipient address': 363}
```

## Advanced

### FULL-A01 · Auditing rules

Lost claims are only allowed on packages with no Delivered scan, Late claims only on packages delivered after the
promised date. Check every claim and print per type the claims, the undelivered and late packages among them and the
claims that break the rule.

```python
from collections import defaultdict
from maplemain_distribution_full import PACKAGE_CLAIMS, SHIPMENT_PACKAGES, TRACKING_EVENTS
delivered = {t["package_id"]: t["scan_time"][:10] for t in TRACKING_EVENTS if t["event_status"] == "Delivered"}
promised = {p["package_id"]: p["promised_date"] for p in SHIPMENT_PACKAGES}
acc = defaultdict(lambda: [0, 0, 0, 0])
for c in PACKAGE_CLAIMS:
    pid, a = c["package_id"], acc[c["claim_type"]]
    d = delivered.get(pid)
    late = d is not None and d > promised[pid]
    a[0] += 1
    a[1] += d is None
    a[2] += late
    a[3] += (c["claim_type"] == "Lost" and d is not None) or (c["claim_type"] == "Late" and not late)
for t, (n, undelivered, late, broken) in sorted(acc.items(), key=lambda kv: -kv[1][0]):
    print(f"{t:8} claims {n:>2} undelivered {undelivered} late {late} broken {broken}")
```

Output:

```text
Damaged  claims 21 undelivered 0 late 2 broken 0
Lost     claims  5 undelivered 5 late 0 broken 0
Late     claims  4 undelivered 0 late 4 broken 0
```

### FULL-A02 · Top N per group

Rank the carriers inside their service level by on-time share of delivered packages (ties: more packages first),
only carriers with at least 5 delivered packages, and print the top two of each level.

```python
from collections import defaultdict
from maplemain_distribution_full import CARRIERS, SHIPMENT_PACKAGES, SHIPMENTS, TRACKING_EVENTS
delivered = {t["package_id"]: t["scan_time"][:10] for t in TRACKING_EVENTS if t["event_status"] == "Delivered"}
carrier_of = {s["shipment_id"]: s["carrier_id"] for s in SHIPMENTS}
stats = defaultdict(lambda: [0, 0])
for p in SHIPMENT_PACKAGES:
    if p["package_id"] in delivered:
        s = stats[carrier_of[p["shipment_id"]]]
        s[0] += 1
        s[1] += delivered[p["package_id"]] <= p["promised_date"]
groups = defaultdict(list)
for c in CARRIERS:
    n, on_time = stats[c["carrier_id"]]
    if n >= 5:
        groups[c["service_level"]].append((-on_time / n, -n, c["carrier_name"], n))
for level in sorted(groups):
    for rank, (share, _, name, n) in enumerate(sorted(groups[level])[:2], 1):
        print(f"{level:8} {rank} {name:30} {n:>2} delivered {-100 * share:.1f}% on time")
```

Output:

```text
Express  1 Redwood Parcel Services        10 delivered 100.0% on time
Express  2 Lakeview Parcel Services        9 delivered 100.0% on time
Freight  1 Copper Trail Freight Lines     10 delivered 90.0% on time
Freight  2 Birch Hollow Freight Lines      7 delivered 85.7% on time
Ground   1 Juniper Hill Parcel Services    9 delivered 100.0% on time
Ground   2 Aspen Crest Parcel Services     6 delivered 100.0% on time
```

### FULL-A03 · Running totals

Per ship month: freight of Closed and Open shipments, the running total with `itertools.accumulate` and the change
from the previous month (None for the first).

```python
from collections import defaultdict
from itertools import accumulate
from maplemain_distribution_full import SHIPMENTS
freight = defaultdict(float)
for s in SHIPMENTS:
    if s["status"] in ("Closed", "Open"):
        freight[s["ship_date"][:7]] += s["freight_charge"]
months = sorted(freight)
prev = None
for m, run in zip(months, accumulate(freight[m] for m in months)):
    print(f"{m} {freight[m]:>8,.2f} {run:>10,.2f}", None if prev is None else f"{100 * (freight[m] - prev) / prev:+.1f}%")
    prev = freight[m]
```

Output:

```text
2024-01 2,677.66   2,677.66 None
2024-02 2,548.06   5,225.72 -4.8%
2024-03 2,584.66   7,810.38 +1.4%
2024-04 1,268.38   9,078.76 -50.9%
2024-05 2,248.07  11,326.83 +77.2%
2024-06 1,696.74  13,023.57 -24.5%
2024-07 2,600.72  15,624.29 +53.3%
2024-08 1,845.52  17,469.81 -29.0%
2024-09 2,385.38  19,855.19 +29.3%
2024-10 1,503.44  21,358.63 -37.0%
2024-11 1,806.75  23,165.38 +20.2%
2024-12   470.34  23,635.72 -74.0%
```

### FULL-A04 · Pairs in sequence

Sort each customer's shipments by date and use `itertools.pairwise` for the days between consecutive shipments. Per
region: customers with a repeat shipment, average, shortest and longest gap.

```python
from collections import defaultdict
from datetime import date
from itertools import pairwise
from maplemain_distribution_full import CUSTOMERS, SHIPMENTS
dates = defaultdict(list)
for s in SHIPMENTS:
    dates[s["customer_id"]].append((s["ship_date"], s["shipment_id"]))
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
West   customers 18 avg gap 66.5 days, 1..189
North  customers 16 avg gap 75.3 days, 3..267
South  customers 25 avg gap 84.2 days, 3..330
East   customers  8 avg gap 95.7 days, 8..198
```

### FULL-A05 · Sets for completeness

For every package build the set of its scan statuses. Per shipment status: packages and how many have each scan.
Then check the rule: Pending packages have only `{"PickedUp"}`, Open ones no Delivered scan, Closed ones all three.

```python
from collections import Counter, defaultdict
from maplemain_distribution_full import SHIPMENT_PACKAGES, SHIPMENTS, TRACKING_EVENTS
scans = defaultdict(set)
for t in TRACKING_EVENTS:
    scans[t["package_id"]].add(t["event_status"])
status = {s["shipment_id"]: s["status"] for s in SHIPMENTS}
EXPECTED = {"Pending": {"PickedUp"}, "Open": {"PickedUp", "InTransit"}, "Closed": {"PickedUp", "InTransit", "Delivered"}}
per = defaultdict(Counter)
bad = 0
for p in SHIPMENT_PACKAGES:
    st, s = status[p["shipment_id"]], scans[p["package_id"]]
    per[st]["packages"] += 1
    per[st].update(s)
    bad += s != EXPECTED[st]
for st, c in per.items():
    print(st, dict(c))
print("packages breaking the rule:", bad)
```

Output:

```text
Closed {'packages': 363, 'PickedUp': 363, 'InTransit': 363, 'Delivered': 363}
Open {'packages': 41, 'PickedUp': 41, 'InTransit': 41}
Pending {'packages': 23, 'PickedUp': 23}
packages breaking the rule: 0
```

### FULL-A06 · Bucketing with bisect

For delivered packages, count the days late (0 when on time) and bucket them with `bisect.bisect_right([1, 2, 3],
days)` into `On time`, `1 day`, `2 days`, `3+ days`, per category.

```python
from bisect import bisect_right
from collections import Counter, defaultdict
from datetime import date
from maplemain_distribution_full import SHIPMENT_PACKAGES, SHIPMENTS, TRACKING_EVENTS
CATEGORY = {"A": "Standard", "B": "Express", "C": "Freight"}
NAMES = ["On time", "1 day", "2 days", "3+ days"]
delivered = {t["package_id"]: t["scan_time"][:10] for t in TRACKING_EVENTS if t["event_status"] == "Delivered"}
cat = {s["shipment_id"]: CATEGORY[s["shipment_category"]] for s in SHIPMENTS}
buckets = defaultdict(Counter)
for p in SHIPMENT_PACKAGES:
    if p["package_id"] in delivered:
        late = max(0, (date.fromisoformat(delivered[p["package_id"]]) - date.fromisoformat(p["promised_date"])).days)
        buckets[cat[p["shipment_id"]]][NAMES[bisect_right([1, 2, 3], late)]] += 1
for c in sorted(buckets):
    print(f"{c:8}", "  ".join(f"{n}: {buckets[c][n]:>3}" for n in NAMES))
```

Output:

```text
Express  On time:  29  1 day:   0  2 days:   0  3+ days:   0
Freight  On time: 123  1 day:  59  2 days:   0  3+ days:   0
Standard On time: 111  1 day:  41  2 days:   0  3+ days:   0
```

### FULL-A07 · Comparing groups

Mark each rated shipment by whether any package had a failed attempt and whether any package was late. Per
combination: ratings and the average rating. Build the two sets of shipment ids first.

```python
from collections import defaultdict
from maplemain_distribution_full import (DELIVERY_ATTEMPTS, DELIVERY_RATINGS, SHIPMENT_PACKAGES, TRACKING_EVENTS)
shipment_of = {p["package_id"]: p["shipment_id"] for p in SHIPMENT_PACKAGES}
promised = {p["package_id"]: p["promised_date"] for p in SHIPMENT_PACKAGES}
failed = {shipment_of[a["package_id"]] for a in DELIVERY_ATTEMPTS if a["attempt_outcome"] != "Delivered"}
late = {shipment_of[t["package_id"]] for t in TRACKING_EVENTS
        if t["event_status"] == "Delivered" and t["scan_time"][:10] > promised[t["package_id"]]}
groups = defaultdict(list)
for r in DELIVERY_RATINGS:
    groups[(r["shipment_id"] in failed, r["shipment_id"] in late)].append(r["rating"])
for (f, l), r in sorted(groups.items()):
    print(f"failed attempt {'yes' if f else 'no ':3}  late {'yes' if l else 'no ':3}  {len(r):>2} ratings avg {sum(r) / len(r):.2f}")
```

**Note:** The ratings hardly move with lateness or failed attempts: customers rate something else, or the sample is too small to tell.

Output:

```text
failed attempt no   late no   34 ratings avg 3.65
failed attempt no   late yes  23 ratings avg 4.09
failed attempt yes  late no    6 ratings avg 4.17
failed attempt yes  late yes   6 ratings avg 4.33
```

### FULL-A08 · Pivot by month

Pivot the late share of delivered packages by month of the Delivered scan (rows) and category (columns). Print `-`
where a category had no delivery that month.

```python
from collections import defaultdict
from maplemain_distribution_full import SHIPMENT_PACKAGES, SHIPMENTS, TRACKING_EVENTS
CATEGORY = {"A": "Standard", "B": "Express", "C": "Freight"}
delivered = {t["package_id"]: t["scan_time"][:10] for t in TRACKING_EVENTS if t["event_status"] == "Delivered"}
cat = {s["shipment_id"]: CATEGORY[s["shipment_category"]] for s in SHIPMENTS}
cells = defaultdict(list)
for p in SHIPMENT_PACKAGES:
    d = delivered.get(p["package_id"])
    if d:
        cells[(d[:7], cat[p["shipment_id"]])].append(d > p["promised_date"])
print("month    " + "".join(f"{c:>10}" for c in CATEGORY.values()))
for m in sorted({m for m, _ in cells}):
    row = [cells.get((m, c)) for c in CATEGORY.values()]
    print(m, "  " + "".join(f"{100 * sum(x) / len(x):>9.1f}%" if x else f"{'-':>10}" for x in row))
```

Output:

```text
month      Standard   Express   Freight
2024-01         0.0%      0.0%     37.5%
2024-02        50.0%         -     20.8%
2024-03        30.0%      0.0%     12.5%
2024-04        17.6%      0.0%     36.4%
2024-05        25.0%         -     44.4%
2024-06        40.0%      0.0%     36.4%
2024-07        13.3%      0.0%     36.4%
2024-08        25.0%      0.0%     27.8%
2024-09         9.1%      0.0%     40.9%
2024-10        41.2%      0.0%     36.4%
2024-11        50.0%      0.0%     20.0%
```

### FULL-A09 · Statistics

Rate every shipment (sum of its packages' rated cost) and compute its markup (freight / rated cost). With
`statistics.mean` and `statistics.stdev` per category, list the Standard and Express shipments more than two
standard deviations above their category mean.

```python
import statistics
from collections import defaultdict
from maplemain_distribution_full import CARRIER_RATES, SHIPMENT_PACKAGES, SHIPMENTS
bands = defaultdict(list)
for r in CARRIER_RATES:
    bands[r["carrier_id"]].append(r)
ship = {s["shipment_id"]: s for s in SHIPMENTS}
rated = defaultdict(float)
for p in SHIPMENT_PACKAGES:
    r = next(r for r in bands[ship[p["shipment_id"]]["carrier_id"]] if r["weight_from_kg"] <= p["weight_kg"] < r["weight_to_kg"])
    rated[p["shipment_id"]] += r["base_charge"] + r["per_kg_charge"] * p["weight_kg"]
markup = defaultdict(dict)
for sid, rc in rated.items():
    markup[ship[sid]["shipment_category"]][sid] = ship[sid]["freight_charge"] / rc
for cat in ("A", "B"):
    m = markup[cat]
    mean, sd = statistics.mean(m.values()), statistics.stdev(m.values())
    out = sorted((sid for sid, x in m.items() if x > mean + 2 * sd), key=lambda s: -m[s])
    print(f"{cat}: mean {mean:.3f} sd {sd:.3f} outliers:",
          [(ship[s]["shipment_reference"], round(m[s], 2)) for s in out])
```

Output:

```text
A: mean 1.243 sd 0.016 outliers: []
B: mean 1.309 sd 0.094 outliers: [('RET-20241130-00220', 1.51)]
```

### FULL-A10 · Comparing amounts

Compare every claim with the `freight_charge` of its shipment. Per claim type: claims, amount claimed, claims larger
than the freight, and the largest claim-to-freight ratio.

```python
from collections import defaultdict
from maplemain_distribution_full import PACKAGE_CLAIMS, SHIPMENT_PACKAGES, SHIPMENTS
shipment_of = {p["package_id"]: p["shipment_id"] for p in SHIPMENT_PACKAGES}
freight = {s["shipment_id"]: s["freight_charge"] for s in SHIPMENTS}
acc = defaultdict(list)
for c in PACKAGE_CLAIMS:
    acc[c["claim_type"]].append((c["claim_amount"], freight[shipment_of[c["package_id"]]]))
for t, xs in sorted(acc.items(), key=lambda kv: -sum(a for a, _ in kv[1])):
    print(f"{t:8} {len(xs):>2} claims {sum(a for a, _ in xs):>8,.2f} above freight {sum(a > f for a, f in xs):>2} "
          f"max ratio {max(a / f for a, f in xs):.2f}")
```

Output:

```text
Damaged  21 claims 6,338.85 above freight 17 max ratio 6.51
Lost      5 claims 1,492.09 above freight  2 max ratio 6.59
Late      4 claims   103.85 above freight  1 max ratio 1.07
```

### FULL-A11 · Splitting into quartiles

Rank the customers with shipments by freight and split them into four groups like SQL's `NTILE(4)`. Per quartile:
customers, freight, share of all freight and average shipments.

```python
from collections import Counter, defaultdict
from maplemain_distribution_full import SHIPMENTS
freight, n = defaultdict(float), Counter()
for s in SHIPMENTS:
    freight[s["customer_id"]] += s["freight_charge"]
    n[s["customer_id"]] += 1
ranked = sorted(freight, key=lambda k: (-freight[k], k))
size, extra = divmod(len(ranked), 4)
total, start = sum(freight.values()), 0
for q in range(1, 5):
    group = ranked[start:start + size + (q <= extra)]
    start += len(group)
    f = sum(freight[c] for c in group)
    print(f"Q{q} {len(group)} customers {f:>9,.2f} ({100 * f / total:.1f}%) avg shipments {sum(n[c] for c in group) / len(group):.2f}")
```

Output:

```text
Q1 22 customers 13,635.73 (54.1%) avg shipments 4.05
Q2 22 customers  7,103.54 (28.2%) avg shipments 3.18
Q3 22 customers  3,168.68 (12.6%) avg shipments 2.14
Q4 22 customers  1,309.46 (5.2%) avg shipments 1.55
```

### FULL-A12 · Recursion

Write a recursive `calendar(start, end)` that returns the list of days from `start` to `end` (one day, then the rest).
Use it for 2024 (raise the recursion limit with `sys.setrecursionlimit`) and print per month the days without a
Delivered scan and the busiest day.

```python
import sys
from collections import Counter
from datetime import date, timedelta
from maplemain_distribution_full import TRACKING_EVENTS
sys.setrecursionlimit(2000)

def calendar(start, end):
    return [] if start > end else [start] + calendar(start + timedelta(days=1), end)

deliveries = Counter(date.fromisoformat(t["scan_time"][:10]) for t in TRACKING_EVENTS if t["event_status"] == "Delivered")
days = calendar(date(2024, 1, 1), date(2024, 12, 31))
print(len(days), "days")
for m in range(1, 13):
    month = [d for d in days if d.month == m]
    print(f"{date(2024, m, 1):%b}: {sum(deliveries[d] == 0 for d in month):>2} days without deliveries, "
          f"busiest {max(deliveries[d] for d in month)}")
```

**Note:** A loop is the better tool here; the point is to see what a recursive CTE does, one row at a time.

Output:

```text
366 days
Jan: 11 days without deliveries, busiest 5
Feb:  8 days without deliveries, busiest 4
Mar:  7 days without deliveries, busiest 5
Apr: 13 days without deliveries, busiest 5
May:  7 days without deliveries, busiest 3
Jun: 13 days without deliveries, busiest 4
Jul: 12 days without deliveries, busiest 6
Aug:  9 days without deliveries, busiest 5
Sep: 10 days without deliveries, busiest 4
Oct: 11 days without deliveries, busiest 5
Nov: 25 days without deliveries, busiest 2
Dec: 31 days without deliveries, busiest 0
```

### FULL-A13 · Weekdays

For delivered packages, find whether `promised_date` falls on a weekend (`date.weekday() >= 5`). Per category and
weekend/weekday promise: packages and the late share.

```python
from collections import defaultdict
from datetime import date
from maplemain_distribution_full import SHIPMENT_PACKAGES, SHIPMENTS, TRACKING_EVENTS
CATEGORY = {"A": "Standard", "B": "Express", "C": "Freight"}
delivered = {t["package_id"]: t["scan_time"][:10] for t in TRACKING_EVENTS if t["event_status"] == "Delivered"}
cat = {s["shipment_id"]: CATEGORY[s["shipment_category"]] for s in SHIPMENTS}
groups = defaultdict(list)
for p in SHIPMENT_PACKAGES:
    if p["package_id"] in delivered:
        weekend = date.fromisoformat(p["promised_date"]).weekday() >= 5
        groups[(cat[p["shipment_id"]], "Weekend" if weekend else "Weekday")].append(delivered[p["package_id"]] > p["promised_date"])
for (c, w), late in sorted(groups.items()):
    print(f"{c:8} {w:7} {len(late):>3} packages late {100 * sum(late) / len(late):.1f}%")
```

Output:

```text
Express  Weekday  21 packages late 0.0%
Express  Weekend   8 packages late 0.0%
Freight  Weekday 124 packages late 33.9%
Freight  Weekend  58 packages late 29.3%
Standard Weekday  99 packages late 32.3%
Standard Weekend  53 packages late 17.0%
```

### FULL-A14 · Dataclasses

Define a `@dataclass Package` with `tracking`, `category`, `weight`, `promised` (date), `delivered` (date or None)
and `claims` (list), and the properties `late` and `days_late`. Build one per package and print the late packages that
also have a claim, and the share of late packages with a claim against on-time ones.

```python
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import date
from maplemain_distribution_full import PACKAGE_CLAIMS, SHIPMENT_PACKAGES, SHIPMENTS, TRACKING_EVENTS

@dataclass
class Package:
    tracking: str
    category: str
    weight: float
    promised: date
    delivered: date | None
    claims: list = field(default_factory=list)

    @property
    def late(self):
        return self.delivered is not None and self.delivered > self.promised

    @property
    def days_late(self):
        return (self.delivered - self.promised).days if self.late else 0

delivered = {t["package_id"]: date.fromisoformat(t["scan_time"][:10]) for t in TRACKING_EVENTS if t["event_status"] == "Delivered"}
claims = defaultdict(list)
for c in PACKAGE_CLAIMS:
    claims[c["package_id"]].append(c["claim_type"])
cat = {s["shipment_id"]: s["shipment_category"] for s in SHIPMENTS}
packages = [Package(p["tracking_number"], cat[p["shipment_id"]], p["weight_kg"], date.fromisoformat(p["promised_date"]),
                    delivered.get(p["package_id"]), claims[p["package_id"]]) for p in SHIPMENT_PACKAGES]
for p in (p for p in packages if p.late and p.claims):
    print(p.tracking, p.category, p.days_late, "day(s) late", p.claims)
late = [p for p in packages if p.late]
on_time = [p for p in packages if p.delivered and not p.late]
print(f"claims on late packages {100 * sum(bool(p.claims) for p in late) / len(late):.1f}%, "
      f"on-time {100 * sum(bool(p.claims) for p in on_time) / len(on_time):.1f}%")
```

Output:

```text
TRK24000000000009 C 1 day(s) late ['Damaged']
TRK24000000000112 C 1 day(s) late ['Late']
TRK24000000000153 C 1 day(s) late ['Late']
TRK24000000000228 C 1 day(s) late ['Damaged']
TRK24000000000316 C 1 day(s) late ['Late']
TRK24000000000343 A 1 day(s) late ['Late']
claims on late packages 6.0%, on-time 7.2%
```

### FULL-A15 · Nested JSON

Write `shipment_document(shipment_id)` returning one shipment as a nested dict: reference, category, status, customer,
carrier, `route` (origin hub, delivery city and state), and `packages` with their `scans` (status, time, location),
`attempts` and `claims`, plus the `rating`. Dump the shipment with the most scans (ties: lowest id) to
`shipment.json`, load it back and check that every package has a PickedUp scan.

```python
import json
from collections import defaultdict
from maplemain_distribution_full import (CARRIERS, CUSTOMER_ADDRESSES, CUSTOMERS, DELIVERY_ATTEMPTS, DELIVERY_RATINGS,
                                         HUBS, PACKAGE_CLAIMS, SHIPMENT_DESTINATIONS, SHIPMENT_PACKAGES, SHIPMENTS,
                                         TRACKING_EVENTS)
ship = {s["shipment_id"]: s for s in SHIPMENTS}
customer = {c["customer_id"]: c["customer_name"] for c in CUSTOMERS}
carrier = {c["carrier_id"]: c["carrier_name"] for c in CARRIERS}
route = {d["shipment_id"]: d for d in SHIPMENT_DESTINATIONS}
hub = {h["hub_id"]: h["hub_name"] for h in HUBS}
address = {a["address_id"]: a for a in CUSTOMER_ADDRESSES}
packages, scans, attempts, claims = defaultdict(list), defaultdict(list), defaultdict(list), defaultdict(list)
for p in SHIPMENT_PACKAGES:
    packages[p["shipment_id"]].append(p)
for t in sorted(TRACKING_EVENTS, key=lambda t: t["scan_time"]):
    scans[t["package_id"]].append({"status": t["event_status"], "time": t["scan_time"], "location": t["location_name"]})
for a in DELIVERY_ATTEMPTS:
    attempts[a["package_id"]].append({"at": a["attempt_at"], "outcome": a["attempt_outcome"]})
for c in PACKAGE_CLAIMS:
    claims[c["package_id"]].append({"type": c["claim_type"], "amount": c["claim_amount"], "status": c["claim_status"]})
rating = {r["shipment_id"]: r["rating"] for r in DELIVERY_RATINGS}

def shipment_document(sid):
    s, d = ship[sid], route[sid]
    a = address[d["delivery_address_id"]]
    return {"reference": s["shipment_reference"], "category": s["shipment_category"], "status": s["status"],
            "customer": customer[s["customer_id"]], "carrier": carrier[s["carrier_id"]],
            "route": {"origin": hub[d["origin_hub_id"]], "city": a["city"], "state": a["state"]},
            "packages": [{"tracking": p["tracking_number"], "kg": p["weight_kg"], "promised": p["promised_date"],
                          "scans": scans[p["package_id"]], "attempts": attempts[p["package_id"]],
                          "claims": claims[p["package_id"]]} for p in packages[sid]],
            "rating": rating.get(sid)}

busiest = max(packages, key=lambda sid: (sum(len(scans[p["package_id"]]) for p in packages[sid]), -sid))
with open("shipment.json", "w", encoding="utf-8") as fh:
    json.dump(shipment_document(busiest), fh, indent=2)
with open("shipment.json", encoding="utf-8") as fh:
    doc = json.load(fh)
print(doc["reference"], doc["status"], doc["carrier"], doc["route"], len(doc["packages"]), "packages")
assert all(any(s["status"] == "PickedUp" for s in p["scans"]) for p in doc["packages"])
print(json.dumps(doc["packages"][0]["scans"][-1]))
```

Output:

```text
RET-20240102-00002 Closed Juniper Hill Parcel Services {'origin': 'Boise pickup station', 'city': 'Tampa', 'state': 'FL'} 3 packages
{"status": "Delivered", "time": "2024-01-05T15:56:38", "location": "Recipient address"}
```

## Expert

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

```python
import csv
from collections import Counter, defaultdict
from datetime import datetime
from maplemain_distribution_full import (CARRIER_RATES, CARRIERS, CUSTOMER_ADDRESSES, CUSTOMERS, DELIVERY_ATTEMPTS,
                                         DELIVERY_RATINGS, HUBS, PACKAGE_CLAIMS, SHIPMENT_DESTINATIONS,
                                         SHIPMENT_PACKAGES, SHIPMENTS, TRACKING_EVENTS)
CATEGORY = {"A": "Standard", "B": "Express", "C": "Freight"}

def shipment_facts():
    customer = {c["customer_id"]: c for c in CUSTOMERS}
    carrier = {c["carrier_id"]: c for c in CARRIERS}
    route = {d["shipment_id"]: d for d in SHIPMENT_DESTINATIONS}
    hub = {h["hub_id"]: h["hub_name"] for h in HUBS}
    state = {a["address_id"]: a["state"] for a in CUSTOMER_ADDRESSES}
    bands = defaultdict(list)
    for r in CARRIER_RATES:
        bands[r["carrier_id"]].append(r)
    scans = defaultdict(dict)
    for t in TRACKING_EVENTS:
        scans[t["package_id"]][t["event_status"]] = datetime.fromisoformat(t["scan_time"])
    ship = {s["shipment_id"]: s for s in SHIPMENTS}
    shipment_of = {p["package_id"]: p["shipment_id"] for p in SHIPMENT_PACKAGES}
    pk = defaultdict(lambda: {"n": 0, "kg": 0.0, "rated": 0.0, "late": 0, "pickups": [], "deliveries": []})
    for p in SHIPMENT_PACKAGES:
        sid, s = p["shipment_id"], scans[p["package_id"]]
        a = pk[sid]
        r = next(r for r in bands[ship[sid]["carrier_id"]] if r["weight_from_kg"] <= p["weight_kg"] < r["weight_to_kg"])
        a["n"] += 1
        a["kg"] += p["weight_kg"]
        a["rated"] += r["base_charge"] + r["per_kg_charge"] * p["weight_kg"]
        a["pickups"].append(s["PickedUp"])
        if "Delivered" in s:
            a["deliveries"].append(s["Delivered"])
            a["late"] += s["Delivered"].date().isoformat() > p["promised_date"]
    failed = Counter(shipment_of[a["package_id"]] for a in DELIVERY_ATTEMPTS if a["attempt_outcome"] != "Delivered")
    claims, approved = Counter(), defaultdict(float)
    for c in PACKAGE_CLAIMS:
        sid = shipment_of[c["package_id"]]
        claims[sid] += 1
        approved[sid] += c["claim_amount"] if c["claim_status"] == "Approved" else 0
    rating = {r["shipment_id"]: r["rating"] for r in DELIVERY_RATINGS}
    rows = []
    for s in SHIPMENTS:
        sid, a, cr = s["shipment_id"], pk[s["shipment_id"]], carrier[s["carrier_id"]]
        done = len(a["deliveries"]) == a["n"]
        rows.append({"shipment_id": sid, "reference": s["shipment_reference"], "ship_date": s["ship_date"],
                     "category": CATEGORY[s["shipment_category"]], "status": s["status"],
                     "customer": customer[s["customer_id"]]["customer_name"],
                     "customer_region": customer[s["customer_id"]]["region"], "carrier": cr["carrier_name"],
                     "service_level": cr["service_level"], "origin_hub": hub[route[sid]["origin_hub_id"]],
                     "delivery_state": state[route[sid]["delivery_address_id"]], "packages": a["n"],
                     "weight_kg": round(a["kg"], 2), "freight": s["freight_charge"], "rated_cost": round(a["rated"], 2),
                     "late_packages": a["late"], "failed_attempts": failed[sid], "claims": claims[sid],
                     "approved_claims": round(approved[sid], 2), "rating": rating.get(sid),
                     "transit_hours": round((max(a["deliveries"]) - min(a["pickups"])).total_seconds() / 3600, 1)
                     if done else None})
    return rows

rows = shipment_facts()
with open("shipment_facts.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
per = defaultdict(lambda: {"n": 0, "freight": 0.0, "rated": 0.0, "claims": 0.0, "late": 0, "ratings": []})
for r in rows:
    p = per[r["category"]]
    p["n"] += 1
    p["freight"] += r["freight"]
    p["rated"] += r["rated_cost"]
    p["claims"] += r["approved_claims"]
    p["late"] += r["late_packages"]
    if r["rating"]:
        p["ratings"].append(r["rating"])
for c, p in sorted(per.items(), key=lambda kv: -kv[1]["freight"]):
    print(f"{c:8} {p['n']:>3} shipments freight {p['freight']:>9,.2f} rated {p['rated']:>8,.2f} "
          f"margin {p['freight'] - p['rated'] - p['claims']:>9,.2f} late {p['late']:>2} "
          f"rating {sum(p['ratings']) / len(p['ratings']):.2f}")

assert len(rows) == 240
assert round(sum(r["freight"] for r in rows), 2) == 25217.41
assert sum(r["late_packages"] for r in rows) == 100 and sum(r["failed_attempts"] for r in rows) == 40
assert round(sum(r["approved_claims"] for r in rows), 2) == 4452.96
assert sum(r["transit_hours"] is not None for r in rows) == 204
print("all checks passed")
```

Output:

```text
Freight  122 shipments freight 21,568.13 rated 7,358.82 margin  9,979.44 late 59 rating 3.94
Standard  96 shipments freight  2,597.22 rated 2,092.20 margin    318.57 late 41 rating 3.97
Express   22 shipments freight  1,052.06 rated   815.68 margin    199.74 late  0 rating 3.20
all checks passed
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

```python
from collections import Counter, defaultdict
from maplemain_distribution_full import (CARRIERS, DELIVERY_ATTEMPTS, DELIVERY_RATINGS, DRIVERS, PACKAGE_CLAIMS,
                                         SHIPMENT_PACKAGES, SHIPMENTS, TRACKING_EVENTS)

def carrier_scorecard():
    carrier_of = {s["shipment_id"]: s["carrier_id"] for s in SHIPMENTS}
    shipments, freight = Counter(), defaultdict(float)
    for s in SHIPMENTS:
        shipments[s["carrier_id"]] += 1
        freight[s["carrier_id"]] += s["freight_charge"]
    delivered = {t["package_id"]: t["scan_time"][:10] for t in TRACKING_EVENTS if t["event_status"] == "Delivered"}
    n, on_time = Counter(), Counter()
    pkg_carrier = {}
    for p in SHIPMENT_PACKAGES:
        cid = carrier_of[p["shipment_id"]]
        pkg_carrier[p["package_id"]] = cid
        if p["package_id"] in delivered:
            n[cid] += 1
            on_time[cid] += delivered[p["package_id"]] <= p["promised_date"]
    driver_carrier = {d["driver_id"]: d["carrier_id"] for d in DRIVERS}
    attempts, failed, active = Counter(), Counter(), defaultdict(set)
    for a in DELIVERY_ATTEMPTS:
        cid = driver_carrier[a["driver_id"]]
        attempts[cid] += 1
        failed[cid] += a["attempt_outcome"] != "Delivered"
        active[cid].add(a["driver_id"])
    approved = defaultdict(float)
    for c in PACKAGE_CLAIMS:
        if c["claim_status"] == "Approved":
            approved[pkg_carrier[c["package_id"]]] += c["claim_amount"]
    ratings = defaultdict(list)
    for r in DELIVERY_RATINGS:
        ratings[carrier_of[r["shipment_id"]]].append(r["rating"])
    drivers = Counter(d["carrier_id"] for d in DRIVERS)
    cards = []
    for c in CARRIERS:
        cid = c["carrier_id"]
        if n[cid] < 5:
            continue
        otp = 100 * on_time[cid] / n[cid]
        fap = 100 * failed[cid] / attempts[cid] if attempts[cid] else 0.0
        cards.append({"carrier": c["carrier_name"], "level": c["service_level"], "shipments": shipments[cid],
                      "freight": round(freight[cid], 2), "delivered": n[cid], "on_time_pct": otp,
                      "failed_attempt_pct": fap, "claims_approved": round(approved[cid], 2),
                      "avg_rating": sum(ratings[cid]) / len(ratings[cid]) if ratings[cid] else None,
                      "active_drivers": len(active[cid]), "drivers": drivers[cid],
                      "score": otp - 2 * fap - approved[cid] / 50})
    return cards

cards = carrier_scorecard()
worst = sorted(cards, key=lambda c: (c["score"], c["carrier"]))
for c in worst[:10]:
    print(f"{c['carrier']:30} {c['level']:8} delivered {c['delivered']:>2} on time {c['on_time_pct']:5.1f}% "
          f"failed {c['failed_attempt_pct']:4.1f}% claims {c['claims_approved']:>7,.2f} score {c['score']:7.2f}")

assert worst[0]["carrier"] == "Juniper Hill Freight Lines" and round(worst[0]["score"], 2) == -24.45
assert all(c["delivered"] >= 5 for c in cards)
assert sum(c["drivers"] for c in cards) <= len(DRIVERS)
print("all checks passed")
```

Output:

```text
Juniper Hill Freight Lines     Freight  delivered  5 on time  40.0% failed 28.6% claims  365.43 score  -24.45
Blue Heron Freight Lines       Freight  delivered  5 on time  60.0% failed 28.6% claims    0.00 score    2.86
Granite Peak Freight Lines     Freight  delivered 10 on time  60.0% failed 23.1% claims  114.14 score   11.56
Stonebridge Freight Lines      Freight  delivered  5 on time  60.0% failed 16.7% claims  552.30 score   15.62
Clearwater Freight Lines       Freight  delivered  7 on time  42.9% failed 12.5% claims    0.00 score   17.86
Summit Ridge Parcel Services   Ground   delivered  9 on time  55.6% failed 18.2% claims    0.00 score   19.19
Harbor Point Freight Lines     Freight  delivered 11 on time  63.6% failed 21.4% claims    0.00 score   20.78
Birch Hollow Freight Lines     Freight  delivered  7 on time  85.7% failed 22.2% claims  968.12 score   21.91
Meadow Glen Parcel Services    Ground   delivered  8 on time  62.5% failed 20.0% claims    0.00 score   22.50
Silver Birch Freight Lines     Freight  delivered 13 on time  69.2% failed  7.1% claims 1,255.55 score   29.83
all checks passed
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

```python
import csv
from collections import Counter, defaultdict
from maplemain_distribution_full import (CUSTOMER_ADDRESSES, CUSTOMERS, DELIVERY_RATINGS, PACKAGE_CLAIMS,
                                         SHIPMENT_PACKAGES, SHIPMENTS, TRACKING_EVENTS)

def customer_360():
    state = {a["customer_id"]: a["state"] for a in CUSTOMER_ADDRESSES if a["is_primary"]}
    billing = {a["customer_id"] for a in CUSTOMER_ADDRESSES if a["address_type"] == "Billing"}
    cust_of = {s["shipment_id"]: s["customer_id"] for s in SHIPMENTS}
    shipments, packages, open_, freight, dates = Counter(), Counter(), Counter(), defaultdict(float), defaultdict(list)
    for s in SHIPMENTS:
        cid = s["customer_id"]
        shipments[cid] += 1
        packages[cid] += s["declared_packages"]
        open_[cid] += s["status"] in ("Open", "Pending")
        freight[cid] += s["freight_charge"]
        dates[cid].append(s["ship_date"])
    delivered = {t["package_id"]: t["scan_time"][:10] for t in TRACKING_EVENTS if t["event_status"] == "Delivered"}
    pkg_cust = {}
    done, late = Counter(), Counter()
    for p in SHIPMENT_PACKAGES:
        cid = pkg_cust[p["package_id"]] = cust_of[p["shipment_id"]]
        if p["package_id"] in delivered:
            done[cid] += 1
            late[cid] += delivered[p["package_id"]] > p["promised_date"]
    claims, claimed = Counter(), defaultdict(float)
    for c in PACKAGE_CLAIMS:
        claims[pkg_cust[c["package_id"]]] += 1
        claimed[pkg_cust[c["package_id"]]] += c["claim_amount"]
    ratings = defaultdict(list)
    for r in DELIVERY_RATINGS:
        ratings[cust_of[r["shipment_id"]]].append(r["rating"])
    return [{"code": c["customer_code"], "name": c["customer_name"], "region": c["region"],
             "delivery_state": state[c["customer_id"]], "has_billing": c["customer_id"] in billing,
             "shipments": shipments[c["customer_id"]], "packages": packages[c["customer_id"]],
             "freight": round(freight[c["customer_id"]], 2), "open_shipments": open_[c["customer_id"]],
             "delivered_packages": done[c["customer_id"]], "late_packages": late[c["customer_id"]],
             "claims": claims[c["customer_id"]], "claimed": round(claimed[c["customer_id"]], 2),
             "ratings": len(ratings[c["customer_id"]]),
             "avg_rating": round(sum(ratings[c["customer_id"]]) / len(ratings[c["customer_id"]]), 2)
             if ratings[c["customer_id"]] else None,
             "first_shipment": min(dates[c["customer_id"]], default=None),
             "last_shipment": max(dates[c["customer_id"]], default=None)} for c in CUSTOMERS]

rows = customer_360()
with open("customer_360.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
per = defaultdict(lambda: [0, 0, 0.0, 0, 0])
with open("customer_360.csv", newline="", encoding="utf-8") as fh:
    for r in csv.DictReader(fh):
        p = per[r["region"]]
        p[0] += 1
        p[1] += r["shipments"] == "0"
        p[2] += float(r["freight"])
        p[3] += int(r["late_packages"])
        p[4] += int(r["delivered_packages"])
for reg, (n, none, f, late, done) in sorted(per.items(), key=lambda kv: -kv[1][2]):
    print(f"{reg:6} {n} customers, {none} without shipments, freight {f:>9,.2f}, late {100 * late / done:.1f}%")

assert len(rows) == 100 and sum(r["shipments"] == 0 for r in rows) == 12
assert sum(r["packages"] for r in rows) == len(SHIPMENT_PACKAGES)
assert sum(r["late_packages"] for r in rows) == 100 and sum(r["claims"] for r in rows) == 30
print("all checks passed")
```

Output:

```text
South  36 customers, 5 without shipments, freight  8,968.77, late 23.1%
West   24 customers, 2 without shipments, freight  6,086.82, late 29.1%
North  24 customers, 2 without shipments, freight  6,081.87, late 34.8%
East   16 customers, 3 without shipments, freight  4,079.95, late 23.8%
all checks passed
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

```python
from collections import Counter, defaultdict
from maplemain_distribution_full import HUBS, PACKAGE_CLAIMS, SHIPMENT_PACKAGES, TRACKING_EVENTS

def flag(h):
    return "Review" if h["delivered_through"] >= 10 and h["late_pct"] >= 35 else "OK"

def hub_scorecard():
    hub = {h["hub_name"]: h for h in HUBS}
    promised = {p["package_id"]: p["promised_date"] for p in SHIPMENT_PACKAGES}
    delivered = {t["package_id"]: t["scan_time"][:10] for t in TRACKING_EVENTS if t["event_status"] == "Delivered"}
    claims = Counter(c["package_id"] for c in PACKAGE_CLAIMS)
    pickups, sorts, through = Counter(), Counter(), defaultdict(set)
    for t in TRACKING_EVENTS:
        name = t["location_name"]
        if name in hub:
            through[name].add(t["package_id"])
            pickups[name] += t["event_status"] == "PickedUp"
            sorts[name] += t["event_status"] == "InTransit"
    cards = []
    for h in HUBS:
        pk = through[h["hub_name"]]
        done = [p for p in pk if p in delivered]
        late = sum(delivered[p] > promised[p] for p in done)
        c = {"hub": h["hub_name"], "type": h["hub_type"], "region": h["region"], "pickups": pickups[h["hub_name"]],
             "sort_scans": sorts[h["hub_name"]], "packages_through": len(pk), "delivered_through": len(done),
             "late_through": late, "late_pct": 100 * late / len(done) if done else None,
             "claims": sum(claims[p] for p in pk)}
        c["flag"] = flag(c)
        cards.append(c)
    return cards

cards = hub_scorecard()
print(Counter(h["flag"] for h in cards))
flagged = sorted((h for h in cards if h["flag"] == "Review"), key=lambda h: (-h["late_pct"], h["hub"]))
for h in flagged:
    print(f"{h['hub']:26} {h['type']:6} through {h['packages_through']:>2} late {h['late_through']:>2} "
          f"({h['late_pct']:.1f}%) claims {h['claims']}")

assert len(cards) == 50 and len(flagged) == 14
assert flagged[0]["hub"] == "Chicago pickup station" and round(flagged[0]["late_pct"], 1) == 46.7
assert sum(h["pickups"] for h in cards) == len(SHIPMENT_PACKAGES)
print("all checks passed")
```

Output:

```text
Counter({'OK': 36, 'Review': 14})
Chicago pickup station     Pickup through 17 late  7 (46.7%) claims 1
Chicago sorting hub        Sort   through 16 late  7 (46.7%) claims 1
Miami pickup station       Pickup through 18 late  7 (41.2%) claims 1
Miami sorting hub          Sort   through 17 late  7 (41.2%) claims 1
Tampa pickup station       Pickup through 18 late  7 (41.2%) claims 2
Tampa sorting hub          Sort   through 18 late  7 (41.2%) claims 2
Boston pickup station      Pickup through 14 late  4 (40.0%) claims 1
Boston sorting hub         Sort   through 11 late  4 (40.0%) claims 0
Seattle pickup station     Pickup through 32 late 12 (40.0%) claims 2
Seattle sorting hub        Sort   through 32 late 12 (40.0%) claims 2
Nashville pickup station   Pickup through 21 late  8 (38.1%) claims 0
Nashville sorting hub      Sort   through 21 late  8 (38.1%) claims 0
Phoenix pickup station     Pickup through 11 late  4 (36.4%) claims 0
Phoenix sorting hub        Sort   through 11 late  4 (36.4%) claims 0
all checks passed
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

```python
from collections import defaultdict
from decimal import Decimal
from maplemain_distribution_full import CARRIER_INVOICES, CARRIER_RATES, PACKAGE_CLAIMS, SHIPMENT_PACKAGES, SHIPMENTS

def billing_gap():
    D = lambda x: Decimal(str(x))  # noqa: E731
    bands = defaultdict(list)
    for r in CARRIER_RATES:
        bands[r["carrier_id"]].append(r)
    ship = {s["shipment_id"]: s for s in SHIPMENTS}
    billed, rated, claims = defaultdict(Decimal), defaultdict(Decimal), defaultdict(Decimal)
    for i in CARRIER_INVOICES:
        billed[i["invoice_month"][:7]] += D(i["invoice_amount"])
    for p in SHIPMENT_PACKAGES:
        s = ship[p["shipment_id"]]
        if s["status"] == "Closed":
            r = next(r for r in bands[s["carrier_id"]] if r["weight_from_kg"] <= p["weight_kg"] < r["weight_to_kg"])
            rated[s["ship_date"][:7]] += D(r["base_charge"]) + D(r["per_kg_charge"]) * D(p["weight_kg"])
    for c in PACKAGE_CLAIMS:
        if c["claim_status"] == "Approved":
            claims[c["claim_date"][:7]] += D(c["claim_amount"])
    rows, running = [], Decimal(0)
    for m in sorted(set(billed) | set(rated) | set(claims)):
        gap = billed[m] - rated[m] - claims[m]
        running += gap
        rows.append({"month": m, "billed": billed[m], "rated_cost": rated[m], "claims_paid": claims[m],
                     "gap": gap, "running_gap": running})
    return rows

rows = billing_gap()
print(f"{'month':8} {'billed':>9} {'rated':>9} {'claims':>8} {'gap':>9} {'running':>9}")
for r in rows:
    print(f"{r['month']:8} {r['billed']:>9.2f} {r['rated_cost']:>9.2f} {r['claims_paid']:>8.2f} {r['gap']:>9.2f} {r['running_gap']:>9.2f}")

assert len(rows) == 13 and rows[0]["month"] == "2024-01"
assert sum(r["billed"] for r in rows) == Decimal("21851.16")
assert round(rows[-1]["running_gap"], 2) == Decimal("8581.50")
print("all checks passed")
```

Output:

```text
month       billed     rated   claims       gap   running
2024-01    2677.66   1012.09  1222.06    443.51    443.51
2024-02    2548.06    960.19   298.63   1289.24   1732.74
2024-03    2584.66   1038.52    80.65   1465.49   3198.24
2024-04    1268.38    627.39   696.86    -55.87   3142.37
2024-05    2248.07    843.98   443.43    960.66   4103.03
2024-06    1696.74    747.19     0.00    949.55   5052.58
2024-07    2600.72   1053.31   365.43   1181.98   6234.56
2024-08    1845.52    741.20    87.81   1016.51   7251.07
2024-09    2385.38    919.47     7.35   1458.56   8709.63
2024-10    1503.44    677.47    17.99    807.98   9517.61
2024-11     492.53    195.90     0.00    296.63   9814.25
2024-12       0.00      0.00   396.79   -396.79   9417.46
2025-01       0.00      0.00   835.96   -835.96   8581.50
all checks passed
```
