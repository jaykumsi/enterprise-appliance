-- Permian Ridge Energy: Bronze tables (Databricks / Spark SQL).
-- Replace `permian_ridge_energy` if you use another catalog.
CREATE CATALOG IF NOT EXISTS permian_ridge_energy;
CREATE SCHEMA IF NOT EXISTS permian_ridge_energy.landing;
CREATE VOLUME IF NOT EXISTS permian_ridge_energy.landing.source_data;
CREATE SCHEMA IF NOT EXISTS permian_ridge_energy.bronze;

-- Bronze keeps every source value as a string, plus the CDC envelope and load metadata.
-- Typing and validation happen in Silver.

CREATE TABLE IF NOT EXISTS permian_ridge_energy.bronze.sites (
  site_id STRING, site_name STRING, site_code STRING, region STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS permian_ridge_energy.bronze.carriers (
  carrier_id STRING, carrier_name STRING, carrier_code STRING, active STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS permian_ridge_energy.bronze.products (
  product_id STRING, product_name STRING, product_code STRING, price_per_unit STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS permian_ridge_energy.bronze.shipments (
  shipment_id STRING, site_id STRING, shipment_reference STRING, shipment_type STRING,
  status STRING, shipment_value STRING, unit_count STRING, ship_date STRING,
  dispatched_at STRING, recorded_at STRING, note STRING, backup_note STRING,
  parent_shipment_id STRING, carrier_id STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS permian_ridge_energy.bronze.shipment_items (
  shipment_item_id STRING, shipment_id STRING, product_id STRING, quantity STRING,
  price_per_unit STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS permian_ridge_energy.bronze.site_details (
  site_id STRING, city STRING, state STRING, site_type STRING,
  storage_capacity_containers STRING, opened_date STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS permian_ridge_energy.bronze.customers (
  customer_id STRING, customer_name STRING, industry STRING, city STRING, state STRING,
  credit_limit STRING, payment_terms_days STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS permian_ridge_energy.bronze.shipment_deliveries (
  delivery_id STRING, shipment_id STRING, customer_id STRING,
  destination_site_id STRING, delivered_at STRING, received_by STRING,
  delivery_condition STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS permian_ridge_energy.bronze.vehicles (
  vehicle_id STRING, carrier_id STRING, plate_number STRING, vehicle_type STRING,
  capacity_containers STRING, model_year STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS permian_ridge_energy.bronze.drivers (
  driver_id STRING, carrier_id STRING, first_name STRING, last_name STRING,
  license_class STRING, hazmat_endorsed STRING, hire_date STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS permian_ridge_energy.bronze.shipment_assignments (
  assignment_id STRING, shipment_id STRING, vehicle_id STRING, driver_id STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS permian_ridge_energy.bronze.product_specs (
  product_id STRING, product_line STRING, grade STRING, pack_size_litres STRING,
  hazmat_class STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS permian_ridge_energy.bronze.product_price_history (
  price_id STRING, product_id STRING, effective_date STRING, list_price_per_unit STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS permian_ridge_energy.bronze.site_inventory (
  site_inventory_id STRING, site_id STRING, product_id STRING,
  quantity_containers STRING, snapshot_date STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS permian_ridge_energy.bronze.invoices (
  invoice_id STRING, shipment_id STRING, customer_id STRING, invoice_number STRING,
  invoice_date STRING, due_date STRING, invoice_amount STRING, invoice_status STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS permian_ridge_energy.bronze.invoice_payments (
  payment_id STRING, invoice_id STRING, payment_date STRING, amount STRING,
  payment_method STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS permian_ridge_energy.bronze.safety_incidents (
  incident_id STRING, site_id STRING, incident_date STRING, category STRING,
  severity STRING, lost_work_days STRING, description STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS permian_ridge_energy.bronze.shipment_status_history (
  status_history_id STRING, shipment_id STRING, from_status STRING, to_status STRING,
  changed_at STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;
