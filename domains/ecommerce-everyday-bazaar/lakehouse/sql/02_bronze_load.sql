-- Everyday Bazaar: load the landing files into Bronze.
-- Upload the csv/, json/ and parquet/ folders to /Volumes/everyday_bazaar/landing/source_data/
-- (or change the path prefix below to your landing location).
--
-- Tables are deliberately routed through different formats so you practise all three.
-- Every table exists in every format: swap the folder and FILEFORMAT to change it.
-- Columns are cast to STRING explicitly, so typed Parquet/JSON values land safely.
-- COPY INTO skips files it has already loaded ('force'='false'), so reruns are safe.

COPY INTO everyday_bazaar.bronze.customers
FROM (
  SELECT
    CAST(customer_id AS STRING) customer_id,
    CAST(customer_name AS STRING) customer_name,
    CAST(customer_code AS STRING) customer_code, CAST(region AS STRING) region, op,
    source_updated_at, source_system, source_batch_id,
    current_timestamp() bronze_ingested_at, _metadata.file_path source_file
  FROM '/Volumes/everyday_bazaar/landing/source_data/csv/customers'
)
FILEFORMAT = CSV FORMAT_OPTIONS ('header'='true') COPY_OPTIONS ('force'='false');

COPY INTO everyday_bazaar.bronze.sellers
FROM (
  SELECT
    CAST(seller_id AS STRING) seller_id, CAST(seller_name AS STRING) seller_name,
    CAST(seller_code AS STRING) seller_code, CAST(department AS STRING) department, op,
    source_updated_at, source_system, source_batch_id,
    current_timestamp() bronze_ingested_at, _metadata.file_path source_file
  FROM '/Volumes/everyday_bazaar/landing/source_data/json/sellers'
)
FILEFORMAT = JSON COPY_OPTIONS ('force'='false');

COPY INTO everyday_bazaar.bronze.products
FROM (
  SELECT
    CAST(product_id AS STRING) product_id, CAST(product_name AS STRING) product_name,
    CAST(sku AS STRING) sku, CAST(unit_price AS STRING) unit_price,
    CAST(department AS STRING) department, op, source_updated_at, source_system,
    source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/everyday_bazaar/landing/source_data/parquet/products'
)
FILEFORMAT = PARQUET COPY_OPTIONS ('force'='false');

COPY INTO everyday_bazaar.bronze.orders
FROM (
  SELECT
    CAST(order_id AS STRING) order_id, CAST(customer_id AS STRING) customer_id,
    CAST(order_reference AS STRING) order_reference,
    CAST(sales_channel AS STRING) sales_channel,
    CAST(order_status AS STRING) order_status, CAST(order_total AS STRING) order_total,
    CAST(item_count AS STRING) item_count, CAST(order_date AS STRING) order_date,
    CAST(placed_at AS STRING) placed_at, CAST(recorded_at AS STRING) recorded_at,
    CAST(note AS STRING) note, CAST(backup_note AS STRING) backup_note,
    CAST(parent_order_id AS STRING) parent_order_id,
    CAST(seller_id AS STRING) seller_id, op, source_updated_at, source_system,
    source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/everyday_bazaar/landing/source_data/csv/orders'
)
FILEFORMAT = CSV FORMAT_OPTIONS ('header'='true') COPY_OPTIONS ('force'='false');

COPY INTO everyday_bazaar.bronze.order_items
FROM (
  SELECT
    CAST(order_item_id AS STRING) order_item_id, CAST(order_id AS STRING) order_id,
    CAST(product_id AS STRING) product_id, CAST(quantity AS STRING) quantity,
    CAST(unit_price AS STRING) unit_price, op, source_updated_at, source_system,
    source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/everyday_bazaar/landing/source_data/json/order_items'
)
FILEFORMAT = JSON COPY_OPTIONS ('force'='false');

COPY INTO everyday_bazaar.bronze.payments
FROM (
  SELECT
    CAST(payment_id AS STRING) payment_id, CAST(order_id AS STRING) order_id,
    CAST(payment_method AS STRING) payment_method,
    CAST(paid_amount AS STRING) paid_amount, CAST(paid_at AS STRING) paid_at, op,
    source_updated_at, source_system, source_batch_id,
    current_timestamp() bronze_ingested_at, _metadata.file_path source_file
  FROM '/Volumes/everyday_bazaar/landing/source_data/parquet/payments'
)
FILEFORMAT = PARQUET COPY_OPTIONS ('force'='false');

