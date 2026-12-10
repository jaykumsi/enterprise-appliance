-- Maple & Main Stores: load the landing files into Bronze.
-- Upload the csv/, json/ and parquet/ folders to /Volumes/maple_main_stores/landing/source_data/
-- (or change the path prefix below to your landing location).
--
-- Tables are deliberately routed through different formats so you practise all three.
-- Every table exists in every format: swap the folder and FILEFORMAT to change it.
-- Columns are cast to STRING explicitly, so typed Parquet/JSON values land safely.
-- COPY INTO skips files it has already loaded ('force'='false'), so reruns are safe.

COPY INTO maple_main_stores.bronze.customers
FROM (
  SELECT
    CAST(customer_id AS STRING) customer_id,
    CAST(customer_name AS STRING) customer_name,
    CAST(customer_code AS STRING) customer_code, CAST(region AS STRING) region, op,
    source_updated_at, source_system, source_batch_id,
    current_timestamp() bronze_ingested_at, _metadata.file_path source_file
  FROM '/Volumes/maple_main_stores/landing/source_data/csv/customers'
)
FILEFORMAT = CSV FORMAT_OPTIONS ('header'='true') COPY_OPTIONS ('force'='false');

COPY INTO maple_main_stores.bronze.products
FROM (
  SELECT
    CAST(product_id AS STRING) product_id, CAST(product_name AS STRING) product_name,
    CAST(sku AS STRING) sku, CAST(unit_price AS STRING) unit_price,
    CAST(stock_quantity AS STRING) stock_quantity, op, source_updated_at,
    source_system, source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/maple_main_stores/landing/source_data/json/products'
)
FILEFORMAT = JSON COPY_OPTIONS ('force'='false');

COPY INTO maple_main_stores.bronze.orders
FROM (
  SELECT
    CAST(order_id AS STRING) order_id, CAST(customer_id AS STRING) customer_id,
    CAST(order_reference AS STRING) order_reference,
    CAST(sales_channel AS STRING) sales_channel,
    CAST(order_status AS STRING) order_status, CAST(order_total AS STRING) order_total,
    CAST(package_count AS STRING) package_count, CAST(order_date AS STRING) order_date,
    CAST(placed_at AS STRING) placed_at, CAST(recorded_at AS STRING) recorded_at,
    CAST(note AS STRING) note, CAST(backup_note AS STRING) backup_note,
    CAST(parent_order_id AS STRING) parent_order_id, op, source_updated_at,
    source_system, source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/maple_main_stores/landing/source_data/parquet/orders'
)
FILEFORMAT = PARQUET COPY_OPTIONS ('force'='false');

COPY INTO maple_main_stores.bronze.order_items
FROM (
  SELECT
    CAST(order_item_id AS STRING) order_item_id, CAST(order_id AS STRING) order_id,
    CAST(product_id AS STRING) product_id, CAST(quantity AS STRING) quantity,
    CAST(unit_price AS STRING) unit_price, op, source_updated_at, source_system,
    source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/maple_main_stores/landing/source_data/csv/order_items'
)
FILEFORMAT = CSV FORMAT_OPTIONS ('header'='true') COPY_OPTIONS ('force'='false');

COPY INTO maple_main_stores.bronze.payments
FROM (
  SELECT
    CAST(payment_id AS STRING) payment_id, CAST(order_id AS STRING) order_id,
    CAST(payment_reference AS STRING) payment_reference,
    CAST(paid_amount AS STRING) paid_amount, CAST(payment_date AS STRING) payment_date,
    op, source_updated_at, source_system, source_batch_id,
    current_timestamp() bronze_ingested_at, _metadata.file_path source_file
  FROM '/Volumes/maple_main_stores/landing/source_data/json/payments'
)
FILEFORMAT = JSON COPY_OPTIONS ('force'='false');

COPY INTO maple_main_stores.bronze.stores
FROM (
  SELECT
    CAST(store_id AS STRING) store_id, CAST(store_name AS STRING) store_name,
    CAST(store_code AS STRING) store_code, CAST(city AS STRING) city,
    CAST(state AS STRING) state, CAST(region AS STRING) region,
    CAST(store_format AS STRING) store_format, CAST(opened_date AS STRING) opened_date,
    op, source_updated_at, source_system, source_batch_id,
    current_timestamp() bronze_ingested_at, _metadata.file_path source_file
  FROM '/Volumes/maple_main_stores/landing/source_data/parquet/stores'
)
FILEFORMAT = PARQUET COPY_OPTIONS ('force'='false');

