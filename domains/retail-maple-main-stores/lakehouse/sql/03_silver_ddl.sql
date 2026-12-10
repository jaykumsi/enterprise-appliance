-- Maple & Main Stores: Silver tables. Typed, deduplicated current state per business key.
-- Change Data Feed keeps row-level history for downstream Gold jobs.
CREATE SCHEMA IF NOT EXISTS maple_main_stores.silver;

CREATE TABLE IF NOT EXISTS maple_main_stores.silver.customers (
  customer_id INT NOT NULL, customer_name STRING, customer_code STRING, region STRING,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS maple_main_stores.silver.products (
  product_id INT NOT NULL, product_name STRING, sku STRING, unit_price DECIMAL(12,2),
  stock_quantity INT,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS maple_main_stores.silver.orders (
  order_id INT NOT NULL, customer_id INT, order_reference STRING, sales_channel STRING,
  order_status STRING, order_total DECIMAL(12,2), package_count INT, order_date DATE,
  placed_at TIMESTAMP, recorded_at TIMESTAMP, note STRING, backup_note STRING,
  parent_order_id INT,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS maple_main_stores.silver.order_items (
  order_item_id INT NOT NULL, order_id INT, product_id INT, quantity INT,
  unit_price DECIMAL(12,2),
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS maple_main_stores.silver.payments (
  payment_id INT NOT NULL, order_id INT, payment_reference STRING,
  paid_amount DECIMAL(12,2), payment_date DATE,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS maple_main_stores.silver.stores (
  store_id INT NOT NULL, store_name STRING, store_code STRING, city STRING,
  state STRING, region STRING, store_format STRING, opened_date DATE,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS maple_main_stores.silver.employees (
  employee_id INT NOT NULL, store_id INT, manager_employee_id INT, first_name STRING,
  last_name STRING, job_title STRING, email STRING, hire_date DATE,
  termination_date DATE, employment_status STRING,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS maple_main_stores.silver.product_categories (
  category_id INT NOT NULL, category_name STRING, parent_category_id INT,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS maple_main_stores.silver.product_attributes (
  product_id INT NOT NULL, category_id INT, brand STRING, color STRING,
  launch_date DATE, is_active BOOLEAN,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS maple_main_stores.silver.customer_addresses (
  address_id INT NOT NULL, customer_id INT, address_type STRING, line1 STRING,
  line2 STRING, city STRING, state STRING, postal_code STRING, country_code STRING,
  is_primary BOOLEAN,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS maple_main_stores.silver.loyalty_members (
  loyalty_id INT NOT NULL, customer_id INT, loyalty_number STRING, tier STRING,
  points_balance INT, enrolled_date DATE,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS maple_main_stores.silver.order_fulfillments (
  fulfillment_id INT NOT NULL, order_id INT, store_id INT, fulfillment_type STRING,
  carrier_name STRING, tracking_number STRING, shipped_date DATE, delivered_date DATE,
  fulfillment_status STRING,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS maple_main_stores.silver.returns (
  return_id INT NOT NULL, order_item_id INT, return_date DATE, return_quantity INT,
  return_reason STRING, refund_amount DECIMAL(12,2),
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS maple_main_stores.silver.product_reviews (
  review_id INT NOT NULL, order_item_id INT, product_id INT, customer_id INT,
  rating INT, review_title STRING, review_date DATE,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS maple_main_stores.silver.promotions (
  promotion_id INT NOT NULL, promotion_code STRING, promotion_name STRING,
  discount_percent DECIMAL(5,2), start_date DATE, end_date DATE,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS maple_main_stores.silver.order_promotions (
  order_promotion_id INT NOT NULL, order_id INT, promotion_id INT,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS maple_main_stores.silver.store_inventory (
  inventory_id INT NOT NULL, store_id INT, product_id INT, quantity_on_hand INT,
  reorder_level INT, snapshot_date DATE,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS maple_main_stores.silver.order_status_history (
  status_history_id INT NOT NULL, order_id INT, from_status STRING, to_status STRING,
  changed_at TIMESTAMP,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);
