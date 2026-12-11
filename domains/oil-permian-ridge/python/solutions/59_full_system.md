# 59 · Full Source System (all 18 tables) — instructor solutions

[Instructor index](README.md) · [Student questions](../questions/59_full_system.md) · Source: [59_full_system.py](59_full_system.py)

Reference answers only: any answer that produces the same result is acceptable. Output shown is from an actual run against `permian_full.py`.

## Beginner

### FULL-B01 · Exploring the tables

Import the module and print every table name with its row count, largest first, and the total. Use
`vars(permian_full)` and keep only the upper-case names that hold a list.

```python
import permian_full
tables = {n: rows for n, rows in vars(permian_full).items() if n.isupper() and isinstance(rows, list)}
for name, rows in sorted(tables.items(), key=lambda kv: -len(kv[1])):
    print(f"{name:24} {len(rows):>5}")
print("total", sum(len(r) for r in tables.values()))
```

Output:

```text
SHIPMENT_STATUS_HISTORY    672
SITE_INVENTORY             500
SHIPMENT_ITEMS             492
SHIPMENTS                  240
SHIPMENT_DELIVERIES        240
SHIPMENT_ASSIGNMENTS       240
PRODUCT_PRICE_HISTORY      200
INVOICE_PAYMENTS           170
INVOICES                   154
VEHICLES                   150
DRIVERS                    150
CUSTOMERS                   80
SITES                       50
CARRIERS                    50
PRODUCTS                    50
SITE_DETAILS                50
PRODUCT_SPECS               50
SAFETY_INCIDENTS            40
total 3578
```

### FULL-B02 · Lookups by key

Build `product_by_code` from PRODUCTS and `spec` from PRODUCT_SPECS (product_id -> row). Print the name, product line,
grade, pack size and current price of `LUBE-00001`, `LUBE-00025` and `LUBE-00050`.

```python
from permian_full import PRODUCT_SPECS, PRODUCTS
product_by_code = {p["product_code"]: p for p in PRODUCTS}
spec = {s["product_id"]: s for s in PRODUCT_SPECS}
for code in ("LUBE-00001", "LUBE-00025", "LUBE-00050"):
    p = product_by_code[code]
    s = spec[p["product_id"]]
    print(code, p["product_name"], "|", s["product_line"], s["grade"], s["pack_size_litres"], "L |",
          p["price_per_unit"])
```

Output:

```text
LUBE-00001 Hydraulic Oil ISO 32 - 1L | Hydraulic Oil ISO 32 1.0 L | 3.4
LUBE-00025 Gear Oil ISO 220 - 205L | Gear Oil ISO 220 205.0 L | 1127.5
LUBE-00050 Transmission Fluid Dex III - 205L | Transmission Fluid Dex III 205.0 L | 1148.0
```

### FULL-B03 · Counting

Count SHIPMENTS per `status` with `collections.Counter`, then per (`status`, `shipment_type`) pair.

```python
from collections import Counter
from permian_full import SHIPMENTS
print(Counter(s["status"] for s in SHIPMENTS).most_common())
for (status, kind), n in sorted(Counter((s["status"], s["shipment_type"]) for s in SHIPMENTS).items()):
    print(status, kind, n)
```

Output:

```text
[('Closed', 204), ('Open', 24), ('Pending', 12)]
Closed A 105
Closed B 49
Closed C 50
Open A 13
Open B 4
Open C 7
Pending A 6
Pending B 2
Pending C 4
```

### FULL-B04 · Code lookups

Translate `shipment_type` with `TYPE = {"A": "Contract", "B": "Spot", "C": "Transfer"}` and print, per type name,
the shipments, containers and value.

```python
from collections import defaultdict
from permian_full import SHIPMENTS
TYPE = {"A": "Contract", "B": "Spot", "C": "Transfer"}
tot = defaultdict(lambda: [0, 0, 0.0])
for s in SHIPMENTS:
    t = tot[TYPE[s["shipment_type"]]]
    t[0] += 1
    t[1] += s["unit_count"]
    t[2] += s["shipment_value"]
for name, (n, units, value) in tot.items():
    print(f"{name:9} {n:>4} {units:>6} {value:>13,.2f}")
```

Output:

```text
Contract   124   6970  2,136,427.54
Transfer    61   3460  1,082,417.28
Spot        55   2668    774,933.49
```

### FULL-B05 · Dates

Count the shipments per month of `ship_date` and print each month as `Jan 2024`, ... with `datetime.strptime` and
`strftime("%b %Y")`, in calendar order.

```python
from collections import Counter
from datetime import datetime
from permian_full import SHIPMENTS
months = Counter(s["ship_date"][:7] for s in SHIPMENTS)
for m in sorted(months):
    print(datetime.strptime(m, "%Y-%m").strftime("%b %Y"), months[m])
```

Output:

```text
Jan 2024 21
Feb 2024 19
Mar 2024 20
Apr 2024 20
May 2024 20
Jun 2024 20
Jul 2024 20
Aug 2024 20
Sep 2024 20
Oct 2024 20
Nov 2024 20
Dec 2024 20
```

### FULL-B06 · One-to-one joins

SITE_DETAILS has one row per site. Join it to SITES with a dict and print, per (`region`, `site_type`), the sites and
total storage capacity.

```python
from collections import defaultdict
from permian_full import SITE_DETAILS, SITES
detail = {d["site_id"]: d for d in SITE_DETAILS}
sites, capacity = defaultdict(int), defaultdict(int)
for s in SITES:
    key = (s["region"], detail[s["site_id"]]["site_type"])
    sites[key] += 1
    capacity[key] += detail[s["site_id"]]["storage_capacity_containers"]
for key in sorted(sites):
    print(*key, sites[key], capacity[key])
```

Output:

```text
East Depot 4 16841
East Terminal 4 41064
North Depot 6 25224
North Terminal 6 62776
South Depot 9 32547
South Terminal 9 121508
West Depot 6 19333
West Terminal 6 64966
```

### FULL-B07 · Grouping

Per `vehicle_type` in VEHICLES: vehicles, capacity and the average `model_year` (one decimal). Then check that every
carrier has exactly one vehicle of each type.

```python
from collections import Counter, defaultdict
from permian_full import VEHICLES
years = defaultdict(list)
for v in VEHICLES:
    years[(v["vehicle_type"], v["capacity_containers"])].append(v["model_year"])
for (kind, cap), ys in sorted(years.items(), key=lambda kv: kv[0][1]):
    print(f"{kind:16} {len(ys)} cap {cap:>3} avg year {sum(ys) / len(ys):.1f}")
fleets = Counter((v["carrier_id"], v["vehicle_type"]) for v in VEHICLES)
print("one of each type per carrier:", set(fleets.values()) == {1} and len(fleets) == len(VEHICLES))
```

Output:

```text
Box Truck        50 cap  60 avg year 2019.1
Flatbed          50 cap 120 avg year 2018.5
Tractor-Trailer  50 cap 400 avg year 2018.9
one of each type per carrier: True
```

### FULL-B08 · Booleans

For DRIVERS, print per `license_class` the drivers and the share with `hazmat_endorsed` in percent (one decimal).
`sum()` over booleans counts the True values.

```python
from collections import defaultdict
from permian_full import DRIVERS
by_class = defaultdict(list)
for d in DRIVERS:
    by_class[d["license_class"]].append(d["hazmat_endorsed"])
for cls, flags in sorted(by_class.items()):
    print(f"{cls} {len(flags)} drivers, hazmat {100 * sum(flags) / len(flags):.1f}%")
```

Output:

```text
CDL-A 71 drivers, hazmat 56.3%
CDL-B 79 drivers, hazmat 64.6%
```

### FULL-B09 · Text output

Print a bar chart of SAFETY_INCIDENTS per `category`: the category, the count, the lost work days and one `*` per
incident, most incidents first.

```python
from collections import Counter, defaultdict
from permian_full import SAFETY_INCIDENTS
counts = Counter(i["category"] for i in SAFETY_INCIDENTS)
lost = defaultdict(int)
for i in SAFETY_INCIDENTS:
    lost[i["category"]] += i["lost_work_days"]
for cat, n in counts.most_common():
    print(f"{cat:10} {n:>2} lost {lost[cat]:>2}  {'*' * n}")
```

Output:

```text
Vehicle    13 lost 24  *************
Equipment   8 lost  5  ********
Near Miss   8 lost  0  ********
Spill       6 lost  4  ******
Slip/Trip   5 lost  6  *****
```

### FULL-B10 · Money

Per `invoice_status` in INVOICES: invoices and amount, then the total invoiced. Round only when printing.

```python
from collections import defaultdict
from permian_full import INVOICES
n, amount = defaultdict(int), defaultdict(float)
for i in INVOICES:
    n[i["invoice_status"]] += 1
    amount[i["invoice_status"]] += i["invoice_amount"]
for s in sorted(amount, key=amount.get, reverse=True):
    print(f"{s:14} {n[s]:>4} {amount[s]:>14,.2f}")
print(f"{'total':14} {len(INVOICES):>4} {sum(amount.values()):>14,.2f}")
```

Output:

```text
Paid            132   2,276,188.01
PartiallyPaid    13     220,443.45
Unpaid            9      31,214.72
total           154   2,527,846.18
```

### FULL-B11 · Min and max

Per `payment_method` in INVOICE_PAYMENTS: payments, total, smallest and largest payment.

```python
from collections import defaultdict
from permian_full import INVOICE_PAYMENTS
amounts = defaultdict(list)
for p in INVOICE_PAYMENTS:
    amounts[p["payment_method"]].append(p["amount"])
for m, a in sorted(amounts.items()):
    print(f"{m:6} {len(a):>3} {sum(a):>13,.2f} min {min(a):>10,.2f} max {max(a):>10,.2f}")
```

Output:

```text
ACH     54  1,054,627.98 min      70.11 max  90,841.19
Check   66    628,837.21 min      70.11 max  65,237.82
Wire    50    693,589.24 min      26.92 max  51,400.85
```

