# Full practice data — bazaar_full.py

[All topics](README.md)

The full Everyday Bazaar source system: the same 17 tables and rows as the SQL Server scripts and the lakehouse files, as Python lists of dicts. Copy [bazaar_full.py](bazaar_full.py) next to your answer file and use `from bazaar_full import *`. Columns are snake_case; money is float, flags are bool, dates and timestamps are ISO strings (`datetime.fromisoformat` reads them) and missing values are `None`.

**17 tables, 263,700 rows.**

## How the tables join

Each line is child.column -> parent.column (many children to one parent).

```text
ORDERS.customer_id -> CUSTOMERS.customer_id
ORDERS.parent_order_id -> ORDERS.order_id
ORDERS.seller_id -> SELLERS.seller_id
ORDER_ITEMS.order_id -> ORDERS.order_id
ORDER_ITEMS.product_id -> PRODUCTS.product_id
PAYMENTS.order_id -> ORDERS.order_id
CATEGORIES.parent_category_id -> CATEGORIES.category_id
PRODUCT_LISTINGS.product_id -> PRODUCTS.product_id
PRODUCT_LISTINGS.category_id -> CATEGORIES.category_id
SELLER_PRODUCTS.seller_id -> SELLERS.seller_id
SELLER_PRODUCTS.product_id -> PRODUCTS.product_id
CUSTOMER_ADDRESSES.customer_id -> CUSTOMERS.customer_id
SHIPMENTS.order_id -> ORDERS.order_id
SHIPMENTS.address_id -> CUSTOMER_ADDRESSES.address_id
RETURNS.order_item_id -> ORDER_ITEMS.order_item_id
PRODUCT_REVIEWS.order_item_id -> ORDER_ITEMS.order_item_id
PRODUCT_REVIEWS.product_id -> PRODUCTS.product_id
PRODUCT_REVIEWS.customer_id -> CUSTOMERS.customer_id
ORDER_COUPONS.order_id -> ORDERS.order_id
ORDER_COUPONS.coupon_id -> COUPONS.coupon_id
SELLER_PAYOUTS.seller_id -> SELLERS.seller_id
ORDER_STATUS_HISTORY.order_id -> ORDERS.order_id
```

