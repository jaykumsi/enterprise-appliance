# 59 · Full Source System (all 18 tables)

[All topics](README.md) · [Practice data](FULL_DATA_GUIDE.md)

These questions use the whole Maple & Main Supply Chain source system: warehouses with their staff, suppliers with the approved supplier catalogue, products, materials and recipes, production runs with their material usage, purchase orders with lines and goods-in inspections, stock movements with balances, the stores the warehouses supply, the January 2025 cycle counts and the stock movement status history, about 2,900 rows. You join tables through dict indexes, reconcile stock, cost recipes, audit suppliers and build report-ready outputs. Use only the standard library.

Rules the data follows (the questions rely on them):

- `movement_category` A = receipt, B = dispatch, C = return. `direction` is IN or OUT and only Closed movements change stock.
- `opening_quantity` + the signed Closed movements of a warehouse and product = `quantity_on_hand`.
- `movement_value` = `moved_units` × the product's `unit_cost`.
- Products 1-50 are Bought from outside suppliers; 51-100 are Made in the company plant (supplier 50) from their BILL_OF_MATERIALS recipe, and `planned_cost` is the recipe material cost.
- A PO line is received by the movement in `receipt_movement_id`; `expected_date` = `order_date` + the supplier's `lead_time_days`.
- `system_quantity` in a cycle count is the balance on hand.

Put [maplemain_supply_full.py](maplemain_supply_full.py) in the same folder as your answer file and start with `from maplemain_supply_full import *`. The [full data guide](FULL_DATA_GUIDE.md) lists every table, column and join.

## Beginner

### FULL-B01 · Exploring the tables

Import the module and print every table name with its row count, largest first, and the total. Use
`vars(maplemain_supply_full)` and keep only the upper-case names that hold a list.

### FULL-B02 · Lookups by key

Build `warehouse_by_code` from WAREHOUSES and index EMPLOYEES by `warehouse_id` (dict of lists). Print for
`WH-0001`, `WH-0025` and `WH-0050` the name, region, number of staff and the name of its Warehouse Manager.

### FULL-B03 · Counting movements

Count STOCK_MOVEMENTS per (`movement_category`, `direction`, `status`) with `collections.Counter`, and print the
category as Receipt, Dispatch or Return.

### FULL-B04 · Bought and made

Per `sourcing` in PRODUCTS: products, the cheapest, the dearest and the average `unit_cost` (two decimals).

### FULL-B05 · Supplier lead times

Show how many SUPPLIERS have each `lead_time_days`, shortest first, and name the suppliers with the longest one.

### FULL-B06 · Recipes

From BILL_OF_MATERIALS, count the recipe lines per product and how many products have 1, 2, 3 ... lines. Then count
the recipes each of the MATERIALS appears in, show how many materials appear in 1, 2, 3 ... recipes, and list the
materials used in no recipe.

### FULL-B07 · Production runs

Per `production_status` in PRODUCTION_ORDERS: runs, planned units and planned cost (two decimals). Check that only
Completed runs have a `completed_date`.

### FULL-B08 · Purchase orders

Count PURCHASE_ORDERS per `po_status`, then the PURCHASE_ORDER_LINES per order: how many orders have 1, 2, 3 ...
lines.

### FULL-B09 · Goods-in inspections

For QUALITY_INSPECTIONS: count per `inspection_result`, the total sample and defects, and the overall defect rate in
percent (two decimals).

### FULL-B10 · Movements per month

Count the movements per month (the first seven characters of `movement_date`) and category, as one line per month
with the receipts, dispatches and returns.

### FULL-B11 · Approved suppliers per product

From SUPPLIER_PRODUCTS, count the approved suppliers per product and show how many products have 1, 2 or more.
List the products with more than one, with their supplier codes.

### FULL-B12 · Below reorder level

Count the STOCK_BALANCES below their `reorder_level` per product `sourcing`, and print the five with the biggest
shortfall (reorder level − on hand).

### FULL-B13 · Cycle count results

