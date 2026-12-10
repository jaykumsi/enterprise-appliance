# Everyday Bazaar: domain, architecture and data flow

[Everyday Bazaar home](index.html) · [Table definitions](sql/questions/DOMAIN_GUIDE.md) · [Full data dictionary](lakehouse/README.md) · [Lakehouse project](lakehouse/PROJECT.md) · [AWS Control Tower](control-tower.html)

This guide is the story behind the Everyday Bazaar data. Read it once from top to bottom, then do the hands-on checklist at the end. After that you should be able to answer the interview request *"Walk me through a project you worked on"* with confidence: the business, the data model, the architecture, how data moves from source to target, and how the reports are produced.

**Contents**

1. [The business in one page](#1-the-business-in-one-page)
2. [E-commerce words you must know](#2-e-commerce-words-you-must-know)
3. [The data model](#3-the-data-model)
4. [The architecture](#4-the-architecture)
5. [How data moves from source to target](#5-how-data-moves-from-source-to-target)
6. [How the reports work](#6-how-the-reports-work)
7. [Data quality and reliability](#7-data-quality-and-reliability)
8. [Interview kit](#8-interview-kit)
9. [Hands-on checklist](#9-hands-on-checklist)

---

## 1. The business in one page

**Everyday Bazaar** is a fictional online marketplace. Third-party sellers list products in departments; customers place tens of thousands of orders a year. Each order has line items and one or more payments (an order can be split between a gift card and a card, or be unpaid). The business needs daily volume, sales per seller and department, and a reconciliation of order totals, line totals and payments that never double counts.

### The flow of the business

1. **Browse.** Customers, sellers and products (with a listing price and department) are the master data.
2. **Order.** A customer places an order with one seller: a row in `Orders` (status Open → Pending → Closed). A replacement or exchange order points to the original through `ParentOrderID`.
3. **Lines.** Each product bought is a row in `OrderItems`, with the price actually charged (after any deal discount).
4. **Pay.** The customer pays: one or more rows in `Payments` (Card, Wallet, GiftCard or COD), or none yet.
5. **Report.** Marketplace, seller and finance teams see GMV, orders and reconciliation.

### Who uses the data

| Team | What they ask | Tables they need |
|---|---|---|
| Marketplace / growth | Daily orders, GMV and average order value; repeat customers | Orders, Customers |
| Seller management | Orders and sales per seller and department | Orders, Sellers |
| Merchandising | Top products; listing price vs price charged (discount depth) | OrderItems, Products |
| Finance / payments | Order total vs line total vs amount paid; unpaid and split-tender orders | Orders, OrderItems, Payments |
| Customer service | Exchanges and replacements; open orders | Orders |

### The core business problems this project solves

1. **One trusted copy of the order data** for analytics, so heavy reports don't slow the checkout database.
2. **Fresh data:** orders and payments reach dashboards and fraud checks in seconds.
3. **Correct money figures:** order totals, line totals and payments reconciled without double counting.

> The data is synthetic (fictional companies and people). In a real company this data would be protected (PII, PCI DSS, GDPR / CCPA); see [section 7](#7-data-quality-and-reliability).

---

## 2. E-commerce words you must know

Interviewers in this industry use these words. Our tables use some of them directly; the others are real-world context you should recognise.

| Term | Meaning | In Everyday Bazaar |
|---|---|---|
| Marketplace / 3P seller | A platform where third-party sellers sell to customers (1P = the platform sells its own stock). | `Sellers` |
| SKU | Stock-keeping unit: the product identifier. | `Products.SKU` |
| GMV | Gross merchandise value: total value of orders placed. | `sum(order_total)` |
| AOV | Average order value = GMV ÷ number of orders. | Report 1 |
| Order line | One product on an order with its quantity and price charged. | `OrderItems` |
| Split tender | One order paid with several payment methods. | Several `Payments` rows |
| COD | Cash on delivery. | `PaymentMethod = 'COD'` |
| Take rate / commission | The marketplace's share of each sale. | Know the name |
| Conversion rate | Orders ÷ visits. | Know the name |
| Returns / refunds | Money and goods coming back after an order. | Exchanges via `ParentOrderID` |
| PCI DSS / GDPR / CCPA | Card-data security / EU and California privacy laws. | Drives masking |

---

## 3. The data model

The source is a normalised **OLTP** (transaction processing) database: 17 tables in the `ecommerce` schema of SQL Server, 263,700 rows in the sample data. This is the whole source system, the way a real e-commerce company has it. The SQL course questions use 6 of these tables (marked ★ below: `Customers`, `Sellers`, `Products`, `Orders`, `OrderItems`, `Payments`); the other 11 are the systems around them (people, reference data, details, history). Every target (S3, RDS, DynamoDB, DocumentDB, the streams) gets all 17.

The scripts: [`sql/full/schema_solution.sql`](sql/full/schema_solution.sql) creates every table and [`sql/full/data_setup.sql`](sql/full/data_setup.sql) loads the rows, in SQL Server. The same data as CSV, JSON and Parquet, with a column dictionary and a Databricks project, is in the [lakehouse folder](lakehouse/README.md).

```text
Customers           1 ──< many  Orders              via CustomerID
Orders              1 ──< many  Orders              via ParentOrderID   (self-reference: links to an earlier row)
Sellers             1 ──< many  Orders              via SellerID
Orders              1 ──< many  OrderItems          via OrderID
Products            1 ──< many  OrderItems          via ProductID
Orders              1 ──< many  Payments            via OrderID
Categories          1 ──< many  Categories          via ParentCategoryID   (self-reference: links to an earlier row)
Products            1 ──── 1    ProductListings     via ProductID
Categories          1 ──< many  ProductListings     via CategoryID
Sellers             1 ──< many  SellerProducts      via SellerID
Products            1 ──< many  SellerProducts      via ProductID
Customers           1 ──< many  CustomerAddresses   via CustomerID
Orders              1 ──< many  Shipments           via OrderID
CustomerAddresses   1 ──< many  Shipments           via AddressID
OrderItems          1 ──< many  Returns             via OrderItemID
OrderItems          1 ──< many  ProductReviews      via OrderItemID
Products            1 ──< many  ProductReviews      via ProductID
Customers           1 ──< many  ProductReviews      via CustomerID
Orders              1 ──< many  OrderCoupons        via OrderID
Coupons             1 ──< many  OrderCoupons        via CouponID
Sellers             1 ──< many  SellerPayouts       via SellerID
Orders              1 ──< many  OrderStatusHistory  via OrderID
```

Read each line as "one parent row has many child rows" (`1 ──── 1`: exactly one, a detail table that shares the parent's key). Every foreign key uses NO ACTION: a parent can't be deleted while children point to it.

### The tables and their grain

**Grain** means "one row = one what?". Always say the grain when you describe a table in an interview.

| Table | Kind | Grain (one row is…) | Keys | Rules (CHECK) |
|---|---|---|---|---|
| `Customers` ★ | Master | one customer | PK `CustomerID`; unique `CustomerCode` | — |
| `Sellers` ★ | Master | one seller | PK `SellerID`; unique `SellerCode` | — |
| `Products` ★ | Master | one listed product | PK `ProductID`; unique `SKU` | `UnitPrice > 0` |
| `Orders` ★ | Transaction | one order by one customer from one seller | PK `OrderID`; unique `OrderReference` | `SalesChannel IN ('A','B','C')`<br>`OrderStatus IN ('Open','Closed','Pending')`<br>`OrderTotal >= 0`<br>`ItemCount > 0`<br>`ParentOrderID IS NULL OR ParentOrderID <> OrderID` |
| `OrderItems` ★ | Transaction | one product on one order | PK `OrderItemID`; unique `OrderID, ProductID` | `Quantity > 0`<br>`UnitPrice >= 0` |
| `Payments` ★ | Transaction | one payment towards one order | PK `PaymentID` | `PaymentMethod IN ('Card','Wallet','GiftCard','COD')`<br>`PaidAmount > 0` |
| `Categories` | Master | Category tree: eight departments (parent NULL), each with ten product categories. | PK `CategoryID`; unique `CategoryName` | — |
| `ProductListings` | Master | Catalogue details (1:1 with products): category, brand, color and listing date. | PK `ProductID` | — |
| `SellerProducts` | Master | Which seller lists which product. Every order line's product is listed by the order's seller, and sellers only list products from their own department. | PK `SellerProductID`; unique `SellerID, ProductID`, `SellerSku` | `StockUnits >= 0` |
| `CustomerAddresses` | Master | Postal addresses. Each customer has exactly one primary address (Shipping); about 30% also have a Billing address. | PK `AddressID`; unique `CustomerID, AddressType` | — |
| `Shipments` | Transaction | Order shipments to the customer's Shipping address. Closed orders are delivered; about half of Open orders have shipped; Pending orders have not. | PK `ShipmentID`; unique `OrderID` | `DeliveryMethod IN ('Standard','Express','Locker')`<br>`ShipmentStatus IN ('Delivered','InTransit')`<br>`DeliveredAt IS NULL OR DeliveredAt > ShippedAt` |
| `Returns` | Transaction | Return requests on delivered order lines. Refunded: refund_amount = return_quantity × line unit_price. | PK `ReturnID`; unique `OrderItemID` | `ReturnQuantity > 0`<br>`ReturnStatus IN ('Refunded','Rejected','Requested')`<br>`(ReturnStatus = 'Refunded' AND RefundAmount IS NOT NULL) OR (ReturnStatus <> 'Refunded' AND RefundAmount IS NULL)` |
| `ProductReviews` | Transaction | Verified-purchase reviews; product and customer always match the reviewed line. | PK `ReviewID`; unique `OrderItemID` | `Rating BETWEEN 1 AND 5` |
| `Coupons` | Master | Coupon campaigns. WELCOME10 applies only to a customer's first order. | PK `CouponID`; unique `CouponCode` | `DiscountPercent BETWEEN 0 AND 100`<br>`EndDate >= StartDate` |
| `OrderCoupons` | Transaction | Coupon redeemed on an order (at most one). order_total is already after the discount, so pre-discount value = order_total + discount_amount. | PK `OrderCouponID`; unique `OrderID` | `DiscountAmount >= 0` |
| `SellerPayouts` | Transaction | Monthly marketplace settlements. gross_sales = sum of the seller's Closed order_total by order month; commission = gross × department rate; net_payout = gross_sales − commission_amount. | PK `PayoutID`; unique `SellerID, PayoutMonth` | `GrossSales >= 0`<br>`CommissionAmount >= 0` |
| `OrderStatusHistory` | Transaction | Workflow history of orders: Pending → Open → Closed. The latest row per order matches its current status. Closed is the delivery time. | PK `StatusHistoryID`; unique `OrderID, ToStatus` | `ToStatus IN ('Pending','Open','Closed')`<br>`FromStatus IS NULL OR FromStatus IN ('Pending','Open')` |

- **Master tables** (`Customers`, `Sellers`, `Products`, `Categories`, `ProductListings`, `SellerProducts`, `CustomerAddresses`, `Coupons`) change slowly. Most have no dates; the ones that do are reference data whose dates describe the thing itself (a hire date, an opening date, a validity window) or one-to-one detail tables of a master row (`1 ──── 1` above). In a warehouse they become **dimensions**.
- **Transaction tables** (`Orders`, `OrderItems`, `Payments`, `Shipments`, `Returns`, `ProductReviews`, `OrderCoupons`, `SellerPayouts`, `OrderStatusHistory`) have dates and grow every day. In a warehouse they become **facts**. `Orders` is the main business event.
- **Load order** is parents first: `Customers` → `Sellers` → `Products` → `Orders` → `OrderItems` → `Payments` → `Categories` → `ProductListings` → `SellerProducts` → `CustomerAddresses` → `Shipments` → `Returns` → `ProductReviews` → `Coupons` → `OrderCoupons` → `SellerPayouts` → `OrderStatusHistory`. Deletes go the other way, children first. You will see this rule again in every flow below.
- **Codes in the practice data:** `SalesChannel` A = mobile app, B = website, C = voice assistant. Closed = delivered and paid; Open = in progress (cash-on-delivery orders are unpaid until delivery); Pending = awaiting payment. `OrderTotal` equals the sum of its items.
- **Two children of `Orders`:** items and payments. Joining both to the order in one query multiplies every amount (3 lines × 2 payments = 6 rows per order). Aggregate each child separately, then join. This is the most common money bug in e-commerce reporting.
- **Price charged vs list price:** `OrderItems.UnitPrice` is what the customer paid after discounts; `Products.UnitPrice` is today's listing price.
- **An order can have no payment** (unpaid or COD not collected yet). Use LEFT JOIN and treat missing payments as 0 paid, not as missing orders.
- **Volume:** this company has the most orders of all nine; it's the one to use for performance and partitioning discussions.

### Source → target naming

The source scripts are SQL Server. The AWS platform runs Postgres, so AWS Control Tower translates the model: names become snake_case and types are mapped. Defaults, CHECKs, keys and foreign keys are carried over.

| Source (SQL Server) | Target (RDS Postgres) |
|---|---|
| `[ecommerce].[Orders]` | `ecommerce.orders` in database `ecommerce_everyday_bazaar` |
| `OrderID int` | `order_id integer` |
| `OrderReference nvarchar(80)` | `order_reference varchar(80)` |
| `OrderTotal decimal(12,2)` | `order_total numeric(12,2)` |
| `PlacedAt datetime2(3)` | `placed_at timestamp(3)` |
| `RecordedAt datetimeoffset(3)` | `recorded_at timestamptz(3)` |
| `OrderStatus ... DEFAULT ('Open')` | `order_status ... DEFAULT 'Open'` |

Download the generated script from the RDS card (**Download DDL script**) and compare it with `sql/full/schema_solution.sql`.

---

## 4. The architecture

### The big picture

```text
 SOURCE                     INGESTION                       STORAGE / SERVING                        CONSUMPTION
 ──────                     ─────────                       ─────────────────                        ───────────

                       ┌─ Batch ───────────────────┐
 Source database       │ initial load + daily      │      ┌─ S3 data lake ───────────────────┐
 (OLTP, SQL Server),   │ delta batches as files    ├────► │ landing → raw → curated →        │ ───► Athena / Spark /
 17 tables in schema   │ CSV · Parquet · JSON ·    │      │ analytics                        │      DuckDB SQL,
  ecommerce            │ XML · zipped CSV          │      └──────┬───────────────────────────┘      dashboards
        │              └───────────────────────────┘             │ COPY (load from S3)
        │                                                        ▼
        │                                               ┌─ Operational stores ─────────────┐
        │                                               │ Amazon RDS (Postgres)  relational│ ───► SQL reports
        │                                               │ Amazon DynamoDB        key-value │ ───► APIs / apps
        │                                               │ Amazon DocumentDB      documents │
        │                                               └──────────────────────────────────┘
        │              ┌─ Real-time (CDC) ─────────┐
        └─ changes ──► │ change events             │
                       │  ├► Amazon MSK (Kafka)    ├────► consumers (alerts, apps) and
                       │  ├► Amazon SQS            │      archive to S3 landing zone
                       │  └► Kinesis Data Streams  │      (stream/ · sqs/ · kinesis/)
                       └───────────────────────────┘

 CONTROL PLANE: the AWS Control Tower page + control-tower-api create every resource, run the loads,
 run the stream and produce the reports. Everything runs locally in Docker on Floci (an AWS emulator).
```

### Every component and why it is there

| Layer | Component | Everyday Bazaar name | Why it exists |
|---|---|---|---|
| Source | SQL Server OLTP database | schema `ecommerce` | Where the business writes data. Optimised for many small writes, not for reports. |
| Batch ingestion | S3 landing-zone bucket | `s3://ecommerce-everyday-bazaar-landing-zone` | The drop zone for files exported from the source: one initial (full) load, then delta (incremental) batches. |
| Data lake zones | S3 zone buckets | `ecommerce-everyday-bazaar-raw`, `-curated`, `-analytics` | The medallion layers (bronze/silver/gold): as received → cleaned and de-duplicated → report-ready. |
| Relational store | Amazon RDS for PostgreSQL | database `ecommerce_everyday_bazaar` on instance `tinitiate-rds` | A full relational copy with all keys and FKs, for SQL reporting and joins. |
| Key-value store | Amazon DynamoDB | one table per source table, e.g. `ecommerce-everyday-bazaar-orders` | Fast lookups by key for apps. Each foreign key gets a global secondary index. |
| Document store | Amazon DocumentDB (MongoDB-compatible) | one collection per table, with a JSON-schema validator | Flexible JSON documents for apps; validators enforce types and allowed values. |
| Streaming log | Amazon MSK (Kafka) | topics `ecommerce-everyday-bazaar.ecommerce.<table>`, 3 partitions | Company-wide event backbone: many teams read the same changes; replayable for 7 days. |
| Queue | Amazon SQS | `ecommerce-everyday-bazaar-changes` (Standard), `…-changes.fifo`, `…-landing-events`, each with a dead-letter queue | Work items that exactly one worker should process, e.g. "a new file arrived, load it". |
| Streaming log (AWS-native) | Kinesis Data Streams | `ecommerce-everyday-bazaar-changes`, 2 shards | Same idea as Kafka with no brokers to manage; feeds Lambda / Firehose. |
| Control plane | AWS Control Tower page + `control-tower-api` (Python, FastAPI) | the **AWS Control Tower** tab | Creates resources, runs loads and streams, shows reports. |
| Environment | Docker Compose + Floci | `enterprise-appliance-docker/` | Emulates AWS locally: no account, no cost. Same APIs (boto3, aws cli) as real AWS. |

### Why batch **and** streaming?

- **Batch** (files in S3) is simple, cheap and easy to reload: good for history, large volumes and the data warehouse. Latency: hours (once a day).
- **Streaming** (CDC events) delivers each change within seconds: good for alerts, live dashboards and keeping other systems in sync.
- Real companies usually run both: streaming for freshness, batch for completeness and reprocessing (a **lambda architecture**; doing everything from the stream is a **kappa architecture**).

### Why three databases?

Each target is chosen for its **access pattern**:

| Question | Best target |
|---|---|
| "Totals by month and region, joined across 17 tables" | RDS Postgres (SQL, joins) or the S3 analytics zone (Athena) |
| "Show order 1042 to the app in 5 ms" | DynamoDB (key lookup) |
| "Store the whole order with its child rows nested inside, as one JSON document" | DocumentDB |

---

## 5. How data moves from source to target

There are six flows. Learn them in this order.

### Flow 1 — Initial (full) load: source → S3 → RDS

```text
 source tables ──export──► s3://ecommerce-everyday-bazaar-landing-zone/csv/small/initial/
                       ├── customers/part-00000.csv
                       ├── sellers/part-00000.csv
                       ├── products/part-00000.csv
                       ├── orders/part-00000.csv   (… part-00099 for Large)
                       ├── order_items/part-00000.csv
                       ├── payments/part-00000.csv
                       ├── categories/part-00000.csv
                       ├── product_listings/part-00000.csv
                       ├── seller_products/part-00000.csv
                       ├── customer_addresses/part-00000.csv
                       ├── shipments/part-00000.csv
                       ├── returns/part-00000.csv
                       ├── product_reviews/part-00000.csv
                       ├── coupons/part-00000.csv
                       ├── order_coupons/part-00000.csv
                       ├── seller_payouts/part-00000.csv
                       ├── order_status_history/part-00000.csv
                       └── _manifest.json   ← every file: table, row count, size
                                        │
                                        ▼  COPY, parent tables first
                  RDS ecommerce_everyday_bazaar: customers → sellers → products → orders → order_items → payments → categories → product_listings → seller_products → customer_addresses → shipments → returns → product_reviews → coupons → order_coupons → seller_payouts → order_status_history
```

1. **Extract:** every row of every table is written to the landing zone as part files, in the format you choose (CSV, Parquet, JSON Lines, XML or zipped CSV). Path: `<format>/<size>/initial/<table>/part-NNNNN.<ext>`.
2. **Manifest:** `_manifest.json` lists each file with its table, row count and size. The loader and the reports trust the manifest, so they can check that every file arrived and every row was loaded.
3. **Load:** RDS empties the tables, then COPYs the files **parent-first**, so every foreign key finds its parent. This is what `aws_s3.table_import_from_s3` does on real RDS.
4. **Sizes:** Small ≈ 200 records, Medium ≈ 100,000, Large ≈ 1,000,000 (S3 and DocumentDB). Master tables stay small; transaction tables grow. Big tables are split into 10 or 100 files so they can be loaded in parallel.

### Flow 2 — Incremental (delta) loads: what changed since yesterday

Every delta batch is a set of files under `<format>/<size>/delta/batch-NNNN/<table>/`. Each row carries three extra columns:

| Column | Meaning |
|---|---|
| `change_type` | `INSERT`, `UPDATE` or `DELETE` |
| `change_ts` | when the change happened |
| `batch_id` | which batch it belongs to |

A batch is about **70% inserts** (new `Orders` rows with their child rows, and a few new master rows), **20% updates** (a status moves on, an amount is corrected) and **10% deletes** (a cancelled `Orders` row is removed together with its child rows). Every table gets at least one insert, update and delete in every batch.

Applying a batch to the target, in **one transaction**:

1. Insert the `INSERT` rows, **parent tables first**.
2. Replace the `UPDATE` rows by primary key (the last update per row wins).
3. Delete the `DELETE` rows, **child tables first**.

If anything fails, the transaction rolls back and the batch can be run again: the load is **idempotent**. Batches are applied **in order**; the loader records which batches it has applied so it never applies one twice. The same logic is in [`rds_load_from_s3.py`](https://github.com/jaykumsi/enterprise-appliance/blob/main/enterprise-appliance-docker/clients/rds_load_from_s3.py), which you can download from the RDS card and read.

### Flow 3 — Real-time change data capture (CDC): source → Kafka / SQS / Kinesis

Instead of waiting for tomorrow's file, every change is published as soon as it happens, as a **change event**. In a real company a CDC tool (Debezium, AWS DMS) reads the database's transaction log; here the **Real-time change stream** card produces the events.

A Everyday Bazaar change event, when a customer pays part of order 88412 with a gift card (values are illustrative):

```json
{
  "op": "c",
  "before": null,
  "after": {
    "payment_id": 120544,
    "order_id": 88412,
    "payment_method": "GiftCard",
    "paid_amount": 25.0,
    "paid_at": "2024-03-07T19:02:11.400"
  },
  "ts_ms": 1795926193710,
  "source": {
    "company": "ecommerce-everyday-bazaar",
    "db": "ecommerce_everyday_bazaar",
    "schema": "ecommerce",
    "table": "payments",
    "snapshot": false,
    "seq": 1424
  }
}
```

- `op`: `r` snapshot read, `c` insert, `u` update, `d` delete. `after` is the new row; for a delete, `before` holds the deleted row.
- `source.seq` rises by one with every event: it gives the overall order and lets consumers remove duplicates.
- **Snapshot first, then changes.** The stream first publishes every existing row once (`op: "r"`), then live changes. A new consumer builds its tables from the snapshot and then applies the changes.

Where each event goes, and how order is kept **per row**:

| Destination | Name | Ordering key | Notes |
|---|---|---|---|
| Kafka (MSK) | topic `ecommerce-everyday-bazaar.ecommerce.payments` (one per table) | message key = primary key `{"payment_id":120544}` → same partition | Master tables (`customers`, `sellers`, `products`, `categories`, `product_listings`, `seller_products`, `customer_addresses`, `coupons`) are **compacted** topics (latest value per key); a delete is followed by a **tombstone** (null value). Transaction topics keep 7 days. |
| SQS FIFO | `ecommerce-everyday-bazaar-changes.fifo` | `MessageGroupId = payments:120544` | Each message processed by one worker, then deleted. 3 failures → dead-letter queue. |
| SQS Standard | `ecommerce-everyday-bazaar-changes` | none (best effort) | At-least-once, may arrive out of order: sort by `seq`. |
| Kinesis | `ecommerce-everyday-bazaar-changes` (one stream, 2 shards) | partition key `payments:120544` → same shard | Plain log, no compaction. Consumers keep checkpoints (KCL: in DynamoDB). |

**Safe order inside each micro-batch:** inserts parent-first, then updates, then deletes child-first. A consumer that applies events in the order received never breaks a foreign key.

### Flow 4 — Stream → data lake (archive to S3)

Kafka, SQS and Kinesis are not long-term storage. To keep history for analytics, events are written to S3 as files, partitioned by table, date and hour:

```text
 Kafka   ─ Kafka Connect S3 sink style ─► stream/<format>/orders/date=2024-03-07/hour=14/orders+<partition>+<offset>.parquet
 SQS     ─ SQS-triggered Lambda style  ─► sqs/<queue>/<format>/orders/date=…/hour=…/…
 Kinesis ─ Amazon Data Firehose style  ─► kinesis/<format>/orders/date=…/hour=…/…
```

- **Commit after write.** The archiver saves its position (Kafka offset, Kinesis checkpoint, SQS delete) only **after** the file is safely in S3. If it crashes, it redoes the work: **at-least-once**, never lost. Duplicates are removed later using `seq`.
- **Logs vs queue:** Kafka and Kinesis keep the messages, so you can delete the archive and rebuild it. Archiving SQS **empties the queue**.
- `date=`/`hour=` folders are **Hive-style partitions**: Athena, Spark and DuckDB turn them into columns, so a query for one day reads only that day's files.

```sql
-- DuckDB, straight from Floci's S3 (see the Docker README for the SET lines)
SELECT change_type, count(*)
FROM read_parquet('s3://ecommerce-everyday-bazaar-landing-zone/stream/parquet/orders/*/*/*.parquet', hive_partitioning = true)
GROUP BY change_type;
```

### Flow 5 — Event-driven ingestion: S3 → SQS → loader

Every new file in the landing zone sends an S3 "object created" event to `ecommerce-everyday-bazaar-landing-events`. A loader receives the message, loads the file named in it (bucket + key), then deletes the message. No polling, no schedule: **the file's arrival triggers the load**. If the loader fails 3 times, the message goes to the dead-letter queue for someone to inspect.

### Flow 6 — Through the lake zones: landing → raw → curated → analytics

AWS Control Tower fills the **landing** zone. Moving data through the other zones is the students' own job (Glue, Spark, Athena, DuckDB or Python):

| Step | From → to | What happens | Everyday Bazaar example |
|---|---|---|---|
| Ingest | landing → raw | Copy as received, add load metadata (file name, load time). Never change the data. | `aws s3 cp s3://ecommerce-everyday-bazaar-landing-zone/csv/ s3://ecommerce-everyday-bazaar-raw/csv/ --recursive` |
| Clean & conform | raw → curated | Fix types, trim and standardise text, de-duplicate on `seq`, apply deltas (latest row per key, drop deleted keys), validate FKs. Store as Parquet. | `order_reference = UPPER(TRIM(...))`; one current row per key; payments summed per order |
| Model | curated → analytics | Build report-ready tables: facts and dimensions (a **star schema**) and pre-aggregated summaries. | the star schema below |

```text
                     dim_date
                        │
 dim_customer ── fact_order ── dim_seller          grain: one order
                        │                            measures: order_total, item_count
     fact_order_item ── dim_product                  grain: one order line
     fact_payment                                    grain: one payment (measure: paid_amount)
```

---

## 6. How the reports work

There are two kinds of reports. Be ready to talk about both.

### 6a. Business reports (what managers read)

They run on the curated / analytics data (Athena, DuckDB) or on the RDS copy (SQL). The logic is the same. Examples in Postgres SQL on the RDS copy (`localhost:7001`, database `ecommerce_everyday_bazaar`):

**1. Daily orders, GMV and average order value**

```sql
SELECT order_date,
       count(*)                   AS orders,
       sum(order_total)           AS gmv,
       round(avg(order_total), 2) AS aov
FROM ecommerce.orders
GROUP BY order_date
ORDER BY order_date;
```

**2. Order vs lines vs payments (three-way reconciliation)**

```sql
WITH lines AS (
  SELECT order_id, sum(quantity * unit_price) AS line_total
  FROM ecommerce.order_items GROUP BY order_id),
paid AS (
  SELECT order_id, count(*) AS payments, sum(paid_amount) AS paid_total
  FROM ecommerce.payments GROUP BY order_id)
SELECT o.order_id, o.order_total,
       coalesce(l.line_total, 0) AS line_total,
       coalesce(p.paid_total, 0) AS paid_total,
       coalesce(p.payments, 0)   AS payments
FROM ecommerce.orders o
LEFT JOIN lines l ON l.order_id = o.order_id
LEFT JOIN paid  p ON p.order_id = o.order_id
WHERE o.order_total IS DISTINCT FROM coalesce(l.line_total, 0)
   OR o.order_total IS DISTINCT FROM coalesce(p.paid_total, 0);
```

Each child table is aggregated in its own CTE **before** the join, so the order total is never multiplied by lines or payments. On the practice data the line totals always match; the rows returned are Open cash-on-delivery and Pending orders that are not paid yet. A Closed order in this list is a real problem.

**3. Sales per seller and department**

```sql
SELECT s.department, s.seller_name,
       count(*)           AS orders,
       sum(o.order_total) AS gmv
FROM ecommerce.orders o
JOIN ecommerce.sellers s ON s.seller_id = o.seller_id
GROUP BY s.department, s.seller_name
ORDER BY gmv DESC;
```

**Other reports the business asks for**

| Report | Logic in one line |
|---|---|
| Payment method mix | `count(*)`, `sum(paid_amount)` per `payment_method` |
| Unpaid orders | orders with no payments (anti-join) |
| Discount depth | list `products.unit_price` vs charged `order_items.unit_price` |
| Repeat customers | customers with orders in several weeks; `LAG()` for days between orders |
| Top products per department | `RANK()` over quantity sold |

### 6b. Platform reports (how engineers prove the pipeline works)

Every card on the **AWS Control Tower** page has a **Report** tab. These answer *"did the data arrive, and is it complete?"*

| Report | What it shows | How it is computed |
|---|---|---|
| **RDS** | tables, rows and size per table, columns, foreign keys, database size | `count(*)` and `pg_total_relation_size()` per table, `pg_database_size()` for the database; columns and keys come from the data model |
| **DynamoDB** | items per table, key, indexes, loads applied | DynamoDB `DescribeTable` and the load history |
| **DocumentDB** | documents, size and indexes per collection | collection statistics |
| **S3 bucket report** | buckets, objects, size and records; records per table (initial and delta); every load folder | lists the buckets and reads each folder's `_manifest.json` (it never opens the data files, so it's fast) |
| **Stream report** (Kafka, SQS, Kinesis) | messages per topic and partition with snapshot / insert / update / delete / tombstone counts; SQS waiting, in-flight, delayed; Kinesis records per shard and table; the newest messages | runs the client program [`stream_report.py`](https://github.com/jaykumsi/enterprise-appliance/blob/main/enterprise-appliance-docker/clients/stream_report.py) |
| **Change stream** | snapshot rows, events sent, held-back changes, recent runs, files in the three S3 archives | the stream's own counters |

**How the stream report works, step by step** (a good "explain some code" answer):

```text
 Run report (page) ──POST /api/companies/ecommerce-everyday-bazaar/stream/report──► control-tower-api
        │                                                    runs stream_report.report() in the background
        ▼
 1. Kafka:   boto3 "kafka" client → find cluster tinitiate-msk → get bootstrap brokers
             confluent-kafka consumer → assign every partition of every ecommerce-everyday-bazaar.* topic
             → read from the beginning → count op r/c/u/d and tombstones, per topic and partition
             (assign, don't subscribe, and commit nothing → no consumer group is created, nothing changes)
 2. SQS:     boto3 get_queue_attributes → waiting / in-flight / delayed per queue
             (never receives: a receive counts as a delivery attempt and could push messages to the DLQ)
 3. Kinesis: boto3 list_shards → get_shard_iterator(TRIM_HORIZON) → get_records → count per shard and table
             (saves no checkpoint)
        │
        ▼
 Result saved in the control_tower_exports volume ──GET …/stream/report──► Report tabs on the Kafka, SQS and Kinesis cards
```

- **boto3 cannot read Kafka messages.** boto3 talks to AWS management APIs (find the MSK cluster). Messages use Kafka's own protocol, so a Kafka client (`confluent-kafka`) reads them.
- **It is read-only by design.** Reading Kafka and Kinesis doesn't change them; reading SQS would, so the report only counts SQS.
- **Kafka shows more messages than SQS or Kinesis** because each delete on a Kafka topic is followed by a tombstone. Example: a 198-row snapshot plus 300 changes, 52 of them deletes → Kafka 550, SQS and Kinesis 498 each.
- **Reconciliation.** Snapshot rows + inserts − deletes per table should equal the row count in the target. That is how you prove source and target match.

```bash
pip install boto3 confluent-kafka
python clients/stream_report.py ecommerce-everyday-bazaar --show 3
```

---

## 7. Data quality and reliability

These are the points that separate a junior answer from a senior one.

| Topic | What can go wrong | How this platform handles it |
|---|---|---|
| **Referential integrity** | A child row arrives before its parent, or a parent is deleted while children remain | Inserts parent-first, deletes child-first, in batches and in the stream. Every FK stays enabled. |
| **Duplicates** | All three services deliver **at least once**; a crashed consumer re-reads | Each event has `source.seq`; curated keeps one row per key (latest `seq`). Delta batches are applied once, tracked by `batch_id`. |
| **Ordering** | An update processed before its insert | Partition / shard / message-group key = the row's primary key, so one row's changes stay in order. |
| **Poison messages** | One bad message blocks a worker forever | SQS moves it to the dead-letter queue after 3 tries; redrive after the fix. |
| **Partial loads** | The job dies halfway through a batch | One transaction per batch; offsets/checkpoints saved only after the write. Re-running is safe. |
| **Completeness** | A file is missing or truncated | `_manifest.json` row counts vs rows loaded; the bucket report and the RDS report. |
| **Fan-out joins** | A parent amount is summed after joining to its child rows, so it is counted once per child | Aggregate child tables first, or sum at the parent's grain (see the reports above). |
| **NULLs** | NULL treated as 0, or silently skipped | Report missing values separately; `SUM` skips NULLs, `COUNT(col)` ≠ `COUNT(*)`. |
| **Messy text** | `' Alpha-One '` vs `'ALPHA-ONE'` don't match | Trim and standardise case in the curated zone. |
| **Schema translation** | SQL Server types don't exist in Postgres | Automated DDL translation; compare with the original script. |
| **PII, PCI DSS, GDPR / CCPA** (real world) | Customer names leak; card data ends up in the lake; a deletion request can't be honoured | Never store card numbers (only payment method and amount), mask customer data in analytics, least-privilege IAM, encrypt at rest and in transit, and design the lake so a customer's rows can be found and deleted. |

---

## 8. Interview kit

> **Be honest about where you did this.** Say it was a hands-on project on a simulated AWS environment during your training. Interviewers respect that, and the depth below is what they are actually testing.

### The 60-second pitch

> "I worked on a data platform for an online marketplace with tens of thousands of orders a year. The source was the order database: customers, sellers, products, orders, order items and payments, where one order can have several lines and be split across payment methods. Batch: a full load and daily delta files land in an S3 landing zone in CSV and Parquet and load into RDS Postgres parent-first, one transaction per batch. Real time: orders and payments are published as CDC events to Kafka on MSK, SQS and Kinesis, keyed by primary key, and archived to S3 by date and hour. Reports show daily GMV and average order value, sales per seller and department, and a three-way reconciliation of order totals, line totals and payments built to avoid fan-out double counting."

### The 2-minute deep dive (whiteboard order)

1. **Business:** what Everyday Bazaar does; the flow of the business; who reads the reports.
2. **Model:** draw the 17 tables; say the grain of `Orders`; masters vs transactions.
3. **Batch flow:** source → S3 landing (initial + deltas, manifest) → RDS (COPY, parent-first, one transaction per batch).
4. **Streaming flow:** CDC events → Kafka / SQS / Kinesis → archive to S3 (`date=`/`hour=`).
5. **Lake zones:** landing → raw → curated (dedupe, apply deltas) → analytics (star schema).
6. **Reports:** one business report (report 1 above), one pipeline report (stream report, reconciliation).
7. **Reliability:** at-least-once + dedupe on `seq`, ordering by key, DLQ, idempotent reloads.

### Questions you will be asked, with model answers

**Q: An order has 3 lines and 2 payments. What goes wrong if you join everything and sum?**
You get 6 rows for that order, so the order total is counted 6 times, line totals twice and payments three times. Aggregate lines and payments per order separately, then join.

**Q: How would you handle split payments in a report?**
Sum payments per order first; for the method mix, report at the payment grain. Never put payment method on the order row, because an order can have several.

**Q: How would you scale this to millions of orders a day?**
Partition the lake by order date, use Parquet, more Kafka partitions or Kinesis shards keyed by order ID, incremental (delta) processing in the curated zone, and pre-aggregated daily tables for dashboards.

**Q: What is the grain of your main fact table?**
One row per one order by one customer from one seller. OrderItems is a separate fact at the grain of one product on one order.

**Q: How did you handle incremental loads?**
Each delta file carries `change_type`, `change_ts` and `batch_id`. We apply a batch in one transaction: inserts parent-first, updates by primary key keeping the last one, deletes child-first. Batches are applied in order and recorded, so re-running is safe.

**Q: Why load parents first and delete children first?**
Because of foreign keys. `OrderItems`, `Payments`, `Shipments`, `OrderCoupons`, `OrderStatusHistory` needs its `Orders` row to exist, and `Orders` needs its master rows. Deleting in the other direction would leave orphans or be rejected.

**Q: What is CDC and why use it instead of daily files?**
Change data capture publishes each insert, update and delete as an event, usually by reading the database log, so other systems get changes in seconds without querying the source. Files are still useful for history and reprocessing.

**Q: Kafka vs Kinesis vs SQS: which would you pick?**
Kafka (MSK) when many teams need the same events and replay matters. Kinesis for an AWS-native log with no brokers, feeding Lambda or Firehose. SQS when each message is a job for exactly one worker, like "load this file". Kafka and Kinesis are logs (reading doesn't delete); SQS is a queue (the consumer deletes).

**Q: How do you keep events for the same row in order?**
The message key is the primary key. Kafka sends the same key to the same partition, Kinesis the same partition key (`payments:120544`) to the same shard, and SQS FIFO keeps one message group in order. Order is guaranteed per key, not globally.

**Q: How do you handle duplicates?**
All three services deliver at least once. Every event has a sequence number (`source.seq`); the curated layer keeps the latest version per primary key, which makes reprocessing idempotent.

**Q: What happens when a consumer keeps failing on one message?**
On SQS, after 3 receives without a delete the message moves to the dead-letter queue, so the rest keeps flowing; fix the bug and redrive. On Kafka the consumer decides: retry, skip, or write to an error topic.

**Q: What are compacted topics and tombstones?**
A compacted topic keeps only the latest value per key; we used it for master tables like `customers`, `sellers`. A tombstone is a message with a null value, sent after a delete, which tells compaction to remove the key.

**Q: Why Parquet in the lake?**
Columnar and compressed: a Large load is roughly 140 MB as CSV but under 20 MB as Parquet. Queries read only the columns they need, and types are preserved.

**Q: How did you partition the S3 data?**
By table, then `date=YYYY-MM-DD/hour=HH`. Athena, Spark and DuckDB use those folders as partition columns, so a query for one day reads only that day's files.

**Q: How do you prove the target matches the source?**
Row counts per table from the manifests vs the target tables, snapshot + inserts − deletes per table for the stream, and business checks such as monthly totals in both places.

**Q: How would you scale this?**
More Kafka partitions or Kinesis shards (per-key order still holds), many part files loaded in parallel, Glue or EMR (Spark) for the curated layer, Athena or Redshift for analytics, and orchestration with Step Functions or Airflow (MWAA) with alerts on failures and freshness.

**Q: What would you do differently?**
Add a schema registry (Avro/Protobuf) so producers can't break consumers; data-quality checks as a pipeline step (Great Expectations / Glue Data Quality); SCD Type 2 history for master data; real CDC (Debezium / DMS) on the source log.

### Numbers to remember

| Fact | Value |
|---|---|
| Source tables | 17 (8 master, 9 transaction) |
| Main event table | `Orders` (key `OrderID`) |
| Load sizes (S3 / DocumentDB) | Small ≈ 200, Medium ≈ 100,000, Large ≈ 1,000,000 records |
| Delta mix | ~70% inserts, ~20% updates, ~10% deletes |
| Kafka | 1 topic per table, 3 partitions, 7-day retention (masters compacted) |
| Kinesis | 1 stream, 2 shards, 7-day retention |
| SQS | Standard + FIFO + landing-events, DLQ after 3 tries, 30 s visibility, 4-day retention |
| Stream rate | 1 to 1,000 events per second |

---

## 9. Hands-on checklist

Do these once on the **AWS Control Tower** tab (Docker setup: [`enterprise-appliance-docker/README.md`](https://github.com/jaykumsi/enterprise-appliance/blob/main/enterprise-appliance-docker/README.md)). Then you can say *"I did this"* and describe what you saw.

- [ ] **RDS:** Create data model; download the DDL and compare it with `sql/full/schema_solution.sql`.
- [ ] **S3:** Create the landing-zone bucket; create a Small initial load in CSV and Parquet; open `_manifest.json`.
- [ ] **S3:** Generate two delta batches; open a `orders` delta file and find an INSERT, an UPDATE and a DELETE.
- [ ] **RDS:** Load initial data from S3, then apply the delta batches; check the RDS **Report** tab.
- [ ] **Kafka, SQS, Kinesis:** create the topics, queues and stream.
- [ ] **Change stream:** publish the snapshot, then **Publish N changes** with 25; **Peek** a `orders` event and read `op`, `after` and `seq`.
- [ ] **Kafka:** Read next 100 twice; watch the lag go down while the message count stays the same.
- [ ] **SQS:** Receive and delete 10 (count drops for good); Fail one message until it lands in the DLQ; move it back.
- [ ] **Deliver to data lake:** Deliver now from Kafka in Parquet; find `stream/parquet/orders/date=…/hour=…/`.
- [ ] **Reports:** Run the stream report; explain why Kafka has more messages than SQS.
- [ ] **SQL:** run the business reports in [section 6a](#6a-business-reports-what-managers-read) against RDS (`localhost:7001`).
- [ ] **Explain it:** give the 60-second pitch out loud, then draw the architecture from memory.
