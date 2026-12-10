-- Permian Ridge Energy: Bronze to Silver CDC merge. Safe to rerun.
--   I/U: insert or replace with the latest image per key
--   D  : keep the row with is_deleted = true (soft delete)
-- Only a newer source_updated_at replaces a Silver row, so replaying a batch changes nothing.
-- Timestamps without an offset are UTC.

CREATE OR REPLACE TEMP VIEW stg_sites AS
SELECT
  try_cast(site_id AS INT) AS site_id, nullif(trim(site_name), '') AS site_name,
  nullif(trim(site_code), '') AS site_code, nullif(trim(region), '') AS region,
  op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM permian_ridge_energy.bronze.sites
WHERE try_cast(site_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(site_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO permian_ridge_energy.silver.sites t USING stg_sites s ON t.site_id = s.site_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_carriers AS
SELECT
  try_cast(carrier_id AS INT) AS carrier_id,
  nullif(trim(carrier_name), '') AS carrier_name,
  nullif(trim(carrier_code), '') AS carrier_code,
  try_cast(active AS BOOLEAN) AS active, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM permian_ridge_energy.bronze.carriers
WHERE try_cast(carrier_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(carrier_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO permian_ridge_energy.silver.carriers t USING stg_carriers s ON t.carrier_id = s.carrier_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_products AS
SELECT
  try_cast(product_id AS INT) AS product_id,
  nullif(trim(product_name), '') AS product_name,
  nullif(trim(product_code), '') AS product_code,
  try_cast(price_per_unit AS DECIMAL(12,2)) AS price_per_unit, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM permian_ridge_energy.bronze.products
WHERE try_cast(product_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(product_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO permian_ridge_energy.silver.products t USING stg_products s ON t.product_id = s.product_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_shipments AS
SELECT
  try_cast(shipment_id AS INT) AS shipment_id, try_cast(site_id AS INT) AS site_id,
  nullif(trim(shipment_reference), '') AS shipment_reference,
  nullif(trim(shipment_type), '') AS shipment_type, nullif(trim(status), '') AS status,
  try_cast(shipment_value AS DECIMAL(12,2)) AS shipment_value,
  try_cast(unit_count AS INT) AS unit_count, try_cast(ship_date AS DATE) AS ship_date,
  try_cast(dispatched_at AS TIMESTAMP) AS dispatched_at,
  try_cast(recorded_at AS TIMESTAMP) AS recorded_at, nullif(trim(note), '') AS note,
  nullif(trim(backup_note), '') AS backup_note,
  try_cast(parent_shipment_id AS INT) AS parent_shipment_id,
  try_cast(carrier_id AS INT) AS carrier_id, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM permian_ridge_energy.bronze.shipments
WHERE try_cast(shipment_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(shipment_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO permian_ridge_energy.silver.shipments t USING stg_shipments s ON t.shipment_id = s.shipment_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_shipment_items AS
SELECT
  try_cast(shipment_item_id AS INT) AS shipment_item_id,
  try_cast(shipment_id AS INT) AS shipment_id,
  try_cast(product_id AS INT) AS product_id, try_cast(quantity AS INT) AS quantity,
  try_cast(price_per_unit AS DECIMAL(12,2)) AS price_per_unit, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM permian_ridge_energy.bronze.shipment_items
WHERE try_cast(shipment_item_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(shipment_item_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO permian_ridge_energy.silver.shipment_items t USING stg_shipment_items s ON t.shipment_item_id = s.shipment_item_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_site_details AS
SELECT
  try_cast(site_id AS INT) AS site_id, nullif(trim(city), '') AS city,
  nullif(trim(state), '') AS state, nullif(trim(site_type), '') AS site_type,
  try_cast(storage_capacity_containers AS INT) AS storage_capacity_containers,
  try_cast(opened_date AS DATE) AS opened_date, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM permian_ridge_energy.bronze.site_details
WHERE try_cast(site_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(site_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO permian_ridge_energy.silver.site_details t USING stg_site_details s ON t.site_id = s.site_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_customers AS
SELECT
  try_cast(customer_id AS INT) AS customer_id,
  nullif(trim(customer_name), '') AS customer_name,
  nullif(trim(industry), '') AS industry, nullif(trim(city), '') AS city,
  nullif(trim(state), '') AS state,
  try_cast(credit_limit AS DECIMAL(12,2)) AS credit_limit,
  try_cast(payment_terms_days AS INT) AS payment_terms_days, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM permian_ridge_energy.bronze.customers
WHERE try_cast(customer_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(customer_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO permian_ridge_energy.silver.customers t USING stg_customers s ON t.customer_id = s.customer_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_shipment_deliveries AS
SELECT
  try_cast(delivery_id AS INT) AS delivery_id,
  try_cast(shipment_id AS INT) AS shipment_id,
  try_cast(customer_id AS INT) AS customer_id,
  try_cast(destination_site_id AS INT) AS destination_site_id,
  try_cast(delivered_at AS TIMESTAMP) AS delivered_at,
  nullif(trim(received_by), '') AS received_by,
  nullif(trim(delivery_condition), '') AS delivery_condition, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM permian_ridge_energy.bronze.shipment_deliveries
WHERE try_cast(delivery_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(delivery_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO permian_ridge_energy.silver.shipment_deliveries t USING stg_shipment_deliveries s ON t.delivery_id = s.delivery_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_vehicles AS
SELECT
  try_cast(vehicle_id AS INT) AS vehicle_id, try_cast(carrier_id AS INT) AS carrier_id,
  nullif(trim(plate_number), '') AS plate_number,
  nullif(trim(vehicle_type), '') AS vehicle_type,
  try_cast(capacity_containers AS INT) AS capacity_containers,
  try_cast(model_year AS INT) AS model_year, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM permian_ridge_energy.bronze.vehicles
WHERE try_cast(vehicle_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(vehicle_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO permian_ridge_energy.silver.vehicles t USING stg_vehicles s ON t.vehicle_id = s.vehicle_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_drivers AS
SELECT
  try_cast(driver_id AS INT) AS driver_id, try_cast(carrier_id AS INT) AS carrier_id,
  nullif(trim(first_name), '') AS first_name, nullif(trim(last_name), '') AS last_name,
  nullif(trim(license_class), '') AS license_class,
  try_cast(hazmat_endorsed AS BOOLEAN) AS hazmat_endorsed,
  try_cast(hire_date AS DATE) AS hire_date, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM permian_ridge_energy.bronze.drivers
WHERE try_cast(driver_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(driver_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO permian_ridge_energy.silver.drivers t USING stg_drivers s ON t.driver_id = s.driver_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_shipment_assignments AS
SELECT
  try_cast(assignment_id AS INT) AS assignment_id,
  try_cast(shipment_id AS INT) AS shipment_id,
  try_cast(vehicle_id AS INT) AS vehicle_id, try_cast(driver_id AS INT) AS driver_id,
  op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM permian_ridge_energy.bronze.shipment_assignments
WHERE try_cast(assignment_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(assignment_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO permian_ridge_energy.silver.shipment_assignments t USING stg_shipment_assignments s ON t.assignment_id = s.assignment_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_product_specs AS
SELECT
  try_cast(product_id AS INT) AS product_id,
  nullif(trim(product_line), '') AS product_line, nullif(trim(grade), '') AS grade,
  try_cast(pack_size_litres AS DECIMAL(8,2)) AS pack_size_litres,
  nullif(trim(hazmat_class), '') AS hazmat_class, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM permian_ridge_energy.bronze.product_specs
WHERE try_cast(product_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(product_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO permian_ridge_energy.silver.product_specs t USING stg_product_specs s ON t.product_id = s.product_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_product_price_history AS
SELECT
  try_cast(price_id AS INT) AS price_id, try_cast(product_id AS INT) AS product_id,
  try_cast(effective_date AS DATE) AS effective_date,
  try_cast(list_price_per_unit AS DECIMAL(12,2)) AS list_price_per_unit,
  op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM permian_ridge_energy.bronze.product_price_history
WHERE try_cast(price_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(price_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO permian_ridge_energy.silver.product_price_history t USING stg_product_price_history s ON t.price_id = s.price_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_site_inventory AS
SELECT
  try_cast(site_inventory_id AS INT) AS site_inventory_id,
  try_cast(site_id AS INT) AS site_id, try_cast(product_id AS INT) AS product_id,
  try_cast(quantity_containers AS INT) AS quantity_containers,
  try_cast(snapshot_date AS DATE) AS snapshot_date, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM permian_ridge_energy.bronze.site_inventory
WHERE try_cast(site_inventory_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(site_inventory_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO permian_ridge_energy.silver.site_inventory t USING stg_site_inventory s ON t.site_inventory_id = s.site_inventory_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_invoices AS
SELECT
  try_cast(invoice_id AS INT) AS invoice_id,
  try_cast(shipment_id AS INT) AS shipment_id,
  try_cast(customer_id AS INT) AS customer_id,
  nullif(trim(invoice_number), '') AS invoice_number,
  try_cast(invoice_date AS DATE) AS invoice_date,
  try_cast(due_date AS DATE) AS due_date,
  try_cast(invoice_amount AS DECIMAL(12,2)) AS invoice_amount,
  nullif(trim(invoice_status), '') AS invoice_status, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM permian_ridge_energy.bronze.invoices
WHERE try_cast(invoice_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(invoice_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO permian_ridge_energy.silver.invoices t USING stg_invoices s ON t.invoice_id = s.invoice_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_invoice_payments AS
SELECT
  try_cast(payment_id AS INT) AS payment_id, try_cast(invoice_id AS INT) AS invoice_id,
  try_cast(payment_date AS DATE) AS payment_date,
  try_cast(amount AS DECIMAL(12,2)) AS amount,
  nullif(trim(payment_method), '') AS payment_method, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM permian_ridge_energy.bronze.invoice_payments
WHERE try_cast(payment_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(payment_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO permian_ridge_energy.silver.invoice_payments t USING stg_invoice_payments s ON t.payment_id = s.payment_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_safety_incidents AS
SELECT
  try_cast(incident_id AS INT) AS incident_id, try_cast(site_id AS INT) AS site_id,
  try_cast(incident_date AS DATE) AS incident_date,
  nullif(trim(category), '') AS category, nullif(trim(severity), '') AS severity,
  try_cast(lost_work_days AS INT) AS lost_work_days,
  nullif(trim(description), '') AS description, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM permian_ridge_energy.bronze.safety_incidents
WHERE try_cast(incident_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(incident_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO permian_ridge_energy.silver.safety_incidents t USING stg_safety_incidents s ON t.incident_id = s.incident_id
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
FROM permian_ridge_energy.bronze.shipment_status_history
WHERE try_cast(status_history_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(status_history_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO permian_ridge_energy.silver.shipment_status_history t USING stg_shipment_status_history s ON t.status_history_id = s.status_history_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;
