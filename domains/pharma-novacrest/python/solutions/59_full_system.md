# 59 · Full Source System (all 17 tables) — instructor solutions

[Instructor index](README.md) · [Student questions](../questions/59_full_system.md) · Source: [59_full_system.py](59_full_system.py)

Reference answers only: any answer that produces the same result is acceptable. Output shown is from an actual run against `novacrest_full.py`.

## Beginner

### FULL-B01 · Exploring the tables

Import the module and print every table name with its row count, largest first, and the total. Use
`vars(novacrest_full)` and keep only the upper-case names that hold a list.

```python
import novacrest_full
tables = {n: rows for n, rows in vars(novacrest_full).items() if n.isupper() and isinstance(rows, list)}
for name, rows in sorted(tables.items(), key=lambda kv: -len(kv[1])):
    print(f"{name:22} {len(rows):>5}")
print("total", sum(len(r) for r in tables.values()))
```

Output:

```text
TEMPERATURE_LOGS        2600
QUALITY_TESTS            895
BATCH_STATUS_HISTORY     672
SALES_ORDER_LINES        561
INVENTORY                408
SALES_ORDERS             299
BATCHES                  240
EMPLOYEES                205
BATCH_RELEASES           204
CUSTOMERS                 80
SUPPLIERS                 50
PRODUCTS                  50
WAREHOUSES                50
PRODUCT_FORMULATIONS      50
PRODUCT_DETAILS           50
ACTIVE_INGREDIENTS        25
RECALLS                    4
total 6443
```

### FULL-B02 · Lookups by key

Build `product_by_code` from PRODUCTS, `formulation` from PRODUCT_FORMULATIONS (product_id -> row) and `ingredient`
from ACTIVE_INGREDIENTS (ingredient_id -> row). Print the name, ingredient, strength and therapeutic class of
`PH-00001`, `PH-00020` and `PH-00050`.

```python
from novacrest_full import ACTIVE_INGREDIENTS, PRODUCT_FORMULATIONS, PRODUCTS
product_by_code = {p["product_code"]: p for p in PRODUCTS}
formulation = {f["product_id"]: f for f in PRODUCT_FORMULATIONS}
ingredient = {i["ingredient_id"]: i for i in ACTIVE_INGREDIENTS}
for code in ("PH-00001", "PH-00020", "PH-00050"):
    p = product_by_code[code]
    f = formulation[p["product_id"]]
    i = ingredient[f["ingredient_id"]]
    print(code, p["product_name"], "|", i["ingredient_name"], f["strength_value"], f["strength_unit"], "|",
          i["therapeutic_class"])
```

Output:

```text
PH-00001 Acetaminophen 325mg tablet - 30 count | Acetaminophen 325.0 mg | Analgesic
PH-00020 Melatonin 3mg tablet - 30 count | Melatonin 3.0 mg | Supplement
PH-00050 Pravastatin 40mg tablet - 30 count | Pravastatin 40.0 mg | Statin
```

### FULL-B03 · Counting

Count BATCHES per `status` with `collections.Counter`, then per (`status`, `batch_type`).

```python
from collections import Counter
from novacrest_full import BATCHES
print(Counter(b["status"] for b in BATCHES).most_common())
for key, n in sorted(Counter((b["status"], b["batch_type"]) for b in BATCHES).items()):
    print(*key, n)
```

Output:

```text
[('Closed', 204), ('Open', 24), ('Pending', 12)]
Closed A 145
Closed B 59
Open A 17
Open B 7
Pending A 7
Pending B 5
```

### FULL-B04 · Code lookups

Translate `batch_type` with `RUN = {"A": "Scheduled", "B": "Contract"}` and print per run type the
batches, packs and cost. Use `RUN.get(code, code)` so an unknown code still prints.

```python
from collections import defaultdict
from novacrest_full import BATCHES
RUN = {"A": "Scheduled", "B": "Contract"}
tot = defaultdict(lambda: [0, 0, 0.0])
for b in BATCHES:
    t = tot[RUN.get(b["batch_type"], b["batch_type"])]
    t[0] += 1
    t[1] += b["pack_count"]
    t[2] += b["batch_cost"]
for name, (n, packs, cost) in sorted(tot.items()):
    print(f"{name:9} {n:>3} batches {packs:>7,} packs {cost:>11,.2f}")
```

Output:

```text
Contract   71 batches  60,960 packs  269,136.00
Scheduled 169 batches 146,400 packs  687,528.00
```

### FULL-B05 · Dates

Count the BATCH_RELEASES per month of `release_date`, printed as `January 2024`, ... (`strftime("%B %Y")`).

```python
from collections import Counter
from datetime import date
from novacrest_full import BATCH_RELEASES
months = Counter(r["release_date"][:7] for r in BATCH_RELEASES)
for m in sorted(months):
    print(f"{date.fromisoformat(m + '-01'):%B %Y}: {months[m]}")
```

Output:

```text
January 2024: 16
February 2024: 19
March 2024: 21
April 2024: 19
May 2024: 19
June 2024: 19
July 2024: 23
August 2024: 20
September 2024: 19
October 2024: 21
November 2024: 8
```

### FULL-B06 · Sets

From ACTIVE_INGREDIENTS build two sets of therapeutic classes: those with a prescription ingredient and those with
an over-the-counter one. Print both, their intersection and the classes that are only OTC.

```python
from novacrest_full import ACTIVE_INGREDIENTS
rx = {i["therapeutic_class"] for i in ACTIVE_INGREDIENTS if i["requires_prescription"]}
otc = {i["therapeutic_class"] for i in ACTIVE_INGREDIENTS if not i["requires_prescription"]}
print("Rx:", sorted(rx))
print("OTC:", sorted(otc))
print("both:", sorted(rx & otc), "OTC only:", sorted(otc - rx))
```

Output:

```text
Rx: ['Antidepressant', 'Antidiabetic', 'Antihypertensive', 'Respiratory', 'Statin', 'Thyroid']
OTC: ['Acid Reducer', 'Analgesic', 'Antihistamine', 'Supplement']
both: [] OTC only: ['Acid Reducer', 'Analgesic', 'Antihistamine', 'Supplement']
```

### FULL-B07 · Grouping

Count EMPLOYEES per `job_title` and, within each title, per `employment_status`. Print one line per title.

```python
from collections import Counter, defaultdict
from novacrest_full import EMPLOYEES
by_title = defaultdict(Counter)
for e in EMPLOYEES:
    by_title[e["job_title"]][e["employment_status"]] += 1
for title, c in sorted(by_title.items()):
    print(f"{title:22} {sum(c.values()):>3}  {dict(c)}")
```

Output:

```text
Inventory Controller    34  {'Active': 30, 'Terminated': 4}
QA Analyst              63  {'Active': 61, 'Terminated': 2}
QA Manager              32  {'Active': 29, 'Terminated': 2, 'OnLeave': 1}
Site Director           50  {'Active': 50}
Warehouse Associate     26  {'Active': 24, 'OnLeave': 2}
```

### FULL-B08 · Booleans

From TEMPERATURE_LOGS: readings, excursions (`sum()` of the booleans) and the share in percent, then check the flag:
count readings whose flag disagrees with the 15-25 °C rule.

```python
from novacrest_full import TEMPERATURE_LOGS
excursions = sum(t["is_excursion"] for t in TEMPERATURE_LOGS)
print(len(TEMPERATURE_LOGS), "readings", excursions, f"excursions ({100 * excursions / len(TEMPERATURE_LOGS):.2f}%)")
wrong = sum(t["is_excursion"] != (not 15 <= t["temperature_c"] <= 25) for t in TEMPERATURE_LOGS)
print("flag disagrees with the rule:", wrong)
```

Output:

```text
2600 readings 41 excursions (1.58%)
flag disagrees with the rule: 0
```

### FULL-B09 · Text output

For QUALITY_TESTS print one line per `test_type`: tests, passes, failures and a bar with one `#` per 10 tests and
one `!` per failure.

```python
from collections import Counter
from novacrest_full import QUALITY_TESTS
tests = Counter(q["test_type"] for q in QUALITY_TESTS)
fails = Counter(q["test_type"] for q in QUALITY_TESTS if q["test_result"] == "Fail")
for t in sorted(tests):
    print(f"{t:20} {tests[t]:>3} pass {tests[t] - fails[t]:>3} fail {fails[t]}  {'#' * (tests[t] // 10)}{'!' * fails[t]}")
```

Output:

```text
Assay                237 pass 237 fail 0  #######################
Content Uniformity   220 pass 216 fail 4  ######################!!!!
Dissolution          228 pass 227 fail 1  ######################!
Microbial Limits     210 pass 210 fail 0  #####################
```

### FULL-B10 · Joining two tables

Total `batch_cost` per supplier region: join BATCHES to SUPPLIERS through a dict and print regions by cost.

```python
from collections import defaultdict
from novacrest_full import BATCHES, SUPPLIERS
region = {s["supplier_id"]: s["region"] for s in SUPPLIERS}
cost = defaultdict(float)
for b in BATCHES:
    cost[region[b["supplier_id"]]] += b["batch_cost"]
for r in sorted(cost, key=cost.get, reverse=True):
    print(f"{r:6} {cost[r]:>11,.2f}")
```

Output:

```text
South   385,344.00
West    229,104.00
North   203,904.00
East    138,312.00
```

### FULL-B11 · Reading records

Print the RECALLS register: date, class, status, reason and the `batch_code` (through BATCHES), oldest first.

```python
from novacrest_full import BATCHES, RECALLS
code = {b["batch_id"]: b["batch_code"] for b in BATCHES}
for r in sorted(RECALLS, key=lambda r: r["recall_date"]):
    print(r["recall_date"], f"Class {r['recall_class']:3}", f"{r['recall_status']:9}", code[r["batch_id"]], "-",
          r["reason"])
```

Output:

```text
2024-10-21 Class III Ongoing   PHA-20240821-00154 - Out-of-specification stability result
2024-11-04 Class III Completed PHA-20240904-00163 - Foreign particulate complaint
2024-12-02 Class II  Completed PHA-20240517-00091 - Label misprint on carton
2024-12-30 Class II  Ongoing   PHA-20241004-00183 - Seal integrity defect
```

### FULL-B12 · Strings

`batch_code` looks like `PHA-20240821-00154`. Check that its date part is the `manufacture_date` and its number the
`batch_id`; check also that every `order_reference` in SALES_ORDERS starts with `SO-` and is unique. Print the
mismatches.

