-- Maple & Main Distribution: load the landing files into Bronze.
-- Upload the csv/, json/ and parquet/ folders to /Volumes/maple_main_distribution/landing/source_data/
-- (or change the path prefix below to your landing location).
--
-- Tables are deliberately routed through different formats so you practise all three.
-- Every table exists in every format: swap the folder and FILEFORMAT to change it.
-- Columns are cast to STRING explicitly, so typed Parquet/JSON values land safely.
-- COPY INTO skips files it has already loaded ('force'='false'), so reruns are safe.

COPY INTO maple_main_distribution.bronze.customers
FROM (
  SELECT
    CAST(customer_id AS STRING) customer_id,
    CAST(customer_name AS STRING) customer_name,
    CAST(customer_code AS STRING) customer_code, CAST(region AS STRING) region, op,
    source_updated_at, source_system, source_batch_id,
    current_timestamp() bronze_ingested_at, _metadata.file_path source_file
  FROM '/Volumes/maple_main_distribution/landing/source_data/csv/customers'
)
FILEFORMAT = CSV FORMAT_OPTIONS ('header'='true') COPY_OPTIONS ('force'='false');

COPY INTO maple_main_distribution.bronze.carriers
FROM (
  SELECT
    CAST(carrier_id AS STRING) carrier_id, CAST(carrier_name AS STRING) carrier_name,
    CAST(carrier_code AS STRING) carrier_code,
    CAST(service_level AS STRING) service_level, op, source_updated_at, source_system,
    source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/maple_main_distribution/landing/source_data/json/carriers'
)
FILEFORMAT = JSON COPY_OPTIONS ('force'='false');

COPY INTO maple_main_distribution.bronze.shipments
FROM (
  SELECT
    CAST(shipment_id AS STRING) shipment_id, CAST(customer_id AS STRING) customer_id,
    CAST(shipment_reference AS STRING) shipment_reference,
    CAST(shipment_category AS STRING) shipment_category, CAST(status AS STRING) status,
    CAST(freight_charge AS STRING) freight_charge,
    CAST(declared_packages AS STRING) declared_packages,
    CAST(ship_date AS STRING) ship_date, CAST(dispatched_at AS STRING) dispatched_at,
    CAST(recorded_at AS STRING) recorded_at, CAST(note AS STRING) note,
    CAST(backup_note AS STRING) backup_note,
    CAST(parent_shipment_id AS STRING) parent_shipment_id,
    CAST(carrier_id AS STRING) carrier_id, op, source_updated_at, source_system,
    source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/maple_main_distribution/landing/source_data/parquet/shipments'
)
FILEFORMAT = PARQUET COPY_OPTIONS ('force'='false');

COPY INTO maple_main_distribution.bronze.shipment_packages
FROM (
  SELECT
    CAST(package_id AS STRING) package_id, CAST(shipment_id AS STRING) shipment_id,
    CAST(tracking_number AS STRING) tracking_number,
    CAST(weight_kg AS STRING) weight_kg, CAST(promised_date AS STRING) promised_date,
    op, source_updated_at, source_system, source_batch_id,
    current_timestamp() bronze_ingested_at, _metadata.file_path source_file
  FROM '/Volumes/maple_main_distribution/landing/source_data/csv/shipment_packages'
)
FILEFORMAT = CSV FORMAT_OPTIONS ('header'='true') COPY_OPTIONS ('force'='false');

COPY INTO maple_main_distribution.bronze.tracking_events
FROM (
  SELECT
    CAST(tracking_event_id AS STRING) tracking_event_id,
    CAST(package_id AS STRING) package_id,
    CAST(scan_reference AS STRING) scan_reference,
    CAST(event_status AS STRING) event_status, CAST(scan_time AS STRING) scan_time,
    CAST(location_name AS STRING) location_name, op, source_updated_at, source_system,
    source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/maple_main_distribution/landing/source_data/json/tracking_events'
)
FILEFORMAT = JSON COPY_OPTIONS ('force'='false');

COPY INTO maple_main_distribution.bronze.hubs
FROM (
  SELECT
    CAST(hub_id AS STRING) hub_id, CAST(hub_name AS STRING) hub_name,
    CAST(hub_code AS STRING) hub_code, CAST(city AS STRING) city,
    CAST(state AS STRING) state, CAST(region AS STRING) region,
    CAST(hub_type AS STRING) hub_type, op, source_updated_at, source_system,
    source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/maple_main_distribution/landing/source_data/parquet/hubs'
)
FILEFORMAT = PARQUET COPY_OPTIONS ('force'='false');

