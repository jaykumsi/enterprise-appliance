# Maple & Main Stores: lakehouse project

Dataset guide: [README.md](README.md). Catalog: `maple_main_stores`.

## Goal

Build a Bronze → Silver → Gold pipeline for Maple & Main Stores and answer the business questions below from Gold.

## Part 1: Bronze and Silver (scripts provided)

Run `sql/01` to `sql/04`. Then check:

- Row counts in Bronze and Silver match the table counts in the README.
- Running `02_bronze_load.sql` and `04_silver_cdc_merge.sql` a second time changes nothing.
- Every foreign key in Silver finds its parent row (write one anti-join per relationship).

## Part 2: Data quality checks

Write one query per rule that returns the rows breaking it. All should return zero rows on this data.

- `customers`: Unique: `customer_code`; `customer_name` is not blank
- `products`: Unique: `sku`; `unit_price >= 0`; `stock_quantity >= 0`; `product_name` is not blank
- `orders`: Unique: `order_reference`; `sales_channel IN ('A','B','C')`; `order_status IN ('Open','Closed','Pending')`; `order_total >= 0`; `package_count > 0`; `parent_order_id IS NULL OR parent_order_id <> order_id`; `order_reference` is not blank
- `order_items`: Unique: `order_id, product_id`; `quantity > 0`; `unit_price >= 0`
- `payments`: Unique: `payment_reference`; `paid_amount > 0`; `payment_reference` is not blank
- `stores`: Unique: `store_code`; `store_format IN ('Flagship','Standard','Outlet')`
- `employees`: Unique: `email`; `employment_status IN ('Active','OnLeave','Terminated')`; `termination_date IS NULL OR termination_date >= hire_date`; `manager_employee_id IS NULL OR manager_employee_id <> employee_id`
- `product_categories`: Unique: `category_name`
- `customer_addresses`: Unique: `customer_id, address_type`
- `loyalty_members`: Unique: `customer_id`; Unique: `loyalty_number`; `tier IN ('Bronze','Silver','Gold')`; `points_balance >= 0`
- `order_fulfillments`: Unique: `order_id`; `fulfillment_type IN ('InStore','Ship')`; `fulfillment_status IN ('Completed','Delivered','InTransit')`; `delivered_date IS NULL OR delivered_date >= shipped_date`
- `returns`: Unique: `order_item_id`; `return_quantity > 0`; `refund_amount >= 0`
- `product_reviews`: Unique: `order_item_id`; `rating BETWEEN 1 AND 5`
- `promotions`: Unique: `promotion_code`; `discount_percent BETWEEN 0 AND 100`; `end_date >= start_date`
- `order_promotions`: Unique: `order_id`
- `store_inventory`: Unique: `store_id, product_id`; `quantity_on_hand >= 0`; `reorder_level >= 0`
- `order_status_history`: Unique: `order_id, to_status`; `to_status IN ('Pending','Open','Closed')`; `from_status IS NULL OR from_status IN ('Pending','Open')`

## Part 3: Gold tables (`maple_main_stores.gold`)

Create each table, then fill it from Silver with `INSERT OVERWRITE` or `MERGE`. Exclude soft-deleted rows.

| Table | Grain and contents |
|---|---|
| `dim_customer` | One row per customer with region, first and latest order date, order count and lifetime order total. |
| `dim_product` | One row per product with current catalog price and stock quantity. |
| `fact_order` | One row per order: channel, status, order total, sum of line values, amount paid and balance due. |
| `fact_daily_sales` | One row per order date and sales channel: order count, units, order total and amount paid. |
| `dim_store` | One row per store with format, region, active staff count and stock units on hand. |
| `fact_returns` | One row per returned line with product category, reason, refund and days from delivery. |

## Part 4: Reports

Answer from Gold where you can. Save each query as `sql/report_NN.sql`.

1. Monthly order total by sales channel (A = web, B = store, C = phone) for 2024.
2. Top 10 products by line revenue (Quantity × line `unit_price`). Use the historical line price, not the current catalog price.
3. Payment reconciliation: for each order status, count orders that are fully paid, partly paid and unpaid. Closed should be fully paid, Open partly paid, Pending unpaid; list any exceptions.
4. Orders whose total does not equal the sum of their line values.
5. Customers with no orders, and customers with three or more orders (repeat buyers).
6. Return rate and refund value by product category; flag categories above 8%.
7. Average rating per product with at least five reviews, and how returned lines rate compared with kept ones.
8. Loyalty tier mix: members per tier and their share of Closed order value. Check points_balance against Orders.
9. Revenue uplift during each promotion window compared with the four weeks before it.

## Part 5: Change data (stretch)

Create a `batch_002` file for one table with a few `U` rows (a later `source_updated_at`), one `D` row and one repeated row from batch 001. Load it, rerun the merge and show the Change Data Feed with `table_changes('maple_main_stores.silver.<table>', 1)`.

## What to submit

- Your Gold DDL and transform SQL.
- The data-quality and report queries, with a screenshot or export of each result.
- A short note on one design decision (for example, how you avoided double-counting).
