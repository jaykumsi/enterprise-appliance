-- Maple & Main Supply Chain: Bronze to Silver CDC merge. Safe to rerun.
--   I/U: insert or replace with the latest image per key
--   D  : keep the row with is_deleted = true (soft delete)
-- Only a newer source_updated_at replaces a Silver row, so replaying a batch changes nothing.
-- Timestamps without an offset are UTC.

CREATE OR REPLACE TEMP VIEW stg_warehouses AS
SELECT
  try_cast(warehouse_id AS INT) AS warehouse_id,
  nullif(trim(warehouse_name), '') AS warehouse_name,
  nullif(trim(warehouse_code), '') AS warehouse_code,
  nullif(trim(region), '') AS region, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM maple_main_supply_chain.bronze.warehouses
WHERE try_cast(warehouse_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(warehouse_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO maple_main_supply_chain.silver.warehouses t USING stg_warehouses s ON t.warehouse_id = s.warehouse_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_suppliers AS
SELECT
  try_cast(supplier_id AS INT) AS supplier_id,
  nullif(trim(supplier_name), '') AS supplier_name,
  nullif(trim(supplier_code), '') AS supplier_code,
  try_cast(lead_time_days AS INT) AS lead_time_days, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM maple_main_supply_chain.bronze.suppliers
WHERE try_cast(supplier_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(supplier_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO maple_main_supply_chain.silver.suppliers t USING stg_suppliers s ON t.supplier_id = s.supplier_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_products AS
SELECT
  try_cast(product_id AS INT) AS product_id,
  nullif(trim(product_name), '') AS product_name, nullif(trim(sku), '') AS sku,
  try_cast(unit_cost AS DECIMAL(12,2)) AS unit_cost,
  nullif(trim(sourcing), '') AS sourcing, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM maple_main_supply_chain.bronze.products
WHERE try_cast(product_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(product_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO maple_main_supply_chain.silver.products t USING stg_products s ON t.product_id = s.product_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_materials AS
SELECT
  try_cast(material_id AS INT) AS material_id,
  nullif(trim(material_name), '') AS material_name,
  nullif(trim(material_code), '') AS material_code,
  try_cast(unit_cost AS DECIMAL(12,2)) AS unit_cost, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM maple_main_supply_chain.bronze.materials
WHERE try_cast(material_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(material_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO maple_main_supply_chain.silver.materials t USING stg_materials s ON t.material_id = s.material_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_bill_of_materials AS
SELECT
  try_cast(bom_id AS INT) AS bom_id, try_cast(product_id AS INT) AS product_id,
  try_cast(material_id AS INT) AS material_id,
  try_cast(quantity_per_unit AS DECIMAL(12,2)) AS quantity_per_unit,
  op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM maple_main_supply_chain.bronze.bill_of_materials
WHERE try_cast(bom_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(bom_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO maple_main_supply_chain.silver.bill_of_materials t USING stg_bill_of_materials s ON t.bom_id = s.bom_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_production_orders AS
SELECT
  try_cast(production_order_id AS INT) AS production_order_id,
  try_cast(product_id AS INT) AS product_id,
  try_cast(warehouse_id AS INT) AS warehouse_id,
  nullif(trim(production_reference), '') AS production_reference,
  nullif(trim(production_status), '') AS production_status,
  try_cast(planned_units AS INT) AS planned_units,
  try_cast(planned_cost AS DECIMAL(12,2)) AS planned_cost,
  try_cast(start_date AS DATE) AS start_date,
  try_cast(completed_date AS DATE) AS completed_date, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM maple_main_supply_chain.bronze.production_orders
WHERE try_cast(production_order_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(production_order_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO maple_main_supply_chain.silver.production_orders t USING stg_production_orders s ON t.production_order_id = s.production_order_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_material_usage AS
SELECT
  try_cast(usage_id AS INT) AS usage_id,
  try_cast(production_order_id AS INT) AS production_order_id,
  try_cast(material_id AS INT) AS material_id,
  try_cast(quantity_used AS DECIMAL(12,2)) AS quantity_used,
  try_cast(usage_date AS DATE) AS usage_date, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM maple_main_supply_chain.bronze.material_usage
WHERE try_cast(usage_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(usage_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO maple_main_supply_chain.silver.material_usage t USING stg_material_usage s ON t.usage_id = s.usage_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_stock_movements AS
SELECT
  try_cast(movement_id AS INT) AS movement_id,
  try_cast(warehouse_id AS INT) AS warehouse_id,
  nullif(trim(movement_reference), '') AS movement_reference,
  nullif(trim(movement_category), '') AS movement_category,
  nullif(trim(status), '') AS status,
  try_cast(movement_value AS DECIMAL(12,2)) AS movement_value,
  try_cast(moved_units AS INT) AS moved_units,
  try_cast(movement_date AS DATE) AS movement_date,
  try_cast(moved_at AS TIMESTAMP) AS moved_at,
  try_cast(recorded_at AS TIMESTAMP) AS recorded_at, nullif(trim(note), '') AS note,
  nullif(trim(backup_note), '') AS backup_note,
  try_cast(parent_movement_id AS INT) AS parent_movement_id,
  try_cast(product_id AS INT) AS product_id,
  try_cast(supplier_id AS INT) AS supplier_id,
  nullif(trim(direction), '') AS direction,
  try_cast(production_order_id AS INT) AS production_order_id, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM maple_main_supply_chain.bronze.stock_movements
WHERE try_cast(movement_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(movement_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO maple_main_supply_chain.silver.stock_movements t USING stg_stock_movements s ON t.movement_id = s.movement_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_stock_balances AS
SELECT
  try_cast(balance_id AS INT) AS balance_id,
  try_cast(warehouse_id AS INT) AS warehouse_id,
  try_cast(product_id AS INT) AS product_id,
  try_cast(opening_quantity AS INT) AS opening_quantity,
  try_cast(quantity_on_hand AS INT) AS quantity_on_hand,
  try_cast(reorder_level AS INT) AS reorder_level, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM maple_main_supply_chain.bronze.stock_balances
WHERE try_cast(balance_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(balance_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO maple_main_supply_chain.silver.stock_balances t USING stg_stock_balances s ON t.balance_id = s.balance_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_employees AS
SELECT
  try_cast(employee_id AS INT) AS employee_id,
  try_cast(warehouse_id AS INT) AS warehouse_id,
  try_cast(manager_employee_id AS INT) AS manager_employee_id,
  nullif(trim(first_name), '') AS first_name, nullif(trim(last_name), '') AS last_name,
  nullif(trim(job_title), '') AS job_title, nullif(trim(email), '') AS email,
  try_cast(hire_date AS DATE) AS hire_date,
  try_cast(termination_date AS DATE) AS termination_date,
  nullif(trim(employment_status), '') AS employment_status, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM maple_main_supply_chain.bronze.employees
WHERE try_cast(employee_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(employee_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO maple_main_supply_chain.silver.employees t USING stg_employees s ON t.employee_id = s.employee_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_purchase_orders AS
SELECT
  try_cast(purchase_order_id AS INT) AS purchase_order_id,
  try_cast(supplier_id AS INT) AS supplier_id,
  try_cast(warehouse_id AS INT) AS warehouse_id,
  nullif(trim(po_number), '') AS po_number, try_cast(order_date AS DATE) AS order_date,
  try_cast(expected_date AS DATE) AS expected_date,
  nullif(trim(po_status), '') AS po_status, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM maple_main_supply_chain.bronze.purchase_orders
WHERE try_cast(purchase_order_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(purchase_order_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO maple_main_supply_chain.silver.purchase_orders t USING stg_purchase_orders s ON t.purchase_order_id = s.purchase_order_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_purchase_order_lines AS
SELECT
  try_cast(po_line_id AS INT) AS po_line_id,
  try_cast(purchase_order_id AS INT) AS purchase_order_id,
  try_cast(product_id AS INT) AS product_id,
  try_cast(ordered_units AS INT) AS ordered_units,
  try_cast(unit_cost AS DECIMAL(12,2)) AS unit_cost,
  try_cast(received_units AS INT) AS received_units,
  try_cast(receipt_movement_id AS INT) AS receipt_movement_id, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM maple_main_supply_chain.bronze.purchase_order_lines
WHERE try_cast(po_line_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(po_line_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO maple_main_supply_chain.silver.purchase_order_lines t USING stg_purchase_order_lines s ON t.po_line_id = s.po_line_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_quality_inspections AS
SELECT
  try_cast(inspection_id AS INT) AS inspection_id,
  try_cast(purchase_order_id AS INT) AS purchase_order_id,
  try_cast(inspection_date AS DATE) AS inspection_date,
  try_cast(sample_size AS INT) AS sample_size,
  try_cast(defects_found AS INT) AS defects_found,
  nullif(trim(inspection_result), '') AS inspection_result,
  try_cast(inspector_employee_id AS INT) AS inspector_employee_id,
  op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM maple_main_supply_chain.bronze.quality_inspections
WHERE try_cast(inspection_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(inspection_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO maple_main_supply_chain.silver.quality_inspections t USING stg_quality_inspections s ON t.inspection_id = s.inspection_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_supplier_products AS
SELECT
  try_cast(supplier_product_id AS INT) AS supplier_product_id,
  try_cast(supplier_id AS INT) AS supplier_id,
  try_cast(product_id AS INT) AS product_id,
  nullif(trim(supplier_sku), '') AS supplier_sku,
  try_cast(contract_unit_cost AS DECIMAL(12,2)) AS contract_unit_cost,
  try_cast(min_order_units AS INT) AS min_order_units, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM maple_main_supply_chain.bronze.supplier_products
WHERE try_cast(supplier_product_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(supplier_product_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO maple_main_supply_chain.silver.supplier_products t USING stg_supplier_products s ON t.supplier_product_id = s.supplier_product_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_stores AS
SELECT
  try_cast(store_id AS INT) AS store_id, nullif(trim(store_name), '') AS store_name,
  nullif(trim(store_code), '') AS store_code, nullif(trim(city), '') AS city,
  nullif(trim(region), '') AS region, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM maple_main_supply_chain.bronze.stores
WHERE try_cast(store_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(store_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO maple_main_supply_chain.silver.stores t USING stg_stores s ON t.store_id = s.store_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_dispatch_destinations AS
SELECT
  try_cast(movement_id AS INT) AS movement_id, try_cast(store_id AS INT) AS store_id,
  op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM maple_main_supply_chain.bronze.dispatch_destinations
WHERE try_cast(movement_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(movement_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO maple_main_supply_chain.silver.dispatch_destinations t USING stg_dispatch_destinations s ON t.movement_id = s.movement_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_cycle_counts AS
SELECT
  try_cast(cycle_count_id AS INT) AS cycle_count_id,
  try_cast(warehouse_id AS INT) AS warehouse_id,
  try_cast(product_id AS INT) AS product_id,
  try_cast(count_date AS DATE) AS count_date,
  try_cast(system_quantity AS INT) AS system_quantity,
  try_cast(counted_quantity AS INT) AS counted_quantity,
  try_cast(counted_by_employee_id AS INT) AS counted_by_employee_id,
  op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM maple_main_supply_chain.bronze.cycle_counts
WHERE try_cast(cycle_count_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(cycle_count_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO maple_main_supply_chain.silver.cycle_counts t USING stg_cycle_counts s ON t.cycle_count_id = s.cycle_count_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_stock_movement_status_history AS
SELECT
  try_cast(status_history_id AS INT) AS status_history_id,
  try_cast(movement_id AS INT) AS movement_id,
  nullif(trim(from_status), '') AS from_status,
  nullif(trim(to_status), '') AS to_status,
  try_cast(changed_at AS TIMESTAMP) AS changed_at, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM maple_main_supply_chain.bronze.stock_movement_status_history
WHERE try_cast(status_history_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(status_history_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO maple_main_supply_chain.silver.stock_movement_status_history t USING stg_stock_movement_status_history s ON t.status_history_id = s.status_history_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;
