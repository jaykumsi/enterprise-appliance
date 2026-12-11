# Full practice data — maplemain_stores_full.py

[All topics](README.md)

The full Maple & Main Stores source system: the same 18 tables and rows as the SQL Server scripts and the lakehouse files, as Python lists of dicts. Copy [maplemain_stores_full.py](maplemain_stores_full.py) next to your answer file and use `from maplemain_stores_full import *`. Columns are snake_case; money is float, flags are bool, dates and timestamps are ISO strings (`datetime.fromisoformat` reads them) and missing values are `None`.

**18 tables, 3,276 rows.**

## How the tables join

Each line is child.column -> parent.column (many children to one parent).

```text
ORDERS.customer_id -> CUSTOMERS.customer_id
ORDERS.parent_order_id -> ORDERS.order_id
ORDER_ITEMS.order_id -> ORDERS.order_id
ORDER_ITEMS.product_id -> PRODUCTS.product_id
PAYMENTS.order_id -> ORDERS.order_id
EMPLOYEES.store_id -> STORES.store_id
EMPLOYEES.manager_employee_id -> EMPLOYEES.employee_id
PRODUCT_CATEGORIES.parent_category_id -> PRODUCT_CATEGORIES.category_id
PRODUCT_ATTRIBUTES.product_id -> PRODUCTS.product_id
PRODUCT_ATTRIBUTES.category_id -> PRODUCT_CATEGORIES.category_id
CUSTOMER_ADDRESSES.customer_id -> CUSTOMERS.customer_id
LOYALTY_MEMBERS.customer_id -> CUSTOMERS.customer_id
ORDER_FULFILLMENTS.order_id -> ORDERS.order_id
ORDER_FULFILLMENTS.store_id -> STORES.store_id
RETURNS.order_item_id -> ORDER_ITEMS.order_item_id
PRODUCT_REVIEWS.order_item_id -> ORDER_ITEMS.order_item_id
PRODUCT_REVIEWS.product_id -> PRODUCTS.product_id
PRODUCT_REVIEWS.customer_id -> CUSTOMERS.customer_id
ORDER_PROMOTIONS.order_id -> ORDERS.order_id
ORDER_PROMOTIONS.promotion_id -> PROMOTIONS.promotion_id
STORE_INVENTORY.store_id -> STORES.store_id
STORE_INVENTORY.product_id -> PRODUCTS.product_id
ORDER_STATUS_HISTORY.order_id -> ORDERS.order_id
```

