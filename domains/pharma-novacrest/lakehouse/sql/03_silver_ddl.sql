-- Novacrest Pharmaceuticals: Silver tables. Typed, deduplicated current state per business key.
-- Change Data Feed keeps row-level history for downstream Gold jobs.
CREATE SCHEMA IF NOT EXISTS novacrest_pharma.silver;

CREATE TABLE IF NOT EXISTS novacrest_pharma.silver.suppliers (
  supplier_id INT NOT NULL, supplier_name STRING, supplier_code STRING, region STRING,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS novacrest_pharma.silver.products (
  product_id INT NOT NULL, product_name STRING, product_code STRING,
  standard_cost DECIMAL(12,2),
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS novacrest_pharma.silver.warehouses (
  warehouse_id INT NOT NULL, warehouse_name STRING, warehouse_code STRING, capacity INT,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS novacrest_pharma.silver.batches (
  batch_id INT NOT NULL, supplier_id INT, batch_code STRING, batch_type STRING,
  status STRING, batch_cost DECIMAL(12,2), pack_count INT, manufacture_date DATE,
  produced_at TIMESTAMP, recorded_at TIMESTAMP, note STRING, backup_note STRING,
  parent_batch_id INT, product_id INT,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS novacrest_pharma.silver.inventory (
  inventory_id INT NOT NULL, batch_id INT, warehouse_id INT, quantity_on_hand INT,
  last_count_date DATE,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS novacrest_pharma.silver.active_ingredients (
  ingredient_id INT NOT NULL, ingredient_name STRING, therapeutic_class STRING,
  requires_prescription BOOLEAN,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS novacrest_pharma.silver.product_formulations (
  formulation_id INT NOT NULL, product_id INT, ingredient_id INT,
  strength_value DECIMAL(10,2), strength_unit STRING,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS novacrest_pharma.silver.product_details (
  product_id INT NOT NULL, dosage_form STRING, tablets_per_pack INT,
  storage_condition STRING, shelf_life_months INT,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS novacrest_pharma.silver.employees (
  employee_id INT NOT NULL, warehouse_id INT, manager_employee_id INT,
  first_name STRING, last_name STRING, job_title STRING, email STRING, hire_date DATE,
  termination_date DATE, employment_status STRING,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS novacrest_pharma.silver.quality_tests (
  quality_test_id INT NOT NULL, batch_id INT, test_type STRING,
  result_value DECIMAL(10,2), lower_limit DECIMAL(10,2), upper_limit DECIMAL(10,2),
  unit STRING, test_result STRING, tested_at TIMESTAMP, analyst_employee_id INT,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS novacrest_pharma.silver.batch_releases (
  release_id INT NOT NULL, batch_id INT, release_date DATE,
  released_by_employee_id INT, expiry_date DATE,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS novacrest_pharma.silver.recalls (
  recall_id INT NOT NULL, batch_id INT, recall_date DATE, recall_class STRING,
  reason STRING, recall_status STRING,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS novacrest_pharma.silver.customers (
  customer_id INT NOT NULL, customer_name STRING, customer_type STRING, city STRING,
  state STRING, license_number STRING,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS novacrest_pharma.silver.sales_orders (
  sales_order_id INT NOT NULL, customer_id INT, warehouse_id INT,
  order_reference STRING, order_date DATE, order_status STRING,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS novacrest_pharma.silver.sales_order_lines (
  sales_order_line_id INT NOT NULL, sales_order_id INT, batch_id INT,
  quantity_packs INT, unit_price DECIMAL(12,2),
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS novacrest_pharma.silver.temperature_logs (
  temperature_log_id INT NOT NULL, warehouse_id INT, reading_at TIMESTAMP,
  temperature_c DECIMAL(5,1), humidity_percent DECIMAL(5,1), is_excursion BOOLEAN,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS novacrest_pharma.silver.batch_status_history (
  status_history_id INT NOT NULL, batch_id INT, from_status STRING, to_status STRING,
  changed_at TIMESTAMP,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);
