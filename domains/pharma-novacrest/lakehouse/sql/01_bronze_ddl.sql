-- Novacrest Pharmaceuticals: Bronze tables (Databricks / Spark SQL).
-- Replace `novacrest_pharma` if you use another catalog.
CREATE CATALOG IF NOT EXISTS novacrest_pharma;
CREATE SCHEMA IF NOT EXISTS novacrest_pharma.landing;
CREATE VOLUME IF NOT EXISTS novacrest_pharma.landing.source_data;
CREATE SCHEMA IF NOT EXISTS novacrest_pharma.bronze;

-- Bronze keeps every source value as a string, plus the CDC envelope and load metadata.
-- Typing and validation happen in Silver.

CREATE TABLE IF NOT EXISTS novacrest_pharma.bronze.suppliers (
  supplier_id STRING, supplier_name STRING, supplier_code STRING, region STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS novacrest_pharma.bronze.products (
  product_id STRING, product_name STRING, product_code STRING, standard_cost STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS novacrest_pharma.bronze.warehouses (
  warehouse_id STRING, warehouse_name STRING, warehouse_code STRING, capacity STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS novacrest_pharma.bronze.batches (
  batch_id STRING, supplier_id STRING, batch_code STRING, batch_type STRING,
  status STRING, batch_cost STRING, pack_count STRING, manufacture_date STRING,
  produced_at STRING, recorded_at STRING, note STRING, backup_note STRING,
  parent_batch_id STRING, product_id STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS novacrest_pharma.bronze.inventory (
  inventory_id STRING, batch_id STRING, warehouse_id STRING, quantity_on_hand STRING,
  last_count_date STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS novacrest_pharma.bronze.active_ingredients (
  ingredient_id STRING, ingredient_name STRING, therapeutic_class STRING,
  requires_prescription STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS novacrest_pharma.bronze.product_formulations (
  formulation_id STRING, product_id STRING, ingredient_id STRING,
  strength_value STRING, strength_unit STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS novacrest_pharma.bronze.product_details (
  product_id STRING, dosage_form STRING, tablets_per_pack STRING,
  storage_condition STRING, shelf_life_months STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS novacrest_pharma.bronze.employees (
  employee_id STRING, warehouse_id STRING, manager_employee_id STRING,
  first_name STRING, last_name STRING, job_title STRING, email STRING,
  hire_date STRING, termination_date STRING, employment_status STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS novacrest_pharma.bronze.quality_tests (
  quality_test_id STRING, batch_id STRING, test_type STRING, result_value STRING,
  lower_limit STRING, upper_limit STRING, unit STRING, test_result STRING,
  tested_at STRING, analyst_employee_id STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS novacrest_pharma.bronze.batch_releases (
  release_id STRING, batch_id STRING, release_date STRING,
  released_by_employee_id STRING, expiry_date STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS novacrest_pharma.bronze.recalls (
  recall_id STRING, batch_id STRING, recall_date STRING, recall_class STRING,
  reason STRING, recall_status STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS novacrest_pharma.bronze.customers (
  customer_id STRING, customer_name STRING, customer_type STRING, city STRING,
  state STRING, license_number STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS novacrest_pharma.bronze.sales_orders (
  sales_order_id STRING, customer_id STRING, warehouse_id STRING,
  order_reference STRING, order_date STRING, order_status STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS novacrest_pharma.bronze.sales_order_lines (
  sales_order_line_id STRING, sales_order_id STRING, batch_id STRING,
  quantity_packs STRING, unit_price STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS novacrest_pharma.bronze.temperature_logs (
  temperature_log_id STRING, warehouse_id STRING, reading_at STRING,
  temperature_c STRING, humidity_percent STRING, is_excursion STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS novacrest_pharma.bronze.batch_status_history (
  status_history_id STRING, batch_id STRING, from_status STRING, to_status STRING,
  changed_at STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;