```python
from novacrest_full import BATCHES, SALES_ORDERS
bad = sum(b["batch_code"].split("-")[1] != b["manufacture_date"].replace("-", "")
          or int(b["batch_code"].split("-")[2]) != b["batch_id"] for b in BATCHES)
refs = [o["order_reference"] for o in SALES_ORDERS]
print("batch code mismatches:", bad)
print("references not starting SO-:", sum(not r.startswith("SO-") for r in refs), "duplicates:",
      len(refs) - len(set(refs)), "example:", refs[0])
```

Output:

```text
batch code mismatches: 0
references not starting SO-: 0 duplicates: 0 example: SO-2025-00001
```

### FULL-B13 · Filtering

List the WAREHOUSES with a capacity of at least 55,000 packs, largest first, and count them.

```python
from novacrest_full import WAREHOUSES
big = sorted((w for w in WAREHOUSES if w["capacity"] >= 55000), key=lambda w: (-w["capacity"], w["warehouse_name"]))
for w in big:
    print(f"{w['warehouse_code']} {w['warehouse_name']:36} {w['capacity']:>6,}")
print(len(big), "warehouses")
```

Output:

```text
PW-0050 Pittsburgh Regional Medicine Depot   60,000
PW-0004 Boston Pharma Distribution           59,000
PW-0002 Dallas Pharma Distribution           58,000
PW-0023 Sacramento Pharma Distribution       58,000
PW-0024 Baltimore Pharma Distribution        57,000
PW-0040 Tampa Regional Medicine Depot        57,000
PW-0007 Phoenix Pharma Distribution          56,000
PW-0045 Tulsa Regional Medicine Depot        56,000
PW-0006 Denver Pharma Distribution           55,000
9 warehouses
```

### FULL-B14 · Counting distinct values

Per `customer_type` in CUSTOMERS: customers and the number of distinct states (a set per type).

```python
from collections import defaultdict
from novacrest_full import CUSTOMERS
states = defaultdict(set)
n = defaultdict(int)
for c in CUSTOMERS:
    n[c["customer_type"]] += 1
    states[c["customer_type"]].add(c["state"])
for t in sorted(n):
    print(f"{t:11} {n[t]} customers in {len(states[t])} states")
```

Output:

```text
Clinic      20 customers in 19 states
Hospital    20 customers in 18 states
Pharmacy    20 customers in 18 states
Wholesaler  20 customers in 18 states
```

### FULL-B15 · One-to-one joins

PRODUCT_DETAILS has one row per product. Print per `shelf_life_months`: products and their average `standard_cost`
(join to PRODUCTS).

```python
from collections import defaultdict
from novacrest_full import PRODUCT_DETAILS, PRODUCTS
cost = {p["product_id"]: p["standard_cost"] for p in PRODUCTS}
by_life = defaultdict(list)
for d in PRODUCT_DETAILS:
    by_life[d["shelf_life_months"]].append(cost[d["product_id"]])
for months, costs in sorted(by_life.items()):
    print(f"{months} months: {len(costs)} products, avg cost {sum(costs) / len(costs):.2f}")
```

Output:

```text
24 months: 26 products, avg cost 4.83
36 months: 24 products, avg cost 4.54
```

## Intermediate

### FULL-I01 · Reconciling

Check that every batch's `batch_cost` equals `pack_count` × the product's `standard_cost` (to the cent). Print the
batches checked and the mismatches.

```python
from novacrest_full import BATCHES, PRODUCTS
cost = {p["product_id"]: p["standard_cost"] for p in PRODUCTS}
bad = [b for b in BATCHES if abs(b["batch_cost"] - b["pack_count"] * cost[b["product_id"]]) >= 0.005]
print("checked", len(BATCHES), "mismatches", len(bad))
```

Output:

```text
checked 240 mismatches 0
```

### FULL-I02 · Joining through indexes

Per `customer_type`: Shipped orders, lines, packs and value (`quantity_packs * unit_price`). Index SALES_ORDERS and
CUSTOMERS by id and make one pass over SALES_ORDER_LINES.

```python
from collections import defaultdict
from novacrest_full import CUSTOMERS, SALES_ORDER_LINES, SALES_ORDERS
ctype = {c["customer_id"]: c["customer_type"] for c in CUSTOMERS}
order = {o["sales_order_id"]: o for o in SALES_ORDERS}
orders, lines, packs, value = defaultdict(set), defaultdict(int), defaultdict(int), defaultdict(float)
for l in SALES_ORDER_LINES:
    o = order[l["sales_order_id"]]
    if o["order_status"] == "Shipped":
        t = ctype[o["customer_id"]]
        orders[t].add(o["sales_order_id"])
        lines[t] += 1
        packs[t] += l["quantity_packs"]
        value[t] += l["quantity_packs"] * l["unit_price"]
for t in sorted(value, key=value.get, reverse=True):
    print(f"{t:11} orders {len(orders[t]):>3} lines {lines[t]:>3} packs {packs[t]:>5,} value {value[t]:>10,.2f}")
```

Output:

```text
Pharmacy    orders  61 lines 120 packs 5,746 value  43,222.21
Wholesaler  orders  62 lines 111 packs 5,479 value  42,019.10
Clinic      orders  63 lines 123 packs 5,132 value  40,774.03
Hospital    orders  60 lines 113 packs 5,137 value  37,563.87
```

### FULL-I03 · Set differences

Which batches have no QA release? Use a set of released batch ids and count the others per `status`.

```python
from collections import Counter
from novacrest_full import BATCH_RELEASES, BATCHES
released = {r["batch_id"] for r in BATCH_RELEASES}
print(Counter(b["status"] for b in BATCHES if b["batch_id"] not in released))
print("Closed batches without release:", sum(b["status"] == "Closed" and b["batch_id"] not in released for b in BATCHES))
```

Output:

```text
Counter({'Open': 24, 'Pending': 12})
Closed batches without release: 0
```

### FULL-I04 · Conditional expressions

List the failed QUALITY_TESTS with batch code, product name, test type, result, limits and how far outside the limits
the result is, largest first.

```python
from novacrest_full import BATCHES, PRODUCTS, QUALITY_TESTS
batch = {b["batch_id"]: b for b in BATCHES}
name = {p["product_id"]: p["product_name"] for p in PRODUCTS}
rows = []
for q in QUALITY_TESTS:
    if q["test_result"] == "Fail":
        out = q["result_value"] - q["upper_limit"] if q["result_value"] > q["upper_limit"] \
            else q["lower_limit"] - q["result_value"]
        rows.append((out, q))
for out, q in sorted(rows, key=lambda x: -x[0]):
    b = batch[q["batch_id"]]
    print(b["batch_code"], name[b["product_id"]][:24], q["test_type"], q["result_value"],
          f"[{q['lower_limit']}, {q['upper_limit']}] out by {out:.2f}")
```

Output:

```text
PHA-20241124-00216 Vitamin C 500mg tablet - Content Uniformity 18.45 [0.0, 15.0] out by 3.45
PHA-20241116-00211 Famotidine 10mg tablet - Content Uniformity 17.92 [0.0, 15.0] out by 2.92
PHA-20241119-00213 Vitamin D3 1000IU tablet Dissolution 77.83 [80.0, 100.0] out by 2.17
PHA-20241201-00221 Metformin 500mg tablet - Content Uniformity 17.04 [0.0, 15.0] out by 2.04
PHA-20241118-00212 Famotidine 20mg tablet - Content Uniformity 16.78 [0.0, 15.0] out by 1.78
```

### FULL-I05 · Date differences

For released batches: per run type, the average, shortest and longest days from `manufacture_date` to
`release_date` (`date.fromisoformat`, then subtract).

```python
from collections import defaultdict
from datetime import date
from novacrest_full import BATCH_RELEASES, BATCHES
batch = {b["batch_id"]: b for b in BATCHES}
days = defaultdict(list)
for r in BATCH_RELEASES:
    b = batch[r["batch_id"]]
    days[b["batch_type"]].append((date.fromisoformat(r["release_date"]) - date.fromisoformat(b["manufacture_date"])).days)
for t, d in sorted(days.items()):
    print(f"{t}: {len(d)} batches avg {sum(d) / len(d):.1f} days, min {min(d)}, max {max(d)}")
```

Output:

```text
A: 145 batches avg 7.6 days, min 4, max 12
B: 59 batches avg 7.7 days, min 4, max 12
```

### FULL-I06 · Chains of lookups

Per therapeutic class: packs on hand and their value at standard cost. Follow INVENTORY → BATCHES →
PRODUCT_FORMULATIONS → ACTIVE_INGREDIENTS with one dict per step.

```python
from collections import defaultdict
from novacrest_full import ACTIVE_INGREDIENTS, BATCHES, INVENTORY, PRODUCT_FORMULATIONS, PRODUCTS
product_of = {b["batch_id"]: b["product_id"] for b in BATCHES}
ingredient_of = {f["product_id"]: f["ingredient_id"] for f in PRODUCT_FORMULATIONS}
klass = {i["ingredient_id"]: i["therapeutic_class"] for i in ACTIVE_INGREDIENTS}
cost = {p["product_id"]: p["standard_cost"] for p in PRODUCTS}
packs, value = defaultdict(int), defaultdict(float)
for i in INVENTORY:
    pid = product_of[i["batch_id"]]
    k = klass[ingredient_of[pid]]
    packs[k] += i["quantity_on_hand"]
    value[k] += i["quantity_on_hand"] * cost[pid]
for k in sorted(value, key=value.get, reverse=True):
    print(f"{k:16} {packs[k]:>6,} packs {value[k]:>10,.2f}")
```

Output:

```text
Acid Reducer      9,308 packs  68,822.10
Supplement       19,904 packs  61,171.20
Antidepressant    9,107 packs  47,810.10
Statin            7,497 packs  43,435.50
Analgesic        11,852 packs  40,678.80
Respiratory       5,743 packs  39,746.40
Antihypertensive 10,563 packs  32,052.00
Antihistamine     5,356 packs  29,992.20
Thyroid           4,019 packs  26,409.30
Antidiabetic      3,786 packs  11,555.10
```

### FULL-I07 · Pivot with two keys

Pivot the Shipped order value by customer type (rows) and Rx / OTC (columns) into a dict of dicts and print it with
the Rx share.

