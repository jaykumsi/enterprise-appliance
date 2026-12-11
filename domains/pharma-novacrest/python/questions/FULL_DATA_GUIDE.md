# Full practice data — novacrest_full.py

[All topics](README.md)

The full Novacrest Pharmaceuticals source system: the same 17 tables and rows as the SQL Server scripts and the lakehouse files, as Python lists of dicts. Copy [novacrest_full.py](novacrest_full.py) next to your answer file and use `from novacrest_full import *`. Columns are snake_case; money is float, flags are bool, dates and timestamps are ISO strings (`datetime.fromisoformat` reads them) and missing values are `None`.

**17 tables, 6,443 rows.**

## How the tables join

Each line is child.column -> parent.column (many children to one parent).

```text
BATCHES.supplier_id -> SUPPLIERS.supplier_id
BATCHES.parent_batch_id -> BATCHES.batch_id
BATCHES.product_id -> PRODUCTS.product_id
INVENTORY.batch_id -> BATCHES.batch_id
INVENTORY.warehouse_id -> WAREHOUSES.warehouse_id
PRODUCT_FORMULATIONS.product_id -> PRODUCTS.product_id
PRODUCT_FORMULATIONS.ingredient_id -> ACTIVE_INGREDIENTS.ingredient_id
PRODUCT_DETAILS.product_id -> PRODUCTS.product_id
EMPLOYEES.warehouse_id -> WAREHOUSES.warehouse_id
EMPLOYEES.manager_employee_id -> EMPLOYEES.employee_id
QUALITY_TESTS.batch_id -> BATCHES.batch_id
QUALITY_TESTS.analyst_employee_id -> EMPLOYEES.employee_id
BATCH_RELEASES.batch_id -> BATCHES.batch_id
BATCH_RELEASES.released_by_employee_id -> EMPLOYEES.employee_id
RECALLS.batch_id -> BATCHES.batch_id
SALES_ORDERS.customer_id -> CUSTOMERS.customer_id
SALES_ORDERS.warehouse_id -> WAREHOUSES.warehouse_id
SALES_ORDER_LINES.sales_order_id -> SALES_ORDERS.sales_order_id
SALES_ORDER_LINES.batch_id -> BATCHES.batch_id
TEMPERATURE_LOGS.warehouse_id -> WAREHOUSES.warehouse_id
BATCH_STATUS_HISTORY.batch_id -> BATCHES.batch_id
```

