# Permian Ridge Energy: domain, architecture and data flow

[Permian Ridge home](index.html) · [Table definitions](sql/questions/DOMAIN_GUIDE.md) · [Full data dictionary](lakehouse/README.md) · [Lakehouse project](lakehouse/PROJECT.md) · [AWS Control Tower](control-tower.html)

This guide is the story behind the Permian Ridge data. Read it once from top to bottom, then do the hands-on checklist at the end. After that you should be able to answer the interview request *"Walk me through a project you worked on"* with confidence: the business, the data model, the architecture, how data moves from source to target, and how the reports are produced.

**Contents**

1. [The business in one page](#1-the-business-in-one-page)
2. [Oil & Gas words you must know](#2-oil--gas-words-you-must-know)
3. [The data model](#3-the-data-model)
4. [The architecture](#4-the-architecture)
5. [How data moves from source to target](#5-how-data-moves-from-source-to-target)
6. [How the reports work](#6-how-the-reports-work)
7. [Data quality and reliability](#7-data-quality-and-reliability)
8. [Interview kit](#8-interview-kit)
9. [Hands-on checklist](#9-hands-on-checklist)

---

## 1. The business in one page

**Permian Ridge Energy** is a fictional oil and gas company. Its sites (well pads, terminals) dispatch shipments of products (in the practice data, packaged lubricants counted in containers), moved by carriers such as trucking, pipeline and rail companies. Each shipment has a header value and product line items. The company must reconcile shipment values against their lines, find shipments with missing detail, and see volumes per site, region and carrier.

### The flow of the business

1. **Set up.** Sites, carriers and products (with a price per unit) are the master data.
2. **Dispatch.** A site dispatches a shipment with a carrier: a row in `Shipments` with its value and unit count (status Open → Pending → Closed). A split or re-shipment points to the original through `ParentShipmentID`.
3. **Detail.** The products and quantities on the shipment: rows in `ShipmentItems`, each with the price at that time.
4. **Reconcile.** The shipment header value is compared with the sum of its lines.
5. **Report.** Operations, logistics and finance see volumes, values and exceptions.

### Who uses the data

| Team | What they ask | Tables they need |
|---|---|---|
| Field operations | Shipments and units dispatched per site and region per day | Shipments, Sites |
| Logistics | Volume and value per carrier; inactive carriers still in use | Shipments, Carriers |
| Finance / revenue accounting | Header value vs line value; shipments missing line detail | Shipments, ShipmentItems |
| Marketing / trading | Volume and value per product and month | ShipmentItems, Products |
| Audit | Price used on each line vs the catalog price | ShipmentItems, Products |

### The core business problems this project solves

1. **One trusted copy of the shipment data** from the field and terminal systems.
2. **Fresh data:** dispatches reach operations dashboards in seconds through the change stream.
3. **Correct values:** header and line values reconciled, shipments with missing detail found.

> The data is synthetic (fictional companies and people). In a real company this data would be protected (SOX, commercial confidentiality); see [section 7](#7-data-quality-and-reliability).

---

## 2. Oil & Gas words you must know

Interviewers in this industry use these words. Our tables use some of them directly; the others are real-world context you should recognise.

| Term | Meaning | In Permian Ridge |
|---|---|---|
| Upstream / midstream / downstream | Production / transport and storage / refining and selling. | Shipments are midstream |
| Site | A well pad, tank battery or terminal where product is picked up. | `Sites` |
| Carrier | The company or mode that moves the product: truck, pipeline, rail, barge. | `Carriers` (`Active` flag) |
| Shipment / lifting | One movement of product from a site. | `Shipments` |
| Run ticket / bill of lading (BOL) | The document recording what was picked up and moved. | `ShipmentReference` |
| Barrel (bbl) | The volume unit for crude oil: 42 US gallons. | Real-world unit; our practice products are packaged lubricants counted in containers |
| Crude / condensate / NGL / lubricants | Product types moved and sold. | `Products` (packaged lubricants here) |
| Price per unit | The price applied to a line; lines keep the historical price. | `ShipmentItems.PricePerUnit` |
| SCADA | Field sensors and control systems that measure volumes and pressures. | Know the name |
| ETRM | Energy trading and risk management system. | Know the name |
| SOX | Financial-reporting controls: revenue must be traceable to source records. | Drives reconciliation |

---

## 3. The data model

The source is a normalised **OLTP** (transaction processing) database: 18 tables in the `oil` schema of SQL Server, 3,578 rows in the sample data. This is the whole source system, the way a real oil & gas company has it. The SQL course questions use 5 of these tables (marked ★ below: `Sites`, `Carriers`, `Products`, `Shipments`, `ShipmentItems`); the other 13 are the systems around them (people, reference data, details, history). Every target (S3, RDS, DynamoDB, DocumentDB, the streams) gets all 18.

The scripts: [`sql/full/schema_solution.sql`](sql/full/schema_solution.sql) creates every table and [`sql/full/data_setup.sql`](sql/full/data_setup.sql) loads the rows, in SQL Server. The same data as CSV, JSON and Parquet, with a column dictionary and a Databricks project, is in the [lakehouse folder](lakehouse/README.md).

```text
Sites                  1 ──< many  Shipments              via SiteID
Shipments              1 ──< many  Shipments              via ParentShipmentID   (self-reference: links to an earlier row)
Carriers               1 ──< many  Shipments              via CarrierID
Shipments              1 ──< many  ShipmentItems          via ShipmentID
Products               1 ──< many  ShipmentItems          via ProductID
Sites                  1 ──── 1    SiteDetails            via SiteID
Shipments              1 ──< many  ShipmentDeliveries     via ShipmentID
Customers              1 ──< many  ShipmentDeliveries     via CustomerID
Sites                  1 ──< many  ShipmentDeliveries     via DestinationSiteID
Carriers               1 ──< many  Vehicles               via CarrierID
Carriers               1 ──< many  Drivers                via CarrierID
Shipments              1 ──< many  ShipmentAssignments    via ShipmentID
Vehicles               1 ──< many  ShipmentAssignments    via VehicleID
Drivers                1 ──< many  ShipmentAssignments    via DriverID
Products               1 ──── 1    ProductSpecs           via ProductID
Products               1 ──< many  ProductPriceHistory    via ProductID
Sites                  1 ──< many  SiteInventory          via SiteID
Products               1 ──< many  SiteInventory          via ProductID
Shipments              1 ──< many  Invoices               via ShipmentID
Customers              1 ──< many  Invoices               via CustomerID
Invoices               1 ──< many  InvoicePayments        via InvoiceID
Sites                  1 ──< many  SafetyIncidents        via SiteID
Shipments              1 ──< many  ShipmentStatusHistory  via ShipmentID
```

Read each line as "one parent row has many child rows" (`1 ──── 1`: exactly one, a detail table that shares the parent's key). Every foreign key uses NO ACTION: a parent can't be deleted while children point to it.

### The tables and their grain

**Grain** means "one row = one what?". Always say the grain when you describe a table in an interview.

| Table | Kind | Grain (one row is…) | Keys | Rules (CHECK) |
|---|---|---|---|---|
| `Sites` ★ | Master | one origin site | PK `SiteID`; unique `SiteCode` | — |
| `Carriers` ★ | Master | one carrier | PK `CarrierID`; unique `CarrierCode` | — |
| `Products` ★ | Master | one product | PK `ProductID`; unique `ProductCode` | `PricePerUnit >= 0` |
| `Shipments` ★ | Transaction | one shipment from one site with one carrier | PK `ShipmentID`; unique `ShipmentReference` | `ShipmentType IN ('A','B','C')`<br>`Status IN ('Open','Closed','Pending')`<br>`ShipmentValue >= 0`<br>`UnitCount > 0`<br>`ParentShipmentID IS NULL OR ParentShipmentID <> ShipmentID` |
| `ShipmentItems` ★ | Transaction | one product on one shipment | PK `ShipmentItemID`; unique `ShipmentID, ProductID` | `Quantity > 0`<br>`PricePerUnit >= 0` |
| `SiteDetails` | Master | Location and capacity of each site (1:1 with sites). | PK `SiteID` | `SiteType IN ('Terminal','Depot')`<br>`StorageCapacityContainers > 0` |
| `Customers` | Master | Industrial buyers of packaged lubricants. | PK `CustomerID`; unique `CustomerName` | `CreditLimit > 0`<br>`PaymentTermsDays IN (30, 45, 60)` |
| `ShipmentDeliveries` | Transaction | Where each shipment goes. Terminal transfers (type C) go to another site; contract (A) and spot (B) deliveries go to a customer. Only Closed shipments are delivered. | PK `DeliveryID`; unique `ShipmentID` | `(CustomerID IS NULL AND DestinationSiteID IS NOT NULL) OR (CustomerID IS NOT NULL AND DestinationSiteID IS NULL)` |
| `Vehicles` | Master | Carrier fleet: each carrier runs a box truck, a flatbed and a tractor-trailer. | PK `VehicleID`; unique `PlateNumber` | `CapacityContainers > 0` |
| `Drivers` | Master | Carrier drivers. | PK `DriverID` | `LicenseClass IN ('CDL-A','CDL-B')` |
| `ShipmentAssignments` | Transaction | Vehicle and driver for each shipment, always from the shipment's carrier. The vehicle is the smallest one whose capacity covers the unit_count. | PK `AssignmentID`; unique `ShipmentID` | — |
| `ProductSpecs` | Master | Product line, viscosity grade and pack size (1:1 with products). | PK `ProductID` | `PackSizeLitres > 0` |
| `ProductPriceHistory` | Transaction | Quarterly list prices for 2024. The 2024-10-01 price equals the current products.price_per_unit. Shipment lines keep the price actually charged, which can differ from list. | PK `PriceID`; unique `ProductID, EffectiveDate` | `ListPricePerUnit > 0` |
| `SiteInventory` | Transaction | Containers on hand per site and product on 2025-01-01. | PK `SiteInventoryID`; unique `SiteID, ProductID` | `QuantityContainers >= 0` |
| `Invoices` | Transaction | Customer invoices for delivered (Closed) customer shipments. invoice_amount = shipment_value; due_date = invoice_date + the customer payment terms. Status follows the payments received. | PK `InvoiceID`; unique `ShipmentID`, `InvoiceNumber` | `InvoiceStatus IN ('Paid','PartiallyPaid','Unpaid')`<br>`DueDate >= InvoiceDate`<br>`InvoiceAmount >= 0` |
| `InvoicePayments` | Transaction | Cash received. Paid invoices: payments sum to invoice_amount. PartiallyPaid: less. Unpaid: none. | PK `PaymentID` | `Amount > 0`<br>`PaymentMethod IN ('ACH','Wire','Check')` |
| `SafetyIncidents` | Transaction | Health, safety and environment incidents at sites in 2024. | PK `IncidentID` | `Severity IN ('Low','Medium','High')`<br>`LostWorkDays >= 0` |
| `ShipmentStatusHistory` | Transaction | Workflow history of shipments: Pending → Open → Closed. The latest row per shipment matches its current status. Closed is the delivery time. | PK `StatusHistoryID`; unique `ShipmentID, ToStatus` | `ToStatus IN ('Pending','Open','Closed')`<br>`FromStatus IS NULL OR FromStatus IN ('Pending','Open')` |

- **Master tables** (`Sites`, `Carriers`, `Products`, `SiteDetails`, `Customers`, `Vehicles`, `Drivers`, `ProductSpecs`) change slowly. Most have no dates; the ones that do are reference data whose dates describe the thing itself (a hire date, an opening date, a validity window) or one-to-one detail tables of a master row (`1 ──── 1` above). In a warehouse they become **dimensions**.
- **Transaction tables** (`Shipments`, `ShipmentItems`, `ShipmentDeliveries`, `ShipmentAssignments`, `ProductPriceHistory`, `SiteInventory`, `Invoices`, `InvoicePayments`, `SafetyIncidents`, `ShipmentStatusHistory`) have dates and grow every day. In a warehouse they become **facts**. `Shipments` is the main business event.
- **Load order** is parents first: `Sites` → `Carriers` → `Products` → `Shipments` → `ShipmentItems` → `SiteDetails` → `Customers` → `ShipmentDeliveries` → `Vehicles` → `Drivers` → `ShipmentAssignments` → `ProductSpecs` → `ProductPriceHistory` → `SiteInventory` → `Invoices` → `InvoicePayments` → `SafetyIncidents` → `ShipmentStatusHistory`. Deletes go the other way, children first. You will see this rule again in every flow below.
- **Codes in the practice data:** `ShipmentType` A = contract delivery, B = spot delivery, C = terminal transfer. In the practice data the products are packaged lubricants: quantity is containers, and the shipment value equals the sum of its lines.
- **Header vs lines:** `Shipments.ShipmentValue` is the recorded header value; `ShipmentItems` hold quantity × price per product. In the practice data every shipment has lines and the header equals the lines, so the two reconciliation reports should return nothing: any row they return (for example after a bad delta) is a defect to investigate.
- **Lines keep the historical price.** `ShipmentItems.PricePerUnit` is the price at the time; `Products.PricePerUnit` is today's price. Don't value old shipments with today's price.
- **`(ShipmentID, ProductID)` is unique:** one line per product per shipment.
- **`Carriers.Active` is a bit (boolean in Postgres):** reports can flag shipments assigned to inactive carriers.

### Source → target naming

The source scripts are SQL Server. The AWS platform runs Postgres, so AWS Control Tower translates the model: names become snake_case and types are mapped. Defaults, CHECKs, keys and foreign keys are carried over.

| Source (SQL Server) | Target (RDS Postgres) |
|---|---|
| `[oil].[Shipments]` | `oil.shipments` in database `oil_permian_ridge` |
| `ShipmentID int` | `shipment_id integer` |
| `ShipmentReference nvarchar(80)` | `shipment_reference varchar(80)` |
| `ShipmentValue decimal(12,2)` | `shipment_value numeric(12,2)` |
| `DispatchedAt datetime2(3)` | `dispatched_at timestamp(3)` |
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
 18 tables in schema   │ CSV · Parquet · JSON ·    │      │ analytics                        │      DuckDB SQL,
  oil                  │ XML · zipped CSV          │      └──────┬───────────────────────────┘      dashboards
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

| Layer | Component | Permian Ridge name | Why it exists |
|---|---|---|---|
| Source | SQL Server OLTP database | schema `oil` | Where the business writes data. Optimised for many small writes, not for reports. |
| Batch ingestion | S3 landing-zone bucket | `s3://oil-permian-ridge-landing-zone` | The drop zone for files exported from the source: one initial (full) load, then delta (incremental) batches. |
| Data lake zones | S3 zone buckets | `oil-permian-ridge-raw`, `-curated`, `-analytics` | The medallion layers (bronze/silver/gold): as received → cleaned and de-duplicated → report-ready. |
| Relational store | Amazon RDS for PostgreSQL | database `oil_permian_ridge` on instance `tinitiate-rds` | A full relational copy with all keys and FKs, for SQL reporting and joins. |
| Key-value store | Amazon DynamoDB | one table per source table, e.g. `oil-permian-ridge-shipments` | Fast lookups by key for apps. Each foreign key gets a global secondary index. |
| Document store | Amazon DocumentDB (MongoDB-compatible) | one collection per table, with a JSON-schema validator | Flexible JSON documents for apps; validators enforce types and allowed values. |
| Streaming log | Amazon MSK (Kafka) | topics `oil-permian-ridge.oil.<table>`, 3 partitions | Company-wide event backbone: many teams read the same changes; replayable for 7 days. |
| Queue | Amazon SQS | `oil-permian-ridge-changes` (Standard), `…-changes.fifo`, `…-landing-events`, each with a dead-letter queue | Work items that exactly one worker should process, e.g. "a new file arrived, load it". |
| Streaming log (AWS-native) | Kinesis Data Streams | `oil-permian-ridge-changes`, 2 shards | Same idea as Kafka with no brokers to manage; feeds Lambda / Firehose. |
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
| "Show shipment 2210 to the app in 5 ms" | DynamoDB (key lookup) |
| "Store the whole shipment with its child rows nested inside, as one JSON document" | DocumentDB |

---

## 5. How data moves from source to target

There are six flows. Learn them in this order.

### Flow 1 — Initial (full) load: source → S3 → RDS

```text
 source tables ──export──► s3://oil-permian-ridge-landing-zone/csv/small/initial/
                       ├── sites/part-00000.csv
                       ├── carriers/part-00000.csv
                       ├── products/part-00000.csv
                       ├── shipments/part-00000.csv   (… part-00099 for Large)
                       ├── shipment_items/part-00000.csv
                       ├── site_details/part-00000.csv
                       ├── customers/part-00000.csv
                       ├── shipment_deliveries/part-00000.csv
                       ├── vehicles/part-00000.csv
                       ├── drivers/part-00000.csv
                       ├── shipment_assignments/part-00000.csv
                       ├── product_specs/part-00000.csv
                       ├── product_price_history/part-00000.csv
                       ├── site_inventory/part-00000.csv
                       ├── invoices/part-00000.csv
                       ├── invoice_payments/part-00000.csv
                       ├── safety_incidents/part-00000.csv
                       ├── shipment_status_history/part-00000.csv
                       └── _manifest.json   ← every file: table, row count, size
                                        │
                                        ▼  COPY, parent tables first
                  RDS oil_permian_ridge: sites → carriers → products → shipments → shipment_items → site_details → customers → shipment_deliveries → vehicles → drivers → shipment_assignments → product_specs → product_price_history → site_inventory → invoices → invoice_payments → safety_incidents → shipment_status_history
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

A batch is about **70% inserts** (new `Shipments` rows with their child rows, and a few new master rows), **20% updates** (a status moves on, an amount is corrected) and **10% deletes** (a cancelled `Shipments` row is removed together with its child rows). Every table gets at least one insert, update and delete in every batch.

Applying a batch to the target, in **one transaction**:

1. Insert the `INSERT` rows, **parent tables first**.
2. Replace the `UPDATE` rows by primary key (the last update per row wins).
3. Delete the `DELETE` rows, **child tables first**.

If anything fails, the transaction rolls back and the batch can be run again: the load is **idempotent**. Batches are applied **in order**; the loader records which batches it has applied so it never applies one twice. The same logic is in [`rds_load_from_s3.py`](https://github.com/jaykumsi/enterprise-appliance/blob/main/enterprise-appliance-docker/clients/rds_load_from_s3.py), which you can download from the RDS card and read.

### Flow 3 — Real-time change data capture (CDC): source → Kafka / SQS / Kinesis

Instead of waiting for tomorrow's file, every change is published as soon as it happens, as a **change event**. In a real company a CDC tool (Debezium, AWS DMS) reads the database's transaction log; here the **Real-time change stream** card produces the events.

A Permian Ridge change event, when shipment 2210 is delivered and closed (values are illustrative):

```json
{
  "op": "u",
  "before": null,
  "after": {
    "shipment_id": 2210,
    "site_id": 4,
    "shipment_reference": "Echo-2210",
    "shipment_type": "B",
    "status": "Closed",
    "shipment_value": 48250.0,
    "unit_count": 120,
    "ship_date": "2024-03-07",
    "parent_shipment_id": null,
    "carrier_id": 2
  },
  "ts_ms": 1795926193710,
  "source": {
    "company": "oil-permian-ridge",
    "db": "oil_permian_ridge",
    "schema": "oil",
    "table": "shipments",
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
| Kafka (MSK) | topic `oil-permian-ridge.oil.shipments` (one per table) | message key = primary key `{"shipment_id":2210}` → same partition | Master tables (`sites`, `carriers`, `products`, `site_details`, `customers`, `vehicles`, `drivers`, `product_specs`) are **compacted** topics (latest value per key); a delete is followed by a **tombstone** (null value). Transaction topics keep 7 days. |
| SQS FIFO | `oil-permian-ridge-changes.fifo` | `MessageGroupId = shipments:2210` | Each message processed by one worker, then deleted. 3 failures → dead-letter queue. |
| SQS Standard | `oil-permian-ridge-changes` | none (best effort) | At-least-once, may arrive out of order: sort by `seq`. |
| Kinesis | `oil-permian-ridge-changes` (one stream, 2 shards) | partition key `shipments:2210` → same shard | Plain log, no compaction. Consumers keep checkpoints (KCL: in DynamoDB). |

**Safe order inside each micro-batch:** inserts parent-first, then updates, then deletes child-first. A consumer that applies events in the order received never breaks a foreign key.

### Flow 4 — Stream → data lake (archive to S3)

Kafka, SQS and Kinesis are not long-term storage. To keep history for analytics, events are written to S3 as files, partitioned by table, date and hour:

```text
 Kafka   ─ Kafka Connect S3 sink style ─► stream/<format>/shipments/date=2024-03-07/hour=14/shipments+<partition>+<offset>.parquet
 SQS     ─ SQS-triggered Lambda style  ─► sqs/<queue>/<format>/shipments/date=…/hour=…/…
 Kinesis ─ Amazon Data Firehose style  ─► kinesis/<format>/shipments/date=…/hour=…/…
```

- **Commit after write.** The archiver saves its position (Kafka offset, Kinesis checkpoint, SQS delete) only **after** the file is safely in S3. If it crashes, it redoes the work: **at-least-once**, never lost. Duplicates are removed later using `seq`.
- **Logs vs queue:** Kafka and Kinesis keep the messages, so you can delete the archive and rebuild it. Archiving SQS **empties the queue**.
- `date=`/`hour=` folders are **Hive-style partitions**: Athena, Spark and DuckDB turn them into columns, so a query for one day reads only that day's files.

```sql
-- DuckDB, straight from Floci's S3 (see the Docker README for the SET lines)
SELECT change_type, count(*)
FROM read_parquet('s3://oil-permian-ridge-landing-zone/stream/parquet/shipments/*/*/*.parquet', hive_partitioning = true)
GROUP BY change_type;
```

### Flow 5 — Event-driven ingestion: S3 → SQS → loader

Every new file in the landing zone sends an S3 "object created" event to `oil-permian-ridge-landing-events`. A loader receives the message, loads the file named in it (bucket + key), then deletes the message. No polling, no schedule: **the file's arrival triggers the load**. If the loader fails 3 times, the message goes to the dead-letter queue for someone to inspect.

### Flow 6 — Through the lake zones: landing → raw → curated → analytics

AWS Control Tower fills the **landing** zone. Moving data through the other zones is the students' own job (Glue, Spark, Athena, DuckDB or Python):

| Step | From → to | What happens | Permian Ridge example |
|---|---|---|---|
| Ingest | landing → raw | Copy as received, add load metadata (file name, load time). Never change the data. | `aws s3 cp s3://oil-permian-ridge-landing-zone/csv/ s3://oil-permian-ridge-raw/csv/ --recursive` |
| Clean & conform | raw → curated | Fix types, trim and standardise text, de-duplicate on `seq`, apply deltas (latest row per key, drop deleted keys), validate FKs. Store as Parquet. | `shipment_reference = UPPER(TRIM(...))`; one current row per `shipment_id`; `active` as boolean |
| Model | curated → analytics | Build report-ready tables: facts and dimensions (a **star schema**) and pre-aggregated summaries. | the star schema below |

```text
                 dim_date
                    │
 dim_site ── fact_shipment ── dim_carrier          grain: one shipment
                    │                               measures: shipment_value, unit_count
           fact_shipment_item ── dim_product        grain: one product line
                                                    measures: quantity, line_value = quantity × price_per_unit
```

---

## 6. How the reports work

There are two kinds of reports. Be ready to talk about both.

### 6a. Business reports (what managers read)

They run on the curated / analytics data (Athena, DuckDB) or on the RDS copy (SQL). The logic is the same. Examples in Postgres SQL on the RDS copy (`localhost:7001`, database `oil_permian_ridge`):

**1. Header value vs line value (reconciliation)**

```sql
WITH lines AS (
  SELECT shipment_id, count(*) AS lines, sum(quantity * price_per_unit) AS line_value
  FROM oil.shipment_items GROUP BY shipment_id)
SELECT s.shipment_id, s.shipment_reference, s.shipment_value, l.line_value,
       s.shipment_value - l.line_value AS difference
FROM oil.shipments s
JOIN lines l ON l.shipment_id = s.shipment_id
WHERE s.shipment_value IS DISTINCT FROM l.line_value;
```

Lines are summed per shipment **before** joining, so each shipment's header value appears once. `IS DISTINCT FROM` also catches a NULL header value.

**2. Shipments with missing line detail**

```sql
SELECT s.shipment_id, s.shipment_reference, s.status, s.shipment_value
FROM oil.shipments s
WHERE NOT EXISTS (SELECT 1 FROM oil.shipment_items i WHERE i.shipment_id = s.shipment_id);
```

**3. Monthly value by region and carrier**

```sql
SELECT date_trunc('month', s.ship_date)::date AS month,
       st.region, c.carrier_name,
       count(*)              AS shipments,
       sum(s.unit_count)     AS units,
       sum(s.shipment_value) AS shipment_value
FROM oil.shipments s
JOIN oil.sites    st ON st.site_id   = s.site_id
JOIN oil.carriers c  ON c.carrier_id = s.carrier_id
GROUP BY 1, 2, 3
ORDER BY 1, 2, 3;
```

**Other reports the business asks for**

| Report | Logic in one line |
|---|---|
| Price drift | line `price_per_unit` vs current `products.price_per_unit` |
| Inactive carriers in use | `shipments` → `carriers` `WHERE NOT active` |
| Product mix | `sum(quantity)` per product per month |
| Split shipments | recursive CTE on `parent_shipment_id` |
| Open shipments per site | `status <> 'Closed'` per site |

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
 Run report (page) ──POST /api/companies/oil-permian-ridge/stream/report──► control-tower-api
        │                                                    runs stream_report.report() in the background
        ▼
 1. Kafka:   boto3 "kafka" client → find cluster tinitiate-msk → get bootstrap brokers
             confluent-kafka consumer → assign every partition of every oil-permian-ridge.* topic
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
python clients/stream_report.py oil-permian-ridge --show 3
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
| **SOX, commercial confidentiality** (real world) | Revenue figures can't be traced back to source records; prices and volumes leak to competitors | Keep raw files and change events unchanged as the audit trail, reconcile header vs lines after every load, least-privilege IAM, encrypt at rest and in transit, CloudTrail for access. |

---

## 8. Interview kit

> **Be honest about where you did this.** Say it was a hands-on project on a simulated AWS environment during your training. Interviewers respect that, and the depth below is what they are actually testing.

### The 60-second pitch

> "I worked on a data platform for an oil and gas company's midstream shipments. The source database held sites, carriers, products, shipments and shipment line items. Batch: a full load and daily delta files land in an S3 landing zone and load into RDS Postgres parent-first, one transaction per batch. Real time: dispatches and status changes are published as CDC events to Kafka on MSK, SQS and Kinesis, keyed by primary key so each shipment's changes stay in order, and archived to S3 by date and hour. The main reports reconcile each shipment's header value against its line items, find shipments with missing detail, and show volume and value by site, region and carrier."

### The 2-minute deep dive (whiteboard order)

1. **Business:** what Permian Ridge does; the flow of the business; who reads the reports.
2. **Model:** draw the 18 tables; say the grain of `Shipments`; masters vs transactions.
3. **Batch flow:** source → S3 landing (initial + deltas, manifest) → RDS (COPY, parent-first, one transaction per batch).
4. **Streaming flow:** CDC events → Kafka / SQS / Kinesis → archive to S3 (`date=`/`hour=`).
5. **Lake zones:** landing → raw → curated (dedupe, apply deltas) → analytics (star schema).
6. **Reports:** one business report (report 1 above), one pipeline report (stream report, reconciliation).
7. **Reliability:** at-least-once + dedupe on `seq`, ordering by key, DLQ, idempotent reloads.

### Questions you will be asked, with model answers

**Q: How did you reconcile shipment values?**
Sum quantity × line price per shipment in a CTE, then compare with the header value. Aggregating first avoids repeating the header per line; `IS DISTINCT FROM` catches NULLs.

**Q: Why keep the price on the line item?**
Prices change. The line keeps the price that was actually applied, so historical revenue doesn't change when the catalog price does.

**Q: What would real-time data be used for here?**
Operations dashboards of what is moving now, alerts on shipments stuck in Pending, and feeding the trading or nomination systems.

**Q: What is the grain of your main fact table?**
One row per one shipment from one site with one carrier. ShipmentItems is a separate fact at the grain of one product on one shipment.

**Q: How did you handle incremental loads?**
Each delta file carries `change_type`, `change_ts` and `batch_id`. We apply a batch in one transaction: inserts parent-first, updates by primary key keeping the last one, deletes child-first. Batches are applied in order and recorded, so re-running is safe.

**Q: Why load parents first and delete children first?**
Because of foreign keys. `ShipmentItems`, `ShipmentDeliveries`, `ShipmentAssignments`, `Invoices`, `ShipmentStatusHistory` needs its `Shipments` row to exist, and `Shipments` needs its master rows. Deleting in the other direction would leave orphans or be rejected.

**Q: What is CDC and why use it instead of daily files?**
Change data capture publishes each insert, update and delete as an event, usually by reading the database log, so other systems get changes in seconds without querying the source. Files are still useful for history and reprocessing.

**Q: Kafka vs Kinesis vs SQS: which would you pick?**
Kafka (MSK) when many teams need the same events and replay matters. Kinesis for an AWS-native log with no brokers, feeding Lambda or Firehose. SQS when each message is a job for exactly one worker, like "load this file". Kafka and Kinesis are logs (reading doesn't delete); SQS is a queue (the consumer deletes).

**Q: How do you keep events for the same row in order?**
The message key is the primary key. Kafka sends the same key to the same partition, Kinesis the same partition key (`shipments:2210`) to the same shard, and SQS FIFO keeps one message group in order. Order is guaranteed per key, not globally.

**Q: How do you handle duplicates?**
All three services deliver at least once. Every event has a sequence number (`source.seq`); the curated layer keeps the latest version per primary key, which makes reprocessing idempotent.

**Q: What happens when a consumer keeps failing on one message?**
On SQS, after 3 receives without a delete the message moves to the dead-letter queue, so the rest keeps flowing; fix the bug and redrive. On Kafka the consumer decides: retry, skip, or write to an error topic.

**Q: What are compacted topics and tombstones?**
A compacted topic keeps only the latest value per key; we used it for master tables like `sites`, `carriers`. A tombstone is a message with a null value, sent after a delete, which tells compaction to remove the key.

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
| Source tables | 18 (8 master, 10 transaction) |
| Main event table | `Shipments` (key `ShipmentID`) |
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
- [ ] **S3:** Generate two delta batches; open a `shipments` delta file and find an INSERT, an UPDATE and a DELETE.
- [ ] **RDS:** Load initial data from S3, then apply the delta batches; check the RDS **Report** tab.
- [ ] **Kafka, SQS, Kinesis:** create the topics, queues and stream.
- [ ] **Change stream:** publish the snapshot, then **Publish N changes** with 25; **Peek** a `shipments` event and read `op`, `after` and `seq`.
- [ ] **Kafka:** Read next 100 twice; watch the lag go down while the message count stays the same.
- [ ] **SQS:** Receive and delete 10 (count drops for good); Fail one message until it lands in the DLQ; move it back.
- [ ] **Deliver to data lake:** Deliver now from Kafka in Parquet; find `stream/parquet/shipments/date=…/hour=…/`.
- [ ] **Reports:** Run the stream report; explain why Kafka has more messages than SQS.
- [ ] **SQL:** run the business reports in [section 6a](#6a-business-reports-what-managers-read) against RDS (`localhost:7001`).
- [ ] **Explain it:** give the 60-second pitch out loud, then draw the architecture from memory.