| Table | Rows | What one row is |
|---|---:|---|
| [CUSTOMERS](#customers) | 2000 | Shoppers; one customer can place many orders, and heavy buyers order almost every week. |
| [SELLERS](#sellers) | 80 | Third-party sellers; each sells in one department and fulfils its own orders. |
| [PRODUCTS](#products) | 400 | Catalog listing price; the price actually charged is kept on each order item. |
| [ORDERS](#orders) | 31973 | The main business event. The optional parent ID links an event to a related earlier event. |
| [ORDER_ITEMS](#order_items) | 58025 | Lines of an order; `unit_price` is the price charged, after any deal discount. |
| [PAYMENTS](#payments) | 32171 | Payments per order: an order can be split between a gift card and a card, or be unpaid. |
| [CATEGORIES](#categories) | 88 | Category tree: eight departments (parent NULL), each with ten product categories. |
| [PRODUCT_LISTINGS](#product_listings) | 400 | Catalogue details (1:1 with products): category, brand, color and listing date. |
| [SELLER_PRODUCTS](#seller_products) | 3996 | Which seller lists which product. Every order line's product is listed by the order's seller, and sellers only list products from their own department. |
| [CUSTOMER_ADDRESSES](#customer_addresses) | 2593 | Postal addresses. Each customer has exactly one primary address (Shipping); about 30% also have a Billing address. |
| [SHIPMENTS](#shipments) | 30082 | Order shipments to the customer's Shipping address. Closed orders are delivered; about half of Open orders have shipped; Pending orders have not. |
| [RETURNS](#returns) | 1503 | Return requests on delivered order lines. Refunded: refund_amount = return_quantity × line unit_price. |
| [PRODUCT_REVIEWS](#product_reviews) | 3722 | Verified-purchase reviews; product and customer always match the reviewed line. |
| [COUPONS](#coupons) | 10 | Coupon campaigns. WELCOME10 applies only to a customer's first order. |
| [ORDER_COUPONS](#order_coupons) | 3583 | Coupon redeemed on an order (at most one). order_total is already after the discount, so pre-discount value = order_total + discount_amount. |
| [SELLER_PAYOUTS](#seller_payouts) | 960 | Monthly marketplace settlements. gross_sales = sum of the seller's Closed order_total by order month; commission = gross × department rate; net_payout = gross_sales − commission_amount. |
| [ORDER_STATUS_HISTORY](#order_status_history) | 92114 | Workflow history of orders: Pending → Open → Closed. The latest row per order matches its current status. Closed is the delivery time. |

## CUSTOMERS

2000 rows. Shoppers; one customer can place many orders, and heavy buyers order almost every week.

First 5 rows:

| customer_id | customer_name | customer_code | region |
|---|---|---|---|
| 1 | Olivia Bennett | EBC-000001 | North |
| 2 | Liam Kim | EBC-000002 | South |
| 3 | Emma Brooks | EBC-000003 | West |
| 4 | Noah Nguyen | EBC-000004 | East |
| 5 | Amelia Foster | EBC-000005 | South |

## SELLERS

80 rows. Third-party sellers; each sells in one department and fulfils its own orders.

First 5 rows:

| seller_id | seller_name | seller_code | department |
|---|---|---|---|
| 1 | Cedar Grove Outlet | SEL-0001 | Electronics |
| 2 | Northstar Outlet | SEL-0002 | Home & Kitchen |
| 3 | Riverbend Outlet | SEL-0003 | Fashion |
| 4 | Summit Ridge Outlet | SEL-0004 | Beauty |
| 5 | Oak Harbor Outlet | SEL-0005 | Toys & Games |

## PRODUCTS

400 rows. Catalog listing price; the price actually charged is kept on each order item.

First 5 rows:

| product_id | product_name | sku | unit_price | department |
|---|---|---|---|---|
| 1 | Wireless Earbuds - Black | EB-00001 | 59.99 | Electronics |
| 2 | Wireless Earbuds - White | EB-00002 | 59.99 | Electronics |
| 3 | Wireless Earbuds - Blue | EB-00003 | 65.99 | Electronics |
| 4 | Wireless Earbuds - Gray | EB-00004 | 59.99 | Electronics |
| 5 | Wireless Earbuds - Green | EB-00005 | 53.99 | Electronics |

## ORDERS

31973 rows. The main business event. The optional parent ID links an event to a related earlier event.

First 5 rows:

| order_id | customer_id | order_reference | sales_channel | order_status | order_total | item_count | order_date | placed_at | recorded_at | note | backup_note | parent_order_id | seller_id |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 900 | EB-20240101-000001 | B | Closed | 12.59 | 1 | 2024-01-01 | 2024-01-01T00:20:26 | 2024-01-01T00:20:39+00:00 | Locker pickup | None | None | 31 |
| 2 | 1138 | EB-20240101-000002 | A | Closed | 14.29 | 1 | 2024-01-01 | 2024-01-01T06:20:05 | 2024-01-01T06:20:32+00:00 | Standard delivery | None | None | 14 |
| 3 | 447 | EB-20240101-000003 | A | Closed | 34.99 | 1 | 2024-01-01 | 2024-01-01T07:03:33 | 2024-01-01T07:03:52+00:00 | Standard delivery | None | None | 5 |
| 4 | 660 | EB-20240101-000004 | A | Closed | 187.54 | 6 | 2024-01-01 | 2024-01-01T07:37:41 | 2024-01-01T07:37:56+00:00 | Express delivery | None | None | 2 |
| 5 | 1911 | EB-20240101-000005 | B | Closed | 7.99 | 1 | 2024-01-01 | 2024-01-01T09:44:52 | 2024-01-01T09:44:57+00:00 | Express delivery | None | None | 23 |

## ORDER_ITEMS

58025 rows. Lines of an order; `unit_price` is the price charged, after any deal discount.

First 5 rows:

| order_item_id | order_id | product_id | quantity | unit_price |
|---|---|---|---|---|
| 1 | 1 | 332 | 1 | 12.59 |
| 2 | 2 | 269 | 1 | 14.29 |
| 3 | 3 | 244 | 1 | 34.99 |
| 4 | 4 | 95 | 1 | 34.99 |
| 5 | 4 | 85 | 1 | 26.99 |

## PAYMENTS

32171 rows. Payments per order: an order can be split between a gift card and a card, or be unpaid.

First 5 rows:

| payment_id | order_id | payment_method | paid_amount | paid_at |
|---|---|---|---|---|
| 1 | 1 | Card | 12.59 | 2024-01-01T00:22:14 |
| 2 | 2 | Wallet | 14.29 | 2024-01-01T06:21:34 |
| 3 | 3 | Wallet | 34.99 | 2024-01-01T07:04:52 |
| 4 | 4 | Card | 187.54 | 2024-01-01T07:38:05 |
| 5 | 5 | Card | 7.99 | 2024-01-01T09:46:20 |

## CATEGORIES

88 rows. Category tree: eight departments (parent NULL), each with ten product categories.

First 5 rows:

| category_id | category_name | department | parent_category_id |
|---|---|---|---|
| 1 | Beauty | Beauty | None |
| 2 | Books | Books | None |
| 3 | Electronics | Electronics | None |
| 4 | Fashion | Fashion | None |
| 5 | Grocery | Grocery | None |

## PRODUCT_LISTINGS

400 rows. Catalogue details (1:1 with products): category, brand, color and listing date.

First 5 rows:

| product_id | category_id | brand | color | listed_date | is_active |
|---|---|---|---|---|---|
| 1 | 9 | Sage Valley | Black | 2021-07-23 | True |
| 2 | 9 | Sage Valley | White | 2022-03-24 | True |
| 3 | 9 | Sage Valley | Blue | 2021-10-06 | True |
| 4 | 9 | Sage Valley | Gray | 2022-07-13 | True |
| 5 | 9 | Sage Valley | Green | 2023-09-03 | True |

## SELLER_PRODUCTS

3996 rows. Which seller lists which product. Every order line's product is listed by the order's seller, and sellers only list products from their own department.

First 5 rows:

| seller_product_id | seller_id | product_id | seller_sku | stock_units |
|---|---|---|---|---|
| 1 | 1 | 1 | S001-P0001 | 51 |
| 2 | 1 | 2 | S001-P0002 | 292 |
| 3 | 1 | 3 | S001-P0003 | 283 |
| 4 | 1 | 4 | S001-P0004 | 205 |
| 5 | 1 | 5 | S001-P0005 | 49 |

## CUSTOMER_ADDRESSES

2593 rows. Postal addresses. Each customer has exactly one primary address (Shipping); about 30% also have a Billing address.

First 5 rows:

| address_id | customer_id | address_type | line1 | line2 | city | state | postal_code | country_code | is_primary |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | Shipping | 9352 Lake St | None | Detroit | MI | 48236 | US | True |
| 2 | 2 | Shipping | 3022 Jefferson Ave | Apt 40 | Raleigh | NC | 27600 | US | True |
| 3 | 3 | Shipping | 8985 Pine Blvd | None | Sacramento | CA | 95893 | US | True |
| 4 | 3 | Billing | 5671 Meadow Ln | Apt 25 | Madison | WI | 53777 | US | False |
| 5 | 4 | Shipping | 7406 Jefferson Ave | Apt 19 | Boston | MA | 02101 | US | True |

## SHIPMENTS

30082 rows. Order shipments to the customer's Shipping address. Closed orders are delivered; about half of Open orders have shipped; Pending orders have not.

First 5 rows:

| shipment_id | order_id | address_id | carrier_name | delivery_method | shipped_at | delivered_at | shipment_status |
|---|---|---|---|---|---|---|---|
| 1 | 1 | 1169 | Harbor Parcel | Locker | 2024-01-02T01:20:26 | 2024-01-06T04:20:26 | Delivered |
| 2 | 2 | 1476 | Harbor Parcel | Standard | 2024-01-01T16:20:05 | 2024-01-06T07:20:05 | Delivered |
| 3 | 3 | 577 | Bazaar Logistics | Standard | 2024-01-01T23:03:33 | 2024-01-04T06:03:33 | Delivered |
| 4 | 4 | 855 | Summit Courier | Express | 2024-01-02T13:37:41 | 2024-01-03T20:37:41 | Delivered |
| 5 | 5 | 2475 | Summit Courier | Express | 2024-01-02T13:44:52 | 2024-01-03T20:44:52 | Delivered |

## RETURNS

1503 rows. Return requests on delivered order lines. Refunded: refund_amount = return_quantity × line unit_price.

First 5 rows:

| return_id | order_item_id | requested_at | return_quantity | return_reason | return_status | refund_amount |
|---|---|---|---|---|---|---|
| 1 | 4 | 2024-01-17T08:37:41 | 1 | Arrived late | Refunded | 34.99 |
| 2 | 36 | 2024-01-09T23:37:08 | 1 | Arrived late | Requested | None |
| 3 | 38 | 2024-01-09T05:37:08 | 1 | Arrived late | Requested | None |
| 4 | 62 | 2024-02-05T12:21:12 | 1 | No longer needed | Refunded | 40.49 |
| 5 | 78 | 2024-02-04T05:10:13 | 1 | Arrived late | Refunded | 13.49 |

## PRODUCT_REVIEWS

3722 rows. Verified-purchase reviews; product and customer always match the reviewed line.

First 5 rows:

| review_id | order_item_id | product_id | customer_id | rating | review_title | review_date |
|---|---|---|---|---|---|---|
| 1 | 5 | 85 | 660 | 4 | Good value | 2024-02-10 |
| 2 | 13 | 322 | 1529 | 3 | Okay | 2024-01-12 |
| 3 | 14 | 340 | 1529 | 5 | Excellent | 2024-02-10 |
| 4 | 25 | 377 | 1298 | 1 | Poor quality | 2024-02-13 |
| 5 | 58 | 221 | 549 | 2 | Not great | 2024-01-14 |

## COUPONS

10 rows. Coupon campaigns. WELCOME10 applies only to a customer's first order.

First 5 rows:

| coupon_id | coupon_code | description | discount_percent | start_date | end_date |
|---|---|---|---|---|---|
| 1 | WELCOME10 | First order discount | 10.0 | 2024-01-01 | 2024-12-31 |
| 2 | NEWYEAR15 | New year sale | 15.0 | 2024-01-01 | 2024-01-07 |
| 3 | LOVE10 | Valentine gifts | 10.0 | 2024-02-07 | 2024-02-14 |
| 4 | SPRING12 | Spring refresh | 12.0 | 2024-03-20 | 2024-04-03 |
| 5 | MOM15 | Mother's Day | 15.0 | 2024-05-05 | 2024-05-12 |

## ORDER_COUPONS

3583 rows. Coupon redeemed on an order (at most one). order_total is already after the discount, so pre-discount value = order_total + discount_amount.

First 5 rows:

| order_coupon_id | order_id | coupon_id | discount_amount |
|---|---|---|---|
| 1 | 1 | 1 | 1.4 |
| 2 | 3 | 1 | 3.89 |
| 3 | 4 | 2 | 33.1 |
| 4 | 5 | 1 | 0.89 |
| 5 | 7 | 1 | 6.5 |

## SELLER_PAYOUTS

960 rows. Monthly marketplace settlements. gross_sales = sum of the seller's Closed order_total by order month; commission = gross × department rate; net_payout = gross_sales − commission_amount.

First 5 rows:

| payout_id | seller_id | payout_month | gross_sales | commission_percent | commission_amount | net_payout | paid_date |
|---|---|---|---|---|---|---|---|
| 1 | 1 | 2024-01-01 | 6733.68 | 8.0 | 538.69 | 6194.99 | 2024-02-15 |
| 2 | 1 | 2024-02-01 | 8127.83 | 8.0 | 650.23 | 7477.6 | 2024-03-15 |
| 3 | 1 | 2024-03-01 | 9953.44 | 8.0 | 796.28 | 9157.16 | 2024-04-15 |
| 4 | 1 | 2024-04-01 | 7740.11 | 8.0 | 619.21 | 7120.9 | 2024-05-15 |
| 5 | 1 | 2024-05-01 | 8840.93 | 8.0 | 707.27 | 8133.66 | 2024-06-15 |

## ORDER_STATUS_HISTORY

92114 rows. Workflow history of orders: Pending → Open → Closed. The latest row per order matches its current status. Closed is the delivery time.

First 5 rows:

| status_history_id | order_id | from_status | to_status | changed_at |
|---|---|---|---|---|
| 1 | 1 | None | Pending | 2024-01-01T00:20:26 |
| 2 | 1 | Pending | Open | 2024-01-02T06:43:41 |
| 3 | 1 | Open | Closed | 2024-01-06T04:20:26 |
| 4 | 2 | None | Pending | 2024-01-01T06:20:05 |
| 5 | 2 | Pending | Open | 2024-01-02T12:29:35 |