COPY INTO maple_main_distribution.bronze.customer_addresses
FROM (
  SELECT
    CAST(address_id AS STRING) address_id, CAST(customer_id AS STRING) customer_id,
    CAST(address_type AS STRING) address_type, CAST(line1 AS STRING) line1,
    CAST(line2 AS STRING) line2, CAST(city AS STRING) city,
    CAST(state AS STRING) state, CAST(postal_code AS STRING) postal_code,
    CAST(country_code AS STRING) country_code, CAST(is_primary AS STRING) is_primary,
    op, source_updated_at, source_system, source_batch_id,
    current_timestamp() bronze_ingested_at, _metadata.file_path source_file
  FROM '/Volumes/maple_main_distribution/landing/source_data/csv/customer_addresses'
)
FILEFORMAT = CSV FORMAT_OPTIONS ('header'='true') COPY_OPTIONS ('force'='false');

COPY INTO maple_main_distribution.bronze.shipment_destinations
FROM (
  SELECT
    CAST(shipment_id AS STRING) shipment_id,
    CAST(origin_hub_id AS STRING) origin_hub_id,
    CAST(delivery_address_id AS STRING) delivery_address_id, op, source_updated_at,
    source_system, source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/maple_main_distribution/landing/source_data/json/shipment_destinations'
)
FILEFORMAT = JSON COPY_OPTIONS ('force'='false');

COPY INTO maple_main_distribution.bronze.vehicles
FROM (
  SELECT
    CAST(vehicle_id AS STRING) vehicle_id, CAST(carrier_id AS STRING) carrier_id,
    CAST(fleet_number AS STRING) fleet_number,
    CAST(vehicle_type AS STRING) vehicle_type, CAST(capacity_kg AS STRING) capacity_kg,
    op, source_updated_at, source_system, source_batch_id,
    current_timestamp() bronze_ingested_at, _metadata.file_path source_file
  FROM '/Volumes/maple_main_distribution/landing/source_data/parquet/vehicles'
)
FILEFORMAT = PARQUET COPY_OPTIONS ('force'='false');

COPY INTO maple_main_distribution.bronze.drivers
FROM (
  SELECT
    CAST(driver_id AS STRING) driver_id, CAST(carrier_id AS STRING) carrier_id,
    CAST(first_name AS STRING) first_name, CAST(last_name AS STRING) last_name,
    CAST(hire_date AS STRING) hire_date, op, source_updated_at, source_system,
    source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/maple_main_distribution/landing/source_data/csv/drivers'
)
FILEFORMAT = CSV FORMAT_OPTIONS ('header'='true') COPY_OPTIONS ('force'='false');

COPY INTO maple_main_distribution.bronze.delivery_attempts
FROM (
  SELECT
    CAST(attempt_id AS STRING) attempt_id, CAST(package_id AS STRING) package_id,
    CAST(driver_id AS STRING) driver_id, CAST(attempt_at AS STRING) attempt_at,
    CAST(attempt_outcome AS STRING) attempt_outcome, op, source_updated_at,
    source_system, source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/maple_main_distribution/landing/source_data/json/delivery_attempts'
)
FILEFORMAT = JSON COPY_OPTIONS ('force'='false');

COPY INTO maple_main_distribution.bronze.carrier_rates
FROM (
  SELECT
    CAST(rate_id AS STRING) rate_id, CAST(carrier_id AS STRING) carrier_id,
    CAST(weight_from_kg AS STRING) weight_from_kg,
    CAST(weight_to_kg AS STRING) weight_to_kg, CAST(base_charge AS STRING) base_charge,
    CAST(per_kg_charge AS STRING) per_kg_charge,
    CAST(effective_date AS STRING) effective_date, op, source_updated_at,
    source_system, source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/maple_main_distribution/landing/source_data/parquet/carrier_rates'
)
FILEFORMAT = PARQUET COPY_OPTIONS ('force'='false');

