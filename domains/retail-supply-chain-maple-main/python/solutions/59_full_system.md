# 59 · Full Source System (all 18 tables) — instructor solutions

[Instructor index](README.md) · [Student questions](../questions/59_full_system.md) · Source: [59_full_system.py](59_full_system.py)

Reference answers only: any answer that produces the same result is acceptable. Output shown is from an actual run against `maplemain_supply_full.py`.

## Beginner

### FULL-B01 · Exploring the tables

Import the module and print every table name with its row count, largest first, and the total. Use
`vars(maplemain_supply_full)` and keep only the upper-case names that hold a list.

```python
import maplemain_supply_full
tables = {n: rows for n, rows in vars(maplemain_supply_full).items() if n.isupper() and isinstance(rows, list)}
for name, rows in sorted(tables.items(), key=lambda kv: -len(kv[1])):
    print(f"{name:30} {len(rows):>5}")
print("total", sum(len(r) for r in tables.values()))
```

Output:

```text
STOCK_MOVEMENT_STATUS_HISTORY    672
MATERIAL_USAGE                   440
STOCK_MOVEMENTS                  240
BILL_OF_MATERIALS                200
EMPLOYEES                        199
PRODUCTION_ORDERS                120
PURCHASE_ORDER_LINES             106
SUPPLIER_PRODUCTS                103
PRODUCTS                         100
STOCK_BALANCES                   100
DISPATCH_DESTINATIONS            100
PURCHASE_ORDERS                   75
MATERIALS                         60
CYCLE_COUNTS                      60
WAREHOUSES                        50
SUPPLIERS                         50
QUALITY_INSPECTIONS               50
STORES                            50
total 2775
```

### FULL-B02 · Lookups by key

Build `warehouse_by_code` from WAREHOUSES and index EMPLOYEES by `warehouse_id` (dict of lists). Print for
`WH-0001`, `WH-0025` and `WH-0050` the name, region, number of staff and the name of its Warehouse Manager.

```python
from collections import defaultdict
from maplemain_supply_full import EMPLOYEES, WAREHOUSES
warehouse_by_code = {w["warehouse_code"]: w for w in WAREHOUSES}
staff = defaultdict(list)
for e in EMPLOYEES:
    staff[e["warehouse_id"]].append(e)
for code in ("WH-0001", "WH-0025", "WH-0050"):
    w = warehouse_by_code[code]
    team = staff[w["warehouse_id"]]
    boss = next((f"{e['first_name']} {e['last_name']}" for e in team if e["job_title"] == "Warehouse Manager"), "-")
    print(code, w["warehouse_name"], w["region"], len(team), "staff, manager", boss)
```

Output:

```text
WH-0001 Chicago Fulfillment Center North 5 staff, manager Elijah Garcia
WH-0025 Pittsburgh Fulfillment Center East 5 staff, manager Lucas Ahmed
WH-0050 Pittsburgh Store Replenishment Depot East 4 staff, manager Lucas Foster
```

### FULL-B03 · Counting movements

Count STOCK_MOVEMENTS per (`movement_category`, `direction`, `status`) with `collections.Counter`, and print the
category as Receipt, Dispatch or Return.

```python
from collections import Counter
from maplemain_supply_full import STOCK_MOVEMENTS
names = {"A": "Receipt", "B": "Dispatch", "C": "Return"}
for (cat, direction, status), n in sorted(Counter(
        (m["movement_category"], m["direction"], m["status"]) for m in STOCK_MOVEMENTS).items()):
    print(f"{names[cat]:9} {direction:4} {status:8} {n:>4}")
```

Output:

```text
Receipt   IN   Closed    100
Dispatch  OUT  Closed    100
Return    IN   Closed      4
Return    IN   Open       24
Return    IN   Pending    12
```

### FULL-B04 · Bought and made

Per `sourcing` in PRODUCTS: products, the cheapest, the dearest and the average `unit_cost` (two decimals).

```python
from collections import defaultdict
from maplemain_supply_full import PRODUCTS
costs = defaultdict(list)
for p in PRODUCTS:
    costs[p["sourcing"]].append(p["unit_cost"])
for s, c in sorted(costs.items()):
    print(f"{s:7} {len(c):>3} min {min(c):.2f} max {max(c):.2f} avg {sum(c) / len(c):.2f}")
```

Output:

```text
Bought   50 min 5.77 max 28.97 avg 15.09
Made     50 min 6.32 max 18.38 avg 12.99
```

### FULL-B05 · Supplier lead times

Show how many SUPPLIERS have each `lead_time_days`, shortest first, and name the suppliers with the longest one.

```python
from collections import Counter
from maplemain_supply_full import SUPPLIERS
for days, n in sorted(Counter(s["lead_time_days"] for s in SUPPLIERS).items()):
    print(f"{days:>3} days  {n}")
longest = max(s["lead_time_days"] for s in SUPPLIERS)
print("longest:", ", ".join(s["supplier_name"] for s in SUPPLIERS if s["lead_time_days"] == longest))
```

Output:

```text
  2 days  1
  3 days  9
  5 days  9
  7 days  11
 10 days  8
 14 days  5
 21 days  7
longest: Blue Heron Home Goods, Maple Ridge Home Goods, Juniper Hill Home Goods, Laurel Creek Home Goods, Lakeview Home Goods, Summit Ridge Retail Supply, Willow Brook Retail Supply
```

### FULL-B06 · Recipes

From BILL_OF_MATERIALS, count the recipe lines per product and how many products have 1, 2, 3 ... lines. Then count
the recipes each of the MATERIALS appears in, show how many materials appear in 1, 2, 3 ... recipes, and list the
materials used in no recipe.

```python
from collections import Counter
from maplemain_supply_full import BILL_OF_MATERIALS, MATERIALS
lines = Counter(b["product_id"] for b in BILL_OF_MATERIALS)
print("lines per recipe:", sorted(Counter(lines.values()).items()), "| recipes:", len(lines))
uses = Counter(b["material_id"] for b in BILL_OF_MATERIALS)
print("recipes per material:", sorted(Counter(uses[m["material_id"]] for m in MATERIALS).items()))
unused = [m["material_name"] for m in MATERIALS if not uses[m["material_id"]]]
print("unused materials:", len(unused), unused[:5])
```

Output:

```text
lines per recipe: [(4, 50)] | recipes: 50
recipes per material: [(3, 40), (4, 20)]
unused materials: 0 []
```

### FULL-B07 · Production runs

Per `production_status` in PRODUCTION_ORDERS: runs, planned units and planned cost (two decimals). Check that only
Completed runs have a `completed_date`.

```python
from collections import defaultdict
from maplemain_supply_full import PRODUCTION_ORDERS
agg = defaultdict(lambda: [0, 0, 0.0])
for p in PRODUCTION_ORDERS:
    a = agg[p["production_status"]]
    a[0] += 1
    a[1] += p["planned_units"]
    a[2] += p["planned_cost"]
for s, (n, units, cost) in sorted(agg.items()):
    print(f"{s:10} {n:>3} runs {units:>6} units {cost:>10.2f}")
print("completed_date only on Completed:",
      all((p["completed_date"] is not None) == (p["production_status"] == "Completed") for p in PRODUCTION_ORDERS))
```

Output:

```text
Completed   96 runs  10380 units   96767.16
InProgress  14 runs   1560 units   10997.82
Planned     10 runs   1400 units   10181.36
completed_date only on Completed: True
```

### FULL-B08 · Purchase orders

Count PURCHASE_ORDERS per `po_status`, then the PURCHASE_ORDER_LINES per order: how many orders have 1, 2, 3 ...
lines.

```python
from collections import Counter
from maplemain_supply_full import PURCHASE_ORDER_LINES, PURCHASE_ORDERS
print(Counter(p["po_status"] for p in PURCHASE_ORDERS).most_common())
per_po = Counter(l["purchase_order_id"] for l in PURCHASE_ORDER_LINES)
print("lines per order:", sorted(Counter(per_po.values()).items()))
```

Output:

```text
[('Received', 50), ('Confirmed', 25)]
lines per order: [(1, 54), (2, 11), (3, 10)]
```

### FULL-B09 · Goods-in inspections

For QUALITY_INSPECTIONS: count per `inspection_result`, the total sample and defects, and the overall defect rate in
percent (two decimals).

```python
from collections import Counter
from maplemain_supply_full import QUALITY_INSPECTIONS
print(Counter(q["inspection_result"] for q in QUALITY_INSPECTIONS).most_common())
sample = sum(q["sample_size"] for q in QUALITY_INSPECTIONS)
defects = sum(q["defects_found"] for q in QUALITY_INSPECTIONS)
print(f"sample {sample}, defects {defects}, rate {100 * defects / sample:.2f}%")
```

Output:

```text
[('AcceptedWithDefects', 26), ('Accepted', 24)]
sample 1000, defects 58, rate 5.80%
```

### FULL-B10 · Movements per month

Count the movements per month (the first seven characters of `movement_date`) and category, as one line per month
with the receipts, dispatches and returns.

```python
from collections import Counter
from maplemain_supply_full import STOCK_MOVEMENTS
c = Counter((m["movement_date"][:7], m["movement_category"]) for m in STOCK_MOVEMENTS)
print("month    receipts dispatches returns")
for month in sorted({k[0] for k in c}):
    print(f"{month}  {c[month, 'A']:>8} {c[month, 'B']:>10} {c[month, 'C']:>7}")
```

Output:

```text
month    receipts dispatches returns
2024-01        21          0       0
2024-02        19          0       0
2024-03        20          0       0
2024-04        20          0       0
2024-05        20          0       0
2024-06         0         20       0
2024-07         0         20       0
2024-08         0         20       0
2024-09         0         20       0
2024-10         0         20       0
2024-11         0          0      20
2024-12         0          0      20
```

### FULL-B11 · Approved suppliers per product

From SUPPLIER_PRODUCTS, count the approved suppliers per product and show how many products have 1, 2 or more.
List the products with more than one, with their supplier codes.

```python
from collections import Counter, defaultdict
from maplemain_supply_full import PRODUCTS, SUPPLIER_PRODUCTS, SUPPLIERS
code = {s["supplier_id"]: s["supplier_code"] for s in SUPPLIERS}
by_product = defaultdict(list)
for sp in SUPPLIER_PRODUCTS:
    by_product[sp["product_id"]].append(code[sp["supplier_id"]])
print(sorted(Counter(len(v) for v in by_product.values()).items()), "| products:", len(by_product))
sku = {p["product_id"]: p["sku"] for p in PRODUCTS}
for pid, codes in sorted(by_product.items()):
    if len(codes) > 1:
        print(sku[pid], codes)
```

Output:

```text
[(1, 17), (2, 19), (3, 10), (4, 3), (6, 1)] | products: 50
HOME-00001 ['SUP-0001', 'SUP-0019', 'SUP-0010', 'SUP-0044']
HOME-00002 ['SUP-0002', 'SUP-0011']
HOME-00004 ['SUP-0004', 'SUP-0019']
HOME-00005 ['SUP-0005', 'SUP-0037']
HOME-00008 ['SUP-0008', 'SUP-0024', 'SUP-0016']
HOME-00010 ['SUP-0010', 'SUP-0049']
HOME-00011 ['SUP-0011', 'SUP-0007']
HOME-00012 ['SUP-0012', 'SUP-0011']
HOME-00014 ['SUP-0014', 'SUP-0007']
HOME-00016 ['SUP-0016', 'SUP-0009', 'SUP-0002', 'SUP-0025', 'SUP-0008', 'SUP-0020']
HOME-00017 ['SUP-0017', 'SUP-0032']
HOME-00019 ['SUP-0019', 'SUP-0008']
HOME-00020 ['SUP-0020', 'SUP-0041', 'SUP-0025']
HOME-00021 ['SUP-0021', 'SUP-0024', 'SUP-0023', 'SUP-0008']
HOME-00022 ['SUP-0022', 'SUP-0002', 'SUP-0013', 'SUP-0008']
HOME-00023 ['SUP-0023', 'SUP-0019']
HOME-00024 ['SUP-0024', 'SUP-0002', 'SUP-0046']
HOME-00025 ['SUP-0025', 'SUP-0002', 'SUP-0037']
HOME-00027 ['SUP-0027', 'SUP-0009']
HOME-00031 ['SUP-0031', 'SUP-0019', 'SUP-0023']
HOME-00034 ['SUP-0034', 'SUP-0046']
HOME-00035 ['SUP-0035', 'SUP-0016']
HOME-00036 ['SUP-0036', 'SUP-0011', 'SUP-0046']
HOME-00037 ['SUP-0037', 'SUP-0002']
HOME-00039 ['SUP-0039', 'SUP-0019', 'SUP-0025']
HOME-00040 ['SUP-0040', 'SUP-0011', 'SUP-0044']
HOME-00042 ['SUP-0042', 'SUP-0010', 'SUP-0041']
HOME-00043 ['SUP-0043', 'SUP-0004']
HOME-00044 ['SUP-0044', 'SUP-0010', 'SUP-0037']
HOME-00045 ['SUP-0045', 'SUP-0009']
HOME-00046 ['SUP-0046', 'SUP-0020']
HOME-00048 ['SUP-0048', 'SUP-0023']
HOME-00050 ['SUP-0001', 'SUP-0004']
```

### FULL-B12 · Below reorder level

Count the STOCK_BALANCES below their `reorder_level` per product `sourcing`, and print the five with the biggest
shortfall (reorder level − on hand).

```python
from collections import Counter
from maplemain_supply_full import PRODUCTS, STOCK_BALANCES
product = {p["product_id"]: p for p in PRODUCTS}
low = [b for b in STOCK_BALANCES if b["quantity_on_hand"] < b["reorder_level"]]
print(len(low), Counter(product[b["product_id"]]["sourcing"] for b in low))
for b in sorted(low, key=lambda b: b["quantity_on_hand"] - b["reorder_level"])[:5]:
    print(product[b["product_id"]]["sku"], "WH", b["warehouse_id"], b["quantity_on_hand"], "/", b["reorder_level"])
```

Output:

```text
40 Counter({'Bought': 22, 'Made': 18})
HOME-00012 WH 12 69 / 250
HOME-00035 WH 35 99 / 250
PL-00037 WH 37 116 / 250
PL-00006 WH 6 120 / 250
HOME-00008 WH 8 121 / 250
```

### FULL-B13 · Cycle count results

For CYCLE_COUNTS: counts that match the system quantity, counts below and above it, and the net difference in units.

```python
from maplemain_supply_full import CYCLE_COUNTS
diff = [c["counted_quantity"] - c["system_quantity"] for c in CYCLE_COUNTS]
print("match", sum(d == 0 for d in diff), "| short", sum(d < 0 for d in diff), "| over", sum(d > 0 for d in diff),
      "| net", sum(diff))
```

Output:

```text
match 42 | short 12 | over 6 | net -18
```

### FULL-B14 · Workflow transitions

Count the rows of STOCK_MOVEMENT_STATUS_HISTORY per (`from_status`, `to_status`) and say how many movements never
reached Closed.

```python
from collections import Counter
from maplemain_supply_full import STOCK_MOVEMENT_STATUS_HISTORY
for (a, b), n in Counter((h["from_status"], h["to_status"]) for h in STOCK_MOVEMENT_STATUS_HISTORY).most_common():
    print(f"{str(a):8} -> {b:8} {n}")
all_ids = {h["movement_id"] for h in STOCK_MOVEMENT_STATUS_HISTORY}
closed = {h["movement_id"] for h in STOCK_MOVEMENT_STATUS_HISTORY if h["to_status"] == "Closed"}
print("never closed:", len(all_ids - closed))
```

Output:

```text
None     -> Pending  240
Pending  -> Open     228
Open     -> Closed   204
never closed: 36
```

### FULL-B15 · Stores never supplied

Use a set of the `store_id` values in DISPATCH_DESTINATIONS to list the STORES that never received a dispatch, with
their city and region.

```python
from maplemain_supply_full import DISPATCH_DESTINATIONS, STORES
supplied = {d["store_id"] for d in DISPATCH_DESTINATIONS}
never = [s for s in STORES if s["store_id"] not in supplied]
print(len(supplied), "stores supplied,", len(never), "never")
for s in never:
    print(s["store_code"], s["store_name"], s["city"], s["region"])
```

Output:

```text
44 stores supplied, 6 never
ST-003 Maple & Main Seattle #1 Seattle West
ST-007 Maple & Main Phoenix #1 Phoenix West
ST-008 Maple & Main Portland #1 Portland West
ST-016 Maple & Main Raleigh #1 Raleigh South
ST-030 Maple & Main Atlanta #2 Atlanta South
ST-049 Maple & Main Baltimore #2 Baltimore East
```

## Intermediate

### FULL-I01 · Do the balances reconcile?

For every warehouse and product, opening quantity + the signed Closed movements (+ IN, − OUT) must equal
`quantity_on_hand`. Build the signed totals in a dict keyed by (`warehouse_id`, `product_id`) and print how many
balances reconcile and any that do not.

```python
from collections import defaultdict
from maplemain_supply_full import STOCK_BALANCES, STOCK_MOVEMENTS
net = defaultdict(int)
for m in STOCK_MOVEMENTS:
    if m["status"] == "Closed":
        net[m["warehouse_id"], m["product_id"]] += m["moved_units"] if m["direction"] == "IN" else -m["moved_units"]
bad = [b for b in STOCK_BALANCES
       if b["opening_quantity"] + net[b["warehouse_id"], b["product_id"]] != b["quantity_on_hand"]]
print(len(STOCK_BALANCES) - len(bad), "of", len(STOCK_BALANCES), "reconcile")
for b in bad:
    print("off:", b)
orphans = set(net) - {(b["warehouse_id"], b["product_id"]) for b in STOCK_BALANCES}
print("movements without a balance row:", len(orphans))
```

Output:

```text
100 of 100 reconcile
movements without a balance row: 0
```

### FULL-I02 · Movement values at standard cost

Check that every `movement_value` equals `moved_units` × the product's `unit_cost`. Use `Decimal(str(x))` so the
comparison is exact, and print the total value per category.

```python
from collections import defaultdict
from decimal import Decimal
from maplemain_supply_full import PRODUCTS, STOCK_MOVEMENTS
D = lambda x: Decimal(str(x))  # noqa: E731
cost = {p["product_id"]: D(p["unit_cost"]) for p in PRODUCTS}
off = [m for m in STOCK_MOVEMENTS if D(m["movement_value"]) != m["moved_units"] * cost[m["product_id"]]]
print("mismatches:", len(off))
total = defaultdict(Decimal)
for m in STOCK_MOVEMENTS:
    total[m["movement_category"]] += D(m["movement_value"])
print(dict(sorted(total.items())))
```

Output:

```text
mismatches: 0
{'A': Decimal('108764.28'), 'B': Decimal('30992.37'), 'C': Decimal('36023.11')}
```

### FULL-I03 · Planned cost from the recipe

Cost each recipe (Σ `quantity_per_unit` × material `unit_cost`) and check that `planned_cost` = recipe cost ×
`planned_units` for every run (to the cent). Then compare the recipe cost with the product `unit_cost`: print the
average ratio (three decimals).

```python
from collections import defaultdict
from maplemain_supply_full import BILL_OF_MATERIALS, MATERIALS, PRODUCTION_ORDERS, PRODUCTS
mat = {m["material_id"]: m["unit_cost"] for m in MATERIALS}
recipe = defaultdict(float)
for b in BILL_OF_MATERIALS:
    recipe[b["product_id"]] += b["quantity_per_unit"] * mat[b["material_id"]]
off = [p for p in PRODUCTION_ORDERS if abs(recipe[p["product_id"]] * p["planned_units"] - p["planned_cost"]) > 0.01]
print("runs off the recipe:", len(off), "of", len(PRODUCTION_ORDERS))
unit = {p["product_id"]: p["unit_cost"] for p in PRODUCTS}
ratios = [recipe[pid] / unit[pid] for pid in recipe]
print(f"recipe / unit cost: avg {sum(ratios) / len(ratios):.3f}, min {min(ratios):.3f}, max {max(ratios):.3f}")
```

Output:

```text
runs off the recipe: 0 of 120
recipe / unit cost: avg 0.741, min 0.741, max 0.741
```

### FULL-I04 · Material waste

For Completed runs, the standard use of a material is `quantity_per_unit` × `planned_units`. Sum MATERIAL_USAGE per
(run, material) and compare: print the total standard and actual quantity per material for the five materials with
the largest waste in percent.

```python
from collections import defaultdict
from maplemain_supply_full import BILL_OF_MATERIALS, MATERIAL_USAGE, MATERIALS, PRODUCTION_ORDERS
run = {p["production_order_id"]: p for p in PRODUCTION_ORDERS if p["production_status"] == "Completed"}
qpu = {(b["product_id"], b["material_id"]): b["quantity_per_unit"] for b in BILL_OF_MATERIALS}
std, used = defaultdict(float), defaultdict(float)
for u in MATERIAL_USAGE:
    p = run.get(u["production_order_id"])
    if p:
        used[u["material_id"]] += u["quantity_used"]
for p in run.values():
    for (pid, mid), q in qpu.items():
        if pid == p["product_id"]:
            std[mid] += q * p["planned_units"]
name = {m["material_id"]: m["material_name"] for m in MATERIALS}
waste = sorted(std, key=lambda m: -(used[m] - std[m]) / std[m])
for m in waste[:5]:
    print(f"{name[m]:40} std {std[m]:>8.2f} used {used[m]:>8.2f} waste {100 * (used[m] - std[m]) / std[m]:.2f}%")
```

Output:

```text
Sand Cotton Canvas - Recycled            std   529.40 used   551.68 waste 4.21%
Slate Polyester Thread - Heavy Duty      std  1680.00 used  1750.00 waste 4.17%
Sage Lining Fabric - Standard            std   294.00 used   304.74 waste 3.65%
Terracotta Lining Fabric - Heavy Duty    std   144.00 used   149.16 waste 3.58%
Terracotta Lining Fabric - Recycled      std   228.00 used   235.92 waste 3.47%
```