COPY INTO everyday_bazaar.bronze.categories
FROM (
  SELECT
    CAST(category_id AS STRING) category_id,
    CAST(category_name AS STRING) category_name, CAST(department AS STRING) department,
    CAST(parent_category_id AS STRING) parent_category_id, op, source_updated_at,
    source_system, source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/everyday_bazaar/landing/source_data/csv/categories'
)
FILEFORMAT = CSV FORMAT_OPTIONS ('header'='true') COPY_OPTIONS ('force'='false');

COPY INTO everyday_bazaar.bronze.product_listings
FROM (
  SELECT
    CAST(product_id AS STRING) product_id, CAST(category_id AS STRING) category_id,
    CAST(brand AS STRING) brand, CAST(color AS STRING) color,
    CAST(listed_date AS STRING) listed_date, CAST(is_active AS STRING) is_active, op,
    source_updated_at, source_system, source_batch_id,
    current_timestamp() bronze_ingested_at, _metadata.file_path source_file
  FROM '/Volumes/everyday_bazaar/landing/source_data/json/product_listings'
)
FILEFORMAT = JSON COPY_OPTIONS ('force'='false');

COPY INTO everyday_bazaar.bronze.seller_products
FROM (
  SELECT
    CAST(seller_product_id AS STRING) seller_product_id,
    CAST(seller_id AS STRING) seller_id, CAST(product_id AS STRING) product_id,
    CAST(seller_sku AS STRING) seller_sku, CAST(stock_units AS STRING) stock_units, op,
    source_updated_at, source_system, source_batch_id,
    current_timestamp() bronze_ingested_at, _metadata.file_path source_file
  FROM '/Volumes/everyday_bazaar/landing/source_data/parquet/seller_products'
)
FILEFORMAT = PARQUET COPY_OPTIONS ('force'='false');

COPY INTO everyday_bazaar.bronze.customer_addresses
FROM (
  SELECT
    CAST(address_id AS STRING) address_id, CAST(customer_id AS STRING) customer_id,
    CAST(address_type AS STRING) address_type, CAST(line1 AS STRING) line1,
    CAST(line2 AS STRING) line2, CAST(city AS STRING) city,
    CAST(state AS STRING) state, CAST(postal_code AS STRING) postal_code,
    CAST(country_code AS STRING) country_code, CAST(is_primary AS STRING) is_primary,
    op, source_updated_at, source_system, source_batch_id,
    current_timestamp() bronze_ingested_at, _metadata.file_path source_file
  FROM '/Volumes/everyday_bazaar/landing/source_data/csv/customer_addresses'
)
FILEFORMAT = CSV FORMAT_OPTIONS ('header'='true') COPY_OPTIONS ('force'='false');

COPY INTO everyday_bazaar.bronze.shipments
FROM (
  SELECT
    CAST(shipment_id AS STRING) shipment_id, CAST(order_id AS STRING) order_id,
    CAST(address_id AS STRING) address_id, CAST(carrier_name AS STRING) carrier_name,
    CAST(delivery_method AS STRING) delivery_method,
    CAST(shipped_at AS STRING) shipped_at, CAST(delivered_at AS STRING) delivered_at,
    CAST(shipment_status AS STRING) shipment_status, op, source_updated_at,
    source_system, source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/everyday_bazaar/landing/source_data/json/shipments'
)
FILEFORMAT = JSON COPY_OPTIONS ('force'='false');

COPY INTO everyday_bazaar.bronze.returns
FROM (
  SELECT
    CAST(return_id AS STRING) return_id, CAST(order_item_id AS STRING) order_item_id,
    CAST(requested_at AS STRING) requested_at,
    CAST(return_quantity AS STRING) return_quantity,
    CAST(return_reason AS STRING) return_reason,
    CAST(return_status AS STRING) return_status,
    CAST(refund_amount AS STRING) refund_amount, op, source_updated_at, source_system,
    source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/everyday_bazaar/landing/source_data/parquet/returns'
)
FILEFORMAT = PARQUET COPY_OPTIONS ('force'='false');

COPY INTO everyday_bazaar.bronze.product_reviews
FROM (
  SELECT
    CAST(review_id AS STRING) review_id, CAST(order_item_id AS STRING) order_item_id,
    CAST(product_id AS STRING) product_id, CAST(customer_id AS STRING) customer_id,
    CAST(rating AS STRING) rating, CAST(review_title AS STRING) review_title,
    CAST(review_date AS STRING) review_date, op, source_updated_at, source_system,
    source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/everyday_bazaar/landing/source_data/csv/product_reviews'
)
FILEFORMAT = CSV FORMAT_OPTIONS ('header'='true') COPY_OPTIONS ('force'='false');