COPY INTO maple_main_distribution.bronze.carrier_invoices
FROM (
  SELECT
    CAST(carrier_invoice_id AS STRING) carrier_invoice_id,
    CAST(carrier_id AS STRING) carrier_id, CAST(invoice_month AS STRING) invoice_month,
    CAST(invoice_number AS STRING) invoice_number,
    CAST(shipment_count AS STRING) shipment_count,
    CAST(invoice_amount AS STRING) invoice_amount, op, source_updated_at,
    source_system, source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/maple_main_distribution/landing/source_data/csv/carrier_invoices'
)
FILEFORMAT = CSV FORMAT_OPTIONS ('header'='true') COPY_OPTIONS ('force'='false');

COPY INTO maple_main_distribution.bronze.package_claims
FROM (
  SELECT
    CAST(claim_id AS STRING) claim_id, CAST(package_id AS STRING) package_id,
    CAST(claim_date AS STRING) claim_date, CAST(claim_type AS STRING) claim_type,
    CAST(claim_amount AS STRING) claim_amount,
    CAST(claim_status AS STRING) claim_status, op, source_updated_at, source_system,
    source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/maple_main_distribution/landing/source_data/json/package_claims'
)
FILEFORMAT = JSON COPY_OPTIONS ('force'='false');

COPY INTO maple_main_distribution.bronze.delivery_ratings
FROM (
  SELECT
    CAST(rating_id AS STRING) rating_id, CAST(shipment_id AS STRING) shipment_id,
    CAST(rating AS STRING) rating, CAST(rating_comment AS STRING) rating_comment,
    CAST(rated_at AS STRING) rated_at, op, source_updated_at, source_system,
    source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/maple_main_distribution/landing/source_data/parquet/delivery_ratings'
)
FILEFORMAT = PARQUET COPY_OPTIONS ('force'='false');

COPY INTO maple_main_distribution.bronze.shipment_status_history
FROM (
  SELECT
    CAST(status_history_id AS STRING) status_history_id,
    CAST(shipment_id AS STRING) shipment_id, CAST(from_status AS STRING) from_status,
    CAST(to_status AS STRING) to_status, CAST(changed_at AS STRING) changed_at, op,
    source_updated_at, source_system, source_batch_id,
    current_timestamp() bronze_ingested_at, _metadata.file_path source_file
  FROM '/Volumes/maple_main_distribution/landing/source_data/csv/shipment_status_history'
)
FILEFORMAT = CSV FORMAT_OPTIONS ('header'='true') COPY_OPTIONS ('force'='false');

-- Row counts after the initial load.
SELECT 'customers' table_name, count(*) row_count FROM maple_main_distribution.bronze.customers
UNION ALL
SELECT 'carriers' table_name, count(*) row_count FROM maple_main_distribution.bronze.carriers
UNION ALL
SELECT 'shipments' table_name, count(*) row_count FROM maple_main_distribution.bronze.shipments
UNION ALL
SELECT 'shipment_packages' table_name, count(*) row_count FROM maple_main_distribution.bronze.shipment_packages
UNION ALL
SELECT 'tracking_events' table_name, count(*) row_count FROM maple_main_distribution.bronze.tracking_events
UNION ALL
SELECT 'hubs' table_name, count(*) row_count FROM maple_main_distribution.bronze.hubs
UNION ALL
SELECT 'customer_addresses' table_name, count(*) row_count FROM maple_main_distribution.bronze.customer_addresses
UNION ALL
SELECT 'shipment_destinations' table_name, count(*) row_count FROM maple_main_distribution.bronze.shipment_destinations
UNION ALL
SELECT 'vehicles' table_name, count(*) row_count FROM maple_main_distribution.bronze.vehicles
UNION ALL
SELECT 'drivers' table_name, count(*) row_count FROM maple_main_distribution.bronze.drivers
UNION ALL
SELECT 'delivery_attempts' table_name, count(*) row_count FROM maple_main_distribution.bronze.delivery_attempts
UNION ALL
SELECT 'carrier_rates' table_name, count(*) row_count FROM maple_main_distribution.bronze.carrier_rates
UNION ALL
SELECT 'carrier_invoices' table_name, count(*) row_count FROM maple_main_distribution.bronze.carrier_invoices
UNION ALL
SELECT 'package_claims' table_name, count(*) row_count FROM maple_main_distribution.bronze.package_claims
UNION ALL
SELECT 'delivery_ratings' table_name, count(*) row_count FROM maple_main_distribution.bronze.delivery_ratings
UNION ALL
SELECT 'shipment_status_history' table_name, count(*) row_count FROM maple_main_distribution.bronze.shipment_status_history;
