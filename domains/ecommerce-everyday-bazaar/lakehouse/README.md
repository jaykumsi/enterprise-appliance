# Everyday Bazaar (E-commerce)

An online marketplace with high daily order volume: about 32,000 orders in 2024 from 2,000 customers and 80 sellers, with evening and weekend peaks, a Bazaar Days sale on 16–17 July and a holiday rush.

**[Download the complete dataset (zip)](../lakehouse.zip)**: CSV, JSON, Parquet, SQL and this guide.

| | |
|---|---|
| Company | Everyday Bazaar |
| Curriculum domain | `ecommerce` (same tables and keys as the SQL course) |
| Tables | 17: 6 from the SQL course, 11 added for the project |
| Rows | 263,700 |
| Formats | CSV, newline-delimited JSON, Parquet (same rows in each) |
| Source system | `MARKETPLACE`, batch `BATCH_20260101_001` |
| Databricks catalog | `everyday_bazaar` |

## What to do with it

Start with [PROJECT.md](PROJECT.md). It lists the Gold tables and reports to build.

## Data model

```mermaid
erDiagram
    CUSTOMERS ||--o{ ORDERS : "customer_id"
    SELLERS ||--o{ ORDERS : "seller_id"
    ORDERS ||--o{ ORDER_ITEMS : "order_id"
    PRODUCTS ||--o{ ORDER_ITEMS : "product_id"
    ORDERS ||--o{ PAYMENTS : "order_id"
    PRODUCTS ||--|| PRODUCT_LISTINGS : "product_id"
    CATEGORIES ||--o{ PRODUCT_LISTINGS : "category_id"
    SELLERS ||--o{ SELLER_PRODUCTS : "seller_id"
    PRODUCTS ||--o{ SELLER_PRODUCTS : "product_id"
    CUSTOMERS ||--o{ CUSTOMER_ADDRESSES : "customer_id"
    ORDERS ||--o{ SHIPMENTS : "order_id"
    CUSTOMER_ADDRESSES ||--o{ SHIPMENTS : "address_id"
    ORDER_ITEMS ||--o{ RETURNS : "order_item_id"
    ORDER_ITEMS ||--o{ PRODUCT_REVIEWS : "order_item_id"
    PRODUCTS ||--o{ PRODUCT_REVIEWS : "product_id"
    CUSTOMERS ||--o{ PRODUCT_REVIEWS : "customer_id"
    ORDERS ||--o{ ORDER_COUPONS : "order_id"
    COUPONS ||--o{ ORDER_COUPONS : "coupon_id"
    SELLERS ||--o{ SELLER_PAYOUTS : "seller_id"
    ORDERS ||--o{ ORDER_STATUS_HISTORY : "order_id"
    CUSTOMERS {
        int customer_id PK
    }
    SELLERS {
        int seller_id PK
    }
    PRODUCTS {
        int product_id PK
    }
    ORDERS {
        int order_id PK
        int customer_id FK
        int parent_order_id FK
        int seller_id FK
    }
    ORDER_ITEMS {
        int order_item_id PK
        int order_id FK
        int product_id FK
    }
    PAYMENTS {
        int payment_id PK
        int order_id FK
    }
    CATEGORIES {
        int category_id PK
        int parent_category_id FK
    }
    PRODUCT_LISTINGS {
        int product_id PK, FK
        int category_id FK
    }
    SELLER_PRODUCTS {
        int seller_product_id PK
        int seller_id FK
        int product_id FK
    }
    CUSTOMER_ADDRESSES {
        int address_id PK
        int customer_id FK
    }
    SHIPMENTS {
        int shipment_id PK
        int order_id FK
        int address_id FK
    }
    RETURNS {
        int return_id PK
        int order_item_id FK
    }
    PRODUCT_REVIEWS {
        int review_id PK
        int order_item_id FK
        int product_id FK
        int customer_id FK
    }
    COUPONS {
        int coupon_id PK
    }
    ORDER_COUPONS {
        int order_coupon_id PK
        int order_id FK
        int coupon_id FK
    }
    SELLER_PAYOUTS {
        int payout_id PK
        int seller_id FK
    }
    ORDER_STATUS_HISTORY {
        int status_history_id PK
        int order_id FK
    }
```

## Tables

Tables marked **Course** are the ones used in the SQL course assignments, unchanged. The **Added** tables extend the same company and join to the course tables by key.

