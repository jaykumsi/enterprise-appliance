-- Novacrest Pharmaceuticals: load the landing files into Bronze.
-- Upload the csv/, json/ and parquet/ folders to /Volumes/novacrest_pharma/landing/source_data/
-- (or change the path prefix below to your landing location).
--
-- Tables are deliberately routed through different formats so you practise all three.
-- Every table exists in every format: swap the folder and FILEFORMAT to change it.
-- Columns are cast to STRING explicitly, so typed Parquet/JSON values land safely.
-- COPY INTO skips files it has already loaded ('force'='false'), so reruns are safe.

COPY INTO novacrest_pharma.bronze.suppliers
FROM (
  SELECT
    CAST(supplier_id AS STRING) supplier_id,
    CAST(supplier_name AS STRING) supplier_name,
    CAST(supplier_code AS STRING) supplier_code, CAST(region AS STRING) region, op,
    source_updated_at, source_system, source_batch_id,
    current_timestamp() bronze_ingested_at, _metadata.file_path source_file
  FROM '/Volumes/novacrest_pharma/landing/source_data/csv/suppliers'
)
FILEFORMAT = CSV FORMAT_OPTIONS ('header'='true') COPY_OPTIONS ('force'='false');

COPY INTO novacrest_pharma.bronze.products
FROM (
  SELECT
    CAST(product_id AS STRING) product_id, CAST(product_name AS STRING) product_name,
    CAST(product_code AS STRING) product_code,
    CAST(standard_cost AS STRING) standard_cost, op, source_updated_at, source_system,
    source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/novacrest_pharma/landing/source_data/json/products'
)
FILEFORMAT = JSON COPY_OPTIONS ('force'='false');

COPY INTO novacrest_pharma.bronze.warehouses
FROM (
  SELECT
    CAST(warehouse_id AS STRING) warehouse_id,
    CAST(warehouse_name AS STRING) warehouse_name,
    CAST(warehouse_code AS STRING) warehouse_code, CAST(capacity AS STRING) capacity,
    op, source_updated_at, source_system, source_batch_id,
    current_timestamp() bronze_ingested_at, _metadata.file_path source_file
  FROM '/Volumes/novacrest_pharma/landing/source_data/parquet/warehouses'
)
FILEFORMAT = PARQUET COPY_OPTIONS ('force'='false');

COPY INTO novacrest_pharma.bronze.batches
FROM (
  SELECT
    CAST(batch_id AS STRING) batch_id, CAST(supplier_id AS STRING) supplier_id,
    CAST(batch_code AS STRING) batch_code, CAST(batch_type AS STRING) batch_type,
    CAST(status AS STRING) status, CAST(batch_cost AS STRING) batch_cost,
    CAST(pack_count AS STRING) pack_count,
    CAST(manufacture_date AS STRING) manufacture_date,
    CAST(produced_at AS STRING) produced_at, CAST(recorded_at AS STRING) recorded_at,
    CAST(note AS STRING) note, CAST(backup_note AS STRING) backup_note,
    CAST(parent_batch_id AS STRING) parent_batch_id,
    CAST(product_id AS STRING) product_id, op, source_updated_at, source_system,
    source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/novacrest_pharma/landing/source_data/csv/batches'
)
FILEFORMAT = CSV FORMAT_OPTIONS ('header'='true') COPY_OPTIONS ('force'='false');

COPY INTO novacrest_pharma.bronze.inventory
FROM (
  SELECT
    CAST(inventory_id AS STRING) inventory_id, CAST(batch_id AS STRING) batch_id,
    CAST(warehouse_id AS STRING) warehouse_id,
    CAST(quantity_on_hand AS STRING) quantity_on_hand,
    CAST(last_count_date AS STRING) last_count_date, op, source_updated_at,
    source_system, source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/novacrest_pharma/landing/source_data/json/inventory'
)
FILEFORMAT = JSON COPY_OPTIONS ('force'='false');

COPY INTO novacrest_pharma.bronze.active_ingredients
FROM (
  SELECT
    CAST(ingredient_id AS STRING) ingredient_id,
    CAST(ingredient_name AS STRING) ingredient_name,
    CAST(therapeutic_class AS STRING) therapeutic_class,
    CAST(requires_prescription AS STRING) requires_prescription, op, source_updated_at,
    source_system, source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/novacrest_pharma/landing/source_data/parquet/active_ingredients'
)
FILEFORMAT = PARQUET COPY_OPTIONS ('force'='false');

