# Full practice data — maplemain_supply_full.py

[All topics](README.md)

The full Maple & Main Supply Chain source system: the same 18 tables and rows as the SQL Server scripts and the lakehouse files, as Python lists of dicts. Copy [maplemain_supply_full.py](maplemain_supply_full.py) next to your answer file and use `from maplemain_supply_full import *`. Columns are snake_case; money is float, flags are bool, dates and timestamps are ISO strings (`datetime.fromisoformat` reads them) and missing values are `None`.

**18 tables, 2,775 rows.**

## How the tables join

Each line is child.column -> parent.column (many children to one parent).

```text
BILL_OF_MATERIALS.product_id -> PRODUCTS.product_id
BILL_OF_MATERIALS.material_id -> MATERIALS.material_id
PRODUCTION_ORDERS.product_id -> PRODUCTS.product_id
PRODUCTION_ORDERS.warehouse_id -> WAREHOUSES.warehouse_id
MATERIAL_USAGE.production_order_id -> PRODUCTION_ORDERS.production_order_id
MATERIAL_USAGE.material_id -> MATERIALS.material_id
STOCK_MOVEMENTS.warehouse_id -> WAREHOUSES.warehouse_id
STOCK_MOVEMENTS.parent_movement_id -> STOCK_MOVEMENTS.movement_id
STOCK_MOVEMENTS.product_id -> PRODUCTS.product_id
STOCK_MOVEMENTS.supplier_id -> SUPPLIERS.supplier_id
STOCK_MOVEMENTS.production_order_id -> PRODUCTION_ORDERS.production_order_id
STOCK_BALANCES.warehouse_id -> WAREHOUSES.warehouse_id
STOCK_BALANCES.product_id -> PRODUCTS.product_id
EMPLOYEES.warehouse_id -> WAREHOUSES.warehouse_id
EMPLOYEES.manager_employee_id -> EMPLOYEES.employee_id
PURCHASE_ORDERS.supplier_id -> SUPPLIERS.supplier_id
PURCHASE_ORDERS.warehouse_id -> WAREHOUSES.warehouse_id
PURCHASE_ORDER_LINES.purchase_order_id -> PURCHASE_ORDERS.purchase_order_id
PURCHASE_ORDER_LINES.product_id -> PRODUCTS.product_id
PURCHASE_ORDER_LINES.receipt_movement_id -> STOCK_MOVEMENTS.movement_id
QUALITY_INSPECTIONS.purchase_order_id -> PURCHASE_ORDERS.purchase_order_id
QUALITY_INSPECTIONS.inspector_employee_id -> EMPLOYEES.employee_id
SUPPLIER_PRODUCTS.supplier_id -> SUPPLIERS.supplier_id
SUPPLIER_PRODUCTS.product_id -> PRODUCTS.product_id
DISPATCH_DESTINATIONS.movement_id -> STOCK_MOVEMENTS.movement_id
DISPATCH_DESTINATIONS.store_id -> STORES.store_id
CYCLE_COUNTS.warehouse_id -> WAREHOUSES.warehouse_id
CYCLE_COUNTS.product_id -> PRODUCTS.product_id
CYCLE_COUNTS.counted_by_employee_id -> EMPLOYEES.employee_id
STOCK_MOVEMENT_STATUS_HISTORY.movement_id -> STOCK_MOVEMENTS.movement_id
```

