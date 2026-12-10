# Maple & Main Distribution: domain, architecture and data flow

[Maple & Main Distribution home](index.html) · [Table definitions](sql/questions/DOMAIN_GUIDE.md) · [Full data dictionary](lakehouse/README.md) · [Lakehouse project](lakehouse/PROJECT.md) · [AWS Control Tower](control-tower.html)

This guide is the story behind the Maple & Main Distribution data. Read it once from top to bottom, then do the hands-on checklist at the end. After that you should be able to answer the interview request *"Walk me through a project you worked on"* with confidence: the business, the data model, the architecture, how data moves from source to target, and how the reports are produced.

**Contents**

1. [The business in one page](#1-the-business-in-one-page)
2. [Retail Logistics words you must know](#2-retail-logistics-words-you-must-know)
3. [The data model](#3-the-data-model)
4. [The architecture](#4-the-architecture)
5. [How data moves from source to target](#5-how-data-moves-from-source-to-target)
6. [How the reports work](#6-how-the-reports-work)
7. [Data quality and reliability](#7-data-quality-and-reliability)
8. [Interview kit](#8-interview-kit)
9. [Hands-on checklist](#9-hands-on-checklist)

---

## 1. The business in one page

**Maple & Main Distribution** is the delivery division of a fictional retailer. Each customer shipment is handed to a carrier, split into physical packages with their own tracking numbers and promised dates, and every package is scanned along the way (picked up, in transit, delivered). The business must know where every package is, which deliveries are late or missing scans, and what freight costs per carrier, without multiplying freight charges.

### The flow of the business

1. **Book.** A customer shipment is created with a carrier: a row in `Shipments` with the freight charge and declared packages (status Open → Pending → Closed). A re-delivery points to the original through `ParentShipmentID`.
2. **Pack.** Each physical parcel is a row in `ShipmentPackages` with a tracking number, weight and promised date.
3. **Scan.** Every scan is appended to `TrackingEvents`: PickedUp → InTransit → Delivered, with time and location.
4. **Deliver.** The latest scan gives the package's current status; Delivered vs the promised date tells if it was on time.
5. **Report.** Operations, carrier management and finance see status, lateness and cost.

### Who uses the data

| Team | What they ask | Tables they need |
|---|---|---|
| Delivery operations | Current status of every package; packages with no scans | ShipmentPackages, TrackingEvents |
| Carrier management | On-time delivery rate and freight per carrier and service level | Shipments, Carriers, TrackingEvents |
| Customer service | Where is my parcel? Late and missing parcels | TrackingEvents, ShipmentPackages |
| Finance | Freight charges per carrier and month | Shipments, Carriers |
| Network planning | Volumes and weight per region and location | Shipments, ShipmentPackages, Customers |

### The core business problems this project solves

1. **One trusted copy of shipment and tracking data** across carriers.
2. **Fresh data:** scans reach customer service and dashboards in seconds through the change stream.
3. **Correct figures:** current status from the latest scan, late deliveries found, freight never multiplied by packages or scans.

> The data is synthetic (fictional companies and people). In a real company this data would be protected (PII, GDPR / CCPA); see [section 7](#7-data-quality-and-reliability).

---

## 2. Retail Logistics words you must know

Interviewers in this industry use these words. Our tables use some of them directly; the others are real-world context you should recognise.

| Term | Meaning | In Maple & Main Distribution |
|---|---|---|
| TMS / WMS | Transportation / warehouse management system. The usual sources. | Our source database |
| Shipment | One delivery request for a customer, handed to one carrier. | `Shipments` |
| Package / parcel | One physical box with its own tracking number. | `ShipmentPackages` |
| Tracking (scan) event | One scan of a package at a point in its journey. | `TrackingEvents` (append-only) |
| Service level | The delivery speed bought: standard, express, next day. | `Carriers.ServiceLevel` |
| Promised date | The delivery date promised to the customer. | `ShipmentPackages.PromisedDate` |
| OTD (on-time delivery) | Share of packages delivered on or before the promised date. | Report 2 |
| First / last mile | Pickup from the warehouse / final delivery to the customer. | Know the names |
| Proof of delivery (POD) | Evidence that the parcel was delivered. | Delivered scan |
| Freight charge | What the carrier charges for the shipment. | `Shipments.FreightCharge` |
| EDI 214 | The standard carrier shipment-status message. | Know the name |

---

## 3. The data model

The source is a normalised **OLTP** (transaction processing) database: 16 tables in the `retail_logistics` schema of SQL Server, 4,226 rows in the sample data. This is the whole source system, the way a real retail logistics company has it. The SQL course questions use 5 of these tables (marked ★ below: `Customers`, `Carriers`, `Shipments`, `ShipmentPackages`, `TrackingEvents`); the other 11 are the systems around them (people, reference data, details, history). Every target (S3, RDS, DynamoDB, DocumentDB, the streams) gets all 16.

The scripts: [`sql/full/schema_solution.sql`](sql/full/schema_solution.sql) creates every table and [`sql/full/data_setup.sql`](sql/full/data_setup.sql) loads the rows, in SQL Server. The same data as CSV, JSON and Parquet, with a column dictionary and a Databricks project, is in the [lakehouse folder](lakehouse/README.md).

```text
Customers              1 ──< many  Shipments              via CustomerID
Shipments              1 ──< many  Shipments              via ParentShipmentID   (self-reference: links to an earlier row)
Carriers               1 ──< many  Shipments              via CarrierID
Shipments              1 ──< many  ShipmentPackages       via ShipmentID
ShipmentPackages       1 ──< many  TrackingEvents         via PackageID
Customers              1 ──< many  CustomerAddresses      via CustomerID
Shipments              1 ──── 1    ShipmentDestinations   via ShipmentID
Hubs                   1 ──< many  ShipmentDestinations   via OriginHubID
CustomerAddresses      1 ──< many  ShipmentDestinations   via DeliveryAddressID
Carriers               1 ──< many  Vehicles               via CarrierID
Carriers               1 ──< many  Drivers                via CarrierID
ShipmentPackages       1 ──< many  DeliveryAttempts       via PackageID
Drivers                1 ──< many  DeliveryAttempts       via DriverID
Carriers               1 ──< many  CarrierRates           via CarrierID
Carriers               1 ──< many  CarrierInvoices        via CarrierID
ShipmentPackages       1 ──< many  PackageClaims          via PackageID
Shipments              1 ──< many  DeliveryRatings        via ShipmentID
Shipments              1 ──< many  ShipmentStatusHistory  via ShipmentID
```

Read each line as "one parent row has many child rows" (`1 ──── 1`: exactly one, a detail table that shares the parent's key). Every foreign key uses NO ACTION: a parent can't be deleted while children point to it.

### The tables and their grain

**Grain** means "one row = one what?". Always say the grain when you describe a table in an interview.

| Table | Kind | Grain (one row is…) | Keys | Rules (CHECK) |
|---|---|---|---|---|
| `Customers` ★ | Master | one customer | PK `CustomerID`; unique `CustomerCode` | — |
| `Carriers` ★ | Master | one carrier service | PK `CarrierID`; unique `CarrierCode` | — |
| `Shipments` ★ | Transaction | one shipment for one customer with one carrier | PK `ShipmentID`; unique `ShipmentReference` | `ShipmentCategory IN ('A','B','C')`<br>`Status IN ('Open','Closed','Pending')`<br>`FreightCharge >= 0`<br>`DeclaredPackages > 0`<br>`ParentShipmentID IS NULL OR ParentShipmentID <> ShipmentID` |
| `ShipmentPackages` ★ | Transaction | one physical package | PK `PackageID`; unique `TrackingNumber` | `WeightKg > 0` |
| `TrackingEvents` ★ | Transaction | one scan of one package | PK `TrackingEventID`; unique `ScanReference` | `EventStatus IN ('PickedUp','InTransit','Delivered')` |
| `Hubs` | Master | Pickup stations and sorting hubs. hub_name matches tracking_events.location_name (except "Recipient address"), so scans join to hubs by name. | PK `HubID`; unique `HubName`, `HubCode` | `HubType IN ('Pickup','Sort')` |
| `CustomerAddresses` | Master | Postal addresses. Each customer has exactly one primary address (Delivery); about 30% also have a Billing address. | PK `AddressID`; unique `CustomerID, AddressType` | — |
| `ShipmentDestinations` | Transaction | Route of each shipment (1:1): origin = the pickup station of its first scan; destination = the customer's Delivery address. | PK `ShipmentID` | — |
| `Vehicles` | Master | Carrier vehicles: a van, a box truck and a tractor-trailer per carrier. | PK `VehicleID`; unique `FleetNumber` | `CapacityKg > 0` |
| `Drivers` | Master | Carrier drivers. | PK `DriverID` | — |
| `DeliveryAttempts` | Transaction | Doorstep attempts for delivered packages, by a driver of the shipment's carrier. The Delivered attempt time equals the first Delivered scan; about 12% had a failed attempt the day before. | PK `AttemptID`; unique `PackageID, AttemptAt` | `AttemptOutcome IN ('Delivered','CustomerAbsent','NoAccess')` |
| `CarrierRates` | Transaction | Carrier rate card for 2024 by weight band (from inclusive, to exclusive). Rated cost of a package = base_charge + per_kg_charge × weight_kg. | PK `RateID`; unique `CarrierID, WeightFromKg` | `WeightToKg > WeightFromKg`<br>`BaseCharge >= 0`<br>`PerKgCharge >= 0` |
| `CarrierInvoices` | Transaction | Monthly carrier bills. shipment_count and invoice_amount = count and sum of freight_charge of the carrier's Closed shipments by ship_date month. | PK `CarrierInvoiceID`; unique `CarrierID, InvoiceMonth`, `InvoiceNumber` | `ShipmentCount > 0`<br>`InvoiceAmount >= 0` |
| `PackageClaims` | Transaction | Customer claims. Lost claims are only on packages with no Delivered scan; Late claims only on packages delivered after promised_date. | PK `ClaimID`; unique `PackageID` | `ClaimType IN ('Late','Damaged','Lost')`<br>`ClaimStatus IN ('Approved','Rejected','Open')`<br>`ClaimAmount > 0` |
| `DeliveryRatings` | Transaction | Customer ratings left after delivery (about a third of delivered shipments). | PK `RatingID`; unique `ShipmentID` | `Rating BETWEEN 1 AND 5` |
| `ShipmentStatusHistory` | Transaction | Workflow history of shipments: Pending → Open → Closed. The latest row per shipment matches its current status. Open starts at the first InTransit scan; Closed at the last Delivered scan. | PK `StatusHistoryID`; unique `ShipmentID, ToStatus` | `ToStatus IN ('Pending','Open','Closed')`<br>`FromStatus IS NULL OR FromStatus IN ('Pending','Open')` |

- **Master tables** (`Customers`, `Carriers`, `Hubs`, `CustomerAddresses`, `Vehicles`, `Drivers`) change slowly. Most have no dates; the ones that do are reference data whose dates describe the thing itself (a hire date, an opening date, a validity window) or one-to-one detail tables of a master row (`1 ──── 1` above). In a warehouse they become **dimensions**.
- **Transaction tables** (`Shipments`, `ShipmentPackages`, `TrackingEvents`, `ShipmentDestinations`, `DeliveryAttempts`, `CarrierRates`, `CarrierInvoices`, `PackageClaims`, `DeliveryRatings`, `ShipmentStatusHistory`) have dates and grow every day. In a warehouse they become **facts**. `Shipments` is the main business event.
- **Load order** is parents first: `Customers` → `Carriers` → `Shipments` → `ShipmentPackages` → `TrackingEvents` → `Hubs` → `CustomerAddresses` → `ShipmentDestinations` → `Vehicles` → `Drivers` → `DeliveryAttempts` → `CarrierRates` → `CarrierInvoices` → `PackageClaims` → `DeliveryRatings` → `ShipmentStatusHistory`. Deletes go the other way, children first. You will see this rule again in every flow below.
- **Codes in the practice data:** `ShipmentCategory` A = standard, B = express, C = freight. Closed = delivered, Open = in transit, Pending = picked up, awaiting linehaul. Declared packages match the package rows.
- **Three levels:** shipment → packages → scans. Freight is on the shipment; weight is on the package; status is on the scan. Each measure must be summed at its own grain.
- **`TrackingEvents` is append-only history.** The current status is the **latest** scan per package (`ROW_NUMBER()`), not a count of scans. Counting scans as packages is a classic mistake.
- **`DeclaredPackages` vs actual packages:** the shipment says how many packages to expect; `ShipmentPackages` holds the real ones. Comparing them finds missing parcels.
- **A package with no scans** has not been picked up yet, or a scan is missing: report it.

### Source → target naming

The source scripts are SQL Server. The AWS platform runs Postgres, so AWS Control Tower translates the model: names become snake_case and types are mapped. Defaults, CHECKs, keys and foreign keys are carried over.

| Source (SQL Server) | Target (RDS Postgres) |
|---|---|
| `[retail_logistics].[Shipments]` | `retail_logistics.shipments` in database `retail_logistics_maple_main` |
| `ShipmentID int` | `shipment_id integer` |
| `ShipmentReference nvarchar(80)` | `shipment_reference varchar(80)` |
| `FreightCharge decimal(12,2)` | `freight_charge numeric(12,2)` |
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
 16 tables in schema   │ CSV · Parquet · JSON ·    │      │ analytics                        │      DuckDB SQL,
  retail_logistics     │ XML · zipped CSV          │      └──────┬───────────────────────────┘      dashboards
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

| Layer | Component | Maple & Main Distribution name | Why it exists |
|---|---|---|---|
| Source | SQL Server OLTP database | schema `retail_logistics` | Where the business writes data. Optimised for many small writes, not for reports. |
| Batch ingestion | S3 landing-zone bucket | `s3://retail-logistics-maple-main-landing-zone` | The drop zone for files exported from the source: one initial (full) load, then delta (incremental) batches. |
| Data lake zones | S3 zone buckets | `retail-logistics-maple-main-raw`, `-curated`, `-analytics` | The medallion layers (bronze/silver/gold): as received → cleaned and de-duplicated → report-ready. |
| Relational store | Amazon RDS for PostgreSQL | database `retail_logistics_maple_main` on instance `tinitiate-rds` | A full relational copy with all keys and FKs, for SQL reporting and joins. |
| Key-value store | Amazon DynamoDB | one table per source table, e.g. `retail-logistics-maple-main-shipments` | Fast lookups by key for apps. Each foreign key gets a global secondary index. |
| Document store | Amazon DocumentDB (MongoDB-compatible) | one collection per table, with a JSON-schema validator | Flexible JSON documents for apps; validators enforce types and allowed values. |
| Streaming log | Amazon MSK (Kafka) | topics `retail-logistics-maple-main.retail_logistics.<table>`, 3 partitions | Company-wide event backbone: many teams read the same changes; replayable for 7 days. |
| Queue | Amazon SQS | `retail-logistics-maple-main-changes` (Standard), `…-changes.fifo`, `…-landing-events`, each with a dead-letter queue | Work items that exactly one worker should process, e.g. "a new file arrived, load it". |
| Streaming log (AWS-native) | Kinesis Data Streams | `retail-logistics-maple-main-changes`, 2 shards | Same idea as Kafka with no brokers to manage; feeds Lambda / Firehose. |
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
| "Totals by month and region, joined across 16 tables" | RDS Postgres (SQL, joins) or the S3 analytics zone (Athena) |
| "Show shipment 1042 to the app in 5 ms" | DynamoDB (key lookup) |
| "Store the whole shipment with its child rows nested inside, as one JSON document" | DocumentDB |

---

## 5. How data moves from source to target

There are six flows. Learn them in this order.

### Flow 1 — Initial (full) load: source → S3 → RDS

```text
 source tables ──export──► s3://retail-logistics-maple-main-landing-zone/csv/small/initial/
                       ├── customers/part-00000.csv
                       ├── carriers/part-00000.csv
                       ├── shipments/part-00000.csv   (… part-00099 for Large)
                       ├── shipment_packages/part-00000.csv
                       ├── tracking_events/part-00000.csv
                       ├── hubs/part-00000.csv
                       ├── customer_addresses/part-00000.csv
                       ├── shipment_destinations/part-00000.csv
                       ├── vehicles/part-00000.csv
                       ├── drivers/part-00000.csv
                       ├── delivery_attempts/part-00000.csv
                       ├── carrier_rates/part-00000.csv
                       ├── carrier_invoices/part-00000.csv
                       ├── package_claims/part-00000.csv
                       ├── delivery_ratings/part-00000.csv
                       ├── shipment_status_history/part-00000.csv
                       └── _manifest.json   ← every file: table, row count, size
                                        │
                                        ▼  COPY, parent tables first
                  RDS retail_logistics_maple_main: customers → carriers → shipments → shipment_packages → tracking_events → hubs → customer_addresses → shipment_destinations → vehicles → drivers → delivery_attempts → carrier_rates → carrier_invoices → package_claims → delivery_ratings → shipment_status_history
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

A Maple & Main Distribution change event, when package 5531 is scanned as delivered (values are illustrative):

```json
{
  "op": "c",
  "before": null,
  "after": {
    "tracking_event_id": 40877,
    "package_id": 5531,
    "scan_reference": "SCN-40877",
    "event_status": "Delivered",
    "scan_time": "2024-03-07T16:45:00.000",
    "location_name": "Customer door"
  },
  "ts_ms": 1795926193710,
  "source": {
    "company": "retail-logistics-maple-main",
    "db": "retail_logistics_maple_main",
    "schema": "retail_logistics",
    "table": "tracking_events",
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
| Kafka (MSK) | topic `retail-logistics-maple-main.retail_logistics.tracking_events` (one per table) | message key = primary key `{"tracking_event_id":40877}` → same partition | Master tables (`customers`, `carriers`, `hubs`, `customer_addresses`, `vehicles`, `drivers`) are **compacted** topics (latest value per key); a delete is followed by a **tombstone** (null value). Transaction topics keep 7 days. |
| SQS FIFO | `retail-logistics-maple-main-changes.fifo` | `MessageGroupId = tracking_events:40877` | Each message processed by one worker, then deleted. 3 failures → dead-letter queue. |
| SQS Standard | `retail-logistics-maple-main-changes` | none (best effort) | At-least-once, may arrive out of order: sort by `seq`. |
| Kinesis | `retail-logistics-maple-main-changes` (one stream, 2 shards) | partition key `tracking_events:40877` → same shard | Plain log, no compaction. Consumers keep checkpoints (KCL: in DynamoDB). |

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
FROM read_parquet('s3://retail-logistics-maple-main-landing-zone/stream/parquet/shipments/*/*/*.parquet', hive_partitioning = true)
GROUP BY change_type;
```

### Flow 5 — Event-driven ingestion: S3 → SQS → loader

Every new file in the landing zone sends an S3 "object created" event to `retail-logistics-maple-main-landing-events`. A loader receives the message, loads the file named in it (bucket + key), then deletes the message. No polling, no schedule: **the file's arrival triggers the load**. If the loader fails 3 times, the message goes to the dead-letter queue for someone to inspect.

### Flow 6 — Through the lake zones: landing → raw → curated → analytics

AWS Control Tower fills the **landing** zone. Moving data through the other zones is the students' own job (Glue, Spark, Athena, DuckDB or Python):

| Step | From → to | What happens | Maple & Main Distribution example |
|---|---|---|---|
| Ingest | landing → raw | Copy as received, add load metadata (file name, load time). Never change the data. | `aws s3 cp s3://retail-logistics-maple-main-landing-zone/csv/ s3://retail-logistics-maple-main-raw/csv/ --recursive` |
| Clean & conform | raw → curated | Fix types, trim and standardise text, de-duplicate on `seq`, apply deltas (latest row per key, drop deleted keys), validate FKs. Store as Parquet. | latest scan per package; `shipment_reference = UPPER(TRIM(...))`; freight kept at shipment grain |
| Model | curated → analytics | Build report-ready tables: facts and dimensions (a **star schema**) and pre-aggregated summaries. | the star schema below |

```text
                      dim_date
                         │
 dim_customer ── fact_shipment ── dim_carrier             grain: one shipment (measure: freight_charge)
                         │
                 fact_package ── (current status, delivered_at, late flag)   grain: one package (measure: weight_kg)
                         │
                 fact_tracking_event ── dim_location     grain: one scan
```

---

## 6. How the reports work

There are two kinds of reports. Be ready to talk about both.

### 6a. Business reports (what managers read)

They run on the curated / analytics data (Athena, DuckDB) or on the RDS copy (SQL). The logic is the same. Examples in Postgres SQL on the RDS copy (`localhost:7001`, database `retail_logistics_maple_main`):

**1. Current status of every package (latest scan)**

```sql
WITH ranked AS (
  SELECT e.*, row_number() OVER (PARTITION BY e.package_id
                                 ORDER BY e.scan_time DESC, e.tracking_event_id DESC) AS rn
  FROM retail_logistics.tracking_events e)
SELECT p.tracking_number, p.promised_date,
       coalesce(r.event_status, 'No scans') AS current_status,
       r.scan_time, r.location_name
FROM retail_logistics.shipment_packages p
LEFT JOIN ranked r ON r.package_id = p.package_id AND r.rn = 1;
```

`ROW_NUMBER()` picks one latest scan per package; `LEFT JOIN` keeps packages with no scans at all.

**2. Late and overdue deliveries**

```sql
WITH delivered AS (
  SELECT package_id, min(scan_time) AS delivered_at
  FROM retail_logistics.tracking_events
  WHERE event_status = 'Delivered'
  GROUP BY package_id)
SELECT p.tracking_number, p.promised_date, d.delivered_at,
       CASE WHEN d.delivered_at IS NULL AND p.promised_date < current_date THEN 'Overdue'
            WHEN d.delivered_at IS NULL                                    THEN 'In transit'
            WHEN d.delivered_at::date > p.promised_date                     THEN 'Late'
            ELSE 'On time' END AS delivery_status
FROM retail_logistics.shipment_packages p
LEFT JOIN delivered d ON d.package_id = p.package_id;
```

**3. Freight per carrier (no multiplication)**

```sql
WITH pk AS (
  SELECT shipment_id, count(*) AS packages, sum(weight_kg) AS weight_kg
  FROM retail_logistics.shipment_packages GROUP BY shipment_id)
SELECT c.carrier_name, c.service_level,
       count(*)                       AS shipments,
       sum(s.freight_charge)          AS freight,
       sum(coalesce(pk.packages, 0))  AS packages,
       sum(coalesce(pk.weight_kg, 0)) AS weight_kg
FROM retail_logistics.shipments s
JOIN retail_logistics.carriers c ON c.carrier_id = s.carrier_id
LEFT JOIN pk ON pk.shipment_id = s.shipment_id
GROUP BY c.carrier_name, c.service_level
ORDER BY freight DESC;
```

Packages are aggregated per shipment **before** the join, so each freight charge is counted once, not once per package (or per scan).

**Other reports the business asks for**

| Report | Logic in one line |
|---|---|
| On-time delivery rate per carrier | share of packages with status On time, per carrier |
| Missing packages | `declared_packages` vs `count(*)` of packages per shipment |
| Packages with no scans | anti-join `shipment_packages` → `tracking_events` |
| Transit time | Delivered `scan_time` − PickedUp `scan_time` per package |
| Re-deliveries | shipments with a `parent_shipment_id` |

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
 Run report (page) ──POST /api/companies/retail-logistics-maple-main/stream/report──► control-tower-api
        │                                                    runs stream_report.report() in the background
        ▼
 1. Kafka:   boto3 "kafka" client → find cluster tinitiate-msk → get bootstrap brokers
             confluent-kafka consumer → assign every partition of every retail-logistics-maple-main.* topic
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
python clients/stream_report.py retail-logistics-maple-main --show 3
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
| **PII, GDPR / CCPA** (real world) | Customer names and delivery locations leak | Mask customer data in analytics, least-privilege IAM, encrypt at rest and in transit, and limit how long location history is kept. |

---

## 8. Interview kit

> **Be honest about where you did this.** Say it was a hands-on project on a simulated AWS environment during your training. Interviewers respect that, and the depth below is what they are actually testing.

### The 60-second pitch

> "I worked on a data platform for a retailer's distribution division. The source tracked customers, carriers, shipments, packages and an append-only stream of package scans. Batch: a full load and daily deltas land in an S3 landing zone and load into RDS Postgres parent-first, one transaction per batch. Real time: every scan and status change is published as a CDC event to Kafka on MSK, SQS and Kinesis, keyed by primary key so a package's scans stay in order, and archived to S3 by date and hour. Reports give each package's current status from its latest scan, late and overdue deliveries against the promised date, and freight per carrier computed at the shipment grain so it is never multiplied by packages or scans."

### The 2-minute deep dive (whiteboard order)

1. **Business:** what Maple & Main Distribution does; the flow of the business; who reads the reports.
2. **Model:** draw the 16 tables; say the grain of `Shipments`; masters vs transactions.
3. **Batch flow:** source → S3 landing (initial + deltas, manifest) → RDS (COPY, parent-first, one transaction per batch).
4. **Streaming flow:** CDC events → Kafka / SQS / Kinesis → archive to S3 (`date=`/`hour=`).
5. **Lake zones:** landing → raw → curated (dedupe, apply deltas) → analytics (star schema).
6. **Reports:** one business report (report 1 above), one pipeline report (stream report, reconciliation).
7. **Reliability:** at-least-once + dedupe on `seq`, ordering by key, DLQ, idempotent reloads.

### Questions you will be asked, with model answers

**Q: How do you get the current status of a package?**
Rank its scans by time with `ROW_NUMBER()` partitioned by package, newest first, and keep rank 1. Counting or joining all scans would multiply packages.

**Q: Why does the grain matter for freight?**
Freight is per shipment, weight per package and status per scan. Joining shipments to packages or scans before summing freight repeats the charge, so aggregate the lower level first.

**Q: What does streaming add here?**
Customer service and "where is my parcel" pages see scans within seconds, and alerts can fire when a package misses its promised date.

**Q: What is the grain of your main fact table?**
One row per one shipment for one customer with one carrier. ShipmentPackages is a separate fact at the grain of one physical package.

**Q: How did you handle incremental loads?**
Each delta file carries `change_type`, `change_ts` and `batch_id`. We apply a batch in one transaction: inserts parent-first, updates by primary key keeping the last one, deletes child-first. Batches are applied in order and recorded, so re-running is safe.

**Q: Why load parents first and delete children first?**
Because of foreign keys. `ShipmentPackages`, `ShipmentDestinations`, `DeliveryRatings`, `ShipmentStatusHistory` needs its `Shipments` row to exist, and `Shipments` needs its master rows. Deleting in the other direction would leave orphans or be rejected.

**Q: What is CDC and why use it instead of daily files?**
Change data capture publishes each insert, update and delete as an event, usually by reading the database log, so other systems get changes in seconds without querying the source. Files are still useful for history and reprocessing.

**Q: Kafka vs Kinesis vs SQS: which would you pick?**
Kafka (MSK) when many teams need the same events and replay matters. Kinesis for an AWS-native log with no brokers, feeding Lambda or Firehose. SQS when each message is a job for exactly one worker, like "load this file". Kafka and Kinesis are logs (reading doesn't delete); SQS is a queue (the consumer deletes).

**Q: How do you keep events for the same row in order?**
The message key is the primary key. Kafka sends the same key to the same partition, Kinesis the same partition key (`tracking_events:40877`) to the same shard, and SQS FIFO keeps one message group in order. Order is guaranteed per key, not globally.

**Q: How do you handle duplicates?**
All three services deliver at least once. Every event has a sequence number (`source.seq`); the curated layer keeps the latest version per primary key, which makes reprocessing idempotent.

**Q: What happens when a consumer keeps failing on one message?**
On SQS, after 3 receives without a delete the message moves to the dead-letter queue, so the rest keeps flowing; fix the bug and redrive. On Kafka the consumer decides: retry, skip, or write to an error topic.

**Q: What are compacted topics and tombstones?**
A compacted topic keeps only the latest value per key; we used it for master tables like `customers`, `carriers`. A tombstone is a message with a null value, sent after a delete, which tells compaction to remove the key.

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
| Source tables | 16 (6 master, 10 transaction) |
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
