-- Permian Ridge Energy: Silver tables. Typed, deduplicated current state per business key.
-- Change Data Feed keeps row-level history for downstream Gold jobs.
CREATE SCHEMA IF NOT EXISTS permian_ridge_energy.silver;

CREATE TABLE IF NOT EXISTS permian_ridge_energy.silver.sites (
  site_id INT NOT NULL, site_name STRING, site_code STRING, region STRING,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS permian_ridge_energy.silver.carriers (
  carrier_id INT NOT NULL, carrier_name STRING, carrier_code STRING, active BOOLEAN,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS permian_ridge_energy.silver.products (
  product_id INT NOT NULL, product_name STRING, product_code STRING,
  price_per_unit DECIMAL(12,2),
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS permian_ridge_energy.silver.shipments (
  shipment_id INT NOT NULL, site_id INT, shipment_reference STRING,
  shipment_type STRING, status STRING, shipment_value DECIMAL(12,2), unit_count INT,
  ship_date DATE, dispatched_at TIMESTAMP, recorded_at TIMESTAMP, note STRING,
  backup_note STRING, parent_shipment_id INT, carrier_id INT,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS permian_ridge_energy.silver.shipment_items (
  shipment_item_id INT NOT NULL, shipment_id INT, product_id INT, quantity INT,
  price_per_unit DECIMAL(12,2),
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS permian_ridge_energy.silver.site_details (
  site_id INT NOT NULL, city STRING, state STRING, site_type STRING,
  storage_capacity_containers INT, opened_date DATE,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS permian_ridge_energy.silver.customers (
  customer_id INT NOT NULL, customer_name STRING, industry STRING, city STRING,
  state STRING, credit_limit DECIMAL(12,2), payment_terms_days INT,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS permian_ridge_energy.silver.shipment_deliveries (
  delivery_id INT NOT NULL, shipment_id INT, customer_id INT, destination_site_id INT,
  delivered_at TIMESTAMP, received_by STRING, delivery_condition STRING,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS permian_ridge_energy.silver.vehicles (
  vehicle_id INT NOT NULL, carrier_id INT, plate_number STRING, vehicle_type STRING,
  capacity_containers INT, model_year INT,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS permian_ridge_energy.silver.drivers (
  driver_id INT NOT NULL, carrier_id INT, first_name STRING, last_name STRING,
  license_class STRING, hazmat_endorsed BOOLEAN, hire_date DATE,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS permian_ridge_energy.silver.shipment_assignments (
  assignment_id INT NOT NULL, shipment_id INT, vehicle_id INT, driver_id INT,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS permian_ridge_energy.silver.product_specs (
  product_id INT NOT NULL, product_line STRING, grade STRING,
  pack_size_litres DECIMAL(8,2), hazmat_class STRING,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS permian_ridge_energy.silver.product_price_history (
  price_id INT NOT NULL, product_id INT, effective_date DATE,
  list_price_per_unit DECIMAL(12,2),
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS permian_ridge_energy.silver.site_inventory (
  site_inventory_id INT NOT NULL, site_id INT, product_id INT, quantity_containers INT,
  snapshot_date DATE,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS permian_ridge_energy.silver.invoices (
  invoice_id INT NOT NULL, shipment_id INT, customer_id INT, invoice_number STRING,
  invoice_date DATE, due_date DATE, invoice_amount DECIMAL(12,2), invoice_status STRING,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS permian_ridge_energy.silver.invoice_payments (
  payment_id INT NOT NULL, invoice_id INT, payment_date DATE, amount DECIMAL(12,2),
  payment_method STRING,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS permian_ridge_energy.silver.safety_incidents (
  incident_id INT NOT NULL, site_id INT, incident_date DATE, category STRING,
  severity STRING, lost_work_days INT, description STRING,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS permian_ridge_energy.silver.shipment_status_history (
  status_history_id INT NOT NULL, shipment_id INT, from_status STRING,
  to_status STRING, changed_at TIMESTAMP,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);