| Table | Source | Rows | Primary key | Description |
|---|---|---:|---|---|
| [`customers`](#customers) | Course (Customers) | 2,000 | `customer_id` | Shoppers; one customer can place many orders, and heavy buyers order almost every week. |
| [`sellers`](#sellers) | Course (Sellers) | 80 | `seller_id` | Third-party sellers; each sells in one department and fulfils its own orders. |
| [`products`](#products) | Course (Products) | 400 | `product_id` | Catalog listing price; the price actually charged is kept on each order item. |
| [`orders`](#orders) | Course (Orders) | 31,973 | `order_id` | The main business event. The optional parent ID links an event to a related earlier event. |
| [`order_items`](#order-items) | Course (OrderItems) | 58,025 | `order_item_id` | Lines of an order; `unit_price` is the price charged, after any deal discount. |
| [`payments`](#payments) | Course (Payments) | 32,171 | `payment_id` | Payments per order: an order can be split between a gift card and a card, or be unpaid. |
| [`categories`](#categories) | Added | 88 | `category_id` | Category tree: eight departments (parent NULL), each with ten product categories. |
| [`product_listings`](#product-listings) | Added | 400 | `product_id` | Catalogue details (1:1 with products): category, brand, color and listing date. |
| [`seller_products`](#seller-products) | Added | 3,996 | `seller_product_id` | Which seller lists which product. Every order line's product is listed by the order's seller, and sellers only list products from their own department. |
| [`customer_addresses`](#customer-addresses) | Added | 2,593 | `address_id` | Postal addresses. Each customer has exactly one primary address (Shipping); about 30% also have a Billing address. |
| [`shipments`](#shipments) | Added | 30,082 | `shipment_id` | Order shipments to the customer's Shipping address. Closed orders are delivered; about half of Open orders have shipped; Pending orders have not. |
| [`returns`](#returns) | Added | 1,503 | `return_id` | Return requests on delivered order lines. Refunded: refund_amount = return_quantity × line unit_price. |
| [`product_reviews`](#product-reviews) | Added | 3,722 | `review_id` | Verified-purchase reviews; product and customer always match the reviewed line. |
| [`coupons`](#coupons) | Added | 10 | `coupon_id` | Coupon campaigns. WELCOME10 applies only to a customer's first order. |
| [`order_coupons`](#order-coupons) | Added | 3,583 | `order_coupon_id` | Coupon redeemed on an order (at most one). order_total is already after the discount, so pre-discount value = order_total + discount_amount. |
| [`seller_payouts`](#seller-payouts) | Added | 960 | `payout_id` | Monthly marketplace settlements. gross_sales = sum of the seller's Closed order_total by order month; commission = gross × department rate; net_payout = gross_sales − commission_amount. |
| [`order_status_history`](#order-status-history) | Added | 92,114 | `status_history_id` | Workflow history of orders: Pending → Open → Closed. The latest row per order matches its current status. Closed is the delivery time. |

## Business rules

Run a marketplace with tens of thousands of orders a year: daily volume, sellers, order lines and split payments, reconciled without double-counting.

`sales_channel` A=mobile app, B=website, C=voice assistant. About 32,000 orders in 2024 with evening and weekend peaks, a Bazaar Days sale on 16-17 July and a holiday rush. Closed orders are delivered and paid, Open orders are in progress (cash-on-delivery ones are unpaid until delivery), Pending orders await payment. `order_total` equals the sum of its items.

- Amounts on header rows are already totals. Do not multiply them by package, unit or item counts.
- Every foreign key matches a parent row. NULLs are real NULLs, not zero.
- All data is fictional. Emails use example.com. Amounts are illustrative training values.

## Column dictionary

### customers

| Column | Type | Null | Notes |
|---|---|---|---|
| `customer_id` | INT | No | Primary key |
| `customer_name` | STRING | No |  |
| `customer_code` | STRING | No |  |
| `region` | STRING | No |  |

Rules: Unique: `customer_code`; `customer_name` is not blank.

### sellers

| Column | Type | Null | Notes |
|---|---|---|---|
| `seller_id` | INT | No | Primary key |
| `seller_name` | STRING | No |  |
| `seller_code` | STRING | No |  |
| `department` | STRING | No |  |

Rules: Unique: `seller_code`; `seller_name` is not blank.

### products

| Column | Type | Null | Notes |
|---|---|---|---|
| `product_id` | INT | No | Primary key |
| `product_name` | STRING | No |  |
| `sku` | STRING | No |  |
| `unit_price` | DECIMAL(12,2) | No |  |
| `department` | STRING | No |  |

Rules: Unique: `sku`; `unit_price > 0`; `product_name` is not blank.

### orders

| Column | Type | Null | Notes |
|---|---|---|---|
| `order_id` | INT | No | Primary key |
| `customer_id` | INT | No | → `customers.customer_id` |
| `order_reference` | STRING | No |  |
| `sales_channel` | STRING | No |  |
| `order_status` | STRING | No |  |
| `order_total` | DECIMAL(12,2) | Yes |  |
| `item_count` | INT | No |  |
| `order_date` | DATE | No |  |
| `placed_at` | TIMESTAMP | No |  |
| `recorded_at` | TIMESTAMP | No |  |
| `note` | STRING | Yes |  |
| `backup_note` | STRING | Yes |  |
| `parent_order_id` | INT | Yes | → `orders.order_id` |
| `seller_id` | INT | No | → `sellers.seller_id` |

Rules: Unique: `order_reference`; `sales_channel IN ('A','B','C')`; `order_status IN ('Open','Closed','Pending')`; `order_total >= 0`; `item_count > 0`; `parent_order_id IS NULL OR parent_order_id <> order_id`; `order_reference` is not blank.

### order_items

| Column | Type | Null | Notes |
|---|---|---|---|
| `order_item_id` | INT | No | Primary key |
| `order_id` | INT | No | → `orders.order_id` |
| `product_id` | INT | No | → `products.product_id` |
| `quantity` | INT | No |  |
| `unit_price` | DECIMAL(12,2) | No |  |

Rules: Unique: `order_id, product_id`; `quantity > 0`; `unit_price >= 0`.

### payments

| Column | Type | Null | Notes |
|---|---|---|---|
| `payment_id` | INT | No | Primary key |
| `order_id` | INT | No | → `orders.order_id` |
| `payment_method` | STRING | No |  |
| `paid_amount` | DECIMAL(12,2) | No |  |
| `paid_at` | TIMESTAMP | No |  |

Rules: `payment_method IN ('Card','Wallet','GiftCard','COD')`; `paid_amount > 0`; `payment_method` is not blank.

### categories

| Column | Type | Null | Notes |
|---|---|---|---|
| `category_id` | INT | No | Primary key |
| `category_name` | STRING | No |  |
| `department` | STRING | No |  |
| `parent_category_id` | INT | Yes | → `categories.category_id` |

Rules: Unique: `category_name`.

### product_listings

| Column | Type | Null | Notes |
|---|---|---|---|
| `product_id` | INT | No | Primary key; → `products.product_id` |
| `category_id` | INT | No | → `categories.category_id` |
| `brand` | STRING | No |  |
| `color` | STRING | No |  |
| `listed_date` | DATE | No |  |
| `is_active` | BOOLEAN | No |  |

### seller_products

| Column | Type | Null | Notes |
|---|---|---|---|
| `seller_product_id` | INT | No | Primary key |
| `seller_id` | INT | No | → `sellers.seller_id` |
| `product_id` | INT | No | → `products.product_id` |
| `seller_sku` | STRING | No |  |
| `stock_units` | INT | No |  |

Rules: Unique: `seller_id, product_id`; Unique: `seller_sku`; `stock_units >= 0`.

### customer_addresses

| Column | Type | Null | Notes |
|---|---|---|---|
| `address_id` | INT | No | Primary key |
| `customer_id` | INT | No | → `customers.customer_id` |
| `address_type` | STRING | No |  |
| `line1` | STRING | No |  |
| `line2` | STRING | Yes |  |
| `city` | STRING | No |  |
| `state` | STRING | No |  |
| `postal_code` | STRING | No |  |
| `country_code` | STRING | No |  |
| `is_primary` | BOOLEAN | No |  |

Rules: Unique: `customer_id, address_type`.

### shipments

| Column | Type | Null | Notes |
|---|---|---|---|
| `shipment_id` | INT | No | Primary key |
| `order_id` | INT | No | → `orders.order_id` |
| `address_id` | INT | No | → `customer_addresses.address_id` |
| `carrier_name` | STRING | No |  |
| `delivery_method` | STRING | No |  |
| `shipped_at` | TIMESTAMP | No |  |
| `delivered_at` | TIMESTAMP | Yes |  |
| `shipment_status` | STRING | No |  |

Rules: Unique: `order_id`; `delivery_method IN ('Standard','Express','Locker')`; `shipment_status IN ('Delivered','InTransit')`; `delivered_at IS NULL OR delivered_at > shipped_at`.

### returns

| Column | Type | Null | Notes |
|---|---|---|---|
| `return_id` | INT | No | Primary key |
| `order_item_id` | INT | No | → `order_items.order_item_id` |
| `requested_at` | TIMESTAMP | No |  |
| `return_quantity` | INT | No |  |
| `return_reason` | STRING | No |  |
| `return_status` | STRING | No |  |
| `refund_amount` | DECIMAL(12,2) | Yes |  |

Rules: Unique: `order_item_id`; `return_quantity > 0`; `return_status IN ('Refunded','Rejected','Requested')`; `(return_status = 'Refunded' AND refund_amount IS NOT NULL) OR (return_status <> 'Refunded' AND refund_amount IS NULL)`.

### product_reviews

| Column | Type | Null | Notes |
|---|---|---|---|
| `review_id` | INT | No | Primary key |
| `order_item_id` | INT | No | → `order_items.order_item_id` |
| `product_id` | INT | No | → `products.product_id` |
| `customer_id` | INT | No | → `customers.customer_id` |
| `rating` | INT | No |  |
| `review_title` | STRING | No |  |
| `review_date` | DATE | No |  |

Rules: Unique: `order_item_id`; `rating BETWEEN 1 AND 5`.

### coupons

| Column | Type | Null | Notes |
|---|---|---|---|
| `coupon_id` | INT | No | Primary key |
| `coupon_code` | STRING | No |  |
| `description` | STRING | No |  |
| `discount_percent` | DECIMAL(5,2) | No |  |
| `start_date` | DATE | No |  |
| `end_date` | DATE | No |  |

Rules: Unique: `coupon_code`; `discount_percent BETWEEN 0 AND 100`; `end_date >= start_date`.

### order_coupons

| Column | Type | Null | Notes |
|---|---|---|---|
| `order_coupon_id` | INT | No | Primary key |
| `order_id` | INT | No | → `orders.order_id` |
| `coupon_id` | INT | No | → `coupons.coupon_id` |
| `discount_amount` | DECIMAL(12,2) | No |  |

Rules: Unique: `order_id`; `discount_amount >= 0`.

### seller_payouts

| Column | Type | Null | Notes |
|---|---|---|---|
| `payout_id` | INT | No | Primary key |
| `seller_id` | INT | No | → `sellers.seller_id` |
| `payout_month` | DATE | No |  |
| `gross_sales` | DECIMAL(14,2) | No |  |
| `commission_percent` | DECIMAL(5,2) | No |  |
| `commission_amount` | DECIMAL(12,2) | No |  |
| `net_payout` | DECIMAL(14,2) | No |  |
| `paid_date` | DATE | No |  |

Rules: Unique: `seller_id, payout_month`; `gross_sales >= 0`; `commission_amount >= 0`.

### order_status_history

| Column | Type | Null | Notes |
|---|---|---|---|
| `status_history_id` | INT | No | Primary key |
| `order_id` | INT | No | → `orders.order_id` |
| `from_status` | STRING | Yes |  |
| `to_status` | STRING | No |  |
| `changed_at` | TIMESTAMP | No |  |

Rules: Unique: `order_id, to_status`; `to_status IN ('Pending','Open','Closed')`; `from_status IS NULL OR from_status IN ('Pending','Open')`.

### CDC envelope (every table)

| Column | Meaning |
|---|---|
| `op` | `I` insert, `U` update, `D` delete. The initial load is all `I`. |
| `source_updated_at` | When the source system changed the row (UTC). Latest wins in Silver. |
| `source_system` | Name of the system that sent the row. |
| `source_batch_id` | Delivery the row arrived in. (Named source_batch_id so it never clashes with a business column such as pharma `batches.batch_id`.) |

## Files

```text
ecommerce/
├── README.md        this guide
├── PROJECT.md       the assignment
├── csv/<table>/<table>_batch_001.csv
├── json/<table>/<table>_batch_001.json      (one JSON object per line)
├── parquet/<table>/<table>_batch_001.parquet
└── sql/
    ├── 01_bronze_ddl.sql        catalog, landing volume and Bronze tables
    ├── 02_bronze_load.sql       COPY INTO from the landing volume
    ├── 03_silver_ddl.sql        typed Silver tables
    └── 04_silver_cdc_merge.sql  dedupe + MERGE with soft deletes
```

Format sizes: CSV 29.4 MB, JSON 70.7 MB, Parquet 7.1 MB.

## Run it on Databricks

1. Run `sql/01_bronze_ddl.sql`. It creates the `everyday_bazaar` catalog and the landing volume.
2. Upload the `csv`, `json` and `parquet` folders to `/Volumes/everyday_bazaar/landing/source_data/`.
3. Run `sql/02_bronze_load.sql` and check the row counts match the table above.
4. Run `sql/03_silver_ddl.sql`, then `sql/04_silver_cdc_merge.sql`.
5. Build Gold from [PROJECT.md](PROJECT.md).

Other engines: the CSV files load into PostgreSQL, SQL Server, Snowflake or DuckDB as-is. For SQL Server, the course `schema_solution.sql` creates matching tables with the course column names.
