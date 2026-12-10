# Novacrest Pharmaceuticals (Pharma)

A drug manufacturer. Suppliers produce batches of products; released batches are stocked in warehouses.

**[Download the complete dataset (zip)](../lakehouse.zip)**: CSV, JSON, Parquet, SQL and this guide.

| | |
|---|---|
| Company | Novacrest Pharmaceuticals |
| Curriculum domain | `pharma` (same tables and keys as the SQL course) |
| Tables | 17: 5 from the SQL course, 12 added for the project |
| Rows | 6,443 |
| Formats | CSV, newline-delimited JSON, Parquet (same rows in each) |
| Source system | `MFG_EXECUTION`, batch `BATCH_20260101_001` |
| Databricks catalog | `novacrest_pharma` |

## What to do with it

Start with [PROJECT.md](PROJECT.md). It lists the Gold tables and reports to build.

## Data model

```mermaid
erDiagram
    SUPPLIERS ||--o{ BATCHES : "supplier_id"
    PRODUCTS ||--o{ BATCHES : "product_id"
    BATCHES ||--o{ INVENTORY : "batch_id"
    WAREHOUSES ||--o{ INVENTORY : "warehouse_id"
    PRODUCTS ||--o{ PRODUCT_FORMULATIONS : "product_id"
    ACTIVE_INGREDIENTS ||--o{ PRODUCT_FORMULATIONS : "ingredient_id"
    PRODUCTS ||--|| PRODUCT_DETAILS : "product_id"
    WAREHOUSES ||--o{ EMPLOYEES : "warehouse_id"
    BATCHES ||--o{ QUALITY_TESTS : "batch_id"
    EMPLOYEES ||--o{ QUALITY_TESTS : "analyst_employee_id"
    BATCHES ||--o{ BATCH_RELEASES : "batch_id"
    EMPLOYEES ||--o{ BATCH_RELEASES : "released_by_employee_id"
    BATCHES ||--o{ RECALLS : "batch_id"
    CUSTOMERS ||--o{ SALES_ORDERS : "customer_id"
    WAREHOUSES ||--o{ SALES_ORDERS : "warehouse_id"
    SALES_ORDERS ||--o{ SALES_ORDER_LINES : "sales_order_id"
    BATCHES ||--o{ SALES_ORDER_LINES : "batch_id"
    WAREHOUSES ||--o{ TEMPERATURE_LOGS : "warehouse_id"
    BATCHES ||--o{ BATCH_STATUS_HISTORY : "batch_id"
    SUPPLIERS {
        int supplier_id PK
    }
    PRODUCTS {
        int product_id PK
    }
    WAREHOUSES {
        int warehouse_id PK
    }
    BATCHES {
        int batch_id PK
        int supplier_id FK
        int parent_batch_id FK
        int product_id FK
    }
    INVENTORY {
        int inventory_id PK
        int batch_id FK
        int warehouse_id FK
    }
    ACTIVE_INGREDIENTS {
        int ingredient_id PK
    }
    PRODUCT_FORMULATIONS {
        int formulation_id PK
        int product_id FK
        int ingredient_id FK
    }
    PRODUCT_DETAILS {
        int product_id PK, FK
    }
    EMPLOYEES {
        int employee_id PK
        int warehouse_id FK
        int manager_employee_id FK
    }
    QUALITY_TESTS {
        int quality_test_id PK
        int batch_id FK
        int analyst_employee_id FK
    }
    BATCH_RELEASES {
        int release_id PK
        int batch_id FK
        int released_by_employee_id FK
    }
    RECALLS {
        int recall_id PK
        int batch_id FK
    }
    CUSTOMERS {
        int customer_id PK
    }
    SALES_ORDERS {
        int sales_order_id PK
        int customer_id FK
        int warehouse_id FK
    }
    SALES_ORDER_LINES {
        int sales_order_line_id PK
        int sales_order_id FK
        int batch_id FK
    }
    TEMPERATURE_LOGS {
        int temperature_log_id PK
        int warehouse_id FK
    }
    BATCH_STATUS_HISTORY {
        int status_history_id PK
        int batch_id FK
    }
```

## Tables

Tables marked **Course** are the ones used in the SQL course assignments, unchanged. The **Added** tables extend the same company and join to the course tables by key.

