-- Maple & Main Stores: Bronze to Silver CDC merge. Safe to rerun.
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
FROM maple_main_stores.bronze.customers
WHERE try_cast(customer_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(customer_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO maple_main_stores.silver.customers t USING stg_customers s ON t.customer_id = s.customer_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_products AS
SELECT
  try_cast(product_id AS INT) AS product_id,
  nullif(trim(product_name), '') AS product_name, nullif(trim(sku), '') AS sku,
  try_cast(unit_price AS DECIMAL(12,2)) AS unit_price,
  try_cast(stock_quantity AS INT) AS stock_quantity, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM maple_main_stores.bronze.products
WHERE try_cast(product_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(product_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO maple_main_stores.silver.products t USING stg_products s ON t.product_id = s.product_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_orders AS
SELECT
  try_cast(order_id AS INT) AS order_id, try_cast(customer_id AS INT) AS customer_id,
  nullif(trim(order_reference), '') AS order_reference,
  nullif(trim(sales_channel), '') AS sales_channel,
  nullif(trim(order_status), '') AS order_status,
  try_cast(order_total AS DECIMAL(12,2)) AS order_total,
  try_cast(package_count AS INT) AS package_count,
  try_cast(order_date AS DATE) AS order_date,
  try_cast(placed_at AS TIMESTAMP) AS placed_at,
  try_cast(recorded_at AS TIMESTAMP) AS recorded_at, nullif(trim(note), '') AS note,
  nullif(trim(backup_note), '') AS backup_note,
  try_cast(parent_order_id AS INT) AS parent_order_id, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM maple_main_stores.bronze.orders
WHERE try_cast(order_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(order_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO maple_main_stores.silver.orders t USING stg_orders s ON t.order_id = s.order_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_order_items AS
SELECT
  try_cast(order_item_id AS INT) AS order_item_id,
  try_cast(order_id AS INT) AS order_id, try_cast(product_id AS INT) AS product_id,
  try_cast(quantity AS INT) AS quantity,
  try_cast(unit_price AS DECIMAL(12,2)) AS unit_price, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM maple_main_stores.bronze.order_items
WHERE try_cast(order_item_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(order_item_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO maple_main_stores.silver.order_items t USING stg_order_items s ON t.order_item_id = s.order_item_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_payments AS
SELECT
  try_cast(payment_id AS INT) AS payment_id, try_cast(order_id AS INT) AS order_id,
  nullif(trim(payment_reference), '') AS payment_reference,
  try_cast(paid_amount AS DECIMAL(12,2)) AS paid_amount,
  try_cast(payment_date AS DATE) AS payment_date, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM maple_main_stores.bronze.payments
WHERE try_cast(payment_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(payment_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO maple_main_stores.silver.payments t USING stg_payments s ON t.payment_id = s.payment_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_stores AS
SELECT
  try_cast(store_id AS INT) AS store_id, nullif(trim(store_name), '') AS store_name,
  nullif(trim(store_code), '') AS store_code, nullif(trim(city), '') AS city,
  nullif(trim(state), '') AS state, nullif(trim(region), '') AS region,
  nullif(trim(store_format), '') AS store_format,
  try_cast(opened_date AS DATE) AS opened_date, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM maple_main_stores.bronze.stores
WHERE try_cast(store_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(store_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO maple_main_stores.silver.stores t USING stg_stores s ON t.store_id = s.store_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_employees AS
SELECT
  try_cast(employee_id AS INT) AS employee_id, try_cast(store_id AS INT) AS store_id,
  try_cast(manager_employee_id AS INT) AS manager_employee_id,
  nullif(trim(first_name), '') AS first_name, nullif(trim(last_name), '') AS last_name,
  nullif(trim(job_title), '') AS job_title, nullif(trim(email), '') AS email,
  try_cast(hire_date AS DATE) AS hire_date,
  try_cast(termination_date AS DATE) AS termination_date,
  nullif(trim(employment_status), '') AS employment_status, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM maple_main_stores.bronze.employees
WHERE try_cast(employee_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(employee_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO maple_main_stores.silver.employees t USING stg_employees s ON t.employee_id = s.employee_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_product_categories AS
SELECT
  try_cast(category_id AS INT) AS category_id,
  nullif(trim(category_name), '') AS category_name,
  try_cast(parent_category_id AS INT) AS parent_category_id, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM maple_main_stores.bronze.product_categories
WHERE try_cast(category_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(category_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO maple_main_stores.silver.product_categories t USING stg_product_categories s ON t.category_id = s.category_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_product_attributes AS
SELECT
  try_cast(product_id AS INT) AS product_id,
  try_cast(category_id AS INT) AS category_id, nullif(trim(brand), '') AS brand,
  nullif(trim(color), '') AS color, try_cast(launch_date AS DATE) AS launch_date,
  try_cast(is_active AS BOOLEAN) AS is_active, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM maple_main_stores.bronze.product_attributes
WHERE try_cast(product_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(product_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO maple_main_stores.silver.product_attributes t USING stg_product_attributes s ON t.product_id = s.product_id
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
FROM maple_main_stores.bronze.customer_addresses
WHERE try_cast(address_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(address_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO maple_main_stores.silver.customer_addresses t USING stg_customer_addresses s ON t.address_id = s.address_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_loyalty_members AS
SELECT
  try_cast(loyalty_id AS INT) AS loyalty_id,
  try_cast(customer_id AS INT) AS customer_id,
  nullif(trim(loyalty_number), '') AS loyalty_number, nullif(trim(tier), '') AS tier,
  try_cast(points_balance AS INT) AS points_balance,
  try_cast(enrolled_date AS DATE) AS enrolled_date, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM maple_main_stores.bronze.loyalty_members
WHERE try_cast(loyalty_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(loyalty_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO maple_main_stores.silver.loyalty_members t USING stg_loyalty_members s ON t.loyalty_id = s.loyalty_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_order_fulfillments AS
SELECT
  try_cast(fulfillment_id AS INT) AS fulfillment_id,
  try_cast(order_id AS INT) AS order_id, try_cast(store_id AS INT) AS store_id,
  nullif(trim(fulfillment_type), '') AS fulfillment_type,
  nullif(trim(carrier_name), '') AS carrier_name,
  nullif(trim(tracking_number), '') AS tracking_number,
  try_cast(shipped_date AS DATE) AS shipped_date,
  try_cast(delivered_date AS DATE) AS delivered_date,
  nullif(trim(fulfillment_status), '') AS fulfillment_status, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM maple_main_stores.bronze.order_fulfillments
WHERE try_cast(fulfillment_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(fulfillment_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO maple_main_stores.silver.order_fulfillments t USING stg_order_fulfillments s ON t.fulfillment_id = s.fulfillment_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_returns AS
SELECT
  try_cast(return_id AS INT) AS return_id,
  try_cast(order_item_id AS INT) AS order_item_id,
  try_cast(return_date AS DATE) AS return_date,
  try_cast(return_quantity AS INT) AS return_quantity,
  nullif(trim(return_reason), '') AS return_reason,
  try_cast(refund_amount AS DECIMAL(12,2)) AS refund_amount, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM maple_main_stores.bronze.returns
WHERE try_cast(return_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(return_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO maple_main_stores.silver.returns t USING stg_returns s ON t.return_id = s.return_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_product_reviews AS
SELECT
  try_cast(review_id AS INT) AS review_id,
  try_cast(order_item_id AS INT) AS order_item_id,
  try_cast(product_id AS INT) AS product_id,
  try_cast(customer_id AS INT) AS customer_id, try_cast(rating AS INT) AS rating,
  nullif(trim(review_title), '') AS review_title,
  try_cast(review_date AS DATE) AS review_date, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM maple_main_stores.bronze.product_reviews
WHERE try_cast(review_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(review_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO maple_main_stores.silver.product_reviews t USING stg_product_reviews s ON t.review_id = s.review_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_promotions AS
SELECT
  try_cast(promotion_id AS INT) AS promotion_id,
  nullif(trim(promotion_code), '') AS promotion_code,
  nullif(trim(promotion_name), '') AS promotion_name,
  try_cast(discount_percent AS DECIMAL(5,2)) AS discount_percent,
  try_cast(start_date AS DATE) AS start_date, try_cast(end_date AS DATE) AS end_date,
  op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM maple_main_stores.bronze.promotions
WHERE try_cast(promotion_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(promotion_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO maple_main_stores.silver.promotions t USING stg_promotions s ON t.promotion_id = s.promotion_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_order_promotions AS
SELECT
  try_cast(order_promotion_id AS INT) AS order_promotion_id,
  try_cast(order_id AS INT) AS order_id, try_cast(promotion_id AS INT) AS promotion_id,
  op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM maple_main_stores.bronze.order_promotions
WHERE try_cast(order_promotion_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(order_promotion_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO maple_main_stores.silver.order_promotions t USING stg_order_promotions s ON t.order_promotion_id = s.order_promotion_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_store_inventory AS
SELECT
  try_cast(inventory_id AS INT) AS inventory_id, try_cast(store_id AS INT) AS store_id,
  try_cast(product_id AS INT) AS product_id,
  try_cast(quantity_on_hand AS INT) AS quantity_on_hand,
  try_cast(reorder_level AS INT) AS reorder_level,
  try_cast(snapshot_date AS DATE) AS snapshot_date, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM maple_main_stores.bronze.store_inventory
WHERE try_cast(inventory_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(inventory_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO maple_main_stores.silver.store_inventory t USING stg_store_inventory s ON t.inventory_id = s.inventory_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_order_status_history AS
SELECT
  try_cast(status_history_id AS INT) AS status_history_id,
  try_cast(order_id AS INT) AS order_id, nullif(trim(from_status), '') AS from_status,
  nullif(trim(to_status), '') AS to_status,
  try_cast(changed_at AS TIMESTAMP) AS changed_at, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM maple_main_stores.bronze.order_status_history
WHERE try_cast(status_history_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(status_history_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO maple_main_stores.silver.order_status_history t USING stg_order_status_history s ON t.status_history_id = s.status_history_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;
