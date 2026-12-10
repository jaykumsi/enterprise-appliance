# Maple & Main Distribution (Retail Logistics)

The delivery arm of Maple & Main. Shipments go to customers with a carrier; each shipment has packages and each package collects tracking scans.

**[Download the complete dataset (zip)](../lakehouse.zip)**: CSV, JSON, Parquet, SQL and this guide.

| | |
|---|---|
| Company | Maple & Main Distribution |
| Curriculum domain | `retail_logistics` (same tables and keys as the SQL course) |
| Tables | 16: 5 from the SQL course, 11 added for the project |
| Rows | 4,226 |
| Formats | CSV, newline-delimited JSON, Parquet (same rows in each) |
| Source system | `TRANSPORT_MGMT`, batch `BATCH_20260101_001` |
| Databricks catalog | `maple_main_distribution` |

## What to do with it

Start with [PROJECT.md](PROJECT.md). It lists the Gold tables and reports to build.

## Data model

```mermaid
erDiagram
    CUSTOMERS ||--o{ SHIPMENTS : "customer_id"
    CARRIERS ||--o{ SHIPMENTS : "carrier_id"
    SHIPMENTS ||--o{ SHIPMENT_PACKAGES : "shipment_id"
    SHIPMENT_PACKAGES ||--o{ TRACKING_EVENTS : "package_id"
    CUSTOMERS ||--o{ CUSTOMER_ADDRESSES : "customer_id"
    SHIPMENTS ||--|| SHIPMENT_DESTINATIONS : "shipment_id"
    HUBS ||--o{ SHIPMENT_DESTINATIONS : "origin_hub_id"
    CUSTOMER_ADDRESSES ||--o{ SHIPMENT_DESTINATIONS : "delivery_address_id"
    CARRIERS ||--o{ VEHICLES : "carrier_id"
    CARRIERS ||--o{ DRIVERS : "carrier_id"
    SHIPMENT_PACKAGES ||--o{ DELIVERY_ATTEMPTS : "package_id"
    DRIVERS ||--o{ DELIVERY_ATTEMPTS : "driver_id"
    CARRIERS ||--o{ CARRIER_RATES : "carrier_id"
    CARRIERS ||--o{ CARRIER_INVOICES : "carrier_id"
    SHIPMENT_PACKAGES ||--o{ PACKAGE_CLAIMS : "package_id"
    SHIPMENTS ||--o{ DELIVERY_RATINGS : "shipment_id"
    SHIPMENTS ||--o{ SHIPMENT_STATUS_HISTORY : "shipment_id"
    CUSTOMERS {
        int customer_id PK
    }
    CARRIERS {
        int carrier_id PK
    }
    SHIPMENTS {
        int shipment_id PK
        int customer_id FK
        int parent_shipment_id FK
        int carrier_id FK
    }
    SHIPMENT_PACKAGES {
        int package_id PK
        int shipment_id FK
    }
    TRACKING_EVENTS {
        int tracking_event_id PK
        int package_id FK
    }
    HUBS {
        int hub_id PK
    }
    CUSTOMER_ADDRESSES {
        int address_id PK
        int customer_id FK
    }
    SHIPMENT_DESTINATIONS {
        int shipment_id PK, FK
        int origin_hub_id FK
        int delivery_address_id FK
    }
    VEHICLES {
        int vehicle_id PK
        int carrier_id FK
    }
    DRIVERS {
        int driver_id PK
        int carrier_id FK
    }
    DELIVERY_ATTEMPTS {
        int attempt_id PK
        int package_id FK
        int driver_id FK
    }
    CARRIER_RATES {
        int rate_id PK
        int carrier_id FK
    }
    CARRIER_INVOICES {
        int carrier_invoice_id PK
        int carrier_id FK
    }
    PACKAGE_CLAIMS {
        int claim_id PK
        int package_id FK
    }
    DELIVERY_RATINGS {
        int rating_id PK
        int shipment_id FK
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
| [`customers`](#customers) | Course (Customers) | 100 | `customer_id` | Customers request retail deliveries; one customer may have many shipments. |
| [`carriers`](#carriers) | Course (Carriers) | 50 | `carrier_id` | Delivery partners; each shipment is assigned to one carrier. |
| [`shipments`](#shipments) | Course (Shipments) | 240 | `shipment_id` | The main business event. The optional parent ID links an event to a related earlier event. |
| [`shipment_packages`](#shipment-packages) | Course (ShipmentPackages) | 427 | `package_id` | Physical parcels with individual tracking numbers and promised delivery dates. |
| [`tracking_events`](#tracking-events) | Course (TrackingEvents) | 1,194 | `tracking_event_id` | Append-only package scan history; select the latest scan rather than counting it as another package. |
| [`hubs`](#hubs) | Added | 50 | `hub_id` | Pickup stations and sorting hubs. hub_name matches tracking_events.location_name (except "Recipient address"), so scans join to hubs by name. |
| [`customer_addresses`](#customer-addresses) | Added | 128 | `address_id` | Postal addresses. Each customer has exactly one primary address (Delivery); about 30% also have a Billing address. |
| [`shipment_destinations`](#shipment-destinations) | Added | 240 | `shipment_id` | Route of each shipment (1:1): origin = the pickup station of its first scan; destination = the customer's Delivery address. |
| [`vehicles`](#vehicles) | Added | 150 | `vehicle_id` | Carrier vehicles: a van, a box truck and a tractor-trailer per carrier. |
| [`drivers`](#drivers) | Added | 150 | `driver_id` | Carrier drivers. |
| [`delivery_attempts`](#delivery-attempts) | Added | 403 | `attempt_id` | Doorstep attempts for delivered packages, by a driver of the shipment's carrier. The Delivered attempt time equals the first Delivered scan; about 12% had a failed attempt the day before. |
| [`carrier_rates`](#carrier-rates) | Added | 150 | `rate_id` | Carrier rate card for 2024 by weight band (from inclusive, to exclusive). Rated cost of a package = base_charge + per_kg_charge × weight_kg. |
| [`carrier_invoices`](#carrier-invoices) | Added | 173 | `carrier_invoice_id` | Monthly carrier bills. shipment_count and invoice_amount = count and sum of freight_charge of the carrier's Closed shipments by ship_date month. |
| [`package_claims`](#package-claims) | Added | 30 | `claim_id` | Customer claims. Lost claims are only on packages with no Delivered scan; Late claims only on packages delivered after promised_date. |
| [`delivery_ratings`](#delivery-ratings) | Added | 69 | `rating_id` | Customer ratings left after delivery (about a third of delivered shipments). |
| [`shipment_status_history`](#shipment-status-history) | Added | 672 | `status_history_id` | Workflow history of shipments: Pending → Open → Closed. The latest row per shipment matches its current status. Open starts at the first InTransit scan; Closed at the last Delivered scan. |

## Business rules

Follow customer shipments through carriers, parcels and tracking events. Find missing scans and late deliveries without multiplying freight charges.

`shipment_category` A=standard, B=express, C=freight. Declared packages match package rows. Closed shipments are delivered, Open in transit, Pending picked up awaiting linehaul.

- Amounts on header rows are already totals. Do not multiply them by package, unit or item counts.
- Every foreign key matches a parent row. NULLs are real NULLs, not zero.
- All data is fictional. Emails use example.com. Amounts are illustrative training values.

## Column dictionary

### customers

| Column | Type | Null | Notes |
|---|---|---|---|
| `customer_id` | INT | No | Primary key |
| `customer_name` | STRING | No |  |
| `customer_code` | STRING | No |  |
| `region` | STRING | No |  |

Rules: Unique: `customer_code`; `customer_name` is not blank.

### carriers

| Column | Type | Null | Notes |
|---|---|---|---|
| `carrier_id` | INT | No | Primary key |
| `carrier_name` | STRING | No |  |
| `carrier_code` | STRING | No |  |
| `service_level` | STRING | No |  |

Rules: Unique: `carrier_code`; `carrier_name` is not blank.

### shipments

| Column | Type | Null | Notes |
|---|---|---|---|
| `shipment_id` | INT | No | Primary key |
| `customer_id` | INT | No | → `customers.customer_id` |
| `shipment_reference` | STRING | No |  |
| `shipment_category` | STRING | No |  |
| `status` | STRING | No |  |
| `freight_charge` | DECIMAL(12,2) | Yes |  |
| `declared_packages` | INT | No |  |
| `ship_date` | DATE | No |  |
| `dispatched_at` | TIMESTAMP | No |  |
| `recorded_at` | TIMESTAMP | No |  |
| `note` | STRING | Yes |  |
| `backup_note` | STRING | Yes |  |
| `parent_shipment_id` | INT | Yes | → `shipments.shipment_id` |
| `carrier_id` | INT | No | → `carriers.carrier_id` |

Rules: Unique: `shipment_reference`; `shipment_category IN ('A','B','C')`; `status IN ('Open','Closed','Pending')`; `freight_charge >= 0`; `declared_packages > 0`; `parent_shipment_id IS NULL OR parent_shipment_id <> shipment_id`; `shipment_reference` is not blank.

### shipment_packages

| Column | Type | Null | Notes |
|---|---|---|---|
| `package_id` | INT | No | Primary key |
| `shipment_id` | INT | No | → `shipments.shipment_id` |
| `tracking_number` | STRING | No |  |
| `weight_kg` | DECIMAL(12,2) | No |  |
| `promised_date` | DATE | No |  |

Rules: Unique: `tracking_number`; `weight_kg > 0`; `tracking_number` is not blank.

### tracking_events

| Column | Type | Null | Notes |
|---|---|---|---|
| `tracking_event_id` | INT | No | Primary key |
| `package_id` | INT | No | → `shipment_packages.package_id` |
| `scan_reference` | STRING | No |  |
| `event_status` | STRING | No |  |
| `scan_time` | TIMESTAMP | No |  |
| `location_name` | STRING | No |  |

Rules: Unique: `scan_reference`; `event_status IN ('PickedUp','InTransit','Delivered')`; `scan_reference` is not blank.

### hubs

| Column | Type | Null | Notes |
|---|---|---|---|
| `hub_id` | INT | No | Primary key |
| `hub_name` | STRING | No |  |
| `hub_code` | STRING | No |  |
| `city` | STRING | No |  |
| `state` | STRING | No |  |
| `region` | STRING | No |  |
| `hub_type` | STRING | No |  |

Rules: Unique: `hub_name`; Unique: `hub_code`; `hub_type IN ('Pickup','Sort')`.

### customer_addresses

| Column | Type | Null | Notes |
|---|---|---|---|
| `address_id` | INT | No | Primary key |
| `customer_id` | INT | No | → `customers.customer_id` |
| `address_type` | STRING | No |  |
| `line1` | STRING | No |  |
| `line2` | STRING | Yes |  |
| `city` | STRING | No |  |
| `state` | STRING | No |  |
| `postal_code` | STRING | No |  |
| `country_code` | STRING | No |  |
| `is_primary` | BOOLEAN | No |  |

Rules: Unique: `customer_id, address_type`.

### shipment_destinations

| Column | Type | Null | Notes |
|---|---|---|---|
| `shipment_id` | INT | No | Primary key; → `shipments.shipment_id` |
| `origin_hub_id` | INT | No | → `hubs.hub_id` |
| `delivery_address_id` | INT | No | → `customer_addresses.address_id` |

### vehicles

| Column | Type | Null | Notes |
|---|---|---|---|
| `vehicle_id` | INT | No | Primary key |
| `carrier_id` | INT | No | → `carriers.carrier_id` |
| `fleet_number` | STRING | No |  |
| `vehicle_type` | STRING | No |  |
| `capacity_kg` | DECIMAL(10,2) | No |  |

Rules: Unique: `fleet_number`; `capacity_kg > 0`.

### drivers

| Column | Type | Null | Notes |
|---|---|---|---|
| `driver_id` | INT | No | Primary key |
| `carrier_id` | INT | No | → `carriers.carrier_id` |
| `first_name` | STRING | No |  |
| `last_name` | STRING | No |  |
| `hire_date` | DATE | No |  |

### delivery_attempts

| Column | Type | Null | Notes |
|---|---|---|---|
| `attempt_id` | INT | No | Primary key |
| `package_id` | INT | No | → `shipment_packages.package_id` |
| `driver_id` | INT | No | → `drivers.driver_id` |
| `attempt_at` | TIMESTAMP | No |  |
| `attempt_outcome` | STRING | No |  |

Rules: Unique: `package_id, attempt_at`; `attempt_outcome IN ('Delivered','CustomerAbsent','NoAccess')`.

### carrier_rates

| Column | Type | Null | Notes |
|---|---|---|---|
| `rate_id` | INT | No | Primary key |
| `carrier_id` | INT | No | → `carriers.carrier_id` |
| `weight_from_kg` | DECIMAL(8,2) | No |  |
| `weight_to_kg` | DECIMAL(8,2) | No |  |
| `base_charge` | DECIMAL(10,2) | No |  |
| `per_kg_charge` | DECIMAL(10,2) | No |  |
| `effective_date` | DATE | No |  |

Rules: Unique: `carrier_id, weight_from_kg`; `weight_to_kg > weight_from_kg`; `base_charge >= 0`; `per_kg_charge >= 0`.

### carrier_invoices

| Column | Type | Null | Notes |
|---|---|---|---|
| `carrier_invoice_id` | INT | No | Primary key |
| `carrier_id` | INT | No | → `carriers.carrier_id` |
| `invoice_month` | DATE | No |  |
| `invoice_number` | STRING | No |  |
| `shipment_count` | INT | No |  |
| `invoice_amount` | DECIMAL(12,2) | No |  |

Rules: Unique: `carrier_id, invoice_month`; Unique: `invoice_number`; `shipment_count > 0`; `invoice_amount >= 0`.

### package_claims

| Column | Type | Null | Notes |
|---|---|---|---|
| `claim_id` | INT | No | Primary key |
| `package_id` | INT | No | → `shipment_packages.package_id` |
| `claim_date` | DATE | No |  |
| `claim_type` | STRING | No |  |
| `claim_amount` | DECIMAL(10,2) | No |  |
| `claim_status` | STRING | No |  |

Rules: Unique: `package_id`; `claim_type IN ('Late','Damaged','Lost')`; `claim_status IN ('Approved','Rejected','Open')`; `claim_amount > 0`.

### delivery_ratings

| Column | Type | Null | Notes |
|---|---|---|---|
| `rating_id` | INT | No | Primary key |
| `shipment_id` | INT | No | → `shipments.shipment_id` |
| `rating` | INT | No |  |
| `rating_comment` | STRING | No |  |
| `rated_at` | TIMESTAMP | No |  |

Rules: Unique: `shipment_id`; `rating BETWEEN 1 AND 5`.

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
retail_logistics/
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

Format sizes: CSV 494.9 KB, JSON 1.1 MB, Parquet 168.6 KB.

## Run it on Databricks

1. Run `sql/01_bronze_ddl.sql`. It creates the `maple_main_distribution` catalog and the landing volume.
2. Upload the `csv`, `json` and `parquet` folders to `/Volumes/maple_main_distribution/landing/source_data/`.
3. Run `sql/02_bronze_load.sql` and check the row counts match the table above.
4. Run `sql/03_silver_ddl.sql`, then `sql/04_silver_cdc_merge.sql`.
5. Build Gold from [PROJECT.md](PROJECT.md).

Other engines: the CSV files load into PostgreSQL, SQL Server, Snowflake or DuckDB as-is. For SQL Server, the course `schema_solution.sql` creates matching tables with the course column names.
