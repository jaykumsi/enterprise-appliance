# Maple & Main Supply Chain: lakehouse project

Dataset guide: [README.md](README.md). Catalog: `maple_main_supply_chain`.

## Goal

Build a Bronze → Silver → Gold pipeline for Maple & Main Supply Chain and answer the business questions below from Gold.

## Part 1: Bronze and Silver (scripts provided)

Run `sql/01` to `sql/04`. Then check:

- Row counts in Bronze and Silver match the table counts in the README.
- Running `02_bronze_load.sql` and `04_silver_cdc_merge.sql` a second time changes nothing.
- Every foreign key in Silver finds its parent row (write one anti-join per relationship).

## Part 2: Data quality checks

Write one query per rule that returns the rows breaking it. All should return zero rows on this data.

- `warehouses`: Unique: `warehouse_code`; `warehouse_name` is not blank
- `suppliers`: Unique: `supplier_code`; `lead_time_days >= 0`; `supplier_name` is not blank
- `products`: Unique: `sku`; `unit_cost > 0`; `sourcing IN ('Bought','Made')`; `product_name` is not blank
- `materials`: Unique: `material_code`; `unit_cost > 0`; `material_name` is not blank
- `bill_of_materials`: Unique: `product_id, material_id`; `quantity_per_unit > 0`
- `production_orders`: Unique: `production_reference`; `production_status IN ('Planned','InProgress','Completed')`; `planned_units > 0`; `planned_cost >= 0`; `completed_date IS NULL OR completed_date >= start_date`; `production_reference` is not blank
- `material_usage`: Unique: `production_order_id, material_id`; `quantity_used > 0`
- `stock_movements`: Unique: `movement_reference`; `movement_category IN ('A','B','C')`; `status IN ('Open','Closed','Pending')`; `movement_value >= 0`; `moved_units > 0`; `parent_movement_id IS NULL OR parent_movement_id <> movement_id`; `direction IN ('IN','OUT')`; `movement_reference` is not blank
- `stock_balances`: Unique: `warehouse_id, product_id`; `opening_quantity >= 0`; `quantity_on_hand >= 0`; `reorder_level >= 0`
- `employees`: Unique: `email`; `employment_status IN ('Active','OnLeave','Terminated')`; `termination_date IS NULL OR termination_date >= hire_date`; `manager_employee_id IS NULL OR manager_employee_id <> employee_id`
- `purchase_orders`: Unique: `po_number`; `po_status IN ('Confirmed','Shipped','Received')`; `expected_date >= order_date`
- `purchase_order_lines`: Unique: `purchase_order_id, product_id`; `ordered_units > 0`; `received_units >= 0`; `received_units <= ordered_units`; `unit_cost > 0`
- `quality_inspections`: Unique: `purchase_order_id`; `sample_size > 0`; `defects_found >= 0`; `defects_found <= sample_size`; `inspection_result IN ('Accepted','AcceptedWithDefects')`
- `supplier_products`: Unique: `supplier_id, product_id`; Unique: `supplier_sku`; `contract_unit_cost > 0`; `min_order_units > 0`
- `stores`: Unique: `store_code`
- `cycle_counts`: Unique: `warehouse_id, product_id`; `system_quantity >= 0`; `counted_quantity >= 0`
- `stock_movement_status_history`: Unique: `movement_id, to_status`; `to_status IN ('Pending','Open','Closed')`; `from_status IS NULL OR from_status IN ('Pending','Open')`

## Part 3: Gold tables (`maple_main_supply_chain.gold`)

Create each table, then fill it from Silver with `INSERT OVERWRITE` or `MERGE`. Exclude soft-deleted rows.

| Table | Grain and contents |
|---|---|
| `fact_stock_movement` | One row per movement with a signed quantity (+ for IN, − for OUT). Only Closed movements affect balances. |
| `fact_stock_position` | One row per warehouse and product: opening quantity, net closed movements, calculated on hand, recorded on hand and reorder level. |
| `fact_production_material` | One row per production order and material: required quantity (`quantity_per_unit` × `planned_units`) and actual quantity used. |
| `fact_purchase_order` | One row per PO line: supplier, ordered vs received units, lead time planned vs actual. |
| `fact_cycle_count` | One row per count with variance units and variance value at unit cost. |

## Part 4: Reports

Answer from Gold where you can. Save each query as `sql/report_NN.sql`.

1. Stock reconciliation: calculated on hand (opening + net closed movements) against the recorded `quantity_on_hand`, with any differences listed.
2. Warehouse/product positions at or below the reorder level.
3. Material variance per production order: actual usage minus required quantity. A missing usage row means no consumption was recorded.
4. Receipts by supplier and month (`movement_category` A = receipt, B = dispatch, C = return).
5. Made products (Sourcing = Made) with no completed production order.
6. Supplier on-time rate: receipts on or before `expected_date`, by supplier.
7. Cycle-count accuracy by warehouse: share of counts with zero variance and total variance value.
8. Dispatched units by store and month.
9. Open purchase orders (not yet received) and the stock positions they will top up.

## Part 5: Change data (stretch)

Create a `batch_002` file for one table with a few `U` rows (a later `source_updated_at`), one `D` row and one repeated row from batch 001. Load it, rerun the merge and show the Change Data Feed with `table_changes('maple_main_supply_chain.silver.<table>', 1)`.

## What to submit

- Your Gold DDL and transform SQL.
- The data-quality and report queries, with a screenshot or export of each result.
- A short note on one design decision (for example, how you avoided double-counting).