COPY INTO everyday_bazaar.bronze.coupons
FROM (
  SELECT
    CAST(coupon_id AS STRING) coupon_id, CAST(coupon_code AS STRING) coupon_code,
    CAST(description AS STRING) description,
    CAST(discount_percent AS STRING) discount_percent,
    CAST(start_date AS STRING) start_date, CAST(end_date AS STRING) end_date, op,
    source_updated_at, source_system, source_batch_id,
    current_timestamp() bronze_ingested_at, _metadata.file_path source_file
  FROM '/Volumes/everyday_bazaar/landing/source_data/json/coupons'
)
FILEFORMAT = JSON COPY_OPTIONS ('force'='false');

COPY INTO everyday_bazaar.bronze.order_coupons
FROM (
  SELECT
    CAST(order_coupon_id AS STRING) order_coupon_id, CAST(order_id AS STRING) order_id,
    CAST(coupon_id AS STRING) coupon_id,
    CAST(discount_amount AS STRING) discount_amount, op, source_updated_at,
    source_system, source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/everyday_bazaar/landing/source_data/parquet/order_coupons'
)
FILEFORMAT = PARQUET COPY_OPTIONS ('force'='false');

COPY INTO everyday_bazaar.bronze.seller_payouts
FROM (
  SELECT
    CAST(payout_id AS STRING) payout_id, CAST(seller_id AS STRING) seller_id,
    CAST(payout_month AS STRING) payout_month, CAST(gross_sales AS STRING) gross_sales,
    CAST(commission_percent AS STRING) commission_percent,
    CAST(commission_amount AS STRING) commission_amount,
    CAST(net_payout AS STRING) net_payout, CAST(paid_date AS STRING) paid_date, op,
    source_updated_at, source_system, source_batch_id,
    current_timestamp() bronze_ingested_at, _metadata.file_path source_file
  FROM '/Volumes/everyday_bazaar/landing/source_data/csv/seller_payouts'
)
FILEFORMAT = CSV FORMAT_OPTIONS ('header'='true') COPY_OPTIONS ('force'='false');

COPY INTO everyday_bazaar.bronze.order_status_history
FROM (
  SELECT
    CAST(status_history_id AS STRING) status_history_id,
    CAST(order_id AS STRING) order_id, CAST(from_status AS STRING) from_status,
    CAST(to_status AS STRING) to_status, CAST(changed_at AS STRING) changed_at, op,
    source_updated_at, source_system, source_batch_id,
    current_timestamp() bronze_ingested_at, _metadata.file_path source_file
  FROM '/Volumes/everyday_bazaar/landing/source_data/json/order_status_history'
)
FILEFORMAT = JSON COPY_OPTIONS ('force'='false');

-- Row counts after the initial load.
SELECT 'customers' table_name, count(*) row_count FROM everyday_bazaar.bronze.customers
UNION ALL
SELECT 'sellers' table_name, count(*) row_count FROM everyday_bazaar.bronze.sellers
UNION ALL
SELECT 'products' table_name, count(*) row_count FROM everyday_bazaar.bronze.products
UNION ALL
SELECT 'orders' table_name, count(*) row_count FROM everyday_bazaar.bronze.orders
UNION ALL
SELECT 'order_items' table_name, count(*) row_count FROM everyday_bazaar.bronze.order_items
UNION ALL
SELECT 'payments' table_name, count(*) row_count FROM everyday_bazaar.bronze.payments
UNION ALL
SELECT 'categories' table_name, count(*) row_count FROM everyday_bazaar.bronze.categories
UNION ALL
SELECT 'product_listings' table_name, count(*) row_count FROM everyday_bazaar.bronze.product_listings
UNION ALL
SELECT 'seller_products' table_name, count(*) row_count FROM everyday_bazaar.bronze.seller_products
UNION ALL
SELECT 'customer_addresses' table_name, count(*) row_count FROM everyday_bazaar.bronze.customer_addresses
UNION ALL
SELECT 'shipments' table_name, count(*) row_count FROM everyday_bazaar.bronze.shipments
UNION ALL
SELECT 'returns' table_name, count(*) row_count FROM everyday_bazaar.bronze.returns
UNION ALL
SELECT 'product_reviews' table_name, count(*) row_count FROM everyday_bazaar.bronze.product_reviews
UNION ALL
SELECT 'coupons' table_name, count(*) row_count FROM everyday_bazaar.bronze.coupons
UNION ALL
SELECT 'order_coupons' table_name, count(*) row_count FROM everyday_bazaar.bronze.order_coupons
UNION ALL
SELECT 'seller_payouts' table_name, count(*) row_count FROM everyday_bazaar.bronze.seller_payouts
UNION ALL
SELECT 'order_status_history' table_name, count(*) row_count FROM everyday_bazaar.bronze.order_status_history;
