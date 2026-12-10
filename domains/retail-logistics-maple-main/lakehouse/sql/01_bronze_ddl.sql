-- Maple & Main Distribution: Bronze tables (Databricks / Spark SQL).
-- Replace `maple_main_distribution` if you use another catalog.
CREATE CATALOG IF NOT EXISTS maple_main_distribution;
CREATE SCHEMA IF NOT EXISTS maple_main_distribution.landing;
CREATE VOLUME IF NOT EXISTS maple_main_distribution.landing.source_data;
CREATE SCHEMA IF NOT EXISTS maple_main_distribution.bronze;

-- Bronze keeps every source value as a string, plus the CDC envelope and load metadata.
-- Typing and validation happen in Silver.

CREATE TABLE IF NOT EXISTS maple_main_distribution.bronze.customers (
  customer_id STRING, customer_name STRING, customer_code STRING, region STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS maple_main_distribution.bronze.carriers (
  carrier_id STRING, carrier_name STRING, carrier_code STRING, service_level STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS maple_main_distribution.bronze.shipments (
  shipment_id STRING, customer_id STRING, shipment_reference STRING,
  shipment_category STRING, status STRING, freight_charge STRING,
  declared_packages STRING, ship_date STRING, dispatched_at STRING, recorded_at STRING,
  note STRING, backup_note STRING, parent_shipment_id STRING, carrier_id STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS maple_main_distribution.bronze.shipment_packages (
  package_id STRING, shipment_id STRING, tracking_number STRING, weight_kg STRING,
  promised_date STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS maple_main_distribution.bronze.tracking_events (
  tracking_event_id STRING, package_id STRING, scan_reference STRING,
  event_status STRING, scan_time STRING, location_name STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS maple_main_distribution.bronze.hubs (
  hub_id STRING, hub_name STRING, hub_code STRING, city STRING, state STRING,
  region STRING, hub_type STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS maple_main_distribution.bronze.customer_addresses (
  address_id STRING, customer_id STRING, address_type STRING, line1 STRING,
  line2 STRING, city STRING, state STRING, postal_code STRING, country_code STRING,
  is_primary STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS maple_main_distribution.bronze.shipment_destinations (
  shipment_id STRING, origin_hub_id STRING, delivery_address_id STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS maple_main_distribution.bronze.vehicles (
  vehicle_id STRING, carrier_id STRING, fleet_number STRING, vehicle_type STRING,
  capacity_kg STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS maple_main_distribution.bronze.drivers (
  driver_id STRING, carrier_id STRING, first_name STRING, last_name STRING,
  hire_date STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS maple_main_distribution.bronze.delivery_attempts (
  attempt_id STRING, package_id STRING, driver_id STRING, attempt_at STRING,
  attempt_outcome STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS maple_main_distribution.bronze.carrier_rates (
  rate_id STRING, carrier_id STRING, weight_from_kg STRING, weight_to_kg STRING,
  base_charge STRING, per_kg_charge STRING, effective_date STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS maple_main_distribution.bronze.carrier_invoices (
  carrier_invoice_id STRING, carrier_id STRING, invoice_month STRING,
  invoice_number STRING, shipment_count STRING, invoice_amount STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS maple_main_distribution.bronze.package_claims (
  claim_id STRING, package_id STRING, claim_date STRING, claim_type STRING,
  claim_amount STRING, claim_status STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS maple_main_distribution.bronze.delivery_ratings (
  rating_id STRING, shipment_id STRING, rating STRING, rating_comment STRING,
  rated_at STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS maple_main_distribution.bronze.shipment_status_history (
  status_history_id STRING, shipment_id STRING, from_status STRING, to_status STRING,
  changed_at STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;