### FULL-B12 · Strings

`invoice_number` looks like `INV-2024-00001` and `shipment_reference` like `OIL-20240101-00001`. Check that the
invoice number's sequence equals `invoice_id` and that the reference's date part equals `ship_date`. Print the rows
checked and the mismatches of each.

```python
from permian_full import INVOICES, SHIPMENTS
bad_inv = sum(int(i["invoice_number"].rsplit("-", 1)[1]) != i["invoice_id"] for i in INVOICES)
bad_ref = sum(s["shipment_reference"].split("-")[1] != s["ship_date"].replace("-", "") for s in SHIPMENTS)
print("invoices", len(INVOICES), "mismatches", bad_inv)
print("shipments", len(SHIPMENTS), "mismatches", bad_ref)
```

Output:

```text
invoices 154 mismatches 0
shipments 240 mismatches 0
```

### FULL-B13 · Filtering

List the CARRIERS whose `active` flag is False, with their code, and count their vehicles and drivers.

```python
from collections import Counter
from permian_full import CARRIERS, DRIVERS, VEHICLES
vehicles = Counter(v["carrier_id"] for v in VEHICLES)
drivers = Counter(d["carrier_id"] for d in DRIVERS)
for c in CARRIERS:
    if not c["active"]:
        print(c["carrier_code"], c["carrier_name"], vehicles[c["carrier_id"]], "vehicles",
              drivers[c["carrier_id"]], "drivers")
```

Output:

```text
OC-0048 Lakeview Industrial Freight 3 vehicles 3 drivers
OC-0049 Sage Valley Industrial Freight 3 vehicles 3 drivers
OC-0050 Birch Hollow Industrial Freight 3 vehicles 3 drivers
```

### FULL-B14 · Sets

From PRODUCT_SPECS: per `product_line`, the set of grades and the set of pack sizes (sorted).

```python
from collections import defaultdict
from permian_full import PRODUCT_SPECS
grades, packs = defaultdict(set), defaultdict(set)
for s in PRODUCT_SPECS:
    grades[s["product_line"]].add(s["grade"])
    packs[s["product_line"]].add(s["pack_size_litres"])
for line in sorted(grades):
    print(f"{line:18} {sorted(grades[line])} {sorted(packs[line])}")
```

Output:

```text
Compressor Oil     ['ISO 46'] [1.0, 5.0, 20.0, 60.0, 205.0]
Engine Oil         ['SAE 10W-30', 'SAE 15W-40'] [1.0, 5.0, 20.0, 60.0, 205.0]
Gear Oil           ['ISO 150', 'ISO 220'] [1.0, 5.0, 20.0, 60.0, 205.0]
Hydraulic Oil      ['ISO 32', 'ISO 46', 'ISO 68'] [1.0, 5.0, 20.0, 60.0, 205.0]
Transmission Fluid ['Dex III'] [1.0, 5.0, 20.0, 60.0, 205.0]
Turbine Oil        ['ISO 32'] [1.0, 5.0, 20.0, 60.0, 205.0]
```

### FULL-B15 · Summing by key

From SITE_INVENTORY (snapshot of 2025-01-01): containers on hand per site; print the five sites with the most, with
their names, and the grand total.

```python
from collections import Counter
from permian_full import SITE_INVENTORY, SITES
on_hand = Counter()
for r in SITE_INVENTORY:
    on_hand[r["site_id"]] += r["quantity_containers"]
name = {s["site_id"]: s["site_name"] for s in SITES}
for sid, n in on_hand.most_common(5):
    print(f"{name[sid]:36} {n:>5,}")
print("total", f"{sum(on_hand.values()):,}")
```

Output:

```text
Boise Bulk Distribution Depot        6,493
Detroit Lubricants Terminal          6,151
Charlotte Bulk Distribution Depot    6,043
Tampa Lubricants Terminal            5,793
Columbus Bulk Distribution Depot     5,736
total 224,938
```

## Intermediate

### FULL-I01 · Reconciling headers and lines

Check that every shipment's `shipment_value` equals the sum of its lines (to the cent) and `unit_count` the sum of
quantities. Print the shipments checked and the mismatches of each kind.

```python
from collections import defaultdict
from permian_full import SHIPMENT_ITEMS, SHIPMENTS
value, units = defaultdict(float), defaultdict(int)
for i in SHIPMENT_ITEMS:
    value[i["shipment_id"]] += i["quantity"] * i["price_per_unit"]
    units[i["shipment_id"]] += i["quantity"]
bad_value = sum(abs(s["shipment_value"] - value[s["shipment_id"]]) >= 0.005 for s in SHIPMENTS)
bad_units = sum(s["unit_count"] != units[s["shipment_id"]] for s in SHIPMENTS)
print("checked", len(SHIPMENTS), "value mismatches", bad_value, "unit mismatches", bad_units)
```

Output:

```text
checked 240 value mismatches 0 unit mismatches 0
```

### FULL-I02 · Joining through indexes

Per `product_line`: containers shipped, litres (`quantity * pack_size_litres`) and value, most litres first.

```python
from collections import defaultdict
from permian_full import PRODUCT_SPECS, SHIPMENT_ITEMS
spec = {s["product_id"]: s for s in PRODUCT_SPECS}
tot = defaultdict(lambda: [0, 0.0, 0.0])
for i in SHIPMENT_ITEMS:
    s = spec[i["product_id"]]
    t = tot[s["product_line"]]
    t[0] += i["quantity"]
    t[1] += i["quantity"] * s["pack_size_litres"]
    t[2] += i["quantity"] * i["price_per_unit"]
for line, (c, l, v) in sorted(tot.items(), key=lambda kv: -kv[1][1]):
    print(f"{line:18} {c:>5} {l:>9,.0f} L {v:>12,.2f}")
```

Output:

```text
Hydraulic Oil       3628   253,168 L   900,872.49
Gear Oil            2396   145,202 L   760,733.65
Engine Oil          2370   133,550 L   661,178.15
Transmission Fluid  1489   107,451 L   599,811.78
Turbine Oil         1605    93,725 L   538,370.97
Compressor Oil      1610    85,588 L   532,811.27
```

### FULL-I03 · Set differences

Which carriers carried nothing in 2024? Use a set difference between all carrier ids and those in SHIPMENTS, and
print each with its `active` flag.

```python
from permian_full import CARRIERS, SHIPMENTS
used = {s["carrier_id"] for s in SHIPMENTS}
idle = {c["carrier_id"] for c in CARRIERS} - used
for c in CARRIERS:
    if c["carrier_id"] in idle:
        print(c["carrier_code"], c["carrier_name"], "active" if c["active"] else "inactive")
```

Output:

```text
OC-0048 Lakeview Industrial Freight inactive
OC-0049 Sage Valley Industrial Freight inactive
OC-0050 Birch Hollow Industrial Freight inactive
```

### FULL-I04 · Business rules

Check SHIPMENT_DELIVERIES against the rules: transfers (C) go to a site, contract and spot shipments to a customer;
exactly one of `customer_id` and `destination_site_id` is set; only Closed shipments have `delivered_at`. Print the
deliveries checked and the breaks of each rule.

```python
from permian_full import SHIPMENT_DELIVERIES, SHIPMENTS
shipment = {s["shipment_id"]: s for s in SHIPMENTS}
breaks = {"wrong destination": 0, "not exactly one": 0, "delivered but not Closed": 0, "Closed not delivered": 0}
for d in SHIPMENT_DELIVERIES:
    s = shipment[d["shipment_id"]]
    to_site = d["destination_site_id"] is not None
    breaks["wrong destination"] += to_site != (s["shipment_type"] == "C")
    breaks["not exactly one"] += (d["customer_id"] is None) == (d["destination_site_id"] is None)
    breaks["delivered but not Closed"] += d["delivered_at"] is not None and s["status"] != "Closed"
    breaks["Closed not delivered"] += d["delivered_at"] is None and s["status"] == "Closed"
print("checked", len(SHIPMENT_DELIVERIES), breaks)
```

Output:

```text
checked 240 {'wrong destination': 0, 'not exactly one': 0, 'delivered but not Closed': 0, 'Closed not delivered': 0}
```

### FULL-I05 · Datetimes

For delivered shipments, compute per type the average, shortest and longest hours from `dispatched_at` to
`delivered_at` with `datetime.fromisoformat`.

```python
from collections import defaultdict
from datetime import datetime
from permian_full import SHIPMENT_DELIVERIES, SHIPMENTS
TYPE = {"A": "Contract", "B": "Spot", "C": "Transfer"}
dispatched = {s["shipment_id"]: (s["shipment_type"], datetime.fromisoformat(s["dispatched_at"])) for s in SHIPMENTS}
hours = defaultdict(list)
for d in SHIPMENT_DELIVERIES:
    if d["delivered_at"]:
        kind, start = dispatched[d["shipment_id"]]
        hours[TYPE[kind]].append((datetime.fromisoformat(d["delivered_at"]) - start).total_seconds() / 3600)
for kind, h in hours.items():
    print(f"{kind:9} n={len(h):>3} avg {sum(h) / len(h):5.1f} h  min {min(h):5.1f}  max {max(h):5.1f}")
```

Output:

```text
Contract  n=105 avg  54.7 h  min  10.0  max  94.0
Transfer  n= 50 avg  49.4 h  min  11.0  max  93.0
Spot      n= 49 avg  55.3 h  min  10.0  max  96.0
```

### FULL-I06 · Top N

The five customers with the highest invoiced amount: name, industry, credit limit, invoices and amount.

```python
from collections import defaultdict
from permian_full import CUSTOMERS, INVOICES
amount, n = defaultdict(float), defaultdict(int)
for i in INVOICES:
    amount[i["customer_id"]] += i["invoice_amount"]
    n[i["customer_id"]] += 1
customer = {c["customer_id"]: c for c in CUSTOMERS}
for cid in sorted(amount, key=amount.get, reverse=True)[:5]:
    c = customer[cid]
    print(f"{c['customer_name']:38} {c['industry']:14} {c['credit_limit']:>9,.0f} {n[cid]} {amount[cid]:>11,.2f}")
```