| Table | Rows | What one row is |
|---|---:|---|
| [CUSTOMERS](#customers) | 100 | One customer can place many orders. |
| [PRODUCTS](#products) | 100 | Product catalog and current selling price; order lines retain their historical price. |
| [ORDERS](#orders) | 240 | The main business event. The optional parent ID links an event to a related earlier event. |
| [ORDER_ITEMS](#order_items) | 524 | Bridge between orders and products; an order can have multiple lines. |
| [PAYMENTS](#payments) | 260 | One order can have several payments, or none. |
| [STORES](#stores) | 25 | Physical stores, one per city. In-store orders are fulfilled by a store in the customer region. |
| [EMPLOYEES](#employees) | 125 | Staff. Each store has one Store Manager (manager_employee_id NULL) and the rest report to them. |
| [PRODUCT_CATEGORIES](#product_categories) | 12 | Two-level category tree: three departments (parent NULL) and their categories. |
| [PRODUCT_ATTRIBUTES](#product_attributes) | 100 | One row per product (1:1 with products): category, brand, color and launch date. |
| [CUSTOMER_ADDRESSES](#customer_addresses) | 130 | Postal addresses. Each customer has exactly one primary address (Shipping); about 30% also have a Billing address. |
| [LOYALTY_MEMBERS](#loyalty_members) | 63 | Loyalty programme. points_balance = whole dollars of the member's Closed 2024 order totals; tier Gold ≥ 1000, Silver ≥ 400, else Bronze. |
| [ORDER_FULFILLMENTS](#order_fulfillments) | 228 | How each non-Pending order was fulfilled. Store orders (channel B) are completed in store; web and phone orders ship from a store. Closed shipped orders are delivered, Open ones in transit. |
| [RETURNS](#returns) | 22 | Returned order lines (Closed orders only). refund_amount = return_quantity × the line unit_price; return_quantity never exceeds the line quantity. |
| [PRODUCT_REVIEWS](#product_reviews) | 68 | Verified-purchase reviews: product_id and customer_id always match the reviewed order line. |
| [PROMOTIONS](#promotions) | 12 | Marketing promotions. Order prices already include the discount. |
| [ORDER_PROMOTIONS](#order_promotions) | 95 | Promotion applied to an order (at most one). The order date always falls inside the promotion window. |
| [STORE_INVENTORY](#store_inventory) | 500 | Store shelf stock on 2025-01-01. Each store ranges 20 of the 100 products. |
| [ORDER_STATUS_HISTORY](#order_status_history) | 672 | Workflow history of orders: Pending → Open → Closed. The latest row per order matches its current status. |

## CUSTOMERS

100 rows. One customer can place many orders.

First 5 rows:

| customer_id | customer_name | customer_code | region |
|---|---|---|---|
| 1 | Olivia Bennett | CUS-000001 | North |
| 2 | Liam Shah | CUS-000002 | South |
| 3 | Emma Hughes | CUS-000003 | West |
| 4 | Noah Turner | CUS-000004 | East |
| 5 | Amelia Kim | CUS-000005 | South |

## PRODUCTS

100 rows. Product catalog and current selling price; order lines retain their historical price.

First 5 rows:

| product_id | product_name | sku | unit_price | stock_quantity |
|---|---|---|---|---|
| 1 | Cotton Bath Towel - Navy | HOME-00001 | 18.5 | 157 |
| 2 | Cotton Bath Towel - Sage | HOME-00002 | 18.5 | 160 |
| 3 | Cotton Bath Towel - Sand | HOME-00003 | 18.5 | 196 |
| 4 | Cotton Bath Towel - Slate | HOME-00004 | 18.5 | 58 |
| 5 | Cotton Bath Towel - Terracotta | HOME-00005 | 18.5 | 62 |

## ORDERS

240 rows. The main business event. The optional parent ID links an event to a related earlier event.

First 5 rows:

| order_id | customer_id | order_reference | sales_channel | order_status | order_total | package_count | order_date | placed_at | recorded_at | note | backup_note | parent_order_id |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 81 | RET-20240101-00001 | A | Closed | 43.9 | 1 | 2024-01-01 | 2024-01-01T17:06:10 | 2024-01-01T17:06:12+00:00 | Customer order; prices include any promotional discount | None | None |
| 2 | 60 | RET-20240102-00002 | A | Closed | 34.5 | 2 | 2024-01-02 | 2024-01-02T14:44:37 | 2024-01-02T14:45:47+00:00 | Customer order; prices include any promotional discount | None | None |
| 3 | 84 | RET-20240104-00003 | C | Closed | 46.85 | 2 | 2024-01-04 | 2024-01-04T15:52:03 | 2024-01-04T15:52:54+00:00 | Customer order; prices include any promotional discount | None | None |
| 4 | 93 | RET-20240105-00004 | B | Closed | 17.95 | 1 | 2024-01-05 | 2024-01-05T10:13:34 | 2024-01-05T10:14:31+00:00 | Customer order; prices include any promotional discount | None | None |
| 5 | 24 | RET-20240107-00005 | B | Closed | 74.0 | 1 | 2024-01-07 | 2024-01-07T16:09:29 | 2024-01-07T16:09:32+00:00 | Customer order; prices include any promotional discount | None | None |

## ORDER_ITEMS

524 rows. Bridge between orders and products; an order can have multiple lines.

First 5 rows:

| order_item_id | order_id | product_id | quantity | unit_price |
|---|---|---|---|---|
| 1 | 1 | 76 | 2 | 21.95 |
| 2 | 2 | 44 | 1 | 34.5 |
| 3 | 3 | 69 | 2 | 14.95 |
| 4 | 3 | 24 | 1 | 16.95 |
| 5 | 4 | 60 | 1 | 17.95 |

## PAYMENTS

260 rows. One order can have several payments, or none.

First 5 rows:

| payment_id | order_id | payment_reference | paid_amount | payment_date |
|---|---|---|---|---|
| 1 | 1 | PAY-000001-1 | 43.9 | 2024-01-02 |
| 2 | 2 | PAY-000002-1 | 34.5 | 2024-01-03 |
| 3 | 3 | PAY-000003-1 | 46.85 | 2024-01-05 |
| 4 | 4 | PAY-000004-1 | 17.95 | 2024-01-06 |
| 5 | 5 | PAY-000005-1 | 74.0 | 2024-01-08 |

## STORES

25 rows. Physical stores, one per city. In-store orders are fulfilled by a store in the customer region.

First 5 rows:

| store_id | store_name | store_code | city | state | region | store_format | opened_date |
|---|---|---|---|---|---|---|---|
| 1 | Maple & Main Chicago | ST-001 | Chicago | IL | North | Flagship | 2016-06-02 |
| 2 | Maple & Main Dallas | ST-002 | Dallas | TX | South | Flagship | 2014-09-15 |
| 3 | Maple & Main Seattle | ST-003 | Seattle | WA | West | Flagship | 2016-09-22 |
| 4 | Maple & Main Boston | ST-004 | Boston | MA | East | Standard | 2012-05-10 |
| 5 | Maple & Main Atlanta | ST-005 | Atlanta | GA | South | Standard | 2015-07-22 |

## EMPLOYEES

125 rows. Staff. Each store has one Store Manager (manager_employee_id NULL) and the rest report to them.

First 5 rows:

| employee_id | store_id | manager_employee_id | first_name | last_name | job_title | email | hire_date | termination_date | employment_status |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | None | Mia | Nguyen | Store Manager | mia.nguyen.1@maplemain.example.com | 2018-12-25 | None | Active |
| 2 | 1 | 1 | David | Clark | Stock Associate | david.clark.2@maplemain.example.com | 2018-07-25 | None | Active |
| 3 | 1 | 1 | Samuel | Rivera | Stock Associate | samuel.rivera.3@maplemain.example.com | 2019-01-31 | None | Active |
| 4 | 1 | 1 | Liam | Walker | Assistant Manager | liam.walker.4@maplemain.example.com | 2023-12-16 | None | Active |
| 5 | 1 | 1 | Elijah | Shah | Sales Associate | elijah.shah.5@maplemain.example.com | 2019-09-06 | None | Active |

## PRODUCT_CATEGORIES

12 rows. Two-level category tree: three departments (parent NULL) and their categories.

First 5 rows:

| category_id | category_name | parent_category_id |
|---|---|---|
| 1 | Home | None |
| 2 | Kitchen | None |
| 3 | Lifestyle | None |
| 4 | Bath & Towels | 1 |
| 5 | Home Decor | 1 |

## PRODUCT_ATTRIBUTES

100 rows. One row per product (1:1 with products): category, brand, color and launch date.

First 5 rows:

| product_id | category_id | brand | color | launch_date | is_active |
|---|---|---|---|---|---|
| 1 | 4 | Prairie Creek | Navy | 2023-05-21 | True |
| 2 | 4 | Prairie Creek | Sage | 2022-04-02 | True |
| 3 | 4 | Prairie Creek | Sand | 2021-05-21 | True |
| 4 | 4 | Prairie Creek | Slate | 2020-05-12 | True |
| 5 | 4 | Prairie Creek | Terracotta | 2020-06-16 | True |

## CUSTOMER_ADDRESSES

130 rows. Postal addresses. Each customer has exactly one primary address (Shipping); about 30% also have a Billing address.

First 5 rows:

| address_id | customer_id | address_type | line1 | line2 | city | state | postal_code | country_code | is_primary |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | Shipping | 9162 Madison Rd | None | Wichita | KS | 67283 | US | True |
| 2 | 1 | Billing | 8100 Church Ave | None | Raleigh | NC | 27689 | US | False |
| 3 | 2 | Shipping | 4160 Elm Blvd | None | Tulsa | OK | 74101 | US | True |
| 4 | 3 | Shipping | 4250 Madison Dr | None | Phoenix | AZ | 85044 | US | True |
| 5 | 4 | Shipping | 8975 Main Ct | None | Pittsburgh | PA | 15261 | US | True |

## LOYALTY_MEMBERS

63 rows. Loyalty programme. points_balance = whole dollars of the member's Closed 2024 order totals; tier Gold ≥ 1000, Silver ≥ 400, else Bronze.

First 5 rows:

| loyalty_id | customer_id | loyalty_number | tier | points_balance | enrolled_date |
|---|---|---|---|---|---|
| 1 | 1 | MM0700001 | Bronze | 57 | 2023-02-10 |
| 2 | 3 | MM0700003 | Bronze | 191 | 2021-03-05 |
| 3 | 7 | MM0700007 | Bronze | 315 | 2024-05-21 |
| 4 | 10 | MM0700010 | Bronze | 395 | 2023-06-08 |
| 5 | 11 | MM0700011 | Bronze | 349 | 2021-05-28 |

## ORDER_FULFILLMENTS

228 rows. How each non-Pending order was fulfilled. Store orders (channel B) are completed in store; web and phone orders ship from a store. Closed shipped orders are delivered, Open ones in transit.

First 5 rows:

| fulfillment_id | order_id | store_id | fulfillment_type | carrier_name | tracking_number | shipped_date | delivered_date | fulfillment_status |
|---|---|---|---|---|---|---|---|---|
| 1 | 1 | 18 | Ship | Summit Courier | 1MM000000001 | 2024-01-01 | 2024-01-03 | Delivered |
| 2 | 2 | 20 | Ship | Harbor Parcel | 1MM000000002 | 2024-01-03 | 2024-01-06 | Delivered |
| 3 | 3 | 5 | Ship | Harbor Parcel | 1MM000000003 | 2024-01-04 | 2024-01-09 | Delivered |
| 4 | 4 | 3 | InStore | None | None | 2024-01-05 | 2024-01-05 | Completed |
| 5 | 5 | 24 | InStore | None | None | 2024-01-07 | 2024-01-07 | Completed |

## RETURNS

22 rows. Returned order lines (Closed orders only). refund_amount = return_quantity × the line unit_price; return_quantity never exceeds the line quantity.

First 5 rows:

| return_id | order_item_id | return_date | return_quantity | return_reason | refund_amount |
|---|---|---|---|---|---|
| 1 | 7 | 2024-01-31 | 2 | Not as described | 49.9 |
| 2 | 9 | 2024-02-04 | 1 | Damaged in transit | 22.95 |
| 3 | 20 | 2024-02-06 | 1 | Wrong size | 6.5 |
| 4 | 23 | 2024-02-16 | 1 | Wrong size | 12.5 |
| 5 | 51 | 2024-02-23 | 1 | Wrong size | 18.5 |

## PRODUCT_REVIEWS

68 rows. Verified-purchase reviews: product_id and customer_id always match the reviewed order line.

First 5 rows:

| review_id | order_item_id | product_id | customer_id | rating | review_title | review_date |
|---|---|---|---|---|---|---|
| 1 | 2 | 44 | 60 | 5 | Love it | 2024-01-12 |
| 2 | 9 | 48 | 35 | 1 | Would not buy again | 2024-01-16 |
| 3 | 25 | 54 | 69 | 5 | Love it | 2024-01-24 |
| 4 | 27 | 41 | 25 | 5 | Love it | 2024-02-05 |
| 5 | 33 | 21 | 13 | 5 | Love it | 2024-02-24 |

## PROMOTIONS

12 rows. Marketing promotions. Order prices already include the discount.

First 5 rows:

| promotion_id | promotion_code | promotion_name | discount_percent | start_date | end_date |
|---|---|---|---|---|---|
| 1 | NEWYEAR24 | New Year Refresh | 10.0 | 2024-01-01 | 2024-01-14 |
| 2 | VALENTINE24 | Valentine Gifts | 15.0 | 2024-02-05 | 2024-02-14 |
| 3 | SPRING24 | Spring Home Event | 15.0 | 2024-03-15 | 2024-04-07 |
| 4 | MOTHERS24 | Mother's Day | 10.0 | 2024-05-01 | 2024-05-12 |
| 5 | SUMMER24 | Summer Living | 20.0 | 2024-06-15 | 2024-07-07 |

## ORDER_PROMOTIONS

95 rows. Promotion applied to an order (at most one). The order date always falls inside the promotion window.

First 5 rows:

| order_promotion_id | order_id | promotion_id |
|---|---|---|
| 1 | 1 | 1 |
| 2 | 5 | 12 |
| 3 | 9 | 1 |
| 4 | 11 | 12 |
| 5 | 14 | 12 |

## STORE_INVENTORY

500 rows. Store shelf stock on 2025-01-01. Each store ranges 20 of the 100 products.

First 5 rows:

| inventory_id | store_id | product_id | quantity_on_hand | reorder_level | snapshot_date |
|---|---|---|---|---|---|
| 1 | 1 | 39 | 34 | 19 | 2025-01-01 |
| 2 | 1 | 24 | 37 | 15 | 2025-01-01 |
| 3 | 1 | 99 | 72 | 12 | 2025-01-01 |
| 4 | 1 | 86 | 62 | 16 | 2025-01-01 |
| 5 | 1 | 32 | 15 | 15 | 2025-01-01 |

## ORDER_STATUS_HISTORY

672 rows. Workflow history of orders: Pending → Open → Closed. The latest row per order matches its current status.

First 5 rows:

| status_history_id | order_id | from_status | to_status | changed_at |
|---|---|---|---|---|
| 1 | 1 | None | Pending | 2024-01-01T17:06:10 |
| 2 | 1 | Pending | Open | 2024-01-02T19:30:10 |
| 3 | 1 | Open | Closed | 2024-01-03T08:08:10 |
| 4 | 2 | None | Pending | 2024-01-02T14:44:37 |
| 5 | 2 | Pending | Open | 2024-01-03T08:31:37 |