COPY INTO maple_main_stores.bronze.employees
FROM (
  SELECT
    CAST(employee_id AS STRING) employee_id, CAST(store_id AS STRING) store_id,
    CAST(manager_employee_id AS STRING) manager_employee_id,
    CAST(first_name AS STRING) first_name, CAST(last_name AS STRING) last_name,
    CAST(job_title AS STRING) job_title, CAST(email AS STRING) email,
    CAST(hire_date AS STRING) hire_date,
    CAST(termination_date AS STRING) termination_date,
    CAST(employment_status AS STRING) employment_status, op, source_updated_at,
    source_system, source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/maple_main_stores/landing/source_data/csv/employees'
)
FILEFORMAT = CSV FORMAT_OPTIONS ('header'='true') COPY_OPTIONS ('force'='false');

COPY INTO maple_main_stores.bronze.product_categories
FROM (
  SELECT
    CAST(category_id AS STRING) category_id,
    CAST(category_name AS STRING) category_name,
    CAST(parent_category_id AS STRING) parent_category_id, op, source_updated_at,
    source_system, source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/maple_main_stores/landing/source_data/json/product_categories'
)
FILEFORMAT = JSON COPY_OPTIONS ('force'='false');

COPY INTO maple_main_stores.bronze.product_attributes
FROM (
  SELECT
    CAST(product_id AS STRING) product_id, CAST(category_id AS STRING) category_id,
    CAST(brand AS STRING) brand, CAST(color AS STRING) color,
    CAST(launch_date AS STRING) launch_date, CAST(is_active AS STRING) is_active, op,
    source_updated_at, source_system, source_batch_id,
    current_timestamp() bronze_ingested_at, _metadata.file_path source_file
  FROM '/Volumes/maple_main_stores/landing/source_data/parquet/product_attributes'
)
FILEFORMAT = PARQUET COPY_OPTIONS ('force'='false');

COPY INTO maple_main_stores.bronze.customer_addresses
FROM (
  SELECT
    CAST(address_id AS STRING) address_id, CAST(customer_id AS STRING) customer_id,
    CAST(address_type AS STRING) address_type, CAST(line1 AS STRING) line1,
    CAST(line2 AS STRING) line2, CAST(city AS STRING) city,
    CAST(state AS STRING) state, CAST(postal_code AS STRING) postal_code,
    CAST(country_code AS STRING) country_code, CAST(is_primary AS STRING) is_primary,
    op, source_updated_at, source_system, source_batch_id,
    current_timestamp() bronze_ingested_at, _metadata.file_path source_file
  FROM '/Volumes/maple_main_stores/landing/source_data/csv/customer_addresses'
)
FILEFORMAT = CSV FORMAT_OPTIONS ('header'='true') COPY_OPTIONS ('force'='false');

COPY INTO maple_main_stores.bronze.loyalty_members
FROM (
  SELECT
    CAST(loyalty_id AS STRING) loyalty_id, CAST(customer_id AS STRING) customer_id,
    CAST(loyalty_number AS STRING) loyalty_number, CAST(tier AS STRING) tier,
    CAST(points_balance AS STRING) points_balance,
    CAST(enrolled_date AS STRING) enrolled_date, op, source_updated_at, source_system,
    source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/maple_main_stores/landing/source_data/json/loyalty_members'
)
FILEFORMAT = JSON COPY_OPTIONS ('force'='false');

COPY INTO maple_main_stores.bronze.order_fulfillments
FROM (
  SELECT
    CAST(fulfillment_id AS STRING) fulfillment_id, CAST(order_id AS STRING) order_id,
    CAST(store_id AS STRING) store_id,
    CAST(fulfillment_type AS STRING) fulfillment_type,
    CAST(carrier_name AS STRING) carrier_name,
    CAST(tracking_number AS STRING) tracking_number,
    CAST(shipped_date AS STRING) shipped_date,
    CAST(delivered_date AS STRING) delivered_date,
    CAST(fulfillment_status AS STRING) fulfillment_status, op, source_updated_at,
    source_system, source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/maple_main_stores/landing/source_data/parquet/order_fulfillments'
)
FILEFORMAT = PARQUET COPY_OPTIONS ('force'='false');

COPY INTO maple_main_stores.bronze.returns
FROM (
  SELECT
    CAST(return_id AS STRING) return_id, CAST(order_item_id AS STRING) order_item_id,
    CAST(return_date AS STRING) return_date,
    CAST(return_quantity AS STRING) return_quantity,
    CAST(return_reason AS STRING) return_reason,
    CAST(refund_amount AS STRING) refund_amount, op, source_updated_at, source_system,
    source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/maple_main_stores/landing/source_data/csv/returns'
)
FILEFORMAT = CSV FORMAT_OPTIONS ('header'='true') COPY_OPTIONS ('force'='false');

COPY INTO maple_main_stores.bronze.product_reviews
FROM (
  SELECT
    CAST(review_id AS STRING) review_id, CAST(order_item_id AS STRING) order_item_id,
    CAST(product_id AS STRING) product_id, CAST(customer_id AS STRING) customer_id,
    CAST(rating AS STRING) rating, CAST(review_title AS STRING) review_title,
    CAST(review_date AS STRING) review_date, op, source_updated_at, source_system,
    source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/maple_main_stores/landing/source_data/json/product_reviews'
)
FILEFORMAT = JSON COPY_OPTIONS ('force'='false');