### FULL-I05 · Were the receipts on time?

Join each received PO line to its receipt movement (`receipt_movement_id`) and its order. Count the lines received
early, on time and late against `expected_date`, then how many lines were late by 1, 2, 3 ... days. Use
`date.fromisoformat`.

```python
from collections import Counter
from datetime import date
from maplemain_supply_full import PURCHASE_ORDER_LINES, PURCHASE_ORDERS, STOCK_MOVEMENTS
po = {p["purchase_order_id"]: p for p in PURCHASE_ORDERS}
mv = {m["movement_id"]: m for m in STOCK_MOVEMENTS}
days = [(date.fromisoformat(mv[l["receipt_movement_id"]]["movement_date"])
         - date.fromisoformat(po[l["purchase_order_id"]]["expected_date"])).days
        for l in PURCHASE_ORDER_LINES if l["receipt_movement_id"]]
print("received lines", len(days), "| early", sum(d < 0 for d in days), "| on time", days.count(0),
      "| late", sum(d > 0 for d in days))
print("days late:", sorted(Counter(d for d in days if d > 0).items()))
```

Output:

```text
received lines 50 | early 0 | on time 12 | late 38
days late: [(1, 12), (2, 11), (3, 15)]
```

### FULL-I06 · Paying above the contract price

Each PO line has a paid `unit_cost`; SUPPLIER_PRODUCTS holds the `contract_unit_cost` for that supplier and product.
Compute (paid − contract) × `ordered_units` per line with `Decimal`, and print the total overpaid and the three
largest lines.

```python
from decimal import Decimal
from maplemain_supply_full import PURCHASE_ORDER_LINES, PURCHASE_ORDERS, SUPPLIER_PRODUCTS
D = lambda x: Decimal(str(x))  # noqa: E731
supplier = {p["purchase_order_id"]: p["supplier_id"] for p in PURCHASE_ORDERS}
contract = {(s["supplier_id"], s["product_id"]): D(s["contract_unit_cost"]) for s in SUPPLIER_PRODUCTS}
rows = []
for l in PURCHASE_ORDER_LINES:
    c = contract.get((supplier[l["purchase_order_id"]], l["product_id"]))
    if c is not None:
        rows.append((l["ordered_units"] * (D(l["unit_cost"]) - c), l))
print("lines with a contract:", len(rows), "| above contract:", sum(r[0] > 0 for r in rows))
print("total overpaid:", sum(r[0] for r in rows))
for amount, l in sorted(rows, key=lambda r: -r[0])[:3]:
    print(l["po_line_id"], l["ordered_units"], "units at", l["unit_cost"], "->", amount)
```

Output:

```text
lines with a contract: 106 | above contract: 106
total overpaid: 2070.75
29 75 units at 23.17 -> 86.25
76 120 units at 14.47 -> 80.40
75 120 units at 20.01 -> 79.20
```

### FULL-I07 · Lines below the minimum order

Find the PO lines whose `ordered_units` are below the supplier's `min_order_units` for that product, with the PO
number, SKU, ordered units and the minimum.

```python
from maplemain_supply_full import PRODUCTS, PURCHASE_ORDER_LINES, PURCHASE_ORDERS, SUPPLIER_PRODUCTS
po = {p["purchase_order_id"]: p for p in PURCHASE_ORDERS}
sku = {p["product_id"]: p["sku"] for p in PRODUCTS}
minimum = {(s["supplier_id"], s["product_id"]): s["min_order_units"] for s in SUPPLIER_PRODUCTS}
below = [(po[l["purchase_order_id"]]["po_number"], sku[l["product_id"]], l["ordered_units"],
          minimum[po[l["purchase_order_id"]]["supplier_id"], l["product_id"]])
         for l in PURCHASE_ORDER_LINES
         if l["ordered_units"] < minimum.get((po[l["purchase_order_id"]]["supplier_id"], l["product_id"]), 0)]
print(len(below), "lines below the minimum")
for row in below:
    print(*row)
```

Output:

```text
6 lines below the minimum
PO-24-00002 HOME-00002 40 48
PO-24-00011 HOME-00011 35 48
PO-24-00056 HOME-00045 24 48
PO-24-00063 HOME-00035 24 48
PO-24-00067 HOME-00037 24 48
PO-24-00072 HOME-00012 24 48
```

### FULL-I08 · Dispatches by store region

Join DISPATCH_DESTINATIONS to the dispatch movements and to STORES. Per store region: stores supplied, dispatches,
units and value (two decimals).

```python
from collections import defaultdict
from maplemain_supply_full import DISPATCH_DESTINATIONS, STOCK_MOVEMENTS, STORES
mv = {m["movement_id"]: m for m in STOCK_MOVEMENTS}
store = {s["store_id"]: s for s in STORES}
agg = defaultdict(lambda: [set(), 0, 0, 0.0])
for d in DISPATCH_DESTINATIONS:
    m, a = mv[d["movement_id"]], agg[store[d["store_id"]]["region"]]
    a[0].add(d["store_id"])
    a[1] += 1
    a[2] += m["moved_units"]
    a[3] += m["movement_value"]
for region, (stores, n, units, value) in sorted(agg.items(), key=lambda kv: -kv[1][3]):
    print(f"{region:6} {len(stores):>3} stores {n:>4} dispatches {units:>5} units {value:>10.2f}")
```

Output:

```text
South   16 stores   36 dispatches   788 units   11079.51
North   12 stores   24 dispatches   453 units    7172.86
West     9 stores   24 dispatches   584 units    7089.28
East     7 stores   16 dispatches   420 units    5650.72
```

### FULL-I09 · How long production runs take

For Completed runs, the duration is `completed_date` − `start_date` in days. Print the count, mean, median and
longest duration with the `statistics` module, and the number of runs per duration.

```python
import statistics
from collections import Counter
from datetime import date
from maplemain_supply_full import PRODUCTION_ORDERS
days = [(date.fromisoformat(p["completed_date"]) - date.fromisoformat(p["start_date"])).days
        for p in PRODUCTION_ORDERS if p["production_status"] == "Completed"]
print(len(days), "runs | mean", round(statistics.mean(days), 2), "| median", statistics.median(days),
      "| longest", max(days))
print(sorted(Counter(days).items()))
```

Output:

```text
96 runs | mean 6.98 | median 7.0 | longest 11
[(3, 10), (4, 12), (5, 8), (6, 9), (7, 10), (8, 16), (9, 16), (10, 9), (11, 6)]
```

### FULL-I10 · Defects per supplier

Join QUALITY_INSPECTIONS to PURCHASE_ORDERS for the supplier. Per supplier: inspections, sample, defects and the
defect rate (two decimals). Print the five worst and how many suppliers were inspected.

```python
from collections import defaultdict
from maplemain_supply_full import PURCHASE_ORDERS, QUALITY_INSPECTIONS, SUPPLIERS
supplier = {p["purchase_order_id"]: p["supplier_id"] for p in PURCHASE_ORDERS}
name = {s["supplier_id"]: s["supplier_name"] for s in SUPPLIERS}
agg = defaultdict(lambda: [0, 0, 0])
for q in QUALITY_INSPECTIONS:
    a = agg[supplier[q["purchase_order_id"]]]
    a[0] += 1
    a[1] += q["sample_size"]
    a[2] += q["defects_found"]
print(len(agg), "suppliers inspected")
for sid, (n, sample, defects) in sorted(agg.items(), key=lambda kv: (-kv[1][2] / kv[1][1], name[kv[0]]))[:5]:
    print(f"{name[sid]:30} {n} inspections {defects}/{sample} = {100 * defects / sample:.2f}%")
```

Output:

```text
49 suppliers inspected
Blue Heron Home Goods          1 inspections 5/20 = 25.00%
Clearwater Retail Supply       1 inspections 5/20 = 25.00%
Stonebridge Retail Supply      1 inspections 5/20 = 25.00%
Summit Ridge Retail Supply     1 inspections 5/20 = 25.00%
Willow Brook Retail Supply     1 inspections 5/20 = 25.00%
```

### FULL-I11 · Warehouse teams

`manager_employee_id` points at another employee. Per warehouse count the staff; then count the employees whose
manager works at a different warehouse and the managers with the most direct reports.

```python
from collections import Counter
from maplemain_supply_full import EMPLOYEES
emp = {e["employee_id"]: e for e in EMPLOYEES}
sizes = Counter(e["warehouse_id"] for e in EMPLOYEES)
print("team sizes:", sorted(Counter(sizes.values()).items()))
managed = [e for e in EMPLOYEES if e["manager_employee_id"]]
print("with a manager:", len(managed), "| manager elsewhere:",
      sum(emp[e["manager_employee_id"]]["warehouse_id"] != e["warehouse_id"] for e in managed))
for mid, n in Counter(e["manager_employee_id"] for e in managed).most_common(3):
    m = emp[mid]
    print(m["first_name"], m["last_name"], m["job_title"], n, "reports")
```

Output:

```text
team sizes: [(3, 17), (4, 17), (5, 16)]
with a manager: 149 | manager elsewhere: 0
Elijah Garcia Warehouse Manager 4 reports
Sofia Brooks Warehouse Manager 4 reports
Elijah Robinson Warehouse Manager 4 reports
```

### FULL-I12 · Hours in each status

Sort the status history per movement by `changed_at`. The time a movement spent in a status runs from the change
into it to the next change. Per status: transitions measured and average hours (one decimal). Use
`datetime.fromisoformat` and `itertools.pairwise`.

```python
from collections import defaultdict
from datetime import datetime
from itertools import pairwise
from maplemain_supply_full import STOCK_MOVEMENT_STATUS_HISTORY
hist = defaultdict(list)
for h in STOCK_MOVEMENT_STATUS_HISTORY:
    hist[h["movement_id"]].append(h)
hours = defaultdict(list)
for rows in hist.values():
    rows.sort(key=lambda h: h["changed_at"])
    for a, b in pairwise(rows):
        hours[a["to_status"]].append(
            (datetime.fromisoformat(b["changed_at"]) - datetime.fromisoformat(a["changed_at"])).total_seconds() / 3600)
for status, h in hours.items():
    print(f"{status:8} {len(h):>4} {sum(h) / len(h):>8.1f} h")
```

Output:

```text
Pending   228     17.8 h
Open      204     18.8 h
```

### FULL-I13 · Returns not yet booked

Returns that are Open or Pending have not reached stock yet. Per warehouse with such returns: returns, units and
value; print the five largest by value and the overall totals.

