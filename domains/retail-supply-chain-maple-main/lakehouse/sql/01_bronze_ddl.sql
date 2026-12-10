-- Maple & Main Supply Chain: Bronze tables (Databricks / Spark SQL).
-- Replace `maple_main_supply_chain` if you use another catalog.
CREATE CATALOG IF NOT EXISTS maple_main_supply_chain;
CREATE SCHEMA IF NOT EXISTS maple_main_supply_chain.landing;
CREATE VOLUME IF NOT EXISTS maple_main_supply_chain.landing.source_data;
CREATE SCHEMA IF NOT EXISTS maple_main_supply_chain.bronze;

-- Bronze keeps every source value as a string, plus the CDC envelope and load metadata.
-- Typing and validation happen in Silver.

CREATE TABLE IF NOT EXISTS maple_main_supply_chain.bronze.warehouses (
  warehouse_id STRING, warehouse_name STRING, warehouse_code STRING, region STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS maple_main_supply_chain.bronze.suppliers (
  supplier_id STRING, supplier_name STRING, supplier_code STRING, lead_time_days STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS maple_main_supply_chain.bronze.products (
  product_id STRING, product_name STRING, sku STRING, unit_cost STRING, sourcing STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS maple_main_supply_chain.bronze.materials (
  material_id STRING, material_name STRING, material_code STRING, unit_cost STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS maple_main_supply_chain.bronze.bill_of_materials (
  bom_id STRING, product_id STRING, material_id STRING, quantity_per_unit STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS maple_main_supply_chain.bronze.production_orders (
  production_order_id STRING, product_id STRING, warehouse_id STRING,
  production_reference STRING, production_status STRING, planned_units STRING,
  planned_cost STRING, start_date STRING, completed_date STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS maple_main_supply_chain.bronze.material_usage (
  usage_id STRING, production_order_id STRING, material_id STRING,
  quantity_used STRING, usage_date STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS maple_main_supply_chain.bronze.stock_movements (
  movement_id STRING, warehouse_id STRING, movement_reference STRING,
  movement_category STRING, status STRING, movement_value STRING, moved_units STRING,
  movement_date STRING, moved_at STRING, recorded_at STRING, note STRING,
  backup_note STRING, parent_movement_id STRING, product_id STRING, supplier_id STRING,
  direction STRING, production_order_id STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS maple_main_supply_chain.bronze.stock_balances (
  balance_id STRING, warehouse_id STRING, product_id STRING, opening_quantity STRING,
  quantity_on_hand STRING, reorder_level STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS maple_main_supply_chain.bronze.employees (
  employee_id STRING, warehouse_id STRING, manager_employee_id STRING,
  first_name STRING, last_name STRING, job_title STRING, email STRING,
  hire_date STRING, termination_date STRING, employment_status STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS maple_main_supply_chain.bronze.purchase_orders (
  purchase_order_id STRING, supplier_id STRING, warehouse_id STRING, po_number STRING,
  order_date STRING, expected_date STRING, po_status STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS maple_main_supply_chain.bronze.purchase_order_lines (
  po_line_id STRING, purchase_order_id STRING, product_id STRING, ordered_units STRING,
  unit_cost STRING, received_units STRING, receipt_movement_id STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS maple_main_supply_chain.bronze.quality_inspections (
  inspection_id STRING, purchase_order_id STRING, inspection_date STRING,
  sample_size STRING, defects_found STRING, inspection_result STRING,
  inspector_employee_id STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS maple_main_supply_chain.bronze.supplier_products (
  supplier_product_id STRING, supplier_id STRING, product_id STRING,
  supplier_sku STRING, contract_unit_cost STRING, min_order_units STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS maple_main_supply_chain.bronze.stores (
  store_id STRING, store_name STRING, store_code STRING, city STRING, region STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS maple_main_supply_chain.bronze.dispatch_destinations (
  movement_id STRING, store_id STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS maple_main_supply_chain.bronze.cycle_counts (
  cycle_count_id STRING, warehouse_id STRING, product_id STRING, count_date STRING,
  system_quantity STRING, counted_quantity STRING, counted_by_employee_id STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS maple_main_supply_chain.bronze.stock_movement_status_history (
  status_history_id STRING, movement_id STRING, from_status STRING, to_status STRING,
  changed_at STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;
