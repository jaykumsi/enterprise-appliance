-- Novacrest Pharmaceuticals: Bronze to Silver CDC merge. Safe to rerun.
--   I/U: insert or replace with the latest image per key
--   D  : keep the row with is_deleted = true (soft delete)
-- Only a newer source_updated_at replaces a Silver row, so replaying a batch changes nothing.
-- Timestamps without an offset are UTC.

CREATE OR REPLACE TEMP VIEW stg_suppliers AS
SELECT
  try_cast(supplier_id AS INT) AS supplier_id,
  nullif(trim(supplier_name), '') AS supplier_name,
  nullif(trim(supplier_code), '') AS supplier_code, nullif(trim(region), '') AS region,
  op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM novacrest_pharma.bronze.suppliers
WHERE try_cast(supplier_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(supplier_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO novacrest_pharma.silver.suppliers t USING stg_suppliers s ON t.supplier_id = s.supplier_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_products AS
SELECT
  try_cast(product_id AS INT) AS product_id,
  nullif(trim(product_name), '') AS product_name,
  nullif(trim(product_code), '') AS product_code,
  try_cast(standard_cost AS DECIMAL(12,2)) AS standard_cost, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM novacrest_pharma.bronze.products
WHERE try_cast(product_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(product_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO novacrest_pharma.silver.products t USING stg_products s ON t.product_id = s.product_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_warehouses AS
SELECT
  try_cast(warehouse_id AS INT) AS warehouse_id,
  nullif(trim(warehouse_name), '') AS warehouse_name,
  nullif(trim(warehouse_code), '') AS warehouse_code,
  try_cast(capacity AS INT) AS capacity, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM novacrest_pharma.bronze.warehouses
WHERE try_cast(warehouse_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(warehouse_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO novacrest_pharma.silver.warehouses t USING stg_warehouses s ON t.warehouse_id = s.warehouse_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_batches AS
SELECT
  try_cast(batch_id AS INT) AS batch_id, try_cast(supplier_id AS INT) AS supplier_id,
  nullif(trim(batch_code), '') AS batch_code,
  nullif(trim(batch_type), '') AS batch_type, nullif(trim(status), '') AS status,
  try_cast(batch_cost AS DECIMAL(12,2)) AS batch_cost,
  try_cast(pack_count AS INT) AS pack_count,
  try_cast(manufacture_date AS DATE) AS manufacture_date,
  try_cast(produced_at AS TIMESTAMP) AS produced_at,
  try_cast(recorded_at AS TIMESTAMP) AS recorded_at, nullif(trim(note), '') AS note,
  nullif(trim(backup_note), '') AS backup_note,
  try_cast(parent_batch_id AS INT) AS parent_batch_id,
  try_cast(product_id AS INT) AS product_id, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM novacrest_pharma.bronze.batches
WHERE try_cast(batch_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(batch_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO novacrest_pharma.silver.batches t USING stg_batches s ON t.batch_id = s.batch_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_inventory AS
SELECT
  try_cast(inventory_id AS INT) AS inventory_id, try_cast(batch_id AS INT) AS batch_id,
  try_cast(warehouse_id AS INT) AS warehouse_id,
  try_cast(quantity_on_hand AS INT) AS quantity_on_hand,
  try_cast(last_count_date AS DATE) AS last_count_date, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM novacrest_pharma.bronze.inventory
WHERE try_cast(inventory_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(inventory_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO novacrest_pharma.silver.inventory t USING stg_inventory s ON t.inventory_id = s.inventory_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_active_ingredients AS
SELECT
  try_cast(ingredient_id AS INT) AS ingredient_id,
  nullif(trim(ingredient_name), '') AS ingredient_name,
  nullif(trim(therapeutic_class), '') AS therapeutic_class,
  try_cast(requires_prescription AS BOOLEAN) AS requires_prescription,
  op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM novacrest_pharma.bronze.active_ingredients
WHERE try_cast(ingredient_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(ingredient_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO novacrest_pharma.silver.active_ingredients t USING stg_active_ingredients s ON t.ingredient_id = s.ingredient_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_product_formulations AS
SELECT
  try_cast(formulation_id AS INT) AS formulation_id,
  try_cast(product_id AS INT) AS product_id,
  try_cast(ingredient_id AS INT) AS ingredient_id,
  try_cast(strength_value AS DECIMAL(10,2)) AS strength_value,
  nullif(trim(strength_unit), '') AS strength_unit, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM novacrest_pharma.bronze.product_formulations
WHERE try_cast(formulation_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(formulation_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO novacrest_pharma.silver.product_formulations t USING stg_product_formulations s ON t.formulation_id = s.formulation_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_product_details AS
SELECT
  try_cast(product_id AS INT) AS product_id,
  nullif(trim(dosage_form), '') AS dosage_form,
  try_cast(tablets_per_pack AS INT) AS tablets_per_pack,
  nullif(trim(storage_condition), '') AS storage_condition,
  try_cast(shelf_life_months AS INT) AS shelf_life_months, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM novacrest_pharma.bronze.product_details
WHERE try_cast(product_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(product_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO novacrest_pharma.silver.product_details t USING stg_product_details s ON t.product_id = s.product_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_employees AS
SELECT
  try_cast(employee_id AS INT) AS employee_id,
  try_cast(warehouse_id AS INT) AS warehouse_id,
  try_cast(manager_employee_id AS INT) AS manager_employee_id,
  nullif(trim(first_name), '') AS first_name, nullif(trim(last_name), '') AS last_name,
  nullif(trim(job_title), '') AS job_title, nullif(trim(email), '') AS email,
  try_cast(hire_date AS DATE) AS hire_date,
  try_cast(termination_date AS DATE) AS termination_date,
  nullif(trim(employment_status), '') AS employment_status, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM novacrest_pharma.bronze.employees
WHERE try_cast(employee_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(employee_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO novacrest_pharma.silver.employees t USING stg_employees s ON t.employee_id = s.employee_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_quality_tests AS
SELECT
  try_cast(quality_test_id AS INT) AS quality_test_id,
  try_cast(batch_id AS INT) AS batch_id, nullif(trim(test_type), '') AS test_type,
  try_cast(result_value AS DECIMAL(10,2)) AS result_value,
  try_cast(lower_limit AS DECIMAL(10,2)) AS lower_limit,
  try_cast(upper_limit AS DECIMAL(10,2)) AS upper_limit,
  nullif(trim(unit), '') AS unit, nullif(trim(test_result), '') AS test_result,
  try_cast(tested_at AS TIMESTAMP) AS tested_at,
  try_cast(analyst_employee_id AS INT) AS analyst_employee_id, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM novacrest_pharma.bronze.quality_tests
WHERE try_cast(quality_test_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(quality_test_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO novacrest_pharma.silver.quality_tests t USING stg_quality_tests s ON t.quality_test_id = s.quality_test_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_batch_releases AS
SELECT
  try_cast(release_id AS INT) AS release_id, try_cast(batch_id AS INT) AS batch_id,
  try_cast(release_date AS DATE) AS release_date,
  try_cast(released_by_employee_id AS INT) AS released_by_employee_id,
  try_cast(expiry_date AS DATE) AS expiry_date, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM novacrest_pharma.bronze.batch_releases
WHERE try_cast(release_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(release_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO novacrest_pharma.silver.batch_releases t USING stg_batch_releases s ON t.release_id = s.release_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_recalls AS
SELECT
  try_cast(recall_id AS INT) AS recall_id, try_cast(batch_id AS INT) AS batch_id,
  try_cast(recall_date AS DATE) AS recall_date,
  nullif(trim(recall_class), '') AS recall_class, nullif(trim(reason), '') AS reason,
  nullif(trim(recall_status), '') AS recall_status, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM novacrest_pharma.bronze.recalls
WHERE try_cast(recall_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(recall_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO novacrest_pharma.silver.recalls t USING stg_recalls s ON t.recall_id = s.recall_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_customers AS
SELECT
  try_cast(customer_id AS INT) AS customer_id,
  nullif(trim(customer_name), '') AS customer_name,
  nullif(trim(customer_type), '') AS customer_type, nullif(trim(city), '') AS city,
  nullif(trim(state), '') AS state, nullif(trim(license_number), '') AS license_number,
  op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM novacrest_pharma.bronze.customers
WHERE try_cast(customer_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(customer_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO novacrest_pharma.silver.customers t USING stg_customers s ON t.customer_id = s.customer_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_sales_orders AS
SELECT
  try_cast(sales_order_id AS INT) AS sales_order_id,
  try_cast(customer_id AS INT) AS customer_id,
  try_cast(warehouse_id AS INT) AS warehouse_id,
  nullif(trim(order_reference), '') AS order_reference,
  try_cast(order_date AS DATE) AS order_date,
  nullif(trim(order_status), '') AS order_status, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM novacrest_pharma.bronze.sales_orders
WHERE try_cast(sales_order_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(sales_order_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO novacrest_pharma.silver.sales_orders t USING stg_sales_orders s ON t.sales_order_id = s.sales_order_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_sales_order_lines AS
SELECT
  try_cast(sales_order_line_id AS INT) AS sales_order_line_id,
  try_cast(sales_order_id AS INT) AS sales_order_id,
  try_cast(batch_id AS INT) AS batch_id,
  try_cast(quantity_packs AS INT) AS quantity_packs,
  try_cast(unit_price AS DECIMAL(12,2)) AS unit_price, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM novacrest_pharma.bronze.sales_order_lines
WHERE try_cast(sales_order_line_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(sales_order_line_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO novacrest_pharma.silver.sales_order_lines t USING stg_sales_order_lines s ON t.sales_order_line_id = s.sales_order_line_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_temperature_logs AS
SELECT
  try_cast(temperature_log_id AS INT) AS temperature_log_id,
  try_cast(warehouse_id AS INT) AS warehouse_id,
  try_cast(reading_at AS TIMESTAMP) AS reading_at,
  try_cast(temperature_c AS DECIMAL(5,1)) AS temperature_c,
  try_cast(humidity_percent AS DECIMAL(5,1)) AS humidity_percent,
  try_cast(is_excursion AS BOOLEAN) AS is_excursion, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM novacrest_pharma.bronze.temperature_logs
WHERE try_cast(temperature_log_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(temperature_log_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO novacrest_pharma.silver.temperature_logs t USING stg_temperature_logs s ON t.temperature_log_id = s.temperature_log_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_batch_status_history AS
SELECT
  try_cast(status_history_id AS INT) AS status_history_id,
  try_cast(batch_id AS INT) AS batch_id, nullif(trim(from_status), '') AS from_status,
  nullif(trim(to_status), '') AS to_status,
  try_cast(changed_at AS TIMESTAMP) AS changed_at, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM novacrest_pharma.bronze.batch_status_history
WHERE try_cast(status_history_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(status_history_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO novacrest_pharma.silver.batch_status_history t USING stg_batch_status_history s ON t.status_history_id = s.status_history_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;
