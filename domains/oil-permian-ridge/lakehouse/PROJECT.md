# Permian Ridge Energy: lakehouse project

Dataset guide: [README.md](README.md). Catalog: `permian_ridge_energy`.

## Goal

Build a Bronze → Silver → Gold pipeline for Permian Ridge Energy and answer the business questions below from Gold.

## Part 1: Bronze and Silver (scripts provided)

Run `sql/01` to `sql/04`. Then check:

- Row counts in Bronze and Silver match the table counts in the README.
- Running `02_bronze_load.sql` and `04_silver_cdc_merge.sql` a second time changes nothing.
- Every foreign key in Silver finds its parent row (write one anti-join per relationship).

## Part 2: Data quality checks

Write one query per rule that returns the rows breaking it. All should return zero rows on this data.

- `sites`: Unique: `site_code`; `site_name` is not blank
- `carriers`: Unique: `carrier_code`; `carrier_name` is not blank
- `products`: Unique: `product_code`; `price_per_unit >= 0`; `product_name` is not blank
- `shipments`: Unique: `shipment_reference`; `shipment_type IN ('A','B','C')`; `status IN ('Open','Closed','Pending')`; `shipment_value >= 0`; `unit_count > 0`; `parent_shipment_id IS NULL OR parent_shipment_id <> shipment_id`; `shipment_reference` is not blank
- `shipment_items`: Unique: `shipment_id, product_id`; `quantity > 0`; `price_per_unit >= 0`
- `site_details`: `site_type IN ('Terminal','Depot')`; `storage_capacity_containers > 0`
- `customers`: Unique: `customer_name`; `credit_limit > 0`; `payment_terms_days IN (30, 45, 60)`
- `shipment_deliveries`: Unique: `shipment_id`; `(customer_id IS NULL AND destination_site_id IS NOT NULL) OR (customer_id IS NOT NULL AND destination_site_id IS NULL)`
- `vehicles`: Unique: `plate_number`; `capacity_containers > 0`
- `drivers`: `license_class IN ('CDL-A','CDL-B')`
- `shipment_assignments`: Unique: `shipment_id`
- `product_specs`: `pack_size_litres > 0`
- `product_price_history`: Unique: `product_id, effective_date`; `list_price_per_unit > 0`
- `site_inventory`: Unique: `site_id, product_id`; `quantity_containers >= 0`
- `invoices`: Unique: `shipment_id`; Unique: `invoice_number`; `invoice_status IN ('Paid','PartiallyPaid','Unpaid')`; `due_date >= invoice_date`; `invoice_amount >= 0`
- `invoice_payments`: `amount > 0`; `payment_method IN ('ACH','Wire','Check')`
- `safety_incidents`: `severity IN ('Low','Medium','High')`; `lost_work_days >= 0`
- `shipment_status_history`: Unique: `shipment_id, to_status`; `to_status IN ('Pending','Open','Closed')`; `from_status IS NULL OR from_status IN ('Pending','Open')`

## Part 3: Gold tables (`permian_ridge_energy.gold`)

Create each table, then fill it from Silver with `INSERT OVERWRITE` or `MERGE`. Exclude soft-deleted rows.

| Table | Grain and contents |
|---|---|
| `dim_site` | One row per site with region and shipment count. |
| `dim_carrier` | One row per carrier with active flag and shipment count. |
| `fact_shipment` | One row per shipment: site, carrier, type, status, header value, sum of item values and item count. |
| `fact_daily_product_volume` | One row per ship date and product: containers shipped and value. |
| `fact_invoice` | One row per invoice: customer, amount, paid to date, balance and days past due on 2025-01-31. |
| `fact_shipment_assignment` | One row per shipment with carrier, vehicle type, capacity used % and driver. |

## Part 4: Reports

Answer from Gold where you can. Save each query as `sql/report_NN.sql`.

1. Shipment value by site and month (`shipment_type` A = contract, B = spot, C = terminal transfer).
2. Carrier ranking by shipment count and value, active carriers only.
3. Shipments whose header value does not equal the sum of their item extensions (Quantity × `price_per_unit`), and shipments with no items.
4. Top 10 products by containers shipped.
5. Sites with no shipments.
6. Accounts receivable aging on 2025-01-31: current, 1-30, 31-60, 60+ days past due, by customer.
7. Days sales outstanding (DSO) by customer industry.
8. Average vehicle capacity utilisation (`unit_count` / `capacity_containers`) by carrier and vehicle type.
9. Safety incidents and lost work days per site; incident rate per 100 shipments.

## Part 5: Change data (stretch)

Create a `batch_002` file for one table with a few `U` rows (a later `source_updated_at`), one `D` row and one repeated row from batch 001. Load it, rerun the merge and show the Change Data Feed with `table_changes('permian_ridge_energy.silver.<table>', 1)`.

## What to submit

- Your Gold DDL and transform SQL.
- The data-quality and report queries, with a screenshot or export of each result.
- A short note on one design decision (for example, how you avoided double-counting).
