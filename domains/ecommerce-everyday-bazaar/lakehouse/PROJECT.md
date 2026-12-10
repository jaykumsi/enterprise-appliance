# Everyday Bazaar: lakehouse project

Dataset guide: [README.md](README.md). Catalog: `everyday_bazaar`.

## Goal

Build a Bronze → Silver → Gold pipeline for Everyday Bazaar and answer the business questions below from Gold.

## Part 1: Bronze and Silver (scripts provided)

Run `sql/01` to `sql/04`. Then check:

- Row counts in Bronze and Silver match the table counts in the README.
- Running `02_bronze_load.sql` and `04_silver_cdc_merge.sql` a second time changes nothing.
- Every foreign key in Silver finds its parent row (write one anti-join per relationship).

## Part 2: Data quality checks

Write one query per rule that returns the rows breaking it. All should return zero rows on this data.

- `customers`: Unique: `customer_code`; `customer_name` is not blank
- `sellers`: Unique: `seller_code`; `seller_name` is not blank
- `products`: Unique: `sku`; `unit_price > 0`; `product_name` is not blank
- `orders`: Unique: `order_reference`; `sales_channel IN ('A','B','C')`; `order_status IN ('Open','Closed','Pending')`; `order_total >= 0`; `item_count > 0`; `parent_order_id IS NULL OR parent_order_id <> order_id`; `order_reference` is not blank
- `order_items`: Unique: `order_id, product_id`; `quantity > 0`; `unit_price >= 0`
- `payments`: `payment_method IN ('Card','Wallet','GiftCard','COD')`; `paid_amount > 0`; `payment_method` is not blank
- `categories`: Unique: `category_name`
- `seller_products`: Unique: `seller_id, product_id`; Unique: `seller_sku`; `stock_units >= 0`
- `customer_addresses`: Unique: `customer_id, address_type`
- `shipments`: Unique: `order_id`; `delivery_method IN ('Standard','Express','Locker')`; `shipment_status IN ('Delivered','InTransit')`; `delivered_at IS NULL OR delivered_at > shipped_at`
- `returns`: Unique: `order_item_id`; `return_quantity > 0`; `return_status IN ('Refunded','Rejected','Requested')`; `(return_status = 'Refunded' AND refund_amount IS NOT NULL) OR (return_status <> 'Refunded' AND refund_amount IS NULL)`
- `product_reviews`: Unique: `order_item_id`; `rating BETWEEN 1 AND 5`
- `coupons`: Unique: `coupon_code`; `discount_percent BETWEEN 0 AND 100`; `end_date >= start_date`
- `order_coupons`: Unique: `order_id`; `discount_amount >= 0`
- `seller_payouts`: Unique: `seller_id, payout_month`; `gross_sales >= 0`; `commission_amount >= 0`
- `order_status_history`: Unique: `order_id, to_status`; `to_status IN ('Pending','Open','Closed')`; `from_status IS NULL OR from_status IN ('Pending','Open')`

## Part 3: Gold tables (`everyday_bazaar.gold`)

Create each table, then fill it from Silver with `INSERT OVERWRITE` or `MERGE`. Exclude soft-deleted rows.

| Table | Grain and contents |
|---|---|
| `dim_customer` | One row per customer with first order date, order count and lifetime value. |
| `dim_seller` | One row per seller with department, order count and sales. |
| `fact_order` | One row per order: customer, seller, channel, status, order total, line value and paid amount. Partition by order date. |
| `fact_hourly_orders` | One row per order date and hour: orders, items and order total. |
| `fact_seller_month` | One row per seller and month: orders, gross sales, commission, net payout, returns. |
| `fact_review` | One row per review with product category, brand, rating and whether the line was returned. |

## Part 4: Reports

Answer from Gold where you can. Save each query as `sql/report_NN.sql`.

1. Daily order count and order total for 2024, and the 10 busiest days. Check that Bazaar Days (16–17 July) stand out.
2. Orders by hour of day and day of week, to show the evening and weekend peaks.
3. Repeat-buyer rate by month: customers whose order that month was not their first.
4. Seller league table by department: orders, sales and average order value.
5. Payment reconciliation by status and payment method. Open cash-on-delivery (COD) orders are expected to be unpaid.
6. Return rate by department and category; the 10 most-returned products.
7. Coupon performance: orders, discount given and average order value per coupon. Check Bazaar Days.
8. Seller payout reconciliation: recompute `gross_sales` from Orders and compare with `seller_payouts`.
9. Delivery time (`placed_at` to `delivered_at`) by delivery method and month.

## Part 5: Change data (stretch)

Create a `batch_002` file for one table with a few `U` rows (a later `source_updated_at`), one `D` row and one repeated row from batch 001. Load it, rerun the merge and show the Change Data Feed with `table_changes('everyday_bazaar.silver.<table>', 1)`.

## What to submit

- Your Gold DDL and transform SQL.
- The data-quality and report queries, with a screenshot or export of each result.
- A short note on one design decision (for example, how you avoided double-counting).
