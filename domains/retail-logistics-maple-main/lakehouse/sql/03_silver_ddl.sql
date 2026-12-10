-- Maple & Main Distribution: Silver tables. Typed, deduplicated current state per business key.
-- Change Data Feed keeps row-level history for downstream Gold jobs.
CREATE SCHEMA IF NOT EXISTS maple_main_distribution.silver;

CREATE TABLE IF NOT EXISTS maple_main_distribution.silver.customers (
  customer_id INT NOT NULL, customer_name STRING, customer_code STRING, region STRING,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS maple_main_distribution.silver.carriers (
  carrier_id INT NOT NULL, carrier_name STRING, carrier_code STRING,
  service_level STRING,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS maple_main_distribution.silver.shipments (
  shipment_id INT NOT NULL, customer_id INT, shipment_reference STRING,
  shipment_category STRING, status STRING, freight_charge DECIMAL(12,2),
  declared_packages INT, ship_date DATE, dispatched_at TIMESTAMP,
  recorded_at TIMESTAMP, note STRING, backup_note STRING, parent_shipment_id INT,
  carrier_id INT,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS maple_main_distribution.silver.shipment_packages (
  package_id INT NOT NULL, shipment_id INT, tracking_number STRING,
  weight_kg DECIMAL(12,2), promised_date DATE,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS maple_main_distribution.silver.tracking_events (
  tracking_event_id INT NOT NULL, package_id INT, scan_reference STRING,
  event_status STRING, scan_time TIMESTAMP, location_name STRING,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS maple_main_distribution.silver.hubs (
  hub_id INT NOT NULL, hub_name STRING, hub_code STRING, city STRING, state STRING,
  region STRING, hub_type STRING,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS maple_main_distribution.silver.customer_addresses (
  address_id INT NOT NULL, customer_id INT, address_type STRING, line1 STRING,
  line2 STRING, city STRING, state STRING, postal_code STRING, country_code STRING,
  is_primary BOOLEAN,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS maple_main_distribution.silver.shipment_destinations (
  shipment_id INT NOT NULL, origin_hub_id INT, delivery_address_id INT,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS maple_main_distribution.silver.vehicles (
  vehicle_id INT NOT NULL, carrier_id INT, fleet_number STRING, vehicle_type STRING,
  capacity_kg DECIMAL(10,2),
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS maple_main_distribution.silver.drivers (
  driver_id INT NOT NULL, carrier_id INT, first_name STRING, last_name STRING,
  hire_date DATE,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS maple_main_distribution.silver.delivery_attempts (
  attempt_id INT NOT NULL, package_id INT, driver_id INT, attempt_at TIMESTAMP,
  attempt_outcome STRING,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS maple_main_distribution.silver.carrier_rates (
  rate_id INT NOT NULL, carrier_id INT, weight_from_kg DECIMAL(8,2),
  weight_to_kg DECIMAL(8,2), base_charge DECIMAL(10,2), per_kg_charge DECIMAL(10,2),
  effective_date DATE,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS maple_main_distribution.silver.carrier_invoices (
  carrier_invoice_id INT NOT NULL, carrier_id INT, invoice_month DATE,
  invoice_number STRING, shipment_count INT, invoice_amount DECIMAL(12,2),
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS maple_main_distribution.silver.package_claims (
  claim_id INT NOT NULL, package_id INT, claim_date DATE, claim_type STRING,
  claim_amount DECIMAL(10,2), claim_status STRING,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS maple_main_distribution.silver.delivery_ratings (
  rating_id INT NOT NULL, shipment_id INT, rating INT, rating_comment STRING,
  rated_at TIMESTAMP,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS maple_main_distribution.silver.shipment_status_history (
  status_history_id INT NOT NULL, shipment_id INT, from_status STRING,
  to_status STRING, changed_at TIMESTAMP,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);
