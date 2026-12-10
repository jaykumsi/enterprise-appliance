-- Maple & Main Supply Chain: load the landing files into Bronze.
-- Upload the csv/, json/ and parquet/ folders to /Volumes/maple_main_supply_chain/landing/source_data/
-- (or change the path prefix below to your landing location).
--
-- Tables are deliberately routed through different formats so you practise all three.
-- Every table exists in every format: swap the folder and FILEFORMAT to change it.
-- Columns are cast to STRING explicitly, so typed Parquet/JSON values land safely.
-- COPY INTO skips files it has already loaded ('force'='false'), so reruns are safe.

COPY INTO maple_main_supply_chain.bronze.warehouses
FROM (
  SELECT
    CAST(warehouse_id AS STRING) warehouse_id,
    CAST(warehouse_name AS STRING) warehouse_name,
    CAST(warehouse_code AS STRING) warehouse_code, CAST(region AS STRING) region, op,
    source_updated_at, source_system, source_batch_id,
    current_timestamp() bronze_ingested_at, _metadata.file_path source_file
  FROM '/Volumes/maple_main_supply_chain/landing/source_data/csv/warehouses'
)
FILEFORMAT = CSV FORMAT_OPTIONS ('header'='true') COPY_OPTIONS ('force'='false');

COPY INTO maple_main_supply_chain.bronze.suppliers
FROM (
  SELECT
    CAST(supplier_id AS STRING) supplier_id,
    CAST(supplier_name AS STRING) supplier_name,
    CAST(supplier_code AS STRING) supplier_code,
    CAST(lead_time_days AS STRING) lead_time_days, op, source_updated_at,
    source_system, source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/maple_main_supply_chain/landing/source_data/json/suppliers'
)
FILEFORMAT = JSON COPY_OPTIONS ('force'='false');

COPY INTO maple_main_supply_chain.bronze.products
FROM (
  SELECT
    CAST(product_id AS STRING) product_id, CAST(product_name AS STRING) product_name,
    CAST(sku AS STRING) sku, CAST(unit_cost AS STRING) unit_cost,
    CAST(sourcing AS STRING) sourcing, op, source_updated_at, source_system,
    source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/maple_main_supply_chain/landing/source_data/parquet/products'
)
FILEFORMAT = PARQUET COPY_OPTIONS ('force'='false');

COPY INTO maple_main_supply_chain.bronze.materials
FROM (
  SELECT
    CAST(material_id AS STRING) material_id,
    CAST(material_name AS STRING) material_name,
    CAST(material_code AS STRING) material_code, CAST(unit_cost AS STRING) unit_cost,
    op, source_updated_at, source_system, source_batch_id,
    current_timestamp() bronze_ingested_at, _metadata.file_path source_file
  FROM '/Volumes/maple_main_supply_chain/landing/source_data/csv/materials'
)
FILEFORMAT = CSV FORMAT_OPTIONS ('header'='true') COPY_OPTIONS ('force'='false');

COPY INTO maple_main_supply_chain.bronze.bill_of_materials
FROM (
  SELECT
    CAST(bom_id AS STRING) bom_id, CAST(product_id AS STRING) product_id,
    CAST(material_id AS STRING) material_id,
    CAST(quantity_per_unit AS STRING) quantity_per_unit, op, source_updated_at,
    source_system, source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/maple_main_supply_chain/landing/source_data/json/bill_of_materials'
)
FILEFORMAT = JSON COPY_OPTIONS ('force'='false');

COPY INTO maple_main_supply_chain.bronze.production_orders
FROM (
  SELECT
    CAST(production_order_id AS STRING) production_order_id,
    CAST(product_id AS STRING) product_id, CAST(warehouse_id AS STRING) warehouse_id,
    CAST(production_reference AS STRING) production_reference,
    CAST(production_status AS STRING) production_status,
    CAST(planned_units AS STRING) planned_units,
    CAST(planned_cost AS STRING) planned_cost, CAST(start_date AS STRING) start_date,
    CAST(completed_date AS STRING) completed_date, op, source_updated_at,
    source_system, source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/maple_main_supply_chain/landing/source_data/parquet/production_orders'
)
FILEFORMAT = PARQUET COPY_OPTIONS ('force'='false');

