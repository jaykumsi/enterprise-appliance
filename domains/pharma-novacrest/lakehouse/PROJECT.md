# Novacrest Pharmaceuticals: lakehouse project

Dataset guide: [README.md](README.md). Catalog: `novacrest_pharma`.

## Goal

Build a Bronze → Silver → Gold pipeline for Novacrest Pharmaceuticals and answer the business questions below from Gold.

## Part 1: Bronze and Silver (scripts provided)

Run `sql/01` to `sql/04`. Then check:

- Row counts in Bronze and Silver match the table counts in the README.
- Running `02_bronze_load.sql` and `04_silver_cdc_merge.sql` a second time changes nothing.
- Every foreign key in Silver finds its parent row (write one anti-join per relationship).

## Part 2: Data quality checks

Write one query per rule that returns the rows breaking it. All should return zero rows on this data.

- `suppliers`: Unique: `supplier_code`; `supplier_name` is not blank
- `products`: Unique: `product_code`; `standard_cost >= 0`; `product_name` is not blank
- `warehouses`: Unique: `warehouse_code`; `capacity > 0`; `warehouse_name` is not blank
- `batches`: Unique: `batch_code`; `batch_type IN ('A','B','C')`; `status IN ('Open','Closed','Pending')`; `batch_cost >= 0`; `pack_count > 0`; `parent_batch_id IS NULL OR parent_batch_id <> batch_id`; `batch_code` is not blank
- `inventory`: Unique: `batch_id, warehouse_id`; `quantity_on_hand >= 0`
- `active_ingredients`: Unique: `ingredient_name`
- `product_formulations`: Unique: `product_id, ingredient_id`; `strength_value > 0`
- `product_details`: `tablets_per_pack > 0`; `shelf_life_months > 0`
- `employees`: Unique: `email`; `employment_status IN ('Active','OnLeave','Terminated')`; `termination_date IS NULL OR termination_date >= hire_date`; `manager_employee_id IS NULL OR manager_employee_id <> employee_id`
- `quality_tests`: Unique: `batch_id, test_type`; `test_result IN ('Pass','Fail')`; `upper_limit >= lower_limit`; `(test_result = 'Pass' AND result_value BETWEEN lower_limit AND upper_limit) OR (test_result = 'Fail' AND (result_value < lower_limit OR result_value > upper_limit))`
- `batch_releases`: Unique: `batch_id`; `expiry_date > release_date`
- `recalls`: Unique: `batch_id`; `recall_class IN ('I','II','III')`; `recall_status IN ('Ongoing','Completed')`
- `customers`: Unique: `customer_name`; Unique: `license_number`; `customer_type IN ('Pharmacy','Hospital','Wholesaler','Clinic')`
- `sales_orders`: Unique: `order_reference`; `order_status IN ('Shipped','Open','Cancelled')`
- `sales_order_lines`: Unique: `sales_order_id, batch_id`; `quantity_packs > 0`; `unit_price > 0`
- `temperature_logs`: Unique: `warehouse_id, reading_at`
- `batch_status_history`: Unique: `batch_id, to_status`; `to_status IN ('Pending','Open','Closed')`; `from_status IS NULL OR from_status IN ('Pending','Open')`

## Part 3: Gold tables (`novacrest_pharma.gold`)

Create each table, then fill it from Silver with `INSERT OVERWRITE` or `MERGE`. Exclude soft-deleted rows.

| Table | Grain and contents |
|---|---|
| `dim_product` | One row per product with standard cost. |
| `fact_batch` | One row per batch: supplier, product, type, status, cost, pack count and manufacture date. |
| `fact_inventory_snapshot` | One row per batch and warehouse from the 2025-01-10 count, with product and supplier attached. |
| `fact_quality_test` | One row per test with batch, product, ingredient class and pass/fail. |
| `fact_sales_line` | One row per sales line with customer type, warehouse, product, packs and revenue. |

## Part 4: Reports

Answer from Gold where you can. Save each query as `sql/report_NN.sql`.

1. Batch cost and pack count by supplier and month (`batch_type` A = scheduled run, B = contract run, C = small run).
2. Stock on hand by warehouse compared with warehouse capacity, as a utilisation percentage.
3. Batches with no inventory rows. Check their status: held batches have no released stock.
4. Products with zero stock across all warehouses.
5. Average cost per pack by product, compared with the product standard cost.
6. First-pass yield: share of batches with no failed quality test, by supplier and `batch_type`.
7. Days from manufacture to release per product; the slowest 10 batches.
8. Q1 2025 revenue by customer type and warehouse, and the five best-selling products.
9. Temperature excursions per warehouse in 2024, and stock held at those warehouses.

## Part 5: Change data (stretch)

Create a `batch_002` file for one table with a few `U` rows (a later `source_updated_at`), one `D` row and one repeated row from batch 001. Load it, rerun the merge and show the Change Data Feed with `table_changes('novacrest_pharma.silver.<table>', 1)`.

## What to submit

- Your Gold DDL and transform SQL.
- The data-quality and report queries, with a screenshot or export of each result.
- A short note on one design decision (for example, how you avoided double-counting).