Output:

```text
Clearwater Manufacturing Boston        Manufacturing    100,000 4  165,973.15
Cedar Grove Farm Co-op Chicago         Agriculture      100,000 2  138,120.35
Redwood Mining Detroit                 Mining            50,000 5  104,808.53
Stonebridge Machine Works Sacramento   Manufacturing     50,000 2  103,440.60
Harbor Point Fleet Services Omaha      Transportation    50,000 3  101,865.14
```

### FULL-I07 · Aggregate before you join

Per `invoice_status`: invoices, invoiced, paid (sum INVOICE_PAYMENTS per invoice **first**) and the open balance.

```python
from collections import defaultdict
from permian_full import INVOICE_PAYMENTS, INVOICES
paid = defaultdict(float)
for p in INVOICE_PAYMENTS:
    paid[p["invoice_id"]] += p["amount"]
tot = defaultdict(lambda: [0, 0.0, 0.0])
for i in INVOICES:
    t = tot[i["invoice_status"]]
    t[0] += 1
    t[1] += i["invoice_amount"]
    t[2] += paid[i["invoice_id"]]
for s, (n, inv, p) in tot.items():
    print(f"{s:14} {n:>4} invoiced {inv:>13,.2f} paid {p:>13,.2f} open {inv - p:>11,.2f}")
```

Output:

```text
Paid            132 invoiced  2,276,188.01 paid  2,276,188.01 open        0.00
PartiallyPaid    13 invoiced    220,443.45 paid    100,866.42 open  119,577.03
Unpaid            9 invoiced     31,214.72 paid          0.00 open   31,214.72
```

### FULL-I08 · Ratios

Join SHIPMENT_ASSIGNMENTS to VEHICLES and SHIPMENTS. Per `vehicle_type`: shipments, average containers and average
fill rate (`unit_count / capacity_containers`) in percent.

```python
from collections import defaultdict
from permian_full import SHIPMENT_ASSIGNMENTS, SHIPMENTS, VEHICLES
vehicle = {v["vehicle_id"]: v for v in VEHICLES}
units = {s["shipment_id"]: s["unit_count"] for s in SHIPMENTS}
rows = defaultdict(list)
for a in SHIPMENT_ASSIGNMENTS:
    v = vehicle[a["vehicle_id"]]
    rows[v["vehicle_type"]].append((units[a["shipment_id"]], v["capacity_containers"]))
for kind, r in sorted(rows.items()):
    print(f"{kind:10} {len(r):>3} avg {sum(u for u, _ in r) / len(r):5.1f} containers, "
          f"fill {sum(100 * u / c for u, c in r) / len(r):.1f}%")
```

Output:

```text
Box Truck  145 avg  36.0 containers, fill 60.0%
Flatbed     95 avg  83.0 containers, fill 69.1%
```

### FULL-I09 · Formatting names

The five drivers with the most shipments: `First Last`, carrier, licence class and shipments. Break ties by name.

```python
from collections import Counter
from permian_full import CARRIERS, DRIVERS, SHIPMENT_ASSIGNMENTS
trips = Counter(a["driver_id"] for a in SHIPMENT_ASSIGNMENTS)
driver = {d["driver_id"]: d for d in DRIVERS}
carrier = {c["carrier_id"]: c["carrier_name"] for c in CARRIERS}

def full_name(d):
    return f"{d['first_name']} {d['last_name']}"

for did in sorted(trips, key=lambda k: (-trips[k], full_name(driver[k])))[:5]:
    d = driver[did]
    print(f"{full_name(d):18} {carrier[d['carrier_id']]:32} {d['license_class']} {trips[did]}")
```

Output:

```text
Ella Robinson      Pine Valley Industrial Freight   CDL-B 7
Alexander Davis    Willow Brook Bulk Transport      CDL-A 5
Ella Kim           Harbor Point Industrial Freight  CDL-A 5
Ethan Patel        Copper Trail Industrial Freight  CDL-A 5
Leo Singh          Juniper Hill Industrial Freight  CDL-B 5
```

### FULL-I10 · Including zeros

Per `site_type`: sites, sites with incidents, incidents, lost days and incidents per site. Start from SITE_DETAILS so
sites without incidents still count.

```python
from collections import Counter, defaultdict
from permian_full import SAFETY_INCIDENTS, SITE_DETAILS
incidents = Counter(i["site_id"] for i in SAFETY_INCIDENTS)
lost = defaultdict(int)
for i in SAFETY_INCIDENTS:
    lost[i["site_id"]] += i["lost_work_days"]
by_type = defaultdict(list)
for d in SITE_DETAILS:
    by_type[d["site_type"]].append(d["site_id"])
for kind, ids in sorted(by_type.items()):
    n = sum(incidents[s] for s in ids)
    print(f"{kind:9} sites {len(ids)} with incidents {sum(incidents[s] > 0 for s in ids)} incidents {n} "
          f"lost {sum(lost[s] for s in ids)} per site {n / len(ids):.2f}")
```

Output:

```text
Depot     sites 25 with incidents 17 incidents 24 lost 25 per site 0.96
Terminal  sites 25 with incidents 14 incidents 16 lost 14 per site 0.64
```

### FULL-I11 · Status history

Pivot SHIPMENT_STATUS_HISTORY into `{shipment_id: {status: changed_at}}` and, for Closed shipments, print per type the
average hours Pending → Open and Open → Closed.

```python
from collections import defaultdict
from datetime import datetime
from permian_full import SHIPMENT_STATUS_HISTORY, SHIPMENTS
when = defaultdict(dict)
for h in SHIPMENT_STATUS_HISTORY:
    when[h["shipment_id"]][h["to_status"]] = datetime.fromisoformat(h["changed_at"])
pending, open_ = defaultdict(list), defaultdict(list)
for s in SHIPMENTS:
    w = when[s["shipment_id"]]
    if "Closed" in w:
        pending[s["shipment_type"]].append((w["Open"] - w["Pending"]).total_seconds() / 3600)
        open_[s["shipment_type"]].append((w["Closed"] - w["Open"]).total_seconds() / 3600)
for kind in sorted(pending):
    print(f"{kind} n={len(pending[kind]):>3} pending {sum(pending[kind]) / len(pending[kind]):.1f} h  "
          f"open {sum(open_[kind]) / len(open_[kind]):.1f} h")
```

Output:

```text
A n=105 pending 28.0 h  open 26.8 h
B n= 49 pending 28.8 h  open 26.5 h
C n= 50 pending 23.5 h  open 26.0 h
```

### FULL-I12 · Counting pairs

For terminal transfers, count the flows per (origin region, destination region) with a Counter keyed by tuples and
print them, most frequent first, with the containers moved.

```python
from collections import Counter
from permian_full import SHIPMENT_DELIVERIES, SHIPMENTS, SITES
region = {s["site_id"]: s["region"] for s in SITES}
dest = {d["shipment_id"]: d["destination_site_id"] for d in SHIPMENT_DELIVERIES}
flows, containers = Counter(), Counter()
for s in SHIPMENTS:
    if s["shipment_type"] == "C":
        key = (region[s["site_id"]], region[dest[s["shipment_id"]]])
        flows[key] += 1
        containers[key] += s["unit_count"]
for (a, b), n in sorted(flows.items(), key=lambda kv: (-kv[1], kv[0])):
    print(f"{a:5} -> {b:5} {n:>2} transfers {containers[(a, b)]:>4} containers")
```

Output:

```text
North -> South 10 transfers  510 containers
South -> South  8 transfers  432 containers
West  -> South  8 transfers  436 containers
South -> West   6 transfers  370 containers
East  -> North  5 transfers  299 containers
East  -> South  4 transfers  304 containers
North -> East   3 transfers  150 containers
North -> North  3 transfers  160 containers
West  -> North  3 transfers  216 containers
West  -> West   3 transfers  129 containers
East  -> West   2 transfers   83 containers
South -> East   2 transfers   85 containers
South -> North  2 transfers  205 containers
East  -> East   1 transfers   21 containers
North -> West   1 transfers   60 containers
```

### FULL-I13 · Comparing periods

Per `product_line`: the average list price on 2024-01-01 and on 2024-10-01 from PRODUCT_PRICE_HISTORY and the change
in percent (one decimal).

```python
from collections import defaultdict
from permian_full import PRODUCT_PRICE_HISTORY, PRODUCT_SPECS
line = {s["product_id"]: s["product_line"] for s in PRODUCT_SPECS}
prices = defaultdict(lambda: defaultdict(list))
for h in PRODUCT_PRICE_HISTORY:
    prices[line[h["product_id"]]][h["effective_date"]].append(h["list_price_per_unit"])
for name in sorted(prices):
    jan = sum(prices[name]["2024-01-01"]) / len(prices[name]["2024-01-01"])
    oct_ = sum(prices[name]["2024-10-01"]) / len(prices[name]["2024-10-01"])
    print(f"{name:18} {jan:8.2f} -> {oct_:8.2f} {100 * (oct_ - jan) / jan:+.1f}%")
```

Output:

```text
Compressor Oil       350.55 ->   360.84 +2.9%
Engine Oil           279.48 ->   291.00 +4.1%
Gear Oil             313.35 ->   311.37 -0.6%
Hydraulic Oil        206.27 ->   209.52 +1.6%
Transmission Fluid   324.16 ->   325.92 +0.5%
Turbine Oil          337.32 ->   337.56 +0.1%
```

### FULL-I14 · Capacity checks

Compare each site's containers on hand (SITE_INVENTORY) with its `storage_capacity_containers`. Print the sites over
capacity with their fill in percent, fullest first, and how many there are.