| Table | Rows | What one row is |
|---|---:|---|
| [SUPPLIERS](#suppliers) | 50 | Each supplier can supply multiple batches. |
| [PRODUCTS](#products) | 50 | A product can be manufactured in many batches. |
| [WAREHOUSES](#warehouses) | 50 | Locations holding stock from several batches. |
| [BATCHES](#batches) | 240 | The main business event. The optional parent ID links an event to a related earlier event. |
| [INVENTORY](#inventory) | 408 | Bridge between batches and warehouses; one row per batch/location. |
| [ACTIVE_INGREDIENTS](#active_ingredients) | 25 | Active pharmaceutical ingredients and their therapeutic class. |
| [PRODUCT_FORMULATIONS](#product_formulations) | 50 | Recipe of each product: one active ingredient and its strength per tablet. |
| [PRODUCT_DETAILS](#product_details) | 50 | Packaging and storage details (1:1 with products). |
| [EMPLOYEES](#employees) | 205 | Staff. Each warehouse has one Site Director (manager_employee_id NULL) and the rest report to them. |
| [QUALITY_TESTS](#quality_tests) | 895 | Quality-control results. Closed batches passed all four tests; Open batches are mid-testing (some with a failure under investigation); Pending batches have at most one test. |
| [BATCH_RELEASES](#batch_releases) | 204 | QA release of Closed batches, signed by a QA Manager after the last test. expiry_date = manufacture_date + the product shelf life. Only released batches hold inventory. |
| [RECALLS](#recalls) | 4 | Voluntary batch recalls. Stock of a recalled batch is quarantined and never sold. |
| [CUSTOMERS](#customers) | 80 | Licensed buyers of finished product. |
| [SALES_ORDERS](#sales_orders) | 299 | Customer orders placed after the 2025-01-10 inventory count, shipped from one warehouse. |
| [SALES_ORDER_LINES](#sales_order_lines) | 561 | Order lines pick a specific batch held at the order warehouse. Shipped and Open quantities per batch and warehouse never exceed the counted quantity_on_hand; recalled batches are never picked. |
| [TEMPERATURE_LOGS](#temperature_logs) | 2600 | Weekly warehouse readings for 2024. is_excursion is true when the temperature is outside 15-25 C. |
| [BATCH_STATUS_HISTORY](#batch_status_history) | 672 | Workflow history of batches: Pending → Open → Closed. The latest row per batch matches its current status. Closed means released by QA. |

## SUPPLIERS

50 rows. Each supplier can supply multiple batches.

First 5 rows:

| supplier_id | supplier_name | supplier_code | region |
|---|---|---|---|
| 1 | Cedar Grove Pharmaceuticals | PS-0001 | North |
| 2 | Northstar Pharmaceuticals | PS-0002 | South |
| 3 | Riverbend Pharmaceuticals | PS-0003 | West |
| 4 | Summit Ridge Pharmaceuticals | PS-0004 | East |
| 5 | Oak Harbor Pharmaceuticals | PS-0005 | South |

## PRODUCTS

50 rows. A product can be manufactured in many batches.

First 5 rows:

| product_id | product_name | product_code | standard_cost |
|---|---|---|---|
| 1 | Acetaminophen 325mg tablet - 30 count | PH-00001 | 2.4 |
| 2 | Acetaminophen 500mg tablet - 30 count | PH-00002 | 3.0 |
| 3 | Ibuprofen 200mg tablet - 30 count | PH-00003 | 3.0 |
| 4 | Ibuprofen 400mg tablet - 30 count | PH-00004 | 3.9 |
| 5 | Cetirizine 5mg tablet - 30 count | PH-00005 | 5.4 |

## WAREHOUSES

50 rows. Locations holding stock from several batches.

First 5 rows:

| warehouse_id | warehouse_name | warehouse_code | capacity |
|---|---|---|---|
| 1 | Chicago Pharma Distribution | PW-0001 | 38000 |
| 2 | Dallas Pharma Distribution | PW-0002 | 58000 |
| 3 | Seattle Pharma Distribution | PW-0003 | 34000 |
| 4 | Boston Pharma Distribution | PW-0004 | 59000 |
| 5 | Atlanta Pharma Distribution | PW-0005 | 46000 |

## BATCHES

240 rows. The main business event. The optional parent ID links an event to a related earlier event.

First 5 rows:

| batch_id | supplier_id | batch_code | batch_type | status | batch_cost | pack_count | manufacture_date | produced_at | recorded_at | note | backup_note | parent_batch_id | product_id |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | PHA-20240101-00001 | B | Closed | 1728.0 | 720 | 2024-01-01 | 2024-01-01T09:17:15 | 2024-01-01T09:18:37+00:00 | Quality release complete | None | None | 1 |
| 2 | 2 | PHA-20240102-00002 | B | Closed | 2880.0 | 960 | 2024-01-02 | 2024-01-02T17:13:16 | 2024-01-02T17:14:17+00:00 | Quality release complete | None | None | 2 |
| 3 | 3 | PHA-20240104-00003 | B | Closed | 720.0 | 240 | 2024-01-04 | 2024-01-04T17:22:31 | 2024-01-04T17:23:10+00:00 | Quality release complete | None | None | 3 |
| 4 | 4 | PHA-20240105-00004 | A | Closed | 3744.0 | 960 | 2024-01-05 | 2024-01-05T11:18:57 | 2024-01-05T11:19:03+00:00 | Quality release complete | None | None | 4 |
| 5 | 5 | PHA-20240107-00005 | A | Closed | 1296.0 | 240 | 2024-01-07 | 2024-01-07T16:41:14 | 2024-01-07T16:41:46+00:00 | Quality release complete | None | None | 5 |

## INVENTORY

408 rows. Bridge between batches and warehouses; one row per batch/location.

First 5 rows:

| inventory_id | batch_id | warehouse_id | quantity_on_hand | last_count_date |
|---|---|---|---|---|
| 1 | 1 | 1 | 30 | 2025-01-10 |
| 2 | 1 | 2 | 31 | 2025-01-10 |
| 3 | 2 | 2 | 356 | 2025-01-10 |
| 4 | 2 | 3 | 357 | 2025-01-10 |
| 5 | 3 | 3 | 73 | 2025-01-10 |

## ACTIVE_INGREDIENTS

25 rows. Active pharmaceutical ingredients and their therapeutic class.

First 5 rows:

| ingredient_id | ingredient_name | therapeutic_class | requires_prescription |
|---|---|---|---|
| 1 | Acetaminophen | Analgesic | False |
| 2 | Amlodipine | Antihypertensive | True |
| 3 | Atorvastatin | Statin | True |
| 4 | Calcium Carbonate | Supplement | False |
| 5 | Cetirizine | Antihistamine | False |

## PRODUCT_FORMULATIONS

50 rows. Recipe of each product: one active ingredient and its strength per tablet.

First 5 rows:

| formulation_id | product_id | ingredient_id | strength_value | strength_unit |
|---|---|---|---|---|
| 1 | 1 | 1 | 325.0 | mg |
| 2 | 2 | 1 | 500.0 | mg |
| 3 | 3 | 9 | 200.0 | mg |
| 4 | 4 | 9 | 400.0 | mg |
| 5 | 5 | 5 | 5.0 | mg |

## PRODUCT_DETAILS

50 rows. Packaging and storage details (1:1 with products).

First 5 rows:

| product_id | dosage_form | tablets_per_pack | storage_condition | shelf_life_months |
|---|---|---|---|---|
| 1 | Tablet | 30 | Store at 15-25 C | 36 |
| 2 | Tablet | 30 | Store at 15-25 C | 24 |
| 3 | Tablet | 30 | Store at 15-25 C | 24 |
| 4 | Tablet | 30 | Store at 15-25 C | 36 |
| 5 | Tablet | 30 | Store at 15-25 C | 24 |

## EMPLOYEES

205 rows. Staff. Each warehouse has one Site Director (manager_employee_id NULL) and the rest report to them.

First 5 rows:

| employee_id | warehouse_id | manager_employee_id | first_name | last_name | job_title | email | hire_date | termination_date | employment_status |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | None | Joseph | Morgan | Site Director | joseph.morgan.1@novacrest.example.com | 2017-03-15 | None | Active |
| 2 | 1 | 1 | Henry | Clark | Inventory Controller | henry.clark.2@novacrest.example.com | 2017-07-27 | None | Active |
| 3 | 1 | 1 | Alexander | Clark | QA Manager | alexander.clark.3@novacrest.example.com | 2024-07-27 | None | Active |
| 4 | 1 | 1 | Ella | Carter | QA Analyst | ella.carter.4@novacrest.example.com | 2020-10-11 | None | Active |
| 5 | 2 | None | Ella | Martinez | Site Director | ella.martinez.5@novacrest.example.com | 2018-06-16 | None | Active |

## QUALITY_TESTS

895 rows. Quality-control results. Closed batches passed all four tests; Open batches are mid-testing (some with a failure under investigation); Pending batches have at most one test.

First 5 rows:

| quality_test_id | batch_id | test_type | result_value | lower_limit | upper_limit | unit | test_result | tested_at | analyst_employee_id |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | Assay | 96.82 | 95.0 | 105.0 | % | Pass | 2024-01-02T01:17:15 | 182 |
| 2 | 1 | Dissolution | 95.9 | 80.0 | 100.0 | % | Pass | 2024-01-03T09:17:15 | 143 |
| 3 | 1 | Content Uniformity | 9.69 | 0.0 | 15.0 | AV | Pass | 2024-01-03T22:17:15 | 195 |
| 4 | 1 | Microbial Limits | 165.0 | 0.0 | 1000.0 | cfu/g | Pass | 2024-01-05T06:17:15 | 143 |
| 5 | 2 | Assay | 98.49 | 95.0 | 105.0 | % | Pass | 2024-01-04T21:13:16 | 174 |

## BATCH_RELEASES

204 rows. QA release of Closed batches, signed by a QA Manager after the last test. expiry_date = manufacture_date + the product shelf life. Only released batches hold inventory.

First 5 rows:

| release_id | batch_id | release_date | released_by_employee_id | expiry_date |
|---|---|---|---|---|
| 1 | 1 | 2024-01-06 | 186 | 2027-01-01 |
| 2 | 2 | 2024-01-11 | 48 | 2026-01-02 |
| 3 | 3 | 2024-01-15 | 89 | 2026-01-04 |
| 4 | 4 | 2024-01-11 | 161 | 2027-01-05 |
| 5 | 5 | 2024-01-16 | 144 | 2026-01-07 |

## RECALLS

4 rows. Voluntary batch recalls. Stock of a recalled batch is quarantined and never sold.

First 5 rows:

| recall_id | batch_id | recall_date | recall_class | reason | recall_status |
|---|---|---|---|---|---|
| 1 | 91 | 2024-12-02 | II | Label misprint on carton | Completed |
| 2 | 154 | 2024-10-21 | III | Out-of-specification stability result | Ongoing |
| 3 | 163 | 2024-11-04 | III | Foreign particulate complaint | Completed |
| 4 | 183 | 2024-12-30 | II | Seal integrity defect | Ongoing |

## CUSTOMERS

80 rows. Licensed buyers of finished product.

First 5 rows:

| customer_id | customer_name | customer_type | city | state | license_number |
|---|---|---|---|---|---|
| 1 | Portland General Hospital | Hospital | Portland | OR | PL-40037 |
| 2 | Blue Heron Health Wholesale | Wholesaler | Tampa | FL | PL-40074 |
| 3 | Meadow Glen Family Clinic | Clinic | Richmond | VA | PL-40111 |
| 4 | Maple Ridge Pharmacy | Pharmacy | Boston | MA | PL-40148 |
| 5 | Detroit General Hospital | Hospital | Detroit | MI | PL-40185 |

## SALES_ORDERS

299 rows. Customer orders placed after the 2025-01-10 inventory count, shipped from one warehouse.

First 5 rows:

| sales_order_id | customer_id | warehouse_id | order_reference | order_date | order_status |
|---|---|---|---|---|---|
| 1 | 62 | 36 | SO-2025-00001 | 2025-02-15 | Shipped |
| 2 | 37 | 31 | SO-2025-00002 | 2025-01-29 | Open |
| 3 | 29 | 36 | SO-2025-00003 | 2025-03-04 | Shipped |
| 4 | 54 | 2 | SO-2025-00004 | 2025-02-07 | Shipped |
| 5 | 29 | 37 | SO-2025-00005 | 2025-03-11 | Cancelled |

## SALES_ORDER_LINES

561 rows. Order lines pick a specific batch held at the order warehouse. Shipped and Open quantities per batch and warehouse never exceed the counted quantity_on_hand; recalled batches are never picked.

First 5 rows:

| sales_order_line_id | sales_order_id | batch_id | quantity_packs | unit_price |
|---|---|---|---|---|
| 1 | 1 | 136 | 28 | 7.88 |
| 2 | 2 | 180 | 11 | 10.41 |
| 3 | 3 | 185 | 62 | 6.95 |
| 4 | 4 | 202 | 104 | 5.36 |
| 5 | 4 | 152 | 71 | 4.84 |

## TEMPERATURE_LOGS

2600 rows. Weekly warehouse readings for 2024. is_excursion is true when the temperature is outside 15-25 C.

First 5 rows:

| temperature_log_id | warehouse_id | reading_at | temperature_c | humidity_percent | is_excursion |
|---|---|---|---|---|---|
| 1 | 1 | 2024-01-03T11:43:00 | 20.2 | 60.0 | False |
| 2 | 1 | 2024-01-10T06:59:00 | 18.0 | 31.0 | False |
| 3 | 1 | 2024-01-17T07:50:00 | 20.3 | 35.0 | False |
| 4 | 1 | 2024-01-24T12:50:00 | 21.8 | 37.0 | False |
| 5 | 1 | 2024-01-31T09:59:00 | 24.3 | 55.0 | False |

## BATCH_STATUS_HISTORY

672 rows. Workflow history of batches: Pending → Open → Closed. The latest row per batch matches its current status. Closed means released by QA.

First 5 rows:

| status_history_id | batch_id | from_status | to_status | changed_at |
|---|---|---|---|---|
| 1 | 1 | None | Pending | 2024-01-01T09:17:15 |
| 2 | 1 | Pending | Open | 2024-01-02T11:36:15 |
| 3 | 1 | Open | Closed | 2024-01-02T21:12:15 |
| 4 | 2 | None | Pending | 2024-01-02T17:13:16 |
| 5 | 2 | Pending | Open | 2024-01-03T04:40:16 |