```python
from collections import defaultdict
from maplemain_supply_full import STOCK_MOVEMENTS, WAREHOUSES
name = {w["warehouse_id"]: w["warehouse_name"] for w in WAREHOUSES}
agg = defaultdict(lambda: [0, 0, 0.0])
for m in STOCK_MOVEMENTS:
    if m["movement_category"] == "C" and m["status"] != "Closed":
        a = agg[m["warehouse_id"]]
        a[0] += 1
        a[1] += m["moved_units"]
        a[2] += m["movement_value"]
for wid, (n, units, value) in sorted(agg.items(), key=lambda kv: -kv[1][2])[:5]:
    print(f"{name[wid]:40} {n} {units:>4} {value:>9.2f}")
print("total:", sum(a[0] for a in agg.values()), "returns", sum(a[1] for a in agg.values()), "units",
      round(sum(a[2] for a in agg.values()), 2))
```

Output:

```text
Detroit Fulfillment Center               1   76   2201.72
Columbus Fulfillment Center              1   76   2201.72
Nashville Fulfillment Center             1   72   2085.84
Charlotte Fulfillment Center             1   59   1709.23
Seattle Store Replenishment Depot        1   73   1691.41
total: 36 returns 2282 units 34166.82
```

### FULL-I14 · Count accuracy by who counted

Join CYCLE_COUNTS to EMPLOYEES on `counted_by_employee_id`. Per job title of the counter: counts, counts that differ
and the absolute units of difference.

```python
from collections import defaultdict
from maplemain_supply_full import CYCLE_COUNTS, EMPLOYEES
title = {e["employee_id"]: e["job_title"] for e in EMPLOYEES}
agg = defaultdict(lambda: [0, 0, 0])
for c in CYCLE_COUNTS:
    d = c["counted_quantity"] - c["system_quantity"]
    a = agg[title[c["counted_by_employee_id"]]]
    a[0] += 1
    a[1] += d != 0
    a[2] += abs(d)
for t, (n, differ, units) in sorted(agg.items(), key=lambda kv: -kv[1][0]):
    print(f"{t:20} {n:>3} counts {differ:>3} differ {units:>4} units")
```

Output:

```text
Picker                15 counts   6 differ   11 units
Warehouse Manager     13 counts   4 differ    7 units
Receiving Clerk       10 counts   2 differ    4 units
Forklift Operator      9 counts   4 differ    9 units
Inventory Clerk        9 counts   1 differ    2 units
Shift Supervisor       4 counts   1 differ    1 units
```

### FULL-I15 · Who inspects the goods

Per job title of the inspector (`inspector_employee_id`): inspections, defects and the defect rate in percent (two
decimals). Also count the inspections signed by someone who does not work at the receiving warehouse of the PO.

```python
from collections import defaultdict
from maplemain_supply_full import EMPLOYEES, PURCHASE_ORDERS, QUALITY_INSPECTIONS
emp = {e["employee_id"]: e for e in EMPLOYEES}
po_wh = {p["purchase_order_id"]: p["warehouse_id"] for p in PURCHASE_ORDERS}
agg = defaultdict(lambda: [0, 0, 0])
other = 0
for q in QUALITY_INSPECTIONS:
    e = emp[q["inspector_employee_id"]]
    a = agg[e["job_title"]]
    a[0] += 1
    a[1] += q["defects_found"]
    a[2] += q["sample_size"]
    other += e["warehouse_id"] != po_wh[q["purchase_order_id"]]
for t, (n, defects, sample) in sorted(agg.items(), key=lambda kv: -kv[1][0]):
    print(f"{t:20} {n:>3} {defects:>3} {100 * defects / sample:>6.2f}%")
print("inspected by another warehouse:", other)
```

Output:

```text
Warehouse Manager     20  26   6.50%
Picker                 9  11   6.11%
Inventory Clerk        8   8   5.00%
Forklift Operator      5   8   8.00%
Receiving Clerk        4   2   2.50%
Shift Supervisor       4   3   3.75%
inspected by another warehouse: 0
```

## Advanced

### FULL-A01 · Completed runs with no stock receipt

A Completed production run should put its output into stock through a receipt movement with its
`production_order_id`. Find the Completed runs without one: count them, their planned units and value at the
product's `unit_cost`, per producing warehouse region.

```python
from collections import defaultdict
from maplemain_supply_full import PRODUCTION_ORDERS, PRODUCTS, STOCK_MOVEMENTS, WAREHOUSES
received = {m["production_order_id"] for m in STOCK_MOVEMENTS if m["production_order_id"]}
cost = {p["product_id"]: p["unit_cost"] for p in PRODUCTS}
region = {w["warehouse_id"]: w["region"] for w in WAREHOUSES}
missing = [p for p in PRODUCTION_ORDERS if p["production_status"] == "Completed"
           and p["production_order_id"] not in received]
agg = defaultdict(lambda: [0, 0, 0.0])
for p in missing:
    a = agg[region[p["warehouse_id"]]]
    a[0] += 1
    a[1] += p["planned_units"]
    a[2] += p["planned_units"] * cost[p["product_id"]]
print(len(missing), "completed runs without a receipt")
for r, (n, units, value) in sorted(agg.items()):
    print(f"{r:6} {n:>3} {units:>6} {value:>10.2f}")
```

Output:

```text
46 completed runs without a receipt
East     5    400    5245.20
North   12   1220   17527.40
South   18   2180   25655.00
West    11   1600   17990.00
```

### FULL-A02 · Buying from the cheapest approved supplier

For every PO line, compare the supplier used with the cheapest approved supplier of that product (lowest
`contract_unit_cost`). Count the lines bought from the cheapest one and, for the others, the extra cost of
(used contract − cheapest contract) × ordered units.

```python
from decimal import Decimal
from maplemain_supply_full import PURCHASE_ORDER_LINES, PURCHASE_ORDERS, SUPPLIER_PRODUCTS
D = lambda x: Decimal(str(x))  # noqa: E731
supplier = {p["purchase_order_id"]: p["supplier_id"] for p in PURCHASE_ORDERS}
offers = {}
for s in SUPPLIER_PRODUCTS:
    offers.setdefault(s["product_id"], {})[s["supplier_id"]] = D(s["contract_unit_cost"])
cheapest, extra = 0, Decimal(0)
for l in PURCHASE_ORDER_LINES:
    o = offers[l["product_id"]]
    used, best = o[supplier[l["purchase_order_id"]]], min(o.values())
    if used == best:
        cheapest += 1
    else:
        extra += (used - best) * l["ordered_units"]
print(cheapest, "of", len(PURCHASE_ORDER_LINES), "lines from the cheapest supplier; extra cost", extra)
```

Output:

```text
50 of 106 lines from the cheapest supplier; extra cost 772.07
```

### FULL-A03 · Net stock flow by month

Per month of Closed movements: units in, units out and net, with a running net from `itertools.accumulate`. Start
the running stock from the total opening quantity, so the last value must equal the total on hand.

```python
from collections import defaultdict
from itertools import accumulate
from maplemain_supply_full import STOCK_BALANCES, STOCK_MOVEMENTS
flow = defaultdict(lambda: [0, 0])
for m in STOCK_MOVEMENTS:
    if m["status"] == "Closed":
        flow[m["movement_date"][:7]][m["direction"] == "OUT"] += m["moved_units"]
months = sorted(flow)
opening = sum(b["opening_quantity"] for b in STOCK_BALANCES)
running = list(accumulate((flow[m][0] - flow[m][1] for m in months), initial=opening))[1:]
for m, r in zip(months, running):
    print(f"{m} in {flow[m][0]:>5} out {flow[m][1]:>5} net {flow[m][0] - flow[m][1]:>6} stock {r:>6}")
print("matches on hand:", running[-1] == sum(b["quantity_on_hand"] for b in STOCK_BALANCES))
```

Output:

```text
2024-01 in  1240 out     0 net   1240 stock  12738
2024-02 in  1047 out     0 net   1047 stock  13785
2024-03 in  1585 out     0 net   1585 stock  15370
2024-04 in  2160 out     0 net   2160 stock  17530
2024-05 in  1920 out     0 net   1920 stock  19450
2024-06 in     0 out   369 net   -369 stock  19081
2024-07 in     0 out   427 net   -427 stock  18654
2024-08 in     0 out   522 net   -522 stock  18132
2024-09 in     0 out   503 net   -503 stock  17629
2024-10 in     0 out   424 net   -424 stock  17205
2024-11 in   173 out     0 net    173 stock  17378
matches on hand: True
```

### FULL-A04 · Days between deliveries to a store

Collect the dispatch dates of each store, sort them and take the gaps between consecutive deliveries with
`itertools.pairwise`. Per store region: stores with a repeat delivery, the average gap (one decimal), shortest and
longest.

```python
from collections import defaultdict
from datetime import date
from itertools import pairwise
from maplemain_supply_full import DISPATCH_DESTINATIONS, STOCK_MOVEMENTS, STORES
mv = {m["movement_id"]: m for m in STOCK_MOVEMENTS}
region = {s["store_id"]: s["region"] for s in STORES}
dates = defaultdict(list)
for d in DISPATCH_DESTINATIONS:
    dates[d["store_id"]].append(date.fromisoformat(mv[d["movement_id"]]["movement_date"]))
gaps, stores = defaultdict(list), defaultdict(set)
for sid, ds in dates.items():
    for a, b in pairwise(sorted(ds)):
        gaps[region[sid]].append((b - a).days)
        stores[region[sid]].add(sid)
for r, g in sorted(gaps.items(), key=lambda kv: sum(kv[1]) / len(kv[1])):
    print(f"{r:6} {len(stores[r]):>3} stores avg {sum(g) / len(g):>5.1f} min {min(g)} max {max(g)}")
```

Output:

```text
West     6 stores avg  35.1 min 1 max 75
East     5 stores avg  35.3 min 1 max 82
South   12 stores avg  36.3 min 1 max 116
North   10 stores avg  57.8 min 1 max 122
```

### FULL-A05 · Months of cover

Per product: units on hand in all warehouses, units dispatched (Closed) in the five dispatch months and the months
of cover = on hand / (dispatched / 5), rounded half up to one decimal with `Decimal`. Print the ten products with the
least cover using `heapq.nsmallest`.

```python
import heapq
from collections import Counter
from decimal import ROUND_HALF_UP, Decimal
from maplemain_supply_full import PRODUCTS, STOCK_BALANCES, STOCK_MOVEMENTS
on_hand, sent = Counter(), Counter()
for b in STOCK_BALANCES:
    on_hand[b["product_id"]] += b["quantity_on_hand"]
for m in STOCK_MOVEMENTS:
    if m["movement_category"] == "B" and m["status"] == "Closed":
        sent[m["product_id"]] += m["moved_units"]
cover = [((Decimal(on_hand[p["product_id"]]) * 5 / sent[p["product_id"]]).quantize(Decimal("0.1"), ROUND_HALF_UP),
          p["sku"], p) for p in PRODUCTS if sent[p["product_id"]]]
for months, sku, p in heapq.nsmallest(10, cover):
    print(f"{sku} {p['product_name']:36} {p['sourcing']:6} {on_hand[p['product_id']]:>4} {sent[p['product_id']]:>3} {months:>5.1f}")
```

Output:

```text
PL-00025 Laundry Bag - Terracotta             Made     50  40   6.3
PL-00049 Storage Cube - Slate                 Made    120  39  15.4
HOME-00006 Insulated Water Bottle 750ml - Navy  Bought   69  22  15.7
HOME-00015 Canvas Daypack 20L - Terracotta      Bought   64  20  16.0
HOME-00026 LED Desk Lamp - Navy                 Bought  121  37  16.4
PL-00004 Canvas Tote - Slate                  Made    136  38  17.9
HOME-00035 A5 Hardcover Notebook - Terracotta   Bought   99  27  18.3
HOME-00016 Ceramic Coffee Mug 350ml - Navy      Bought  117  31  18.9
HOME-00012 Canvas Daypack 20L - Sage            Bought   69  17  20.3
PL-00020 Laptop Sleeve - Terracotta           Made    154  38  20.3
```

### FULL-A06 · Materials needed for open production

For Planned and InProgress runs, the materials still needed are recipe quantity × planned units minus what has
been used so far. Per material: runs, quantity still needed and its cost. Print the five most expensive and the
total cost.

```python
from collections import defaultdict
from maplemain_supply_full import BILL_OF_MATERIALS, MATERIAL_USAGE, MATERIALS, PRODUCTION_ORDERS
used = defaultdict(float)
for u in MATERIAL_USAGE:
    used[u["production_order_id"], u["material_id"]] += u["quantity_used"]
recipe = defaultdict(list)
for b in BILL_OF_MATERIALS:
    recipe[b["product_id"]].append(b)
mat = {m["material_id"]: m for m in MATERIALS}
need = defaultdict(lambda: [0, 0.0])
for p in PRODUCTION_ORDERS:
    if p["production_status"] in ("Planned", "InProgress"):
        for b in recipe[p["product_id"]]:
            n = need[b["material_id"]]
            n[0] += 1
            n[1] += b["quantity_per_unit"] * p["planned_units"] - used[p["production_order_id"], b["material_id"]]
cost = {m: q * mat[m]["unit_cost"] for m, (_, q) in need.items()}
for m in sorted(cost, key=cost.get, reverse=True)[:5]:
    print(f"{mat[m]['material_name']:40} {need[m][0]} runs {need[m][1]:>8.2f} {cost[m]:>9.2f}")
print(f"total {sum(cost.values()):.2f} for {len(need)} materials")
```

Output:

```text
Navy Cotton Canvas - Standard            2 runs   190.56   1410.14
Sage Cotton Canvas - Standard            3 runs   180.51   1335.77
Navy Cotton Canvas - Recycled            1 runs   141.60   1173.86
Sand Cotton Canvas - Recycled            1 runs   141.60   1173.86
Slate Cotton Canvas - Recycled           1 runs   141.60   1173.86
total 15579.45 for 60 materials
```

### FULL-A07 · Do late deliveries have more defects?

Mark each inspected purchase order late when any of its lines was received after `expected_date`. Compare the
defect rate (Σ defects / Σ sample, two decimals) of late and on-time orders.

```python
from collections import defaultdict
from maplemain_supply_full import PURCHASE_ORDER_LINES, PURCHASE_ORDERS, QUALITY_INSPECTIONS, STOCK_MOVEMENTS
po = {p["purchase_order_id"]: p for p in PURCHASE_ORDERS}
mv = {m["movement_id"]: m for m in STOCK_MOVEMENTS}
late = defaultdict(bool)
for l in PURCHASE_ORDER_LINES:
    if l["receipt_movement_id"]:
        late[l["purchase_order_id"]] |= mv[l["receipt_movement_id"]]["movement_date"] > po[l["purchase_order_id"]]["expected_date"]
agg = defaultdict(lambda: [0, 0, 0])
for q in QUALITY_INSPECTIONS:
    a = agg["late" if late[q["purchase_order_id"]] else "on time"]
    a[0] += 1
    a[1] += q["defects_found"]
    a[2] += q["sample_size"]
for k, (n, d, s) in agg.items():
    print(f"{k:8} {n:>3} orders {d}/{s} = {100 * d / s:.2f}%")
```

Output:

```text
on time   12 orders 14/240 = 5.83%
late      38 orders 44/760 = 5.79%
```

### FULL-A08 · Value by region and category

Pivot the Closed movement value into one row per warehouse region and one column per category (Receipt, Dispatch,
Return), with a total column and a total row. Format the numbers with thousands separators.

```python
from collections import defaultdict
from maplemain_supply_full import STOCK_MOVEMENTS, WAREHOUSES
region = {w["warehouse_id"]: w["region"] for w in WAREHOUSES}
cats = {"A": "Receipt", "B": "Dispatch", "C": "Return"}
pivot = defaultdict(lambda: defaultdict(float))
for m in STOCK_MOVEMENTS:
    if m["status"] == "Closed":
        pivot[region[m["warehouse_id"]]][cats[m["movement_category"]]] += m["movement_value"]
cols = list(cats.values())
print(f"{'Region':8}" + "".join(f"{c:>12}" for c in cols) + f"{'Total':>12}")
for r in sorted(pivot) + ["Total"]:
    row = pivot[r] if r != "Total" else {c: sum(pivot[x][c] for x in pivot if x != "Total") for c in cols}
    print(f"{r:8}" + "".join(f"{row[c]:>12,.2f}" for c in cols) + f"{sum(row[c] for c in cols):>12,.2f}")
```

Output:

```text
Region       Receipt    Dispatch      Return       Total
East       16,803.42    5,650.72      257.52   22,711.66
North      25,109.80    7,172.86      289.71   32,572.37
South      43,843.90   11,079.51      461.39   55,384.80
West       23,007.16    7,089.28      847.67   30,944.11
Total     108,764.28   30,992.37    1,856.29  141,612.94
```

### FULL-A09 · ABC analysis of dispatched value

Rank products by Closed dispatch value. Class A covers the products up to 80% of the cumulative value, B up to 95%,
C the rest. Print per class the products and their share of value (one decimal).

```python
from collections import Counter, defaultdict
from maplemain_supply_full import STOCK_MOVEMENTS
value = Counter()
for m in STOCK_MOVEMENTS:
    if m["movement_category"] == "B" and m["status"] == "Closed":
        value[m["product_id"]] += m["movement_value"]
total, running = sum(value.values()), 0.0
classes = defaultdict(lambda: [0, 0.0])
for pid, v in value.most_common():
    cls = "A" if running / total < 0.80 else "B" if running / total < 0.95 else "C"
    running += v
    classes[cls][0] += 1
    classes[cls][1] += v
for cls, (n, v) in sorted(classes.items()):
    print(f"{cls}: {n:>3} products {100 * v / total:>5.1f}% of value")
```

Output:

```text
A:  59 products  80.7% of value
B:  24 products  14.4% of value
C:  17 products   4.9% of value
```

### FULL-A10 · Shrinkage by warehouse

Value the cycle count differences at the product `unit_cost`. Per warehouse with a difference: counts, counts that
differ, net units and net value (two decimals). Print the five largest losses and the company total.

```python
from collections import defaultdict
from maplemain_supply_full import CYCLE_COUNTS, PRODUCTS, WAREHOUSES
cost = {p["product_id"]: p["unit_cost"] for p in PRODUCTS}
name = {w["warehouse_id"]: w["warehouse_name"] for w in WAREHOUSES}
agg = defaultdict(lambda: [0, 0, 0, 0.0])
for c in CYCLE_COUNTS:
    d = c["counted_quantity"] - c["system_quantity"]
    a = agg[c["warehouse_id"]]
    a[0] += 1
    a[1] += d != 0
    a[2] += d
    a[3] += d * cost[c["product_id"]]
losses = sorted((kv for kv in agg.items() if kv[1][1]), key=lambda kv: kv[1][3])
for wid, (n, differ, units, value) in losses[:5]:
    print(f"{name[wid]:40} {n} {differ} {units:>4} {value:>8.2f}")
print(f"total {sum(a[2] for a in agg.values())} units {sum(a[3] for a in agg.values()):.2f}")
```

Output:

```text
Seattle Store Replenishment Depot        1 1   -3   -69.51
Detroit Store Replenishment Depot        1 1   -3   -52.11
Madison Store Replenishment Depot        1 1   -2   -40.02
Charlotte Store Replenishment Depot      2 2   -2   -33.73
Charlotte Fulfillment Center             1 1   -3   -29.28
total -18 units -252.64
```

### FULL-A11 · Below reorder with nothing on order

For balances below their reorder level, check whether supply is on the way: units on Confirmed PO lines into that
warehouse (Bought) or Planned / InProgress runs for that warehouse (Made). Per sourcing: balances below reorder,
those with open supply and those with none.

```python
from collections import Counter, defaultdict
from maplemain_supply_full import (PRODUCTION_ORDERS, PRODUCTS, PURCHASE_ORDER_LINES, PURCHASE_ORDERS,
                                   STOCK_BALANCES)
po = {p["purchase_order_id"]: p for p in PURCHASE_ORDERS if p["po_status"] == "Confirmed"}
open_supply = Counter()
for l in PURCHASE_ORDER_LINES:
    if l["purchase_order_id"] in po:
        open_supply[po[l["purchase_order_id"]]["warehouse_id"], l["product_id"]] += l["ordered_units"]
for r in PRODUCTION_ORDERS:
    if r["production_status"] in ("Planned", "InProgress"):
        open_supply[r["warehouse_id"], r["product_id"]] += r["planned_units"]
sourcing = {p["product_id"]: p["sourcing"] for p in PRODUCTS}
agg = defaultdict(lambda: [0, 0, 0])
for b in STOCK_BALANCES:
    if b["quantity_on_hand"] < b["reorder_level"]:
        a = agg[sourcing[b["product_id"]]]
        a[0] += 1
        a[1 if open_supply[b["warehouse_id"], b["product_id"]] else 2] += 1
for s, (n, covered, nothing) in sorted(agg.items()):
    print(f"{s:7} below {n:>3} | open supply {covered:>3} | nothing on order {nothing:>3}")
```

Output:

```text
Bought  below  22 | open supply   1 | nothing on order  21
Made    below  18 | open supply   8 | nothing on order  10
```

### FULL-A12 · Receipts week by week

Build the 22 weeks from Monday 1 January to Sunday 2 June 2024 with `timedelta`, put each Closed receipt in its week
with `bisect` on the week starts, and print receipts, units and running units per week. Weeks without a receipt must
still appear.

```python
from bisect import bisect_right
from datetime import date, timedelta
from itertools import accumulate
from maplemain_supply_full import STOCK_MOVEMENTS
starts = [date(2024, 1, 1) + timedelta(weeks=i) for i in range(22)]
n, units = [0] * 22, [0] * 22
for m in STOCK_MOVEMENTS:
    d = date.fromisoformat(m["movement_date"])
    if m["movement_category"] == "A" and m["status"] == "Closed" and starts[0] <= d < starts[-1] + timedelta(7):
        w = bisect_right(starts, d) - 1
        n[w] += 1
        units[w] += m["moved_units"]
for i, (s, run) in enumerate(zip(starts, accumulate(units)), 1):
    print(f"{i:>2} {s} {n[i - 1]:>2} receipts {units[i - 1]:>4} units running {run:>5}")
```