COPY INTO novacrest_pharma.bronze.product_formulations
FROM (
  SELECT
    CAST(formulation_id AS STRING) formulation_id,
    CAST(product_id AS STRING) product_id, CAST(ingredient_id AS STRING) ingredient_id,
    CAST(strength_value AS STRING) strength_value,
    CAST(strength_unit AS STRING) strength_unit, op, source_updated_at, source_system,
    source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/novacrest_pharma/landing/source_data/csv/product_formulations'
)
FILEFORMAT = CSV FORMAT_OPTIONS ('header'='true') COPY_OPTIONS ('force'='false');

COPY INTO novacrest_pharma.bronze.product_details
FROM (
  SELECT
    CAST(product_id AS STRING) product_id, CAST(dosage_form AS STRING) dosage_form,
    CAST(tablets_per_pack AS STRING) tablets_per_pack,
    CAST(storage_condition AS STRING) storage_condition,
    CAST(shelf_life_months AS STRING) shelf_life_months, op, source_updated_at,
    source_system, source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/novacrest_pharma/landing/source_data/json/product_details'
)
FILEFORMAT = JSON COPY_OPTIONS ('force'='false');

COPY INTO novacrest_pharma.bronze.employees
FROM (
  SELECT
    CAST(employee_id AS STRING) employee_id, CAST(warehouse_id AS STRING) warehouse_id,
    CAST(manager_employee_id AS STRING) manager_employee_id,
    CAST(first_name AS STRING) first_name, CAST(last_name AS STRING) last_name,
    CAST(job_title AS STRING) job_title, CAST(email AS STRING) email,
    CAST(hire_date AS STRING) hire_date,
    CAST(termination_date AS STRING) termination_date,
    CAST(employment_status AS STRING) employment_status, op, source_updated_at,
    source_system, source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/novacrest_pharma/landing/source_data/parquet/employees'
)
FILEFORMAT = PARQUET COPY_OPTIONS ('force'='false');

COPY INTO novacrest_pharma.bronze.quality_tests
FROM (
  SELECT
    CAST(quality_test_id AS STRING) quality_test_id, CAST(batch_id AS STRING) batch_id,
    CAST(test_type AS STRING) test_type, CAST(result_value AS STRING) result_value,
    CAST(lower_limit AS STRING) lower_limit, CAST(upper_limit AS STRING) upper_limit,
    CAST(unit AS STRING) unit, CAST(test_result AS STRING) test_result,
    CAST(tested_at AS STRING) tested_at,
    CAST(analyst_employee_id AS STRING) analyst_employee_id, op, source_updated_at,
    source_system, source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/novacrest_pharma/landing/source_data/csv/quality_tests'
)
FILEFORMAT = CSV FORMAT_OPTIONS ('header'='true') COPY_OPTIONS ('force'='false');

COPY INTO novacrest_pharma.bronze.batch_releases
FROM (
  SELECT
    CAST(release_id AS STRING) release_id, CAST(batch_id AS STRING) batch_id,
    CAST(release_date AS STRING) release_date,
    CAST(released_by_employee_id AS STRING) released_by_employee_id,
    CAST(expiry_date AS STRING) expiry_date, op, source_updated_at, source_system,
    source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/novacrest_pharma/landing/source_data/json/batch_releases'
)
FILEFORMAT = JSON COPY_OPTIONS ('force'='false');

COPY INTO novacrest_pharma.bronze.recalls
FROM (
  SELECT
    CAST(recall_id AS STRING) recall_id, CAST(batch_id AS STRING) batch_id,
    CAST(recall_date AS STRING) recall_date, CAST(recall_class AS STRING) recall_class,
    CAST(reason AS STRING) reason, CAST(recall_status AS STRING) recall_status, op,
    source_updated_at, source_system, source_batch_id,
    current_timestamp() bronze_ingested_at, _metadata.file_path source_file
  FROM '/Volumes/novacrest_pharma/landing/source_data/parquet/recalls'
)
FILEFORMAT = PARQUET COPY_OPTIONS ('force'='false');

COPY INTO novacrest_pharma.bronze.customers
FROM (
  SELECT
    CAST(customer_id AS STRING) customer_id,
    CAST(customer_name AS STRING) customer_name,
    CAST(customer_type AS STRING) customer_type, CAST(city AS STRING) city,
    CAST(state AS STRING) state, CAST(license_number AS STRING) license_number, op,
    source_updated_at, source_system, source_batch_id,
    current_timestamp() bronze_ingested_at, _metadata.file_path source_file
  FROM '/Volumes/novacrest_pharma/landing/source_data/csv/customers'
)
FILEFORMAT = CSV FORMAT_OPTIONS ('header'='true') COPY_OPTIONS ('force'='false');

