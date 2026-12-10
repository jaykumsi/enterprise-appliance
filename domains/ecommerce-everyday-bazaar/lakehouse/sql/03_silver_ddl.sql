-- Everyday Bazaar: Silver tables. Typed, deduplicated current state per business key.
-- Change Data Feed keeps row-level history for downstream Gold jobs.
CREATE SCHEMA IF NOT EXISTS everyday_bazaar.silver;

CREATE TABLE IF NOT EXISTS everyday_bazaar.silver.customers (
  customer_id INT NOT NULL, customer_name STRING, customer_code STRING, region STRING,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS everyday_bazaar.silver.sellers (
  seller_id INT NOT NULL, seller_name STRING, seller_code STRING, department STRING,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS everyday_bazaar.silver.products (
  product_id INT NOT NULL, product_name STRING, sku STRING, unit_price DECIMAL(12,2),
  department STRING,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS everyday_bazaar.silver.orders (
  order_id INT NOT NULL, customer_id INT, order_reference STRING, sales_channel STRING,
  order_status STRING, order_total DECIMAL(12,2), item_count INT, order_date DATE,
  placed_at TIMESTAMP, recorded_at TIMESTAMP, note STRING, backup_note STRING,
  parent_order_id INT, seller_id INT,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS everyday_bazaar.silver.order_items (
  order_item_id INT NOT NULL, order_id INT, product_id INT, quantity INT,
  unit_price DECIMAL(12,2),
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS everyday_bazaar.silver.payments (
  payment_id INT NOT NULL, order_id INT, payment_method STRING,
  paid_amount DECIMAL(12,2), paid_at TIMESTAMP,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS everyday_bazaar.silver.categories (
  category_id INT NOT NULL, category_name STRING, department STRING,
  parent_category_id INT,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS everyday_bazaar.silver.product_listings (
  product_id INT NOT NULL, category_id INT, brand STRING, color STRING,
  listed_date DATE, is_active BOOLEAN,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS everyday_bazaar.silver.seller_products (
  seller_product_id INT NOT NULL, seller_id INT, product_id INT, seller_sku STRING,
  stock_units INT,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS everyday_bazaar.silver.customer_addresses (
  address_id INT NOT NULL, customer_id INT, address_type STRING, line1 STRING,
  line2 STRING, city STRING, state STRING, postal_code STRING, country_code STRING,
  is_primary BOOLEAN,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS everyday_bazaar.silver.shipments (
  shipment_id INT NOT NULL, order_id INT, address_id INT, carrier_name STRING,
  delivery_method STRING, shipped_at TIMESTAMP, delivered_at TIMESTAMP,
  shipment_status STRING,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS everyday_bazaar.silver.returns (
  return_id INT NOT NULL, order_item_id INT, requested_at TIMESTAMP,
  return_quantity INT, return_reason STRING, return_status STRING,
  refund_amount DECIMAL(12,2),
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS everyday_bazaar.silver.product_reviews (
  review_id INT NOT NULL, order_item_id INT, product_id INT, customer_id INT,
  rating INT, review_title STRING, review_date DATE,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS everyday_bazaar.silver.coupons (
  coupon_id INT NOT NULL, coupon_code STRING, description STRING,
  discount_percent DECIMAL(5,2), start_date DATE, end_date DATE,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS everyday_bazaar.silver.order_coupons (
  order_coupon_id INT NOT NULL, order_id INT, coupon_id INT,
  discount_amount DECIMAL(12,2),
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS everyday_bazaar.silver.seller_payouts (
  payout_id INT NOT NULL, seller_id INT, payout_month DATE, gross_sales DECIMAL(14,2),
  commission_percent DECIMAL(5,2), commission_amount DECIMAL(12,2),
  net_payout DECIMAL(14,2), paid_date DATE,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS everyday_bazaar.silver.order_status_history (
  status_history_id INT NOT NULL, order_id INT, from_status STRING, to_status STRING,
  changed_at TIMESTAMP,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);