```python
from collections import defaultdict
from novacrest_full import (ACTIVE_INGREDIENTS, BATCHES, CUSTOMERS, PRODUCT_FORMULATIONS, SALES_ORDER_LINES,
                            SALES_ORDERS)
rx = {i["ingredient_id"]: i["requires_prescription"] for i in ACTIVE_INGREDIENTS}
product_rx = {f["product_id"]: rx[f["ingredient_id"]] for f in PRODUCT_FORMULATIONS}
batch_rx = {b["batch_id"]: product_rx[b["product_id"]] for b in BATCHES}
ctype = {c["customer_id"]: c["customer_type"] for c in CUSTOMERS}
order = {o["sales_order_id"]: o for o in SALES_ORDERS}
pivot = defaultdict(lambda: {"Rx": 0.0, "OTC": 0.0})
for l in SALES_ORDER_LINES:
    o = order[l["sales_order_id"]]
    if o["order_status"] == "Shipped":
        pivot[ctype[o["customer_id"]]]["Rx" if batch_rx[l["batch_id"]] else "OTC"] += l["quantity_packs"] * l["unit_price"]
for t, v in sorted(pivot.items(), key=lambda kv: -kv[1]["Rx"] / (kv[1]["Rx"] + kv[1]["OTC"])):
    print(f"{t:11} Rx {v['Rx']:>9,.2f} OTC {v['OTC']:>9,.2f} Rx share {100 * v['Rx'] / (v['Rx'] + v['OTC']):.1f}%")
```

Output:

```text
Hospital    Rx 22,371.83 OTC 15,192.04 Rx share 59.6%
Clinic      Rx 23,065.70 OTC 17,708.33 Rx share 56.6%
Wholesaler  Rx 19,740.89 OTC 22,278.21 Rx share 47.0%
Pharmacy    Rx 17,870.64 OTC 25,351.57 Rx share 41.3%
```

### FULL-I08 · Ratios

Per warehouse: packs on hand, capacity and fill in percent. Print the five fullest and the average fill.

```python
from collections import Counter
from novacrest_full import INVENTORY, WAREHOUSES
on_hand = Counter()
for i in INVENTORY:
    on_hand[i["warehouse_id"]] += i["quantity_on_hand"]
fill = {w["warehouse_name"]: 100 * on_hand[w["warehouse_id"]] / w["capacity"] for w in WAREHOUSES}
for name in sorted(fill, key=fill.get, reverse=True)[:5]:
    print(f"{name:36} {fill[name]:5.2f}%")
print(f"average fill {sum(fill.values()) / len(fill):.2f}%")
```

Output:

```text
Charlotte Regional Medicine Depot    10.90%
Wichita Pharma Distribution          10.40%
Detroit Regional Medicine Depot       9.18%
Madison Pharma Distribution           8.99%
Madison Regional Medicine Depot       8.32%
average fill 4.82%
```

### FULL-I09 · Grouping with conditions

List the warehouses with two or more temperature excursions: excursions, lowest and highest temperature and the date
of the last excursion.

```python
from collections import defaultdict
from novacrest_full import TEMPERATURE_LOGS, WAREHOUSES
name = {w["warehouse_id"]: w["warehouse_name"] for w in WAREHOUSES}
logs = defaultdict(list)
for t in TEMPERATURE_LOGS:
    logs[t["warehouse_id"]].append(t)
rows = []
for wid, ts in logs.items():
    exc = [t for t in ts if t["is_excursion"]]
    if len(exc) >= 2:
        temps = [t["temperature_c"] for t in ts]
        rows.append((len(exc), name[wid], min(temps), max(temps), max(t["reading_at"] for t in exc)[:10]))
for n, w, lo, hi, last in sorted(rows, key=lambda r: (-r[0], r[1])):
    print(f"{w:36} {n} excursions  {lo}..{hi} C  last {last}")
```

Output:

```text
Austin Pharma Distribution           3 excursions  11.6..26.1 C  last 2024-10-23
Columbus Pharma Distribution         3 excursions  11.9..27.5 C  last 2024-12-25
Phoenix Regional Medicine Depot      3 excursions  11.9..27.7 C  last 2024-10-16
Atlanta Regional Medicine Depot      2 excursions  13.0..27.6 C  last 2024-12-25
Boston Pharma Distribution           2 excursions  12.6..28.2 C  last 2024-09-25
Denver Regional Medicine Depot       2 excursions  11.9..24.0 C  last 2024-08-28
Miami Pharma Distribution            2 excursions  11.8..25.2 C  last 2024-12-11
Seattle Pharma Distribution          2 excursions  17.6..27.7 C  last 2024-09-25
Tulsa Regional Medicine Depot        2 excursions  13.7..26.1 C  last 2024-09-18
```

### FULL-I10 · Self-joins

Each warehouse has one Site Director (`manager_employee_id` None); the others report to them. Count the direct reports
of each director and print the five largest teams with the warehouse name, plus the number of employees whose
manager works in another warehouse.

```python
from collections import Counter
from novacrest_full import EMPLOYEES, WAREHOUSES
emp = {e["employee_id"]: e for e in EMPLOYEES}
wname = {w["warehouse_id"]: w["warehouse_name"] for w in WAREHOUSES}
reports = Counter(e["manager_employee_id"] for e in EMPLOYEES if e["manager_employee_id"])
for mid, n in sorted(reports.items(), key=lambda kv: (-kv[1], emp[kv[0]]["last_name"]))[:5]:
    m = emp[mid]
    print(f"{m['first_name'] + ' ' + m['last_name']:18} {wname[m['warehouse_id']]:36} {n}")
print("cross-warehouse reports:", sum(emp[e["manager_employee_id"]]["warehouse_id"] != e["warehouse_id"]
                                      for e in EMPLOYEES if e["manager_employee_id"]))
```

Output:

```text
Avery Brooks       Wichita Regional Medicine Depot      4
Joseph Brooks      Pittsburgh Regional Medicine Depot   4
Sophia Carter      Boston Regional Medicine Depot       4
Harper Davis       Seattle Regional Medicine Depot      4
Harper Foster      Tulsa Regional Medicine Depot        4
cross-warehouse reports: 0
```

### FULL-I11 · Margins

For Shipped lines, per product: packs, revenue, cost at `standard_cost` and gross margin in percent. Print the five
products with the most revenue.

```python
from collections import defaultdict
from novacrest_full import BATCHES, PRODUCTS, SALES_ORDER_LINES, SALES_ORDERS
shipped = {o["sales_order_id"] for o in SALES_ORDERS if o["order_status"] == "Shipped"}
product_of = {b["batch_id"]: b["product_id"] for b in BATCHES}
product = {p["product_id"]: p for p in PRODUCTS}
packs, revenue = defaultdict(int), defaultdict(float)
for l in SALES_ORDER_LINES:
    if l["sales_order_id"] in shipped:
        pid = product_of[l["batch_id"]]
        packs[pid] += l["quantity_packs"]
        revenue[pid] += l["quantity_packs"] * l["unit_price"]
for pid in sorted(revenue, key=revenue.get, reverse=True)[:5]:
    cost = packs[pid] * product[pid]["standard_cost"]
    print(f"{product[pid]['product_name'][:34]:34} {packs[pid]:>5} {revenue[pid]:>9,.2f} margin "
          f"{100 * (revenue[pid] - cost) / revenue[pid]:.1f}%")
```

Output:

```text
Montelukast 5mg tablet - 30 count   1177 11,095.49 margin 36.4%
Omeprazole 20mg tablet - 30 count    597  9,127.54 margin 39.2%
Escitalopram 10mg tablet - 30 coun   770  7,421.06 margin 34.6%
Pravastatin 40mg tablet - 30 count   677  7,207.42 margin 38.0%
Pantoprazole 40mg tablet - 30 coun   511  6,870.29 margin 39.8%
```

### FULL-I12 · Status history

Pivot BATCH_STATUS_HISTORY into `{batch_id: {status: changed_at}}` and print, for Closed batches, the average hours
Pending → Open and Open → Closed per run type.

```python
from collections import defaultdict
from datetime import datetime
from novacrest_full import BATCH_STATUS_HISTORY, BATCHES
when = defaultdict(dict)
for h in BATCH_STATUS_HISTORY:
    when[h["batch_id"]][h["to_status"]] = datetime.fromisoformat(h["changed_at"])
pending, open_ = defaultdict(list), defaultdict(list)
for b in BATCHES:
    w = when[b["batch_id"]]
    if "Closed" in w:
        pending[b["batch_type"]].append((w["Open"] - w["Pending"]).total_seconds() / 3600)
        open_[b["batch_type"]].append((w["Closed"] - w["Open"]).total_seconds() / 3600)
for t in sorted(pending):
    print(f"{t}: {len(pending[t])} batches, pending {sum(pending[t]) / len(pending[t]):.1f} h, "
          f"open {sum(open_[t]) / len(open_[t]):.1f} h")
```

Output:

```text
A: 145 batches, pending 18.0 h, open 19.2 h
B: 59 batches, pending 18.3 h, open 19.2 h
```

### FULL-I13 · Rates

Per customer type: orders, cancelled orders, the cancellation rate and the value of the cancelled orders (sum the
lines per order first).

```python
from collections import defaultdict
from novacrest_full import CUSTOMERS, SALES_ORDER_LINES, SALES_ORDERS
value = defaultdict(float)
for l in SALES_ORDER_LINES:
    value[l["sales_order_id"]] += l["quantity_packs"] * l["unit_price"]
ctype = {c["customer_id"]: c["customer_type"] for c in CUSTOMERS}
stats = defaultdict(lambda: [0, 0, 0.0])
for o in SALES_ORDERS:
    s = stats[ctype[o["customer_id"]]]
    s[0] += 1
    if o["order_status"] == "Cancelled":
        s[1] += 1
        s[2] += value[o["sales_order_id"]]
for t, (n, c, v) in sorted(stats.items(), key=lambda kv: -kv[1][1] / kv[1][0]):
    print(f"{t:11} {n:>3} orders, {c} cancelled ({100 * c / n:.1f}%), {v:,.2f}")
```

Output:

```text
Wholesaler   78 orders, 7 cancelled (9.0%), 3,627.21
Hospital     80 orders, 6 cancelled (7.5%), 3,979.78
Clinic       73 orders, 5 cancelled (6.8%), 1,567.97
Pharmacy     68 orders, 2 cancelled (2.9%), 1,907.10
```

### FULL-I14 · Adding months

A line is short-dated when its batch expires less than 12 months after the order date. Write
`one_year_later(d)` with `date.replace(year=...)` and print per customer type the lines and the short-dated share.