COPY INTO novacrest_pharma.bronze.sales_orders
FROM (
  SELECT
    CAST(sales_order_id AS STRING) sales_order_id,
    CAST(customer_id AS STRING) customer_id, CAST(warehouse_id AS STRING) warehouse_id,
    CAST(order_reference AS STRING) order_reference,
    CAST(order_date AS STRING) order_date, CAST(order_status AS STRING) order_status,
    op, source_updated_at, source_system, source_batch_id,
    current_timestamp() bronze_ingested_at, _metadata.file_path source_file
  FROM '/Volumes/novacrest_pharma/landing/source_data/json/sales_orders'
)
FILEFORMAT = JSON COPY_OPTIONS ('force'='false');

COPY INTO novacrest_pharma.bronze.sales_order_lines
FROM (
  SELECT
    CAST(sales_order_line_id AS STRING) sales_order_line_id,
    CAST(sales_order_id AS STRING) sales_order_id, CAST(batch_id AS STRING) batch_id,
    CAST(quantity_packs AS STRING) quantity_packs,
    CAST(unit_price AS STRING) unit_price, op, source_updated_at, source_system,
    source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/novacrest_pharma/landing/source_data/parquet/sales_order_lines'
)
FILEFORMAT = PARQUET COPY_OPTIONS ('force'='false');

COPY INTO novacrest_pharma.bronze.temperature_logs
FROM (
  SELECT
    CAST(temperature_log_id AS STRING) temperature_log_id,
    CAST(warehouse_id AS STRING) warehouse_id, CAST(reading_at AS STRING) reading_at,
    CAST(temperature_c AS STRING) temperature_c,
    CAST(humidity_percent AS STRING) humidity_percent,
    CAST(is_excursion AS STRING) is_excursion, op, source_updated_at, source_system,
    source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/novacrest_pharma/landing/source_data/csv/temperature_logs'
)
FILEFORMAT = CSV FORMAT_OPTIONS ('header'='true') COPY_OPTIONS ('force'='false');

COPY INTO novacrest_pharma.bronze.batch_status_history
FROM (
  SELECT
    CAST(status_history_id AS STRING) status_history_id,
    CAST(batch_id AS STRING) batch_id, CAST(from_status AS STRING) from_status,
    CAST(to_status AS STRING) to_status, CAST(changed_at AS STRING) changed_at, op,
    source_updated_at, source_system, source_batch_id,
    current_timestamp() bronze_ingested_at, _metadata.file_path source_file
  FROM '/Volumes/novacrest_pharma/landing/source_data/json/batch_status_history'
)
FILEFORMAT = JSON COPY_OPTIONS ('force'='false');

-- Row counts after the initial load.
SELECT 'suppliers' table_name, count(*) row_count FROM novacrest_pharma.bronze.suppliers
UNION ALL
SELECT 'products' table_name, count(*) row_count FROM novacrest_pharma.bronze.products
UNION ALL
SELECT 'warehouses' table_name, count(*) row_count FROM novacrest_pharma.bronze.warehouses
UNION ALL
SELECT 'batches' table_name, count(*) row_count FROM novacrest_pharma.bronze.batches
UNION ALL
SELECT 'inventory' table_name, count(*) row_count FROM novacrest_pharma.bronze.inventory
UNION ALL
SELECT 'active_ingredients' table_name, count(*) row_count FROM novacrest_pharma.bronze.active_ingredients
UNION ALL
SELECT 'product_formulations' table_name, count(*) row_count FROM novacrest_pharma.bronze.product_formulations
UNION ALL
SELECT 'product_details' table_name, count(*) row_count FROM novacrest_pharma.bronze.product_details
UNION ALL
SELECT 'employees' table_name, count(*) row_count FROM novacrest_pharma.bronze.employees
UNION ALL
SELECT 'quality_tests' table_name, count(*) row_count FROM novacrest_pharma.bronze.quality_tests
UNION ALL
SELECT 'batch_releases' table_name, count(*) row_count FROM novacrest_pharma.bronze.batch_releases
UNION ALL
SELECT 'recalls' table_name, count(*) row_count FROM novacrest_pharma.bronze.recalls
UNION ALL
SELECT 'customers' table_name, count(*) row_count FROM novacrest_pharma.bronze.customers
UNION ALL
SELECT 'sales_orders' table_name, count(*) row_count FROM novacrest_pharma.bronze.sales_orders
UNION ALL
SELECT 'sales_order_lines' table_name, count(*) row_count FROM novacrest_pharma.bronze.sales_order_lines
UNION ALL
SELECT 'temperature_logs' table_name, count(*) row_count FROM novacrest_pharma.bronze.temperature_logs
UNION ALL
SELECT 'batch_status_history' table_name, count(*) row_count FROM novacrest_pharma.bronze.batch_status_history;
