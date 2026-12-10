# Maple & Main Supply Chain: domain, architecture and data flow

[Maple & Main Supply Chain home](index.html) · [Table definitions](sql/questions/DOMAIN_GUIDE.md) · [Full data dictionary](lakehouse/README.md) · [Lakehouse project](lakehouse/PROJECT.md) · [AWS Control Tower](control-tower.html)

This guide is the story behind the Maple & Main Supply Chain data. Read it once from top to bottom, then do the hands-on checklist at the end. After that you should be able to answer the interview request *"Walk me through a project you worked on"* with confidence: the business, the data model, the architecture, how data moves from source to target, and how the reports are produced.

**Contents**

1. [The business in one page](#1-the-business-in-one-page)
2. [Retail Supply Chain words you must know](#2-retail-supply-chain-words-you-must-know)
3. [The data model](#3-the-data-model)
4. [The architecture](#4-the-architecture)
5. [How data moves from source to target](#5-how-data-moves-from-source-to-target)
6. [How the reports work](#6-how-the-reports-work)
7. [Data quality and reliability](#7-data-quality-and-reliability)
8. [Interview kit](#8-interview-kit)
9. [Hands-on checklist](#9-hands-on-checklist)

---

## 1. The business in one page

**Maple & Main Supply Chain** is the division of a fictional retailer that buys and makes products and moves stock through warehouses. "Bought" products come from outside suppliers; "Made" products are produced in the company's own Private Label plant from a recipe (bill of materials). Every receipt and dispatch is a stock movement. The business must reconcile production, material usage, receipts, dispatches and stock balances.

### The flow of the business

1. **Plan.** Products (Bought or Made), materials, suppliers and warehouses are the master data. `BillOfMaterials` is the recipe: how much of each material one Made unit needs.
2. **Make.** A production order runs in the plant for a Made product: a row in `ProductionOrders` (Planned → InProgress → Completed). Actual consumption is recorded in `MaterialUsage`.
3. **Buy / receive.** Stock comes in from a supplier or from production: a `StockMovements` row with `Direction = 'IN'`.
4. **Dispatch.** Stock goes out to stores: a `StockMovements` row with `Direction = 'OUT'`.
5. **Balance.** `StockBalances` holds the opening quantity, quantity on hand and reorder level per warehouse and product.
6. **Report.** Planning, production and finance reconcile and act.

### Who uses the data

| Team | What they ask | Tables they need |
|---|---|---|
| Inventory planning | Products below reorder level per warehouse; on-hand vs movements | StockBalances, StockMovements |
| Production | Planned vs actual material usage; production lead time | ProductionOrders, MaterialUsage, BillOfMaterials |
| Procurement | Receipts and value per supplier; supplier lead times | StockMovements, Suppliers |
| Warehouse operations | Movements in and out per warehouse per day | StockMovements, Warehouses |
| Finance | Inventory value and production cost | StockBalances, Products, ProductionOrders |

### The core business problems this project solves

1. **One trusted copy of stock and production data** across warehouses and the plant.
2. **Fresh data:** movements reach planners in seconds, so reorders are triggered on time.
3. **Reconciled stock:** opening stock + receipts − dispatches = on hand, and actual material use vs the recipe.

> The data is synthetic (fictional companies and people). In a real company this data would be protected (SOX (inventory valuation), supplier confidentiality); see [section 7](#7-data-quality-and-reliability).

---

## 2. Retail Supply Chain words you must know

Interviewers in this industry use these words. Our tables use some of them directly; the others are real-world context you should recognise.

| Term | Meaning | In Maple & Main Supply Chain |
|---|---|---|
| ERP / WMS / MRP | Business system / warehouse management system / material requirements planning. The usual sources. | Our source database |
| Buy vs make | Bought from a supplier or produced in-house. | `Products.Sourcing` (Bought, Made) |
| Bill of materials (BOM) | The recipe: materials and quantities per unit produced. | `BillOfMaterials` |
| Production / work order | One factory run producing a product. | `ProductionOrders` |
| Material usage / consumption | What was actually used, vs the BOM plan; the difference is variance. | `MaterialUsage` |
| Stock movement | A receipt (IN) or issue/dispatch (OUT) of stock. | `StockMovements.Direction` |
| On hand / opening stock | Units in the warehouse now / at the start of the period. | `StockBalances` |
| Reorder level (reorder point) | When on hand falls to it, order more. | `ReorderLevel` |
| Lead time | Days from ordering to receiving. | `Suppliers.LeadTimeDays` |
| Safety stock | Extra stock kept against uncertainty. | Know the name |
| Inventory valuation | On hand × unit cost (FIFO, weighted average, standard). | Finance report |

---

## 3. The data model

The source is a normalised **OLTP** (transaction processing) database: 18 tables in the `retail_supply_chain` schema of SQL Server, 2,775 rows in the sample data. This is the whole source system, the way a real retail supply chain company has it. The SQL course questions use 9 of these tables (marked ★ below: `Warehouses`, `Suppliers`, `Products`, `Materials`, `BillOfMaterials`, `ProductionOrders`, `MaterialUsage`, `StockMovements`, `StockBalances`); the other 9 are the systems around them (people, reference data, details, history). Every target (S3, RDS, DynamoDB, DocumentDB, the streams) gets all 18.

The scripts: [`sql/full/schema_solution.sql`](sql/full/schema_solution.sql) creates every table and [`sql/full/data_setup.sql`](sql/full/data_setup.sql) loads the rows, in SQL Server. The same data as CSV, JSON and Parquet, with a column dictionary and a Databricks project, is in the [lakehouse folder](lakehouse/README.md).

```text
Products                    1 ──< many  BillOfMaterials             via ProductID
Materials                   1 ──< many  BillOfMaterials             via MaterialID
Products                    1 ──< many  ProductionOrders            via ProductID
Warehouses                  1 ──< many  ProductionOrders            via WarehouseID
ProductionOrders            1 ──< many  MaterialUsage               via ProductionOrderID
Materials                   1 ──< many  MaterialUsage               via MaterialID
Warehouses                  1 ──< many  StockMovements              via WarehouseID
StockMovements              1 ──< many  StockMovements              via ParentMovementID   (self-reference: links to an earlier row)
Products                    1 ──< many  StockMovements              via ProductID
Suppliers                   1 ──< many  StockMovements              via SupplierID
ProductionOrders            1 ──< many  StockMovements              via ProductionOrderID
Warehouses                  1 ──< many  StockBalances               via WarehouseID
Products                    1 ──< many  StockBalances               via ProductID
Warehouses                  1 ──< many  Employees                   via WarehouseID
Employees                   1 ──< many  Employees                   via ManagerEmployeeID   (self-reference: links to an earlier row)
Suppliers                   1 ──< many  PurchaseOrders              via SupplierID
Warehouses                  1 ──< many  PurchaseOrders              via WarehouseID
PurchaseOrders              1 ──< many  PurchaseOrderLines          via PurchaseOrderID
Products                    1 ──< many  PurchaseOrderLines          via ProductID
StockMovements              1 ──< many  PurchaseOrderLines          via ReceiptMovementID
PurchaseOrders              1 ──< many  QualityInspections          via PurchaseOrderID
Employees                   1 ──< many  QualityInspections          via InspectorEmployeeID
Suppliers                   1 ──< many  SupplierProducts            via SupplierID
Products                    1 ──< many  SupplierProducts            via ProductID
StockMovements              1 ──── 1    DispatchDestinations        via MovementID
Stores                      1 ──< many  DispatchDestinations        via StoreID
Warehouses                  1 ──< many  CycleCounts                 via WarehouseID
Products                    1 ──< many  CycleCounts                 via ProductID
Employees                   1 ──< many  CycleCounts                 via CountedByEmployeeID
StockMovements              1 ──< many  StockMovementStatusHistory  via MovementID
```

Read each line as "one parent row has many child rows" (`1 ──── 1`: exactly one, a detail table that shares the parent's key). Every foreign key uses NO ACTION: a parent can't be deleted while children point to it.

### The tables and their grain

**Grain** means "one row = one what?". Always say the grain when you describe a table in an interview.

| Table | Kind | Grain (one row is…) | Keys | Rules (CHECK) |
|---|---|---|---|---|
| `Warehouses` ★ | Master | one warehouse | PK `WarehouseID`; unique `WarehouseCode` | — |
| `Suppliers` ★ | Master | one supplier (one of them is the in-house Private Label plant) | PK `SupplierID`; unique `SupplierCode` | `LeadTimeDays >= 0` |
| `Products` ★ | Master | one product | PK `ProductID`; unique `SKU` | `UnitCost > 0`<br>`Sourcing IN ('Bought','Made')` |
| `Materials` ★ | Master | one raw material | PK `MaterialID`; unique `MaterialCode` | `UnitCost > 0` |
| `BillOfMaterials` ★ | Master | one material in the recipe of one Made product | PK `BOMID`; unique `ProductID, MaterialID` | `QuantityPerUnit > 0` |
| `ProductionOrders` ★ | Transaction | one production run of one product | PK `ProductionOrderID`; unique `ProductionReference` | `ProductionStatus IN ('Planned','InProgress','Completed')`<br>`PlannedUnits > 0`<br>`PlannedCost >= 0`<br>`CompletedDate IS NULL OR CompletedDate >= StartDate` |
| `MaterialUsage` ★ | Transaction | one material used on one production order | PK `UsageID`; unique `ProductionOrderID, MaterialID` | `QuantityUsed > 0` |
| `StockMovements` ★ | Transaction | one receipt or dispatch of one product at one warehouse | PK `MovementID`; unique `MovementReference` | `MovementCategory IN ('A','B','C')`<br>`Status IN ('Open','Closed','Pending')`<br>`MovementValue >= 0`<br>`MovedUnits > 0`<br>`ParentMovementID IS NULL OR ParentMovementID <> MovementID`<br>`Direction IN ('IN','OUT')` |
| `StockBalances` ★ | Master | one product in one warehouse | PK `BalanceID`; unique `WarehouseID, ProductID` | `OpeningQuantity >= 0`<br>`QuantityOnHand >= 0`<br>`ReorderLevel >= 0` |
| `Employees` | Master | Staff. Each warehouse has one Warehouse Manager (manager_employee_id NULL) and the rest report to them. | PK `EmployeeID`; unique `Email` | `EmploymentStatus IN ('Active','OnLeave','Terminated')`<br>`TerminationDate IS NULL OR TerminationDate >= HireDate`<br>`ManagerEmployeeID IS NULL OR ManagerEmployeeID <> EmployeeID` |
| `PurchaseOrders` | Transaction | Purchase orders to outside suppliers (never the company plant, supplier 50). expected_date = order_date + supplier lead_time_days. Received POs match a Closed supplier receipt. | PK `PurchaseOrderID`; unique `PoNumber` | `PoStatus IN ('Confirmed','Shipped','Received')`<br>`ExpectedDate >= OrderDate` |
| `PurchaseOrderLines` | Transaction | PO lines. receipt_movement_id links a line to the stock movement that received it; December 2024 POs are still open and have no receipt. | PK `PoLineID`; unique `PurchaseOrderID, ProductID` | `OrderedUnits > 0`<br>`ReceivedUnits >= 0`<br>`ReceivedUnits <= OrderedUnits`<br>`UnitCost > 0` |
| `QualityInspections` | Transaction | Goods-in inspection of each received PO by staff at the receiving warehouse. | PK `InspectionID`; unique `PurchaseOrderID` | `SampleSize > 0`<br>`DefectsFound >= 0`<br>`DefectsFound <= SampleSize`<br>`InspectionResult IN ('Accepted','AcceptedWithDefects')` |
| `SupplierProducts` | Master | Approved supplier catalogue: which outside supplier sells which Bought product, and at what contract cost. | PK `SupplierProductID`; unique `SupplierID, ProductID`, `SupplierSku` | `ContractUnitCost > 0`<br>`MinOrderUnits > 0` |
| `Stores` | Master | Maple & Main stores supplied by the warehouses. | PK `StoreID`; unique `StoreCode` | — |
| `DispatchDestinations` | Transaction | Destination store of every dispatch movement (category B), always in the warehouse region. | PK `MovementID` | — |
| `CycleCounts` | Transaction | January 2025 physical counts. system_quantity = stock_balances.quantity_on_hand; variance = counted_quantity − system_quantity. | PK `CycleCountID`; unique `WarehouseID, ProductID` | `SystemQuantity >= 0`<br>`CountedQuantity >= 0` |
| `StockMovementStatusHistory` | Transaction | Workflow history of stock movements: Pending → Open → Closed. The latest row per stock movement matches its current status. Only Closed movements affect balances. | PK `StatusHistoryID`; unique `MovementID, ToStatus` | `ToStatus IN ('Pending','Open','Closed')`<br>`FromStatus IS NULL OR FromStatus IN ('Pending','Open')` |

- **Master tables** (`Warehouses`, `Suppliers`, `Products`, `Materials`, `BillOfMaterials`, `StockBalances`, `Employees`, `SupplierProducts`, `Stores`) change slowly. Most have no dates; the ones that do are reference data whose dates describe the thing itself (a hire date, an opening date, a validity window) or one-to-one detail tables of a master row (`1 ──── 1` above). In a warehouse they become **dimensions**.
- **Transaction tables** (`ProductionOrders`, `MaterialUsage`, `StockMovements`, `PurchaseOrders`, `PurchaseOrderLines`, `QualityInspections`, `DispatchDestinations`, `CycleCounts`, `StockMovementStatusHistory`) have dates and grow every day. In a warehouse they become **facts**. `StockMovements` is the main business event.
- **Load order** is parents first: `Warehouses` → `Suppliers` → `Products` → `Materials` → `BillOfMaterials` → `ProductionOrders` → `MaterialUsage` → `StockMovements` → `StockBalances` → `Employees` → `PurchaseOrders` → `PurchaseOrderLines` → `QualityInspections` → `SupplierProducts` → `Stores` → `DispatchDestinations` → `CycleCounts` → `StockMovementStatusHistory`. Deletes go the other way, children first. You will see this rule again in every flow below.
- **Codes in the practice data:** `MovementCategory` A = receipt, B = dispatch, C = return. **Only Closed movements affect balances.** Products 1–50 are Bought; 51–100 are Made in the Private Label plant (supplier 50 in the practice data).
- **Nine tables, the richest model of the nine companies.** Master: warehouses, suppliers, products, materials, the BOM recipe and stock balances (no dates). Transaction: production orders, material usage and stock movements.
- **`StockBalances` is not updated automatically.** No trigger changes it when a movement is added, so after new movements it drifts from opening + IN − OUT. The reconciliation report (report 1) finds that; a real system would update balances in the same transaction or rebuild them in the curated zone.
- **Signed quantities:** `MovedUnits` is always positive; `Direction` says IN or OUT. Convert to +/− before summing, and count only Closed movements.
- **Planned vs actual:** planned material = `PlannedUnits × QuantityPerUnit` from the BOM; actual = `MaterialUsage.QuantityUsed`.

### Source → target naming

The source scripts are SQL Server. The AWS platform runs Postgres, so AWS Control Tower translates the model: names become snake_case and types are mapped. Defaults, CHECKs, keys and foreign keys are carried over.

| Source (SQL Server) | Target (RDS Postgres) |
|---|---|
| `[retail_supply_chain].[StockMovements]` | `retail_supply_chain.stock_movements` in database `retail_supply_chain_maple_main` |
| `MovementID int` | `movement_id integer` |
| `MovementReference nvarchar(80)` | `movement_reference varchar(80)` |
| `MovementValue decimal(12,2)` | `movement_value numeric(12,2)` |
| `MovedAt datetime2(3)` | `moved_at timestamp(3)` |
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
  retail_supply_chain  │ XML · zipped CSV          │      └──────┬───────────────────────────┘      dashboards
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

| Layer | Component | Maple & Main Supply Chain name | Why it exists |
|---|---|---|---|
| Source | SQL Server OLTP database | schema `retail_supply_chain` | Where the business writes data. Optimised for many small writes, not for reports. |
| Batch ingestion | S3 landing-zone bucket | `s3://retail-supply-chain-maple-main-landing-zone` | The drop zone for files exported from the source: one initial (full) load, then delta (incremental) batches. |
| Data lake zones | S3 zone buckets | `retail-supply-chain-maple-main-raw`, `-curated`, `-analytics` | The medallion layers (bronze/silver/gold): as received → cleaned and de-duplicated → report-ready. |
| Relational store | Amazon RDS for PostgreSQL | database `retail_supply_chain_maple_main` on instance `tinitiate-rds` | A full relational copy with all keys and FKs, for SQL reporting and joins. |
| Key-value store | Amazon DynamoDB | one table per source table, e.g. `retail-supply-chain-maple-main-stock-movements` | Fast lookups by key for apps. Each foreign key gets a global secondary index. |
| Document store | Amazon DocumentDB (MongoDB-compatible) | one collection per table, with a JSON-schema validator | Flexible JSON documents for apps; validators enforce types and allowed values. |
| Streaming log | Amazon MSK (Kafka) | topics `retail-supply-chain-maple-main.retail_supply_chain.<table>`, 3 partitions | Company-wide event backbone: many teams read the same changes; replayable for 7 days. |
| Queue | Amazon SQS | `retail-supply-chain-maple-main-changes` (Standard), `…-changes.fifo`, `…-landing-events`, each with a dead-letter queue | Work items that exactly one worker should process, e.g. "a new file arrived, load it". |
| Streaming log (AWS-native) | Kinesis Data Streams | `retail-supply-chain-maple-main-changes`, 2 shards | Same idea as Kafka with no brokers to manage; feeds Lambda / Firehose. |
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
| "Show stock movement 9310 to the app in 5 ms" | DynamoDB (key lookup) |
| "Store the whole stock movement with its child rows nested inside, as one JSON document" | DocumentDB |

---

## 5. How data moves from source to target

There are six flows. Learn them in this order.

### Flow 1 — Initial (full) load: source → S3 → RDS

```text
 source tables ──export──► s3://retail-supply-chain-maple-main-landing-zone/csv/small/initial/
                       ├── warehouses/part-00000.csv
                       ├── suppliers/part-00000.csv
                       ├── products/part-00000.csv
                       ├── materials/part-00000.csv
                       ├── bill_of_materials/part-00000.csv
                       ├── production_orders/part-00000.csv
                       ├── material_usage/part-00000.csv
                       ├── stock_movements/part-00000.csv   (… part-00099 for Large)
                       ├── stock_balances/part-00000.csv
                       ├── employees/part-00000.csv
                       ├── purchase_orders/part-00000.csv
                       ├── purchase_order_lines/part-00000.csv
                       ├── quality_inspections/part-00000.csv
                       ├── supplier_products/part-00000.csv
                       ├── stores/part-00000.csv
                       ├── dispatch_destinations/part-00000.csv
                       ├── cycle_counts/part-00000.csv
                       ├── stock_movement_status_history/part-00000.csv
                       └── _manifest.json   ← every file: table, row count, size
                                        │
                                        ▼  COPY, parent tables first
                  RDS retail_supply_chain_maple_main: warehouses → suppliers → products → materials → bill_of_materials → production_orders → material_usage → stock_movements → stock_balances → employees → purchase_orders → purchase_order_lines → quality_inspections → supplier_products → stores → dispatch_destinations → cycle_counts → stock_movement_status_history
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

A batch is about **70% inserts** (new `StockMovements` rows with their child rows, and a few new master rows), **20% updates** (a status moves on, an amount is corrected) and **10% deletes** (a cancelled `StockMovements` row is removed together with its child rows). Every table gets at least one insert, update and delete in every batch.

Applying a batch to the target, in **one transaction**:

1. Insert the `INSERT` rows, **parent tables first**.
2. Replace the `UPDATE` rows by primary key (the last update per row wins).
3. Delete the `DELETE` rows, **child tables first**.

If anything fails, the transaction rolls back and the batch can be run again: the load is **idempotent**. Batches are applied **in order**; the loader records which batches it has applied so it never applies one twice. The same logic is in [`rds_load_from_s3.py`](https://github.com/jaykumsi/enterprise-appliance/blob/main/enterprise-appliance-docker/clients/rds_load_from_s3.py), which you can download from the RDS card and read.

### Flow 3 — Real-time change data capture (CDC): source → Kafka / SQS / Kinesis

Instead of waiting for tomorrow's file, every change is published as soon as it happens, as a **change event**. In a real company a CDC tool (Debezium, AWS DMS) reads the database's transaction log; here the **Real-time change stream** card produces the events.

A Maple & Main Supply Chain change event, when 300 units of product 14 are dispatched from warehouse 2 (values are illustrative):

```json
{
  "op": "c",
  "before": null,
  "after": {
    "movement_id": 9310,
    "warehouse_id": 2,
    "movement_reference": "Echo-9310",
    "movement_category": "B",
    "status": "Open",
    "movement_value": 4500.0,
    "moved_units": 300,
    "movement_date": "2024-03-07",
    "parent_movement_id": null,
    "product_id": 14,
    "supplier_id": null,
    "direction": "OUT",
    "production_order_id": null
  },
  "ts_ms": 1795926193710,
  "source": {
    "company": "retail-supply-chain-maple-main",
    "db": "retail_supply_chain_maple_main",
    "schema": "retail_supply_chain",
    "table": "stock_movements",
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
| Kafka (MSK) | topic `retail-supply-chain-maple-main.retail_supply_chain.stock_movements` (one per table) | message key = primary key `{"movement_id":9310}` → same partition | Master tables (`warehouses`, `suppliers`, `products`, `materials`, `bill_of_materials`, `stock_balances`, `employees`, `supplier_products`, `stores`) are **compacted** topics (latest value per key); a delete is followed by a **tombstone** (null value). Transaction topics keep 7 days. |
| SQS FIFO | `retail-supply-chain-maple-main-changes.fifo` | `MessageGroupId = stock_movements:9310` | Each message processed by one worker, then deleted. 3 failures → dead-letter queue. |
| SQS Standard | `retail-supply-chain-maple-main-changes` | none (best effort) | At-least-once, may arrive out of order: sort by `seq`. |
| Kinesis | `retail-supply-chain-maple-main-changes` (one stream, 2 shards) | partition key `stock_movements:9310` → same shard | Plain log, no compaction. Consumers keep checkpoints (KCL: in DynamoDB). |

**Safe order inside each micro-batch:** inserts parent-first, then updates, then deletes child-first. A consumer that applies events in the order received never breaks a foreign key.

### Flow 4 — Stream → data lake (archive to S3)

Kafka, SQS and Kinesis are not long-term storage. To keep history for analytics, events are written to S3 as files, partitioned by table, date and hour:

```text
 Kafka   ─ Kafka Connect S3 sink style ─► stream/<format>/stock_movements/date=2024-03-07/hour=14/stock_movements+<partition>+<offset>.parquet
 SQS     ─ SQS-triggered Lambda style  ─► sqs/<queue>/<format>/stock_movements/date=…/hour=…/…
 Kinesis ─ Amazon Data Firehose style  ─► kinesis/<format>/stock_movements/date=…/hour=…/…
```

- **Commit after write.** The archiver saves its position (Kafka offset, Kinesis checkpoint, SQS delete) only **after** the file is safely in S3. If it crashes, it redoes the work: **at-least-once**, never lost. Duplicates are removed later using `seq`.
- **Logs vs queue:** Kafka and Kinesis keep the messages, so you can delete the archive and rebuild it. Archiving SQS **empties the queue**.
- `date=`/`hour=` folders are **Hive-style partitions**: Athena, Spark and DuckDB turn them into columns, so a query for one day reads only that day's files.

```sql
-- DuckDB, straight from Floci's S3 (see the Docker README for the SET lines)
SELECT change_type, count(*)
FROM read_parquet('s3://retail-supply-chain-maple-main-landing-zone/stream/parquet/stock_movements/*/*/*.parquet', hive_partitioning = true)
GROUP BY change_type;
```

### Flow 5 — Event-driven ingestion: S3 → SQS → loader

Every new file in the landing zone sends an S3 "object created" event to `retail-supply-chain-maple-main-landing-events`. A loader receives the message, loads the file named in it (bucket + key), then deletes the message. No polling, no schedule: **the file's arrival triggers the load**. If the loader fails 3 times, the message goes to the dead-letter queue for someone to inspect.

### Flow 6 — Through the lake zones: landing → raw → curated → analytics

AWS Control Tower fills the **landing** zone. Moving data through the other zones is the students' own job (Glue, Spark, Athena, DuckDB or Python):

| Step | From → to | What happens | Maple & Main Supply Chain example |
|---|---|---|---|
| Ingest | landing → raw | Copy as received, add load metadata (file name, load time). Never change the data. | `aws s3 cp s3://retail-supply-chain-maple-main-landing-zone/csv/ s3://retail-supply-chain-maple-main-raw/csv/ --recursive` |
| Clean & conform | raw → curated | Fix types, trim and standardise text, de-duplicate on `seq`, apply deltas (latest row per key, drop deleted keys), validate FKs. Store as Parquet. | signed units (`IN` = +, `OUT` = −); one current row per key; balances rebuilt from movements |
| Model | curated → analytics | Build report-ready tables: facts and dimensions (a **star schema**) and pre-aggregated summaries. | the star schema below |

```text
                         dim_date
                            │
 dim_warehouse ── fact_stock_movement ── dim_product ── dim_supplier     grain: one movement (signed units)
        │                                     │
 fact_stock_balance (daily snapshot)    fact_production ── fact_material_usage ── dim_material
                                         grain: one run     grain: one material per run
```

---

## 6. How the reports work

There are two kinds of reports. Be ready to talk about both.

### 6a. Business reports (what managers read)

They run on the curated / analytics data (Athena, DuckDB) or on the RDS copy (SQL). The logic is the same. Examples in Postgres SQL on the RDS copy (`localhost:7001`, database `retail_supply_chain_maple_main`):

**1. Stock reconciliation: opening + IN − OUT = on hand?**

```sql
WITH net AS (
  SELECT warehouse_id, product_id,
         sum(CASE direction WHEN 'IN' THEN moved_units ELSE -moved_units END) AS net_units
  FROM retail_supply_chain.stock_movements
  WHERE status = 'Closed'                -- only Closed movements affect balances
  GROUP BY warehouse_id, product_id)
SELECT b.warehouse_id, b.product_id, b.opening_quantity,
       coalesce(n.net_units, 0) AS net_movements, b.quantity_on_hand,
       b.opening_quantity + coalesce(n.net_units, 0) - b.quantity_on_hand AS difference
FROM retail_supply_chain.stock_balances b
LEFT JOIN net n ON n.warehouse_id = b.warehouse_id AND n.product_id = b.product_id
WHERE b.opening_quantity + coalesce(n.net_units, 0) <> b.quantity_on_hand;
```

Only Closed movements count. On the practice data this returns no rows. After delta batches or the stream add or close movements, rows appear, because nothing updates the balances: that is the point of the report.

**2. Material variance: recipe vs actual**

```sql
WITH plan AS (
  SELECT po.production_order_id, bom.material_id,
         po.planned_units * bom.quantity_per_unit AS planned_qty
  FROM retail_supply_chain.production_orders po
  JOIN retail_supply_chain.bill_of_materials bom ON bom.product_id = po.product_id),
used AS (
  SELECT production_order_id, material_id, sum(quantity_used) AS used_qty
  FROM retail_supply_chain.material_usage GROUP BY production_order_id, material_id)
SELECT coalesce(p.production_order_id, u.production_order_id) AS production_order_id,
       coalesce(p.material_id, u.material_id)                 AS material_id,
       p.planned_qty, u.used_qty,
       coalesce(u.used_qty, 0) - coalesce(p.planned_qty, 0)   AS variance
FROM plan p
FULL JOIN used u ON u.production_order_id = p.production_order_id AND u.material_id = p.material_id;
```

`FULL JOIN` shows both planned materials that were never used and materials used that are not in the recipe.

**3. Products at or below the reorder level**

```sql
SELECT w.warehouse_code, p.sku, p.sourcing, b.quantity_on_hand, b.reorder_level
FROM retail_supply_chain.stock_balances b
JOIN retail_supply_chain.warehouses w ON w.warehouse_id = b.warehouse_id
JOIN retail_supply_chain.products   p ON p.product_id   = b.product_id
WHERE b.quantity_on_hand <= b.reorder_level
ORDER BY w.warehouse_code, p.sku;
```

**Other reports the business asks for**

| Report | Logic in one line |
|---|---|
| Production lead time | `completed_date - start_date` per product |
| Receipts per supplier | IN movements with a `supplier_id`, value and units per month |
| Inventory value | `quantity_on_hand * unit_cost` per warehouse |
| Made vs bought | movements and value by `products.sourcing` |
| Open production orders | `production_status <> 'Completed'` |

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
 Run report (page) ──POST /api/companies/retail-supply-chain-maple-main/stream/report──► control-tower-api
        │                                                    runs stream_report.report() in the background
        ▼
 1. Kafka:   boto3 "kafka" client → find cluster tinitiate-msk → get bootstrap brokers
             confluent-kafka consumer → assign every partition of every retail-supply-chain-maple-main.* topic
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
python clients/stream_report.py retail-supply-chain-maple-main --show 3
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
| **SOX (inventory valuation), supplier confidentiality** (real world) | Inventory value can't be traced to movements; supplier prices leak | Reconcile balances to movements after every load, keep raw files and change events as the audit trail, least-privilege IAM, encrypt at rest and in transit. |

---

## 8. Interview kit

> **Be honest about where you did this.** Say it was a hands-on project on a simulated AWS environment during your training. Interviewers respect that, and the depth below is what they are actually testing.

### The 60-second pitch

> "I worked on a data platform for a retailer's supply-chain division: buying products, making private-label products from a bill of materials, and moving stock through warehouses. The source had nine tables, from suppliers and materials to production orders, material usage, stock movements and balances. Batch: a full load and daily deltas land in an S3 landing zone and load into RDS Postgres parent-first, one transaction per batch. Real time: every stock movement is published as a CDC event to Kafka on MSK, SQS and Kinesis and archived to S3 by date and hour. The key reports reconcile opening stock plus receipts minus dispatches against on-hand balances, compare actual material usage with the recipe, and flag products at the reorder level."

### The 2-minute deep dive (whiteboard order)

1. **Business:** what Maple & Main Supply Chain does; the flow of the business; who reads the reports.
2. **Model:** draw the 18 tables; say the grain of `StockMovements`; masters vs transactions.
3. **Batch flow:** source → S3 landing (initial + deltas, manifest) → RDS (COPY, parent-first, one transaction per batch).
4. **Streaming flow:** CDC events → Kafka / SQS / Kinesis → archive to S3 (`date=`/`hour=`).
5. **Lake zones:** landing → raw → curated (dedupe, apply deltas) → analytics (star schema).
6. **Reports:** one business report (report 1 above), one pipeline report (stream report, reconciliation).
7. **Reliability:** at-least-once + dedupe on `seq`, ordering by key, DLQ, idempotent reloads.

### Questions you will be asked, with model answers

**Q: How do you reconcile stock?**
Sum signed movements (IN positive, OUT negative) per warehouse and product, add the opening quantity, and compare with quantity on hand. Any difference is investigated.

**Q: How do you compare planned and actual material usage?**
Planned quantity = planned units × quantity per unit from the BOM; actual = material usage. A FULL JOIN on production order and material shows variances, unplanned materials and unused ones.

**Q: The balance table isn't updated by movements. How would you fix that in the platform?**
Either update balances in the same source transaction, or treat balances as derived: rebuild them in the curated zone from opening stock and the movement stream, so they can never drift.

**Q: What is the grain of your main fact table?**
One row per one receipt or dispatch of one product at one warehouse.

**Q: How did you handle incremental loads?**
Each delta file carries `change_type`, `change_ts` and `batch_id`. We apply a batch in one transaction: inserts parent-first, updates by primary key keeping the last one, deletes child-first. Batches are applied in order and recorded, so re-running is safe.

**Q: Why load parents first and delete children first?**
Because of foreign keys. `PurchaseOrderLines`, `DispatchDestinations`, `StockMovementStatusHistory` needs its `StockMovements` row to exist, and `StockMovements` needs its master rows. Deleting in the other direction would leave orphans or be rejected.

**Q: What is CDC and why use it instead of daily files?**
Change data capture publishes each insert, update and delete as an event, usually by reading the database log, so other systems get changes in seconds without querying the source. Files are still useful for history and reprocessing.

**Q: Kafka vs Kinesis vs SQS: which would you pick?**
Kafka (MSK) when many teams need the same events and replay matters. Kinesis for an AWS-native log with no brokers, feeding Lambda or Firehose. SQS when each message is a job for exactly one worker, like "load this file". Kafka and Kinesis are logs (reading doesn't delete); SQS is a queue (the consumer deletes).

**Q: How do you keep events for the same row in order?**
The message key is the primary key. Kafka sends the same key to the same partition, Kinesis the same partition key (`stock_movements:9310`) to the same shard, and SQS FIFO keeps one message group in order. Order is guaranteed per key, not globally.

**Q: How do you handle duplicates?**
All three services deliver at least once. Every event has a sequence number (`source.seq`); the curated layer keeps the latest version per primary key, which makes reprocessing idempotent.

**Q: What happens when a consumer keeps failing on one message?**
On SQS, after 3 receives without a delete the message moves to the dead-letter queue, so the rest keeps flowing; fix the bug and redrive. On Kafka the consumer decides: retry, skip, or write to an error topic.

**Q: What are compacted topics and tombstones?**
A compacted topic keeps only the latest value per key; we used it for master tables like `warehouses`, `suppliers`. A tombstone is a message with a null value, sent after a delete, which tells compaction to remove the key.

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
| Main event table | `StockMovements` (key `MovementID`) |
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
- [ ] **S3:** Generate two delta batches; open a `stock_movements` delta file and find an INSERT, an UPDATE and a DELETE.
- [ ] **RDS:** Load initial data from S3, then apply the delta batches; check the RDS **Report** tab.
- [ ] **Kafka, SQS, Kinesis:** create the topics, queues and stream.
- [ ] **Change stream:** publish the snapshot, then **Publish N changes** with 25; **Peek** a `stock_movements` event and read `op`, `after` and `seq`.
- [ ] **Kafka:** Read next 100 twice; watch the lag go down while the message count stays the same.
- [ ] **SQS:** Receive and delete 10 (count drops for good); Fail one message until it lands in the DLQ; move it back.
- [ ] **Deliver to data lake:** Deliver now from Kafka in Parquet; find `stream/parquet/stock_movements/date=…/hour=…/`.
- [ ] **Reports:** Run the stream report; explain why Kafka has more messages than SQS.
- [ ] **SQL:** run the business reports in [section 6a](#6a-business-reports-what-managers-read) against RDS (`localhost:7001`).
- [ ] **Explain it:** give the 60-second pitch out loud, then draw the architecture from memory.