COPY INTO maple_main_supply_chain.bronze.material_usage
FROM (
  SELECT
    CAST(usage_id AS STRING) usage_id,
    CAST(production_order_id AS STRING) production_order_id,
    CAST(material_id AS STRING) material_id,
    CAST(quantity_used AS STRING) quantity_used, CAST(usage_date AS STRING) usage_date,
    op, source_updated_at, source_system, source_batch_id,
    current_timestamp() bronze_ingested_at, _metadata.file_path source_file
  FROM '/Volumes/maple_main_supply_chain/landing/source_data/csv/material_usage'
)
FILEFORMAT = CSV FORMAT_OPTIONS ('header'='true') COPY_OPTIONS ('force'='false');

COPY INTO maple_main_supply_chain.bronze.stock_movements
FROM (
  SELECT
    CAST(movement_id AS STRING) movement_id, CAST(warehouse_id AS STRING) warehouse_id,
    CAST(movement_reference AS STRING) movement_reference,
    CAST(movement_category AS STRING) movement_category, CAST(status AS STRING) status,
    CAST(movement_value AS STRING) movement_value,
    CAST(moved_units AS STRING) moved_units,
    CAST(movement_date AS STRING) movement_date, CAST(moved_at AS STRING) moved_at,
    CAST(recorded_at AS STRING) recorded_at, CAST(note AS STRING) note,
    CAST(backup_note AS STRING) backup_note,
    CAST(parent_movement_id AS STRING) parent_movement_id,
    CAST(product_id AS STRING) product_id, CAST(supplier_id AS STRING) supplier_id,
    CAST(direction AS STRING) direction,
    CAST(production_order_id AS STRING) production_order_id, op, source_updated_at,
    source_system, source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/maple_main_supply_chain/landing/source_data/json/stock_movements'
)
FILEFORMAT = JSON COPY_OPTIONS ('force'='false');

COPY INTO maple_main_supply_chain.bronze.stock_balances
FROM (
  SELECT
    CAST(balance_id AS STRING) balance_id, CAST(warehouse_id AS STRING) warehouse_id,
    CAST(product_id AS STRING) product_id,
    CAST(opening_quantity AS STRING) opening_quantity,
    CAST(quantity_on_hand AS STRING) quantity_on_hand,
    CAST(reorder_level AS STRING) reorder_level, op, source_updated_at, source_system,
    source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/maple_main_supply_chain/landing/source_data/parquet/stock_balances'
)
FILEFORMAT = PARQUET COPY_OPTIONS ('force'='false');

COPY INTO maple_main_supply_chain.bronze.employees
FROM (
  SELECT
    CAST(employee_id AS STRING) employee_id, CAST(warehouse_id AS STRING) warehouse_id,
    CAST(manager_employee_id AS STRING) manager_employee_id,
    CAST(first_name AS STRING) first_name, CAST(last_name AS STRING) last_name,
    CAST(job_title AS STRING) job_title, CAST(email AS STRING) email,
    CAST(hire_date AS STRING) hire_date,
    CAST(termination_date AS STRING) termination_date,
    CAST(employment_status AS STRING) employment_status, op, source_updated_at,
    source_system, source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/maple_main_supply_chain/landing/source_data/csv/employees'
)
FILEFORMAT = CSV FORMAT_OPTIONS ('header'='true') COPY_OPTIONS ('force'='false');

