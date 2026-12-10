-- Permian Ridge Energy: load the landing files into Bronze.
-- Upload the csv/, json/ and parquet/ folders to /Volumes/permian_ridge_energy/landing/source_data/
-- (or change the path prefix below to your landing location).
--
-- Tables are deliberately routed through different formats so you practise all three.
-- Every table exists in every format: swap the folder and FILEFORMAT to change it.
-- Columns are cast to STRING explicitly, so typed Parquet/JSON values land safely.
-- COPY INTO skips files it has already loaded ('force'='false'), so reruns are safe.

COPY INTO permian_ridge_energy.bronze.sites
FROM (
  SELECT
    CAST(site_id AS STRING) site_id, CAST(site_name AS STRING) site_name,
    CAST(site_code AS STRING) site_code, CAST(region AS STRING) region, op,
    source_updated_at, source_system, source_batch_id,
    current_timestamp() bronze_ingested_at, _metadata.file_path source_file
  FROM '/Volumes/permian_ridge_energy/landing/source_data/csv/sites'
)
FILEFORMAT = CSV FORMAT_OPTIONS ('header'='true') COPY_OPTIONS ('force'='false');

COPY INTO permian_ridge_energy.bronze.carriers
FROM (
  SELECT
    CAST(carrier_id AS STRING) carrier_id, CAST(carrier_name AS STRING) carrier_name,
    CAST(carrier_code AS STRING) carrier_code, CAST(active AS STRING) active, op,
    source_updated_at, source_system, source_batch_id,
    current_timestamp() bronze_ingested_at, _metadata.file_path source_file
  FROM '/Volumes/permian_ridge_energy/landing/source_data/json/carriers'
)
FILEFORMAT = JSON COPY_OPTIONS ('force'='false');

COPY INTO permian_ridge_energy.bronze.products
FROM (
  SELECT
    CAST(product_id AS STRING) product_id, CAST(product_name AS STRING) product_name,
    CAST(product_code AS STRING) product_code,
    CAST(price_per_unit AS STRING) price_per_unit, op, source_updated_at,
    source_system, source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/permian_ridge_energy/landing/source_data/parquet/products'
)
FILEFORMAT = PARQUET COPY_OPTIONS ('force'='false');

COPY INTO permian_ridge_energy.bronze.shipments
FROM (
  SELECT
    CAST(shipment_id AS STRING) shipment_id, CAST(site_id AS STRING) site_id,
    CAST(shipment_reference AS STRING) shipment_reference,
    CAST(shipment_type AS STRING) shipment_type, CAST(status AS STRING) status,
    CAST(shipment_value AS STRING) shipment_value,
    CAST(unit_count AS STRING) unit_count, CAST(ship_date AS STRING) ship_date,
    CAST(dispatched_at AS STRING) dispatched_at,
    CAST(recorded_at AS STRING) recorded_at, CAST(note AS STRING) note,
    CAST(backup_note AS STRING) backup_note,
    CAST(parent_shipment_id AS STRING) parent_shipment_id,
    CAST(carrier_id AS STRING) carrier_id, op, source_updated_at, source_system,
    source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/permian_ridge_energy/landing/source_data/csv/shipments'
)
FILEFORMAT = CSV FORMAT_OPTIONS ('header'='true') COPY_OPTIONS ('force'='false');

COPY INTO permian_ridge_energy.bronze.shipment_items
FROM (
  SELECT
    CAST(shipment_item_id AS STRING) shipment_item_id,
    CAST(shipment_id AS STRING) shipment_id, CAST(product_id AS STRING) product_id,
    CAST(quantity AS STRING) quantity, CAST(price_per_unit AS STRING) price_per_unit,
    op, source_updated_at, source_system, source_batch_id,
    current_timestamp() bronze_ingested_at, _metadata.file_path source_file
  FROM '/Volumes/permian_ridge_energy/landing/source_data/json/shipment_items'
)
FILEFORMAT = JSON COPY_OPTIONS ('force'='false');

COPY INTO permian_ridge_energy.bronze.site_details
FROM (
  SELECT
    CAST(site_id AS STRING) site_id, CAST(city AS STRING) city,
    CAST(state AS STRING) state, CAST(site_type AS STRING) site_type,
    CAST(storage_capacity_containers AS STRING) storage_capacity_containers,
    CAST(opened_date AS STRING) opened_date, op, source_updated_at, source_system,
    source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/permian_ridge_energy/landing/source_data/parquet/site_details'
)
FILEFORMAT = PARQUET COPY_OPTIONS ('force'='false');