For CYCLE_COUNTS: counts that match the system quantity, counts below and above it, and the net difference in units.

### FULL-B14 · Workflow transitions

Count the rows of STOCK_MOVEMENT_STATUS_HISTORY per (`from_status`, `to_status`) and say how many movements never
reached Closed.

### FULL-B15 · Stores never supplied

Use a set of the `store_id` values in DISPATCH_DESTINATIONS to list the STORES that never received a dispatch, with
their city and region.

## Intermediate

### FULL-I01 · Do the balances reconcile?

For every warehouse and product, opening quantity + the signed Closed movements (+ IN, − OUT) must equal
`quantity_on_hand`. Build the signed totals in a dict keyed by (`warehouse_id`, `product_id`) and print how many
balances reconcile and any that do not.

### FULL-I02 · Movement values at standard cost

Check that every `movement_value` equals `moved_units` × the product's `unit_cost`. Use `Decimal(str(x))` so the
comparison is exact, and print the total value per category.

### FULL-I03 · Planned cost from the recipe

Cost each recipe (Σ `quantity_per_unit` × material `unit_cost`) and check that `planned_cost` = recipe cost ×
`planned_units` for every run (to the cent). Then compare the recipe cost with the product `unit_cost`: print the
average ratio (three decimals).

### FULL-I04 · Material waste

For Completed runs, the standard use of a material is `quantity_per_unit` × `planned_units`. Sum MATERIAL_USAGE per
(run, material) and compare: print the total standard and actual quantity per material for the five materials with
the largest waste in percent.

### FULL-I05 · Were the receipts on time?

Join each received PO line to its receipt movement (`receipt_movement_id`) and its order. Count the lines received
early, on time and late against `expected_date`, then how many lines were late by 1, 2, 3 ... days. Use
`date.fromisoformat`.

### FULL-I06 · Paying above the contract price

Each PO line has a paid `unit_cost`; SUPPLIER_PRODUCTS holds the `contract_unit_cost` for that supplier and product.
Compute (paid − contract) × `ordered_units` per line with `Decimal`, and print the total overpaid and the three
largest lines.

### FULL-I07 · Lines below the minimum order

Find the PO lines whose `ordered_units` are below the supplier's `min_order_units` for that product, with the PO
number, SKU, ordered units and the minimum.

### FULL-I08 · Dispatches by store region

Join DISPATCH_DESTINATIONS to the dispatch movements and to STORES. Per store region: stores supplied, dispatches,
units and value (two decimals).

### FULL-I09 · How long production runs take

For Completed runs, the duration is `completed_date` − `start_date` in days. Print the count, mean, median and
longest duration with the `statistics` module, and the number of runs per duration.

### FULL-I10 · Defects per supplier

Join QUALITY_INSPECTIONS to PURCHASE_ORDERS for the supplier. Per supplier: inspections, sample, defects and the
defect rate (two decimals). Print the five worst and how many suppliers were inspected.

### FULL-I11 · Warehouse teams

`manager_employee_id` points at another employee. Per warehouse count the staff; then count the employees whose
manager works at a different warehouse and the managers with the most direct reports.

### FULL-I12 · Hours in each status

Sort the status history per movement by `changed_at`. The time a movement spent in a status runs from the change
into it to the next change. Per status: transitions measured and average hours (one decimal). Use
`datetime.fromisoformat` and `itertools.pairwise`.

### FULL-I13 · Returns not yet booked

Returns that are Open or Pending have not reached stock yet. Per warehouse with such returns: returns, units and
value; print the five largest by value and the overall totals.

### FULL-I14 · Count accuracy by who counted

Join CYCLE_COUNTS to EMPLOYEES on `counted_by_employee_id`. Per job title of the counter: counts, counts that differ
and the absolute units of difference.

### FULL-I15 · Who inspects the goods

Per job title of the inspector (`inspector_employee_id`): inspections, defects and the defect rate in percent (two
decimals). Also count the inspections signed by someone who does not work at the receiving warehouse of the PO.

