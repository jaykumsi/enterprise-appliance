# Maple & Main Distribution: lakehouse project

Dataset guide: [README.md](README.md). Catalog: `maple_main_distribution`.

## Goal

Build a Bronze → Silver → Gold pipeline for Maple & Main Distribution and answer the business questions below from Gold.

## Part 1: Bronze and Silver (scripts provided)

Run `sql/01` to `sql/04`. Then check:

- Row counts in Bronze and Silver match the table counts in the README.
- Running `02_bronze_load.sql` and `04_silver_cdc_merge.sql` a second time changes nothing.
- Every foreign key in Silver finds its parent row (write one anti-join per relationship).

## Part 2: Data quality checks

Write one query per rule that returns the rows breaking it. All should return zero rows on this data.

- `customers`: Unique: `customer_code`; `customer_name` is not blank
- `carriers`: Unique: `carrier_code`; `carrier_name` is not blank
- `shipments`: Unique: `shipment_reference`; `shipment_category IN ('A','B','C')`; `status IN ('Open','Closed','Pending')`; `freight_charge >= 0`; `declared_packages > 0`; `parent_shipment_id IS NULL OR parent_shipment_id <> shipment_id`; `shipment_reference` is not blank
- `shipment_packages`: Unique: `tracking_number`; `weight_kg > 0`; `tracking_number` is not blank
- `tracking_events`: Unique: `scan_reference`; `event_status IN ('PickedUp','InTransit','Delivered')`; `scan_reference` is not blank
- `hubs`: Unique: `hub_name`; Unique: `hub_code`; `hub_type IN ('Pickup','Sort')`
- `customer_addresses`: Unique: `customer_id, address_type`
- `vehicles`: Unique: `fleet_number`; `capacity_kg > 0`
- `delivery_attempts`: Unique: `package_id, attempt_at`; `attempt_outcome IN ('Delivered','CustomerAbsent','NoAccess')`
- `carrier_rates`: Unique: `carrier_id, weight_from_kg`; `weight_to_kg > weight_from_kg`; `base_charge >= 0`; `per_kg_charge >= 0`
- `carrier_invoices`: Unique: `carrier_id, invoice_month`; Unique: `invoice_number`; `shipment_count > 0`; `invoice_amount >= 0`
- `package_claims`: Unique: `package_id`; `claim_type IN ('Late','Damaged','Lost')`; `claim_status IN ('Approved','Rejected','Open')`; `claim_amount > 0`
- `delivery_ratings`: Unique: `shipment_id`; `rating BETWEEN 1 AND 5`
- `shipment_status_history`: Unique: `shipment_id, to_status`; `to_status IN ('Pending','Open','Closed')`; `from_status IS NULL OR from_status IN ('Pending','Open')`

## Part 3: Gold tables (`maple_main_distribution.gold`)

Create each table, then fill it from Silver with `INSERT OVERWRITE` or `MERGE`. Exclude soft-deleted rows.

| Table | Grain and contents |
|---|---|
| `fact_shipment` | One row per shipment: customer, carrier, category, status, freight charge, declared packages and actual package count. |
| `fact_package_status` | One row per package: latest scan status and time, first Delivered time, promised date and days late. |
| `fact_daily_freight` | One row per ship date and carrier: shipments, packages and freight charge. |
| `fact_delivery_attempt` | One row per attempt with carrier, driver, outcome and attempt number. |
| `fact_carrier_billing` | One row per carrier and month: billed amount vs rated cost from the rate card. |

## Part 4: Reports

Answer from Gold where you can. Save each query as `sql/report_NN.sql`.

1. On-time delivery rate by carrier, using the first Delivered scan against `promised_date`.
2. Current status of every package from its latest scan, with packages that have no scans shown separately.
3. Freight charge by month and shipment category (A = standard, B = express, C = freight).
4. Shipments where `declared_packages` differs from the number of package rows.
5. Carriers by average transit days (first PickedUp scan to first Delivered scan).
6. First-attempt delivery rate by carrier (packages delivered without a failed attempt).
7. Rated cost from `carrier_rates` vs `freight_charge` per shipment, summarised by carrier.
8. Claim value by claim type and carrier, and approval rate.
9. Average rating by carrier, and whether late packages rate lower.

## Part 5: Change data (stretch)

Create a `batch_002` file for one table with a few `U` rows (a later `source_updated_at`), one `D` row and one repeated row from batch 001. Load it, rerun the merge and show the Change Data Feed with `table_changes('maple_main_distribution.silver.<table>', 1)`.

## What to submit

- Your Gold DDL and transform SQL.
- The data-quality and report queries, with a screenshot or export of each result.
- A short note on one design decision (for example, how you avoided double-counting).
