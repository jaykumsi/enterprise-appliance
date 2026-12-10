-- Everyday Bazaar: Bronze to Silver CDC merge. Safe to rerun.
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
FROM everyday_bazaar.bronze.customers
WHERE try_cast(customer_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(customer_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO everyday_bazaar.silver.customers t USING stg_customers s ON t.customer_id = s.customer_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_sellers AS
SELECT
  try_cast(seller_id AS INT) AS seller_id,
  nullif(trim(seller_name), '') AS seller_name,
  nullif(trim(seller_code), '') AS seller_code,
  nullif(trim(department), '') AS department, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM everyday_bazaar.bronze.sellers
WHERE try_cast(seller_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(seller_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO everyday_bazaar.silver.sellers t USING stg_sellers s ON t.seller_id = s.seller_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_products AS
SELECT
  try_cast(product_id AS INT) AS product_id,
  nullif(trim(product_name), '') AS product_name, nullif(trim(sku), '') AS sku,
  try_cast(unit_price AS DECIMAL(12,2)) AS unit_price,
  nullif(trim(department), '') AS department, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM everyday_bazaar.bronze.products
WHERE try_cast(product_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(product_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO everyday_bazaar.silver.products t USING stg_products s ON t.product_id = s.product_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_orders AS
SELECT
  try_cast(order_id AS INT) AS order_id, try_cast(customer_id AS INT) AS customer_id,
  nullif(trim(order_reference), '') AS order_reference,
  nullif(trim(sales_channel), '') AS sales_channel,
  nullif(trim(order_status), '') AS order_status,
  try_cast(order_total AS DECIMAL(12,2)) AS order_total,
  try_cast(item_count AS INT) AS item_count,
  try_cast(order_date AS DATE) AS order_date,
  try_cast(placed_at AS TIMESTAMP) AS placed_at,
  try_cast(recorded_at AS TIMESTAMP) AS recorded_at, nullif(trim(note), '') AS note,
  nullif(trim(backup_note), '') AS backup_note,
  try_cast(parent_order_id AS INT) AS parent_order_id,
  try_cast(seller_id AS INT) AS seller_id, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM everyday_bazaar.bronze.orders
WHERE try_cast(order_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(order_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO everyday_bazaar.silver.orders t USING stg_orders s ON t.order_id = s.order_id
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
FROM everyday_bazaar.bronze.order_items
WHERE try_cast(order_item_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(order_item_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO everyday_bazaar.silver.order_items t USING stg_order_items s ON t.order_item_id = s.order_item_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_payments AS
SELECT
  try_cast(payment_id AS INT) AS payment_id, try_cast(order_id AS INT) AS order_id,
  nullif(trim(payment_method), '') AS payment_method,
  try_cast(paid_amount AS DECIMAL(12,2)) AS paid_amount,
  try_cast(paid_at AS TIMESTAMP) AS paid_at, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM everyday_bazaar.bronze.payments
WHERE try_cast(payment_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(payment_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO everyday_bazaar.silver.payments t USING stg_payments s ON t.payment_id = s.payment_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_categories AS
SELECT
  try_cast(category_id AS INT) AS category_id,
  nullif(trim(category_name), '') AS category_name,
  nullif(trim(department), '') AS department,
  try_cast(parent_category_id AS INT) AS parent_category_id, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM everyday_bazaar.bronze.categories
WHERE try_cast(category_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(category_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO everyday_bazaar.silver.categories t USING stg_categories s ON t.category_id = s.category_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_product_listings AS
SELECT
  try_cast(product_id AS INT) AS product_id,
  try_cast(category_id AS INT) AS category_id, nullif(trim(brand), '') AS brand,
  nullif(trim(color), '') AS color, try_cast(listed_date AS DATE) AS listed_date,
  try_cast(is_active AS BOOLEAN) AS is_active, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM everyday_bazaar.bronze.product_listings
WHERE try_cast(product_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(product_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO everyday_bazaar.silver.product_listings t USING stg_product_listings s ON t.product_id = s.product_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_seller_products AS
SELECT
  try_cast(seller_product_id AS INT) AS seller_product_id,
  try_cast(seller_id AS INT) AS seller_id, try_cast(product_id AS INT) AS product_id,
  nullif(trim(seller_sku), '') AS seller_sku,
  try_cast(stock_units AS INT) AS stock_units, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM everyday_bazaar.bronze.seller_products
WHERE try_cast(seller_product_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(seller_product_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO everyday_bazaar.silver.seller_products t USING stg_seller_products s ON t.seller_product_id = s.seller_product_id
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
FROM everyday_bazaar.bronze.customer_addresses
WHERE try_cast(address_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(address_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO everyday_bazaar.silver.customer_addresses t USING stg_customer_addresses s ON t.address_id = s.address_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_shipments AS
SELECT
  try_cast(shipment_id AS INT) AS shipment_id, try_cast(order_id AS INT) AS order_id,
  try_cast(address_id AS INT) AS address_id,
  nullif(trim(carrier_name), '') AS carrier_name,
  nullif(trim(delivery_method), '') AS delivery_method,
  try_cast(shipped_at AS TIMESTAMP) AS shipped_at,
  try_cast(delivered_at AS TIMESTAMP) AS delivered_at,
  nullif(trim(shipment_status), '') AS shipment_status, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM everyday_bazaar.bronze.shipments
WHERE try_cast(shipment_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(shipment_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO everyday_bazaar.silver.shipments t USING stg_shipments s ON t.shipment_id = s.shipment_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_returns AS
SELECT
  try_cast(return_id AS INT) AS return_id,
  try_cast(order_item_id AS INT) AS order_item_id,
  try_cast(requested_at AS TIMESTAMP) AS requested_at,
  try_cast(return_quantity AS INT) AS return_quantity,
  nullif(trim(return_reason), '') AS return_reason,
  nullif(trim(return_status), '') AS return_status,
  try_cast(refund_amount AS DECIMAL(12,2)) AS refund_amount, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM everyday_bazaar.bronze.returns
WHERE try_cast(return_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(return_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO everyday_bazaar.silver.returns t USING stg_returns s ON t.return_id = s.return_id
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
FROM everyday_bazaar.bronze.product_reviews
WHERE try_cast(review_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(review_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO everyday_bazaar.silver.product_reviews t USING stg_product_reviews s ON t.review_id = s.review_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_coupons AS
SELECT
  try_cast(coupon_id AS INT) AS coupon_id,
  nullif(trim(coupon_code), '') AS coupon_code,
  nullif(trim(description), '') AS description,
  try_cast(discount_percent AS DECIMAL(5,2)) AS discount_percent,
  try_cast(start_date AS DATE) AS start_date, try_cast(end_date AS DATE) AS end_date,
  op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM everyday_bazaar.bronze.coupons
WHERE try_cast(coupon_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(coupon_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO everyday_bazaar.silver.coupons t USING stg_coupons s ON t.coupon_id = s.coupon_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_order_coupons AS
SELECT
  try_cast(order_coupon_id AS INT) AS order_coupon_id,
  try_cast(order_id AS INT) AS order_id, try_cast(coupon_id AS INT) AS coupon_id,
  try_cast(discount_amount AS DECIMAL(12,2)) AS discount_amount,
  op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM everyday_bazaar.bronze.order_coupons
WHERE try_cast(order_coupon_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(order_coupon_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO everyday_bazaar.silver.order_coupons t USING stg_order_coupons s ON t.order_coupon_id = s.order_coupon_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_seller_payouts AS
SELECT
  try_cast(payout_id AS INT) AS payout_id, try_cast(seller_id AS INT) AS seller_id,
  try_cast(payout_month AS DATE) AS payout_month,
  try_cast(gross_sales AS DECIMAL(14,2)) AS gross_sales,
  try_cast(commission_percent AS DECIMAL(5,2)) AS commission_percent,
  try_cast(commission_amount AS DECIMAL(12,2)) AS commission_amount,
  try_cast(net_payout AS DECIMAL(14,2)) AS net_payout,
  try_cast(paid_date AS DATE) AS paid_date, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM everyday_bazaar.bronze.seller_payouts
WHERE try_cast(payout_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(payout_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO everyday_bazaar.silver.seller_payouts t USING stg_seller_payouts s ON t.payout_id = s.payout_id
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
FROM everyday_bazaar.bronze.order_status_history
WHERE try_cast(status_history_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(status_history_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO everyday_bazaar.silver.order_status_history t USING stg_order_status_history s ON t.status_history_id = s.status_history_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;