Output:

```text
 1 2024-01-01  5 receipts  290 units running   290
 2 2024-01-08  5 receipts  305 units running   595
 3 2024-01-15  4 receipts  210 units running   805
 4 2024-01-22  5 receipts  278 units running  1083
 5 2024-01-29  4 receipts  284 units running  1367
 6 2024-02-05  5 receipts  217 units running  1584
 7 2024-02-12  5 receipts  297 units running  1881
 8 2024-02-19  4 receipts  226 units running  2107
 9 2024-02-26  5 receipts  322 units running  2429
10 2024-03-04  4 receipts  269 units running  2698
11 2024-03-11  5 receipts  334 units running  3032
12 2024-03-18  5 receipts  440 units running  3472
13 2024-03-25  4 receipts  400 units running  3872
14 2024-04-01  5 receipts  540 units running  4412
15 2024-04-08  4 receipts  500 units running  4912
16 2024-04-15  5 receipts  400 units running  5312
17 2024-04-22  4 receipts  360 units running  5672
18 2024-04-29  5 receipts  640 units running  6312
19 2024-05-06  5 receipts  500 units running  6812
20 2024-05-13  4 receipts  340 units running  7152
21 2024-05-20  5 receipts  560 units running  7712
22 2024-05-27  3 receipts  240 units running  7952
```

### FULL-A13 · Efficiency by producing warehouse

For Completed runs, compare the actual material cost (MATERIAL_USAGE quantity × material `unit_cost`) with
`planned_cost`. Per warehouse: runs, planned cost, actual cost and overrun in percent (two decimals). Print the five
largest overruns.

```python
from collections import defaultdict
from maplemain_supply_full import MATERIAL_USAGE, MATERIALS, PRODUCTION_ORDERS, WAREHOUSES
mat = {m["material_id"]: m["unit_cost"] for m in MATERIALS}
actual = defaultdict(float)
for u in MATERIAL_USAGE:
    actual[u["production_order_id"]] += u["quantity_used"] * mat[u["material_id"]]
name = {w["warehouse_id"]: w["warehouse_name"] for w in WAREHOUSES}
agg = defaultdict(lambda: [0, 0.0, 0.0])
for p in PRODUCTION_ORDERS:
    if p["production_status"] == "Completed" and p["production_order_id"] in actual:
        a = agg[p["warehouse_id"]]
        a[0] += 1
        a[1] += p["planned_cost"]
        a[2] += actual[p["production_order_id"]]
rows = sorted(agg.items(), key=lambda kv: (-(kv[1][2] - kv[1][1]) / kv[1][1], name[kv[0]]))
for wid, (n, plan, act) in rows[:5]:
    print(f"{name[wid]:40} {n} {plan:>9.2f} {act:>9.2f} {100 * (act - plan) / plan:>6.2f}%")
```

Output:

```text
Austin Fulfillment Center                2   1113.20   1159.96   4.20%
Miami Fulfillment Center                 2   1669.80   1734.93   3.90%
Boise Store Replenishment Depot          2   1319.89   1370.70   3.85%
Sacramento Store Replenishment Depot     1   1013.76   1052.07   3.78%
Seattle Store Replenishment Depot        2   3268.64   3389.42   3.70%
```

### FULL-A14 · Returns against dispatches

Per Bought product with returns: units dispatched (Closed), units returned (all statuses) and returned units as a
percent of dispatched (one decimal, None when never dispatched). Print the ten highest; products never dispatched
sort last.

```python
from collections import Counter
from maplemain_supply_full import PRODUCTS, STOCK_MOVEMENTS
sent, back = Counter(), Counter()
for m in STOCK_MOVEMENTS:
    if m["movement_category"] == "B" and m["status"] == "Closed":
        sent[m["product_id"]] += m["moved_units"]
    elif m["movement_category"] == "C":
        back[m["product_id"]] += m["moved_units"]
sku = {p["product_id"]: p["sku"] for p in PRODUCTS}
rows = [(sku[p], sent[p], back[p], round(100 * back[p] / sent[p], 1) if sent[p] else None) for p in back]
rows.sort(key=lambda r: (r[3] is None, -(r[3] or 0), r[0]))
for r in rows[:10]:
    print(*r)
print(len(rows), "products with returns")
```

Output:

```text
HOME-00008 7 73 1042.9
HOME-00032 6 58 966.7
HOME-00019 6 57 950.0
HOME-00039 7 64 914.3
HOME-00028 8 73 912.5
HOME-00020 9 76 844.4
HOME-00005 11 77 700.0
HOME-00037 11 57 518.2
HOME-00034 18 93 516.7
HOME-00011 17 76 447.1
40 products with returns
```

### FULL-A15 · Stock turnover by warehouse

Turnover = Closed dispatch value / average stock value, where the average is (opening + on hand) / 2 at unit cost.
Per warehouse with dispatches, print the five slowest and the five fastest (three decimals).

```python
from collections import Counter
from maplemain_supply_full import PRODUCTS, STOCK_BALANCES, STOCK_MOVEMENTS, WAREHOUSES
cost = {p["product_id"]: p["unit_cost"] for p in PRODUCTS}
avg, sent = Counter(), Counter()
for b in STOCK_BALANCES:
    avg[b["warehouse_id"]] += (b["opening_quantity"] + b["quantity_on_hand"]) * cost[b["product_id"]] / 2
for m in STOCK_MOVEMENTS:
    if m["movement_category"] == "B" and m["status"] == "Closed":
        sent[m["warehouse_id"]] += m["movement_value"]
name = {w["warehouse_id"]: w["warehouse_name"] for w in WAREHOUSES}
rows = sorted((sent[w] / avg[w], name[w], sent[w], avg[w]) for w in sent)
for label, part in (("Slowest", rows[:5]), ("Fastest", rows[-5:][::-1])):
    for t, n, s, a in part:
        print(f"{label:7} {n:40} {s:>8.2f} {a:>9.2f} {t:.3f}")
```

Output:

```text
Slowest Chicago Fulfillment Center                 190.05   2697.05 0.070
Slowest Charlotte Store Replenishment Depot        397.29   4419.97 0.090
Slowest Richmond Store Replenishment Depot         366.95   4037.26 0.091
Slowest Atlanta Store Replenishment Depot          580.86   6363.39 0.091
Slowest Columbus Store Replenishment Depot         521.91   5393.80 0.097
Fastest Pittsburgh Fulfillment Center              771.86   2360.68 0.327
Fastest Baltimore Store Replenishment Depot        973.42   3109.44 0.313
Fastest Phoenix Store Replenishment Depot          466.94   1904.14 0.245
Fastest Miami Store Replenishment Depot            534.07   2201.36 0.243
Fastest Denver Store Replenishment Depot           643.98   2655.92 0.242
```

## Expert

### FULL-E01 · A movement fact table

Write `movement_facts()` returning **one dict per stock movement** with `movement_id`, `date`, `category` (Receipt,
Dispatch, Return), `direction`, `status`, `warehouse`, `region`, `sku`, `sourcing`, `supplier`, `units`, `value`
(Decimal), `signed_units` (+ IN, − OUT, 0 unless Closed), `po_number` (None unless it received a PO line),
`production_reference` (None unless a production receipt), `store` (None unless a dispatch) and `days_late`
(receipt date − PO expected date, None when not a PO receipt). Then summarise per category: movements, units, value,
signed units, PO receipts, production receipts and the average days late (two decimals).

Acceptance checks:

```python
facts = movement_facts()
assert len(facts) == 240
assert sum(f["signed_units"] for f in facts) == (sum(b["quantity_on_hand"] for b in STOCK_BALANCES)
                                                 - sum(b["opening_quantity"] for b in STOCK_BALANCES))
r = summary["Receipt"]
assert (r["movements"], r["units"], r["value"]) == (100, 7952, Decimal("108764.28"))
assert (r["po_receipts"], r["production_receipts"], r["avg_days_late"]) == (50, 50, Decimal("1.58"))
```

```python
from collections import defaultdict
from datetime import date
from decimal import ROUND_HALF_UP, Decimal
from maplemain_supply_full import (DISPATCH_DESTINATIONS, PRODUCTION_ORDERS, PRODUCTS, PURCHASE_ORDER_LINES,
                                   PURCHASE_ORDERS, STOCK_BALANCES, STOCK_MOVEMENTS, STORES, SUPPLIERS, WAREHOUSES)

def movement_facts():
    wh = {w["warehouse_id"]: w for w in WAREHOUSES}
    prod = {p["product_id"]: p for p in PRODUCTS}
    sup = {s["supplier_id"]: s["supplier_name"] for s in SUPPLIERS}
    po = {p["purchase_order_id"]: p for p in PURCHASE_ORDERS}
    run = {p["production_order_id"]: p["production_reference"] for p in PRODUCTION_ORDERS}
    store = {s["store_id"]: s["store_name"] for s in STORES}
    dest = {d["movement_id"]: store[d["store_id"]] for d in DISPATCH_DESTINATIONS}
    receipt = {l["receipt_movement_id"]: po[l["purchase_order_id"]] for l in PURCHASE_ORDER_LINES
               if l["receipt_movement_id"]}
    out = []
    for m in STOCK_MOVEMENTS:
        p, o = prod[m["product_id"]], receipt.get(m["movement_id"])
        sign = 0 if m["status"] != "Closed" else 1 if m["direction"] == "IN" else -1
        out.append({
            "movement_id": m["movement_id"], "date": m["movement_date"],
            "category": {"A": "Receipt", "B": "Dispatch", "C": "Return"}[m["movement_category"]],
            "direction": m["direction"], "status": m["status"], "warehouse": wh[m["warehouse_id"]]["warehouse_name"],
            "region": wh[m["warehouse_id"]]["region"], "sku": p["sku"], "sourcing": p["sourcing"],
            "supplier": sup.get(m["supplier_id"]), "units": m["moved_units"],
            "value": Decimal(str(m["movement_value"])), "signed_units": sign * m["moved_units"],
            "po_number": o["po_number"] if o else None,
            "production_reference": run.get(m["production_order_id"]),
            "store": dest.get(m["movement_id"]),
            "days_late": (date.fromisoformat(m["movement_date"]) - date.fromisoformat(o["expected_date"])).days if o else None,
        })
    return out

facts = movement_facts()
summary = {}
for f in facts:
    s = summary.setdefault(f["category"], {"movements": 0, "units": 0, "value": Decimal(0), "signed": 0,
                                           "po_receipts": 0, "production_receipts": 0, "late": []})
    s["movements"] += 1
    s["units"] += f["units"]
    s["value"] += f["value"]
    s["signed"] += f["signed_units"]
    s["po_receipts"] += f["po_number"] is not None
    s["production_receipts"] += f["production_reference"] is not None
    if f["days_late"] is not None:
        s["late"].append(f["days_late"])
for s in summary.values():
    late = s.pop("late")
    s["avg_days_late"] = (Decimal(sum(late)) / len(late)).quantize(Decimal("0.01"), ROUND_HALF_UP) if late else None
for cat, s in sorted(summary.items(), key=lambda kv: -kv[1]["value"]):
    print(cat, s)

assert len(facts) == 240
assert sum(f["signed_units"] for f in facts) == (sum(b["quantity_on_hand"] for b in STOCK_BALANCES)
                                                 - sum(b["opening_quantity"] for b in STOCK_BALANCES))
r = summary["Receipt"]
assert (r["movements"], r["units"], r["value"]) == (100, 7952, Decimal("108764.28"))
assert (r["po_receipts"], r["production_receipts"], r["avg_days_late"]) == (50, 50, Decimal("1.58"))
print("all checks passed")
```