COPY INTO maple_main_supply_chain.bronze.purchase_orders
FROM (
  SELECT
    CAST(purchase_order_id AS STRING) purchase_order_id,
    CAST(supplier_id AS STRING) supplier_id, CAST(warehouse_id AS STRING) warehouse_id,
    CAST(po_number AS STRING) po_number, CAST(order_date AS STRING) order_date,
    CAST(expected_date AS STRING) expected_date, CAST(po_status AS STRING) po_status,
    op, source_updated_at, source_system, source_batch_id,
    current_timestamp() bronze_ingested_at, _metadata.file_path source_file
  FROM '/Volumes/maple_main_supply_chain/landing/source_data/json/purchase_orders'
)
FILEFORMAT = JSON COPY_OPTIONS ('force'='false');

COPY INTO maple_main_supply_chain.bronze.purchase_order_lines
FROM (
  SELECT
    CAST(po_line_id AS STRING) po_line_id,
    CAST(purchase_order_id AS STRING) purchase_order_id,
    CAST(product_id AS STRING) product_id, CAST(ordered_units AS STRING) ordered_units,
    CAST(unit_cost AS STRING) unit_cost, CAST(received_units AS STRING) received_units,
    CAST(receipt_movement_id AS STRING) receipt_movement_id, op, source_updated_at,
    source_system, source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/maple_main_supply_chain/landing/source_data/parquet/purchase_order_lines'
)
FILEFORMAT = PARQUET COPY_OPTIONS ('force'='false');

COPY INTO maple_main_supply_chain.bronze.quality_inspections
FROM (
  SELECT
    CAST(inspection_id AS STRING) inspection_id,
    CAST(purchase_order_id AS STRING) purchase_order_id,
    CAST(inspection_date AS STRING) inspection_date,
    CAST(sample_size AS STRING) sample_size,
    CAST(defects_found AS STRING) defects_found,
    CAST(inspection_result AS STRING) inspection_result,
    CAST(inspector_employee_id AS STRING) inspector_employee_id, op, source_updated_at,
    source_system, source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/maple_main_supply_chain/landing/source_data/csv/quality_inspections'
)
FILEFORMAT = CSV FORMAT_OPTIONS ('header'='true') COPY_OPTIONS ('force'='false');

COPY INTO maple_main_supply_chain.bronze.supplier_products
FROM (
  SELECT
    CAST(supplier_product_id AS STRING) supplier_product_id,
    CAST(supplier_id AS STRING) supplier_id, CAST(product_id AS STRING) product_id,
    CAST(supplier_sku AS STRING) supplier_sku,
    CAST(contract_unit_cost AS STRING) contract_unit_cost,
    CAST(min_order_units AS STRING) min_order_units, op, source_updated_at,
    source_system, source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/maple_main_supply_chain/landing/source_data/json/supplier_products'
)
FILEFORMAT = JSON COPY_OPTIONS ('force'='false');

COPY INTO maple_main_supply_chain.bronze.stores
FROM (
  SELECT
    CAST(store_id AS STRING) store_id, CAST(store_name AS STRING) store_name,
    CAST(store_code AS STRING) store_code, CAST(city AS STRING) city,
    CAST(region AS STRING) region, op, source_updated_at, source_system,
    source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/maple_main_supply_chain/landing/source_data/parquet/stores'
)
FILEFORMAT = PARQUET COPY_OPTIONS ('force'='false');

COPY INTO maple_main_supply_chain.bronze.dispatch_destinations
FROM (
  SELECT
    CAST(movement_id AS STRING) movement_id, CAST(store_id AS STRING) store_id, op,
    source_updated_at, source_system, source_batch_id,
    current_timestamp() bronze_ingested_at, _metadata.file_path source_file
  FROM '/Volumes/maple_main_supply_chain/landing/source_data/csv/dispatch_destinations'
)
FILEFORMAT = CSV FORMAT_OPTIONS ('header'='true') COPY_OPTIONS ('force'='false');

