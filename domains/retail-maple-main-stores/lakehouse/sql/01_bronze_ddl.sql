-- Maple & Main Stores: Bronze tables (Databricks / Spark SQL).
-- Replace `maple_main_stores` if you use another catalog.
CREATE CATALOG IF NOT EXISTS maple_main_stores;
CREATE SCHEMA IF NOT EXISTS maple_main_stores.landing;
CREATE VOLUME IF NOT EXISTS maple_main_stores.landing.source_data;
CREATE SCHEMA IF NOT EXISTS maple_main_stores.bronze;

-- Bronze keeps every source value as a string, plus the CDC envelope and load metadata.
-- Typing and validation happen in Silver.

CREATE TABLE IF NOT EXISTS maple_main_stores.bronze.customers (
  customer_id STRING, customer_name STRING, customer_code STRING, region STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS maple_main_stores.bronze.products (
  product_id STRING, product_name STRING, sku STRING, unit_price STRING,
  stock_quantity STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS maple_main_stores.bronze.orders (
  order_id STRING, customer_id STRING, order_reference STRING, sales_channel STRING,
  order_status STRING, order_total STRING, package_count STRING, order_date STRING,
  placed_at STRING, recorded_at STRING, note STRING, backup_note STRING,
  parent_order_id STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS maple_main_stores.bronze.order_items (
  order_item_id STRING, order_id STRING, product_id STRING, quantity STRING,
  unit_price STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS maple_main_stores.bronze.payments (
  payment_id STRING, order_id STRING, payment_reference STRING, paid_amount STRING,
  payment_date STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS maple_main_stores.bronze.stores (
  store_id STRING, store_name STRING, store_code STRING, city STRING, state STRING,
  region STRING, store_format STRING, opened_date STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS maple_main_stores.bronze.employees (
  employee_id STRING, store_id STRING, manager_employee_id STRING, first_name STRING,
  last_name STRING, job_title STRING, email STRING, hire_date STRING,
  termination_date STRING, employment_status STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS maple_main_stores.bronze.product_categories (
  category_id STRING, category_name STRING, parent_category_id STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS maple_main_stores.bronze.product_attributes (
  product_id STRING, category_id STRING, brand STRING, color STRING,
  launch_date STRING, is_active STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS maple_main_stores.bronze.customer_addresses (
  address_id STRING, customer_id STRING, address_type STRING, line1 STRING,
  line2 STRING, city STRING, state STRING, postal_code STRING, country_code STRING,
  is_primary STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS maple_main_stores.bronze.loyalty_members (
  loyalty_id STRING, customer_id STRING, loyalty_number STRING, tier STRING,
  points_balance STRING, enrolled_date STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS maple_main_stores.bronze.order_fulfillments (
  fulfillment_id STRING, order_id STRING, store_id STRING, fulfillment_type STRING,
  carrier_name STRING, tracking_number STRING, shipped_date STRING,
  delivered_date STRING, fulfillment_status STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS maple_main_stores.bronze.returns (
  return_id STRING, order_item_id STRING, return_date STRING, return_quantity STRING,
  return_reason STRING, refund_amount STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS maple_main_stores.bronze.product_reviews (
  review_id STRING, order_item_id STRING, product_id STRING, customer_id STRING,
  rating STRING, review_title STRING, review_date STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS maple_main_stores.bronze.promotions (
  promotion_id STRING, promotion_code STRING, promotion_name STRING,
  discount_percent STRING, start_date STRING, end_date STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS maple_main_stores.bronze.order_promotions (
  order_promotion_id STRING, order_id STRING, promotion_id STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS maple_main_stores.bronze.store_inventory (
  inventory_id STRING, store_id STRING, product_id STRING, quantity_on_hand STRING,
  reorder_level STRING, snapshot_date STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS maple_main_stores.bronze.order_status_history (
  status_history_id STRING, order_id STRING, from_status STRING, to_status STRING,
  changed_at STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;
