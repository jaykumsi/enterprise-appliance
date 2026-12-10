# Maple & Main Supply Chain (Retail Supply Chain)

The supply-chain arm of Maple & Main. Products are either bought from suppliers or made in the company plant from a bill of materials; warehouses record every stock movement and hold a balance per product.

**[Download the complete dataset (zip)](../lakehouse.zip)**: CSV, JSON, Parquet, SQL and this guide.

| | |
|---|---|
| Company | Maple & Main Supply Chain |
| Curriculum domain | `retail_supply_chain` (same tables and keys as the SQL course) |
| Tables | 18: 9 from the SQL course, 9 added for the project |
| Rows | 2,775 |
| Formats | CSV, newline-delimited JSON, Parquet (same rows in each) |
| Source system | `ERP`, batch `BATCH_20260101_001` |
| Databricks catalog | `maple_main_supply_chain` |

## What to do with it

Start with [PROJECT.md](PROJECT.md). It lists the Gold tables and reports to build.

## Data model

```mermaid
erDiagram
    PRODUCTS ||--o{ BILL_OF_MATERIALS : "product_id"
    MATERIALS ||--o{ BILL_OF_MATERIALS : "material_id"
    PRODUCTS ||--o{ PRODUCTION_ORDERS : "product_id"
    WAREHOUSES ||--o{ PRODUCTION_ORDERS : "warehouse_id"
    PRODUCTION_ORDERS ||--o{ MATERIAL_USAGE : "production_order_id"
    MATERIALS ||--o{ MATERIAL_USAGE : "material_id"
    WAREHOUSES ||--o{ STOCK_MOVEMENTS : "warehouse_id"
    PRODUCTS ||--o{ STOCK_MOVEMENTS : "product_id"
    SUPPLIERS ||--o{ STOCK_MOVEMENTS : "supplier_id"
    PRODUCTION_ORDERS ||--o{ STOCK_MOVEMENTS : "production_order_id"
    WAREHOUSES ||--o{ STOCK_BALANCES : "warehouse_id"
    PRODUCTS ||--o{ STOCK_BALANCES : "product_id"
    WAREHOUSES ||--o{ EMPLOYEES : "warehouse_id"
    SUPPLIERS ||--o{ PURCHASE_ORDERS : "supplier_id"
    WAREHOUSES ||--o{ PURCHASE_ORDERS : "warehouse_id"
    PURCHASE_ORDERS ||--o{ PURCHASE_ORDER_LINES : "purchase_order_id"
    PRODUCTS ||--o{ PURCHASE_ORDER_LINES : "product_id"
    STOCK_MOVEMENTS ||--o{ PURCHASE_ORDER_LINES : "receipt_movement_id"
    PURCHASE_ORDERS ||--o{ QUALITY_INSPECTIONS : "purchase_order_id"
    EMPLOYEES ||--o{ QUALITY_INSPECTIONS : "inspector_employee_id"
    SUPPLIERS ||--o{ SUPPLIER_PRODUCTS : "supplier_id"
    PRODUCTS ||--o{ SUPPLIER_PRODUCTS : "product_id"
    STOCK_MOVEMENTS ||--|| DISPATCH_DESTINATIONS : "movement_id"
    STORES ||--o{ DISPATCH_DESTINATIONS : "store_id"
    WAREHOUSES ||--o{ CYCLE_COUNTS : "warehouse_id"
    PRODUCTS ||--o{ CYCLE_COUNTS : "product_id"
    EMPLOYEES ||--o{ CYCLE_COUNTS : "counted_by_employee_id"
    STOCK_MOVEMENTS ||--o{ STOCK_MOVEMENT_STATUS_HISTORY : "movement_id"
    WAREHOUSES {
        int warehouse_id PK
    }
    SUPPLIERS {
        int supplier_id PK
    }
    PRODUCTS {
        int product_id PK
    }
    MATERIALS {
        int material_id PK
    }
    BILL_OF_MATERIALS {
        int bom_id PK
        int product_id FK
        int material_id FK
    }
    PRODUCTION_ORDERS {
        int production_order_id PK
        int product_id FK
        int warehouse_id FK
    }
    MATERIAL_USAGE {
        int usage_id PK
        int production_order_id FK
        int material_id FK
    }
    STOCK_MOVEMENTS {
        int movement_id PK
        int warehouse_id FK
        int parent_movement_id FK
        int product_id FK
        int supplier_id FK
        int production_order_id FK
    }
    STOCK_BALANCES {
        int balance_id PK
        int warehouse_id FK
        int product_id FK
    }
    EMPLOYEES {
        int employee_id PK
        int warehouse_id FK
        int manager_employee_id FK
    }
    PURCHASE_ORDERS {
        int purchase_order_id PK
        int supplier_id FK
        int warehouse_id FK
    }
    PURCHASE_ORDER_LINES {
        int po_line_id PK
        int purchase_order_id FK
        int product_id FK
        int receipt_movement_id FK
    }
    QUALITY_INSPECTIONS {
        int inspection_id PK
        int purchase_order_id FK
        int inspector_employee_id FK
    }
    SUPPLIER_PRODUCTS {
        int supplier_product_id PK
        int supplier_id FK
        int product_id FK
    }
    STORES {
        int store_id PK
    }
    DISPATCH_DESTINATIONS {
        int movement_id PK, FK
        int store_id FK
    }
    CYCLE_COUNTS {
        int cycle_count_id PK
        int warehouse_id FK
        int product_id FK
        int counted_by_employee_id FK
    }
    STOCK_MOVEMENT_STATUS_HISTORY {
        int status_history_id PK
        int movement_id FK
    }
```