| Table | Source | Rows | Primary key | Description |
|---|---|---:|---|---|
| [`suppliers`](#suppliers) | Course (Suppliers) | 50 | `supplier_id` | Each supplier can supply multiple batches. |
| [`products`](#products) | Course (Products) | 50 | `product_id` | A product can be manufactured in many batches. |
| [`warehouses`](#warehouses) | Course (Warehouses) | 50 | `warehouse_id` | Locations holding stock from several batches. |
| [`batches`](#batches) | Course (Batches) | 240 | `batch_id` | The main business event. The optional parent ID links an event to a related earlier event. |
| [`inventory`](#inventory) | Course (Inventory) | 408 | `inventory_id` | Bridge between batches and warehouses; one row per batch/location. |
| [`active_ingredients`](#active-ingredients) | Added | 25 | `ingredient_id` | Active pharmaceutical ingredients and their therapeutic class. |
| [`product_formulations`](#product-formulations) | Added | 50 | `formulation_id` | Recipe of each product: one active ingredient and its strength per tablet. |
| [`product_details`](#product-details) | Added | 50 | `product_id` | Packaging and storage details (1:1 with products). |
| [`employees`](#employees) | Added | 205 | `employee_id` | Staff. Each warehouse has one Site Director (manager_employee_id NULL) and the rest report to them. |
| [`quality_tests`](#quality-tests) | Added | 895 | `quality_test_id` | Quality-control results. Closed batches passed all four tests; Open batches are mid-testing (some with a failure under investigation); Pending batches have at most one test. |
| [`batch_releases`](#batch-releases) | Added | 204 | `release_id` | QA release of Closed batches, signed by a QA Manager after the last test. expiry_date = manufacture_date + the product shelf life. Only released batches hold inventory. |
| [`recalls`](#recalls) | Added | 4 | `recall_id` | Voluntary batch recalls. Stock of a recalled batch is quarantined and never sold. |
| [`customers`](#customers) | Added | 80 | `customer_id` | Licensed buyers of finished product. |
| [`sales_orders`](#sales-orders) | Added | 299 | `sales_order_id` | Customer orders placed after the 2025-01-10 inventory count, shipped from one warehouse. |
| [`sales_order_lines`](#sales-order-lines) | Added | 561 | `sales_order_line_id` | Order lines pick a specific batch held at the order warehouse. Shipped and Open quantities per batch and warehouse never exceed the counted quantity_on_hand; recalled batches are never picked. |
| [`temperature_logs`](#temperature-logs) | Added | 2,600 | `temperature_log_id` | Weekly warehouse readings for 2024. is_excursion is true when the temperature is outside 15-25 C. |
| [`batch_status_history`](#batch-status-history) | Added | 672 | `status_history_id` | Workflow history of batches: Pending → Open → Closed. The latest row per batch matches its current status. Closed means released by QA. |

## Business rules

Track product batches from suppliers to warehouse stock. Identify unstocked batches and zero-stock locations.

`batch_type` A=scheduled run, B=contract run, C=small run. Costs and inventory use 30-tablet packs. Inventory is a 2025-01-10 snapshot; held batches have no released stock.

- Amounts on header rows are already totals. Do not multiply them by package, unit or item counts.
- Every foreign key matches a parent row. NULLs are real NULLs, not zero.
- All data is fictional. Emails use example.com. Amounts are illustrative training values.

## Column dictionary

### suppliers

| Column | Type | Null | Notes |
|---|---|---|---|
| `supplier_id` | INT | No | Primary key |
| `supplier_name` | STRING | No |  |
| `supplier_code` | STRING | No |  |
| `region` | STRING | No |  |

Rules: Unique: `supplier_code`; `supplier_name` is not blank.

### products

| Column | Type | Null | Notes |
|---|---|---|---|
| `product_id` | INT | No | Primary key |
| `product_name` | STRING | No |  |
| `product_code` | STRING | No |  |
| `standard_cost` | DECIMAL(12,2) | No |  |

Rules: Unique: `product_code`; `standard_cost >= 0`; `product_name` is not blank.

### warehouses

| Column | Type | Null | Notes |
|---|---|---|---|
| `warehouse_id` | INT | No | Primary key |
| `warehouse_name` | STRING | No |  |
| `warehouse_code` | STRING | No |  |
| `capacity` | INT | No |  |

Rules: Unique: `warehouse_code`; `capacity > 0`; `warehouse_name` is not blank.

### batches

| Column | Type | Null | Notes |
|---|---|---|---|
| `batch_id` | INT | No | Primary key |
| `supplier_id` | INT | No | → `suppliers.supplier_id` |
| `batch_code` | STRING | No |  |
| `batch_type` | STRING | No |  |
| `status` | STRING | No |  |
| `batch_cost` | DECIMAL(12,2) | Yes |  |
| `pack_count` | INT | No |  |
| `manufacture_date` | DATE | No |  |
| `produced_at` | TIMESTAMP | No |  |
| `recorded_at` | TIMESTAMP | No |  |
| `note` | STRING | Yes |  |
| `backup_note` | STRING | Yes |  |
| `parent_batch_id` | INT | Yes | → `batches.batch_id` |
| `product_id` | INT | No | → `products.product_id` |

Rules: Unique: `batch_code`; `batch_type IN ('A','B','C')`; `status IN ('Open','Closed','Pending')`; `batch_cost >= 0`; `pack_count > 0`; `parent_batch_id IS NULL OR parent_batch_id <> batch_id`; `batch_code` is not blank.

### inventory

| Column | Type | Null | Notes |
|---|---|---|---|
| `inventory_id` | INT | No | Primary key |
| `batch_id` | INT | No | → `batches.batch_id` |
| `warehouse_id` | INT | No | → `warehouses.warehouse_id` |
| `quantity_on_hand` | INT | No |  |
| `last_count_date` | DATE | No |  |

Rules: Unique: `batch_id, warehouse_id`; `quantity_on_hand >= 0`.

### active_ingredients

| Column | Type | Null | Notes |
|---|---|---|---|
| `ingredient_id` | INT | No | Primary key |
| `ingredient_name` | STRING | No |  |
| `therapeutic_class` | STRING | No |  |
| `requires_prescription` | BOOLEAN | No |  |

Rules: Unique: `ingredient_name`.

### product_formulations

| Column | Type | Null | Notes |
|---|---|---|---|
| `formulation_id` | INT | No | Primary key |
| `product_id` | INT | No | → `products.product_id` |
| `ingredient_id` | INT | No | → `active_ingredients.ingredient_id` |
| `strength_value` | DECIMAL(10,2) | No |  |
| `strength_unit` | STRING | No |  |

Rules: Unique: `product_id, ingredient_id`; `strength_value > 0`.

### product_details

| Column | Type | Null | Notes |
|---|---|---|---|
| `product_id` | INT | No | Primary key; → `products.product_id` |
| `dosage_form` | STRING | No |  |
| `tablets_per_pack` | INT | No |  |
| `storage_condition` | STRING | No |  |
| `shelf_life_months` | INT | No |  |

Rules: `tablets_per_pack > 0`; `shelf_life_months > 0`.

### employees

| Column | Type | Null | Notes |
|---|---|---|---|
| `employee_id` | INT | No | Primary key |
| `warehouse_id` | INT | No | → `warehouses.warehouse_id` |
| `manager_employee_id` | INT | Yes | → `employees.employee_id` |
| `first_name` | STRING | No |  |
| `last_name` | STRING | No |  |
| `job_title` | STRING | No |  |
| `email` | STRING | No |  |
| `hire_date` | DATE | No |  |
| `termination_date` | DATE | Yes |  |
| `employment_status` | STRING | No |  |

Rules: Unique: `email`; `employment_status IN ('Active','OnLeave','Terminated')`; `termination_date IS NULL OR termination_date >= hire_date`; `manager_employee_id IS NULL OR manager_employee_id <> employee_id`.

### quality_tests

| Column | Type | Null | Notes |
|---|---|---|---|
| `quality_test_id` | INT | No | Primary key |
| `batch_id` | INT | No | → `batches.batch_id` |
| `test_type` | STRING | No |  |
| `result_value` | DECIMAL(10,2) | No |  |
| `lower_limit` | DECIMAL(10,2) | No |  |
| `upper_limit` | DECIMAL(10,2) | No |  |
| `unit` | STRING | No |  |
| `test_result` | STRING | No |  |
| `tested_at` | TIMESTAMP | No |  |
| `analyst_employee_id` | INT | No | → `employees.employee_id` |

Rules: Unique: `batch_id, test_type`; `test_result IN ('Pass','Fail')`; `upper_limit >= lower_limit`; `(test_result = 'Pass' AND result_value BETWEEN lower_limit AND upper_limit) OR (test_result = 'Fail' AND (result_value < lower_limit OR result_value > upper_limit))`.

### batch_releases

| Column | Type | Null | Notes |
|---|---|---|---|
| `release_id` | INT | No | Primary key |
| `batch_id` | INT | No | → `batches.batch_id` |
| `release_date` | DATE | No |  |
| `released_by_employee_id` | INT | No | → `employees.employee_id` |
| `expiry_date` | DATE | No |  |

Rules: Unique: `batch_id`; `expiry_date > release_date`.

### recalls

| Column | Type | Null | Notes |
|---|---|---|---|
| `recall_id` | INT | No | Primary key |
| `batch_id` | INT | No | → `batches.batch_id` |
| `recall_date` | DATE | No |  |
| `recall_class` | STRING | No |  |
| `reason` | STRING | No |  |
| `recall_status` | STRING | No |  |

Rules: Unique: `batch_id`; `recall_class IN ('I','II','III')`; `recall_status IN ('Ongoing','Completed')`.

### customers

| Column | Type | Null | Notes |
|---|---|---|---|
| `customer_id` | INT | No | Primary key |
| `customer_name` | STRING | No |  |
| `customer_type` | STRING | No |  |
| `city` | STRING | No |  |
| `state` | STRING | No |  |
| `license_number` | STRING | No |  |

Rules: Unique: `customer_name`; Unique: `license_number`; `customer_type IN ('Pharmacy','Hospital','Wholesaler','Clinic')`.

### sales_orders

| Column | Type | Null | Notes |
|---|---|---|---|
| `sales_order_id` | INT | No | Primary key |
| `customer_id` | INT | No | → `customers.customer_id` |
| `warehouse_id` | INT | No | → `warehouses.warehouse_id` |
| `order_reference` | STRING | No |  |
| `order_date` | DATE | No |  |
| `order_status` | STRING | No |  |

Rules: Unique: `order_reference`; `order_status IN ('Shipped','Open','Cancelled')`.

### sales_order_lines

| Column | Type | Null | Notes |
|---|---|---|---|
| `sales_order_line_id` | INT | No | Primary key |
| `sales_order_id` | INT | No | → `sales_orders.sales_order_id` |
| `batch_id` | INT | No | → `batches.batch_id` |
| `quantity_packs` | INT | No |  |
| `unit_price` | DECIMAL(12,2) | No |  |

Rules: Unique: `sales_order_id, batch_id`; `quantity_packs > 0`; `unit_price > 0`.

### temperature_logs

| Column | Type | Null | Notes |
|---|---|---|---|
| `temperature_log_id` | INT | No | Primary key |
| `warehouse_id` | INT | No | → `warehouses.warehouse_id` |
| `reading_at` | TIMESTAMP | No |  |
| `temperature_c` | DECIMAL(5,1) | No |  |
| `humidity_percent` | DECIMAL(5,1) | No |  |
| `is_excursion` | BOOLEAN | No |  |

Rules: Unique: `warehouse_id, reading_at`.

### batch_status_history

| Column | Type | Null | Notes |
|---|---|---|---|
| `status_history_id` | INT | No | Primary key |
| `batch_id` | INT | No | → `batches.batch_id` |
| `from_status` | STRING | Yes |  |
| `to_status` | STRING | No |  |
| `changed_at` | TIMESTAMP | No |  |

Rules: Unique: `batch_id, to_status`; `to_status IN ('Pending','Open','Closed')`; `from_status IS NULL OR from_status IN ('Pending','Open')`.

### CDC envelope (every table)

| Column | Meaning |
|---|---|
| `op` | `I` insert, `U` update, `D` delete. The initial load is all `I`. |
| `source_updated_at` | When the source system changed the row (UTC). Latest wins in Silver. |
| `source_system` | Name of the system that sent the row. |
| `source_batch_id` | Delivery the row arrived in. (Named source_batch_id so it never clashes with a business column such as pharma `batches.batch_id`.) |

## Files

```text
pharma/
├── README.md        this guide
├── PROJECT.md       the assignment
├── csv/<table>/<table>_batch_001.csv
├── json/<table>/<table>_batch_001.json      (one JSON object per line)
├── parquet/<table>/<table>_batch_001.parquet
└── sql/
    ├── 01_bronze_ddl.sql        catalog, landing volume and Bronze tables
    ├── 02_bronze_load.sql       COPY INTO from the landing volume
    ├── 03_silver_ddl.sql        typed Silver tables
    └── 04_silver_cdc_merge.sql  dedupe + MERGE with soft deletes
```

Format sizes: CSV 716.2 KB, JSON 1.8 MB, Parquet 216.8 KB.

## Run it on Databricks

1. Run `sql/01_bronze_ddl.sql`. It creates the `novacrest_pharma` catalog and the landing volume.
2. Upload the `csv`, `json` and `parquet` folders to `/Volumes/novacrest_pharma/landing/source_data/`.
3. Run `sql/02_bronze_load.sql` and check the row counts match the table above.
4. Run `sql/03_silver_ddl.sql`, then `sql/04_silver_cdc_merge.sql`.
5. Build Gold from [PROJECT.md](PROJECT.md).

Other engines: the CSV files load into PostgreSQL, SQL Server, Snowflake or DuckDB as-is. For SQL Server, the course `schema_solution.sql` creates matching tables with the course column names.