COPY INTO permian_ridge_energy.bronze.customers
FROM (
  SELECT
    CAST(customer_id AS STRING) customer_id,
    CAST(customer_name AS STRING) customer_name, CAST(industry AS STRING) industry,
    CAST(city AS STRING) city, CAST(state AS STRING) state,
    CAST(credit_limit AS STRING) credit_limit,
    CAST(payment_terms_days AS STRING) payment_terms_days, op, source_updated_at,
    source_system, source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/permian_ridge_energy/landing/source_data/csv/customers'
)
FILEFORMAT = CSV FORMAT_OPTIONS ('header'='true') COPY_OPTIONS ('force'='false');

COPY INTO permian_ridge_energy.bronze.shipment_deliveries
FROM (
  SELECT
    CAST(delivery_id AS STRING) delivery_id, CAST(shipment_id AS STRING) shipment_id,
    CAST(customer_id AS STRING) customer_id,
    CAST(destination_site_id AS STRING) destination_site_id,
    CAST(delivered_at AS STRING) delivered_at, CAST(received_by AS STRING) received_by,
    CAST(delivery_condition AS STRING) delivery_condition, op, source_updated_at,
    source_system, source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/permian_ridge_energy/landing/source_data/json/shipment_deliveries'
)
FILEFORMAT = JSON COPY_OPTIONS ('force'='false');

COPY INTO permian_ridge_energy.bronze.vehicles
FROM (
  SELECT
    CAST(vehicle_id AS STRING) vehicle_id, CAST(carrier_id AS STRING) carrier_id,
    CAST(plate_number AS STRING) plate_number,
    CAST(vehicle_type AS STRING) vehicle_type,
    CAST(capacity_containers AS STRING) capacity_containers,
    CAST(model_year AS STRING) model_year, op, source_updated_at, source_system,
    source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/permian_ridge_energy/landing/source_data/parquet/vehicles'
)
FILEFORMAT = PARQUET COPY_OPTIONS ('force'='false');

COPY INTO permian_ridge_energy.bronze.drivers
FROM (
  SELECT
    CAST(driver_id AS STRING) driver_id, CAST(carrier_id AS STRING) carrier_id,
    CAST(first_name AS STRING) first_name, CAST(last_name AS STRING) last_name,
    CAST(license_class AS STRING) license_class,
    CAST(hazmat_endorsed AS STRING) hazmat_endorsed,
    CAST(hire_date AS STRING) hire_date, op, source_updated_at, source_system,
    source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/permian_ridge_energy/landing/source_data/csv/drivers'
)
FILEFORMAT = CSV FORMAT_OPTIONS ('header'='true') COPY_OPTIONS ('force'='false');

COPY INTO permian_ridge_energy.bronze.shipment_assignments
FROM (
  SELECT
    CAST(assignment_id AS STRING) assignment_id,
    CAST(shipment_id AS STRING) shipment_id, CAST(vehicle_id AS STRING) vehicle_id,
    CAST(driver_id AS STRING) driver_id, op, source_updated_at, source_system,
    source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/permian_ridge_energy/landing/source_data/json/shipment_assignments'
)
FILEFORMAT = JSON COPY_OPTIONS ('force'='false');

COPY INTO permian_ridge_energy.bronze.product_specs
FROM (
  SELECT
    CAST(product_id AS STRING) product_id, CAST(product_line AS STRING) product_line,
    CAST(grade AS STRING) grade, CAST(pack_size_litres AS STRING) pack_size_litres,
    CAST(hazmat_class AS STRING) hazmat_class, op, source_updated_at, source_system,
    source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/permian_ridge_energy/landing/source_data/parquet/product_specs'
)
FILEFORMAT = PARQUET COPY_OPTIONS ('force'='false');

COPY INTO permian_ridge_energy.bronze.product_price_history
FROM (
  SELECT
    CAST(price_id AS STRING) price_id, CAST(product_id AS STRING) product_id,
    CAST(effective_date AS STRING) effective_date,
    CAST(list_price_per_unit AS STRING) list_price_per_unit, op, source_updated_at,
    source_system, source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/permian_ridge_energy/landing/source_data/csv/product_price_history'
)
FILEFORMAT = CSV FORMAT_OPTIONS ('header'='true') COPY_OPTIONS ('force'='false');

COPY INTO permian_ridge_energy.bronze.site_inventory
FROM (
  SELECT
    CAST(site_inventory_id AS STRING) site_inventory_id,
    CAST(site_id AS STRING) site_id, CAST(product_id AS STRING) product_id,
    CAST(quantity_containers AS STRING) quantity_containers,
    CAST(snapshot_date AS STRING) snapshot_date, op, source_updated_at, source_system,
    source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/permian_ridge_energy/landing/source_data/json/site_inventory'
)
FILEFORMAT = JSON COPY_OPTIONS ('force'='false');