COPY INTO maple_main_supply_chain.bronze.cycle_counts
FROM (
  SELECT
    CAST(cycle_count_id AS STRING) cycle_count_id,
    CAST(warehouse_id AS STRING) warehouse_id, CAST(product_id AS STRING) product_id,
    CAST(count_date AS STRING) count_date,
    CAST(system_quantity AS STRING) system_quantity,
    CAST(counted_quantity AS STRING) counted_quantity,
    CAST(counted_by_employee_id AS STRING) counted_by_employee_id, op,
    source_updated_at, source_system, source_batch_id,
    current_timestamp() bronze_ingested_at, _metadata.file_path source_file
  FROM '/Volumes/maple_main_supply_chain/landing/source_data/json/cycle_counts'
)
FILEFORMAT = JSON COPY_OPTIONS ('force'='false');

COPY INTO maple_main_supply_chain.bronze.stock_movement_status_history
FROM (
  SELECT
    CAST(status_history_id AS STRING) status_history_id,
    CAST(movement_id AS STRING) movement_id, CAST(from_status AS STRING) from_status,
    CAST(to_status AS STRING) to_status, CAST(changed_at AS STRING) changed_at, op,
    source_updated_at, source_system, source_batch_id,
    current_timestamp() bronze_ingested_at, _metadata.file_path source_file
  FROM '/Volumes/maple_main_supply_chain/landing/source_data/parquet/stock_movement_status_history'
)
FILEFORMAT = PARQUET COPY_OPTIONS ('force'='false');

-- Row counts after the initial load.
SELECT 'warehouses' table_name, count(*) row_count FROM maple_main_supply_chain.bronze.warehouses
UNION ALL
SELECT 'suppliers' table_name, count(*) row_count FROM maple_main_supply_chain.bronze.suppliers
UNION ALL
SELECT 'products' table_name, count(*) row_count FROM maple_main_supply_chain.bronze.products
UNION ALL
SELECT 'materials' table_name, count(*) row_count FROM maple_main_supply_chain.bronze.materials
UNION ALL
SELECT 'bill_of_materials' table_name, count(*) row_count FROM maple_main_supply_chain.bronze.bill_of_materials
UNION ALL
SELECT 'production_orders' table_name, count(*) row_count FROM maple_main_supply_chain.bronze.production_orders
UNION ALL
SELECT 'material_usage' table_name, count(*) row_count FROM maple_main_supply_chain.bronze.material_usage
UNION ALL
SELECT 'stock_movements' table_name, count(*) row_count FROM maple_main_supply_chain.bronze.stock_movements
UNION ALL
SELECT 'stock_balances' table_name, count(*) row_count FROM maple_main_supply_chain.bronze.stock_balances
UNION ALL
SELECT 'employees' table_name, count(*) row_count FROM maple_main_supply_chain.bronze.employees
UNION ALL
SELECT 'purchase_orders' table_name, count(*) row_count FROM maple_main_supply_chain.bronze.purchase_orders
UNION ALL
SELECT 'purchase_order_lines' table_name, count(*) row_count FROM maple_main_supply_chain.bronze.purchase_order_lines
UNION ALL
SELECT 'quality_inspections' table_name, count(*) row_count FROM maple_main_supply_chain.bronze.quality_inspections
UNION ALL
SELECT 'supplier_products' table_name, count(*) row_count FROM maple_main_supply_chain.bronze.supplier_products
UNION ALL
SELECT 'stores' table_name, count(*) row_count FROM maple_main_supply_chain.bronze.stores
UNION ALL
SELECT 'dispatch_destinations' table_name, count(*) row_count FROM maple_main_supply_chain.bronze.dispatch_destinations
UNION ALL
SELECT 'cycle_counts' table_name, count(*) row_count FROM maple_main_supply_chain.bronze.cycle_counts
UNION ALL
SELECT 'stock_movement_status_history' table_name, count(*) row_count FROM maple_main_supply_chain.bronze.stock_movement_status_history;