COPY INTO maple_main_stores.bronze.promotions
FROM (
  SELECT
    CAST(promotion_id AS STRING) promotion_id,
    CAST(promotion_code AS STRING) promotion_code,
    CAST(promotion_name AS STRING) promotion_name,
    CAST(discount_percent AS STRING) discount_percent,
    CAST(start_date AS STRING) start_date, CAST(end_date AS STRING) end_date, op,
    source_updated_at, source_system, source_batch_id,
    current_timestamp() bronze_ingested_at, _metadata.file_path source_file
  FROM '/Volumes/maple_main_stores/landing/source_data/parquet/promotions'
)
FILEFORMAT = PARQUET COPY_OPTIONS ('force'='false');

COPY INTO maple_main_stores.bronze.order_promotions
FROM (
  SELECT
    CAST(order_promotion_id AS STRING) order_promotion_id,
    CAST(order_id AS STRING) order_id, CAST(promotion_id AS STRING) promotion_id, op,
    source_updated_at, source_system, source_batch_id,
    current_timestamp() bronze_ingested_at, _metadata.file_path source_file
  FROM '/Volumes/maple_main_stores/landing/source_data/csv/order_promotions'
)
FILEFORMAT = CSV FORMAT_OPTIONS ('header'='true') COPY_OPTIONS ('force'='false');

COPY INTO maple_main_stores.bronze.store_inventory
FROM (
  SELECT
    CAST(inventory_id AS STRING) inventory_id, CAST(store_id AS STRING) store_id,
    CAST(product_id AS STRING) product_id,
    CAST(quantity_on_hand AS STRING) quantity_on_hand,
    CAST(reorder_level AS STRING) reorder_level,
    CAST(snapshot_date AS STRING) snapshot_date, op, source_updated_at, source_system,
    source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/maple_main_stores/landing/source_data/json/store_inventory'
)
FILEFORMAT = JSON COPY_OPTIONS ('force'='false');

COPY INTO maple_main_stores.bronze.order_status_history
FROM (
  SELECT
    CAST(status_history_id AS STRING) status_history_id,
    CAST(order_id AS STRING) order_id, CAST(from_status AS STRING) from_status,
    CAST(to_status AS STRING) to_status, CAST(changed_at AS STRING) changed_at, op,
    source_updated_at, source_system, source_batch_id,
    current_timestamp() bronze_ingested_at, _metadata.file_path source_file
  FROM '/Volumes/maple_main_stores/landing/source_data/parquet/order_status_history'
)
FILEFORMAT = PARQUET COPY_OPTIONS ('force'='false');

-- Row counts after the initial load.
SELECT 'customers' table_name, count(*) row_count FROM maple_main_stores.bronze.customers
UNION ALL
SELECT 'products' table_name, count(*) row_count FROM maple_main_stores.bronze.products
UNION ALL
SELECT 'orders' table_name, count(*) row_count FROM maple_main_stores.bronze.orders
UNION ALL
SELECT 'order_items' table_name, count(*) row_count FROM maple_main_stores.bronze.order_items
UNION ALL
SELECT 'payments' table_name, count(*) row_count FROM maple_main_stores.bronze.payments
UNION ALL
SELECT 'stores' table_name, count(*) row_count FROM maple_main_stores.bronze.stores
UNION ALL
SELECT 'employees' table_name, count(*) row_count FROM maple_main_stores.bronze.employees
UNION ALL
SELECT 'product_categories' table_name, count(*) row_count FROM maple_main_stores.bronze.product_categories
UNION ALL
SELECT 'product_attributes' table_name, count(*) row_count FROM maple_main_stores.bronze.product_attributes
UNION ALL
SELECT 'customer_addresses' table_name, count(*) row_count FROM maple_main_stores.bronze.customer_addresses
UNION ALL
SELECT 'loyalty_members' table_name, count(*) row_count FROM maple_main_stores.bronze.loyalty_members
UNION ALL
SELECT 'order_fulfillments' table_name, count(*) row_count FROM maple_main_stores.bronze.order_fulfillments
UNION ALL
SELECT 'returns' table_name, count(*) row_count FROM maple_main_stores.bronze.returns
UNION ALL
SELECT 'product_reviews' table_name, count(*) row_count FROM maple_main_stores.bronze.product_reviews
UNION ALL
SELECT 'promotions' table_name, count(*) row_count FROM maple_main_stores.bronze.promotions
UNION ALL
SELECT 'order_promotions' table_name, count(*) row_count FROM maple_main_stores.bronze.order_promotions
UNION ALL
SELECT 'store_inventory' table_name, count(*) row_count FROM maple_main_stores.bronze.store_inventory
UNION ALL
SELECT 'order_status_history' table_name, count(*) row_count FROM maple_main_stores.bronze.order_status_history;