## Tables

Tables marked **Course** are the ones used in the SQL course assignments, unchanged. The **Added** tables extend the same company and join to the course tables by key.

| Table | Source | Rows | Primary key | Description |
|---|---|---:|---|---|
| [`warehouses`](#warehouses) | Course (Warehouses) | 50 | `warehouse_id` | Fulfillment centers and store depots; each warehouse has stock movements and balances and receives finished goods from the company plant. |
| [`suppliers`](#suppliers) | Course (Suppliers) | 50 | `supplier_id` | Where stock comes from. Supplier 50 is the in-house Maple & Main Supply Chain Plant, the source of every Made product. |
| [`products`](#products) | Course (Products) | 100 | `product_id` | One catalog: Bought products come from outside suppliers; Made products are produced in the company plant from a recipe. |
| [`materials`](#materials) | Course (Materials) | 60 | `material_id` | Raw materials for Made products. Quantities are in the material-specific unit. |
| [`bill_of_materials`](#bill-of-materials) | Course (BillOfMaterials) | 200 | `bom_id` | Recipe bridge: one row per Made product and required material, per unit produced. |
| [`production_orders`](#production-orders) | Course (ProductionOrders) | 120 | `production_order_id` | Factory runs for Made products. `planned_cost` is the recipe material cost; finished units are received into `warehouse_id`. |
| [`material_usage`](#material-usage) | Course (MaterialUsage) | 440 | `usage_id` | Actual material consumed per production order and material; compare it with the recipe. |
| [`stock_movements`](#stock-movements) | Course (StockMovements) | 240 | `movement_id` | The main business event. The optional parent ID links an event to a related earlier event. |
| [`stock_balances`](#stock-balances) | Course (StockBalances) | 100 | `balance_id` | One snapshot per warehouse and product: opening stock plus the signed Closed movements equals `quantity_on_hand`. No trigger updates it automatically. |
| [`employees`](#employees) | Added | 199 | `employee_id` | Staff. Each warehouse has one Warehouse Manager (manager_employee_id NULL) and the rest report to them. |
| [`purchase_orders`](#purchase-orders) | Added | 75 | `purchase_order_id` | Purchase orders to outside suppliers (never the company plant, supplier 50). expected_date = order_date + supplier lead_time_days. Received POs match a Closed supplier receipt. |
| [`purchase_order_lines`](#purchase-order-lines) | Added | 106 | `po_line_id` | PO lines. receipt_movement_id links a line to the stock movement that received it; December 2024 POs are still open and have no receipt. |
| [`quality_inspections`](#quality-inspections) | Added | 50 | `inspection_id` | Goods-in inspection of each received PO by staff at the receiving warehouse. |
| [`supplier_products`](#supplier-products) | Added | 103 | `supplier_product_id` | Approved supplier catalogue: which outside supplier sells which Bought product, and at what contract cost. |
| [`stores`](#stores) | Added | 50 | `store_id` | Maple & Main stores supplied by the warehouses. |
| [`dispatch_destinations`](#dispatch-destinations) | Added | 100 | `movement_id` | Destination store of every dispatch movement (category B), always in the warehouse region. |
| [`cycle_counts`](#cycle-counts) | Added | 60 | `cycle_count_id` | January 2025 physical counts. system_quantity = stock_balances.quantity_on_hand; variance = counted_quantity − system_quantity. |
| [`stock_movement_status_history`](#stock-movement-status-history) | Added | 672 | `status_history_id` | Workflow history of stock movements: Pending → Open → Closed. The latest row per stock movement matches its current status. Only Closed movements affect balances. |

## Business rules

Buy or make products, move stock through warehouses, and reconcile production, receipts, dispatches and balances.

`movement_category` A=receipt, B=dispatch, C=return. Only Closed movements affect balances. Products 1-50 are Bought; 51-100 are Made in the Supply Chain plant (`supplier_id` 50) from `bill_of_materials` recipes, and their receipts link to the production order. `planned_cost` is recipe material cost; actual usage includes small waste variances.

- Amounts on header rows are already totals. Do not multiply them by package, unit or item counts.
- Every foreign key matches a parent row. NULLs are real NULLs, not zero.
- All data is fictional. Emails use example.com. Amounts are illustrative training values.

## Column dictionary

### warehouses

| Column | Type | Null | Notes |
|---|---|---|---|
| `warehouse_id` | INT | No | Primary key |
| `warehouse_name` | STRING | No |  |
| `warehouse_code` | STRING | No |  |
| `region` | STRING | No |  |

Rules: Unique: `warehouse_code`; `warehouse_name` is not blank.

### suppliers

| Column | Type | Null | Notes |
|---|---|---|---|
| `supplier_id` | INT | No | Primary key |
| `supplier_name` | STRING | No |  |
| `supplier_code` | STRING | No |  |
| `lead_time_days` | INT | No |  |

Rules: Unique: `supplier_code`; `lead_time_days >= 0`; `supplier_name` is not blank.

### products

| Column | Type | Null | Notes |
|---|---|---|---|
| `product_id` | INT | No | Primary key |
| `product_name` | STRING | No |  |
| `sku` | STRING | No |  |
| `unit_cost` | DECIMAL(12,2) | No |  |
| `sourcing` | STRING | No |  |

Rules: Unique: `sku`; `unit_cost > 0`; `sourcing IN ('Bought','Made')`; `product_name` is not blank.

### materials

| Column | Type | Null | Notes |
|---|---|---|---|
| `material_id` | INT | No | Primary key |
| `material_name` | STRING | No |  |
| `material_code` | STRING | No |  |
| `unit_cost` | DECIMAL(12,2) | No |  |

Rules: Unique: `material_code`; `unit_cost > 0`; `material_name` is not blank.

### bill_of_materials

| Column | Type | Null | Notes |
|---|---|---|---|
| `bom_id` | INT | No | Primary key |
| `product_id` | INT | No | → `products.product_id` |
| `material_id` | INT | No | → `materials.material_id` |
| `quantity_per_unit` | DECIMAL(12,2) | No |  |

Rules: Unique: `product_id, material_id`; `quantity_per_unit > 0`.

### production_orders

| Column | Type | Null | Notes |
|---|---|---|---|
| `production_order_id` | INT | No | Primary key |
| `product_id` | INT | No | → `products.product_id` |
| `warehouse_id` | INT | No | → `warehouses.warehouse_id` |
| `production_reference` | STRING | No |  |
| `production_status` | STRING | No |  |
| `planned_units` | INT | No |  |
| `planned_cost` | DECIMAL(12,2) | No |  |
| `start_date` | DATE | No |  |
| `completed_date` | DATE | Yes |  |

Rules: Unique: `production_reference`; `production_status IN ('Planned','InProgress','Completed')`; `planned_units > 0`; `planned_cost >= 0`; `completed_date IS NULL OR completed_date >= start_date`; `production_reference` is not blank.

### material_usage

| Column | Type | Null | Notes |
|---|---|---|---|
| `usage_id` | INT | No | Primary key |
| `production_order_id` | INT | No | → `production_orders.production_order_id` |
| `material_id` | INT | No | → `materials.material_id` |
| `quantity_used` | DECIMAL(12,2) | No |  |
| `usage_date` | DATE | No |  |

Rules: Unique: `production_order_id, material_id`; `quantity_used > 0`.

### stock_movements

| Column | Type | Null | Notes |
|---|---|---|---|
| `movement_id` | INT | No | Primary key |
| `warehouse_id` | INT | No | → `warehouses.warehouse_id` |
| `movement_reference` | STRING | No |  |
| `movement_category` | STRING | No |  |
| `status` | STRING | No |  |
| `movement_value` | DECIMAL(12,2) | Yes |  |
| `moved_units` | INT | No |  |
| `movement_date` | DATE | No |  |
| `moved_at` | TIMESTAMP | No |  |
| `recorded_at` | TIMESTAMP | No |  |
| `note` | STRING | Yes |  |
| `backup_note` | STRING | Yes |  |
| `parent_movement_id` | INT | Yes | → `stock_movements.movement_id` |
| `product_id` | INT | No | → `products.product_id` |
| `supplier_id` | INT | No | → `suppliers.supplier_id` |
| `direction` | STRING | No |  |
| `production_order_id` | INT | Yes | → `production_orders.production_order_id` |

Rules: Unique: `movement_reference`; `movement_category IN ('A','B','C')`; `status IN ('Open','Closed','Pending')`; `movement_value >= 0`; `moved_units > 0`; `parent_movement_id IS NULL OR parent_movement_id <> movement_id`; `direction IN ('IN','OUT')`; `movement_reference` is not blank.

### stock_balances

| Column | Type | Null | Notes |
|---|---|---|---|
| `balance_id` | INT | No | Primary key |
| `warehouse_id` | INT | No | → `warehouses.warehouse_id` |
| `product_id` | INT | No | → `products.product_id` |
| `opening_quantity` | INT | No |  |
| `quantity_on_hand` | INT | No |  |
| `reorder_level` | INT | No |  |

Rules: Unique: `warehouse_id, product_id`; `opening_quantity >= 0`; `quantity_on_hand >= 0`; `reorder_level >= 0`.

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

### purchase_orders

| Column | Type | Null | Notes |
|---|---|---|---|
| `purchase_order_id` | INT | No | Primary key |
| `supplier_id` | INT | No | → `suppliers.supplier_id` |
| `warehouse_id` | INT | No | → `warehouses.warehouse_id` |
| `po_number` | STRING | No |  |
| `order_date` | DATE | No |  |
| `expected_date` | DATE | No |  |
| `po_status` | STRING | No |  |

Rules: Unique: `po_number`; `po_status IN ('Confirmed','Shipped','Received')`; `expected_date >= order_date`.

### purchase_order_lines

| Column | Type | Null | Notes |
|---|---|---|---|
| `po_line_id` | INT | No | Primary key |
| `purchase_order_id` | INT | No | → `purchase_orders.purchase_order_id` |
| `product_id` | INT | No | → `products.product_id` |
| `ordered_units` | INT | No |  |
| `unit_cost` | DECIMAL(12,2) | No |  |
| `received_units` | INT | No |  |
| `receipt_movement_id` | INT | Yes | → `stock_movements.movement_id` |

Rules: Unique: `purchase_order_id, product_id`; `ordered_units > 0`; `received_units >= 0`; `received_units <= ordered_units`; `unit_cost > 0`.

### quality_inspections

| Column | Type | Null | Notes |
|---|---|---|---|
| `inspection_id` | INT | No | Primary key |
| `purchase_order_id` | INT | No | → `purchase_orders.purchase_order_id` |
| `inspection_date` | DATE | No |  |
| `sample_size` | INT | No |  |
| `defects_found` | INT | No |  |
| `inspection_result` | STRING | No |  |
| `inspector_employee_id` | INT | No | → `employees.employee_id` |

Rules: Unique: `purchase_order_id`; `sample_size > 0`; `defects_found >= 0`; `defects_found <= sample_size`; `inspection_result IN ('Accepted','AcceptedWithDefects')`.

### supplier_products

| Column | Type | Null | Notes |
|---|---|---|---|
| `supplier_product_id` | INT | No | Primary key |
| `supplier_id` | INT | No | → `suppliers.supplier_id` |
| `product_id` | INT | No | → `products.product_id` |
| `supplier_sku` | STRING | No |  |
| `contract_unit_cost` | DECIMAL(12,2) | No |  |
| `min_order_units` | INT | No |  |

Rules: Unique: `supplier_id, product_id`; Unique: `supplier_sku`; `contract_unit_cost > 0`; `min_order_units > 0`.

### stores

| Column | Type | Null | Notes |
|---|---|---|---|
| `store_id` | INT | No | Primary key |
| `store_name` | STRING | No |  |
| `store_code` | STRING | No |  |
| `city` | STRING | No |  |
| `region` | STRING | No |  |

Rules: Unique: `store_code`.

### dispatch_destinations

| Column | Type | Null | Notes |
|---|---|---|---|
| `movement_id` | INT | No | Primary key; → `stock_movements.movement_id` |
| `store_id` | INT | No | → `stores.store_id` |

### cycle_counts

| Column | Type | Null | Notes |
|---|---|---|---|
| `cycle_count_id` | INT | No | Primary key |
| `warehouse_id` | INT | No | → `warehouses.warehouse_id` |
| `product_id` | INT | No | → `products.product_id` |
| `count_date` | DATE | No |  |
| `system_quantity` | INT | No |  |
| `counted_quantity` | INT | No |  |
| `counted_by_employee_id` | INT | No | → `employees.employee_id` |

Rules: Unique: `warehouse_id, product_id`; `system_quantity >= 0`; `counted_quantity >= 0`.

### stock_movement_status_history

| Column | Type | Null | Notes |
|---|---|---|---|
| `status_history_id` | INT | No | Primary key |
| `movement_id` | INT | No | → `stock_movements.movement_id` |
| `from_status` | STRING | Yes |  |
| `to_status` | STRING | No |  |
| `changed_at` | TIMESTAMP | No |  |

Rules: Unique: `movement_id, to_status`; `to_status IN ('Pending','Open','Closed')`; `from_status IS NULL OR from_status IN ('Pending','Open')`.

### CDC envelope (every table)

| Column | Meaning |
|---|---|
| `op` | `I` insert, `U` update, `D` delete. The initial load is all `I`. |
| `source_updated_at` | When the source system changed the row (UTC). Latest wins in Silver. |
| `source_system` | Name of the system that sent the row. |
| `source_batch_id` | Delivery the row arrived in. (Named source_batch_id so it never clashes with a business column such as pharma `batches.batch_id`.) |

## Files

```text
retail_supply_chain/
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

Format sizes: CSV 277.2 KB, JSON 747.4 KB, Parquet 139.0 KB.

## Run it on Databricks

1. Run `sql/01_bronze_ddl.sql`. It creates the `maple_main_supply_chain` catalog and the landing volume.
2. Upload the `csv`, `json` and `parquet` folders to `/Volumes/maple_main_supply_chain/landing/source_data/`.
3. Run `sql/02_bronze_load.sql` and check the row counts match the table above.
4. Run `sql/03_silver_ddl.sql`, then `sql/04_silver_cdc_merge.sql`.
5. Build Gold from [PROJECT.md](PROJECT.md).

Other engines: the CSV files load into PostgreSQL, SQL Server, Snowflake or DuckDB as-is. For SQL Server, the course `schema_solution.sql` creates matching tables with the course column names.
