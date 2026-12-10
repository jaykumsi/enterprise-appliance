# Maple & Main Stores (Retail)

A chain of home-goods stores. Customers place orders through the web, in store or by phone; each order has line items and one or more payments.

**[Download the complete dataset (zip)](../lakehouse.zip)**: CSV, JSON, Parquet, SQL and this guide.

| | |
|---|---|
| Company | Maple & Main Stores |
| Curriculum domain | `retail` (same tables and keys as the SQL course) |
| Tables | 18: 5 from the SQL course, 13 added for the project |
| Rows | 3,276 |
| Formats | CSV, newline-delimited JSON, Parquet (same rows in each) |
| Source system | `STORE_POS`, batch `BATCH_20260101_001` |
| Databricks catalog | `maple_main_stores` |

## What to do with it

Start with [PROJECT.md](PROJECT.md). It lists the Gold tables and reports to build.

## Data model

```mermaid
erDiagram
    CUSTOMERS ||--o{ ORDERS : "customer_id"
    ORDERS ||--o{ ORDER_ITEMS : "order_id"
    PRODUCTS ||--o{ ORDER_ITEMS : "product_id"
    ORDERS ||--o{ PAYMENTS : "order_id"
    STORES ||--o{ EMPLOYEES : "store_id"
    PRODUCTS ||--|| PRODUCT_ATTRIBUTES : "product_id"
    PRODUCT_CATEGORIES ||--o{ PRODUCT_ATTRIBUTES : "category_id"
    CUSTOMERS ||--o{ CUSTOMER_ADDRESSES : "customer_id"
    CUSTOMERS ||--o{ LOYALTY_MEMBERS : "customer_id"
    ORDERS ||--o{ ORDER_FULFILLMENTS : "order_id"
    STORES ||--o{ ORDER_FULFILLMENTS : "store_id"
    ORDER_ITEMS ||--o{ RETURNS : "order_item_id"
    ORDER_ITEMS ||--o{ PRODUCT_REVIEWS : "order_item_id"
    PRODUCTS ||--o{ PRODUCT_REVIEWS : "product_id"
    CUSTOMERS ||--o{ PRODUCT_REVIEWS : "customer_id"
    ORDERS ||--o{ ORDER_PROMOTIONS : "order_id"
    PROMOTIONS ||--o{ ORDER_PROMOTIONS : "promotion_id"
    STORES ||--o{ STORE_INVENTORY : "store_id"
    PRODUCTS ||--o{ STORE_INVENTORY : "product_id"
    ORDERS ||--o{ ORDER_STATUS_HISTORY : "order_id"
    CUSTOMERS {
        int customer_id PK
    }
    PRODUCTS {
        int product_id PK
    }
    ORDERS {
        int order_id PK
        int customer_id FK
        int parent_order_id FK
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
    STORES {
        int store_id PK
    }
    EMPLOYEES {
        int employee_id PK
        int store_id FK
        int manager_employee_id FK
    }
    PRODUCT_CATEGORIES {
        int category_id PK
        int parent_category_id FK
    }
    PRODUCT_ATTRIBUTES {
        int product_id PK, FK
        int category_id FK
    }
    CUSTOMER_ADDRESSES {
        int address_id PK
        int customer_id FK
    }
    LOYALTY_MEMBERS {
        int loyalty_id PK
        int customer_id FK
    }
    ORDER_FULFILLMENTS {
        int fulfillment_id PK
        int order_id FK
        int store_id FK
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
    PROMOTIONS {
        int promotion_id PK
    }
    ORDER_PROMOTIONS {
        int order_promotion_id PK
        int order_id FK
        int promotion_id FK
    }
    STORE_INVENTORY {
        int inventory_id PK
        int store_id FK
        int product_id FK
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
| [`customers`](#customers) | Course (Customers) | 100 | `customer_id` | One customer can place many orders. |
| [`products`](#products) | Course (Products) | 100 | `product_id` | Product catalog and current selling price; order lines retain their historical price. |
| [`orders`](#orders) | Course (Orders) | 240 | `order_id` | The main business event. The optional parent ID links an event to a related earlier event. |
| [`order_items`](#order-items) | Course (OrderItems) | 524 | `order_item_id` | Bridge between orders and products; an order can have multiple lines. |
| [`payments`](#payments) | Course (Payments) | 260 | `payment_id` | One order can have several payments, or none. |
| [`stores`](#stores) | Added | 25 | `store_id` | Physical stores, one per city. In-store orders are fulfilled by a store in the customer region. |
| [`employees`](#employees) | Added | 125 | `employee_id` | Staff. Each store has one Store Manager (manager_employee_id NULL) and the rest report to them. |
| [`product_categories`](#product-categories) | Added | 12 | `category_id` | Two-level category tree: three departments (parent NULL) and their categories. |
| [`product_attributes`](#product-attributes) | Added | 100 | `product_id` | One row per product (1:1 with products): category, brand, color and launch date. |
| [`customer_addresses`](#customer-addresses) | Added | 130 | `address_id` | Postal addresses. Each customer has exactly one primary address (Shipping); about 30% also have a Billing address. |
| [`loyalty_members`](#loyalty-members) | Added | 63 | `loyalty_id` | Loyalty programme. points_balance = whole dollars of the member's Closed 2024 order totals; tier Gold ≥ 1000, Silver ≥ 400, else Bronze. |
| [`order_fulfillments`](#order-fulfillments) | Added | 228 | `fulfillment_id` | How each non-Pending order was fulfilled. Store orders (channel B) are completed in store; web and phone orders ship from a store. Closed shipped orders are delivered, Open ones in transit. |
| [`returns`](#returns) | Added | 22 | `return_id` | Returned order lines (Closed orders only). refund_amount = return_quantity × the line unit_price; return_quantity never exceeds the line quantity. |
| [`product_reviews`](#product-reviews) | Added | 68 | `review_id` | Verified-purchase reviews: product_id and customer_id always match the reviewed order line. |
| [`promotions`](#promotions) | Added | 12 | `promotion_id` | Marketing promotions. Order prices already include the discount. |
| [`order_promotions`](#order-promotions) | Added | 95 | `order_promotion_id` | Promotion applied to an order (at most one). The order date always falls inside the promotion window. |
| [`store_inventory`](#store-inventory) | Added | 500 | `inventory_id` | Store shelf stock on 2025-01-01. Each store ranges 20 of the 100 products. |
| [`order_status_history`](#order-status-history) | Added | 672 | `status_history_id` | Workflow history of orders: Pending → Open → Closed. The latest row per order matches its current status. |

## Business rules

Track customers, products, orders, line items and payments. Reconcile line totals and payments without double-counting.

`sales_channel` A=web, B=store, C=phone. Totals equal line values before tax/shipping; Closed orders are fully paid, Open partially paid, Pending unpaid.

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

### products

| Column | Type | Null | Notes |
|---|---|---|---|
| `product_id` | INT | No | Primary key |
| `product_name` | STRING | No |  |
| `sku` | STRING | No |  |
| `unit_price` | DECIMAL(12,2) | No |  |
| `stock_quantity` | INT | No |  |

Rules: Unique: `sku`; `unit_price >= 0`; `stock_quantity >= 0`; `product_name` is not blank.

### orders

| Column | Type | Null | Notes |
|---|---|---|---|
| `order_id` | INT | No | Primary key |
| `customer_id` | INT | No | → `customers.customer_id` |
| `order_reference` | STRING | No |  |
| `sales_channel` | STRING | No |  |
| `order_status` | STRING | No |  |
| `order_total` | DECIMAL(12,2) | Yes |  |
| `package_count` | INT | No |  |
| `order_date` | DATE | No |  |
| `placed_at` | TIMESTAMP | No |  |
| `recorded_at` | TIMESTAMP | No |  |
| `note` | STRING | Yes |  |
| `backup_note` | STRING | Yes |  |
| `parent_order_id` | INT | Yes | → `orders.order_id` |

Rules: Unique: `order_reference`; `sales_channel IN ('A','B','C')`; `order_status IN ('Open','Closed','Pending')`; `order_total >= 0`; `package_count > 0`; `parent_order_id IS NULL OR parent_order_id <> order_id`; `order_reference` is not blank.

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
| `payment_reference` | STRING | No |  |
| `paid_amount` | DECIMAL(12,2) | No |  |
| `payment_date` | DATE | No |  |

Rules: Unique: `payment_reference`; `paid_amount > 0`; `payment_reference` is not blank.

### stores

| Column | Type | Null | Notes |
|---|---|---|---|
| `store_id` | INT | No | Primary key |
| `store_name` | STRING | No |  |
| `store_code` | STRING | No |  |
| `city` | STRING | No |  |
| `state` | STRING | No |  |
| `region` | STRING | No |  |
| `store_format` | STRING | No |  |
| `opened_date` | DATE | No |  |

Rules: Unique: `store_code`; `store_format IN ('Flagship','Standard','Outlet')`.

### employees

| Column | Type | Null | Notes |
|---|---|---|---|
| `employee_id` | INT | No | Primary key |
| `store_id` | INT | No | → `stores.store_id` |
| `manager_employee_id` | INT | Yes | → `employees.employee_id` |
| `first_name` | STRING | No |  |
| `last_name` | STRING | No |  |
| `job_title` | STRING | No |  |
| `email` | STRING | No |  |
| `hire_date` | DATE | No |  |
| `termination_date` | DATE | Yes |  |
| `employment_status` | STRING | No |  |

Rules: Unique: `email`; `employment_status IN ('Active','OnLeave','Terminated')`; `termination_date IS NULL OR termination_date >= hire_date`; `manager_employee_id IS NULL OR manager_employee_id <> employee_id`.

### product_categories

| Column | Type | Null | Notes |
|---|---|---|---|
| `category_id` | INT | No | Primary key |
| `category_name` | STRING | No |  |
| `parent_category_id` | INT | Yes | → `product_categories.category_id` |

Rules: Unique: `category_name`.

### product_attributes

| Column | Type | Null | Notes |
|---|---|---|---|
| `product_id` | INT | No | Primary key; → `products.product_id` |
| `category_id` | INT | No | → `product_categories.category_id` |
| `brand` | STRING | No |  |
| `color` | STRING | No |  |
| `launch_date` | DATE | No |  |
| `is_active` | BOOLEAN | No |  |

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

### loyalty_members

| Column | Type | Null | Notes |
|---|---|---|---|
| `loyalty_id` | INT | No | Primary key |
| `customer_id` | INT | No | → `customers.customer_id` |
| `loyalty_number` | STRING | No |  |
| `tier` | STRING | No |  |
| `points_balance` | INT | No |  |
| `enrolled_date` | DATE | No |  |

Rules: Unique: `customer_id`; Unique: `loyalty_number`; `tier IN ('Bronze','Silver','Gold')`; `points_balance >= 0`.

### order_fulfillments

| Column | Type | Null | Notes |
|---|---|---|---|
| `fulfillment_id` | INT | No | Primary key |
| `order_id` | INT | No | → `orders.order_id` |
| `store_id` | INT | No | → `stores.store_id` |
| `fulfillment_type` | STRING | No |  |
| `carrier_name` | STRING | Yes |  |
| `tracking_number` | STRING | Yes |  |
| `shipped_date` | DATE | No |  |
| `delivered_date` | DATE | Yes |  |
| `fulfillment_status` | STRING | No |  |

Rules: Unique: `order_id`; `fulfillment_type IN ('InStore','Ship')`; `fulfillment_status IN ('Completed','Delivered','InTransit')`; `delivered_date IS NULL OR delivered_date >= shipped_date`.

### returns

| Column | Type | Null | Notes |
|---|---|---|---|
| `return_id` | INT | No | Primary key |
| `order_item_id` | INT | No | → `order_items.order_item_id` |
| `return_date` | DATE | No |  |
| `return_quantity` | INT | No |  |
| `return_reason` | STRING | No |  |
| `refund_amount` | DECIMAL(12,2) | No |  |

Rules: Unique: `order_item_id`; `return_quantity > 0`; `refund_amount >= 0`.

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

### promotions

| Column | Type | Null | Notes |
|---|---|---|---|
| `promotion_id` | INT | No | Primary key |
| `promotion_code` | STRING | No |  |
| `promotion_name` | STRING | No |  |
| `discount_percent` | DECIMAL(5,2) | No |  |
| `start_date` | DATE | No |  |
| `end_date` | DATE | No |  |

Rules: Unique: `promotion_code`; `discount_percent BETWEEN 0 AND 100`; `end_date >= start_date`.

### order_promotions

| Column | Type | Null | Notes |
|---|---|---|---|
| `order_promotion_id` | INT | No | Primary key |
| `order_id` | INT | No | → `orders.order_id` |
| `promotion_id` | INT | No | → `promotions.promotion_id` |

Rules: Unique: `order_id`.

### store_inventory

| Column | Type | Null | Notes |
|---|---|---|---|
| `inventory_id` | INT | No | Primary key |
| `store_id` | INT | No | → `stores.store_id` |
| `product_id` | INT | No | → `products.product_id` |
| `quantity_on_hand` | INT | No |  |
| `reorder_level` | INT | No |  |
| `snapshot_date` | DATE | No |  |

Rules: Unique: `store_id, product_id`; `quantity_on_hand >= 0`; `reorder_level >= 0`.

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
retail/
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

Format sizes: CSV 341.8 KB, JSON 866.1 KB, Parquet 150.2 KB.

## Run it on Databricks

1. Run `sql/01_bronze_ddl.sql`. It creates the `maple_main_stores` catalog and the landing volume.
2. Upload the `csv`, `json` and `parquet` folders to `/Volumes/maple_main_stores/landing/source_data/`.
3. Run `sql/02_bronze_load.sql` and check the row counts match the table above.
4. Run `sql/03_silver_ddl.sql`, then `sql/04_silver_cdc_merge.sql`.
5. Build Gold from [PROJECT.md](PROJECT.md).

Other engines: the CSV files load into PostgreSQL, SQL Server, Snowflake or DuckDB as-is. For SQL Server, the course `schema_solution.sql` creates matching tables with the course column names.
