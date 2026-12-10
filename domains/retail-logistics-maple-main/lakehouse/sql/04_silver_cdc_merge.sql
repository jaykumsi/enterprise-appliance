-- Maple & Main Distribution: Bronze to Silver CDC merge. Safe to rerun.
--   I/U: insert or replace with the latest image per key
--   D  : keep the row with is_deleted = true (soft delete)
-- Only a newer source_updated_at replaces a Silver row, so replaying a batch changes nothing.
-- Timestamps without an offset are UTC.

CREATE OR REPLACE TEMP VIEW stg_customers AS
SELECT
  try_cast(customer_id AS INT) AS customer_id,
  nullif(trim(customer_name), '') AS customer_name,
  nullif(trim(customer_code), '') AS customer_code, nullif(trim(region), '') AS region,
  op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM maple_main_distribution.bronze.customers
WHERE try_cast(customer_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(customer_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO maple_main_distribution.silver.customers t USING stg_customers s ON t.customer_id = s.customer_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_carriers AS
SELECT
  try_cast(carrier_id AS INT) AS carrier_id,
  nullif(trim(carrier_name), '') AS carrier_name,
  nullif(trim(carrier_code), '') AS carrier_code,
  nullif(trim(service_level), '') AS service_level, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM maple_main_distribution.bronze.carriers
WHERE try_cast(carrier_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(carrier_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO maple_main_distribution.silver.carriers t USING stg_carriers s ON t.carrier_id = s.carrier_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_shipments AS
SELECT
  try_cast(shipment_id AS INT) AS shipment_id,
  try_cast(customer_id AS INT) AS customer_id,
  nullif(trim(shipment_reference), '') AS shipment_reference,
  nullif(trim(shipment_category), '') AS shipment_category,
  nullif(trim(status), '') AS status,
  try_cast(freight_charge AS DECIMAL(12,2)) AS freight_charge,
  try_cast(declared_packages AS INT) AS declared_packages,
  try_cast(ship_date AS DATE) AS ship_date,
  try_cast(dispatched_at AS TIMESTAMP) AS dispatched_at,
  try_cast(recorded_at AS TIMESTAMP) AS recorded_at, nullif(trim(note), '') AS note,
  nullif(trim(backup_note), '') AS backup_note,
  try_cast(parent_shipment_id AS INT) AS parent_shipment_id,
  try_cast(carrier_id AS INT) AS carrier_id, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM maple_main_distribution.bronze.shipments
WHERE try_cast(shipment_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(shipment_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO maple_main_distribution.silver.shipments t USING stg_shipments s ON t.shipment_id = s.shipment_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_shipment_packages AS
SELECT
  try_cast(package_id AS INT) AS package_id,
  try_cast(shipment_id AS INT) AS shipment_id,
  nullif(trim(tracking_number), '') AS tracking_number,
  try_cast(weight_kg AS DECIMAL(12,2)) AS weight_kg,
  try_cast(promised_date AS DATE) AS promised_date, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM maple_main_distribution.bronze.shipment_packages
WHERE try_cast(package_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(package_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO maple_main_distribution.silver.shipment_packages t USING stg_shipment_packages s ON t.package_id = s.package_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_tracking_events AS
SELECT
  try_cast(tracking_event_id AS INT) AS tracking_event_id,
  try_cast(package_id AS INT) AS package_id,
  nullif(trim(scan_reference), '') AS scan_reference,
  nullif(trim(event_status), '') AS event_status,
  try_cast(scan_time AS TIMESTAMP) AS scan_time,
  nullif(trim(location_name), '') AS location_name, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM maple_main_distribution.bronze.tracking_events
WHERE try_cast(tracking_event_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(tracking_event_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO maple_main_distribution.silver.tracking_events t USING stg_tracking_events s ON t.tracking_event_id = s.tracking_event_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_hubs AS
SELECT
  try_cast(hub_id AS INT) AS hub_id, nullif(trim(hub_name), '') AS hub_name,
  nullif(trim(hub_code), '') AS hub_code, nullif(trim(city), '') AS city,
  nullif(trim(state), '') AS state, nullif(trim(region), '') AS region,
  nullif(trim(hub_type), '') AS hub_type, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM maple_main_distribution.bronze.hubs
WHERE try_cast(hub_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(hub_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO maple_main_distribution.silver.hubs t USING stg_hubs s ON t.hub_id = s.hub_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_customer_addresses AS
SELECT
  try_cast(address_id AS INT) AS address_id,
  try_cast(customer_id AS INT) AS customer_id,
  nullif(trim(address_type), '') AS address_type, nullif(trim(line1), '') AS line1,
  nullif(trim(line2), '') AS line2, nullif(trim(city), '') AS city,
  nullif(trim(state), '') AS state, nullif(trim(postal_code), '') AS postal_code,
  nullif(trim(country_code), '') AS country_code,
  try_cast(is_primary AS BOOLEAN) AS is_primary, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM maple_main_distribution.bronze.customer_addresses
WHERE try_cast(address_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(address_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO maple_main_distribution.silver.customer_addresses t USING stg_customer_addresses s ON t.address_id = s.address_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_shipment_destinations AS
SELECT
  try_cast(shipment_id AS INT) AS shipment_id,
  try_cast(origin_hub_id AS INT) AS origin_hub_id,
  try_cast(delivery_address_id AS INT) AS delivery_address_id, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM maple_main_distribution.bronze.shipment_destinations
WHERE try_cast(shipment_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(shipment_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO maple_main_distribution.silver.shipment_destinations t USING stg_shipment_destinations s ON t.shipment_id = s.shipment_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_vehicles AS
SELECT
  try_cast(vehicle_id AS INT) AS vehicle_id, try_cast(carrier_id AS INT) AS carrier_id,
  nullif(trim(fleet_number), '') AS fleet_number,
  nullif(trim(vehicle_type), '') AS vehicle_type,
  try_cast(capacity_kg AS DECIMAL(10,2)) AS capacity_kg, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM maple_main_distribution.bronze.vehicles
WHERE try_cast(vehicle_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(vehicle_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO maple_main_distribution.silver.vehicles t USING stg_vehicles s ON t.vehicle_id = s.vehicle_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_drivers AS
SELECT
  try_cast(driver_id AS INT) AS driver_id, try_cast(carrier_id AS INT) AS carrier_id,
  nullif(trim(first_name), '') AS first_name, nullif(trim(last_name), '') AS last_name,
  try_cast(hire_date AS DATE) AS hire_date, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM maple_main_distribution.bronze.drivers
WHERE try_cast(driver_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(driver_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO maple_main_distribution.silver.drivers t USING stg_drivers s ON t.driver_id = s.driver_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_delivery_attempts AS
SELECT
  try_cast(attempt_id AS INT) AS attempt_id, try_cast(package_id AS INT) AS package_id,
  try_cast(driver_id AS INT) AS driver_id,
  try_cast(attempt_at AS TIMESTAMP) AS attempt_at,
  nullif(trim(attempt_outcome), '') AS attempt_outcome, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM maple_main_distribution.bronze.delivery_attempts
WHERE try_cast(attempt_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(attempt_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO maple_main_distribution.silver.delivery_attempts t USING stg_delivery_attempts s ON t.attempt_id = s.attempt_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_carrier_rates AS
SELECT
  try_cast(rate_id AS INT) AS rate_id, try_cast(carrier_id AS INT) AS carrier_id,
  try_cast(weight_from_kg AS DECIMAL(8,2)) AS weight_from_kg,
  try_cast(weight_to_kg AS DECIMAL(8,2)) AS weight_to_kg,
  try_cast(base_charge AS DECIMAL(10,2)) AS base_charge,
  try_cast(per_kg_charge AS DECIMAL(10,2)) AS per_kg_charge,
  try_cast(effective_date AS DATE) AS effective_date, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM maple_main_distribution.bronze.carrier_rates
WHERE try_cast(rate_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(rate_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO maple_main_distribution.silver.carrier_rates t USING stg_carrier_rates s ON t.rate_id = s.rate_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_carrier_invoices AS
SELECT
  try_cast(carrier_invoice_id AS INT) AS carrier_invoice_id,
  try_cast(carrier_id AS INT) AS carrier_id,
  try_cast(invoice_month AS DATE) AS invoice_month,
  nullif(trim(invoice_number), '') AS invoice_number,
  try_cast(shipment_count AS INT) AS shipment_count,
  try_cast(invoice_amount AS DECIMAL(12,2)) AS invoice_amount, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM maple_main_distribution.bronze.carrier_invoices
WHERE try_cast(carrier_invoice_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(carrier_invoice_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO maple_main_distribution.silver.carrier_invoices t USING stg_carrier_invoices s ON t.carrier_invoice_id = s.carrier_invoice_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_package_claims AS
SELECT
  try_cast(claim_id AS INT) AS claim_id, try_cast(package_id AS INT) AS package_id,
  try_cast(claim_date AS DATE) AS claim_date,
  nullif(trim(claim_type), '') AS claim_type,
  try_cast(claim_amount AS DECIMAL(10,2)) AS claim_amount,
  nullif(trim(claim_status), '') AS claim_status, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM maple_main_distribution.bronze.package_claims
WHERE try_cast(claim_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(claim_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO maple_main_distribution.silver.package_claims t USING stg_package_claims s ON t.claim_id = s.claim_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_delivery_ratings AS
SELECT
  try_cast(rating_id AS INT) AS rating_id, try_cast(shipment_id AS INT) AS shipment_id,
  try_cast(rating AS INT) AS rating,
  nullif(trim(rating_comment), '') AS rating_comment,
  try_cast(rated_at AS TIMESTAMP) AS rated_at, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM maple_main_distribution.bronze.delivery_ratings
WHERE try_cast(rating_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(rating_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO maple_main_distribution.silver.delivery_ratings t USING stg_delivery_ratings s ON t.rating_id = s.rating_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_shipment_status_history AS
SELECT
  try_cast(status_history_id AS INT) AS status_history_id,
  try_cast(shipment_id AS INT) AS shipment_id,
  nullif(trim(from_status), '') AS from_status,
  nullif(trim(to_status), '') AS to_status,
  try_cast(changed_at AS TIMESTAMP) AS changed_at, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM maple_main_distribution.bronze.shipment_status_history
WHERE try_cast(status_history_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(status_history_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO maple_main_distribution.silver.shipment_status_history t USING stg_shipment_status_history s ON t.status_history_id = s.status_history_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;