```python
from collections import defaultdict
from datetime import date
from novacrest_full import BATCH_RELEASES, CUSTOMERS, SALES_ORDER_LINES, SALES_ORDERS

def one_year_later(d):
    return d.replace(year=d.year + 1)        # safe here: no order is placed on 29 February

expiry = {r["batch_id"]: date.fromisoformat(r["expiry_date"]) for r in BATCH_RELEASES}
order = {o["sales_order_id"]: o for o in SALES_ORDERS}
ctype = {c["customer_id"]: c["customer_type"] for c in CUSTOMERS}
lines, short = defaultdict(int), defaultdict(int)
for l in SALES_ORDER_LINES:
    o = order[l["sales_order_id"]]
    t = ctype[o["customer_id"]]
    lines[t] += 1
    short[t] += expiry[l["batch_id"]] < one_year_later(date.fromisoformat(o["order_date"]))
for t in sorted(lines, key=lambda t: -short[t] / lines[t]):
    print(f"{t:11} {lines[t]:>3} lines, {short[t]:>2} short-dated ({100 * short[t] / lines[t]:.1f}%)")
```

Output:

```text
Wholesaler  141 lines, 14 short-dated (9.9%)
Pharmacy    135 lines, 13 short-dated (9.6%)
Hospital    147 lines, 13 short-dated (8.8%)
Clinic      138 lines, 10 short-dated (7.2%)
```

### FULL-I15 · Quarters

Per quarter of 2024 (`(month - 1) // 3 + 1`): readings, excursions below 15 °C, above 25 °C, and the average
temperature and humidity.

```python
from collections import defaultdict
from novacrest_full import TEMPERATURE_LOGS
q = defaultdict(list)
for t in TEMPERATURE_LOGS:
    q[(int(t["reading_at"][5:7]) - 1) // 3 + 1].append(t)
for k, ts in sorted(q.items()):
    print(f"Q{k}: {len(ts)} readings, cold {sum(t['temperature_c'] < 15 for t in ts)}, "
          f"hot {sum(t['temperature_c'] > 25 for t in ts)}, avg {sum(t['temperature_c'] for t in ts) / len(ts):.1f} C, "
          f"humidity {sum(t['humidity_percent'] for t in ts) / len(ts):.1f}%")
```

Output:

```text
Q1: 650 readings, cold 2, hot 2, avg 20.6 C, humidity 45.2%
Q2: 650 readings, cold 3, hot 6, avg 20.4 C, humidity 44.9%
Q3: 650 readings, cold 6, hot 8, avg 20.4 C, humidity 45.1%
Q4: 650 readings, cold 9, hot 5, avg 20.4 C, humidity 45.4%
```

## Advanced

### FULL-A01 · Auditing rules

Audit every BATCH_RELEASES row: the batch passed all four test types with no failure, the release date is on or after
the last test, and the signer is a QA Manager. Collect the problems per release in a dict of lists and print the
releases checked and the problems counted by kind.

```python
from collections import Counter, defaultdict
from novacrest_full import BATCH_RELEASES, EMPLOYEES, QUALITY_TESTS
tests = defaultdict(list)
for q in QUALITY_TESTS:
    tests[q["batch_id"]].append(q)
title = {e["employee_id"]: e["job_title"] for e in EMPLOYEES}
problems = defaultdict(list)
for r in BATCH_RELEASES:
    ts = tests[r["batch_id"]]
    if {q["test_type"] for q in ts if q["test_result"] == "Pass"} != \
            {"Assay", "Content Uniformity", "Dissolution", "Microbial Limits"} or any(q["test_result"] == "Fail" for q in ts):
        problems[r["release_id"]].append("not fully tested")
    if ts and r["release_date"] < max(q["tested_at"] for q in ts)[:10]:
        problems[r["release_id"]].append("released before last test")
    if title[r["released_by_employee_id"]] != "QA Manager":
        problems[r["release_id"]].append("not a QA Manager")
found = Counter(p for ps in problems.values() for p in ps)
print("releases checked", len(BATCH_RELEASES))
for kind in ("not fully tested", "released before last test", "not a QA Manager"):
    print(f"  {kind:26} {found[kind]}")
```

Output:

```text
releases checked 204
  not fully tested           0
  released before last test  0
  not a QA Manager           0
```

### FULL-A02 · Functions and tests

Write `add_months(d, n)` that clamps to the end of the month (31 Jan + 1 month = 29 Feb 2024) using
`calendar.monthrange`, and `expiry(d, n)` that caps the day at 28 as Novacrest does. Test both with asserts, then
count the releases whose `expiry_date` differs from each rule.

```python
import calendar
from datetime import date
from novacrest_full import BATCH_RELEASES, BATCHES, PRODUCT_DETAILS

def add_months(d, n):
    y, m = divmod(d.month - 1 + n, 12)
    y, m = d.year + y, m + 1
    return date(y, m, min(d.day, calendar.monthrange(y, m)[1]))

def expiry(d, n):
    y, m = divmod(d.month - 1 + n, 12)
    return date(d.year + y, m + 1, min(d.day, 28))

assert add_months(date(2024, 1, 31), 1) == date(2024, 2, 29) and add_months(date(2024, 11, 15), 3) == date(2025, 2, 15)
assert expiry(date(2024, 1, 31), 24) == date(2026, 1, 28) and expiry(date(2024, 3, 10), 36) == date(2027, 3, 10)

made = {b["batch_id"]: (date.fromisoformat(b["manufacture_date"]), b["product_id"]) for b in BATCHES}
life = {d["product_id"]: d["shelf_life_months"] for d in PRODUCT_DETAILS}
plain = capped = 0
for r in BATCH_RELEASES:
    d, pid = made[r["batch_id"]]
    e = date.fromisoformat(r["expiry_date"])
    plain += e != add_months(d, life[pid])
    capped += e != expiry(d, life[pid])
print("releases", len(BATCH_RELEASES), "differ from add_months:", plain, "differ from the capped rule:", capped)
```

Output:

```text
releases 204 differ from add_months: 17 differ from the capped rule: 0
```

### FULL-A03 · Data quality findings

A QC result is only valid if the analyst was employed on the test date. For each analyst, count the tests run before
their `hire_date` and after their `termination_date` (None means still employed). Print the analysts with such tests
and the totals.

```python
from collections import Counter
from novacrest_full import EMPLOYEES, QUALITY_TESTS
emp = {e["employee_id"]: e for e in EMPLOYEES}
before, after = Counter(), Counter()
for q in QUALITY_TESTS:
    e, day = emp[q["analyst_employee_id"]], q["tested_at"][:10]
    if day < e["hire_date"]:
        before[e["employee_id"]] += 1
    if e["termination_date"] and day > e["termination_date"]:
        after[e["employee_id"]] += 1
for eid in sorted(set(before) | set(after), key=lambda k: -(before[k] + after[k])):
    e = emp[eid]
    print(f"{e['first_name'] + ' ' + e['last_name']:15} hired {e['hire_date']} left {e['termination_date']}: "
          f"before hire {before[eid]}, after leaving {after[eid]}")
print("total before hire", sum(before.values()), "after termination", sum(after.values()))
```

**Note:** This is a real finding in the source data: 42 results would need re-review.

Output:

```text
Sophia Brooks   hired 2024-10-19 left None: before hire 13, after leaving 0
Leo Reed        hired 2013-10-05 left 2024-07-06: before hire 0, after leaving 8
Sofia Walker    hired 2024-06-11 left None: before hire 6, after leaving 0
Chloe Rivera    hired 2024-10-29 left None: before hire 5, after leaving 0
Elijah Walker   hired 2024-03-14 left None: before hire 4, after leaving 0
Elijah Carter   hired 2016-10-26 left 2024-10-25: before hire 0, after leaving 2
Ethan Brooks    hired 2024-02-21 left None: before hire 2, after leaving 0
Henry Nguyen    hired 2024-02-21 left None: before hire 2, after leaving 0
total before hire 32 after termination 10
```

### FULL-A04 · Sets for quarantine

For each recall: the packs of the batch still in stock (quarantined), their value at cost, and the order lines that
picked the batch (must be none). Use a set of recalled batch ids for the line check.

```python
from collections import defaultdict
from novacrest_full import BATCHES, INVENTORY, PRODUCTS, RECALLS, SALES_ORDER_LINES
recalled = {r["batch_id"] for r in RECALLS}
batch = {b["batch_id"]: b for b in BATCHES}
cost = {p["product_id"]: p["standard_cost"] for p in PRODUCTS}
packs = defaultdict(int)
for i in INVENTORY:
    if i["batch_id"] in recalled:
        packs[i["batch_id"]] += i["quantity_on_hand"]
for r in sorted(RECALLS, key=lambda r: -packs[r["batch_id"]]):
    b = batch[r["batch_id"]]
    print(f"{b['batch_code']} class {r['recall_class']:3} {packs[r['batch_id']]:>4} packs "
          f"{packs[r['batch_id']] * cost[b['product_id']]:>8,.2f}")
print("lines picking recalled batches:", sum(l["batch_id"] in recalled for l in SALES_ORDER_LINES))
```

Output:

```text
PHA-20240821-00154 class III  820 packs 3,198.00
PHA-20240904-00163 class III  778 packs 2,100.60
PHA-20240517-00091 class II   174 packs   313.20
PHA-20241004-00183 class II   104 packs   592.80
lines picking recalled batches: 0
```

### FULL-A05 · Tuple keys

Shipped and Open lines draw on the counted stock of the batch at the order's warehouse. Sum the allocated packs per
`(batch_id, warehouse_id)` in a Counter, compare with INVENTORY and print the pairs, the over-allocated ones (must be
0), the fully used ones and the packs remaining.

```python
from collections import Counter
from novacrest_full import INVENTORY, SALES_ORDER_LINES, SALES_ORDERS
order = {o["sales_order_id"]: o for o in SALES_ORDERS}
allocated = Counter()
for l in SALES_ORDER_LINES:
    o = order[l["sales_order_id"]]
    if o["order_status"] in ("Shipped", "Open"):
        allocated[(l["batch_id"], o["warehouse_id"])] += l["quantity_packs"]
on_hand = {(i["batch_id"], i["warehouse_id"]): i["quantity_on_hand"] for i in INVENTORY}
over = [k for k, a in allocated.items() if a > on_hand[k]]
used = [k for k, a in allocated.items() if a == on_hand[k]]
print("pairs", len(allocated), "over-allocated", len(over), "used up", len(used),
      "remaining", sum(on_hand[k] - a for k, a in allocated.items()))
```

Output:

```text
pairs 301 over-allocated 0 used up 18 remaining 42343
```

### FULL-A06 · Bucketing with bisect

As of 2025-01-10, put the non-recalled packs on hand into buckets by whole months left to expiry: `< 12`, `12-17`,
`18-23`, `24+`. Compute the months like SQL's `DATEDIFF(month, ...)` (calendar months between the two dates) and
pick the bucket with `bisect.bisect_right([12, 18, 24], months)`.

