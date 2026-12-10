# Ridgeline Securities: domain, architecture and data flow

[Ridgeline home](index.html) · [Table definitions](sql/questions/DOMAIN_GUIDE.md) · [Full data dictionary](lakehouse/README.md) · [Lakehouse project](lakehouse/PROJECT.md) · [AWS Control Tower](control-tower.html)

This guide is the story behind the Ridgeline data. Read it once from top to bottom, then do the hands-on checklist at the end. After that you should be able to answer the interview request *"Walk me through a project you worked on"* with confidence: the business, the data model, the architecture, how data moves from source to target, and how the reports are produced.

**Contents**

1. [The business in one page](#1-the-business-in-one-page)
2. [Brokerage words you must know](#2-brokerage-words-you-must-know)
3. [The data model](#3-the-data-model)
4. [The architecture](#4-the-architecture)
5. [How data moves from source to target](#5-how-data-moves-from-source-to-target)
6. [How the reports work](#6-how-the-reports-work)
7. [Data quality and reliability](#7-data-quality-and-reliability)
8. [Interview kit](#8-interview-kit)
9. [Hands-on checklist](#9-hands-on-checklist)

---

## 1. The business in one page

**Ridgeline Securities** is a fictional brokerage. Clients hold brokerage accounts and place orders to buy stocks and ETFs. The market fills each order in one or more partial executions at different prices. The firm needs to know how much of each order was filled, at what average price, which orders were never filled or were overfilled, and how much was traded per security, client and region.

### The flow of the business

1. **Onboard.** A new client gets a row in `Clients`, then one or more `BrokerageAccounts`.
2. **Order.** The client places a buy order for a security: a row in `TradeOrders` with the requested quantity (status Open → Pending → Closed). A replacement order points to the original through `ParentOrderID`.
3. **Execute.** The market fills the order, often in several partial fills: rows in `Executions`, each with its own quantity, price and time.
4. **Reconcile.** Filled quantity is compared with requested quantity; the average execution price is calculated.
5. **Report.** Trading, operations and compliance see fills, volumes and exceptions.

### Who uses the data

| Team | What they ask | Tables they need |
|---|---|---|
| Trading desk | Fill rate and average execution price per order and security | TradeOrders, Executions, Securities |
| Operations | Orders not filled, partly filled or overfilled; orders still Open | TradeOrders, Executions |
| Compliance | Best execution: did the client get a fair price? Audit trail of every order and fill | TradeOrders, Executions |
| Client service | Activity per client and account; servicing region | Clients, BrokerageAccounts, TradeOrders |
| Finance | Traded value (notional) per asset class and month | Executions, Securities |

### The core business problems this project solves

1. **One trusted copy of the order and execution data** outside the order management system.
2. **Fresh data:** fills reach operations and compliance in seconds through the change stream.
3. **Correct reconciliation:** filled quantities and weighted average prices computed at the right grain, never double counted.

> The data is synthetic (fictional companies and people). In a real company this data would be protected (PII, SEC 17a-4 / FINRA record keeping); see [section 7](#7-data-quality-and-reliability).

---

## 2. Brokerage words you must know

Interviewers in this industry use these words. Our tables use some of them directly; the others are real-world context you should recognise.

| Term | Meaning | In Ridgeline |
|---|---|---|
| OMS / EMS | Order management / execution management system. The usual source system. | Our source database |
| Security / symbol | A tradable instrument and its ticker. | `Securities`, `Symbol` |
| Asset class | Type of instrument: stock, ETF, bond, option. | `AssetClass` (Stock, ETF) |
| Order / side | An instruction to buy or sell a quantity of a security. | `TradeOrders`, `Side` (Buy only here) |
| Market / limit order | Fill now at the market price / fill only at a given price or better. | `RoutingCategory` A / B |
| Execution / fill | One trade that fills part or all of an order. | `Executions` |
| Partial fill | An execution smaller than the remaining order quantity. | Several executions per order |
| Average execution price / VWAP | Σ(quantity × price) ÷ Σ quantity across the fills. | Report 1 |
| Notional value | Quantity × price: the money value traded. | `EstimatedValue`, executions |
| Overfill | Filled quantity greater than requested: an exception to investigate. | Report 2 |
| FIX protocol | The standard message format for orders and executions between firms. | Know the name |
| Settlement (T+1) | Securities and cash change hands one business day after the trade (US since May 2024). | Know the name |
| Best execution | The duty to get clients the most favourable terms reasonably available. | Compliance |
| SEC 17a-4 / FINRA | US record-keeping rules: keep trade records, tamper-proof, for years. | Drives retention |

---

## 3. The data model

The source is a normalised **OLTP** (transaction processing) database: 18 tables in the `brokerage` schema of SQL Server, 21,914 rows in the sample data. This is the whole source system, the way a real brokerage company has it. The SQL course questions use 5 of these tables (marked ★ below: `Clients`, `Securities`, `BrokerageAccounts`, `TradeOrders`, `Executions`); the other 13 are the systems around them (people, reference data, details, history). Every target (S3, RDS, DynamoDB, DocumentDB, the streams) gets all 18.

The scripts: [`sql/full/schema_solution.sql`](sql/full/schema_solution.sql) creates every table and [`sql/full/data_setup.sql`](sql/full/data_setup.sql) loads the rows, in SQL Server. The same data as CSV, JSON and Parquet, with a column dictionary and a Databricks project, is in the [lakehouse folder](lakehouse/README.md).

```text
Clients                  1 ──< many  BrokerageAccounts        via ClientID
BrokerageAccounts        1 ──< many  TradeOrders              via AccountID
TradeOrders              1 ──< many  TradeOrders              via ParentOrderID   (self-reference: links to an earlier row)
Securities               1 ──< many  TradeOrders              via SecurityID
TradeOrders              1 ──< many  Executions               via OrderID
Clients                  1 ──── 1    ClientProfiles           via ClientID
Clients                  1 ──< many  ClientAddresses          via ClientID
BrokerageAccounts        1 ──< many  AccountAdvisors          via AccountID
Advisors                 1 ──< many  AccountAdvisors          via AdvisorID
BrokerageAccounts        1 ──── 1    AccountDetails           via AccountID
Securities               1 ──── 1    SecurityDetails          via SecurityID
Securities               1 ──< many  DailyPrices              via SecurityID
Executions               1 ──< many  Commissions              via ExecutionID
BrokerageAccounts        1 ──< many  Positions                via AccountID
Securities               1 ──< many  Positions                via SecurityID
Securities               1 ──< many  Dividends                via SecurityID
BrokerageAccounts        1 ──< many  CashTransactions         via AccountID
Securities               1 ──< many  CashTransactions         via SecurityID
BrokerageAccounts        1 ──< many  AccountBeneficiaries     via AccountID
TradeOrders              1 ──< many  TradeOrderStatusHistory  via OrderID
```

Read each line as "one parent row has many child rows" (`1 ──── 1`: exactly one, a detail table that shares the parent's key). Every foreign key uses NO ACTION: a parent can't be deleted while children point to it.

### The tables and their grain

**Grain** means "one row = one what?". Always say the grain when you describe a table in an interview.

| Table | Kind | Grain (one row is…) | Keys | Rules (CHECK) |
|---|---|---|---|---|
| `Clients` ★ | Master | one client | PK `ClientID`; unique `ClientReference`, `Email` | — |
| `Securities` ★ | Master | one security (instrument) | PK `SecurityID`; unique `Symbol` | `AssetClass IN ('Stock','ETF')` |
| `BrokerageAccounts` ★ | Master | one account of one client | PK `AccountID`; unique `AccountNumber` | — |
| `TradeOrders` ★ | Transaction | one order for one security in one account | PK `OrderID`; unique `OrderReference` | `RoutingCategory IN ('A','B','C')`<br>`WorkflowStatus IN ('Open','Closed','Pending')`<br>`EstimatedValue >= 0`<br>`RequestedQuantity > 0`<br>`ParentOrderID IS NULL OR ParentOrderID <> OrderID`<br>`Side = 'Buy'` |
| `Executions` ★ | Transaction | one partial fill of one order | PK `ExecutionID`; unique `ExecutionReference` | `ExecutedQuantity > 0`<br>`ExecutionPrice > 0` |
| `ClientProfiles` | Master | Suitability profile (1:1 with clients). client_since = the earliest account opened_date. | PK `ClientID` | `RiskTolerance IN ('Conservative','Moderate','Aggressive')` |
| `ClientAddresses` | Master | Postal addresses. Each client has exactly one primary address (Home); about 30% also have a Mailing address. | PK `AddressID`; unique `ClientID, AddressType` | — |
| `Advisors` | Master | Financial advisors, five per region. | PK `AdvisorID`; unique `LicenseNumber` | — |
| `AccountAdvisors` | Transaction | Advisor assignment history (type-2 style). The current advisor has end_date NULL; about 15% of accounts changed advisor on 2024-07-01. Advisors serve their own region. | PK `AccountAdvisorID`; unique `AccountID, StartDate` | `EndDate IS NULL OR EndDate >= StartDate` |
| `AccountDetails` | Master | Account details (1:1). Retirement accounts are tax-deferred and never margin-enabled. | PK `AccountID` | `AccountType IN ('Individual','Retirement')`<br>`TaxTreatment IN ('Taxable','TaxDeferred')` |
| `SecurityDetails` | Master | Sector and listing details (1:1 with securities). Only ETFs have an expense ratio. RDX is a fictional exchange. | PK `SecurityID` | — |
| `DailyPrices` | Transaction | Daily OHLC prices for every calendar day of 2024 (this fictional market trades daily). Every execution price lies between that day's low_price and high_price. | PK `PriceID`; unique `SecurityID, PriceDate` | `LowPrice > 0`<br>`HighPrice >= LowPrice`<br>`OpenPrice BETWEEN LowPrice AND HighPrice`<br>`ClosePrice BETWEEN LowPrice AND HighPrice`<br>`Volume >= 0` |
| `Commissions` | Transaction | Charges per execution: ETFs trade commission-free; stocks pay 0.05% of notional with a 1.00 minimum. Execution prices exclude these charges. | PK `CommissionID`; unique `ExecutionID` | `CommissionAmount >= 0`<br>`RegulatoryFee >= 0` |
| `Positions` | Transaction | Holdings on 2024-12-31. quantity = sum of executed quantity per account and security (all orders are buys); average_cost = the quantity-weighted execution price; market_value = quantity × the 2024-12-31 close. | PK `PositionID`; unique `AccountID, SecurityID, AsOfDate` | `Quantity > 0`<br>`AverageCost > 0` |
| `Dividends` | Transaction | Quarterly cash dividends declared by dividend-paying stocks. | PK `DividendID`; unique `SecurityID, ExDate` | `AmountPerShare > 0`<br>`PayDate > ExDate` |
| `CashTransactions` | Transaction | Cash movements. Accounts are funded before their first trade. Dividend amount = shares held before the ex_date × amount_per_share, paid on pay_date. Amounts are unsigned: deposits and dividends add cash, fees remove it. | PK `CashTransactionID` | `TransactionType IN ('Deposit','AdvisoryFee','Dividend')`<br>`Amount > 0`<br>`(TransactionType = 'Dividend' AND SecurityID IS NOT NULL) OR (TransactionType <> 'Dividend' AND SecurityID IS NULL)` |
| `AccountBeneficiaries` | Master | Beneficiaries of retirement accounts. Shares per account sum to 100. | PK `BeneficiaryID` | `SharePercent > 0 AND SharePercent <= 100` |
| `TradeOrderStatusHistory` | Transaction | Workflow history of trade orders: Pending → Open → Closed. The latest row per trade order matches its current status. This is the administrative workflow; derive fill status from executed quantities. | PK `StatusHistoryID`; unique `OrderID, ToStatus` | `ToStatus IN ('Pending','Open','Closed')`<br>`FromStatus IS NULL OR FromStatus IN ('Pending','Open')` |

- **Master tables** (`Clients`, `Securities`, `BrokerageAccounts`, `ClientProfiles`, `ClientAddresses`, `Advisors`, `AccountDetails`, `SecurityDetails`, `AccountBeneficiaries`) change slowly. Most have no dates; the ones that do are reference data whose dates describe the thing itself (a hire date, an opening date, a validity window) or one-to-one detail tables of a master row (`1 ──── 1` above). In a warehouse they become **dimensions**.
- **Transaction tables** (`TradeOrders`, `Executions`, `AccountAdvisors`, `DailyPrices`, `Commissions`, `Positions`, `Dividends`, `CashTransactions`, `TradeOrderStatusHistory`) have dates and grow every day. In a warehouse they become **facts**. `TradeOrders` is the main business event.
- **Load order** is parents first: `Clients` → `Securities` → `BrokerageAccounts` → `TradeOrders` → `Executions` → `ClientProfiles` → `ClientAddresses` → `Advisors` → `AccountAdvisors` → `AccountDetails` → `SecurityDetails` → `DailyPrices` → `Commissions` → `Positions` → `Dividends` → `CashTransactions` → `AccountBeneficiaries` → `TradeOrderStatusHistory`. Deletes go the other way, children first. You will see this rule again in every flow below.
- **Codes in the practice data:** `RoutingCategory` A = market order, B = limit order, C = scheduled. All orders are Buy. Closed orders are fully filled, Open orders partly filled, Pending orders have no executions yet.
- **Total fills must not exceed the requested quantity**, but that is a rule across rows, so no CHECK can enforce it. It is checked by a reconciliation report instead (report 2). Good interview point.
- **Never average the prices.** The average execution price is weighted by quantity: Σ(q × p) ÷ Σ q. A plain `AVG(execution_price)` gives a small fill the same weight as a big one.
- **Quantities and prices are `decimal(12,4)`** (fractional shares, sub-cent prices). Keep that precision through every layer; don't store them as floats.
- **`OrderReference` is messy on purpose:** trim and standardise case before matching.

### Source → target naming

The source scripts are SQL Server. The AWS platform runs Postgres, so AWS Control Tower translates the model: names become snake_case and types are mapped. Defaults, CHECKs, keys and foreign keys are carried over.

| Source (SQL Server) | Target (RDS Postgres) |
|---|---|
| `[brokerage].[TradeOrders]` | `brokerage.trade_orders` in database `brokerage_ridgeline` |
| `OrderID int` | `order_id integer` |
| `OrderReference nvarchar(80)` | `order_reference varchar(80)` |
| `EstimatedValue decimal(12,2)` | `estimated_value numeric(12,2)` |
| `SubmittedAt datetime2(3)` | `submitted_at timestamp(3)` |
| `RecordedAt datetimeoffset(3)` | `recorded_at timestamptz(3)` |
| `WorkflowStatus ... DEFAULT ('Open')` | `workflow_status ... DEFAULT 'Open'` |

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
  brokerage            │ XML · zipped CSV          │      └──────┬───────────────────────────┘      dashboards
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

| Layer | Component | Ridgeline name | Why it exists |
|---|---|---|---|
| Source | SQL Server OLTP database | schema `brokerage` | Where the business writes data. Optimised for many small writes, not for reports. |
| Batch ingestion | S3 landing-zone bucket | `s3://brokerage-ridgeline-landing-zone` | The drop zone for files exported from the source: one initial (full) load, then delta (incremental) batches. |
| Data lake zones | S3 zone buckets | `brokerage-ridgeline-raw`, `-curated`, `-analytics` | The medallion layers (bronze/silver/gold): as received → cleaned and de-duplicated → report-ready. |
| Relational store | Amazon RDS for PostgreSQL | database `brokerage_ridgeline` on instance `tinitiate-rds` | A full relational copy with all keys and FKs, for SQL reporting and joins. |
| Key-value store | Amazon DynamoDB | one table per source table, e.g. `brokerage-ridgeline-trade-orders` | Fast lookups by key for apps. Each foreign key gets a global secondary index. |
| Document store | Amazon DocumentDB (MongoDB-compatible) | one collection per table, with a JSON-schema validator | Flexible JSON documents for apps; validators enforce types and allowed values. |
| Streaming log | Amazon MSK (Kafka) | topics `brokerage-ridgeline.brokerage.<table>`, 3 partitions | Company-wide event backbone: many teams read the same changes; replayable for 7 days. |
| Queue | Amazon SQS | `brokerage-ridgeline-changes` (Standard), `…-changes.fifo`, `…-landing-events`, each with a dead-letter queue | Work items that exactly one worker should process, e.g. "a new file arrived, load it". |
| Streaming log (AWS-native) | Kinesis Data Streams | `brokerage-ridgeline-changes`, 2 shards | Same idea as Kafka with no brokers to manage; feeds Lambda / Firehose. |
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
| "Show trade order 1042 to the app in 5 ms" | DynamoDB (key lookup) |
| "Store the whole trade order with its child rows nested inside, as one JSON document" | DocumentDB |

---

## 5. How data moves from source to target

There are six flows. Learn them in this order.

### Flow 1 — Initial (full) load: source → S3 → RDS

```text
 source tables ──export──► s3://brokerage-ridgeline-landing-zone/csv/small/initial/
                       ├── clients/part-00000.csv
                       ├── securities/part-00000.csv
                       ├── brokerage_accounts/part-00000.csv
                       ├── trade_orders/part-00000.csv   (… part-00099 for Large)
                       ├── executions/part-00000.csv
                       ├── client_profiles/part-00000.csv
                       ├── client_addresses/part-00000.csv
                       ├── advisors/part-00000.csv
                       ├── account_advisors/part-00000.csv
                       ├── account_details/part-00000.csv
                       ├── security_details/part-00000.csv
                       ├── daily_prices/part-00000.csv
                       ├── commissions/part-00000.csv
                       ├── positions/part-00000.csv
                       ├── dividends/part-00000.csv
                       ├── cash_transactions/part-00000.csv
                       ├── account_beneficiaries/part-00000.csv
                       ├── trade_order_status_history/part-00000.csv
                       └── _manifest.json   ← every file: table, row count, size
                                        │
                                        ▼  COPY, parent tables first
                  RDS brokerage_ridgeline: clients → securities → brokerage_accounts → trade_orders → executions → client_profiles → client_addresses → advisors → account_advisors → account_details → security_details → daily_prices → commissions → positions → dividends → cash_transactions → account_beneficiaries → trade_order_status_history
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

A batch is about **70% inserts** (new `TradeOrders` rows with their child rows, and a few new master rows), **20% updates** (a status moves on, an amount is corrected) and **10% deletes** (a cancelled `TradeOrders` row is removed together with its child rows). Every table gets at least one insert, update and delete in every batch.

Applying a batch to the target, in **one transaction**:

1. Insert the `INSERT` rows, **parent tables first**.
2. Replace the `UPDATE` rows by primary key (the last update per row wins).
3. Delete the `DELETE` rows, **child tables first**.

If anything fails, the transaction rolls back and the batch can be run again: the load is **idempotent**. Batches are applied **in order**; the loader records which batches it has applied so it never applies one twice. The same logic is in [`rds_load_from_s3.py`](https://github.com/jaykumsi/enterprise-appliance/blob/main/enterprise-appliance-docker/clients/rds_load_from_s3.py), which you can download from the RDS card and read.

### Flow 3 — Real-time change data capture (CDC): source → Kafka / SQS / Kinesis

Instead of waiting for tomorrow's file, every change is published as soon as it happens, as a **change event**. In a real company a CDC tool (Debezium, AWS DMS) reads the database's transaction log; here the **Real-time change stream** card produces the events.

A Ridgeline change event, when order 3305 gets a new partial fill (values are illustrative):

```json
{
  "op": "c",
  "before": null,
  "after": {
    "execution_id": 7741,
    "order_id": 3305,
    "execution_reference": "EX-7741",
    "executed_quantity": 40.0,
    "execution_price": 187.25,
    "executed_at": "2024-03-07T14:31:05.120"
  },
  "ts_ms": 1795926193710,
  "source": {
    "company": "brokerage-ridgeline",
    "db": "brokerage_ridgeline",
    "schema": "brokerage",
    "table": "executions",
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
| Kafka (MSK) | topic `brokerage-ridgeline.brokerage.executions` (one per table) | message key = primary key `{"execution_id":7741}` → same partition | Master tables (`clients`, `securities`, `brokerage_accounts`, `client_profiles`, `client_addresses`, `advisors`, `account_details`, `security_details`, `account_beneficiaries`) are **compacted** topics (latest value per key); a delete is followed by a **tombstone** (null value). Transaction topics keep 7 days. |
| SQS FIFO | `brokerage-ridgeline-changes.fifo` | `MessageGroupId = executions:7741` | Each message processed by one worker, then deleted. 3 failures → dead-letter queue. |
| SQS Standard | `brokerage-ridgeline-changes` | none (best effort) | At-least-once, may arrive out of order: sort by `seq`. |
| Kinesis | `brokerage-ridgeline-changes` (one stream, 2 shards) | partition key `executions:7741` → same shard | Plain log, no compaction. Consumers keep checkpoints (KCL: in DynamoDB). |

**Safe order inside each micro-batch:** inserts parent-first, then updates, then deletes child-first. A consumer that applies events in the order received never breaks a foreign key.

### Flow 4 — Stream → data lake (archive to S3)

Kafka, SQS and Kinesis are not long-term storage. To keep history for analytics, events are written to S3 as files, partitioned by table, date and hour:

```text
 Kafka   ─ Kafka Connect S3 sink style ─► stream/<format>/trade_orders/date=2024-03-07/hour=14/trade_orders+<partition>+<offset>.parquet
 SQS     ─ SQS-triggered Lambda style  ─► sqs/<queue>/<format>/trade_orders/date=…/hour=…/…
 Kinesis ─ Amazon Data Firehose style  ─► kinesis/<format>/trade_orders/date=…/hour=…/…
```

- **Commit after write.** The archiver saves its position (Kafka offset, Kinesis checkpoint, SQS delete) only **after** the file is safely in S3. If it crashes, it redoes the work: **at-least-once**, never lost. Duplicates are removed later using `seq`.
- **Logs vs queue:** Kafka and Kinesis keep the messages, so you can delete the archive and rebuild it. Archiving SQS **empties the queue**.
- `date=`/`hour=` folders are **Hive-style partitions**: Athena, Spark and DuckDB turn them into columns, so a query for one day reads only that day's files.

```sql
-- DuckDB, straight from Floci's S3 (see the Docker README for the SET lines)
SELECT change_type, count(*)
FROM read_parquet('s3://brokerage-ridgeline-landing-zone/stream/parquet/trade_orders/*/*/*.parquet', hive_partitioning = true)
GROUP BY change_type;
```

### Flow 5 — Event-driven ingestion: S3 → SQS → loader

Every new file in the landing zone sends an S3 "object created" event to `brokerage-ridgeline-landing-events`. A loader receives the message, loads the file named in it (bucket + key), then deletes the message. No polling, no schedule: **the file's arrival triggers the load**. If the loader fails 3 times, the message goes to the dead-letter queue for someone to inspect.

### Flow 6 — Through the lake zones: landing → raw → curated → analytics

AWS Control Tower fills the **landing** zone. Moving data through the other zones is the students' own job (Glue, Spark, Athena, DuckDB or Python):

| Step | From → to | What happens | Ridgeline example |
|---|---|---|---|
| Ingest | landing → raw | Copy as received, add load metadata (file name, load time). Never change the data. | `aws s3 cp s3://brokerage-ridgeline-landing-zone/csv/ s3://brokerage-ridgeline-raw/csv/ --recursive` |
| Clean & conform | raw → curated | Fix types, trim and standardise text, de-duplicate on `seq`, apply deltas (latest row per key, drop deleted keys), validate FKs. Store as Parquet. | one current row per `execution_id`; quantities and prices kept as `numeric`, not float |
| Model | curated → analytics | Build report-ready tables: facts and dimensions (a **star schema**) and pre-aggregated summaries. | the star schema below |

```text
                     dim_date
                        │
 dim_client ── dim_account ── fact_order ── dim_security     grain: one order
                                   │                           measures: requested_quantity, estimated_value
                             fact_execution                    grain: one fill
                                                               measures: executed_quantity, notional = q × price
```

---

## 6. How the reports work

There are two kinds of reports. Be ready to talk about both.

### 6a. Business reports (what managers read)

They run on the curated / analytics data (Athena, DuckDB) or on the RDS copy (SQL). The logic is the same. Examples in Postgres SQL on the RDS copy (`localhost:7001`, database `brokerage_ridgeline`):

**1. Fill status and average price per order**

```sql
WITH fills AS (
  SELECT order_id, count(*) AS fills, sum(executed_quantity) AS filled_qty,
         sum(executed_quantity * execution_price) / sum(executed_quantity) AS avg_price
  FROM brokerage.executions GROUP BY order_id)
SELECT o.order_id, s.symbol, o.requested_quantity,
       coalesce(f.filled_qty, 0)                        AS filled_qty,
       o.requested_quantity - coalesce(f.filled_qty, 0) AS remaining_qty,
       round(f.avg_price, 4)                            AS avg_price,
       CASE WHEN f.filled_qty IS NULL                 THEN 'Unfilled'
            WHEN f.filled_qty < o.requested_quantity  THEN 'Partial'
            WHEN f.filled_qty = o.requested_quantity  THEN 'Filled'
            ELSE 'Overfilled' END                       AS fill_status
FROM brokerage.trade_orders o
JOIN brokerage.securities s ON s.security_id = o.security_id
LEFT JOIN fills f ON f.order_id = o.order_id;
```

Executions are aggregated per order **before** the join, so each order appears once. `LEFT JOIN` keeps unfilled orders. The average price is weighted by quantity.

**2. Overfilled orders (cross-row rule)**

```sql
SELECT o.order_id, o.order_reference, o.requested_quantity, sum(e.executed_quantity) AS filled_qty
FROM brokerage.trade_orders o
JOIN brokerage.executions e ON e.order_id = o.order_id
GROUP BY o.order_id, o.order_reference, o.requested_quantity
HAVING sum(e.executed_quantity) > o.requested_quantity;
```

**3. Traded value by asset class and month**

```sql
SELECT date_trunc('month', e.executed_at)::date AS month,
       s.asset_class,
       count(*)                                     AS fills,
       sum(e.executed_quantity * e.execution_price) AS notional
FROM brokerage.executions e
JOIN brokerage.trade_orders o ON o.order_id = e.order_id
JOIN brokerage.securities  s ON s.security_id = o.security_id
GROUP BY 1, 2
ORDER BY 1, 2;
```

**Other reports the business asks for**

| Report | Logic in one line |
|---|---|
| Open orders by region | `trade_orders` → `brokerage_accounts`, `WHERE workflow_status <> 'Closed'` |
| Most traded securities | notional per symbol, `RANK()` |
| Client activity | orders and notional per client, accounts per client |
| Replacement chains | recursive CTE on `parent_order_id` |
| Time to first fill | `min(executed_at) - submitted_at` per order |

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
 Run report (page) ──POST /api/companies/brokerage-ridgeline/stream/report──► control-tower-api
        │                                                    runs stream_report.report() in the background
        ▼
 1. Kafka:   boto3 "kafka" client → find cluster tinitiate-msk → get bootstrap brokers
             confluent-kafka consumer → assign every partition of every brokerage-ridgeline.* topic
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
python clients/stream_report.py brokerage-ridgeline --show 3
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
| **PII, SEC 17a-4 / FINRA record keeping** (real world) | Client data leaks; trade records are changed or lost | Encrypt and mask client names and emails in analytics, least-privilege IAM, keep the raw zone write-once (S3 Object Lock, WORM) for the retention period, audit access with CloudTrail. |

---

## 8. Interview kit

> **Be honest about where you did this.** Say it was a hands-on project on a simulated AWS environment during your training. Interviewers respect that, and the depth below is what they are actually testing.

### The 60-second pitch

> "I worked on a data platform for a brokerage. The source was the order management database: clients, accounts, securities, trade orders and executions, where one order is filled by several partial executions. Batch: a full load plus daily delta files to an S3 landing zone, loaded into RDS Postgres parent-first, one transaction per batch. Real time: every new fill and status change is published as a CDC event to Kafka on MSK, SQS and Kinesis, keyed by primary key so an order's changes stay in order, and archived to S3 by date and hour. The key reports reconcile filled versus requested quantity, compute the quantity-weighted average execution price, flag unfilled and overfilled orders, and show traded value by asset class."

### The 2-minute deep dive (whiteboard order)

1. **Business:** what Ridgeline does; the flow of the business; who reads the reports.
2. **Model:** draw the 18 tables; say the grain of `TradeOrders`; masters vs transactions.
3. **Batch flow:** source → S3 landing (initial + deltas, manifest) → RDS (COPY, parent-first, one transaction per batch).
4. **Streaming flow:** CDC events → Kafka / SQS / Kinesis → archive to S3 (`date=`/`hour=`).
5. **Lake zones:** landing → raw → curated (dedupe, apply deltas) → analytics (star schema).
6. **Reports:** one business report (report 1 above), one pipeline report (stream report, reconciliation).
7. **Reliability:** at-least-once + dedupe on `seq`, ordering by key, DLQ, idempotent reloads.

### Questions you will be asked, with model answers

**Q: How do you compute the average execution price?**
Weighted by quantity: sum of quantity times price divided by total quantity, per order. A plain average of prices would let a 1-share fill count as much as a 1,000-share fill.

**Q: Filled quantity must not exceed requested. Where do you enforce that?**
It spans many rows, so a CHECK constraint can't do it. We run a reconciliation query (sum of fills per order vs requested) after every load and alert on overfills.

**Q: Why keep every partial fill instead of just the total?**
For audit and best-execution analysis: regulators and compliance need each fill's time, quantity and price. Totals can always be derived; fills can't be recovered from totals.

**Q: What is the grain of your main fact table?**
One row per one order for one security in one account. Executions is a separate fact at the grain of one partial fill of one order.

**Q: How did you handle incremental loads?**
Each delta file carries `change_type`, `change_ts` and `batch_id`. We apply a batch in one transaction: inserts parent-first, updates by primary key keeping the last one, deletes child-first. Batches are applied in order and recorded, so re-running is safe.

**Q: Why load parents first and delete children first?**
Because of foreign keys. `Executions`, `TradeOrderStatusHistory` needs its `TradeOrders` row to exist, and `TradeOrders` needs its master rows. Deleting in the other direction would leave orphans or be rejected.

**Q: What is CDC and why use it instead of daily files?**
Change data capture publishes each insert, update and delete as an event, usually by reading the database log, so other systems get changes in seconds without querying the source. Files are still useful for history and reprocessing.

**Q: Kafka vs Kinesis vs SQS: which would you pick?**
Kafka (MSK) when many teams need the same events and replay matters. Kinesis for an AWS-native log with no brokers, feeding Lambda or Firehose. SQS when each message is a job for exactly one worker, like "load this file". Kafka and Kinesis are logs (reading doesn't delete); SQS is a queue (the consumer deletes).

**Q: How do you keep events for the same row in order?**
The message key is the primary key. Kafka sends the same key to the same partition, Kinesis the same partition key (`executions:7741`) to the same shard, and SQS FIFO keeps one message group in order. Order is guaranteed per key, not globally.

**Q: How do you handle duplicates?**
All three services deliver at least once. Every event has a sequence number (`source.seq`); the curated layer keeps the latest version per primary key, which makes reprocessing idempotent.

**Q: What happens when a consumer keeps failing on one message?**
On SQS, after 3 receives without a delete the message moves to the dead-letter queue, so the rest keeps flowing; fix the bug and redrive. On Kafka the consumer decides: retry, skip, or write to an error topic.

**Q: What are compacted topics and tombstones?**
A compacted topic keeps only the latest value per key; we used it for master tables like `clients`, `securities`. A tombstone is a message with a null value, sent after a delete, which tells compaction to remove the key.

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
| Main event table | `TradeOrders` (key `OrderID`) |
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
- [ ] **S3:** Generate two delta batches; open a `trade_orders` delta file and find an INSERT, an UPDATE and a DELETE.
- [ ] **RDS:** Load initial data from S3, then apply the delta batches; check the RDS **Report** tab.
- [ ] **Kafka, SQS, Kinesis:** create the topics, queues and stream.
- [ ] **Change stream:** publish the snapshot, then **Publish N changes** with 25; **Peek** a `trade_orders` event and read `op`, `after` and `seq`.
- [ ] **Kafka:** Read next 100 twice; watch the lag go down while the message count stays the same.
- [ ] **SQS:** Receive and delete 10 (count drops for good); Fail one message until it lands in the DLQ; move it back.
- [ ] **Deliver to data lake:** Deliver now from Kafka in Parquet; find `stream/parquet/trade_orders/date=…/hour=…/`.
- [ ] **Reports:** Run the stream report; explain why Kafka has more messages than SQS.
- [ ] **SQL:** run the business reports in [section 6a](#6a-business-reports-what-managers-read) against RDS (`localhost:7001`).
- [ ] **Explain it:** give the 60-second pitch out loud, then draw the architecture from memory.