COPY INTO permian_ridge_energy.bronze.invoices
FROM (
  SELECT
    CAST(invoice_id AS STRING) invoice_id, CAST(shipment_id AS STRING) shipment_id,
    CAST(customer_id AS STRING) customer_id,
    CAST(invoice_number AS STRING) invoice_number,
    CAST(invoice_date AS STRING) invoice_date, CAST(due_date AS STRING) due_date,
    CAST(invoice_amount AS STRING) invoice_amount,
    CAST(invoice_status AS STRING) invoice_status, op, source_updated_at,
    source_system, source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/permian_ridge_energy/landing/source_data/parquet/invoices'
)
FILEFORMAT = PARQUET COPY_OPTIONS ('force'='false');

COPY INTO permian_ridge_energy.bronze.invoice_payments
FROM (
  SELECT
    CAST(payment_id AS STRING) payment_id, CAST(invoice_id AS STRING) invoice_id,
    CAST(payment_date AS STRING) payment_date, CAST(amount AS STRING) amount,
    CAST(payment_method AS STRING) payment_method, op, source_updated_at,
    source_system, source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/permian_ridge_energy/landing/source_data/csv/invoice_payments'
)
FILEFORMAT = CSV FORMAT_OPTIONS ('header'='true') COPY_OPTIONS ('force'='false');

COPY INTO permian_ridge_energy.bronze.safety_incidents
FROM (
  SELECT
    CAST(incident_id AS STRING) incident_id, CAST(site_id AS STRING) site_id,
    CAST(incident_date AS STRING) incident_date, CAST(category AS STRING) category,
    CAST(severity AS STRING) severity, CAST(lost_work_days AS STRING) lost_work_days,
    CAST(description AS STRING) description, op, source_updated_at, source_system,
    source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/permian_ridge_energy/landing/source_data/json/safety_incidents'
)
FILEFORMAT = JSON COPY_OPTIONS ('force'='false');

COPY INTO permian_ridge_energy.bronze.shipment_status_history
FROM (
  SELECT
    CAST(status_history_id AS STRING) status_history_id,
    CAST(shipment_id AS STRING) shipment_id, CAST(from_status AS STRING) from_status,
    CAST(to_status AS STRING) to_status, CAST(changed_at AS STRING) changed_at, op,
    source_updated_at, source_system, source_batch_id,
    current_timestamp() bronze_ingested_at, _metadata.file_path source_file
  FROM '/Volumes/permian_ridge_energy/landing/source_data/parquet/shipment_status_history'
)
FILEFORMAT = PARQUET COPY_OPTIONS ('force'='false');

-- Row counts after the initial load.
SELECT 'sites' table_name, count(*) row_count FROM permian_ridge_energy.bronze.sites
UNION ALL
SELECT 'carriers' table_name, count(*) row_count FROM permian_ridge_energy.bronze.carriers
UNION ALL
SELECT 'products' table_name, count(*) row_count FROM permian_ridge_energy.bronze.products
UNION ALL
SELECT 'shipments' table_name, count(*) row_count FROM permian_ridge_energy.bronze.shipments
UNION ALL
SELECT 'shipment_items' table_name, count(*) row_count FROM permian_ridge_energy.bronze.shipment_items
UNION ALL
SELECT 'site_details' table_name, count(*) row_count FROM permian_ridge_energy.bronze.site_details
UNION ALL
SELECT 'customers' table_name, count(*) row_count FROM permian_ridge_energy.bronze.customers
UNION ALL
SELECT 'shipment_deliveries' table_name, count(*) row_count FROM permian_ridge_energy.bronze.shipment_deliveries
UNION ALL
SELECT 'vehicles' table_name, count(*) row_count FROM permian_ridge_energy.bronze.vehicles
UNION ALL
SELECT 'drivers' table_name, count(*) row_count FROM permian_ridge_energy.bronze.drivers
UNION ALL
SELECT 'shipment_assignments' table_name, count(*) row_count FROM permian_ridge_energy.bronze.shipment_assignments
UNION ALL
SELECT 'product_specs' table_name, count(*) row_count FROM permian_ridge_energy.bronze.product_specs
UNION ALL
SELECT 'product_price_history' table_name, count(*) row_count FROM permian_ridge_energy.bronze.product_price_history
UNION ALL
SELECT 'site_inventory' table_name, count(*) row_count FROM permian_ridge_energy.bronze.site_inventory
UNION ALL
SELECT 'invoices' table_name, count(*) row_count FROM permian_ridge_energy.bronze.invoices
UNION ALL
SELECT 'invoice_payments' table_name, count(*) row_count FROM permian_ridge_energy.bronze.invoice_payments
UNION ALL
SELECT 'safety_incidents' table_name, count(*) row_count FROM permian_ridge_energy.bronze.safety_incidents
UNION ALL
SELECT 'shipment_status_history' table_name, count(*) row_count FROM permian_ridge_energy.bronze.shipment_status_history;
