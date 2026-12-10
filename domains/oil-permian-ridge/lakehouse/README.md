# Permian Ridge Energy (Oil)

A lubricants distributor. Shipments leave terminal sites with a carrier and carry packaged product lines.

**[Download the complete dataset (zip)](../lakehouse.zip)**: CSV, JSON, Parquet, SQL and this guide.

| | |
|---|---|
| Company | Permian Ridge Energy |
| Curriculum domain | `oil` (same tables and keys as the SQL course) |
| Tables | 18: 5 from the SQL course, 13 added for the project |
| Rows | 3,578 |
| Formats | CSV, newline-delimited JSON, Parquet (same rows in each) |
| Source system | `TERMINAL_MGMT`, batch `BATCH_20260101_001` |
| Databricks catalog | `permian_ridge_energy` |

## What to do with it

Start with [PROJECT.md](PROJECT.md). It lists the Gold tables and reports to build.

## Data model

```mermaid
erDiagram
    SITES ||--o{ SHIPMENTS : "site_id"
    CARRIERS ||--o{ SHIPMENTS : "carrier_id"
    SHIPMENTS ||--o{ SHIPMENT_ITEMS : "shipment_id"
    PRODUCTS ||--o{ SHIPMENT_ITEMS : "product_id"
    SITES ||--|| SITE_DETAILS : "site_id"
    SHIPMENTS ||--o{ SHIPMENT_DELIVERIES : "shipment_id"
    CUSTOMERS ||--o{ SHIPMENT_DELIVERIES : "customer_id"
    SITES ||--o{ SHIPMENT_DELIVERIES : "destination_site_id"
    CARRIERS ||--o{ VEHICLES : "carrier_id"
    CARRIERS ||--o{ DRIVERS : "carrier_id"
    SHIPMENTS ||--o{ SHIPMENT_ASSIGNMENTS : "shipment_id"
    VEHICLES ||--o{ SHIPMENT_ASSIGNMENTS : "vehicle_id"
    DRIVERS ||--o{ SHIPMENT_ASSIGNMENTS : "driver_id"
    PRODUCTS ||--|| PRODUCT_SPECS : "product_id"
    PRODUCTS ||--o{ PRODUCT_PRICE_HISTORY : "product_id"
    SITES ||--o{ SITE_INVENTORY : "site_id"
    PRODUCTS ||--o{ SITE_INVENTORY : "product_id"
    SHIPMENTS ||--o{ INVOICES : "shipment_id"
    CUSTOMERS ||--o{ INVOICES : "customer_id"
    INVOICES ||--o{ INVOICE_PAYMENTS : "invoice_id"
    SITES ||--o{ SAFETY_INCIDENTS : "site_id"
    SHIPMENTS ||--o{ SHIPMENT_STATUS_HISTORY : "shipment_id"
    SITES {
        int site_id PK
    }
    CARRIERS {
        int carrier_id PK
    }
    PRODUCTS {
        int product_id PK
    }
    SHIPMENTS {
        int shipment_id PK
        int site_id FK
        int parent_shipment_id FK
        int carrier_id FK
    }
    SHIPMENT_ITEMS {
        int shipment_item_id PK
        int shipment_id FK
        int product_id FK
    }
    SITE_DETAILS {
        int site_id PK, FK
    }
    CUSTOMERS {
        int customer_id PK
    }
    SHIPMENT_DELIVERIES {
        int delivery_id PK
        int shipment_id FK
        int customer_id FK
        int destination_site_id FK
    }
    VEHICLES {
        int vehicle_id PK
        int carrier_id FK
    }
    DRIVERS {
        int driver_id PK
        int carrier_id FK
    }
    SHIPMENT_ASSIGNMENTS {
        int assignment_id PK
        int shipment_id FK
        int vehicle_id FK
        int driver_id FK
    }
    PRODUCT_SPECS {
        int product_id PK, FK
    }
    PRODUCT_PRICE_HISTORY {
        int price_id PK
        int product_id FK
    }
    SITE_INVENTORY {
        int site_inventory_id PK
        int site_id FK
        int product_id FK
    }
    INVOICES {
        int invoice_id PK
        int shipment_id FK
        int customer_id FK
    }
    INVOICE_PAYMENTS {
        int payment_id PK
        int invoice_id FK
    }
    SAFETY_INCIDENTS {
        int incident_id PK
        int site_id FK
    }
    SHIPMENT_STATUS_HISTORY {
        int status_history_id PK
        int shipment_id FK
    }
```

## Tables

Tables marked **Course** are the ones used in the SQL course assignments, unchanged. The **Added** tables extend the same company and join to the course tables by key.