```python
from bisect import bisect_right
from collections import defaultdict
from novacrest_full import BATCH_RELEASES, INVENTORY, RECALLS
NAMES = ["< 12", "12-17", "18-23", "24+"]
recalled = {r["batch_id"] for r in RECALLS}
expiry = {r["batch_id"]: r["expiry_date"] for r in BATCH_RELEASES}

def months_between(a, b):
    return (int(b[:4]) - int(a[:4])) * 12 + int(b[5:7]) - int(a[5:7])

packs, batches = defaultdict(int), defaultdict(set)
for i in INVENTORY:
    if i["batch_id"] not in recalled:
        k = NAMES[bisect_right([12, 18, 24], months_between("2025-01-10", expiry[i["batch_id"]]))]
        packs[k] += i["quantity_on_hand"]
        batches[k].add(i["batch_id"])
for k in NAMES:
    print(f"{k:6} {len(batches[k]):>3} batches {packs[k]:>6,} packs")
```

Output:

```text
< 12     0 batches      0 packs
12-17   67 batches 27,470 packs
18-23   38 batches 16,128 packs
24+     95 batches 41,661 packs
```

### FULL-A07 · Half-open time ranges

Find the warehouses with an excursion in Q4 2024 (`"2024-10-01" <= reading_at < "2025-01-01"`) and print for each
the excursions and the stock it holds (batches, packs, value at cost). Aggregate the excursions and the stock
separately before combining them.

```python
from collections import Counter, defaultdict
from novacrest_full import BATCHES, INVENTORY, PRODUCTS, TEMPERATURE_LOGS, WAREHOUSES
q4 = Counter(t["warehouse_id"] for t in TEMPERATURE_LOGS
             if t["is_excursion"] and "2024-10-01" <= t["reading_at"] < "2025-01-01")
cost = {p["product_id"]: p["standard_cost"] for p in PRODUCTS}
product_of = {b["batch_id"]: b["product_id"] for b in BATCHES}
stock = defaultdict(lambda: [0, 0, 0.0])
for i in INVENTORY:
    s = stock[i["warehouse_id"]]
    s[0] += 1
    s[1] += i["quantity_on_hand"]
    s[2] += i["quantity_on_hand"] * cost[product_of[i["batch_id"]]]
name = {w["warehouse_id"]: w["warehouse_name"] for w in WAREHOUSES}
for wid in sorted(q4, key=lambda w: -stock[w][2]):
    b, p, v = stock[wid]
    print(f"{name[wid]:36} excursions {q4[wid]} batches {b} packs {p:>5,} value {v:>9,.2f}")
```

**Note:** ISO timestamps compare correctly as strings; a half-open range keeps 31 December afternoon without guessing the last second of the year.

Output:

```text
Miami Pharma Distribution            excursions 1 batches 8 packs 1,777 value 15,268.20
Raleigh Regional Medicine Depot      excursions 1 batches 8 packs 2,372 value 13,083.60
Detroit Regional Medicine Depot      excursions 1 batches 8 packs 1,927 value  9,311.40
Columbus Pharma Distribution         excursions 3 batches 8 packs 1,440 value  8,879.40
Austin Pharma Distribution           excursions 1 batches 8 packs 1,221 value  8,230.50
Atlanta Regional Medicine Depot      excursions 2 batches 8 packs 1,366 value  6,918.00
Madison Pharma Distribution          excursions 1 batches 8 packs 1,799 value  5,624.10
Denver Pharma Distribution           excursions 1 batches 8 packs   874 value  5,402.10
Phoenix Regional Medicine Depot      excursions 1 batches 8 packs   783 value  4,847.70
Madison Regional Medicine Depot      excursions 1 batches 8 packs 1,996 value  4,248.00
Tampa Pharma Distribution            excursions 1 batches 8 packs 1,272 value  3,188.70
```

### FULL-A08 · Nested JSON

Write `batch_document(batch_id)` returning one batch as a nested dict: code, product, ingredient, supplier, status,
`tests` (type, result, value), `release` (date, expiry, signer), `recall` (or None), `stock` (warehouse, packs) and
`orders` (reference, customer, packs, status). Dump the batch with the most order lines to `batch.json`, load it back
and check that the order packs never exceed the stock.

```python
import json
from collections import defaultdict
from novacrest_full import (ACTIVE_INGREDIENTS, BATCH_RELEASES, BATCHES, CUSTOMERS, EMPLOYEES, INVENTORY,
                            PRODUCT_FORMULATIONS, PRODUCTS, QUALITY_TESTS, RECALLS, SALES_ORDER_LINES, SALES_ORDERS,
                            SUPPLIERS, WAREHOUSES)
batch = {b["batch_id"]: b for b in BATCHES}
product = {p["product_id"]: p["product_name"] for p in PRODUCTS}
ingr = {i["ingredient_id"]: i["ingredient_name"] for i in ACTIVE_INGREDIENTS}
ingredient_of = {f["product_id"]: ingr[f["ingredient_id"]] for f in PRODUCT_FORMULATIONS}
supplier = {s["supplier_id"]: s["supplier_name"] for s in SUPPLIERS}
emp = {e["employee_id"]: f"{e['first_name']} {e['last_name']}" for e in EMPLOYEES}
wname = {w["warehouse_id"]: w["warehouse_name"] for w in WAREHOUSES}
cname = {c["customer_id"]: c["customer_name"] for c in CUSTOMERS}
order = {o["sales_order_id"]: o for o in SALES_ORDERS}
tests, stock, lines = defaultdict(list), defaultdict(list), defaultdict(list)
for q in QUALITY_TESTS:
    tests[q["batch_id"]].append({"type": q["test_type"], "result": q["test_result"], "value": q["result_value"]})
for i in INVENTORY:
    stock[i["batch_id"]].append({"warehouse": wname[i["warehouse_id"]], "packs": i["quantity_on_hand"]})
for l in SALES_ORDER_LINES:
    lines[l["batch_id"]].append(l)
release = {r["batch_id"]: r for r in BATCH_RELEASES}
recall = {r["batch_id"]: r for r in RECALLS}

def batch_document(bid):
    b, r = batch[bid], release.get(bid)
    return {"code": b["batch_code"], "product": product[b["product_id"]], "ingredient": ingredient_of[b["product_id"]],
            "supplier": supplier[b["supplier_id"]], "status": b["status"], "tests": tests[bid],
            "release": r and {"date": r["release_date"], "expiry": r["expiry_date"],
                              "signed_by": emp[r["released_by_employee_id"]]},
            "recall": recall.get(bid), "stock": stock[bid],
            "orders": [{"reference": order[l["sales_order_id"]]["order_reference"],
                        "customer": cname[order[l["sales_order_id"]]["customer_id"]],
                        "packs": l["quantity_packs"], "status": order[l["sales_order_id"]]["order_status"]}
                       for l in lines[bid]]}

busiest = max(lines, key=lambda k: (len(lines[k]), -k))
with open("batch.json", "w", encoding="utf-8") as f:
    json.dump(batch_document(busiest), f, indent=2)
with open("batch.json", encoding="utf-8") as f:
    doc = json.load(f)
print(doc["code"], doc["product"], "orders", len(doc["orders"]), "stock", doc["stock"])
assert sum(o["packs"] for o in doc["orders"] if o["status"] != "Cancelled") <= sum(s["packs"] for s in doc["stock"])
print(json.dumps(doc["release"]))
```

Output:

```text
PHA-20240202-00022 Metformin 850mg tablet - 30 count orders 8 stock [{'warehouse': 'Richmond Pharma Distribution', 'packs': 110}, {'warehouse': 'Sacramento Pharma Distribution', 'packs': 110}]
{"date": "2024-02-09", "expiry": "2027-02-02", "signed_by": "Mason Reed"}
```

### FULL-A09 · Running totals

Number the weeks of Q1 2025 from Monday 30 December 2024 (`(order_date - date(2024, 12, 30)).days // 7 + 1`) and print
per week the Shipped value and the running total with `itertools.accumulate`.

```python
from collections import defaultdict
from datetime import date
from itertools import accumulate
from novacrest_full import SALES_ORDER_LINES, SALES_ORDERS
week = {o["sales_order_id"]: (date.fromisoformat(o["order_date"]) - date(2024, 12, 30)).days // 7 + 1
        for o in SALES_ORDERS if o["order_status"] == "Shipped"}
value = defaultdict(float)
for l in SALES_ORDER_LINES:
    if l["sales_order_id"] in week:
        value[week[l["sales_order_id"]]] += l["quantity_packs"] * l["unit_price"]
weeks = sorted(value)
for w, v, run in zip(weeks, (value[w] for w in weeks), accumulate(value[w] for w in weeks)):
    print(f"week {w:>2} {v:>9,.2f} {run:>10,.2f}")
```

Output:

```text
week  2  1,898.76   1,898.76
week  3 14,360.49  16,259.25
week  4 10,618.86  26,878.11
week  5 15,915.10  42,793.21
week  6 11,204.69  53,997.90
week  7 24,716.36  78,714.26
week  8 14,614.91  93,329.17
week  9 12,187.05 105,516.22
week 10  9,584.72 115,100.94
week 11 13,339.54 128,440.48
week 12 14,616.81 143,057.29
week 13 17,288.59 160,345.88
week 14  3,233.33 163,579.21
```

### FULL-A10 · Top N per group

Rank the products inside their therapeutic class by Shipped value and print the top two of each class. Group into a
dict of lists, sort each list once.

```python
from collections import defaultdict
from novacrest_full import (ACTIVE_INGREDIENTS, BATCHES, PRODUCT_FORMULATIONS, PRODUCTS, SALES_ORDER_LINES,
                            SALES_ORDERS)
shipped = {o["sales_order_id"] for o in SALES_ORDERS if o["order_status"] == "Shipped"}
product_of = {b["batch_id"]: b["product_id"] for b in BATCHES}
klass = {i["ingredient_id"]: i["therapeutic_class"] for i in ACTIVE_INGREDIENTS}
class_of = {f["product_id"]: klass[f["ingredient_id"]] for f in PRODUCT_FORMULATIONS}
name = {p["product_id"]: p["product_name"] for p in PRODUCTS}
value = defaultdict(float)
for l in SALES_ORDER_LINES:
    if l["sales_order_id"] in shipped:
        value[product_of[l["batch_id"]]] += l["quantity_packs"] * l["unit_price"]
groups = defaultdict(list)
for pid, v in value.items():
    groups[class_of[pid]].append((v, name[pid]))
for k in sorted(groups):
    for rank, (v, n) in enumerate(sorted(groups[k], reverse=True)[:2], 1):
        print(f"{k:16} {rank} {n[:36]:36} {v:>9,.2f}")
```

Output:

```text
Acid Reducer     1 Omeprazole 20mg tablet - 30 count     9,127.54
Acid Reducer     2 Pantoprazole 40mg tablet - 30 count   6,870.29
Analgesic        1 Acetaminophen 500mg tablet - 30 coun  4,225.06
Analgesic        2 Ibuprofen 200mg tablet - 30 count     2,509.53
Antidepressant   1 Escitalopram 10mg tablet - 30 count   7,421.06
Antidepressant   2 Sertraline 50mg tablet - 30 count     4,618.48
Antidiabetic     1 Metformin 850mg tablet - 30 count     3,553.52
Antidiabetic     2 Metformin 500mg tablet - 30 count     2,553.91
Antihistamine    1 Cetirizine 10mg tablet - 30 count     5,215.81
Antihistamine    2 Loratadine 5mg tablet - 30 count      4,888.81
Antihypertensive 1 Losartan 50mg tablet - 30 count       4,016.09
Antihypertensive 2 Losartan 25mg tablet - 30 count       2,657.40
Respiratory      1 Montelukast 5mg tablet - 30 count    11,095.49
Respiratory      2 Montelukast 10mg tablet - 30 count    2,916.93
Statin           1 Pravastatin 40mg tablet - 30 count    7,207.42
Statin           2 Rosuvastatin 10mg tablet - 30 count   5,172.42
Supplement       1 Vitamin B12 1000mcg tablet - 30 coun  4,212.12
Supplement       2 Vitamin C 500mg tablet - 30 count     2,714.54
Thyroid          1 Levothyroxine 50mcg tablet - 30 coun  5,934.79
Thyroid          2 Levothyroxine 25mcg tablet - 30 coun  5,408.69
```

### FULL-A11 · Pairs in sequence

Sort each customer's orders by date and use `itertools.pairwise` for the days between consecutive orders. Print per
customer type the customers with 2+ orders, the average gap and the shortest gap.

```python
from collections import defaultdict
from datetime import date
from itertools import pairwise
from novacrest_full import CUSTOMERS, SALES_ORDERS
dates = defaultdict(list)
for o in SALES_ORDERS:
    dates[o["customer_id"]].append((o["order_date"], o["sales_order_id"]))
ctype = {c["customer_id"]: c["customer_type"] for c in CUSTOMERS}
gaps, who = defaultdict(list), defaultdict(set)
for cid, ds in dates.items():
    for (a, _), (b, _) in pairwise(sorted(ds)):
        gaps[ctype[cid]].append((date.fromisoformat(b) - date.fromisoformat(a)).days)
        who[ctype[cid]].add(cid)
for t in sorted(gaps, key=lambda t: sum(gaps[t]) / len(gaps[t])):
    print(f"{t:11} customers {len(who[t])} avg gap {sum(gaps[t]) / len(gaps[t]):.1f} days, shortest {min(gaps[t])}")
```

Output:

```text
Wholesaler  customers 19 avg gap 13.5 days, shortest 0
Hospital    customers 18 avg gap 15.0 days, shortest 0
Clinic      customers 17 avg gap 15.1 days, shortest 1
Pharmacy    customers 19 avg gap 16.7 days, shortest 0
```

### FULL-A12 · Heaps

Near misses: for passed tests, the margin is the distance to the limit as a percent of the specification width;
one-sided tests (`lower_limit == 0`) only count the upper limit. Print the five smallest margins with
`heapq.nsmallest`.

```python
import heapq
from novacrest_full import BATCHES, QUALITY_TESTS
code = {b["batch_id"]: b["batch_code"] for b in BATCHES}

def margin(q):
    width = q["upper_limit"] - q["lower_limit"]
    to_upper = q["upper_limit"] - q["result_value"]
    if q["lower_limit"] > 0:
        return 100 * min(to_upper, q["result_value"] - q["lower_limit"]) / width
    return 100 * to_upper / width

passed = [q for q in QUALITY_TESTS if q["test_result"] == "Pass"]
for q in heapq.nsmallest(5, passed, key=lambda q: (margin(q), code[q["batch_id"]])):
    print(f"{code[q['batch_id']]} {q['test_type']:18} {q['result_value']:>7} [{q['lower_limit']}, {q['upper_limit']}] "
          f"margin {margin(q):.2f}%")
```

Output:

```text
PHA-20240502-00081 Dissolution          98.95 [80.0, 100.0] margin 5.25%
PHA-20241122-00215 Dissolution          98.93 [80.0, 100.0] margin 5.35%
PHA-20240302-00041 Dissolution          98.89 [80.0, 100.0] margin 5.55%
PHA-20241017-00191 Dissolution          98.87 [80.0, 100.0] margin 5.65%
PHA-20240810-00147 Dissolution           98.8 [80.0, 100.0] margin 6.00%
```

### FULL-A13 · Recursion

Write a recursive `chain(employee_id)` that returns the list of managers above an employee (nearest first), and
`level(employee_id)` = 1 + the length of the chain. Print the employees per level with the job titles found at each
level, and check that every chain ends at a Site Director.

```python
from collections import defaultdict
from novacrest_full import EMPLOYEES
emp = {e["employee_id"]: e for e in EMPLOYEES}

def chain(eid):
    boss = emp[eid]["manager_employee_id"]
    return [] if boss is None else [boss] + chain(boss)

def level(eid):
    return 1 + len(chain(eid))

titles = defaultdict(set)
counts = defaultdict(int)
for eid in emp:
    titles[level(eid)].add(emp[eid]["job_title"])
    counts[level(eid)] += 1
for lv in sorted(counts):
    print(f"level {lv}: {counts[lv]} employees, {sorted(titles[lv])}")
tops = {emp[(chain(eid) or [eid])[-1]]["job_title"] for eid in emp}
print("top of every chain:", tops)
```

Output:

```text
level 1: 50 employees, ['Site Director']
level 2: 155 employees, ['Inventory Controller', 'QA Analyst', 'QA Manager', 'Warehouse Associate']
top of every chain: {'Site Director'}
```

### FULL-A14 · Dataclasses

Define a `@dataclass Batch` with `code`, `product`, `made` (date), `expiry` (date or None), `packs_on_hand` and
`recalled`, and the property `sellable` (released, not recalled, stock > 0) and method `months_left(as_of)`. Build
them for all batches and print how many are sellable on 2025-01-10, the sellable packs, and the three sellable
batches closest to expiry.

```python
from collections import Counter
from dataclasses import dataclass
from datetime import date
from novacrest_full import BATCH_RELEASES, BATCHES, INVENTORY, PRODUCTS, RECALLS

@dataclass
class Batch:
    code: str
    product: str
    made: date
    expiry: date | None
    packs_on_hand: int
    recalled: bool

    @property
    def sellable(self):
        return self.expiry is not None and not self.recalled and self.packs_on_hand > 0

    def months_left(self, as_of):
        return (self.expiry.year - as_of.year) * 12 + self.expiry.month - as_of.month

name = {p["product_id"]: p["product_name"] for p in PRODUCTS}
expiry = {r["batch_id"]: date.fromisoformat(r["expiry_date"]) for r in BATCH_RELEASES}
recalled = {r["batch_id"] for r in RECALLS}
on_hand = Counter()
for i in INVENTORY:
    on_hand[i["batch_id"]] += i["quantity_on_hand"]
batches = [Batch(b["batch_code"], name[b["product_id"]], date.fromisoformat(b["manufacture_date"]),
                 expiry.get(b["batch_id"]), on_hand[b["batch_id"]], b["batch_id"] in recalled) for b in BATCHES]
sellable = [b for b in batches if b.sellable]
print("sellable", len(sellable), "packs", sum(b.packs_on_hand for b in sellable))
for b in sorted(sellable, key=lambda b: (b.expiry, b.code))[:3]:
    print(b.code, b.product[:30], b.expiry, b.months_left(date(2025, 1, 10)), "months left")
```

Output:

```text
sellable 199 packs 85259
PHA-20240102-00002 Acetaminophen 500mg tablet - 3 2026-01-02 12 months left
PHA-20240104-00003 Ibuprofen 200mg tablet - 30 co 2026-01-04 12 months left
PHA-20240107-00005 Cetirizine 5mg tablet - 30 cou 2026-01-07 12 months left
```

### FULL-A15 · Generators

First-expired-first-out: write a generator `fefo_breaks()` that yields each order line for which the same warehouse
held another non-recalled batch of the same product, with stock, that expires earlier. Count the yielded lines per
order status against all lines.

```python
from collections import Counter, defaultdict
from novacrest_full import BATCH_RELEASES, BATCHES, INVENTORY, RECALLS, SALES_ORDER_LINES, SALES_ORDERS
recalled = {r["batch_id"] for r in RECALLS}
expiry = {r["batch_id"]: r["expiry_date"] for r in BATCH_RELEASES}
product_of = {b["batch_id"]: b["product_id"] for b in BATCHES}
earliest = defaultdict(lambda: "9999-12-31")      # (warehouse, product) -> earliest expiry in stock
for i in INVENTORY:
    if i["quantity_on_hand"] > 0 and i["batch_id"] not in recalled:
        key = (i["warehouse_id"], product_of[i["batch_id"]])
        earliest[key] = min(earliest[key], expiry[i["batch_id"]])
order = {o["sales_order_id"]: o for o in SALES_ORDERS}

def fefo_breaks():
    for l in SALES_ORDER_LINES:
        o = order[l["sales_order_id"]]
        if earliest[(o["warehouse_id"], product_of[l["batch_id"]])] < expiry[l["batch_id"]]:
            yield o["order_status"], l

total = Counter(order[l["sales_order_id"]]["order_status"] for l in SALES_ORDER_LINES)
breaks = Counter(status for status, _ in fefo_breaks())
for s in sorted(total):
    print(f"{s:9} lines {total[s]:>3} not FEFO {breaks[s]:>3} ({100 * breaks[s] / total[s]:.1f}%)")
```

**Note:** It ignores whether the earlier batch still had unallocated packs on the order date, like the SQL version.

Output:

```text
Cancelled lines  32 not FEFO  19 (59.4%)
Open      lines  62 not FEFO  47 (75.8%)
Shipped   lines 467 not FEFO 353 (75.6%)
```

## Expert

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