## Advanced

### FULL-A01 · Completed runs with no stock receipt

A Completed production run should put its output into stock through a receipt movement with its
`production_order_id`. Find the Completed runs without one: count them, their planned units and value at the
product's `unit_cost`, per producing warehouse region.

### FULL-A02 · Buying from the cheapest approved supplier

For every PO line, compare the supplier used with the cheapest approved supplier of that product (lowest
`contract_unit_cost`). Count the lines bought from the cheapest one and, for the others, the extra cost of
(used contract − cheapest contract) × ordered units.

### FULL-A03 · Net stock flow by month

Per month of Closed movements: units in, units out and net, with a running net from `itertools.accumulate`. Start
the running stock from the total opening quantity, so the last value must equal the total on hand.

### FULL-A04 · Days between deliveries to a store

Collect the dispatch dates of each store, sort them and take the gaps between consecutive deliveries with
`itertools.pairwise`. Per store region: stores with a repeat delivery, the average gap (one decimal), shortest and
longest.

### FULL-A05 · Months of cover

Per product: units on hand in all warehouses, units dispatched (Closed) in the five dispatch months and the months
of cover = on hand / (dispatched / 5), rounded half up to one decimal with `Decimal`. Print the ten products with the
least cover using `heapq.nsmallest`.

### FULL-A06 · Materials needed for open production

For Planned and InProgress runs, the materials still needed are recipe quantity × planned units minus what has
been used so far. Per material: runs, quantity still needed and its cost. Print the five most expensive and the
total cost.

### FULL-A07 · Do late deliveries have more defects?

Mark each inspected purchase order late when any of its lines was received after `expected_date`. Compare the
defect rate (Σ defects / Σ sample, two decimals) of late and on-time orders.

### FULL-A08 · Value by region and category

Pivot the Closed movement value into one row per warehouse region and one column per category (Receipt, Dispatch,
Return), with a total column and a total row. Format the numbers with thousands separators.

### FULL-A09 · ABC analysis of dispatched value

Rank products by Closed dispatch value. Class A covers the products up to 80% of the cumulative value, B up to 95%,
C the rest. Print per class the products and their share of value (one decimal).

### FULL-A10 · Shrinkage by warehouse

Value the cycle count differences at the product `unit_cost`. Per warehouse with a difference: counts, counts that
differ, net units and net value (two decimals). Print the five largest losses and the company total.

### FULL-A11 · Below reorder with nothing on order

For balances below their reorder level, check whether supply is on the way: units on Confirmed PO lines into that
warehouse (Bought) or Planned / InProgress runs for that warehouse (Made). Per sourcing: balances below reorder,
those with open supply and those with none.

### FULL-A12 · Receipts week by week

Build the 22 weeks from Monday 1 January to Sunday 2 June 2024 with `timedelta`, put each Closed receipt in its week
with `bisect` on the week starts, and print receipts, units and running units per week. Weeks without a receipt must
still appear.

### FULL-A13 · Efficiency by producing warehouse

For Completed runs, compare the actual material cost (MATERIAL_USAGE quantity × material `unit_cost`) with
`planned_cost`. Per warehouse: runs, planned cost, actual cost and overrun in percent (two decimals). Print the five
largest overruns.

### FULL-A14 · Returns against dispatches

Per Bought product with returns: units dispatched (Closed), units returned (all statuses) and returned units as a
percent of dispatched (one decimal, None when never dispatched). Print the ten highest; products never dispatched
sort last.

### FULL-A15 · Stock turnover by warehouse

Turnover = Closed dispatch value / average stock value, where the average is (opening + on hand) / 2 at unit cost.
Per warehouse with dispatches, print the five slowest and the five fastest (three decimals).

## Expert

Expert questions are job-ready challenges: each one combines several ideas, has traps in the data and ends with **acceptance checks**. Paste the checks under your answer and run it: if every `assert` passes, your answer is correct.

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
