# Maple & Main Stores: domain, architecture and data flow

[Maple & Main home](index.html) · [Table definitions](sql/questions/DOMAIN_GUIDE.md) · [Full data dictionary](lakehouse/README.md) · [Lakehouse project](lakehouse/PROJECT.md) · [AWS Control Tower](control-tower.html)

This guide is the story behind the Maple & Main data. Read it once from top to bottom, then do the hands-on checklist at the end. After that you should be able to answer the interview request *"Walk me through a project you worked on"* with confidence: the business, the data model, the architecture, how data moves from source to target, and how the reports are produced.

**Contents**

1. [The business in one page](#1-the-business-in-one-page)
2. [Retail words you must know](#2-retail-words-you-must-know)
3. [The data model](#3-the-data-model)
4. [The architecture](#4-the-architecture)
5. [How data moves from source to target](#5-how-data-moves-from-source-to-target)
6. [How the reports work](#6-how-the-reports-work)
7. [Data quality and reliability](#7-data-quality-and-reliability)
8. [Interview kit](#8-interview-kit)
9. [Hands-on checklist](#9-hands-on-checklist)

---

## 1. The business in one page

**Maple & Main Stores** is the selling division of a fictional retailer (its sister companies handle supply chain and distribution). Customers buy products in store and online; every order has line items and is settled by one or more payments. The business needs sales by channel and region, product performance and stock, and a reconciliation of order totals, line totals and payments without double counting.

### The flow of the business

1. **Customer.** A customer is registered in `Customers` (loyalty member, online account).
2. **Order.** The customer places an order in a sales channel (store, web, app): a row in `Orders` (status Open → Pending → Closed). A return or exchange points to the original through `ParentOrderID`.
3. **Lines.** Each product bought is a row in `OrderItems` with the price at the time.
4. **Pay.** The order is settled by one or more `Payments` (or not yet).
5. **Report.** Store, merchandising and finance teams see sales, stock and reconciliation.

### Who uses the data

| Team | What they ask | Tables they need |
|---|---|---|
| Store / channel managers | Sales and orders by channel and region per month | Orders, Customers |
| Merchandising | Best and worst sellers; price changes; low stock | OrderItems, Products |
| Finance | Order total vs line total vs payments; unpaid orders | Orders, OrderItems, Payments |
| Marketing / loyalty | Repeat customers and basket size | Orders, Customers |
| Customer service | Returns and exchanges | Orders |

### The core business problems this project solves

1. **One trusted copy of sales data** across stores and online, outside the POS and e-commerce systems.
2. **Fresh data:** sales reach dashboards and the sister divisions (supply chain, distribution) in seconds.
3. **Correct money figures:** totals, lines and payments reconciled without fan-out double counting.

> The data is synthetic (fictional companies and people). In a real company this data would be protected (PII, PCI DSS, GDPR / CCPA); see [section 7](#7-data-quality-and-reliability).

---

## 2. Retail words you must know

Interviewers in this industry use these words. Our tables use some of them directly; the others are real-world context you should recognise.

| Term | Meaning | In Maple & Main |
|---|---|---|
| POS | Point of sale: the till system in stores. A typical source system. | Our source database |
| Omnichannel | Selling through stores, web and app with one view of the customer. | `SalesChannel` (training codes A/B/C) |
| SKU | Stock-keeping unit: the product identifier. | `Products.SKU` |
| Basket / AOV | The products in one order / average order value. | Orders, OrderItems |
| Line item | One product on an order with quantity and price. | `OrderItems` |
| Tender | A way of paying: card, cash, gift card. | `Payments` |
| Stock on hand | Units available to sell. | `Products.StockQuantity` |
| Shrink | Stock lost to theft, damage or errors. | Know the name |
| Like-for-like (same-store) sales | Sales growth counting only stores open in both periods. | Know the name |
| PCI DSS / GDPR / CCPA | Card-data security / privacy laws. | Drives masking |

---

## 3. The data model

The source is a normalised **OLTP** (transaction processing) database: 18 tables in the `retail` schema of SQL Server, 3,276 rows in the sample data. This is the whole source system, the way a real retail company has it. The SQL course questions use 5 of these tables (marked ★ below: `Customers`, `Products`, `Orders`, `OrderItems`, `Payments`); the other 13 are the systems around them (people, reference data, details, history). Every target (S3, RDS, DynamoDB, DocumentDB, the streams) gets all 18.

The scripts: [`sql/full/schema_solution.sql`](sql/full/schema_solution.sql) creates every table and [`sql/full/data_setup.sql`](sql/full/data_setup.sql) loads the rows, in SQL Server. The same data as CSV, JSON and Parquet, with a column dictionary and a Databricks project, is in the [lakehouse folder](lakehouse/README.md).

```text
Customers           1 ──< many  Orders              via CustomerID
Orders              1 ──< many  Orders              via ParentOrderID   (self-reference: links to an earlier row)
Orders              1 ──< many  OrderItems          via OrderID
Products            1 ──< many  OrderItems          via ProductID
Orders              1 ──< many  Payments            via OrderID
Stores              1 ──< many  Employees           via StoreID
Employees           1 ──< many  Employees           via ManagerEmployeeID   (self-reference: links to an earlier row)
ProductCategories   1 ──< many  ProductCategories   via ParentCategoryID   (self-reference: links to an earlier row)
Products            1 ──── 1    ProductAttributes   via ProductID
ProductCategories   1 ──< many  ProductAttributes   via CategoryID
Customers           1 ──< many  CustomerAddresses   via CustomerID
Customers           1 ──< many  LoyaltyMembers      via CustomerID
Orders              1 ──< many  OrderFulfillments   via OrderID
Stores              1 ──< many  OrderFulfillments   via StoreID
OrderItems          1 ──< many  Returns             via OrderItemID
OrderItems          1 ──< many  ProductReviews      via OrderItemID
Products            1 ──< many  ProductReviews      via ProductID
Customers           1 ──< many  ProductReviews      via CustomerID
Orders              1 ──< many  OrderPromotions     via OrderID
Promotions          1 ──< many  OrderPromotions     via PromotionID
Stores              1 ──< many  StoreInventory      via StoreID
Products            1 ──< many  StoreInventory      via ProductID
Orders              1 ──< many  OrderStatusHistory  via OrderID
```

Read each line as "one parent row has many child rows" (`1 ──── 1`: exactly one, a detail table that shares the parent's key). Every foreign key uses NO ACTION: a parent can't be deleted while children point to it.

### The tables and their grain

**Grain** means "one row = one what?". Always say the grain when you describe a table in an interview.

| Table | Kind | Grain (one row is…) | Keys | Rules (CHECK) |
|---|---|---|---|---|
| `Customers` ★ | Master | one customer | PK `CustomerID`; unique `CustomerCode` | — |
| `Products` ★ | Master | one product (SKU) | PK `ProductID`; unique `SKU` | `UnitPrice >= 0`<br>`StockQuantity >= 0` |
| `Orders` ★ | Transaction | one order by one customer | PK `OrderID`; unique `OrderReference` | `SalesChannel IN ('A','B','C')`<br>`OrderStatus IN ('Open','Closed','Pending')`<br>`OrderTotal >= 0`<br>`PackageCount > 0`<br>`ParentOrderID IS NULL OR ParentOrderID <> OrderID` |
| `OrderItems` ★ | Transaction | one product on one order | PK `OrderItemID`; unique `OrderID, ProductID` | `Quantity > 0`<br>`UnitPrice >= 0` |
| `Payments` ★ | Transaction | one payment towards one order | PK `PaymentID`; unique `PaymentReference` | `PaidAmount > 0` |
| `Stores` | Master | Physical stores, one per city. In-store orders are fulfilled by a store in the customer region. | PK `StoreID`; unique `StoreCode` | `StoreFormat IN ('Flagship','Standard','Outlet')` |
| `Employees` | Master | Staff. Each store has one Store Manager (manager_employee_id NULL) and the rest report to them. | PK `EmployeeID`; unique `Email` | `EmploymentStatus IN ('Active','OnLeave','Terminated')`<br>`TerminationDate IS NULL OR TerminationDate >= HireDate`<br>`ManagerEmployeeID IS NULL OR ManagerEmployeeID <> EmployeeID` |
| `ProductCategories` | Master | Two-level category tree: three departments (parent NULL) and their categories. | PK `CategoryID`; unique `CategoryName` | — |
| `ProductAttributes` | Master | One row per product (1:1 with products): category, brand, color and launch date. | PK `ProductID` | — |
| `CustomerAddresses` | Master | Postal addresses. Each customer has exactly one primary address (Shipping); about 30% also have a Billing address. | PK `AddressID`; unique `CustomerID, AddressType` | — |
| `LoyaltyMembers` | Master | Loyalty programme. points_balance = whole dollars of the member's Closed 2024 order totals; tier Gold ≥ 1000, Silver ≥ 400, else Bronze. | PK `LoyaltyID`; unique `CustomerID`, `LoyaltyNumber` | `Tier IN ('Bronze','Silver','Gold')`<br>`PointsBalance >= 0` |
| `OrderFulfillments` | Transaction | How each non-Pending order was fulfilled. Store orders (channel B) are completed in store; web and phone orders ship from a store. Closed shipped orders are delivered, Open ones in transit. | PK `FulfillmentID`; unique `OrderID` | `FulfillmentType IN ('InStore','Ship')`<br>`FulfillmentStatus IN ('Completed','Delivered','InTransit')`<br>`DeliveredDate IS NULL OR DeliveredDate >= ShippedDate` |
| `Returns` | Transaction | Returned order lines (Closed orders only). refund_amount = return_quantity × the line unit_price; return_quantity never exceeds the line quantity. | PK `ReturnID`; unique `OrderItemID` | `ReturnQuantity > 0`<br>`RefundAmount >= 0` |
| `ProductReviews` | Transaction | Verified-purchase reviews: product_id and customer_id always match the reviewed order line. | PK `ReviewID`; unique `OrderItemID` | `Rating BETWEEN 1 AND 5` |
| `Promotions` | Master | Marketing promotions. Order prices already include the discount. | PK `PromotionID`; unique `PromotionCode` | `DiscountPercent BETWEEN 0 AND 100`<br>`EndDate >= StartDate` |
| `OrderPromotions` | Transaction | Promotion applied to an order (at most one). The order date always falls inside the promotion window. | PK `OrderPromotionID`; unique `OrderID` | — |
| `StoreInventory` | Transaction | Store shelf stock on 2025-01-01. Each store ranges 20 of the 100 products. | PK `InventoryID`; unique `StoreID, ProductID` | `QuantityOnHand >= 0`<br>`ReorderLevel >= 0` |
| `OrderStatusHistory` | Transaction | Workflow history of orders: Pending → Open → Closed. The latest row per order matches its current status. | PK `StatusHistoryID`; unique `OrderID, ToStatus` | `ToStatus IN ('Pending','Open','Closed')`<br>`FromStatus IS NULL OR FromStatus IN ('Pending','Open')` |

- **Master tables** (`Customers`, `Products`, `Stores`, `Employees`, `ProductCategories`, `ProductAttributes`, `CustomerAddresses`, `LoyaltyMembers`, `Promotions`) change slowly. Most have no dates; the ones that do are reference data whose dates describe the thing itself (a hire date, an opening date, a validity window) or one-to-one detail tables of a master row (`1 ──── 1` above). In a warehouse they become **dimensions**.
- **Transaction tables** (`Orders`, `OrderItems`, `Payments`, `OrderFulfillments`, `Returns`, `ProductReviews`, `OrderPromotions`, `StoreInventory`, `OrderStatusHistory`) have dates and grow every day. In a warehouse they become **facts**. `Orders` is the main business event.
- **Load order** is parents first: `Customers` → `Products` → `Orders` → `OrderItems` → `Payments` → `Stores` → `Employees` → `ProductCategories` → `ProductAttributes` → `CustomerAddresses` → `LoyaltyMembers` → `OrderFulfillments` → `Returns` → `ProductReviews` → `Promotions` → `OrderPromotions` → `StoreInventory` → `OrderStatusHistory`. Deletes go the other way, children first. You will see this rule again in every flow below.
- **Codes in the practice data:** `SalesChannel` A = web, B = store, C = phone. Order totals equal line values before tax and shipping. Closed = fully paid, Open = partly paid, Pending = unpaid.
- **Two children of `Orders`:** items and payments. Joining both in one query multiplies amounts. Aggregate each child separately, then join.
- **Order lines keep the historical price;** `Products.UnitPrice` is the current price.
- **`Products.StockQuantity` is a current value, not history.** Updates overwrite it; to see stock over time, use the change events or daily snapshots in the lake.
- **Sister companies:** Maple & Main Supply Chain buys and makes the products; Maple & Main Distribution delivers them. Same retailer, separate databases: a good "data domains / data mesh" talking point.

### Source → target naming

The source scripts are SQL Server. The AWS platform runs Postgres, so AWS Control Tower translates the model: names become snake_case and types are mapped. Defaults, CHECKs, keys and foreign keys are carried over.

| Source (SQL Server) | Target (RDS Postgres) |
|---|---|
| `[retail].[Orders]` | `retail.orders` in database `retail_maple_main_stores` |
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
 18 tables in schema   │ CSV · Parquet · JSON ·    │      │ analytics                        │      DuckDB SQL,
  retail               │ XML · zipped CSV          │      └──────┬───────────────────────────┘      dashboards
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

| Layer | Component | Maple & Main name | Why it exists |
|---|---|---|---|
| Source | SQL Server OLTP database | schema `retail` | Where the business writes data. Optimised for many small writes, not for reports. |
| Batch ingestion | S3 landing-zone bucket | `s3://retail-maple-main-stores-landing-zone` | The drop zone for files exported from the source: one initial (full) load, then delta (incremental) batches. |
| Data lake zones | S3 zone buckets | `retail-maple-main-stores-raw`, `-curated`, `-analytics` | The medallion layers (bronze/silver/gold): as received → cleaned and de-duplicated → report-ready. |
| Relational store | Amazon RDS for PostgreSQL | database `retail_maple_main_stores` on instance `tinitiate-rds` | A full relational copy with all keys and FKs, for SQL reporting and joins. |
| Key-value store | Amazon DynamoDB | one table per source table, e.g. `retail-maple-main-stores-orders` | Fast lookups by key for apps. Each foreign key gets a global secondary index. |
| Document store | Amazon DocumentDB (MongoDB-compatible) | one collection per table, with a JSON-schema validator | Flexible JSON documents for apps; validators enforce types and allowed values. |
| Streaming log | Amazon MSK (Kafka) | topics `retail-maple-main-stores.retail.<table>`, 3 partitions | Company-wide event backbone: many teams read the same changes; replayable for 7 days. |
| Queue | Amazon SQS | `retail-maple-main-stores-changes` (Standard), `…-changes.fifo`, `…-landing-events`, each with a dead-letter queue | Work items that exactly one worker should process, e.g. "a new file arrived, load it". |
| Streaming log (AWS-native) | Kinesis Data Streams | `retail-maple-main-stores-changes`, 2 shards | Same idea as Kafka with no brokers to manage; feeds Lambda / Firehose. |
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
| "Totals by month and region, joined across 18 tables" | RDS Postgres (SQL, joins) or the S3 analytics zone (Athena) |
| "Show order 6120 to the app in 5 ms" | DynamoDB (key lookup) |
| "Store the whole order with its child rows nested inside, as one JSON document" | DocumentDB |

---

## 5. How data moves from source to target

There are six flows. Learn them in this order.

### Flow 1 — Initial (full) load: source → S3 → RDS

```text
 source tables ──export──► s3://retail-maple-main-stores-landing-zone/csv/small/initial/
                       ├── customers/part-00000.csv
                       ├── products/part-00000.csv
                       ├── orders/part-00000.csv   (… part-00099 for Large)
                       ├── order_items/part-00000.csv
                       ├── payments/part-00000.csv
                       ├── stores/part-00000.csv
                       ├── employees/part-00000.csv
                       ├── product_categories/part-00000.csv
                       ├── product_attributes/part-00000.csv
                       ├── customer_addresses/part-00000.csv
                       ├── loyalty_members/part-00000.csv
                       ├── order_fulfillments/part-00000.csv
                       ├── returns/part-00000.csv
                       ├── product_reviews/part-00000.csv
                       ├── promotions/part-00000.csv
                       ├── order_promotions/part-00000.csv
                       ├── store_inventory/part-00000.csv
                       ├── order_status_history/part-00000.csv
                       └── _manifest.json   ← every file: table, row count, size
                                        │
                                        ▼  COPY, parent tables first
                  RDS retail_maple_main_stores: customers → products → orders → order_items → payments → stores → employees → product_categories → product_attributes → customer_addresses → loyalty_members → order_fulfillments → returns → product_reviews → promotions → order_promotions → store_inventory → order_status_history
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

A Maple & Main change event, when order 6120 is paid and closed (values are illustrative):

```json
{
  "op": "u",
  "before": null,
  "after": {
    "order_id": 6120,
    "customer_id": 58,
    "order_reference": "Echo-6120",
    "sales_channel": "B",
    "order_status": "Closed",
    "order_total": 89.97,
    "package_count": 1,
    "order_date": "2024-03-07",
    "parent_order_id": null
  },
  "ts_ms": 1795926193710,
  "source": {
    "company": "retail-maple-main-stores",
    "db": "retail_maple_main_stores",
    "schema": "retail",
    "table": "orders",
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
| Kafka (MSK) | topic `retail-maple-main-stores.retail.orders` (one per table) | message key = primary key `{"order_id":6120}` → same partition | Master tables (`customers`, `products`, `stores`, `employees`, `product_categories`, `product_attributes`, `customer_addresses`, `loyalty_members`, `promotions`) are **compacted** topics (latest value per key); a delete is followed by a **tombstone** (null value). Transaction topics keep 7 days. |
| SQS FIFO | `retail-maple-main-stores-changes.fifo` | `MessageGroupId = orders:6120` | Each message processed by one worker, then deleted. 3 failures → dead-letter queue. |
| SQS Standard | `retail-maple-main-stores-changes` | none (best effort) | At-least-once, may arrive out of order: sort by `seq`. |
| Kinesis | `retail-maple-main-stores-changes` (one stream, 2 shards) | partition key `orders:6120` → same shard | Plain log, no compaction. Consumers keep checkpoints (KCL: in DynamoDB). |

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
FROM read_parquet('s3://retail-maple-main-stores-landing-zone/stream/parquet/orders/*/*/*.parquet', hive_partitioning = true)
GROUP BY change_type;
```

### Flow 5 — Event-driven ingestion: S3 → SQS → loader

Every new file in the landing zone sends an S3 "object created" event to `retail-maple-main-stores-landing-events`. A loader receives the message, loads the file named in it (bucket + key), then deletes the message. No polling, no schedule: **the file's arrival triggers the load**. If the loader fails 3 times, the message goes to the dead-letter queue for someone to inspect.

### Flow 6 — Through the lake zones: landing → raw → curated → analytics

AWS Control Tower fills the **landing** zone. Moving data through the other zones is the students' own job (Glue, Spark, Athena, DuckDB or Python):

| Step | From → to | What happens | Maple & Main example |
|---|---|---|---|
| Ingest | landing → raw | Copy as received, add load metadata (file name, load time). Never change the data. | `aws s3 cp s3://retail-maple-main-stores-landing-zone/csv/ s3://retail-maple-main-stores-raw/csv/ --recursive` |
| Clean & conform | raw → curated | Fix types, trim and standardise text, de-duplicate on `seq`, apply deltas (latest row per key, drop deleted keys), validate FKs. Store as Parquet. | `order_reference = UPPER(TRIM(...))`; one current row per key; daily stock snapshot from `products` |
| Model | curated → analytics | Build report-ready tables: facts and dimensions (a **star schema**) and pre-aggregated summaries. | the star schema below |

```text
                     dim_date
                        │
 dim_customer ── fact_order ── dim_channel          grain: one order
                        │                             measures: order_total, package_count
       fact_order_line ── dim_product                 grain: one order line
       fact_payment                                   grain: one payment
```

---

## 6. How the reports work

There are two kinds of reports. Be ready to talk about both.

### 6a. Business reports (what managers read)

They run on the curated / analytics data (Athena, DuckDB) or on the RDS copy (SQL). The logic is the same. Examples in Postgres SQL on the RDS copy (`localhost:7001`, database `retail_maple_main_stores`):

**1. Monthly sales by channel and region**

```sql
SELECT date_trunc('month', o.order_date)::date AS month,
       o.sales_channel, c.region,
       count(*)           AS orders,
       sum(o.order_total) AS sales
FROM retail.orders o
JOIN retail.customers c ON c.customer_id = o.customer_id
GROUP BY 1, 2, 3
ORDER BY 1, 2, 3;
```

**2. Order vs lines vs payments (reconciliation)**

```sql
WITH lines AS (
  SELECT order_id, sum(quantity * unit_price) AS line_total
  FROM retail.order_items GROUP BY order_id),
paid AS (
  SELECT order_id, sum(paid_amount) AS paid_total
  FROM retail.payments GROUP BY order_id)
SELECT o.order_id, o.order_total,
       coalesce(l.line_total, 0) AS line_total,
       coalesce(p.paid_total, 0) AS paid_total
FROM retail.orders o
LEFT JOIN lines l ON l.order_id = o.order_id
LEFT JOIN paid  p ON p.order_id = o.order_id
WHERE o.order_total IS DISTINCT FROM coalesce(l.line_total, 0)
   OR o.order_total IS DISTINCT FROM coalesce(p.paid_total, 0);
```

Each child is aggregated **before** the join, so nothing is multiplied. On the practice data the rows returned are Open (partly paid) and Pending (unpaid) orders; a Closed order in this list is a real problem.

**3. Top products and current stock**

```sql
SELECT p.sku, p.product_name, p.stock_quantity,
       sum(oi.quantity)                 AS units_sold,
       sum(oi.quantity * oi.unit_price) AS revenue,
       rank() OVER (ORDER BY sum(oi.quantity * oi.unit_price) DESC) AS revenue_rank
FROM retail.order_items oi
JOIN retail.products p ON p.product_id = oi.product_id
GROUP BY p.product_id, p.sku, p.product_name, p.stock_quantity
ORDER BY revenue_rank;
```

**Other reports the business asks for**

| Report | Logic in one line |
|---|---|
| Unpaid or under-paid orders | payments per order < `order_total` |
| Returns and exchanges | orders with a `parent_order_id` |
| Price changes | charged `order_items.unit_price` vs current `products.unit_price` |
| Basket size | `avg(lines per order)` per channel |
| Customers with no orders | anti-join `customers` → `orders` |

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
 Run report (page) ──POST /api/companies/retail-maple-main-stores/stream/report──► control-tower-api
        │                                                    runs stream_report.report() in the background
        ▼
 1. Kafka:   boto3 "kafka" client → find cluster tinitiate-msk → get bootstrap brokers
             confluent-kafka consumer → assign every partition of every retail-maple-main-stores.* topic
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
python clients/stream_report.py retail-maple-main-stores --show 3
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
| **PII, PCI DSS, GDPR / CCPA** (real world) | Customer details leak; card data ends up in the lake | Store only payment references and amounts (never card numbers), mask customer data in analytics, least-privilege IAM, encrypt at rest and in transit, support deletion requests. |

---

## 8. Interview kit

> **Be honest about where you did this.** Say it was a hands-on project on a simulated AWS environment during your training. Interviewers respect that, and the depth below is what they are actually testing.

### The 60-second pitch

> "I worked on a data platform for a retailer's stores division. The source was the sales database: customers, products, orders, order items and payments. Batch: a full load and daily delta files land in an S3 landing zone and load into RDS Postgres parent-first, one transaction per batch. Real time: sales and payments are published as CDC events to Kafka on MSK, SQS and Kinesis, keyed by primary key, and archived to S3 by date and hour, so the supply-chain and distribution divisions can react to sales as they happen. Reports cover sales by channel and region, top products with stock, and a reconciliation of order totals, line totals and payments that avoids fan-out double counting."

### The 2-minute deep dive (whiteboard order)

1. **Business:** what Maple & Main does; the flow of the business; who reads the reports.
2. **Model:** draw the 18 tables; say the grain of `Orders`; masters vs transactions.
3. **Batch flow:** source → S3 landing (initial + deltas, manifest) → RDS (COPY, parent-first, one transaction per batch).
4. **Streaming flow:** CDC events → Kafka / SQS / Kinesis → archive to S3 (`date=`/`hour=`).
5. **Lake zones:** landing → raw → curated (dedupe, apply deltas) → analytics (star schema).
6. **Reports:** one business report (report 1 above), one pipeline report (stream report, reconciliation).
7. **Reliability:** at-least-once + dedupe on `seq`, ordering by key, DLQ, idempotent reloads.

### Questions you will be asked, with model answers

**Q: How do you reconcile orders, lines and payments?**
Aggregate lines per order and payments per order in separate CTEs, LEFT JOIN both to orders, and list orders where the totals differ. Never join both children directly.

**Q: Stock quantity is overwritten on every update. How do you report stock history?**
Keep it in the lake: the change events (every update with `before`/`after`) or a daily snapshot table in the curated zone, so you can rebuild stock for any date.

**Q: Three divisions, three databases: how would you combine them?**
Treat each as a data domain with its own pipeline, then join in the analytics zone on shared keys such as product SKU, with clear ownership per domain (a data-mesh style).

**Q: What is the grain of your main fact table?**
One row per one order by one customer. OrderItems is a separate fact at the grain of one product on one order.

**Q: How did you handle incremental loads?**
Each delta file carries `change_type`, `change_ts` and `batch_id`. We apply a batch in one transaction: inserts parent-first, updates by primary key keeping the last one, deletes child-first. Batches are applied in order and recorded, so re-running is safe.

**Q: Why load parents first and delete children first?**
Because of foreign keys. `OrderItems`, `Payments`, `OrderFulfillments`, `OrderPromotions`, `OrderStatusHistory` needs its `Orders` row to exist, and `Orders` needs its master rows. Deleting in the other direction would leave orphans or be rejected.

**Q: What is CDC and why use it instead of daily files?**
Change data capture publishes each insert, update and delete as an event, usually by reading the database log, so other systems get changes in seconds without querying the source. Files are still useful for history and reprocessing.

**Q: Kafka vs Kinesis vs SQS: which would you pick?**
Kafka (MSK) when many teams need the same events and replay matters. Kinesis for an AWS-native log with no brokers, feeding Lambda or Firehose. SQS when each message is a job for exactly one worker, like "load this file". Kafka and Kinesis are logs (reading doesn't delete); SQS is a queue (the consumer deletes).

**Q: How do you keep events for the same row in order?**
The message key is the primary key. Kafka sends the same key to the same partition, Kinesis the same partition key (`orders:6120`) to the same shard, and SQS FIFO keeps one message group in order. Order is guaranteed per key, not globally.

**Q: How do you handle duplicates?**
All three services deliver at least once. Every event has a sequence number (`source.seq`); the curated layer keeps the latest version per primary key, which makes reprocessing idempotent.

**Q: What happens when a consumer keeps failing on one message?**
On SQS, after 3 receives without a delete the message moves to the dead-letter queue, so the rest keeps flowing; fix the bug and redrive. On Kafka the consumer decides: retry, skip, or write to an error topic.

**Q: What are compacted topics and tombstones?**
A compacted topic keeps only the latest value per key; we used it for master tables like `customers`, `products`. A tombstone is a message with a null value, sent after a delete, which tells compaction to remove the key.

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
| Source tables | 18 (9 master, 9 transaction) |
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