| Table | Rows | What one row is |
|---|---:|---|
| [WAREHOUSES](#warehouses) | 50 | Fulfillment centers and store depots; each warehouse has stock movements and balances and receives finished goods from the company plant. |
| [SUPPLIERS](#suppliers) | 50 | Where stock comes from. Supplier 50 is the in-house Maple & Main Supply Chain Plant, the source of every Made product. |
| [PRODUCTS](#products) | 100 | One catalog: Bought products come from outside suppliers; Made products are produced in the company plant from a recipe. |
| [MATERIALS](#materials) | 60 | Raw materials for Made products. Quantities are in the material-specific unit. |
| [BILL_OF_MATERIALS](#bill_of_materials) | 200 | Recipe bridge: one row per Made product and required material, per unit produced. |
| [PRODUCTION_ORDERS](#production_orders) | 120 | Factory runs for Made products. `planned_cost` is the recipe material cost; finished units are received into `warehouse_id`. |
| [MATERIAL_USAGE](#material_usage) | 440 | Actual material consumed per production order and material; compare it with the recipe. |
| [STOCK_MOVEMENTS](#stock_movements) | 240 | The main business event. The optional parent ID links an event to a related earlier event. |
| [STOCK_BALANCES](#stock_balances) | 100 | One snapshot per warehouse and product: opening stock plus the signed Closed movements equals `quantity_on_hand`. No trigger updates it automatically. |
| [EMPLOYEES](#employees) | 199 | Staff. Each warehouse has one Warehouse Manager (manager_employee_id NULL) and the rest report to them. |
| [PURCHASE_ORDERS](#purchase_orders) | 75 | Purchase orders to outside suppliers (never the company plant, supplier 50). expected_date = order_date + supplier lead_time_days. Received POs match a Closed supplier receipt. |
| [PURCHASE_ORDER_LINES](#purchase_order_lines) | 106 | PO lines. receipt_movement_id links a line to the stock movement that received it; December 2024 POs are still open and have no receipt. |
| [QUALITY_INSPECTIONS](#quality_inspections) | 50 | Goods-in inspection of each received PO by staff at the receiving warehouse. |
| [SUPPLIER_PRODUCTS](#supplier_products) | 103 | Approved supplier catalogue: which outside supplier sells which Bought product, and at what contract cost. |
| [STORES](#stores) | 50 | Maple & Main stores supplied by the warehouses. |
| [DISPATCH_DESTINATIONS](#dispatch_destinations) | 100 | Destination store of every dispatch movement (category B), always in the warehouse region. |
| [CYCLE_COUNTS](#cycle_counts) | 60 | January 2025 physical counts. system_quantity = stock_balances.quantity_on_hand; variance = counted_quantity − system_quantity. |
| [STOCK_MOVEMENT_STATUS_HISTORY](#stock_movement_status_history) | 672 | Workflow history of stock movements: Pending → Open → Closed. The latest row per stock movement matches its current status. Only Closed movements affect balances. |

## WAREHOUSES

50 rows. Fulfillment centers and store depots; each warehouse has stock movements and balances and receives finished goods from the company plant.

First 5 rows:

| warehouse_id | warehouse_name | warehouse_code | region |
|---|---|---|---|
| 1 | Chicago Fulfillment Center | WH-0001 | North |
| 2 | Dallas Fulfillment Center | WH-0002 | South |
| 3 | Seattle Fulfillment Center | WH-0003 | West |
| 4 | Boston Fulfillment Center | WH-0004 | East |
| 5 | Atlanta Fulfillment Center | WH-0005 | South |

## SUPPLIERS

50 rows. Where stock comes from. Supplier 50 is the in-house Maple & Main Supply Chain Plant, the source of every Made product.

First 5 rows:

| supplier_id | supplier_name | supplier_code | lead_time_days |
|---|---|---|---|
| 1 | Cedar Grove Home Goods | SUP-0001 | 3 |
| 2 | Northstar Home Goods | SUP-0002 | 5 |
| 3 | Riverbend Home Goods | SUP-0003 | 3 |
| 4 | Summit Ridge Home Goods | SUP-0004 | 7 |
| 5 | Oak Harbor Home Goods | SUP-0005 | 7 |

## PRODUCTS

100 rows. One catalog: Bought products come from outside suppliers; Made products are produced in the company plant from a recipe.

First 5 rows:

| product_id | product_name | sku | unit_cost | sourcing |
|---|---|---|---|---|
| 1 | Cotton Bath Towel - Navy | HOME-00001 | 10.73 | Bought |
| 2 | Cotton Bath Towel - Sage | HOME-00002 | 10.73 | Bought |
| 3 | Cotton Bath Towel - Sand | HOME-00003 | 10.73 | Bought |
| 4 | Cotton Bath Towel - Slate | HOME-00004 | 10.73 | Bought |
| 5 | Cotton Bath Towel - Terracotta | HOME-00005 | 10.73 | Bought |

## MATERIALS

60 rows. Raw materials for Made products. Quantities are in the material-specific unit.

First 5 rows:

| material_id | material_name | material_code | unit_cost |
|---|---|---|---|
| 1 | Navy Cotton Canvas - Standard | MAT-00001 | 7.4 |
| 2 | Navy Cotton Canvas - Heavy Duty | MAT-00002 | 9.25 |
| 3 | Navy Cotton Canvas - Recycled | MAT-00003 | 8.29 |
| 4 | Sage Cotton Canvas - Standard | MAT-00004 | 7.4 |
| 5 | Sage Cotton Canvas - Heavy Duty | MAT-00005 | 9.25 |

## BILL_OF_MATERIALS

200 rows. Recipe bridge: one row per Made product and required material, per unit produced.

First 5 rows:

| bomid | product_id | material_id | quantity_per_unit |
|---|---|---|---|
| 1 | 51 | 1 | 0.35 |
| 2 | 51 | 16 | 0.3 |
| 3 | 51 | 31 | 3.5 |
| 4 | 51 | 46 | 1.0 |
| 5 | 52 | 4 | 0.35 |

## PRODUCTION_ORDERS

120 rows. Factory runs for Made products. `planned_cost` is the recipe material cost; finished units are received into `warehouse_id`.

First 5 rows:

| production_order_id | product_id | warehouse_id | production_reference | production_status | planned_units | planned_cost | start_date | completed_date |
|---|---|---|---|---|---|---|---|---|
| 1 | 51 | 1 | PO-2024-00001 | Completed | 60 | 280.8 | 2024-03-10 | 2024-03-13 |
| 2 | 52 | 2 | PO-2024-00002 | Completed | 120 | 561.6 | 2024-03-08 | 2024-03-14 |
| 3 | 53 | 3 | PO-2024-00003 | Completed | 180 | 842.4 | 2024-03-09 | 2024-03-16 |
| 4 | 54 | 4 | PO-2024-00004 | Completed | 60 | 280.8 | 2024-03-11 | 2024-03-20 |
| 5 | 55 | 5 | PO-2024-00005 | Completed | 40 | 187.2 | 2024-03-13 | 2024-03-21 |

## MATERIAL_USAGE

440 rows. Actual material consumed per production order and material; compare it with the recipe.

First 5 rows:

| usage_id | production_order_id | material_id | quantity_used | usage_date |
|---|---|---|---|---|
| 1 | 1 | 1 | 21.42 | 2024-03-11 |
| 2 | 1 | 16 | 18.18 | 2024-03-11 |
| 3 | 1 | 31 | 212.1 | 2024-03-11 |
| 4 | 1 | 46 | 60.0 | 2024-03-11 |
| 5 | 2 | 4 | 44.52 | 2024-03-09 |

## STOCK_MOVEMENTS

240 rows. The main business event. The optional parent ID links an event to a related earlier event.

First 5 rows:

| movement_id | warehouse_id | movement_reference | movement_category | status | movement_value | moved_units | movement_date | moved_at | recorded_at | note | backup_note | parent_movement_id | product_id | supplier_id | direction | production_order_id |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | RSC-20240101-00001 | A | Closed | 633.07 | 59 | 2024-01-01 | 2024-01-01T09:23:30 | 2024-01-01T09:23:55+00:00 | Supplier replenishment | None | None | 1 | 1 | IN | None |
| 2 | 2 | RSC-20240102-00002 | A | Closed | 429.2 | 40 | 2024-01-02 | 2024-01-02T14:35:18 | 2024-01-02T14:35:21+00:00 | Supplier replenishment | None | None | 2 | 2 | IN | None |
| 3 | 3 | RSC-20240104-00003 | A | Closed | 933.51 | 87 | 2024-01-04 | 2024-01-04T15:42:27 | 2024-01-04T15:42:36+00:00 | Supplier replenishment | None | None | 3 | 3 | IN | None |
| 4 | 4 | RSC-20240105-00004 | A | Closed | 675.99 | 63 | 2024-01-05 | 2024-01-05T15:34:09 | 2024-01-05T15:35:19+00:00 | Supplier replenishment | None | None | 4 | 4 | IN | None |
| 5 | 5 | RSC-20240107-00005 | A | Closed | 439.93 | 41 | 2024-01-07 | 2024-01-07T10:53:30 | 2024-01-07T10:54:21+00:00 | Supplier replenishment | None | None | 5 | 5 | IN | None |

## STOCK_BALANCES

100 rows. One snapshot per warehouse and product: opening stock plus the signed Closed movements equals `quantity_on_hand`. No trigger updates it automatically.

First 5 rows:

| balance_id | warehouse_id | product_id | opening_quantity | quantity_on_hand | reorder_level |
|---|---|---|---|---|---|
| 1 | 1 | 1 | 100 | 173 | 60 |
| 2 | 2 | 2 | 94 | 154 | 100 |
| 3 | 3 | 3 | 163 | 300 | 100 |
| 4 | 4 | 4 | 134 | 212 | 100 |
| 5 | 5 | 5 | 128 | 158 | 60 |

## EMPLOYEES

199 rows. Staff. Each warehouse has one Warehouse Manager (manager_employee_id NULL) and the rest report to them.

First 5 rows:

| employee_id | warehouse_id | manager_employee_id | first_name | last_name | job_title | email | hire_date | termination_date | employment_status |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | None | Elijah | Garcia | Warehouse Manager | elijah.garcia.1@maplemain-sc.example.com | 2013-10-21 | None | Active |
| 2 | 1 | 1 | Joseph | Chen | Shift Supervisor | joseph.chen.2@maplemain-sc.example.com | 2021-09-24 | None | Active |
| 3 | 1 | 1 | Mason | Ahmed | Receiving Clerk | mason.ahmed.3@maplemain-sc.example.com | 2019-09-28 | None | Active |
| 4 | 1 | 1 | Leo | Martinez | Receiving Clerk | leo.martinez.4@maplemain-sc.example.com | 2015-04-01 | None | Active |
| 5 | 1 | 1 | Sofia | Reed | Picker | sofia.reed.5@maplemain-sc.example.com | 2021-04-10 | None | Active |

## PURCHASE_ORDERS

75 rows. Purchase orders to outside suppliers (never the company plant, supplier 50). expected_date = order_date + supplier lead_time_days. Received POs match a Closed supplier receipt.

First 5 rows:

| purchase_order_id | supplier_id | warehouse_id | po_number | order_date | expected_date | po_status |
|---|---|---|---|---|---|---|
| 1 | 1 | 1 | PO-24-00001 | 2023-12-29 | 2024-01-01 | Received |
| 2 | 2 | 2 | PO-24-00002 | 2023-12-27 | 2024-01-01 | Received |
| 3 | 3 | 3 | PO-24-00003 | 2023-12-29 | 2024-01-01 | Received |
| 4 | 4 | 4 | PO-24-00004 | 2023-12-27 | 2024-01-03 | Received |
| 5 | 5 | 5 | PO-24-00005 | 2023-12-31 | 2024-01-07 | Received |

## PURCHASE_ORDER_LINES

106 rows. PO lines. receipt_movement_id links a line to the stock movement that received it; December 2024 POs are still open and have no receipt.

First 5 rows:

| po_line_id | purchase_order_id | product_id | ordered_units | unit_cost | received_units | receipt_movement_id |
|---|---|---|---|---|---|---|
| 1 | 1 | 1 | 59 | 10.73 | 59 | 1 |
| 2 | 2 | 2 | 40 | 10.73 | 40 | 2 |
| 3 | 3 | 3 | 87 | 10.73 | 87 | 3 |
| 4 | 4 | 4 | 63 | 10.73 | 63 | 4 |
| 5 | 5 | 5 | 41 | 10.73 | 41 | 5 |

## QUALITY_INSPECTIONS

50 rows. Goods-in inspection of each received PO by staff at the receiving warehouse.

First 5 rows:

| inspection_id | purchase_order_id | inspection_date | sample_size | defects_found | inspection_result | inspector_employee_id |
|---|---|---|---|---|---|---|
| 1 | 1 | 2024-01-01 | 20 | 2 | AcceptedWithDefects | 1 |
| 2 | 2 | 2024-01-02 | 20 | 0 | Accepted | 8 |
| 3 | 3 | 2024-01-04 | 20 | 0 | Accepted | 12 |
| 4 | 4 | 2024-01-05 | 20 | 0 | Accepted | 13 |
| 5 | 5 | 2024-01-07 | 20 | 0 | Accepted | 17 |

## SUPPLIER_PRODUCTS

103 rows. Approved supplier catalogue: which outside supplier sells which Bought product, and at what contract cost.

First 5 rows:

| supplier_product_id | supplier_id | product_id | supplier_sku | contract_unit_cost | min_order_units |
|---|---|---|---|---|---|
| 1 | 1 | 1 | S01-00001 | 10.57 | 48 |
| 2 | 2 | 2 | S02-00002 | 10.66 | 48 |
| 3 | 3 | 3 | S03-00003 | 10.63 | 12 |
| 4 | 4 | 4 | S04-00004 | 10.43 | 24 |
| 5 | 5 | 5 | S05-00005 | 10.4 | 24 |

## STORES

50 rows. Maple & Main stores supplied by the warehouses.

First 5 rows:

| store_id | store_name | store_code | city | region |
|---|---|---|---|---|
| 1 | Maple & Main Chicago #1 | ST-001 | Chicago | North |
| 2 | Maple & Main Dallas #1 | ST-002 | Dallas | South |
| 3 | Maple & Main Seattle #1 | ST-003 | Seattle | West |
| 4 | Maple & Main Boston #1 | ST-004 | Boston | East |
| 5 | Maple & Main Atlanta #1 | ST-005 | Atlanta | South |

## DISPATCH_DESTINATIONS

100 rows. Destination store of every dispatch movement (category B), always in the warehouse region.

First 5 rows:

| movement_id | store_id |
|---|---|
| 101 | 42 |
| 102 | 39 |
| 103 | 48 |
| 104 | 50 |
| 105 | 9 |

## CYCLE_COUNTS

60 rows. January 2025 physical counts. system_quantity = stock_balances.quantity_on_hand; variance = counted_quantity − system_quantity.

First 5 rows:

| cycle_count_id | warehouse_id | product_id | count_date | system_quantity | counted_quantity | counted_by_employee_id |
|---|---|---|---|---|---|---|
| 1 | 34 | 34 | 2025-01-10 | 101 | 99 | 130 |
| 2 | 44 | 94 | 2025-01-19 | 222 | 223 | 174 |
| 3 | 10 | 10 | 2025-01-02 | 217 | 217 | 34 |
| 4 | 21 | 71 | 2025-01-12 | 146 | 146 | 80 |
| 5 | 12 | 62 | 2025-01-19 | 126 | 126 | 44 |

## STOCK_MOVEMENT_STATUS_HISTORY

672 rows. Workflow history of stock movements: Pending → Open → Closed. The latest row per stock movement matches its current status. Only Closed movements affect balances.

First 5 rows:

| status_history_id | movement_id | from_status | to_status | changed_at |
|---|---|---|---|---|
| 1 | 1 | None | Pending | 2024-01-01T09:23:30 |
| 2 | 1 | Pending | Open | 2024-01-01T12:45:30 |
| 3 | 1 | Open | Closed | 2024-01-02T02:03:30 |
| 4 | 2 | None | Pending | 2024-01-02T14:35:18 |
| 5 | 2 | Pending | Open | 2024-01-02T18:13:18 |