```python
import csv
from collections import Counter, defaultdict
from novacrest_full import (ACTIVE_INGREDIENTS, BATCH_RELEASES, BATCHES, INVENTORY, PRODUCT_FORMULATIONS, PRODUCTS,
                            QUALITY_TESTS, RECALLS, SALES_ORDER_LINES, SALES_ORDERS, SUPPLIERS)
RUN = {"A": "Scheduled", "B": "Contract"}

def batch_facts():
    product = {p["product_id"]: p["product_name"] for p in PRODUCTS}
    ingr = {i["ingredient_id"]: i for i in ACTIVE_INGREDIENTS}
    form = {f["product_id"]: ingr[f["ingredient_id"]] for f in PRODUCT_FORMULATIONS}
    supplier = {s["supplier_id"]: s["supplier_name"] for s in SUPPLIERS}
    tests, failed = Counter(), Counter()
    for q in QUALITY_TESTS:
        tests[q["batch_id"]] += 1
        failed[q["batch_id"]] += q["test_result"] == "Fail"
    release = {r["batch_id"]: r for r in BATCH_RELEASES}
    recalled = {r["batch_id"] for r in RECALLS}
    on_hand, places = Counter(), Counter()
    for i in INVENTORY:
        on_hand[i["batch_id"]] += i["quantity_on_hand"]
        places[i["batch_id"]] += 1
    status = {o["sales_order_id"]: o["order_status"] for o in SALES_ORDERS}
    sold, revenue, allocated = Counter(), defaultdict(float), Counter()
    for l in SALES_ORDER_LINES:
        s = status[l["sales_order_id"]]
        if s == "Shipped":
            sold[l["batch_id"]] += l["quantity_packs"]
            revenue[l["batch_id"]] += l["quantity_packs"] * l["unit_price"]
        elif s == "Open":
            allocated[l["batch_id"]] += l["quantity_packs"]
    rows = []
    for b in BATCHES:
        bid, ing, r = b["batch_id"], form[b["product_id"]], release.get(b["batch_id"])
        rows.append({"batch_id": bid, "code": b["batch_code"], "product": product[b["product_id"]],
                     "ingredient": ing["ingredient_name"], "therapeutic_class": ing["therapeutic_class"],
                     "rx": ing["requires_prescription"], "supplier": supplier[b["supplier_id"]],
                     "run_type": RUN[b["batch_type"]], "status": b["status"], "pack_count": b["pack_count"],
                     "batch_cost": b["batch_cost"], "tests": tests[bid], "failed_tests": failed[bid],
                     "release_date": r and r["release_date"], "expiry_date": r and r["expiry_date"],
                     "recalled": bid in recalled, "packs_on_hand": on_hand[bid], "warehouses": places[bid],
                     "packs_sold": sold[bid], "revenue": round(revenue[bid], 2), "packs_allocated": allocated[bid]})
    return rows

rows = batch_facts()
with open("batch_facts.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
per = defaultdict(lambda: [0, 0, 0, 0.0])
for r in rows:
    p = per[r["therapeutic_class"]]
    p[0] += 1
    p[1] += r["packs_on_hand"]
    p[2] += r["packs_sold"]
    p[3] += r["revenue"]
for k, (n, oh, sold, rev) in sorted(per.items(), key=lambda kv: -kv[1][3]):
    print(f"{k:16} batches {n:>3} on hand {oh:>6,} sold {sold:>5,} revenue {rev:>10,.2f}")

assert len(rows) == 240
assert sum(r["packs_on_hand"] for r in rows) == sum(i["quantity_on_hand"] for i in INVENTORY) == 87135
assert sum(r["failed_tests"] for r in rows) == 5 and sum(r["recalled"] for r in rows) == 4
assert sum(r["release_date"] is not None for r in rows) == 204
assert sum(r["packs_on_hand"] for r in rows if r["recalled"]) == 1876
print("all checks passed")
```

Output:

```text
Acid Reducer     batches  28 on hand  9,308 sold 2,538 revenue  30,881.36
Supplement       batches  56 on hand 19,904 sold 4,138 revenue  20,993.65
Antidepressant   batches  20 on hand  9,107 sold 2,337 revenue  19,488.85
Statin           batches  28 on hand  7,497 sold 2,020 revenue  19,360.66
Analgesic        batches  28 on hand 11,852 sold 2,816 revenue  15,114.51
Respiratory      batches  10 on hand  5,743 sold 1,402 revenue  14,012.42
Antihistamine    batches  20 on hand  5,356 sold 1,524 revenue  13,540.63
Antihypertensive batches  30 on hand 10,563 sold 2,468 revenue  12,736.22
Thyroid          batches  10 on hand  4,019 sold 1,049 revenue  11,343.48
Antidiabetic     batches  10 on hand  3,786 sold 1,202 revenue   6,107.43
all checks passed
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

```python
from collections import Counter, defaultdict
from novacrest_full import EMPLOYEES, INVENTORY, RECALLS, SALES_ORDER_LINES, SALES_ORDERS, TEMPERATURE_LOGS, WAREHOUSES
recalled = {r["batch_id"] for r in RECALLS}
ORDER = ["Quarantine", "Cold chain", "No QA", "OK"]

def flag(w):
    if w["quarantined_packs"] > 0:
        return "Quarantine"
    if w["excursions"] >= 2:
        return "Cold chain"
    if w["qa_staff"] == 0:
        return "No QA"
    return "OK"

def scorecard():
    on_hand, quarantined = Counter(), Counter()
    for i in INVENTORY:
        on_hand[i["warehouse_id"]] += i["quantity_on_hand"]
        if i["batch_id"] in recalled:
            quarantined[i["warehouse_id"]] += i["quantity_on_hand"]
    exc, max_t = Counter(), defaultdict(lambda: float("-inf"))
    for t in TEMPERATURE_LOGS:
        exc[t["warehouse_id"]] += t["is_excursion"]
        max_t[t["warehouse_id"]] = max(max_t[t["warehouse_id"]], t["temperature_c"])
    active, qa = Counter(), Counter()
    for e in EMPLOYEES:
        if e["employment_status"] == "Active":
            active[e["warehouse_id"]] += 1
            qa[e["warehouse_id"]] += e["job_title"].startswith("QA")
    wh_of = {o["sales_order_id"]: o["warehouse_id"] for o in SALES_ORDERS if o["order_status"] == "Shipped"}
    orders, value = defaultdict(set), defaultdict(float)
    for l in SALES_ORDER_LINES:
        wid = wh_of.get(l["sales_order_id"])
        if wid:
            orders[wid].add(l["sales_order_id"])
            value[wid] += l["quantity_packs"] * l["unit_price"]
    cards = []
    for w in WAREHOUSES:
        wid = w["warehouse_id"]
        c = {"warehouse": w["warehouse_name"], "capacity": w["capacity"], "packs_on_hand": on_hand[wid],
             "fill_pct": 100 * on_hand[wid] / w["capacity"], "excursions": exc[wid], "max_temp": max_t[wid],
             "active_staff": active[wid], "qa_staff": qa[wid], "orders_shipped": len(orders[wid]),
             "shipped_value": round(value[wid], 2), "quarantined_packs": quarantined[wid]}
        c["flag"] = flag(c)
        cards.append(c)
    return cards

cards = scorecard()
print(Counter(c["flag"] for c in cards))
for c in sorted((c for c in cards if c["flag"] != "OK"), key=lambda c: (ORDER.index(c["flag"]), -c["shipped_value"])):
    print(f"{c['warehouse']:36} {c['flag']:10} excursions {c['excursions']} QA {c['qa_staff']} "
          f"quarantined {c['quarantined_packs']:>3} shipped {c['shipped_value']:>8,.2f}")

assert len(cards) == 50 and sum(c["quarantined_packs"] for c in cards) == 1876
assert sum(c["excursions"] for c in cards) == 41
assert sum(c["flag"] == "Quarantine" for c in cards) == len({i["warehouse_id"] for i in INVENTORY if i["batch_id"] in recalled})
assert flag({"quarantined_packs": 0, "excursions": 2, "qa_staff": 0}) == "Cold chain"
print("all checks passed")
```

Output:

```text
Counter({'OK': 31, 'Cold chain': 8, 'Quarantine': 8, 'No QA': 3})
Portland Regional Medicine Depot     Quarantine excursions 1 QA 0 quarantined  52 shipped 7,162.55
Austin Regional Medicine Depot       Quarantine excursions 1 QA 2 quarantined  52 shipped 5,887.30
Boston Pharma Distribution           Quarantine excursions 2 QA 1 quarantined 410 shipped 2,964.07
Madison Regional Medicine Depot      Quarantine excursions 1 QA 1 quarantined  87 shipped 2,408.79
Nashville Pharma Distribution        Quarantine excursions 0 QA 1 quarantined 389 shipped 1,645.20
Raleigh Regional Medicine Depot      Quarantine excursions 1 QA 1 quarantined  87 shipped 1,124.35
Charlotte Pharma Distribution        Quarantine excursions 0 QA 2 quarantined 389 shipped 1,033.23
Atlanta Pharma Distribution          Quarantine excursions 0 QA 3 quarantined 410 shipped   787.21
Miami Pharma Distribution            Cold chain excursions 2 QA 1 quarantined   0 shipped 8,838.46
Phoenix Regional Medicine Depot      Cold chain excursions 3 QA 1 quarantined   0 shipped 3,690.48
Austin Pharma Distribution           Cold chain excursions 3 QA 2 quarantined   0 shipped 3,004.62
Seattle Pharma Distribution          Cold chain excursions 2 QA 2 quarantined   0 shipped 2,936.39
Tulsa Regional Medicine Depot        Cold chain excursions 2 QA 1 quarantined   0 shipped 2,740.61
Columbus Pharma Distribution         Cold chain excursions 3 QA 3 quarantined   0 shipped 2,480.13
Atlanta Regional Medicine Depot      Cold chain excursions 2 QA 1 quarantined   0 shipped 2,308.14
Denver Regional Medicine Depot       Cold chain excursions 2 QA 2 quarantined   0 shipped     0.00
Omaha Regional Medicine Depot        No QA      excursions 1 QA 0 quarantined   0 shipped 3,846.22
Madison Pharma Distribution          No QA      excursions 1 QA 0 quarantined   0 shipped 1,215.03
Omaha Pharma Distribution            No QA      excursions 1 QA 0 quarantined   0 shipped   834.72
all checks passed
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