```python
from collections import Counter
from permian_full import SITE_DETAILS, SITE_INVENTORY, SITES
on_hand = Counter()
for r in SITE_INVENTORY:
    on_hand[r["site_id"]] += r["quantity_containers"]
name = {s["site_id"]: s["site_name"] for s in SITES}
over = [(100 * on_hand[d["site_id"]] / d["storage_capacity_containers"], d) for d in SITE_DETAILS
        if on_hand[d["site_id"]] > d["storage_capacity_containers"]]
for fill, d in sorted(over, key=lambda x: -x[0])[:5]:
    print(f"{name[d['site_id']]:36} {on_hand[d['site_id']]:>5} / {d['storage_capacity_containers']:>5} {fill:.1f}%")
print("sites over capacity:", len(over))
```

Output:

```text
Detroit Bulk Distribution Depot       5178 /  2171 238.5%
Tulsa Bulk Distribution Depot         3933 /  1668 235.8%
Dallas Bulk Distribution Depot        3569 /  1587 224.9%
Richmond Bulk Distribution Depot      4089 /  2005 203.9%
Boise Bulk Distribution Depot         6493 /  3423 189.7%
sites over capacity: 17
```

### FULL-I15 · CSV files

Write the Open shipments to `open_shipments.csv` (`reference`, `site`, `carrier`, `value`, `days_open` as of
2025-01-01) with `csv.writer`, then read it back and print the number of rows and the oldest one.

```python
import csv
from datetime import date
from permian_full import CARRIERS, SHIPMENTS, SITES
site = {s["site_id"]: s["site_name"] for s in SITES}
carrier = {c["carrier_id"]: c["carrier_name"] for c in CARRIERS}
with open("open_shipments.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["reference", "site", "carrier", "value", "days_open"])
    for s in SHIPMENTS:
        if s["status"] == "Open":
            days = (date(2025, 1, 1) - date.fromisoformat(s["dispatched_at"][:10])).days
            w.writerow([s["shipment_reference"], site[s["site_id"]], carrier[s["carrier_id"]],
                        s["shipment_value"], days])
with open("open_shipments.csv", newline="", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))
oldest = max(rows, key=lambda r: int(r["days_open"]))
print(len(rows), "open shipments; oldest:", oldest)
```

Output:

```text
24 open shipments; oldest: {'reference': 'OIL-20241107-00205', 'site': 'Baltimore Lubricants Terminal', 'carrier': 'Birch Hollow Bulk Transport', 'value': '524.79', 'days_open': '55'}
```

## Advanced

### FULL-A01 · As-of lookups with bisect

Price realization: compare each line's `price_per_unit` with the list price **in effect on the ship date**. Build per
product a sorted list of effective dates and prices, find the right one with `bisect.bisect_right`, and print per
product line the lines at, below and above list and the average deviation in percent.

```python
from bisect import bisect_right
from collections import defaultdict
from permian_full import PRODUCT_PRICE_HISTORY, PRODUCT_SPECS, SHIPMENT_ITEMS, SHIPMENTS
history = defaultdict(list)
for h in sorted(PRODUCT_PRICE_HISTORY, key=lambda h: h["effective_date"]):
    history[h["product_id"]].append((h["effective_date"], h["list_price_per_unit"]))

def list_price(product_id, day):
    rows = history[product_id]
    k = bisect_right([d for d, _ in rows], day) - 1
    return rows[k][1]

ship_date = {s["shipment_id"]: s["ship_date"] for s in SHIPMENTS}
line = {s["product_id"]: s["product_line"] for s in PRODUCT_SPECS}
stats = defaultdict(lambda: {"at": 0, "below": 0, "above": 0, "dev": []})
for i in SHIPMENT_ITEMS:
    lp = list_price(i["product_id"], ship_date[i["shipment_id"]])
    s = stats[line[i["product_id"]]]
    s["at" if i["price_per_unit"] == lp else "below" if i["price_per_unit"] < lp else "above"] += 1
    s["dev"].append(100 * (i["price_per_unit"] - lp) / lp)
for name, s in sorted(stats.items()):
    print(f"{name:18} at {s['at']:>2} below {s['below']:>2} above {s['above']:>2} "
          f"avg {sum(s['dev']) / len(s['dev']):+.2f}%")
```

**Note:** bisect_right(dates, ship_date) - 1 is the index of the last effective date on or before the ship date; ISO date strings sort like dates, so no parsing is needed.

Output:

```text
Compressor Oil     at  5 below  9 above 51 avg +3.39%
Engine Oil         at 10 below 30 above 49 avg +0.72%
Gear Oil           at  5 below 33 above 51 avg +1.01%
Hydraulic Oil      at  9 below 50 above 79 avg +0.76%
Transmission Fluid at  9 below 12 above 31 avg +2.13%
Turbine Oil        at  5 below 15 above 39 avg +2.33%
```

### FULL-A02 · Functions and tests

Write `smallest_vehicle(fleet, containers)` that returns the smallest vehicle of a fleet able to hold the containers
(None if none can). Test it with asserts, then audit SHIPMENT_ASSIGNMENTS: the vehicle and driver belong to the
shipment's carrier and the vehicle is the one `smallest_vehicle` picks. Print the assignments checked and the breaks.

```python
from collections import defaultdict
from permian_full import DRIVERS, SHIPMENT_ASSIGNMENTS, SHIPMENTS, VEHICLES

def smallest_vehicle(fleet, containers):
    fits = [v for v in fleet if v["capacity_containers"] >= containers]
    return min(fits, key=lambda v: v["capacity_containers"]) if fits else None

fleet_test = [{"id": 1, "capacity_containers": 60}, {"id": 2, "capacity_containers": 120}]
assert smallest_vehicle(fleet_test, 60)["id"] == 1 and smallest_vehicle(fleet_test, 61)["id"] == 2
assert smallest_vehicle(fleet_test, 121) is None

fleets = defaultdict(list)
for v in VEHICLES:
    fleets[v["carrier_id"]].append(v)
vehicle = {v["vehicle_id"]: v for v in VEHICLES}
driver_carrier = {d["driver_id"]: d["carrier_id"] for d in DRIVERS}
shipment = {s["shipment_id"]: s for s in SHIPMENTS}
breaks = defaultdict(int)
for a in SHIPMENT_ASSIGNMENTS:
    s, v = shipment[a["shipment_id"]], vehicle[a["vehicle_id"]]
    breaks["vehicle other carrier"] += v["carrier_id"] != s["carrier_id"]
    breaks["driver other carrier"] += driver_carrier[a["driver_id"]] != s["carrier_id"]
    breaks["not the smallest"] += smallest_vehicle(fleets[s["carrier_id"]], s["unit_count"]) is not v
print("checked", len(SHIPMENT_ASSIGNMENTS), dict(breaks))
```

Output:

```text
checked 240 {'vehicle other carrier': 0, 'driver other carrier': 0, 'not the smallest': 0}
```

### FULL-A03 · Exact money with Decimal

Derive each invoice's status from INVOICE_PAYMENTS (Paid when the payments cover the amount, PartiallyPaid when they
cover part, Unpaid when there are none) using `Decimal` sums, and compare with `invoice_status`. Print a table of
stored vs derived status counts.

```python
from collections import Counter, defaultdict
from decimal import Decimal
from permian_full import INVOICE_PAYMENTS, INVOICES
paid = defaultdict(Decimal)
for p in INVOICE_PAYMENTS:
    paid[p["invoice_id"]] += Decimal(str(p["amount"]))

def derived(i):
    if i["invoice_id"] not in paid:
        return "Unpaid"
    return "Paid" if paid[i["invoice_id"]] >= Decimal(str(i["invoice_amount"])) else "PartiallyPaid"

for (stored, d), n in sorted(Counter((i["invoice_status"], derived(i)) for i in INVOICES).items()):
    print(f"{stored:14} {d:14} {n}")
```

Output:

```text
Paid           Paid           132
PartiallyPaid  PartiallyPaid  13
Unpaid         Unpaid         9
```

### FULL-A04 · Date arithmetic

