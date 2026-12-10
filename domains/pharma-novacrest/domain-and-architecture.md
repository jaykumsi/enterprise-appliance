# Novacrest Pharmaceuticals: domain, architecture and data flow

[Novacrest home](index.html) · [Table definitions](sql/questions/DOMAIN_GUIDE.md) · [Full data dictionary](lakehouse/README.md) · [Lakehouse project](lakehouse/PROJECT.md) · [AWS Control Tower](control-tower.html)

This guide is the story behind the Novacrest data. Read it once from top to bottom, then do the hands-on checklist at the end. After that you should be able to answer the interview request *"Walk me through a project you worked on"* with confidence: the business, the data model, the architecture, how data moves from source to target, and how the reports are produced.

**Contents**

1. [The business in one page](#1-the-business-in-one-page)
2. [Pharma words you must know](#2-pharma-words-you-must-know)
3. [The data model](#3-the-data-model)
4. [The architecture](#4-the-architecture)
5. [How data moves from source to target](#5-how-data-moves-from-source-to-target)
6. [How the reports work](#6-how-the-reports-work)
7. [Data quality and reliability](#7-data-quality-and-reliability)
8. [Interview kit](#8-interview-kit)
9. [Hands-on checklist](#9-hands-on-checklist)

---

## 1. The business in one page

**Novacrest Pharmaceuticals** is a fictional drug manufacturer and distributor. Suppliers produce batches (lots) of products, and the batches are stocked in warehouses. The company must know where every batch is, how much stock each warehouse holds, which batches were never stocked, and which locations have run out, because in pharma every unit must be traceable to its batch.

### The flow of the business

1. **Source.** A supplier is set up in `Suppliers`; products are defined in `Products` with a standard cost.
2. **Manufacture.** A batch (lot) is made: a row in `Batches` with its manufacture date, cost and pack count (status Open → Pending → Closed). A rework or split batch points to the original through `ParentBatchID`.
3. **Stock.** The batch is received into one or more warehouses: rows in `Inventory` (one per batch and warehouse) with the quantity on hand and the last count date.
4. **Count.** Cycle counts update `QuantityOnHand` and `LastCountDate`.
5. **Report.** Supply chain, quality and finance see stock, gaps and batch history.

### Who uses the data

| Team | What they ask | Tables they need |
|---|---|---|
| Supply chain | Stock on hand per warehouse and product; warehouses near capacity | Inventory, Warehouses, Batches |
| Quality assurance | Batch genealogy (which batch came from which); batches to recall | Batches |
| Warehouse operations | Batches received but never stocked; zero-stock locations; overdue counts | Batches, Inventory, Warehouses |
| Procurement | Batches and cost per supplier and month | Batches, Suppliers |
| Finance | Inventory value: quantity on hand × standard cost | Inventory, Batches, Products |

### The core business problems this project solves

1. **Full traceability:** every unit of stock can be traced to its batch, product and supplier.
2. **Fresh data:** stock changes reach planners in seconds; history lands in the data lake daily.
3. **Correct stock figures:** batches that were never stocked and empty locations are found, not hidden by inner joins.

> The data is synthetic (fictional companies and people). In a real company this data would be protected (GxP, FDA 21 CFR Part 11); see [section 7](#7-data-quality-and-reliability).

---

## 2. Pharma words you must know

Interviewers in this industry use these words. Our tables use some of them directly; the others are real-world context you should recognise.

| Term | Meaning | In Novacrest |
|---|---|---|
| Batch / lot | A quantity of product made in one production run, with one batch code. | `Batches`, `BatchCode` |
| Batch genealogy | Which batches a batch came from (rework, split, repackaging). | `ParentBatchID` |
| ERP / MES / LIMS | Business system (SAP) / manufacturing execution system / lab information system. The usual sources. | Our source database |
| Standard cost | The planned cost of one unit, used to value inventory. | `Products.StandardCost` |
| Quantity on hand | Units physically in a location now. | `Inventory.QuantityOnHand` |
| Cycle count | Counting a part of the stock regularly instead of all at once. | `LastCountDate` |
| FEFO | First expiry, first out: ship the batch that expires first. | Know the name |
| Recall | Pulling a batch from the market; needs to know every location that holds it. | Batch → Inventory |
| GMP / GxP | Good manufacturing (and other) practice regulations. | Drives audit trails |
| FDA 21 CFR Part 11 | US rules for trustworthy electronic records and signatures (audit trails). | Drives audit trails |
| DSCSA / serialisation | US Drug Supply Chain Security Act: track packages through the supply chain. | Know the name |

---

## 3. The data model

The source is a normalised **OLTP** (transaction processing) database: 17 tables in the `pharma` schema of SQL Server, 6,443 rows in the sample data. This is the whole source system, the way a real pharma company has it. The SQL course questions use 5 of these tables (marked ★ below: `Suppliers`, `Products`, `Warehouses`, `Batches`, `Inventory`); the other 12 are the systems around them (people, reference data, details, history). Every target (S3, RDS, DynamoDB, DocumentDB, the streams) gets all 17.

The scripts: [`sql/full/schema_solution.sql`](sql/full/schema_solution.sql) creates every table and [`sql/full/data_setup.sql`](sql/full/data_setup.sql) loads the rows, in SQL Server. The same data as CSV, JSON and Parquet, with a column dictionary and a Databricks project, is in the [lakehouse folder](lakehouse/README.md).

```text
Suppliers            1 ──< many  Batches              via SupplierID
Batches              1 ──< many  Batches              via ParentBatchID   (self-reference: links to an earlier row)
Products             1 ──< many  Batches              via ProductID
Batches              1 ──< many  Inventory            via BatchID
Warehouses           1 ──< many  Inventory            via WarehouseID
Products             1 ──< many  ProductFormulations  via ProductID
ActiveIngredients    1 ──< many  ProductFormulations  via IngredientID
Products             1 ──── 1    ProductDetails       via ProductID
Warehouses           1 ──< many  Employees            via WarehouseID
Employees            1 ──< many  Employees            via ManagerEmployeeID   (self-reference: links to an earlier row)
Batches              1 ──< many  QualityTests         via BatchID
Employees            1 ──< many  QualityTests         via AnalystEmployeeID
Batches              1 ──< many  BatchReleases        via BatchID
Employees            1 ──< many  BatchReleases        via ReleasedByEmployeeID
Batches              1 ──< many  Recalls              via BatchID
Customers            1 ──< many  SalesOrders          via CustomerID
Warehouses           1 ──< many  SalesOrders          via WarehouseID
SalesOrders          1 ──< many  SalesOrderLines      via SalesOrderID
Batches              1 ──< many  SalesOrderLines      via BatchID
Warehouses           1 ──< many  TemperatureLogs      via WarehouseID
Batches              1 ──< many  BatchStatusHistory   via BatchID
```

Read each line as "one parent row has many child rows" (`1 ──── 1`: exactly one, a detail table that shares the parent's key). Every foreign key uses NO ACTION: a parent can't be deleted while children point to it.

### The tables and their grain

**Grain** means "one row = one what?". Always say the grain when you describe a table in an interview.

| Table | Kind | Grain (one row is…) | Keys | Rules (CHECK) |
|---|---|---|---|---|
| `Suppliers` ★ | Master | one supplier | PK `SupplierID`; unique `SupplierCode` | — |
| `Products` ★ | Master | one product | PK `ProductID`; unique `ProductCode` | `StandardCost >= 0` |
| `Warehouses` ★ | Master | one warehouse (location) | PK `WarehouseID`; unique `WarehouseCode` | `Capacity > 0` |
| `Batches` ★ | Transaction | one manufactured batch of one product from one supplier | PK `BatchID`; unique `BatchCode` | `BatchType IN ('A','B','C')`<br>`Status IN ('Open','Closed','Pending')`<br>`BatchCost >= 0`<br>`PackCount > 0`<br>`ParentBatchID IS NULL OR ParentBatchID <> BatchID` |
| `Inventory` ★ | Transaction | one batch in one warehouse | PK `InventoryID`; unique `BatchID, WarehouseID` | `QuantityOnHand >= 0` |
| `ActiveIngredients` | Master | Active pharmaceutical ingredients and their therapeutic class. | PK `IngredientID`; unique `IngredientName` | — |
| `ProductFormulations` | Master | Recipe of each product: one active ingredient and its strength per tablet. | PK `FormulationID`; unique `ProductID, IngredientID` | `StrengthValue > 0` |
| `ProductDetails` | Master | Packaging and storage details (1:1 with products). | PK `ProductID` | `TabletsPerPack > 0`<br>`ShelfLifeMonths > 0` |
| `Employees` | Master | Staff. Each warehouse has one Site Director (manager_employee_id NULL) and the rest report to them. | PK `EmployeeID`; unique `Email` | `EmploymentStatus IN ('Active','OnLeave','Terminated')`<br>`TerminationDate IS NULL OR TerminationDate >= HireDate`<br>`ManagerEmployeeID IS NULL OR ManagerEmployeeID <> EmployeeID` |
| `QualityTests` | Transaction | Quality-control results. Closed batches passed all four tests; Open batches are mid-testing (some with a failure under investigation); Pending batches have at most one test. | PK `QualityTestID`; unique `BatchID, TestType` | `TestResult IN ('Pass','Fail')`<br>`UpperLimit >= LowerLimit`<br>`(TestResult = 'Pass' AND ResultValue BETWEEN LowerLimit AND UpperLimit) OR (TestResult = 'Fail' AND (ResultValue < LowerLimit OR ResultValue > UpperLimit))` |
| `BatchReleases` | Transaction | QA release of Closed batches, signed by a QA Manager after the last test. expiry_date = manufacture_date + the product shelf life. Only released batches hold inventory. | PK `ReleaseID`; unique `BatchID` | `ExpiryDate > ReleaseDate` |
| `Recalls` | Transaction | Voluntary batch recalls. Stock of a recalled batch is quarantined and never sold. | PK `RecallID`; unique `BatchID` | `RecallClass IN ('I','II','III')`<br>`RecallStatus IN ('Ongoing','Completed')` |
| `Customers` | Master | Licensed buyers of finished product. | PK `CustomerID`; unique `CustomerName`, `LicenseNumber` | `CustomerType IN ('Pharmacy','Hospital','Wholesaler','Clinic')` |
| `SalesOrders` | Transaction | Customer orders placed after the 2025-01-10 inventory count, shipped from one warehouse. | PK `SalesOrderID`; unique `OrderReference` | `OrderStatus IN ('Shipped','Open','Cancelled')` |
| `SalesOrderLines` | Transaction | Order lines pick a specific batch held at the order warehouse. Shipped and Open quantities per batch and warehouse never exceed the counted quantity_on_hand; recalled batches are never picked. | PK `SalesOrderLineID`; unique `SalesOrderID, BatchID` | `QuantityPacks > 0`<br>`UnitPrice > 0` |
| `TemperatureLogs` | Transaction | Weekly warehouse readings for 2024. is_excursion is true when the temperature is outside 15-25 C. | PK `TemperatureLogID`; unique `WarehouseID, ReadingAt` | — |
| `BatchStatusHistory` | Transaction | Workflow history of batches: Pending → Open → Closed. The latest row per batch matches its current status. Closed means released by QA. | PK `StatusHistoryID`; unique `BatchID, ToStatus` | `ToStatus IN ('Pending','Open','Closed')`<br>`FromStatus IS NULL OR FromStatus IN ('Pending','Open')` |

- **Master tables** (`Suppliers`, `Products`, `Warehouses`, `ActiveIngredients`, `ProductFormulations`, `ProductDetails`, `Employees`, `Customers`) change slowly. Most have no dates; the ones that do are reference data whose dates describe the thing itself (a hire date, an opening date, a validity window) or one-to-one detail tables of a master row (`1 ──── 1` above). In a warehouse they become **dimensions**.
- **Transaction tables** (`Batches`, `Inventory`, `QualityTests`, `BatchReleases`, `Recalls`, `SalesOrders`, `SalesOrderLines`, `TemperatureLogs`, `BatchStatusHistory`) have dates and grow every day. In a warehouse they become **facts**. `Batches` is the main business event.
- **Load order** is parents first: `Suppliers` → `Products` → `Warehouses` → `Batches` → `Inventory` → `ActiveIngredients` → `ProductFormulations` → `ProductDetails` → `Employees` → `QualityTests` → `BatchReleases` → `Recalls` → `Customers` → `SalesOrders` → `SalesOrderLines` → `TemperatureLogs` → `BatchStatusHistory`. Deletes go the other way, children first. You will see this rule again in every flow below.
- **Codes in the practice data:** `BatchType` A = scheduled run, B = contract run, C = small run. Costs and stock are in 30-tablet packs. `Inventory` is a snapshot (2025-01-10); batches on hold have no released stock.
- **`Inventory` is a bridge** between batches and warehouses with a composite unique key `(BatchID, WarehouseID)`: one stock row per batch per location.
- **Use LEFT JOIN to find gaps.** An inner join from batches to inventory silently drops batches that were never stocked, which is exactly what the warehouse team needs to see.
- **Zero is not missing.** A warehouse with an inventory row at 0 is empty; a warehouse with no inventory rows has never been stocked. Report both.
- **`BatchCode` is messy on purpose:** trim and standardise case before matching.

### Source → target naming

The source scripts are SQL Server. The AWS platform runs Postgres, so AWS Control Tower translates the model: names become snake_case and types are mapped. Defaults, CHECKs, keys and foreign keys are carried over.

| Source (SQL Server) | Target (RDS Postgres) |
|---|---|
| `[pharma].[Batches]` | `pharma.batches` in database `pharma_novacrest` |
| `BatchID int` | `batch_id integer` |
| `BatchCode nvarchar(80)` | `batch_code varchar(80)` |
| `BatchCost decimal(12,2)` | `batch_cost numeric(12,2)` |
| `ProducedAt datetime2(3)` | `produced_at timestamp(3)` |
| `RecordedAt datetimeoffset(3)` | `recorded_at timestamptz(3)` |
| `Status ... DEFAULT ('Open')` | `status ... DEFAULT 'Open'` |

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
  pharma               │ XML · zipped CSV          │      └──────┬───────────────────────────┘      dashboards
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

| Layer | Component | Novacrest name | Why it exists |
|---|---|---|---|
| Source | SQL Server OLTP database | schema `pharma` | Where the business writes data. Optimised for many small writes, not for reports. |
| Batch ingestion | S3 landing-zone bucket | `s3://pharma-novacrest-landing-zone` | The drop zone for files exported from the source: one initial (full) load, then delta (incremental) batches. |
| Data lake zones | S3 zone buckets | `pharma-novacrest-raw`, `-curated`, `-analytics` | The medallion layers (bronze/silver/gold): as received → cleaned and de-duplicated → report-ready. |
| Relational store | Amazon RDS for PostgreSQL | database `pharma_novacrest` on instance `tinitiate-rds` | A full relational copy with all keys and FKs, for SQL reporting and joins. |
| Key-value store | Amazon DynamoDB | one table per source table, e.g. `pharma-novacrest-batches` | Fast lookups by key for apps. Each foreign key gets a global secondary index. |
| Document store | Amazon DocumentDB (MongoDB-compatible) | one collection per table, with a JSON-schema validator | Flexible JSON documents for apps; validators enforce types and allowed values. |
| Streaming log | Amazon MSK (Kafka) | topics `pharma-novacrest.pharma.<table>`, 3 partitions | Company-wide event backbone: many teams read the same changes; replayable for 7 days. |
| Queue | Amazon SQS | `pharma-novacrest-changes` (Standard), `…-changes.fifo`, `…-landing-events`, each with a dead-letter queue | Work items that exactly one worker should process, e.g. "a new file arrived, load it". |
| Streaming log (AWS-native) | Kinesis Data Streams | `pharma-novacrest-changes`, 2 shards | Same idea as Kafka with no brokers to manage; feeds Lambda / Firehose. |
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
| "Show batch 1042 to the app in 5 ms" | DynamoDB (key lookup) |
| "Store the whole batch with its child rows nested inside, as one JSON document" | DocumentDB |

---

## 5. How data moves from source to target

There are six flows. Learn them in this order.

### Flow 1 — Initial (full) load: source → S3 → RDS

```text
 source tables ──export──► s3://pharma-novacrest-landing-zone/csv/small/initial/
                       ├── suppliers/part-00000.csv
                       ├── products/part-00000.csv
                       ├── warehouses/part-00000.csv
                       ├── batches/part-00000.csv   (… part-00099 for Large)
                       ├── inventory/part-00000.csv
                       ├── active_ingredients/part-00000.csv
                       ├── product_formulations/part-00000.csv
                       ├── product_details/part-00000.csv
                       ├── employees/part-00000.csv
                       ├── quality_tests/part-00000.csv
                       ├── batch_releases/part-00000.csv
                       ├── recalls/part-00000.csv
                       ├── customers/part-00000.csv
                       ├── sales_orders/part-00000.csv
                       ├── sales_order_lines/part-00000.csv
                       ├── temperature_logs/part-00000.csv
                       ├── batch_status_history/part-00000.csv
                       └── _manifest.json   ← every file: table, row count, size
                                        │
                                        ▼  COPY, parent tables first
                  RDS pharma_novacrest: suppliers → products → warehouses → batches → inventory → active_ingredients → product_formulations → product_details → employees → quality_tests → batch_releases → recalls → customers → sales_orders → sales_order_lines → temperature_logs → batch_status_history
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

A batch is about **70% inserts** (new `Batches` rows with their child rows, and a few new master rows), **20% updates** (a status moves on, an amount is corrected) and **10% deletes** (a cancelled `Batches` row is removed together with its child rows). Every table gets at least one insert, update and delete in every batch.

Applying a batch to the target, in **one transaction**:

1. Insert the `INSERT` rows, **parent tables first**.
2. Replace the `UPDATE` rows by primary key (the last update per row wins).
3. Delete the `DELETE` rows, **child tables first**.

If anything fails, the transaction rolls back and the batch can be run again: the load is **idempotent**. Batches are applied **in order**; the loader records which batches it has applied so it never applies one twice. The same logic is in [`rds_load_from_s3.py`](https://github.com/jaykumsi/enterprise-appliance/blob/main/enterprise-appliance-docker/clients/rds_load_from_s3.py), which you can download from the RDS card and read.

### Flow 3 — Real-time change data capture (CDC): source → Kafka / SQS / Kinesis

Instead of waiting for tomorrow's file, every change is published as soon as it happens, as a **change event**. In a real company a CDC tool (Debezium, AWS DMS) reads the database's transaction log; here the **Real-time change stream** card produces the events.

A Novacrest change event, when a cycle count changes the stock of batch 812 in warehouse 3 (values are illustrative):

```json
{
  "op": "u",
  "before": null,
  "after": {
    "inventory_id": 2045,
    "batch_id": 812,
    "warehouse_id": 3,
    "quantity_on_hand": 1180,
    "last_count_date": "2024-03-07"
  },
  "ts_ms": 1795926193710,
  "source": {
    "company": "pharma-novacrest",
    "db": "pharma_novacrest",
    "schema": "pharma",
    "table": "inventory",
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
| Kafka (MSK) | topic `pharma-novacrest.pharma.inventory` (one per table) | message key = primary key `{"inventory_id":2045}` → same partition | Master tables (`suppliers`, `products`, `warehouses`, `active_ingredients`, `product_formulations`, `product_details`, `employees`, `customers`) are **compacted** topics (latest value per key); a delete is followed by a **tombstone** (null value). Transaction topics keep 7 days. |
| SQS FIFO | `pharma-novacrest-changes.fifo` | `MessageGroupId = inventory:2045` | Each message processed by one worker, then deleted. 3 failures → dead-letter queue. |
| SQS Standard | `pharma-novacrest-changes` | none (best effort) | At-least-once, may arrive out of order: sort by `seq`. |
| Kinesis | `pharma-novacrest-changes` (one stream, 2 shards) | partition key `inventory:2045` → same shard | Plain log, no compaction. Consumers keep checkpoints (KCL: in DynamoDB). |

**Safe order inside each micro-batch:** inserts parent-first, then updates, then deletes child-first. A consumer that applies events in the order received never breaks a foreign key.

### Flow 4 — Stream → data lake (archive to S3)

Kafka, SQS and Kinesis are not long-term storage. To keep history for analytics, events are written to S3 as files, partitioned by table, date and hour:

```text
 Kafka   ─ Kafka Connect S3 sink style ─► stream/<format>/batches/date=2024-03-07/hour=14/batches+<partition>+<offset>.parquet
 SQS     ─ SQS-triggered Lambda style  ─► sqs/<queue>/<format>/batches/date=…/hour=…/…
 Kinesis ─ Amazon Data Firehose style  ─► kinesis/<format>/batches/date=…/hour=…/…
```

- **Commit after write.** The archiver saves its position (Kafka offset, Kinesis checkpoint, SQS delete) only **after** the file is safely in S3. If it crashes, it redoes the work: **at-least-once**, never lost. Duplicates are removed later using `seq`.
- **Logs vs queue:** Kafka and Kinesis keep the messages, so you can delete the archive and rebuild it. Archiving SQS **empties the queue**.
- `date=`/`hour=` folders are **Hive-style partitions**: Athena, Spark and DuckDB turn them into columns, so a query for one day reads only that day's files.

```sql
-- DuckDB, straight from Floci's S3 (see the Docker README for the SET lines)
SELECT change_type, count(*)
FROM read_parquet('s3://pharma-novacrest-landing-zone/stream/parquet/batches/*/*/*.parquet', hive_partitioning = true)
GROUP BY change_type;
```

### Flow 5 — Event-driven ingestion: S3 → SQS → loader

Every new file in the landing zone sends an S3 "object created" event to `pharma-novacrest-landing-events`. A loader receives the message, loads the file named in it (bucket + key), then deletes the message. No polling, no schedule: **the file's arrival triggers the load**. If the loader fails 3 times, the message goes to the dead-letter queue for someone to inspect.

### Flow 6 — Through the lake zones: landing → raw → curated → analytics

AWS Control Tower fills the **landing** zone. Moving data through the other zones is the students' own job (Glue, Spark, Athena, DuckDB or Python):

| Step | From → to | What happens | Novacrest example |
|---|---|---|---|
| Ingest | landing → raw | Copy as received, add load metadata (file name, load time). Never change the data. | `aws s3 cp s3://pharma-novacrest-landing-zone/csv/ s3://pharma-novacrest-raw/csv/ --recursive` |
| Clean & conform | raw → curated | Fix types, trim and standardise text, de-duplicate on `seq`, apply deltas (latest row per key, drop deleted keys), validate FKs. Store as Parquet. | `batch_code = UPPER(TRIM(...))`; one current row per `inventory_id`; counts older than 90 days flagged |
| Model | curated → analytics | Build report-ready tables: facts and dimensions (a **star schema**) and pre-aggregated summaries. | the star schema below |

```text
                    dim_date
                       │
 dim_supplier ── fact_batch ── dim_product            grain: one batch
                       │                                measures: batch_cost, pack_count
               fact_inventory ── dim_warehouse          grain: one batch in one warehouse (snapshot)
                                                        measures: quantity_on_hand, value = qty × standard_cost
```

---

## 6. How the reports work

There are two kinds of reports. Be ready to talk about both.

### 6a. Business reports (what managers read)

They run on the curated / analytics data (Athena, DuckDB) or on the RDS copy (SQL). The logic is the same. Examples in Postgres SQL on the RDS copy (`localhost:7001`, database `pharma_novacrest`):

**1. Batches that were never stocked (an anti-join)**

```sql
SELECT b.batch_id, b.batch_code, b.status, b.manufacture_date
FROM pharma.batches b
WHERE NOT EXISTS (SELECT 1 FROM pharma.inventory i WHERE i.batch_id = b.batch_id);
```

Batches on hold have no released stock, so they appear here; group the result by `status` to separate expected holds from real gaps.

**2. Stock and utilisation per warehouse**

```sql
SELECT w.warehouse_code, w.capacity,
       coalesce(sum(i.quantity_on_hand), 0)                                AS on_hand,
       round(100.0 * coalesce(sum(i.quantity_on_hand), 0) / w.capacity, 1) AS pct_full
FROM pharma.warehouses w
LEFT JOIN pharma.inventory i ON i.warehouse_id = w.warehouse_id
GROUP BY w.warehouse_id, w.warehouse_code, w.capacity
ORDER BY pct_full DESC;
```

`LEFT JOIN` keeps warehouses with no stock (they show 0, not disappear). Capacity is a check `> 0`, so the division is safe.

**3. Zero-stock locations**

```sql
SELECT w.warehouse_code,
       count(i.inventory_id)                AS stock_rows,
       coalesce(sum(i.quantity_on_hand), 0) AS on_hand
FROM pharma.warehouses w
LEFT JOIN pharma.inventory i ON i.warehouse_id = w.warehouse_id
GROUP BY w.warehouse_code
HAVING coalesce(sum(i.quantity_on_hand), 0) = 0;
```

`stock_rows = 0` means never stocked; `stock_rows > 0` with `on_hand = 0` means stocked and now empty. On the practice data this returns nothing; it starts returning rows as delta batches and the stream change stock.

**Other reports the business asks for**

| Report | Logic in one line |
|---|---|
| Inventory value | `sum(quantity_on_hand * standard_cost)` per warehouse (inventory → batches → products) |
| Batch cost per supplier and month | `batches` → `suppliers`, group by month |
| Batch genealogy | recursive CTE on `parent_batch_id` |
| Overdue counts | `last_count_date < current_date - 90` |
| Recall list for a batch | every warehouse holding the batch and its descendants |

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
 Run report (page) ──POST /api/companies/pharma-novacrest/stream/report──► control-tower-api
        │                                                    runs stream_report.report() in the background
        ▼
 1. Kafka:   boto3 "kafka" client → find cluster tinitiate-msk → get bootstrap brokers
             confluent-kafka consumer → assign every partition of every pharma-novacrest.* topic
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
python clients/stream_report.py pharma-novacrest --show 3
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
| **GxP, FDA 21 CFR Part 11** (real world) | A stock or batch record is changed with no trace of who changed it | Keep the raw zone immutable (S3 versioning / Object Lock), keep every change event (the stream archive is an audit trail), least-privilege IAM, CloudTrail for access, validated (tested and documented) pipelines. |

---

## 8. Interview kit

> **Be honest about where you did this.** Say it was a hands-on project on a simulated AWS environment during your training. Interviewers respect that, and the depth below is what they are actually testing.

### The 60-second pitch

> "I worked on a data platform for a pharmaceutical manufacturer. The source was the ERP database: suppliers, products, warehouses, manufactured batches and inventory per batch and warehouse. Batch: a full load and daily delta files land in an S3 landing zone and load into RDS Postgres parent-first, one transaction per batch, so every inventory row always points at a real batch and warehouse. Real time: stock changes and new batches are published as CDC events to Kafka on MSK, SQS and Kinesis, keyed by primary key, and archived to S3 by date and hour, which also gives us an audit trail. Reports find batches that were never stocked, zero-stock locations, warehouse utilisation and batch genealogy for recalls."

### The 2-minute deep dive (whiteboard order)

1. **Business:** what Novacrest does; the flow of the business; who reads the reports.
2. **Model:** draw the 17 tables; say the grain of `Batches`; masters vs transactions.
3. **Batch flow:** source → S3 landing (initial + deltas, manifest) → RDS (COPY, parent-first, one transaction per batch).
4. **Streaming flow:** CDC events → Kafka / SQS / Kinesis → archive to S3 (`date=`/`hour=`).
5. **Lake zones:** landing → raw → curated (dedupe, apply deltas) → analytics (star schema).
6. **Reports:** one business report (report 1 above), one pipeline report (stream report, reconciliation).
7. **Reliability:** at-least-once + dedupe on `seq`, ordering by key, DLQ, idempotent reloads.

### Questions you will be asked, with model answers

**Q: How would you support a recall?**
Start from the batch, walk its genealogy with a recursive CTE on `parent_batch_id` to include derived batches, then join inventory to list every warehouse and quantity holding them.

**Q: Why does traceability matter for the data platform?**
Regulators (GMP, 21 CFR Part 11) expect complete, unaltered records. We keep the raw files and the change-event archive unchanged, so we can show every change to a batch or stock row.

**Q: Why did you use LEFT JOINs in the stock reports?**
Because the interesting rows are the missing ones: batches with no inventory and warehouses with no stock. An inner join would hide them.

**Q: What is the grain of your main fact table?**
One row per one manufactured batch of one product from one supplier. Inventory is a separate fact at the grain of one batch in one warehouse.

**Q: How did you handle incremental loads?**
Each delta file carries `change_type`, `change_ts` and `batch_id`. We apply a batch in one transaction: inserts parent-first, updates by primary key keeping the last one, deletes child-first. Batches are applied in order and recorded, so re-running is safe.

**Q: Why load parents first and delete children first?**
Because of foreign keys. `Inventory`, `QualityTests`, `BatchReleases`, `Recalls`, `SalesOrderLines`, `BatchStatusHistory` needs its `Batches` row to exist, and `Batches` needs its master rows. Deleting in the other direction would leave orphans or be rejected.

**Q: What is CDC and why use it instead of daily files?**
Change data capture publishes each insert, update and delete as an event, usually by reading the database log, so other systems get changes in seconds without querying the source. Files are still useful for history and reprocessing.

**Q: Kafka vs Kinesis vs SQS: which would you pick?**
Kafka (MSK) when many teams need the same events and replay matters. Kinesis for an AWS-native log with no brokers, feeding Lambda or Firehose. SQS when each message is a job for exactly one worker, like "load this file". Kafka and Kinesis are logs (reading doesn't delete); SQS is a queue (the consumer deletes).

**Q: How do you keep events for the same row in order?**
The message key is the primary key. Kafka sends the same key to the same partition, Kinesis the same partition key (`inventory:2045`) to the same shard, and SQS FIFO keeps one message group in order. Order is guaranteed per key, not globally.

**Q: How do you handle duplicates?**
All three services deliver at least once. Every event has a sequence number (`source.seq`); the curated layer keeps the latest version per primary key, which makes reprocessing idempotent.

**Q: What happens when a consumer keeps failing on one message?**
On SQS, after 3 receives without a delete the message moves to the dead-letter queue, so the rest keeps flowing; fix the bug and redrive. On Kafka the consumer decides: retry, skip, or write to an error topic.

**Q: What are compacted topics and tombstones?**
A compacted topic keeps only the latest value per key; we used it for master tables like `suppliers`, `products`. A tombstone is a message with a null value, sent after a delete, which tells compaction to remove the key.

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
| Main event table | `Batches` (key `BatchID`) |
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
- [ ] **S3:** Generate two delta batches; open a `batches` delta file and find an INSERT, an UPDATE and a DELETE.
- [ ] **RDS:** Load initial data from S3, then apply the delta batches; check the RDS **Report** tab.
- [ ] **Kafka, SQS, Kinesis:** create the topics, queues and stream.
- [ ] **Change stream:** publish the snapshot, then **Publish N changes** with 25; **Peek** a `batches` event and read `op`, `after` and `seq`.
- [ ] **Kafka:** Read next 100 twice; watch the lag go down while the message count stays the same.
- [ ] **SQS:** Receive and delete 10 (count drops for good); Fail one message until it lands in the DLQ; move it back.
- [ ] **Deliver to data lake:** Deliver now from Kafka in Parquet; find `stream/parquet/batches/date=…/hour=…/`.
- [ ] **Reports:** Run the stream report; explain why Kafka has more messages than SQS.
- [ ] **SQL:** run the business reports in [section 6a](#6a-business-reports-what-managers-read) against RDS (`localhost:7001`).
- [ ] **Explain it:** give the 60-second pitch out loud, then draw the architecture from memory.