```python
from collections import defaultdict
from datetime import date
from novacrest_full import BATCH_RELEASES, BATCHES, QUALITY_TESTS, RECALLS, SUPPLIERS

def near_miss(q):
    width = q["upper_limit"] - q["lower_limit"]
    low_near = q["lower_limit"] > 0 and q["result_value"] - q["lower_limit"] < 0.10 * width
    return q["test_result"] == "Pass" and (low_near or q["upper_limit"] - q["result_value"] < 0.10 * width)

def supplier_quality():
    tests = defaultdict(list)
    for q in QUALITY_TESTS:
        tests[q["batch_id"]].append(q)
    release = {r["batch_id"]: r["release_date"] for r in BATCH_RELEASES}
    recalled = {r["batch_id"] for r in RECALLS}
    acc = defaultdict(lambda: {"batches": 0, "tested": 0, "clean": 0, "failed": 0, "near": 0, "days": [], "recalls": 0})
    for b in BATCHES:
        a, ts = acc[b["supplier_id"]], tests[b["batch_id"]]
        a["batches"] += 1
        if ts:
            a["tested"] += 1
            fails = sum(q["test_result"] == "Fail" for q in ts)
            a["clean"] += fails == 0
            a["failed"] += fails
            a["near"] += sum(near_miss(q) for q in ts)
        if b["batch_id"] in release:
            a["days"].append((date.fromisoformat(release[b["batch_id"]])
                              - date.fromisoformat(b["manufacture_date"])).days)
        a["recalls"] += b["batch_id"] in recalled
    rows = []
    for s in SUPPLIERS:
        a = acc[s["supplier_id"]]
        fpy = 100 * a["clean"] / a["tested"] if a["tested"] else None
        rows.append({"supplier": s["supplier_name"], "batches": a["batches"], "tested_batches": a["tested"],
                     "first_pass_yield": fpy, "failed_tests": a["failed"],
                     "avg_days_to_release": sum(a["days"]) / len(a["days"]) if a["days"] else None,
                     "recalls": a["recalls"], "near_misses": a["near"],
                     "score": (fpy if fpy is not None else 100) - 20 * a["recalls"] - 2 * a["near"]})
    return rows

rows = supplier_quality()
for r in sorted(rows, key=lambda r: (r["score"], r["supplier"]))[:10]:
    print(f"{r['supplier']:34} FPY {r['first_pass_yield']:5.1f}% failed {r['failed_tests']} recalls {r['recalls']} "
          f"near {r['near_misses']} score {r['score']:.0f}")

assert len(rows) == 50 and sum(r["batches"] for r in rows) == 240
worst = min(rows, key=lambda r: (r["score"], r["supplier"]))
assert worst["supplier"] == "Maple Ridge Pharmaceuticals" and worst["score"] == 58
assert sum(r["recalls"] for r in rows) == 4 and sum(r["failed_tests"] for r in rows) == 5
print("all checks passed")
```

Output:

```text
Maple Ridge Pharmaceuticals        FPY  80.0% failed 1 recalls 1 near 1 score 58
Pine Valley Health Distribution    FPY 100.0% failed 0 recalls 1 near 2 score 76
Clearwater Pharmaceuticals         FPY  80.0% failed 1 recalls 0 near 0 score 80
Pine Valley Pharmaceuticals        FPY  80.0% failed 1 recalls 0 near 0 score 80
Redwood Pharmaceuticals            FPY  80.0% failed 1 recalls 0 near 0 score 80
Silver Birch Pharmaceuticals       FPY  80.0% failed 1 recalls 0 near 0 score 80
Summit Ridge Pharmaceuticals       FPY 100.0% failed 0 recalls 1 near 0 score 80
Willow Brook Health Distribution   FPY 100.0% failed 0 recalls 1 near 0 score 80
Northstar Health Distribution      FPY 100.0% failed 0 recalls 0 near 2 score 96
Prairie Creek Health Distribution  FPY 100.0% failed 0 recalls 0 near 2 score 96
all checks passed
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

```python
from collections import Counter
from novacrest_full import BATCHES, INVENTORY, PRODUCTS, RECALLS, SALES_ORDER_LINES, SALES_ORDERS

def available_to_promise():
    recalled = {r["batch_id"] for r in RECALLS}
    product_of = {b["batch_id"]: b["product_id"] for b in BATCHES}
    on_hand, quarantined = Counter(), Counter()
    for i in INVENTORY:
        (quarantined if i["batch_id"] in recalled else on_hand)[product_of[i["batch_id"]]] += i["quantity_on_hand"]
    status = {o["sales_order_id"]: o["order_status"] for o in SALES_ORDERS}
    shipped, allocated = Counter(), Counter()
    for l in SALES_ORDER_LINES:
        s = status[l["sales_order_id"]]
        if s == "Shipped":
            shipped[product_of[l["batch_id"]]] += l["quantity_packs"]
        elif s == "Open":
            allocated[product_of[l["batch_id"]]] += l["quantity_packs"]
    rows = []
    for p in PRODUCTS:
        pid = p["product_id"]
        if pid not in on_hand and pid not in quarantined:
            continue
        available = on_hand[pid] - shipped[pid] - allocated[pid]
        per_month = shipped[pid] / 3
        rows.append({"code": p["product_code"], "product": p["product_name"], "on_hand": on_hand[pid],
                     "quarantined": quarantined[pid], "shipped": shipped[pid], "open_allocated": allocated[pid],
                     "available": available, "per_month": per_month,
                     "months_of_supply": available / per_month if per_month else None})
    return rows

atp = available_to_promise()
tight = sorted((r for r in atp if r["months_of_supply"] is not None), key=lambda r: (r["months_of_supply"], r["code"]))
for r in tight[:10]:
    print(f"{r['code']} {r['product'][:34]:34} available {r['available']:>5} per month {r['per_month']:6.1f} "
          f"supply {r['months_of_supply']:.1f} months")

assert tight[0]["code"] == "PH-00032" and round(tight[0]["months_of_supply"], 1) == 1.4
assert sum(r["on_hand"] + r["quarantined"] for r in atp) == 87135
assert all(r["available"] >= 0 for r in atp)
print("all checks passed")
```

Output:

```text
PH-00032 Rosuvastatin 10mg tablet - 30 coun available   228 per month  159.3 supply 1.4 months
PH-00049 Pravastatin 20mg tablet - 30 count available   268 per month  115.3 supply 2.3 months
PH-00006 Cetirizine 10mg tablet - 30 count  available   412 per month  166.0 supply 2.5 months
PH-00048 Pantoprazole 40mg tablet - 30 coun available   460 per month  170.3 supply 2.7 months
PH-00009 Omeprazole 10mg tablet - 30 count  available   586 per month  202.0 supply 2.9 months
PH-00039 Montelukast 5mg tablet - 30 count  available  1562 per month  392.3 supply 4.0 months
PH-00022 Metformin 850mg tablet - 30 count  available   841 per month  208.3 supply 4.0 months
PH-00013 Vitamin D3 1000IU tablet - 30 coun available   555 per month  136.3 supply 4.1 months
PH-00002 Acetaminophen 500mg tablet - 30 co available  1358 per month  293.0 supply 4.6 months
PH-00004 Ibuprofen 400mg tablet - 30 count  available   579 per month  121.0 supply 4.8 months
all checks passed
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

```python
import csv
from collections import defaultdict
from datetime import date
from novacrest_full import (ACTIVE_INGREDIENTS, BATCH_RELEASES, BATCHES, CUSTOMERS, PRODUCT_FORMULATIONS,
                            SALES_ORDER_LINES, SALES_ORDERS)

def customer_360():
    rx = {i["ingredient_id"]: i["requires_prescription"] for i in ACTIVE_INGREDIENTS}
    product_rx = {f["product_id"]: rx[f["ingredient_id"]] for f in PRODUCT_FORMULATIONS}
    product_of = {b["batch_id"]: b["product_id"] for b in BATCHES}
    expiry = {r["batch_id"]: r["expiry_date"] for r in BATCH_RELEASES}
    order = {o["sales_order_id"]: o for o in SALES_ORDERS}
    acc = defaultdict(lambda: {"orders": set(), "shipped": set(), "cancelled": set(), "shipped_value": 0.0,
                               "rx_value": 0.0, "open_value": 0.0, "products": set(), "short": 0, "dates": []})
    for o in SALES_ORDERS:
        a = acc[o["customer_id"]]
        a["orders"].add(o["sales_order_id"])
        a["dates"].append(o["order_date"])
        if o["order_status"] == "Shipped":
            a["shipped"].add(o["sales_order_id"])
        elif o["order_status"] == "Cancelled":
            a["cancelled"].add(o["sales_order_id"])
    for l in SALES_ORDER_LINES:
        o = order[l["sales_order_id"]]
        a, pid, v = acc[o["customer_id"]], product_of[l["batch_id"]], l["quantity_packs"] * l["unit_price"]
        a["products"].add(pid)
        d = date.fromisoformat(o["order_date"])
        a["short"] += expiry[l["batch_id"]] < d.replace(year=d.year + 1).isoformat()
        if o["order_status"] == "Shipped":
            a["shipped_value"] += v
            a["rx_value"] += v if product_rx[pid] else 0
        elif o["order_status"] == "Open":
            a["open_value"] += v
    rows = []
    for c in CUSTOMERS:
        a = acc[c["customer_id"]]
        rows.append({"customer": c["customer_name"], "customer_type": c["customer_type"], "state": c["state"],
                     "orders": len(a["orders"]), "shipped_orders": len(a["shipped"]),
                     "shipped_value": round(a["shipped_value"], 2), "open_value": round(a["open_value"], 2),
                     "cancelled_orders": len(a["cancelled"]),
                     "rx_share": round(100 * a["rx_value"] / a["shipped_value"], 1) if a["shipped_value"] else None,
                     "products": len(a["products"]), "short_dated_lines": a["short"],
                     "first_order": min(a["dates"], default=None), "last_order": max(a["dates"], default=None)})
    return rows

rows = customer_360()
with open("customer_360.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
per = defaultdict(lambda: [0, 0, 0.0])
with open("customer_360.csv", newline="", encoding="utf-8") as f:
    for r in csv.DictReader(f):
        p = per[r["customer_type"]]
        p[0] += 1
        p[1] += r["orders"] == "0"
        p[2] += float(r["shipped_value"])
for t, (n, none, v) in sorted(per.items(), key=lambda kv: -kv[1][2]):
    print(f"{t:11} {n} customers, {none} without orders, shipped {v:>10,.2f}")

assert len(rows) == 80 and sum(r["orders"] == 0 for r in rows) == 2
assert sum(r["orders"] for r in rows) == len(SALES_ORDERS)
assert sum(r["short_dated_lines"] for r in rows) == 50
assert len(list(csv.DictReader(open("customer_360.csv", newline="", encoding="utf-8")))) == 80
print("all checks passed")
```

Output:

```text
Pharmacy    20 customers, 0 without orders, shipped  43,222.21
Wholesaler  20 customers, 1 without orders, shipped  42,019.10
Clinic      20 customers, 1 without orders, shipped  40,774.03
Hospital    20 customers, 0 without orders, shipped  37,563.87
all checks passed
```