Output:

```text
Receipt {'movements': 100, 'units': 7952, 'value': Decimal('108764.28'), 'signed': 7952, 'po_receipts': 50, 'production_receipts': 50, 'avg_days_late': Decimal('1.58')}
Return {'movements': 40, 'units': 2455, 'value': Decimal('36023.11'), 'signed': 173, 'po_receipts': 0, 'production_receipts': 0, 'avg_days_late': None}
Dispatch {'movements': 100, 'units': 2245, 'value': Decimal('30992.37'), 'signed': -2245, 'po_receipts': 0, 'production_receipts': 0, 'avg_days_late': None}
all checks passed
```

### FULL-E02 · A supplier scorecard

Write `scorecard()` returning one dict per outside supplier with a received PO line: `supplier`, `lead_time_days`,
`pos`, `lines`, `units_received`, `on_time_pct` (lines received on or before `expected_date`), `avg_days_late` (of
late lines, None when none), `defect_pct` (from its inspections, 0 when none), `above_contract` (Decimal: ordered
units × (paid − contract)) and `approved_products`. `score` = `on_time_pct` − 2 × `defect_pct` − `above_contract` /
10, rounded to two decimals. Sort by score, then name, and print the ten lowest.

Acceptance checks:

```python
cards = scorecard()
worst = cards[0]
assert worst["supplier"] == "Clearwater Retail Supply" and worst["score"] == Decimal("-53.23")
assert (worst["lines"], worst["units_received"], worst["approved_products"]) == (1, 77, 4)
assert sum(c["above_contract"] for c in cards) == Decimal("919.35")   # received lines only
assert all(a["score"] <= b["score"] for a, b in zip(cards, cards[1:]))
```

```python
from collections import Counter, defaultdict
from datetime import date
from decimal import ROUND_HALF_UP, Decimal
from maplemain_supply_full import (PURCHASE_ORDER_LINES, PURCHASE_ORDERS, QUALITY_INSPECTIONS, STOCK_MOVEMENTS,
                                   SUPPLIER_PRODUCTS, SUPPLIERS)

def scorecard():
    D = lambda x: Decimal(str(x))  # noqa: E731
    po = {p["purchase_order_id"]: p for p in PURCHASE_ORDERS}
    mv = {m["movement_id"]: m["movement_date"] for m in STOCK_MOVEMENTS}
    contract = {(s["supplier_id"], s["product_id"]): D(s["contract_unit_cost"]) for s in SUPPLIER_PRODUCTS}
    approved = Counter(s["supplier_id"] for s in SUPPLIER_PRODUCTS)
    lines = defaultdict(list)
    for l in PURCHASE_ORDER_LINES:
        if l["receipt_movement_id"]:
            lines[po[l["purchase_order_id"]]["supplier_id"]].append(l)
    qa = defaultdict(lambda: [0, 0])
    for q in QUALITY_INSPECTIONS:
        a = qa[po[q["purchase_order_id"]]["supplier_id"]]
        a[0] += q["defects_found"]
        a[1] += q["sample_size"]
    cards = []
    for s in SUPPLIERS:
        ls = lines.get(s["supplier_id"])
        if not ls:
            continue
        days = [(date.fromisoformat(mv[l["receipt_movement_id"]])
                 - date.fromisoformat(po[l["purchase_order_id"]]["expected_date"])).days for l in ls]
        on_time = Decimal(100 * sum(d <= 0 for d in days)) / len(days)
        late_days = [d for d in days if d > 0]
        d, n = qa[s["supplier_id"]]
        defect = Decimal(100 * d) / n if n else Decimal(0)
        above = sum(l["ordered_units"] * (D(l["unit_cost"]) - contract[s["supplier_id"], l["product_id"]]) for l in ls)
        cards.append({
            "supplier": s["supplier_name"], "lead_time_days": s["lead_time_days"],
            "pos": len({l["purchase_order_id"] for l in ls}), "lines": len(ls),
            "units_received": sum(l["received_units"] for l in ls),
            "on_time_pct": round(on_time, 1),
            "avg_days_late": round(sum(late_days) / len(late_days), 1) if late_days else None,
            "defect_pct": round(defect, 2), "above_contract": above,
            "approved_products": approved[s["supplier_id"]],
            "score": (on_time - 2 * defect - above / 10).quantize(Decimal("0.01"), ROUND_HALF_UP),
        })
    return sorted(cards, key=lambda c: (c["score"], c["supplier"]))

cards = scorecard()
for c in cards[:10]:
    print(f"{c['supplier']:28} {c['on_time_pct']:>5}% late {c['avg_days_late']} defects {c['defect_pct']:>5}% "
          f"above {c['above_contract']:>6} score {c['score']}")

worst = cards[0]
assert worst["supplier"] == "Clearwater Retail Supply" and worst["score"] == Decimal("-53.23")
assert (worst["lines"], worst["units_received"], worst["approved_products"]) == (1, 77, 4)
assert sum(c["above_contract"] for c in cards) == Decimal("919.35")   # received lines only
assert all(a["score"] <= b["score"] for a, b in zip(cards, cards[1:]))
print("all checks passed")
```

Output:

```text
Clearwater Retail Supply       0.0% late 3.0 defects 25.00% above  32.34 score -53.23
Blue Heron Home Goods          0.0% late 1.0 defects 25.00% above  22.01 score -52.20
Stonebridge Retail Supply      0.0% late 2.0 defects 25.00% above   6.08 score -50.61
Willow Brook Retail Supply     0.0% late 2.0 defects 25.00% above   1.83 score -50.18
Oak Harbor Retail Supply       0.0% late 1.0 defects 10.00% above  41.85 score -24.19
Pine Valley Retail Supply      0.0% late 1.0 defects 10.00% above  28.50 score -22.85
Harbor Point Retail Supply     0.0% late 2.0 defects 10.00% above  23.92 score -22.39
Granite Peak Home Goods        0.0% late 1.0 defects 10.00% above  16.80 score -21.68
Aspen Crest Home Goods         0.0% late 2.0 defects 10.00% above   9.44 score -20.94
Elm Grove Retail Supply        0.0% late 1.0 defects 10.00% above   6.24 score -20.62
all checks passed
```

### FULL-E03 · Warehouse 360

Write `warehouse_360()` returning one dict per warehouse (all 50): `warehouse`, `region`, `products`, `on_hand`,
`stock_value` (Decimal, at unit cost), `below_reorder`, `receipts_in` and `dispatches_out` (Closed), `returns_pending`
(Open or Pending returns), `counts`, `count_differences`, `shrink_value` (Decimal, net count variance at unit cost),
`active_staff`, `runs_completed` and a `flag`: `Count review` when it has 2 or more count differences, else
`Restock` when 2 or more balances are below reorder, else `OK`. Then group by (`flag`, `region`): warehouses, stock
value and shrink value, Count review first, then Restock, then OK, then by region.

Acceptance checks:

```python
rows = warehouse_360()
assert len(rows) == 50 and sum(r["on_hand"] for r in rows) == sum(b["quantity_on_hand"] for b in STOCK_BALANCES)
assert len(groups) == 10
assert groups[0] == ("Count review", "South", 1, Decimal("5767.06"), Decimal("-33.73"))
```

```python
from collections import defaultdict
from decimal import Decimal
from maplemain_supply_full import (CYCLE_COUNTS, EMPLOYEES, PRODUCTION_ORDERS, PRODUCTS, STOCK_BALANCES,
                                   STOCK_MOVEMENTS, WAREHOUSES)

def warehouse_360():
    D = lambda x: Decimal(str(x))  # noqa: E731
    cost = {p["product_id"]: D(p["unit_cost"]) for p in PRODUCTS}
    new = lambda: {"products": 0, "on_hand": 0, "stock_value": Decimal(0), "below_reorder": 0,  # noqa: E731
                   "receipts_in": 0, "dispatches_out": 0, "returns_pending": 0, "counts": 0,
                   "count_differences": 0, "shrink_value": Decimal(0), "active_staff": 0, "runs_completed": 0}
    acc = defaultdict(new)
    for b in STOCK_BALANCES:
        a = acc[b["warehouse_id"]]
        a["products"] += 1
        a["on_hand"] += b["quantity_on_hand"]
        a["stock_value"] += b["quantity_on_hand"] * cost[b["product_id"]]
        a["below_reorder"] += b["quantity_on_hand"] < b["reorder_level"]
    for m in STOCK_MOVEMENTS:
        a, closed = acc[m["warehouse_id"]], m["status"] == "Closed"
        a["receipts_in"] += m["movement_category"] == "A" and closed
        a["dispatches_out"] += m["movement_category"] == "B" and closed
        a["returns_pending"] += m["movement_category"] == "C" and not closed
    for c in CYCLE_COUNTS:
        a, d = acc[c["warehouse_id"]], c["counted_quantity"] - c["system_quantity"]
        a["counts"] += 1
        a["count_differences"] += d != 0
        a["shrink_value"] += d * cost[c["product_id"]]
    for e in EMPLOYEES:
        acc[e["warehouse_id"]]["active_staff"] += e["employment_status"] == "Active"
    for p in PRODUCTION_ORDERS:
        acc[p["warehouse_id"]]["runs_completed"] += p["production_status"] == "Completed"
    rows = []
    for w in WAREHOUSES:
        a = acc[w["warehouse_id"]]
        flag = ("Count review" if a["count_differences"] >= 2 else "Restock" if a["below_reorder"] >= 2 else "OK")
        rows.append({"warehouse": w["warehouse_name"], "region": w["region"], **a, "flag": flag})
    return rows

rows = warehouse_360()
agg = defaultdict(lambda: [0, Decimal(0), Decimal(0)])
for r in rows:
    a = agg[r["flag"], r["region"]]
    a[0] += 1
    a[1] += r["stock_value"]
    a[2] += r["shrink_value"]
order = {"Count review": 1, "Restock": 2, "OK": 3}
groups = [(f, reg, *a) for (f, reg), a in sorted(agg.items(), key=lambda kv: (order[kv[0][0]], kv[0][1]))]
for flag, region, n, value, shrink in groups:
    print(f"{flag:12} {region:6} {n:>3} {value:>10.2f} {shrink:>8.2f}")

assert len(rows) == 50 and sum(r["on_hand"] for r in rows) == sum(b["quantity_on_hand"] for b in STOCK_BALANCES)
assert len(groups) == 10
assert groups[0] == ("Count review", "South", 1, Decimal("5767.06"), Decimal("-33.73"))
print("all checks passed")
```

