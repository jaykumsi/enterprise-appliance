-- Maple & Main Supply Chain: Silver tables. Typed, deduplicated current state per business key.
-- Change Data Feed keeps row-level history for downstream Gold jobs.
CREATE SCHEMA IF NOT EXISTS maple_main_supply_chain.silver;

CREATE TABLE IF NOT EXISTS maple_main_supply_chain.silver.warehouses (
  warehouse_id INT NOT NULL, warehouse_name STRING, warehouse_code STRING, region STRING,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS maple_main_supply_chain.silver.suppliers (
  supplier_id INT NOT NULL, supplier_name STRING, supplier_code STRING,
  lead_time_days INT,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS maple_main_supply_chain.silver.products (
  product_id INT NOT NULL, product_name STRING, sku STRING, unit_cost DECIMAL(12,2),
  sourcing STRING,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS maple_main_supply_chain.silver.materials (
  material_id INT NOT NULL, material_name STRING, material_code STRING,
  unit_cost DECIMAL(12,2),
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS maple_main_supply_chain.silver.bill_of_materials (
  bom_id INT NOT NULL, product_id INT, material_id INT, quantity_per_unit DECIMAL(12,2),
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS maple_main_supply_chain.silver.production_orders (
  production_order_id INT NOT NULL, product_id INT, warehouse_id INT,
  production_reference STRING, production_status STRING, planned_units INT,
  planned_cost DECIMAL(12,2), start_date DATE, completed_date DATE,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS maple_main_supply_chain.silver.material_usage (
  usage_id INT NOT NULL, production_order_id INT, material_id INT,
  quantity_used DECIMAL(12,2), usage_date DATE,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS maple_main_supply_chain.silver.stock_movements (
  movement_id INT NOT NULL, warehouse_id INT, movement_reference STRING,
  movement_category STRING, status STRING, movement_value DECIMAL(12,2),
  moved_units INT, movement_date DATE, moved_at TIMESTAMP, recorded_at TIMESTAMP,
  note STRING, backup_note STRING, parent_movement_id INT, product_id INT,
  supplier_id INT, direction STRING, production_order_id INT,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS maple_main_supply_chain.silver.stock_balances (
  balance_id INT NOT NULL, warehouse_id INT, product_id INT, opening_quantity INT,
  quantity_on_hand INT, reorder_level INT,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS maple_main_supply_chain.silver.employees (
  employee_id INT NOT NULL, warehouse_id INT, manager_employee_id INT,
  first_name STRING, last_name STRING, job_title STRING, email STRING, hire_date DATE,
  termination_date DATE, employment_status STRING,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS maple_main_supply_chain.silver.purchase_orders (
  purchase_order_id INT NOT NULL, supplier_id INT, warehouse_id INT, po_number STRING,
  order_date DATE, expected_date DATE, po_status STRING,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS maple_main_supply_chain.silver.purchase_order_lines (
  po_line_id INT NOT NULL, purchase_order_id INT, product_id INT, ordered_units INT,
  unit_cost DECIMAL(12,2), received_units INT, receipt_movement_id INT,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS maple_main_supply_chain.silver.quality_inspections (
  inspection_id INT NOT NULL, purchase_order_id INT, inspection_date DATE,
  sample_size INT, defects_found INT, inspection_result STRING,
  inspector_employee_id INT,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS maple_main_supply_chain.silver.supplier_products (
  supplier_product_id INT NOT NULL, supplier_id INT, product_id INT,
  supplier_sku STRING, contract_unit_cost DECIMAL(12,2), min_order_units INT,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS maple_main_supply_chain.silver.stores (
  store_id INT NOT NULL, store_name STRING, store_code STRING, city STRING,
  region STRING,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS maple_main_supply_chain.silver.dispatch_destinations (
  movement_id INT NOT NULL, store_id INT,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS maple_main_supply_chain.silver.cycle_counts (
  cycle_count_id INT NOT NULL, warehouse_id INT, product_id INT, count_date DATE,
  system_quantity INT, counted_quantity INT, counted_by_employee_id INT,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS maple_main_supply_chain.silver.stock_movement_status_history (
  status_history_id INT NOT NULL, movement_id INT, from_status STRING,
  to_status STRING, changed_at TIMESTAMP,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);