| Table | Source | Rows | Primary key | Description |
|---|---|---:|---|---|
| [`sites`](#sites) | Course (Sites) | 50 | `site_id` | Origin sites dispatch many shipments. |
| [`carriers`](#carriers) | Course (Carriers) | 50 | `carrier_id` | Each shipment is assigned to one carrier. |
| [`products`](#products) | Course (Products) | 50 | `product_id` | Product catalog; shipment lines retain historical unit prices. |
| [`shipments`](#shipments) | Course (Shipments) | 240 | `shipment_id` | The main business event. The optional parent ID links an event to a related earlier event. |
| [`shipment_items`](#shipment-items) | Course (ShipmentItems) | 492 | `shipment_item_id` | Bridge between shipments and oil products; one row per shipment/product combination. |
| [`site_details`](#site-details) | Added | 50 | `site_id` | Location and capacity of each site (1:1 with sites). |
| [`customers`](#customers) | Added | 80 | `customer_id` | Industrial buyers of packaged lubricants. |
| [`shipment_deliveries`](#shipment-deliveries) | Added | 240 | `delivery_id` | Where each shipment goes. Terminal transfers (type C) go to another site; contract (A) and spot (B) deliveries go to a customer. Only Closed shipments are delivered. |
| [`vehicles`](#vehicles) | Added | 150 | `vehicle_id` | Carrier fleet: each carrier runs a box truck, a flatbed and a tractor-trailer. |
| [`drivers`](#drivers) | Added | 150 | `driver_id` | Carrier drivers. |
| [`shipment_assignments`](#shipment-assignments) | Added | 240 | `assignment_id` | Vehicle and driver for each shipment, always from the shipment's carrier. The vehicle is the smallest one whose capacity covers the unit_count. |
| [`product_specs`](#product-specs) | Added | 50 | `product_id` | Product line, viscosity grade and pack size (1:1 with products). |
| [`product_price_history`](#product-price-history) | Added | 200 | `price_id` | Quarterly list prices for 2024. The 2024-10-01 price equals the current products.price_per_unit. Shipment lines keep the price actually charged, which can differ from list. |
| [`site_inventory`](#site-inventory) | Added | 500 | `site_inventory_id` | Containers on hand per site and product on 2025-01-01. |
| [`invoices`](#invoices) | Added | 154 | `invoice_id` | Customer invoices for delivered (Closed) customer shipments. invoice_amount = shipment_value; due_date = invoice_date + the customer payment terms. Status follows the payments received. |
| [`invoice_payments`](#invoice-payments) | Added | 170 | `payment_id` | Cash received. Paid invoices: payments sum to invoice_amount. PartiallyPaid: less. Unpaid: none. |
| [`safety_incidents`](#safety-incidents) | Added | 40 | `incident_id` | Health, safety and environment incidents at sites in 2024. |
| [`shipment_status_history`](#shipment-status-history) | Added | 672 | `status_history_id` | Workflow history of shipments: Pending → Open → Closed. The latest row per shipment matches its current status. Closed is the delivery time. |

## Business rules

Track origin sites, carriers, shipments and product lines; reconcile shipment values and identify missing detail.

`shipment_type` A=contract delivery, B=spot delivery, C=terminal transfer. Products are packaged lubricants; quantity is containers and value equals item extensions.

- Amounts on header rows are already totals. Do not multiply them by package, unit or item counts.
- Every foreign key matches a parent row. NULLs are real NULLs, not zero.
- All data is fictional. Emails use example.com. Amounts are illustrative training values.

## Column dictionary

### sites

| Column | Type | Null | Notes |
|---|---|---|---|
| `site_id` | INT | No | Primary key |
| `site_name` | STRING | No |  |
| `site_code` | STRING | No |  |
| `region` | STRING | No |  |

Rules: Unique: `site_code`; `site_name` is not blank.

### carriers

| Column | Type | Null | Notes |
|---|---|---|---|
| `carrier_id` | INT | No | Primary key |
| `carrier_name` | STRING | No |  |
| `carrier_code` | STRING | No |  |
| `active` | BOOLEAN | No |  |

Rules: Unique: `carrier_code`; `carrier_name` is not blank.

### products

| Column | Type | Null | Notes |
|---|---|---|---|
| `product_id` | INT | No | Primary key |
| `product_name` | STRING | No |  |
| `product_code` | STRING | No |  |
| `price_per_unit` | DECIMAL(12,2) | No |  |

Rules: Unique: `product_code`; `price_per_unit >= 0`; `product_name` is not blank.

### shipments

| Column | Type | Null | Notes |
|---|---|---|---|
| `shipment_id` | INT | No | Primary key |
| `site_id` | INT | No | → `sites.site_id` |
| `shipment_reference` | STRING | No |  |
| `shipment_type` | STRING | No |  |
| `status` | STRING | No |  |
| `shipment_value` | DECIMAL(12,2) | Yes |  |
| `unit_count` | INT | No |  |
| `ship_date` | DATE | No |  |
| `dispatched_at` | TIMESTAMP | No |  |
| `recorded_at` | TIMESTAMP | No |  |
| `note` | STRING | Yes |  |
| `backup_note` | STRING | Yes |  |
| `parent_shipment_id` | INT | Yes | → `shipments.shipment_id` |
| `carrier_id` | INT | No | → `carriers.carrier_id` |

Rules: Unique: `shipment_reference`; `shipment_type IN ('A','B','C')`; `status IN ('Open','Closed','Pending')`; `shipment_value >= 0`; `unit_count > 0`; `parent_shipment_id IS NULL OR parent_shipment_id <> shipment_id`; `shipment_reference` is not blank.

### shipment_items

| Column | Type | Null | Notes |
|---|---|---|---|
| `shipment_item_id` | INT | No | Primary key |
| `shipment_id` | INT | No | → `shipments.shipment_id` |
| `product_id` | INT | No | → `products.product_id` |
| `quantity` | INT | No |  |
| `price_per_unit` | DECIMAL(12,2) | No |  |

Rules: Unique: `shipment_id, product_id`; `quantity > 0`; `price_per_unit >= 0`.

### site_details

| Column | Type | Null | Notes |
|---|---|---|---|
| `site_id` | INT | No | Primary key; → `sites.site_id` |
| `city` | STRING | No |  |
| `state` | STRING | No |  |
| `site_type` | STRING | No |  |
| `storage_capacity_containers` | INT | No |  |
| `opened_date` | DATE | No |  |

Rules: `site_type IN ('Terminal','Depot')`; `storage_capacity_containers > 0`.

### customers

| Column | Type | Null | Notes |
|---|---|---|---|
| `customer_id` | INT | No | Primary key |
| `customer_name` | STRING | No |  |
| `industry` | STRING | No |  |
| `city` | STRING | No |  |
| `state` | STRING | No |  |
| `credit_limit` | DECIMAL(12,2) | No |  |
| `payment_terms_days` | INT | No |  |

Rules: Unique: `customer_name`; `credit_limit > 0`; `payment_terms_days IN (30, 45, 60)`.

### shipment_deliveries

| Column | Type | Null | Notes |
|---|---|---|---|
| `delivery_id` | INT | No | Primary key |
| `shipment_id` | INT | No | → `shipments.shipment_id` |
| `customer_id` | INT | Yes | → `customers.customer_id` |
| `destination_site_id` | INT | Yes | → `sites.site_id` |
| `delivered_at` | TIMESTAMP | Yes |  |
| `received_by` | STRING | Yes |  |
| `delivery_condition` | STRING | Yes |  |

Rules: Unique: `shipment_id`; `(customer_id IS NULL AND destination_site_id IS NOT NULL) OR (customer_id IS NOT NULL AND destination_site_id IS NULL)`.

### vehicles

| Column | Type | Null | Notes |
|---|---|---|---|
| `vehicle_id` | INT | No | Primary key |
| `carrier_id` | INT | No | → `carriers.carrier_id` |
| `plate_number` | STRING | No |  |
| `vehicle_type` | STRING | No |  |
| `capacity_containers` | INT | No |  |
| `model_year` | INT | No |  |

Rules: Unique: `plate_number`; `capacity_containers > 0`.

### drivers

| Column | Type | Null | Notes |
|---|---|---|---|
| `driver_id` | INT | No | Primary key |
| `carrier_id` | INT | No | → `carriers.carrier_id` |
| `first_name` | STRING | No |  |
| `last_name` | STRING | No |  |
| `license_class` | STRING | No |  |
| `hazmat_endorsed` | BOOLEAN | No |  |
| `hire_date` | DATE | No |  |

Rules: `license_class IN ('CDL-A','CDL-B')`.

### shipment_assignments

| Column | Type | Null | Notes |
|---|---|---|---|
| `assignment_id` | INT | No | Primary key |
| `shipment_id` | INT | No | → `shipments.shipment_id` |
| `vehicle_id` | INT | No | → `vehicles.vehicle_id` |
| `driver_id` | INT | No | → `drivers.driver_id` |

Rules: Unique: `shipment_id`.

### product_specs

| Column | Type | Null | Notes |
|---|---|---|---|
| `product_id` | INT | No | Primary key; → `products.product_id` |
| `product_line` | STRING | No |  |
| `grade` | STRING | No |  |
| `pack_size_litres` | DECIMAL(8,2) | No |  |
| `hazmat_class` | STRING | No |  |

Rules: `pack_size_litres > 0`.

### product_price_history

| Column | Type | Null | Notes |
|---|---|---|---|
| `price_id` | INT | No | Primary key |
| `product_id` | INT | No | → `products.product_id` |
| `effective_date` | DATE | No |  |
| `list_price_per_unit` | DECIMAL(12,2) | No |  |

Rules: Unique: `product_id, effective_date`; `list_price_per_unit > 0`.

### site_inventory

| Column | Type | Null | Notes |
|---|---|---|---|
| `site_inventory_id` | INT | No | Primary key |
| `site_id` | INT | No | → `sites.site_id` |
| `product_id` | INT | No | → `products.product_id` |
| `quantity_containers` | INT | No |  |
| `snapshot_date` | DATE | No |  |

Rules: Unique: `site_id, product_id`; `quantity_containers >= 0`.

### invoices

| Column | Type | Null | Notes |
|---|---|---|---|
| `invoice_id` | INT | No | Primary key |
| `shipment_id` | INT | No | → `shipments.shipment_id` |
| `customer_id` | INT | No | → `customers.customer_id` |
| `invoice_number` | STRING | No |  |
| `invoice_date` | DATE | No |  |
| `due_date` | DATE | No |  |
| `invoice_amount` | DECIMAL(12,2) | No |  |
| `invoice_status` | STRING | No |  |

Rules: Unique: `shipment_id`; Unique: `invoice_number`; `invoice_status IN ('Paid','PartiallyPaid','Unpaid')`; `due_date >= invoice_date`; `invoice_amount >= 0`.

### invoice_payments

| Column | Type | Null | Notes |
|---|---|---|---|
| `payment_id` | INT | No | Primary key |
| `invoice_id` | INT | No | → `invoices.invoice_id` |
| `payment_date` | DATE | No |  |
| `amount` | DECIMAL(12,2) | No |  |
| `payment_method` | STRING | No |  |

Rules: `amount > 0`; `payment_method IN ('ACH','Wire','Check')`.

### safety_incidents

| Column | Type | Null | Notes |
|---|---|---|---|
| `incident_id` | INT | No | Primary key |
| `site_id` | INT | No | → `sites.site_id` |
| `incident_date` | DATE | No |  |
| `category` | STRING | No |  |
| `severity` | STRING | No |  |
| `lost_work_days` | INT | No |  |
| `description` | STRING | No |  |

Rules: `severity IN ('Low','Medium','High')`; `lost_work_days >= 0`.

### shipment_status_history

| Column | Type | Null | Notes |
|---|---|---|---|
| `status_history_id` | INT | No | Primary key |
| `shipment_id` | INT | No | → `shipments.shipment_id` |
| `from_status` | STRING | Yes |  |
| `to_status` | STRING | No |  |
| `changed_at` | TIMESTAMP | No |  |

Rules: Unique: `shipment_id, to_status`; `to_status IN ('Pending','Open','Closed')`; `from_status IS NULL OR from_status IN ('Pending','Open')`.

### CDC envelope (every table)

| Column | Meaning |
|---|---|
| `op` | `I` insert, `U` update, `D` delete. The initial load is all `I`. |
| `source_updated_at` | When the source system changed the row (UTC). Latest wins in Silver. |
| `source_system` | Name of the system that sent the row. |
| `source_batch_id` | Delivery the row arrived in. (Named source_batch_id so it never clashes with a business column such as pharma `batches.batch_id`.) |

## Files

```text
oil/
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

Format sizes: CSV 371.2 KB, JSON 928.7 KB, Parquet 154.7 KB.

## Run it on Databricks

1. Run `sql/01_bronze_ddl.sql`. It creates the `permian_ridge_energy` catalog and the landing volume.
2. Upload the `csv`, `json` and `parquet` folders to `/Volumes/permian_ridge_energy/landing/source_data/`.
3. Run `sql/02_bronze_load.sql` and check the row counts match the table above.
4. Run `sql/03_silver_ddl.sql`, then `sql/04_silver_cdc_merge.sql`.
5. Build Gold from [PROJECT.md](PROJECT.md).

Other engines: the CSV files load into PostgreSQL, SQL Server, Snowflake or DuckDB as-is. For SQL Server, the course `schema_solution.sql` creates matching tables with the course column names.