Output:

```text
Count review South    1    5767.06   -33.73
Count review West     1    3393.45    -5.77
Restock      East     1    4713.15   -17.11
Restock      North    1    2608.84   -14.50
Restock      South    4   17994.58     0.00
Restock      West     1    2125.23     0.00
OK           East     7   31987.96   -27.78
OK           North   11   57410.71   -40.41
OK           South   13   65245.15   -16.81
OK           West    10   46358.37   -96.53
all checks passed
```

### FULL-E04 · Product cost and availability

Write `availability()` returning one dict per product (all 100): `sku`, `sourcing`, `unit_cost`, `source_cost`
(recipe material cost for Made products, the cheapest contract cost for Bought ones), `cost_gap_pct` ((unit cost −
source cost) / unit cost × 100, one decimal), `on_hand`, `dispatched` (Closed dispatches), `months_of_cover` (on hand /
(dispatched / 5), one decimal, None when nothing dispatched), `open_supply` (units on Confirmed PO lines for Bought
products, planned units of Planned or InProgress runs for Made ones) and a `flag`: `Reorder now` when cover is under
18 months and there is no open supply, else `Watch` when cover is under 24 months, else `OK`. Print the flagged
products, Reorder now first, then by cover. Round half up with `Decimal`.

Acceptance checks:

```python
rows = availability()
flagged = sorted((r for r in rows if r["flag"] != "OK"), key=lambda r: (r["flag"] != "Reorder now", r["months_of_cover"]))
assert len(rows) == 100 and len(flagged) == 20
first = flagged[0]
assert (first["sku"], first["months_of_cover"], first["source_cost"]) == ("PL-00025", Decimal("6.3"), Decimal("10.29"))
assert sum(r["flag"] == "Reorder now" for r in rows) == 4
```

```python
from collections import Counter, defaultdict
from decimal import ROUND_HALF_UP, Decimal
from maplemain_supply_full import (BILL_OF_MATERIALS, MATERIALS, PRODUCTION_ORDERS, PRODUCTS, PURCHASE_ORDER_LINES,
                                   PURCHASE_ORDERS, STOCK_BALANCES, STOCK_MOVEMENTS, SUPPLIER_PRODUCTS)

def availability():
    D = lambda x: Decimal(str(x))  # noqa: E731
    r1 = lambda x: x.quantize(Decimal("0.1"), ROUND_HALF_UP)  # noqa: E731
    mat = {m["material_id"]: D(m["unit_cost"]) for m in MATERIALS}
    recipe = defaultdict(Decimal)
    for b in BILL_OF_MATERIALS:
        recipe[b["product_id"]] += D(b["quantity_per_unit"]) * mat[b["material_id"]]
    best = {}
    for s in SUPPLIER_PRODUCTS:
        best[s["product_id"]] = min(best.get(s["product_id"], D(s["contract_unit_cost"])), D(s["contract_unit_cost"]))
    on_hand, sent, supply = Counter(), Counter(), Counter()
    for b in STOCK_BALANCES:
        on_hand[b["product_id"]] += b["quantity_on_hand"]
    for m in STOCK_MOVEMENTS:
        if m["movement_category"] == "B" and m["status"] == "Closed":
            sent[m["product_id"]] += m["moved_units"]
    confirmed = {p["purchase_order_id"] for p in PURCHASE_ORDERS if p["po_status"] == "Confirmed"}
    bought_supply, made_supply = Counter(), Counter()
    for l in PURCHASE_ORDER_LINES:
        if l["purchase_order_id"] in confirmed:
            bought_supply[l["product_id"]] += l["ordered_units"]
    for r in PRODUCTION_ORDERS:
        if r["production_status"] in ("Planned", "InProgress"):
            made_supply[r["product_id"]] += r["planned_units"]
    rows = []
    for p in PRODUCTS:
        pid, unit = p["product_id"], D(p["unit_cost"])
        made = p["sourcing"] == "Made"
        source = (recipe[pid] if made else best[pid]).quantize(Decimal("0.01"), ROUND_HALF_UP)
        cover = r1(Decimal(on_hand[pid]) / (Decimal(sent[pid]) / 5)) if sent[pid] else None
        supply = (made_supply if made else bought_supply)[pid]
        flag = ("Reorder now" if cover is not None and cover < 18 and supply == 0
                else "Watch" if cover is not None and cover < 24 else "OK")
        rows.append({"sku": p["sku"], "sourcing": p["sourcing"], "unit_cost": unit, "source_cost": source,
                     "cost_gap_pct": r1(100 * (unit - source) / unit), "on_hand": on_hand[pid],
                     "dispatched": sent[pid], "months_of_cover": cover, "open_supply": supply, "flag": flag})
    return rows

rows = availability()
flagged = sorted((r for r in rows if r["flag"] != "OK"), key=lambda r: (r["flag"] != "Reorder now", r["months_of_cover"]))
for r in flagged:
    print(f"{r['sku']} {r['sourcing']:6} {r['unit_cost']:>6} {r['source_cost']:>6} {r['cost_gap_pct']:>5}% "
          f"{r['on_hand']:>4} {r['dispatched']:>3} {r['months_of_cover']:>5} {r['open_supply']:>4} {r['flag']}")

assert len(rows) == 100 and len(flagged) == 20
first = flagged[0]
assert (first["sku"], first["months_of_cover"], first["source_cost"]) == ("PL-00025", Decimal("6.3"), Decimal("10.29"))
assert sum(r["flag"] == "Reorder now" for r in rows) == 4
print("all checks passed")
```

Output:

```text
PL-00025 Made    13.89  10.29  25.9%   50  40   6.3    0 Reorder now
HOME-00006 Bought  14.47  13.78   4.8%   69  22  15.7    0 Reorder now
HOME-00015 Bought  28.97  27.73   4.3%   64  20  16.0    0 Reorder now
HOME-00026 Bought  23.17  22.11   4.6%  121  37  16.4    0 Reorder now
PL-00049 Made    17.11  12.67  25.9%  120  39  15.4   60 Watch
PL-00004 Made     6.32   4.68  25.9%  136  38  17.9  180 Watch
HOME-00035 Bought   5.77   5.70   1.2%   99  27  18.3   24 Watch
HOME-00016 Bought   7.25   6.90   4.8%  117  31  18.9  312 Watch
HOME-00012 Bought  28.97  27.52   5.0%   69  17  20.3   24 Watch
PL-00020 Made     9.91   7.34  25.9%  154  38  20.3   60 Watch
PL-00043 Made    17.82  13.20  25.9%  136  33  20.6    0 Watch
PL-00031 Made    13.51  10.01  25.9%  143  34  21.0    0 Watch
HOME-00031 Bought   5.77   5.49   4.9%  137  32  21.4  144 Watch
HOME-00036 Bought  17.37  16.76   3.5%  168  38  22.1  156 Watch
PL-00019 Made     9.91   7.34  25.9%  174  39  22.3  120 Watch
HOME-00023 Bought   9.83   9.43   4.1%  105  23  22.8   96 Watch
HOME-00049 Bought  13.31  13.20   0.8%  105  23  22.8    0 Watch
PL-00008 Made     9.39   6.96  25.9%  183  40  22.9  180 Watch
PL-00032 Made    13.51  10.01  25.9%  148  32  23.1    0 Watch
PL-00009 Made     9.39   6.96  25.9%  176  38  23.2   40 Watch
all checks passed
```

### FULL-E05 · Monthly inventory value bridge

Finance wants the stock value at standard cost month by month. Write `value_bridge()`: start from the opening value
(Σ `opening_quantity` × `unit_cost`), then per month of Closed movements add the receipts and returns, subtract the
dispatches and carry the closing value forward. Return one dict per month with `month`, `receipts`, `returns`,
`dispatches`, `net` and `closing_value`, all Decimal.

Acceptance checks:

```python
bridge = value_bridge()
assert len(bridge) == 11 and bridge[0]["month"] == "2024-01"
assert bridge[0]["receipts"] == Decimal("17500.08") and bridge[0]["closing_value"] == Decimal("175476.38")
cost = {p["product_id"]: Decimal(str(p["unit_cost"])) for p in PRODUCTS}
assert bridge[-1]["closing_value"] == sum(b["quantity_on_hand"] * cost[b["product_id"]] for b in STOCK_BALANCES)
```

```python
from collections import defaultdict
from decimal import Decimal
from maplemain_supply_full import PRODUCTS, STOCK_BALANCES, STOCK_MOVEMENTS

def value_bridge():
    D = lambda x: Decimal(str(x))  # noqa: E731
    cost = {p["product_id"]: D(p["unit_cost"]) for p in PRODUCTS}
    value = sum(b["opening_quantity"] * cost[b["product_id"]] for b in STOCK_BALANCES)
    months = defaultdict(lambda: {"A": Decimal(0), "B": Decimal(0), "C": Decimal(0)})
    for m in STOCK_MOVEMENTS:
        if m["status"] == "Closed":
            months[m["movement_date"][:7]][m["movement_category"]] += D(m["movement_value"])
    out = []
    for month in sorted(months):
        v = months[month]
        net = v["A"] + v["C"] - v["B"]
        value += net
        out.append({"month": month, "receipts": v["A"], "returns": v["C"], "dispatches": v["B"], "net": net,
                    "closing_value": value})
    return out

bridge = value_bridge()
print(f"{'month':8} {'receipts':>10} {'returns':>9} {'dispatches':>10} {'net':>10} {'closing':>11}")
for r in bridge:
    print(f"{r['month']:8} {r['receipts']:>10.2f} {r['returns']:>9.2f} {r['dispatches']:>10.2f} {r['net']:>10.2f} "
          f"{r['closing_value']:>11.2f}")

assert len(bridge) == 11 and bridge[0]["month"] == "2024-01"
assert bridge[0]["receipts"] == Decimal("17500.08") and bridge[0]["closing_value"] == Decimal("175476.38")
cost = {p["product_id"]: Decimal(str(p["unit_cost"])) for p in PRODUCTS}
assert bridge[-1]["closing_value"] == sum(b["quantity_on_hand"] * cost[b["product_id"]] for b in STOCK_BALANCES)
print("all checks passed")
```

Output:

```text
month      receipts   returns dispatches        net     closing
2024-01    17500.08      0.00       0.00   17500.08   175476.38
2024-02    15818.25      0.00       0.00   15818.25   191294.63
2024-03    18273.35      0.00       0.00   18273.35   209567.98
2024-04    25475.40      0.00       0.00   25475.40   235043.38
2024-05    31697.20      0.00       0.00   31697.20   266740.58
2024-06        0.00      0.00    5843.15   -5843.15   260897.43
2024-07        0.00      0.00    5908.99   -5908.99   254988.44
2024-08        0.00      0.00    6391.63   -6391.63   248596.81
2024-09        0.00      0.00    5954.10   -5954.10   242642.71
2024-10        0.00      0.00    6894.50   -6894.50   235748.21
2024-11        0.00   1856.29       0.00    1856.29   237604.50
all checks passed
```