Audit the due dates (`due_date` = `invoice_date` + the customer's `payment_terms_days`, with `timedelta`), then find,
for Paid invoices, the date of the last payment and print per industry the paid invoices, the late ones and the
average days late.

```python
from collections import defaultdict
from datetime import date, timedelta
from permian_full import CUSTOMERS, INVOICE_PAYMENTS, INVOICES
customer = {c["customer_id"]: c for c in CUSTOMERS}
wrong = sum(date.fromisoformat(i["invoice_date"]) + timedelta(days=customer[i["customer_id"]]["payment_terms_days"])
            != date.fromisoformat(i["due_date"]) for i in INVOICES)
print("wrong due dates:", wrong)
last = {}
for p in INVOICE_PAYMENTS:
    last[p["invoice_id"]] = max(last.get(p["invoice_id"], ""), p["payment_date"])
stats = defaultdict(list)
for i in INVOICES:
    if i["invoice_status"] == "Paid":
        late = (date.fromisoformat(last[i["invoice_id"]]) - date.fromisoformat(i["due_date"])).days
        stats[customer[i["customer_id"]]["industry"]].append(late)
for ind, days in sorted(stats.items(), key=lambda kv: -sum(d > 0 for d in kv[1]) / len(kv[1])):
    late = [d for d in days if d > 0]
    print(f"{ind:14} paid {len(days):>2} late {len(late):>2} avg days late {sum(late) / len(late):.1f}")
```

Output:

```text
wrong due dates: 0
Construction   paid 16 late  9 avg days late 13.3
Manufacturing  paid 39 late 19 avg days late 10.3
Transportation paid 29 late 13 avg days late 13.0
Mining         paid 28 late 11 avg days late 12.7
Agriculture    paid 20 late  5 avg days late 14.2
```

### FULL-A05 · Bucketing with tests

Write `aging_bucket(days_past_due)` returning `Not due`, `1-30`, `31-60`, `61-90` or `90+`; test the edges with asserts.
Then print, as of 2024-12-31, the invoices and open balance per bucket in bucket order.

```python
from collections import defaultdict
from datetime import date
from permian_full import INVOICE_PAYMENTS, INVOICES
ORDER = ["Not due", "1-30", "31-60", "61-90", "90+"]

def aging_bucket(days):
    if days <= 0:
        return "Not due"
    for limit, name in ((30, "1-30"), (60, "31-60"), (90, "61-90")):
        if days <= limit:
            return name
    return "90+"

assert [aging_bucket(d) for d in (0, 1, 30, 31, 60, 61, 90, 91)] == \
    ["Not due", "1-30", "1-30", "31-60", "31-60", "61-90", "61-90", "90+"]
paid = defaultdict(float)
for p in INVOICE_PAYMENTS:
    paid[p["invoice_id"]] += p["amount"]
n, balance = defaultdict(int), defaultdict(float)
for i in INVOICES:
    open_ = round(i["invoice_amount"] - paid[i["invoice_id"]], 2)
    if open_ > 0:
        b = aging_bucket((date(2024, 12, 31) - date.fromisoformat(i["due_date"])).days)
        n[b] += 1
        balance[b] += open_
for b in ORDER:
    print(f"{b:8} {n[b]:>3} {balance[b]:>12,.2f}")
```

Output:

```text
Not due    0         0.00
1-30       1     1,635.23
31-60      3    14,776.41
61-90      3     2,268.77
90+       15   132,111.34
```

### FULL-A06 · Heaps

Credit exposure: per customer, the open balance (invoiced − paid) as a share of `credit_limit`. Print the five highest
utilizations with `heapq.nlargest` and the number of customers with any open balance.

```python
import heapq
from collections import defaultdict
from permian_full import CUSTOMERS, INVOICE_PAYMENTS, INVOICES
paid = defaultdict(float)
for p in INVOICE_PAYMENTS:
    paid[p["invoice_id"]] += p["amount"]
open_ = defaultdict(float)
for i in INVOICES:
    open_[i["customer_id"]] += i["invoice_amount"] - paid[i["invoice_id"]]
customer = {c["customer_id"]: c for c in CUSTOMERS}
exposed = {cid: v for cid, v in open_.items() if round(v, 2) > 0}
util = {cid: 100 * v / customer[cid]["credit_limit"] for cid, v in exposed.items()}
for cid in heapq.nlargest(5, util, key=util.get):
    c = customer[cid]
    print(f"{c['customer_name']:38} open {exposed[cid]:>10,.2f} limit {c['credit_limit']:>9,.0f} {util[cid]:5.1f}%")
print("customers with an open balance:", len(exposed))
```

Output:

```text
Cedar Grove Farm Co-op Chicago         open  46,090.59 limit   100,000  46.1%
Oak Harbor Manufacturing Boise         open  10,109.97 limit    50,000  20.2%
Summit Ridge Mining Tulsa              open   9,399.21 limit    50,000  18.8%
Clearwater Fleet Services Boston       open   7,591.08 limit    50,000  15.2%
Laurel Creek Fleet Services Nashville  open  11,651.96 limit   100,000  11.7%
customers with an open balance: 17
```

### FULL-A07 · Running totals

Per `site_type`: the value shipped per month and the running total with `itertools.accumulate`.

```python
from collections import defaultdict
from itertools import accumulate
from permian_full import SHIPMENTS, SITE_DETAILS
kind = {d["site_id"]: d["site_type"] for d in SITE_DETAILS}
value = defaultdict(lambda: defaultdict(float))
for s in SHIPMENTS:
    value[kind[s["site_id"]]][s["ship_date"][:7]] += s["shipment_value"]
for k in sorted(value):
    months = sorted(value[k])
    running = list(accumulate(value[k][m] for m in months))
    print(k, ", ".join(f"{m[5:]}:{r / 1000:,.0f}k" for m, r in zip(months, running)))
```

Output:

```text
Depot 01:199k, 02:516k, 03:561k, 04:725k, 05:842k, 06:1,024k, 07:1,187k, 08:1,302k, 09:1,407k, 10:1,681k, 11:1,833k, 12:1,980k
Terminal 01:142k, 02:193k, 03:387k, 04:635k, 05:793k, 06:965k, 07:1,430k, 08:1,551k, 09:1,714k, 10:1,753k, 11:1,903k, 12:2,014k
```

### FULL-A08 · Pairs in sequence

For each customer with two or more deliveries, sort the delivery dates and use `itertools.pairwise` to get the days
between consecutive deliveries. Print per industry the customers, the average gap and the longest gap.

```python
from collections import defaultdict
from datetime import date
from itertools import pairwise
from permian_full import CUSTOMERS, SHIPMENT_DELIVERIES
days = defaultdict(list)
for d in SHIPMENT_DELIVERIES:
    if d["customer_id"] and d["delivered_at"]:
        days[d["customer_id"]].append(date.fromisoformat(d["delivered_at"][:10]))
industry = {c["customer_id"]: c["industry"] for c in CUSTOMERS}
gaps, customers = defaultdict(list), defaultdict(set)
for cid, ds in days.items():
    for a, b in pairwise(sorted(ds)):
        gaps[industry[cid]].append((b - a).days)
        customers[industry[cid]].add(cid)
for ind in sorted(gaps, key=lambda k: sum(gaps[k]) / len(gaps[k])):
    g = gaps[ind]
    print(f"{ind:14} customers {len(customers[ind]):>2} avg gap {sum(g) / len(g):5.1f} longest {max(g)}")
```

Output:

```text
Transportation customers 11 avg gap  75.7 longest 189
Agriculture    customers  7 avg gap  79.5 longest 153
Mining         customers 11 avg gap  83.4 longest 215
Construction   customers  5 avg gap  88.6 longest 203
Manufacturing  customers 12 avg gap  99.9 longest 299
```

### FULL-A09 · Avoiding fan-out

Incident rate per region = incidents per 100 shipments. First compute it the wrong way: loop over the shipments and,
for each one, add the incidents of its site (as a join would). Then the right way, counting each side separately.
Print both, per region.

```python
from collections import Counter
from permian_full import SAFETY_INCIDENTS, SHIPMENTS, SITES
region = {s["site_id"]: s["region"] for s in SITES}
site_incidents = Counter(i["site_id"] for i in SAFETY_INCIDENTS)
shipments = Counter(region[s["site_id"]] for s in SHIPMENTS)
wrong = Counter()
for s in SHIPMENTS:
    wrong[region[s["site_id"]]] += site_incidents[s["site_id"]]
right = Counter(region[i["site_id"]] for i in SAFETY_INCIDENTS)
for r in sorted(shipments):
    print(f"{r:5} shipments {shipments[r]:>3} incidents joined {wrong[r]:>3} vs real {right[r]:>2} -> "
          f"{100 * right[r] / shipments[r]:.2f} per 100")
```

Output:

```text
East  shipments  31 incidents joined  23 vs real  7 -> 22.58 per 100
North shipments  63 incidents joined  67 vs real 12 -> 19.05 per 100
South shipments  91 incidents joined  83 vs real 14 -> 15.38 per 100
West  shipments  55 incidents joined  32 vs real  7 -> 12.73 per 100
```

### FULL-A10 · Dataclasses

Define `@dataclass Invoice` with `invoice_number`, `customer`, `amount`, `due` (a date) and a `payments` list, and the
properties `paid`, `open_balance` and `days_overdue(as_of)`. Build them from INVOICES and INVOICE_PAYMENTS and print
the five invoices with the largest open balance as of 2024-12-31.

```python
from dataclasses import dataclass, field
from datetime import date
from permian_full import CUSTOMERS, INVOICE_PAYMENTS, INVOICES

@dataclass
class Invoice:
    invoice_number: str
    customer: str
    amount: float
    due: date
    payments: list = field(default_factory=list)

    @property
    def paid(self):
        return round(sum(self.payments), 2)

    @property
    def open_balance(self):
        return round(self.amount - self.paid, 2)

    def days_overdue(self, as_of):
        return max(0, (as_of - self.due).days) if self.open_balance > 0 else 0

name = {c["customer_id"]: c["customer_name"] for c in CUSTOMERS}
invoices = {i["invoice_id"]: Invoice(i["invoice_number"], name[i["customer_id"]], i["invoice_amount"],
                                     date.fromisoformat(i["due_date"])) for i in INVOICES}
for p in INVOICE_PAYMENTS:
    invoices[p["invoice_id"]].payments.append(p["amount"])
for inv in sorted(invoices.values(), key=lambda i: -i.open_balance)[:5]:
    print(f"{inv.invoice_number} {inv.customer:36} open {inv.open_balance:>10,.2f} "
          f"overdue {inv.days_overdue(date(2024, 12, 31))} days")
```

Output:

```text
INV-2024-00026 Cedar Grove Farm Co-op Chicago       open  46,090.59 overdue 270 days
INV-2024-00035 Stonebridge Mining Sacramento        open  17,277.07 overdue 238 days
INV-2024-00051 Laurel Creek Fleet Services Nashville open  11,651.96 overdue 223 days
INV-2024-00132 Prairie Creek Machine Works Raleigh  open  10,496.96 overdue 54 days
INV-2024-00104 Oak Harbor Manufacturing Boise       open  10,109.97 overdue 129 days
```

### FULL-A11 · Generators

Write a generator `priced_lines()` that yields each shipment line with its ship date, product line, charged value and
value at the list price in effect (use the as-of lookup from bisect). Sum it per month with a `defaultdict` and print
the realization (charged / list) per month.

```python
from bisect import bisect_right
from collections import defaultdict
from permian_full import PRODUCT_PRICE_HISTORY, PRODUCT_SPECS, SHIPMENT_ITEMS, SHIPMENTS
dates, prices = defaultdict(list), defaultdict(list)
for h in sorted(PRODUCT_PRICE_HISTORY, key=lambda h: h["effective_date"]):
    dates[h["product_id"]].append(h["effective_date"])
    prices[h["product_id"]].append(h["list_price_per_unit"])
ship_date = {s["shipment_id"]: s["ship_date"] for s in SHIPMENTS}
line = {s["product_id"]: s["product_line"] for s in PRODUCT_SPECS}

def priced_lines():
    for i in SHIPMENT_ITEMS:
        day, pid = ship_date[i["shipment_id"]], i["product_id"]
        lp = prices[pid][bisect_right(dates[pid], day) - 1]
        yield day, line[pid], i["quantity"] * i["price_per_unit"], i["quantity"] * lp

charged, at_list = defaultdict(float), defaultdict(float)
for day, _, c, l in priced_lines():
    charged[day[:7]] += c
    at_list[day[:7]] += l
for m in sorted(charged):
    print(f"{m} charged {charged[m]:>11,.2f} at list {at_list[m]:>11,.2f} {100 * charged[m] / at_list[m]:6.2f}%")
```

Output:

```text
2024-01 charged  341,053.91 at list  341,447.50  99.88%
2024-02 charged  368,200.45 at list  358,592.24 102.68%
2024-03 charged  238,046.85 at list  237,434.74 100.26%
2024-04 charged  413,412.41 at list  410,853.64 100.62%
2024-05 charged  274,665.09 at list  273,638.86 100.38%
2024-06 charged  353,961.02 at list  341,531.51 103.64%
2024-07 charged  628,160.56 at list  610,538.14 102.89%
2024-08 charged  235,557.43 at list  223,238.71 105.52%
2024-09 charged  268,528.55 at list  256,185.83 104.82%
2024-10 charged  313,122.30 at list  318,241.40  98.39%
2024-11 charged  301,134.62 at list  307,265.30  98.00%
2024-12 charged  257,935.12 at list  263,983.10  97.71%
```

### FULL-A12 · Nested JSON

Write `shipment_document(shipment_id)` returning one shipment as a nested dict: reference, type, status, origin site,
carrier, vehicle and driver, `lines` (product name, quantity, price), `delivery` (customer or destination site, time,
condition) and `invoice` (with its payments). Dump the most valuable Closed customer shipment to `shipment.json`,
load it back and check its line values add up to the invoice amount.

```python
import json
from collections import defaultdict
from permian_full import (CARRIERS, CUSTOMERS, DRIVERS, INVOICE_PAYMENTS, INVOICES, PRODUCTS, SHIPMENT_ASSIGNMENTS,
                          SHIPMENT_DELIVERIES, SHIPMENT_ITEMS, SHIPMENTS, SITES, VEHICLES)
shipment = {s["shipment_id"]: s for s in SHIPMENTS}
site = {s["site_id"]: s["site_name"] for s in SITES}
carrier = {c["carrier_id"]: c["carrier_name"] for c in CARRIERS}
assign = {a["shipment_id"]: a for a in SHIPMENT_ASSIGNMENTS}
vehicle = {v["vehicle_id"]: v for v in VEHICLES}
driver = {d["driver_id"]: d for d in DRIVERS}
product = {p["product_id"]: p["product_name"] for p in PRODUCTS}
customer = {c["customer_id"]: c["customer_name"] for c in CUSTOMERS}
lines, pays = defaultdict(list), defaultdict(list)
for i in SHIPMENT_ITEMS:
    lines[i["shipment_id"]].append(i)
for p in INVOICE_PAYMENTS:
    pays[p["invoice_id"]].append({"date": p["payment_date"], "amount": p["amount"], "method": p["payment_method"]})
delivery = {d["shipment_id"]: d for d in SHIPMENT_DELIVERIES}
invoice = {i["shipment_id"]: i for i in INVOICES}

def shipment_document(sid):
    s, a, d, inv = shipment[sid], assign[sid], delivery[sid], invoice.get(sid)
    dr = driver[a["driver_id"]]
    return {"reference": s["shipment_reference"], "type": s["shipment_type"], "status": s["status"],
            "origin": site[s["site_id"]], "carrier": carrier[s["carrier_id"]],
            "vehicle": vehicle[a["vehicle_id"]]["plate_number"], "driver": f"{dr['first_name']} {dr['last_name']}",
            "lines": [{"product": product[i["product_id"]], "quantity": i["quantity"],
                       "price": i["price_per_unit"]} for i in lines[sid]],
            "delivery": {"to": customer.get(d["customer_id"]) or site.get(d["destination_site_id"]),
                         "at": d["delivered_at"], "condition": d["delivery_condition"]},
            "invoice": inv and {"number": inv["invoice_number"], "amount": inv["invoice_amount"],
                                "status": inv["invoice_status"], "payments": pays[inv["invoice_id"]]}}

best = max((s for s in SHIPMENTS if s["shipment_id"] in invoice), key=lambda s: s["shipment_value"])
with open("shipment.json", "w", encoding="utf-8") as f:
    json.dump(shipment_document(best["shipment_id"]), f, indent=2)
with open("shipment.json", encoding="utf-8") as f:
    doc = json.load(f)
print(doc["reference"], doc["origin"], "->", doc["delivery"]["to"], doc["invoice"]["status"])
assert abs(sum(l["quantity"] * l["price"] for l in doc["lines"]) - doc["invoice"]["amount"]) < 0.005
print(json.dumps(doc["lines"]))
```

Output:

```text
OIL-20240407-00065 Detroit Bulk Distribution Depot -> Clearwater Manufacturing Boston Paid
[{"product": "Transmission Fluid Dex III - 205L", "quantity": 46, "price": 1090.6}, {"product": "Gear Oil ISO 150 - 205L", "quantity": 38, "price": 1066.0}, {"product": "Transmission Fluid Dex III - 1L", "quantity": 29, "price": 5.71}]
```

### FULL-A13 · Data validation

Write `validate_shipment(s)` that returns a list of problems for one shipment: value or units not matching the lines,
a Closed shipment with no delivery time, an Open or Pending shipment with one, a status history whose last status is
not the current status, or a customer shipment delivered but not invoiced. Run it on all shipments and print the
problems counted by kind.

```python
from collections import Counter, defaultdict
from permian_full import INVOICES, SHIPMENT_DELIVERIES, SHIPMENT_ITEMS, SHIPMENT_STATUS_HISTORY, SHIPMENTS
value, units = defaultdict(float), defaultdict(int)
for i in SHIPMENT_ITEMS:
    value[i["shipment_id"]] += i["quantity"] * i["price_per_unit"]
    units[i["shipment_id"]] += i["quantity"]
delivery = {d["shipment_id"]: d for d in SHIPMENT_DELIVERIES}
last_status = {}
for h in sorted(SHIPMENT_STATUS_HISTORY, key=lambda h: h["changed_at"]):
    last_status[h["shipment_id"]] = h["to_status"]
invoiced = {i["shipment_id"] for i in INVOICES}

def validate_shipment(s):
    sid, d, problems = s["shipment_id"], delivery[s["shipment_id"]], []
    if abs(value[sid] - s["shipment_value"]) >= 0.005 or units[sid] != s["unit_count"]:
        problems.append("lines do not match")
    if s["status"] == "Closed" and d["delivered_at"] is None:
        problems.append("Closed but not delivered")
    if s["status"] != "Closed" and d["delivered_at"] is not None:
        problems.append("delivered but not Closed")
    if last_status[sid] != s["status"]:
        problems.append("history disagrees")
    if d["delivered_at"] and d["customer_id"] and sid not in invoiced:
        problems.append("not invoiced")
    return problems

problems = Counter(p for s in SHIPMENTS for p in validate_shipment(s))
print("shipments checked", len(SHIPMENTS), "problems", dict(problems))
```

Output:

```text
shipments checked 240 problems {}
```

### FULL-A14 · Pivot tables

Build a pivot as a dict of dicts: origin region (rows) × product line (columns) of value shipped. Print it as an
aligned table with row and column totals.

```python
from collections import defaultdict
from permian_full import PRODUCT_SPECS, SHIPMENT_ITEMS, SHIPMENTS, SITES
region = {s["site_id"]: s["region"] for s in SITES}
origin = {s["shipment_id"]: region[s["site_id"]] for s in SHIPMENTS}
line = {s["product_id"]: s["product_line"].split()[0] for s in PRODUCT_SPECS}
pivot = defaultdict(lambda: defaultdict(float))
for i in SHIPMENT_ITEMS:
    pivot[origin[i["shipment_id"]]][line[i["product_id"]]] += i["quantity"] * i["price_per_unit"]
cols = sorted({c for row in pivot.values() for c in row})
print(f"{'':6}" + "".join(f"{c:>13}" for c in cols) + f"{'Total':>13}")
for r in sorted(pivot, key=lambda r: -sum(pivot[r].values())):
    print(f"{r:6}" + "".join(f"{pivot[r][c]:>13,.0f}" for c in cols) + f"{sum(pivot[r].values()):>13,.0f}")
print(f"{'Total':6}" + "".join(f"{sum(pivot[r][c] for r in pivot):>13,.0f}" for c in cols)
      + f"{sum(sum(row.values()) for row in pivot.values()):>13,.0f}")
```

Output:

```text
         Compressor       Engine         Gear    Hydraulic Transmission      Turbine        Total
South       299,893      160,313      283,389      365,828      195,987      296,637    1,602,047
North       142,833      137,718      102,658      277,236      160,960      132,639      954,044
West         68,105      198,724      240,929      167,898      164,480       34,842      874,977
East         21,980      164,424      133,759       89,911       78,384       74,252      562,710
Total       532,811      661,178      760,734      900,872      599,812      538,371    3,993,778
```

### FULL-A15 · Time zones

`dispatched_at` is a naive UTC string and `recorded_at` an aware one. Make `dispatched_at` aware with
`.replace(tzinfo=timezone.utc)`, compute the recording lag in seconds and print the min, max and average lag, and the
shipments whose lag exceeded 60 seconds.

```python
from datetime import datetime, timezone
from permian_full import SHIPMENTS
lags = {}
for s in SHIPMENTS:
    dispatched = datetime.fromisoformat(s["dispatched_at"]).replace(tzinfo=timezone.utc)
    lags[s["shipment_reference"]] = (datetime.fromisoformat(s["recorded_at"]) - dispatched).total_seconds()
v = list(lags.values())
print(f"lag seconds min {min(v):.0f} max {max(v):.0f} avg {sum(v) / len(v):.1f}")
slow = sorted((r for r, s in lags.items() if s > 60), key=lags.get, reverse=True)
print(len(slow), "over 60 s:", [(r, int(lags[r])) for r in slow[:5]])
```

Output:

```text
lag seconds min 2 max 90 avg 40.9
64 over 60 s: [('OIL-20240111-00008', 90), ('OIL-20240217-00032', 90), ('OIL-20240416-00071', 90), ('OIL-20240529-00099', 90), ('OIL-20240703-00122', 90)]
```

## Expert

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

```python
import csv
from bisect import bisect_right
from collections import defaultdict
from datetime import datetime
from permian_full import (CARRIERS, CUSTOMERS, DRIVERS, INVOICE_PAYMENTS, INVOICES, PRODUCT_PRICE_HISTORY,
                          PRODUCT_SPECS, SHIPMENT_ASSIGNMENTS, SHIPMENT_DELIVERIES, SHIPMENT_ITEMS, SHIPMENTS,
                          SITE_DETAILS, SITES, VEHICLES)
TYPE = {"A": "Contract", "B": "Spot", "C": "Transfer"}

def shipment_facts():
    site = {s["site_id"]: s for s in SITES}
    kind = {d["site_id"]: d["site_type"] for d in SITE_DETAILS}
    carrier = {c["carrier_id"]: c["carrier_name"] for c in CARRIERS}
    assign = {a["shipment_id"]: a for a in SHIPMENT_ASSIGNMENTS}
    vehicle = {v["vehicle_id"]: v["vehicle_type"] for v in VEHICLES}
    driver = {d["driver_id"]: f"{d['first_name']} {d['last_name']}" for d in DRIVERS}
    customer = {c["customer_id"]: c["customer_name"] for c in CUSTOMERS}
    delivery = {d["shipment_id"]: d for d in SHIPMENT_DELIVERIES}
    pack = {s["product_id"]: s["pack_size_litres"] for s in PRODUCT_SPECS}
    dates, prices = defaultdict(list), defaultdict(list)
    for h in sorted(PRODUCT_PRICE_HISTORY, key=lambda h: h["effective_date"]):
        dates[h["product_id"]].append(h["effective_date"])
        prices[h["product_id"]].append(h["list_price_per_unit"])
    ship_date = {s["shipment_id"]: s["ship_date"] for s in SHIPMENTS}
    agg = defaultdict(lambda: [0, 0, 0.0, 0.0])
    for i in SHIPMENT_ITEMS:
        pid, a = i["product_id"], agg[i["shipment_id"]]
        lp = prices[pid][bisect_right(dates[pid], ship_date[i["shipment_id"]]) - 1]
        a[0] += 1
        a[1] += i["quantity"]
        a[2] += i["quantity"] * pack[pid]
        a[3] += i["quantity"] * lp
    paid = defaultdict(float)
    for p in INVOICE_PAYMENTS:
        paid[p["invoice_id"]] += p["amount"]
    inv = {i["shipment_id"]: (i["invoice_amount"], paid[i["invoice_id"]]) for i in INVOICES}
    rows = []
    for s in SHIPMENTS:
        sid, d, a = s["shipment_id"], delivery[s["shipment_id"]], assign[s["shipment_id"]]
        lines, containers, litres, list_value = agg[sid]
        transit = None
        if d["delivered_at"]:
            transit = (datetime.fromisoformat(d["delivered_at"])
                       - datetime.fromisoformat(s["dispatched_at"])).total_seconds() / 3600
        invoiced, cash = inv.get(sid, (0.0, 0.0))
        rows.append({"shipment_id": sid, "ship_date": s["ship_date"], "type": TYPE[s["shipment_type"]],
                     "status": s["status"], "origin": site[s["site_id"]]["site_name"],
                     "region": site[s["site_id"]]["region"], "site_type": kind[s["site_id"]],
                     "carrier": carrier[s["carrier_id"]], "vehicle_type": vehicle[a["vehicle_id"]],
                     "driver": driver[a["driver_id"]], "lines": lines, "containers": containers,
                     "litres": litres, "value": s["shipment_value"], "list_value": round(list_value, 2),
                     "customer": customer.get(d["customer_id"]),
                     "destination_site": d["destination_site_id"] and site[d["destination_site_id"]]["site_name"],
                     "transit_hours": transit, "condition": d["delivery_condition"],
                     "invoiced": invoiced, "paid": round(cash, 2)})
    return rows

rows = shipment_facts()
with open("shipment_facts.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
per = defaultdict(lambda: [0, 0.0, 0.0])
for r in rows:
    p = per[r["type"]]
    p[0] += 1
    p[1] += r["value"]
    p[2] += r["list_value"]
for t, (n, v, l) in sorted(per.items(), key=lambda kv: -kv[1][1]):
    print(f"{t:9} {n:>3} value {v:>13,.2f} list {l:>13,.2f} realization {100 * v / l:.2f}%")

assert len(rows) == 240
assert round(sum(r["value"] for r in rows), 2) == round(sum(s["shipment_value"] for s in SHIPMENTS), 2)
assert round(sum(r["list_value"] for r in rows), 2) == 3942950.97
assert round(sum(r["paid"] for r in rows), 2) == round(sum(p["amount"] for p in INVOICE_PAYMENTS), 2)
assert sum(r["customer"] is None for r in rows) == 61 and sum(r["transit_hours"] is not None for r in rows) == 204
print("all checks passed")
```

Output:

```text
Contract  124 value  2,136,427.54 list  2,103,515.19 realization 101.56%
Transfer   61 value  1,082,417.28 list  1,071,401.43 realization 101.03%
Spot       55 value    774,933.49 list    768,034.35 realization 100.90%
all checks passed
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

```python
from collections import defaultdict
from datetime import date
from decimal import Decimal
from permian_full import CUSTOMERS, INVOICE_PAYMENTS, INVOICES

def statement(as_of):
    paid, last = defaultdict(Decimal), {}
    for p in INVOICE_PAYMENTS:
        paid[p["invoice_id"]] += Decimal(str(p["amount"]))
        last[p["invoice_id"]] = max(last.get(p["invoice_id"], ""), p["payment_date"])
    by_customer = defaultdict(list)
    for i in INVOICES:
        by_customer[i["customer_id"]].append(i)
    rows = []
    for c in CUSTOMERS:
        invs = by_customer[c["customer_id"]]
        invoiced = sum((Decimal(str(i["invoice_amount"])) for i in invs), Decimal("0"))
        cash = sum((paid[i["invoice_id"]] for i in invs), Decimal("0"))
        open_invs = [i for i in invs if Decimal(str(i["invoice_amount"])) > paid[i["invoice_id"]]]
        over_90 = sum((Decimal(str(i["invoice_amount"])) - paid[i["invoice_id"]] for i in open_invs
                       if (as_of - date.fromisoformat(i["due_date"])).days > 90), Decimal("0"))
        rows.append({"customer": c["customer_name"], "industry": c["industry"], "credit_limit": c["credit_limit"],
                     "invoices": len(invs), "invoiced": invoiced, "paid": cash, "open_balance": invoiced - cash,
                     "over_90": over_90,
                     "oldest_open_due": min((i["due_date"] for i in open_invs), default=None),
                     "paid_late": sum(last.get(i["invoice_id"], "") > i["due_date"] for i in invs)})
    return rows

rows = statement(date(2024, 12, 31))
per = defaultdict(lambda: [0, Decimal("0"), Decimal("0")])
for r in rows:
    p = per[r["industry"]]
    p[0] += 1
    p[1] += r["open_balance"]
    p[2] += r["over_90"]
for ind, (n, o, o90) in sorted(per.items(), key=lambda kv: -kv[1][1]):
    print(f"{ind:14} {n:>2} open {o:>10,} over 90 {o90:>10,} {100 * o90 / o if o else 0:5.1f}%")

assert len(rows) == 80
assert sum(r["open_balance"] for r in rows) == Decimal("150791.75")
assert sum(r["over_90"] for r in rows if r["industry"] == "Mining") == Decimal("33128.90")
assert sum(r["paid_late"] for r in rows) == 64
assert sum(r["invoices"] == 0 for r in rows) == 9
print("all checks passed")
```

Output:

```text
Agriculture    13 open  46,090.59 over 90  46,090.59 100.0%
Mining         13 open  36,920.93 over 90  33,128.90  89.7%
Transportation 14 open  33,916.49 over 90  33,916.49 100.0%
Manufacturing  26 open  31,629.32 over 90  18,936.60  59.9%
Construction   14 open   2,234.42 over 90      38.76   1.7%
all checks passed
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

```python
from collections import Counter, defaultdict
from datetime import datetime
from permian_full import CARRIERS, SHIPMENT_ASSIGNMENTS, SHIPMENT_DELIVERIES, SHIPMENTS, VEHICLES

def scorecard():
    delivery = {d["shipment_id"]: d for d in SHIPMENT_DELIVERIES}
    assign = {a["shipment_id"]: a for a in SHIPMENT_ASSIGNMENTS}
    capacity = {v["vehicle_id"]: v["capacity_containers"] for v in VEHICLES}
    fleet = Counter(v["carrier_id"] for v in VEHICLES)
    name = {c["carrier_id"]: c["carrier_name"] for c in CARRIERS}
    acc = defaultdict(lambda: {"n": 0, "value": 0.0, "transit": [], "damaged": 0, "fill": [], "drivers": set(),
                               "vehicles": set()})
    for s in SHIPMENTS:
        a, d, x = assign[s["shipment_id"]], delivery[s["shipment_id"]], acc[s["carrier_id"]]
        x["n"] += 1
        x["value"] += s["shipment_value"]
        if d["delivered_at"]:
            x["transit"].append((datetime.fromisoformat(d["delivered_at"])
                                 - datetime.fromisoformat(s["dispatched_at"])).total_seconds() / 3600)
            x["damaged"] += d["delivery_condition"] == "Minor damage"
        x["fill"].append(100 * s["unit_count"] / capacity[a["vehicle_id"]])
        x["drivers"].add(a["driver_id"])
        x["vehicles"].add(a["vehicle_id"])
    cards = []
    for cid, x in acc.items():
        transit = sum(x["transit"]) / len(x["transit"]) if x["transit"] else None
        damage = 100 * x["damaged"] / len(x["transit"]) if x["transit"] else None
        fill = sum(x["fill"]) / len(x["fill"])
        cards.append({"carrier": name[cid], "shipments": x["n"], "value": round(x["value"], 2),
                      "avg_transit_hours": transit, "damage_pct": damage, "fill_pct": fill,
                      "drivers_used": len(x["drivers"]), "vehicles_used": len(x["vehicles"]),
                      "fleet_size": fleet[cid],
                      "score": fill - 2 * (transit or 0) / 10 - 5 * (damage or 0)})
    return cards

cards = scorecard()
for c in sorted(cards, key=lambda c: (-c["score"], c["carrier"]))[:10]:
    transit = "-" if c["avg_transit_hours"] is None else f"{c['avg_transit_hours']:.1f} h"
    print(f"{c['carrier']:32} {c['shipments']:>2} fill {c['fill_pct']:5.1f}% transit {transit:>7} "
          f"damage {c['damage_pct'] or 0:4.1f}% score {c['score']:.2f}")

assert len(cards) == 47 and sum(c["shipments"] for c in cards) == 240
best = max(cards, key=lambda c: c["score"])
assert best["carrier"] == "Juniper Hill Bulk Transport" and round(best["score"], 2) == 70.93
assert sum(c["fleet_size"] for c in cards) == 141
print("all checks passed")
```

Output:

```text
Juniper Hill Bulk Transport       5 fill  82.3% transit  57.0 h damage  0.0% score 70.93
Prairie Creek Bulk Transport      4 fill  83.8% transit  82.3 h damage  0.0% score 67.28
Elm Grove Industrial Freight      2 fill  67.9% transit  17.0 h damage  0.0% score 64.52
Redwood Industrial Freight        6 fill  73.5% transit  46.6 h damage  0.0% score 64.15
Aspen Crest Industrial Freight    5 fill  72.3% transit  42.2 h damage  0.0% score 63.89
Summit Ridge Bulk Transport       5 fill  78.0% transit  73.0 h damage  0.0% score 63.40
Birch Hollow Bulk Transport       8 fill  72.0% transit  48.0 h damage  0.0% score 62.38
Aspen Crest Bulk Transport        3 fill  73.6% transit  62.3 h damage  0.0% score 61.14
Clearwater Industrial Freight     4 fill  71.5% transit  53.0 h damage  0.0% score 60.86
Laurel Creek Industrial Freight   3 fill  66.4% transit  34.0 h damage  0.0% score 59.59
all checks passed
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

```python
from collections import Counter, defaultdict
from permian_full import SAFETY_INCIDENTS, SHIPMENT_DELIVERIES, SHIPMENTS, SITE_DETAILS, SITE_INVENTORY, SITES

def flag(site):
    if site["on_hand"] > site["capacity"]:
        return "Over capacity"
    if site["incidents"] >= 2:
        return "Safety review"
    return "OK"

def site_360():
    detail = {d["site_id"]: d for d in SITE_DETAILS}
    out_n, out_v = Counter(), defaultdict(float)
    for s in SHIPMENTS:
        out_n[s["site_id"]] += 1
        out_v[s["site_id"]] += s["shipment_value"]
    transfers_in = Counter(d["destination_site_id"] for d in SHIPMENT_DELIVERIES
                           if d["destination_site_id"] and d["delivered_at"])
    on_hand = Counter()
    for r in SITE_INVENTORY:
        on_hand[r["site_id"]] += r["quantity_containers"]
    incidents = Counter(i["site_id"] for i in SAFETY_INCIDENTS)
    lost = Counter()
    for i in SAFETY_INCIDENTS:
        lost[i["site_id"]] += i["lost_work_days"]
    rows = []
    for s in SITES:
        sid, d = s["site_id"], detail[s["site_id"]]
        row = {"site": s["site_name"], "region": s["region"], "site_type": d["site_type"],
               "shipments_out": out_n[sid], "value_out": round(out_v[sid], 2), "transfers_in": transfers_in[sid],
               "on_hand": on_hand[sid], "capacity": d["storage_capacity_containers"],
               "fill_pct": 100 * on_hand[sid] / d["storage_capacity_containers"],
               "incidents": incidents[sid], "lost_days": lost[sid]}
        row["flag"] = flag(row)
        rows.append(row)
    return rows

sites = site_360()
flagged = [s for s in sites if s["flag"] != "OK"]
for s in sorted(flagged, key=lambda s: (s["flag"] != "Over capacity", -s["fill_pct"])):
    print(f"{s['site']:36} {s['flag']:13} fill {s['fill_pct']:6.1f}% incidents {s['incidents']}")

assert len(sites) == 50 and sum(s["shipments_out"] for s in sites) == 240
assert sum(s["flag"] == "Over capacity" for s in sites) == 17
assert sum(s["transfers_in"] for s in sites) == 50 and sum(s["incidents"] for s in sites) == 40
assert flag({"on_hand": 10, "capacity": 5, "incidents": 3}) == "Over capacity"
assert flag({"on_hand": 1, "capacity": 5, "incidents": 2}) == "Safety review"
print("all checks passed")
```

Output:

```text
Detroit Bulk Distribution Depot      Over capacity fill  238.5% incidents 1
Tulsa Bulk Distribution Depot        Over capacity fill  235.8% incidents 0
Dallas Bulk Distribution Depot       Over capacity fill  224.9% incidents 1
Richmond Bulk Distribution Depot     Over capacity fill  203.9% incidents 2
Boise Bulk Distribution Depot        Over capacity fill  189.7% incidents 0
Phoenix Bulk Distribution Depot      Over capacity fill  178.2% incidents 1
Portland Bulk Distribution Depot     Over capacity fill  163.1% incidents 1
Austin Bulk Distribution Depot       Over capacity fill  156.7% incidents 1
Raleigh Bulk Distribution Depot      Over capacity fill  153.4% incidents 1
Denver Bulk Distribution Depot       Over capacity fill  144.7% incidents 1
Wichita Bulk Distribution Depot      Over capacity fill  138.5% incidents 2
Columbus Bulk Distribution Depot     Over capacity fill  131.0% incidents 2
Nashville Bulk Distribution Depot    Over capacity fill  120.0% incidents 1
Seattle Bulk Distribution Depot      Over capacity fill  120.0% incidents 1
Pittsburgh Lubricants Terminal       Over capacity fill  119.5% incidents 0
Chicago Bulk Distribution Depot      Over capacity fill  107.6% incidents 0
Charlotte Bulk Distribution Depot    Over capacity fill  104.2% incidents 3
Chicago Lubricants Terminal          Safety review fill   95.9% incidents 2
Pittsburgh Bulk Distribution Depot   Safety review fill   92.1% incidents 3
Columbus Lubricants Terminal         Safety review fill   38.1% incidents 2
all checks passed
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

```python
from bisect import bisect_right
from collections import defaultdict
from permian_full import PRODUCT_PRICE_HISTORY, PRODUCT_SPECS, SHIPMENT_ITEMS, SHIPMENTS

def realization():
    dates, prices = defaultdict(list), defaultdict(list)
    for h in sorted(PRODUCT_PRICE_HISTORY, key=lambda h: h["effective_date"]):
        dates[h["product_id"]].append(h["effective_date"])
        prices[h["product_id"]].append(h["list_price_per_unit"])
    ship_date = {s["shipment_id"]: s["ship_date"] for s in SHIPMENTS}
    line = {s["product_id"]: s["product_line"] for s in PRODUCT_SPECS}
    acc = defaultdict(lambda: defaultdict(lambda: [0.0, 0.0]))
    for i in SHIPMENT_ITEMS:
        pid, day = i["product_id"], ship_date[i["shipment_id"]]
        lp = prices[pid][bisect_right(dates[pid], day) - 1]
        cell = acc[line[pid]][day[:7]]
        cell[0] += i["quantity"] * i["price_per_unit"]
        cell[1] += i["quantity"] * lp
    return {ln: {m: tuple(v) for m, v in months.items()} for ln, months in acc.items()}

def worst_month(report):
    return {ln: min(((m, c, l) for m, (c, l) in months.items()), key=lambda x: (x[1] / x[2], x[0]))
            for ln, months in report.items()}

report = realization()
worst = worst_month(report)
for ln, (m, c, l) in sorted(worst.items(), key=lambda kv: kv[1][1] / kv[1][2]):
    print(f"{ln:18} {m} charged {c:>11,.2f} list {l:>11,.2f} variance {c - l:>10,.2f} {100 * c / l:6.2f}%")

total = sum(i["quantity"] * i["price_per_unit"] for i in SHIPMENT_ITEMS)
assert len(report) == 6
assert round(sum(c for months in report.values() for c, _ in months.values()), 2) == round(total, 2)
assert worst["Gear Oil"][0] == "2024-11" and round(100 * worst["Gear Oil"][1] / worst["Gear Oil"][2], 2) == 95.20
print("all checks passed")
```

Output:

```text
Gear Oil           2024-11 charged  114,740.52 list  120,532.00 variance  -5,791.48  95.20%
Transmission Fluid 2024-10 charged    8,615.60 list    9,044.00 variance    -428.40  95.26%
Turbine Oil        2024-10 charged   53,386.10 list   55,883.00 variance  -2,496.90  95.53%
Compressor Oil     2024-12 charged    1,230.92 list    1,283.40 variance     -52.48  95.91%
Hydraulic Oil      2024-11 charged   18,538.06 list   19,239.60 variance    -701.54  96.35%
Engine Oil         2024-12 charged   26,976.78 list   27,614.40 variance    -637.62  97.69%
all checks passed
```
