"""Everyday Bazaar: the full source system, as Python data.

Copy this file AND bazaar_full.json.gz next to your answer files and use:  from bazaar_full import *
The 263,700 rows are stored compressed in bazaar_full.json.gz; this module loads them on import.
Every table is a list of dicts (one dict per row). Column names are snake_case versions of the SQL
Server columns. Money and measurements are float, flags are bool, dates are ISO strings
('2024-01-31') and timestamps are ISO strings ('2024-01-31T09:15:00') that
datetime.fromisoformat() reads. Missing values are None. Treat the data as read-only.

Tables (rows): columns
    CUSTOMERS (2000): customer_id, customer_name, customer_code, region
        Shoppers; one customer can place many orders, and heavy buyers order almost every week.
    SELLERS (80): seller_id, seller_name, seller_code, department
        Third-party sellers; each sells in one department and fulfils its own orders.
    PRODUCTS (400): product_id, product_name, sku, unit_price, department
        Catalog listing price; the price actually charged is kept on each order item.
    ORDERS (31973): order_id, customer_id, order_reference, sales_channel, order_status, order_total, item_count, order_date, placed_at, recorded_at, note, backup_note, parent_order_id, seller_id
        The main business event. The optional parent ID links an event to a related earlier event.
    ORDER_ITEMS (58025): order_item_id, order_id, product_id, quantity, unit_price
        Lines of an order; `unit_price` is the price charged, after any deal discount.
    PAYMENTS (32171): payment_id, order_id, payment_method, paid_amount, paid_at
        Payments per order: an order can be split between a gift card and a card, or be unpaid.
    CATEGORIES (88): category_id, category_name, department, parent_category_id
        Category tree: eight departments (parent NULL), each with ten product categories.
    PRODUCT_LISTINGS (400): product_id, category_id, brand, color, listed_date, is_active
        Catalogue details (1:1 with products): category, brand, color and listing date.
    SELLER_PRODUCTS (3996): seller_product_id, seller_id, product_id, seller_sku, stock_units
        Which seller lists which product. Every order line's product is listed by the order's seller, and sellers only list products from their own department.
    CUSTOMER_ADDRESSES (2593): address_id, customer_id, address_type, line1, line2, city, state, postal_code, country_code, is_primary
        Postal addresses. Each customer has exactly one primary address (Shipping); about 30% also have a Billing address.
    SHIPMENTS (30082): shipment_id, order_id, address_id, carrier_name, delivery_method, shipped_at, delivered_at, shipment_status
        Order shipments to the customer's Shipping address. Closed orders are delivered; about half of Open orders have shipped; Pending orders have not.
    RETURNS (1503): return_id, order_item_id, requested_at, return_quantity, return_reason, return_status, refund_amount
        Return requests on delivered order lines. Refunded: refund_amount = return_quantity × line unit_price.
    PRODUCT_REVIEWS (3722): review_id, order_item_id, product_id, customer_id, rating, review_title, review_date
        Verified-purchase reviews; product and customer always match the reviewed line.
    COUPONS (10): coupon_id, coupon_code, description, discount_percent, start_date, end_date
        Coupon campaigns. WELCOME10 applies only to a customer's first order.
    ORDER_COUPONS (3583): order_coupon_id, order_id, coupon_id, discount_amount
        Coupon redeemed on an order (at most one). order_total is already after the discount, so pre-discount value = order_total + discount_amount.
    SELLER_PAYOUTS (960): payout_id, seller_id, payout_month, gross_sales, commission_percent, commission_amount, net_payout, paid_date
        Monthly marketplace settlements. gross_sales = sum of the seller's Closed order_total by order month; commission = gross × department rate; net_payout = gross_sales − commission_amount.
    ORDER_STATUS_HISTORY (92114): status_history_id, order_id, from_status, to_status, changed_at
        Workflow history of orders: Pending → Open → Closed. The latest row per order matches its current status. Closed is the delivery time.
"""

import gzip as _gzip
import json as _json
from pathlib import Path as _Path

_DATA = _json.loads(_gzip.decompress(_Path(__file__).with_name("bazaar_full.json.gz").read_bytes()))

CUSTOMERS = _DATA["CUSTOMERS"]
SELLERS = _DATA["SELLERS"]
PRODUCTS = _DATA["PRODUCTS"]
ORDERS = _DATA["ORDERS"]
ORDER_ITEMS = _DATA["ORDER_ITEMS"]
PAYMENTS = _DATA["PAYMENTS"]
CATEGORIES = _DATA["CATEGORIES"]
PRODUCT_LISTINGS = _DATA["PRODUCT_LISTINGS"]
SELLER_PRODUCTS = _DATA["SELLER_PRODUCTS"]
CUSTOMER_ADDRESSES = _DATA["CUSTOMER_ADDRESSES"]
SHIPMENTS = _DATA["SHIPMENTS"]
RETURNS = _DATA["RETURNS"]
PRODUCT_REVIEWS = _DATA["PRODUCT_REVIEWS"]
COUPONS = _DATA["COUPONS"]
ORDER_COUPONS = _DATA["ORDER_COUPONS"]
SELLER_PAYOUTS = _DATA["SELLER_PAYOUTS"]
ORDER_STATUS_HISTORY = _DATA["ORDER_STATUS_HISTORY"]

del _DATA
