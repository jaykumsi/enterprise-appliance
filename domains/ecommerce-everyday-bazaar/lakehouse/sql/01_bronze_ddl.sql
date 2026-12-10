-- Everyday Bazaar: Bronze tables (Databricks / Spark SQL).
-- Replace `everyday_bazaar` if you use another catalog.
CREATE CATALOG IF NOT EXISTS everyday_bazaar;
CREATE SCHEMA IF NOT EXISTS everyday_bazaar.landing;
CREATE VOLUME IF NOT EXISTS everyday_bazaar.landing.source_data;
CREATE SCHEMA IF NOT EXISTS everyday_bazaar.bronze;

-- Bronze keeps every source value as a string, plus the CDC envelope and load metadata.
-- Typing and validation happen in Silver.

CREATE TABLE IF NOT EXISTS everyday_bazaar.bronze.customers (
  customer_id STRING, customer_name STRING, customer_code STRING, region STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS everyday_bazaar.bronze.sellers (
  seller_id STRING, seller_name STRING, seller_code STRING, department STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS everyday_bazaar.bronze.products (
  product_id STRING, product_name STRING, sku STRING, unit_price STRING,
  department STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS everyday_bazaar.bronze.orders (
  order_id STRING, customer_id STRING, order_reference STRING, sales_channel STRING,
  order_status STRING, order_total STRING, item_count STRING, order_date STRING,
  placed_at STRING, recorded_at STRING, note STRING, backup_note STRING,
  parent_order_id STRING, seller_id STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS everyday_bazaar.bronze.order_items (
  order_item_id STRING, order_id STRING, product_id STRING, quantity STRING,
  unit_price STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS everyday_bazaar.bronze.payments (
  payment_id STRING, order_id STRING, payment_method STRING, paid_amount STRING,
  paid_at STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS everyday_bazaar.bronze.categories (
  category_id STRING, category_name STRING, department STRING, parent_category_id STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS everyday_bazaar.bronze.product_listings (
  product_id STRING, category_id STRING, brand STRING, color STRING,
  listed_date STRING, is_active STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS everyday_bazaar.bronze.seller_products (
  seller_product_id STRING, seller_id STRING, product_id STRING, seller_sku STRING,
  stock_units STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS everyday_bazaar.bronze.customer_addresses (
  address_id STRING, customer_id STRING, address_type STRING, line1 STRING,
  line2 STRING, city STRING, state STRING, postal_code STRING, country_code STRING,
  is_primary STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS everyday_bazaar.bronze.shipments (
  shipment_id STRING, order_id STRING, address_id STRING, carrier_name STRING,
  delivery_method STRING, shipped_at STRING, delivered_at STRING, shipment_status STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS everyday_bazaar.bronze.returns (
  return_id STRING, order_item_id STRING, requested_at STRING, return_quantity STRING,
  return_reason STRING, return_status STRING, refund_amount STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS everyday_bazaar.bronze.product_reviews (
  review_id STRING, order_item_id STRING, product_id STRING, customer_id STRING,
  rating STRING, review_title STRING, review_date STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS everyday_bazaar.bronze.coupons (
  coupon_id STRING, coupon_code STRING, description STRING, discount_percent STRING,
  start_date STRING, end_date STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS everyday_bazaar.bronze.order_coupons (
  order_coupon_id STRING, order_id STRING, coupon_id STRING, discount_amount STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS everyday_bazaar.bronze.seller_payouts (
  payout_id STRING, seller_id STRING, payout_month STRING, gross_sales STRING,
  commission_percent STRING, commission_amount STRING, net_payout STRING,
  paid_date STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS everyday_bazaar.bronze.order_status_history (
  status_history_id STRING, order_id STRING, from_status STRING, to_status STRING,
  changed_at STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;
