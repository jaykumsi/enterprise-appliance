# Harborstone Bank: domain, architecture and data flow

[Harborstone home](index.html) · [Table definitions](sql/questions/DOMAIN_GUIDE.md) · [Full data dictionary](lakehouse/README.md) · [Lakehouse project](lakehouse/PROJECT.md) · [AWS Control Tower](control-tower.html)

This guide is the story behind the Harborstone data. Read it once from top to bottom, then do the hands-on checklist at the end. After that you should be able to answer the interview request *"Walk me through a project you worked on"* with confidence: the business, the data model, the architecture, how data moves from source to target, and how the reports are produced.

**Contents**

1. [The business in one page](#1-the-business-in-one-page)
2. [Banking words you must know](#2-banking-words-you-must-know)
3. [The data model](#3-the-data-model)
4. [The architecture](#4-the-architecture)
5. [How data moves from source to target](#5-how-data-moves-from-source-to-target)
6. [How the reports work](#6-how-the-reports-work)
7. [Data quality and reliability](#7-data-quality-and-reliability)
8. [Interview kit](#8-interview-kit)
9. [Hands-on checklist](#9-hands-on-checklist)

---

## 1. The business in one page

**Harborstone Bank** is a fictional retail bank with branches in several cities. Customers open accounts at a branch, money moves in and out of those accounts every day as transactions, and some customers also have loans serviced through an account. The bank needs to see transaction volumes per branch and region, the status of every transaction, and its lending exposure per customer, without double counting.

### The flow of the business

1. **Onboard.** A new customer gets a row in `Customers` (after KYC checks in a real bank).
2. **Open account.** The customer opens an account at a branch: a row in `Accounts` linked to `Customers` and `Branches`.
3. **Transact.** Every deposit, withdrawal or transfer is a row in `Transactions` (status Open → Pending → Closed). A reversal or correction points to the original through `ParentTransactionID`.
4. **Lend.** A loan is a row in `Loans` with its principal and annual rate, linked to the borrower and a servicing account.
5. **Report.** Branch managers, finance and risk see volumes, balances and exposure.

### Who uses the data

| Team | What they ask | Tables they need |
|---|---|---|
| Branch operations | Transaction volume and amount per branch and city; how many are still Pending? | Transactions, Accounts, Branches |
| Finance | Monthly totals by transaction type; reconciliation of posted vs recorded transactions | Transactions |
| Credit risk | Total principal and weighted average rate per customer and region (exposure) | Loans, Customers, Accounts |
| Fraud / AML | Unusual transaction counts or amounts per account; reversals | Transactions, Accounts |
| Customer analytics | Dormant accounts with no transactions; customers with several products | Accounts, Transactions, Loans |

### The core business problems this project solves

1. **One trusted copy of the core banking data** for reporting, so reports don't slow down the system that posts transactions.
2. **Fresh data:** new transactions and status changes reach fraud checks in seconds and the warehouse daily.
3. **Correct numbers:** exposure is never multiplied by transaction counts, and every transaction points at a real account.

> The data is synthetic (fictional companies and people). In a real company this data would be protected (PII, PCI DSS, GLBA, SOX); see [section 7](#7-data-quality-and-reliability).

---

## 2. Banking words you must know

Interviewers in this industry use these words. Our tables use some of them directly; the others are real-world context you should recognise.

| Term | Meaning | In Harborstone |
|---|---|---|
| Core banking system | The system of record that posts transactions and keeps balances (e.g. Temenos, FIS, Fiserv). The usual source system. | Our source database |
| Account | A customer's deposit account (checking, savings) held at a branch. | `Accounts`, `AccountNumber` |
| Credit / debit / fee | Money in / money out / a charge by the bank. | `TransactionType` A / B / C |
| Transaction date vs posting date | When it happened vs when the bank booked it. | `TransactionDate`, `PostedAt` |
| Reversal | A transaction that cancels an earlier one. | `ParentTransactionID` |
| Loan principal / annual rate | Amount lent / interest rate per year. | `Loans.Principal`, `AnnualRate` |
| Exposure | How much the bank stands to lose if a borrower defaults; here the total principal. | Report 2 |
| Delinquency / NPL | Late payments / non-performing loans (usually 90+ days past due). | Know the names |
| KYC / AML | Know your customer / anti-money-laundering checks and monitoring. | Fraud / AML team |
| General ledger (GL) | The accounting book that transactions are summarised into. | Know the name |
| PCI DSS / GLBA / SOX | Card-data security standard / US financial privacy law / financial-reporting controls. | Drives security and audit |

---

## 3. The data model

The source is a normalised **OLTP** (transaction processing) database: 19 tables in the `banking` schema of SQL Server, 5,100 rows in the sample data. This is the whole source system, the way a real banking company has it. The SQL course questions use 5 of these tables (marked ★ below: `Branches`, `Customers`, `Accounts`, `Transactions`, `Loans`); the other 14 are the systems around them (people, reference data, details, history). Every target (S3, RDS, DynamoDB, DocumentDB, the streams) gets all 19.

The scripts: [`sql/full/schema_solution.sql`](sql/full/schema_solution.sql) creates every table and [`sql/full/data_setup.sql`](sql/full/data_setup.sql) loads the rows, in SQL Server. The same data as CSV, JSON and Parquet, with a column dictionary and a Databricks project, is in the [lakehouse folder](lakehouse/README.md).

```text
Customers                 1 ──< many  Accounts                  via CustomerID
Branches                  1 ──< many  Accounts                  via BranchID
Accounts                  1 ──< many  Transactions              via AccountID
Transactions              1 ──< many  Transactions              via ParentTransactionID   (self-reference: links to an earlier row)
Customers                 1 ──< many  Loans                     via CustomerID
Accounts                  1 ──< many  Loans                     via AccountID
Branches                  1 ──< many  Employees                 via BranchID
Employees                 1 ──< many  Employees                 via ManagerEmployeeID   (self-reference: links to an earlier row)
Customers                 1 ──── 1    CustomerProfiles          via CustomerID
Customers                 1 ──< many  CustomerAddresses         via CustomerID
Customers                 1 ──< many  CreditScores              via CustomerID
Accounts                  1 ──── 1    AccountProfiles           via AccountID
Products                  1 ──< many  AccountProfiles           via ProductID
Accounts                  1 ──< many  AccountHolders            via AccountID
Customers                 1 ──< many  AccountHolders            via CustomerID
Accounts                  1 ──< many  Cards                     via AccountID
Customers                 1 ──< many  Cards                     via CustomerID
Cards                     1 ──< many  CardTransactions          via CardID
Merchants                 1 ──< many  CardTransactions          via MerchantID
Loans                     1 ──── 1    LoanTerms                 via LoanID
Products                  1 ──< many  LoanTerms                 via ProductID
Loans                     1 ──< many  LoanPayments              via LoanID
Loans                     1 ──< many  LoanCollateral            via LoanID
Transactions              1 ──< many  TransactionStatusHistory  via TransactionID
```

Read each line as "one parent row has many child rows" (`1 ──── 1`: exactly one, a detail table that shares the parent's key). Every foreign key uses NO ACTION: a parent can't be deleted while children point to it.

### The tables and their grain

**Grain** means "one row = one what?". Always say the grain when you describe a table in an interview.

| Table | Kind | Grain (one row is…) | Keys | Rules (CHECK) |
|---|---|---|---|---|
| `Branches` ★ | Master | one branch | PK `BranchID`; unique `BranchCode` | — |
| `Customers` ★ | Master | one customer | PK `CustomerID`; unique `Email` | — |
| `Accounts` ★ | Master | one account of one customer at one branch | PK `AccountID`; unique `AccountNumber` | — |
| `Transactions` ★ | Transaction | one money movement on one account | PK `TransactionID`; unique `Reference` | `TransactionType IN ('A','B','C')`<br>`Status IN ('Open','Closed','Pending')`<br>`Amount >= 0`<br>`UnitCount > 0`<br>`ParentTransactionID IS NULL OR ParentTransactionID <> TransactionID` |
| `Loans` ★ | Master | one loan of one customer | PK `LoanID`; unique `LoanReference` | `Principal > 0`<br>`AnnualRate BETWEEN 0 AND 100` |
| `Employees` | Master | Staff. Each branch has one Branch Manager (manager_employee_id NULL) and the rest report to them. | PK `EmployeeID`; unique `Email` | `EmploymentStatus IN ('Active','OnLeave','Terminated')`<br>`TerminationDate IS NULL OR TerminationDate >= HireDate`<br>`ManagerEmployeeID IS NULL OR ManagerEmployeeID <> EmployeeID` |
| `CustomerProfiles` | Master | Know-your-customer details, one row per customer (1:1). customer_since = the earliest account opened_date. | PK `CustomerID` | `KycStatus IN ('Verified','Pending','Review')`<br>`RiskRating IN ('Low','Medium','High')` |
| `CustomerAddresses` | Master | Postal addresses. Each customer has exactly one primary address (Home); about 30% also have a Mailing address. | PK `AddressID`; unique `CustomerID, AddressType` | — |
| `CreditScores` | Transaction | Quarterly credit-bureau scores for 2024. Use the latest score_date per customer for current credit. | PK `CreditScoreID`; unique `CustomerID, ScoreDate` | `Score BETWEEN 300 AND 850` |
| `Products` | Master | Bank product catalog for accounts, loans and cards. | PK `ProductID`; unique `ProductCode` | `ProductCategory IN ('Deposit','Loan','Card')`<br>`BaseRatePercent BETWEEN 0 AND 100` |
| `AccountProfiles` | Master | Account details (1:1 with accounts). opening_balance is the balance on 2024-01-01; current_balance = opening_balance + Closed credits (type A) − Closed debits (B) − Closed fees (C). Open and Pending transactions are not yet posted. | PK `AccountID` | `OpeningBalance >= 0`<br>`CurrentBalance >= 0`<br>`OverdraftLimit >= 0` |
| `AccountHolders` | Master | Who holds each account. The Primary holder is the accounts.customer_id; about a quarter of checking accounts add a Joint holder. Ownership per account sums to 100. | PK `AccountHolderID`; unique `AccountID, CustomerID` | `HolderRole IN ('Primary','Joint')`<br>`OwnershipPercent > 0 AND OwnershipPercent <= 100` |
| `Cards` | Transaction | Debit cards for every checking account holder, plus credit cards for about 40% of checking customers. The card holder is always a holder of the linked account. | PK `CardID` | `CardType IN ('Debit','Credit')`<br>`CardStatus IN ('Active','Blocked')`<br>`ExpiryDate > IssuedDate`<br>`(CardType = 'Credit' AND CreditLimit > 0) OR (CardType = 'Debit' AND CreditLimit IS NULL)` |
| `Merchants` | Master | Card merchants with a four-digit merchant category code. | PK `MerchantID`; unique `MerchantName` | — |
| `CardTransactions` | Transaction | Card authorisations in 2024 on Active cards. Only Approved rows are spend; fraud flags appear on approved rows only. | PK `CardTransactionID` | `Amount > 0`<br>`AuthorizationStatus IN ('Approved','Declined')` |
| `LoanTerms` | Master | Loan terms (1:1 with loans). Product by principal: under 30,000 personal, under 90,000 auto, else mortgage. monthly_payment is the standard amortised payment. | PK `LoanID` | `TermMonths > 0`<br>`MonthlyPayment > 0`<br>`MaturityDate > OriginationDate` |
| `LoanPayments` | Transaction | Monthly 2024 instalments. Late = paid more than a few days after due_date; Missed = not paid. | PK `LoanPaymentID`; unique `LoanID, DueDate` | `PaymentStatus IN ('OnTime','Late','Missed')`<br>`AmountDue > 0`<br>`AmountPaid >= 0`<br>`(PaymentStatus = 'Missed' AND PaidDate IS NULL) OR (PaymentStatus <> 'Missed' AND PaidDate IS NOT NULL)` |
| `LoanCollateral` | Transaction | Collateral for secured loans (auto and mortgage). Personal loans have none. Loan-to-value = principal / appraised_value. | PK `CollateralID`; unique `LoanID` | `CollateralType IN ('Vehicle','Property')`<br>`AppraisedValue > 0` |
| `TransactionStatusHistory` | Transaction | Workflow history of transactions: Pending → Open → Closed. The latest row per transaction matches its current status. Closed means posted to the balance. | PK `StatusHistoryID`; unique `TransactionID, ToStatus` | `ToStatus IN ('Pending','Open','Closed')`<br>`FromStatus IS NULL OR FromStatus IN ('Pending','Open')` |

- **Master tables** (`Branches`, `Customers`, `Accounts`, `Loans`, `Employees`, `CustomerProfiles`, `CustomerAddresses`, `Products`, `AccountProfiles`, `AccountHolders`, `Merchants`, `LoanTerms`) change slowly. Most have no dates; the ones that do are reference data whose dates describe the thing itself (a hire date, an opening date, a validity window) or one-to-one detail tables of a master row (`1 ──── 1` above). In a warehouse they become **dimensions**.
- **Transaction tables** (`Transactions`, `CreditScores`, `Cards`, `CardTransactions`, `LoanPayments`, `LoanCollateral`, `TransactionStatusHistory`) have dates and grow every day. In a warehouse they become **facts**. `Transactions` is the main business event.
- **Load order** is parents first: `Branches` → `Customers` → `Accounts` → `Transactions` → `Loans` → `Employees` → `CustomerProfiles` → `CustomerAddresses` → `CreditScores` → `Products` → `AccountProfiles` → `AccountHolders` → `Cards` → `Merchants` → `CardTransactions` → `LoanTerms` → `LoanPayments` → `LoanCollateral` → `TransactionStatusHistory`. Deletes go the other way, children first. You will see this rule again in every flow below.
- **Codes in the practice data:** `TransactionType` A = credit, B = debit, C = fee. Amounts are unsigned: net movement = credits − debits − fees. `UnitCount` is one posting.
- **Loans are a master table here.** They have no date column, so AWS Control Tower treats them like customers and branches: a compacted Kafka topic, and few new rows per batch. Their payments, collateral and history (`LoanPayments`, `LoanCollateral`) are the transaction tables; `LoanTerms` holds the dates of each loan, one row per loan.
- **Two paths from customer to money:** customer → accounts → transactions, and customer → loans. Joining both in one query multiplies loan principal by the number of transactions (the classic fan-out). Aggregate each path separately, then join.
- **Reversals:** `ParentTransactionID` links a correction to the original transaction. A CHECK stops a transaction being its own parent.
- **`Reference` is messy on purpose** (spaces, mixed case): trim and standardise before matching.

### Source → target naming

The source scripts are SQL Server. The AWS platform runs Postgres, so AWS Control Tower translates the model: names become snake_case and types are mapped. Defaults, CHECKs, keys and foreign keys are carried over.

| Source (SQL Server) | Target (RDS Postgres) |
|---|---|
| `[banking].[Transactions]` | `banking.transactions` in database `bank_harborstone` |
| `TransactionID int` | `transaction_id integer` |
| `Reference nvarchar(80)` | `reference varchar(80)` |
| `Amount decimal(12,2)` | `amount numeric(12,2)` |
| `PostedAt datetime2(3)` | `posted_at timestamp(3)` |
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
 19 tables in schema   │ CSV · Parquet · JSON ·    │      │ analytics                        │      DuckDB SQL,
  banking              │ XML · zipped CSV          │      └──────┬───────────────────────────┘      dashboards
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

| Layer | Component | Harborstone name | Why it exists |
|---|---|---|---|
| Source | SQL Server OLTP database | schema `banking` | Where the business writes data. Optimised for many small writes, not for reports. |
| Batch ingestion | S3 landing-zone bucket | `s3://bank-harborstone-landing-zone` | The drop zone for files exported from the source: one initial (full) load, then delta (incremental) batches. |
| Data lake zones | S3 zone buckets | `bank-harborstone-raw`, `-curated`, `-analytics` | The medallion layers (bronze/silver/gold): as received → cleaned and de-duplicated → report-ready. |
| Relational store | Amazon RDS for PostgreSQL | database `bank_harborstone` on instance `tinitiate-rds` | A full relational copy with all keys and FKs, for SQL reporting and joins. |
| Key-value store | Amazon DynamoDB | one table per source table, e.g. `bank-harborstone-transactions` | Fast lookups by key for apps. Each foreign key gets a global secondary index. |
| Document store | Amazon DocumentDB (MongoDB-compatible) | one collection per table, with a JSON-schema validator | Flexible JSON documents for apps; validators enforce types and allowed values. |
| Streaming log | Amazon MSK (Kafka) | topics `bank-harborstone.banking.<table>`, 3 partitions | Company-wide event backbone: many teams read the same changes; replayable for 7 days. |
| Queue | Amazon SQS | `bank-harborstone-changes` (Standard), `…-changes.fifo`, `…-landing-events`, each with a dead-letter queue | Work items that exactly one worker should process, e.g. "a new file arrived, load it". |
| Streaming log (AWS-native) | Kinesis Data Streams | `bank-harborstone-changes`, 2 shards | Same idea as Kafka with no brokers to manage; feeds Lambda / Firehose. |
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
| "Totals by month and region, joined across 19 tables" | RDS Postgres (SQL, joins) or the S3 analytics zone (Athena) |
| "Show transaction 5120 to the app in 5 ms" | DynamoDB (key lookup) |
| "Store the whole transaction with its child rows nested inside, as one JSON document" | DocumentDB |

---

## 5. How data moves from source to target

There are six flows. Learn them in this order.

### Flow 1 — Initial (full) load: source → S3 → RDS

```text
 source tables ──export──► s3://bank-harborstone-landing-zone/csv/small/initial/
                       ├── branches/part-00000.csv
                       ├── customers/part-00000.csv
                       ├── accounts/part-00000.csv
                       ├── transactions/part-00000.csv   (… part-00099 for Large)
                       ├── loans/part-00000.csv
                       ├── employees/part-00000.csv
                       ├── customer_profiles/part-00000.csv
                       ├── customer_addresses/part-00000.csv
                       ├── credit_scores/part-00000.csv
                       ├── products/part-00000.csv
                       ├── account_profiles/part-00000.csv
                       ├── account_holders/part-00000.csv
                       ├── cards/part-00000.csv
                       ├── merchants/part-00000.csv
                       ├── card_transactions/part-00000.csv
                       ├── loan_terms/part-00000.csv
                       ├── loan_payments/part-00000.csv
                       ├── loan_collateral/part-00000.csv
                       ├── transaction_status_history/part-00000.csv
                       └── _manifest.json   ← every file: table, row count, size
                                        │
                                        ▼  COPY, parent tables first
                  RDS bank_harborstone: branches → customers → accounts → transactions → loans → employees → customer_profiles → customer_addresses → credit_scores → products → account_profiles → account_holders → cards → merchants → card_transactions → loan_terms → loan_payments → loan_collateral → transaction_status_history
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

A batch is about **70% inserts** (new `Transactions` rows with their child rows, and a few new master rows), **20% updates** (a status moves on, an amount is corrected) and **10% deletes** (a cancelled `Transactions` row is removed together with its child rows). Every table gets at least one insert, update and delete in every batch.

Applying a batch to the target, in **one transaction**:

1. Insert the `INSERT` rows, **parent tables first**.
2. Replace the `UPDATE` rows by primary key (the last update per row wins).
3. Delete the `DELETE` rows, **child tables first**.

If anything fails, the transaction rolls back and the batch can be run again: the load is **idempotent**. Batches are applied **in order**; the loader records which batches it has applied so it never applies one twice. The same logic is in [`rds_load_from_s3.py`](https://github.com/jaykumsi/enterprise-appliance/blob/main/enterprise-appliance-docker/clients/rds_load_from_s3.py), which you can download from the RDS card and read.

### Flow 3 — Real-time change data capture (CDC): source → Kafka / SQS / Kinesis

Instead of waiting for tomorrow's file, every change is published as soon as it happens, as a **change event**. In a real company a CDC tool (Debezium, AWS DMS) reads the database's transaction log; here the **Real-time change stream** card produces the events.

A Harborstone change event, when transaction 5120 is posted (values are illustrative):

```json
{
  "op": "u",
  "before": null,
  "after": {
    "transaction_id": 5120,
    "account_id": 42,
    "reference": "Echo-5120",
    "transaction_type": "A",
    "status": "Closed",
    "amount": 250.0,
    "unit_count": 1,
    "transaction_date": "2024-03-07",
    "parent_transaction_id": null
  },
  "ts_ms": 1795926193710,
  "source": {
    "company": "bank-harborstone",
    "db": "bank_harborstone",
    "schema": "banking",
    "table": "transactions",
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
| Kafka (MSK) | topic `bank-harborstone.banking.transactions` (one per table) | message key = primary key `{"transaction_id":5120}` → same partition | Master tables (`branches`, `customers`, `accounts`, `loans`, `employees`, `customer_profiles`, `customer_addresses`, `products`, `account_profiles`, `account_holders`, `merchants`, `loan_terms`) are **compacted** topics (latest value per key); a delete is followed by a **tombstone** (null value). Transaction topics keep 7 days. |
| SQS FIFO | `bank-harborstone-changes.fifo` | `MessageGroupId = transactions:5120` | Each message processed by one worker, then deleted. 3 failures → dead-letter queue. |
| SQS Standard | `bank-harborstone-changes` | none (best effort) | At-least-once, may arrive out of order: sort by `seq`. |
| Kinesis | `bank-harborstone-changes` (one stream, 2 shards) | partition key `transactions:5120` → same shard | Plain log, no compaction. Consumers keep checkpoints (KCL: in DynamoDB). |

**Safe order inside each micro-batch:** inserts parent-first, then updates, then deletes child-first. A consumer that applies events in the order received never breaks a foreign key.

### Flow 4 — Stream → data lake (archive to S3)

Kafka, SQS and Kinesis are not long-term storage. To keep history for analytics, events are written to S3 as files, partitioned by table, date and hour:

```text
 Kafka   ─ Kafka Connect S3 sink style ─► stream/<format>/transactions/date=2024-03-07/hour=14/transactions+<partition>+<offset>.parquet
 SQS     ─ SQS-triggered Lambda style  ─► sqs/<queue>/<format>/transactions/date=…/hour=…/…
 Kinesis ─ Amazon Data Firehose style  ─► kinesis/<format>/transactions/date=…/hour=…/…
```

- **Commit after write.** The archiver saves its position (Kafka offset, Kinesis checkpoint, SQS delete) only **after** the file is safely in S3. If it crashes, it redoes the work: **at-least-once**, never lost. Duplicates are removed later using `seq`.
- **Logs vs queue:** Kafka and Kinesis keep the messages, so you can delete the archive and rebuild it. Archiving SQS **empties the queue**.
- `date=`/`hour=` folders are **Hive-style partitions**: Athena, Spark and DuckDB turn them into columns, so a query for one day reads only that day's files.

```sql
-- DuckDB, straight from Floci's S3 (see the Docker README for the SET lines)
SELECT change_type, count(*)
FROM read_parquet('s3://bank-harborstone-landing-zone/stream/parquet/transactions/*/*/*.parquet', hive_partitioning = true)
GROUP BY change_type;
```

### Flow 5 — Event-driven ingestion: S3 → SQS → loader

Every new file in the landing zone sends an S3 "object created" event to `bank-harborstone-landing-events`. A loader receives the message, loads the file named in it (bucket + key), then deletes the message. No polling, no schedule: **the file's arrival triggers the load**. If the loader fails 3 times, the message goes to the dead-letter queue for someone to inspect.

### Flow 6 — Through the lake zones: landing → raw → curated → analytics

AWS Control Tower fills the **landing** zone. Moving data through the other zones is the students' own job (Glue, Spark, Athena, DuckDB or Python):

| Step | From → to | What happens | Harborstone example |
|---|---|---|---|
| Ingest | landing → raw | Copy as received, add load metadata (file name, load time). Never change the data. | `aws s3 cp s3://bank-harborstone-landing-zone/csv/ s3://bank-harborstone-raw/csv/ --recursive` |
| Clean & conform | raw → curated | Fix types, trim and standardise text, de-duplicate on `seq`, apply deltas (latest row per key, drop deleted keys), validate FKs. Store as Parquet. | `reference = UPPER(TRIM(...))`; one current row per `transaction_id`; reversals flagged |
| Model | curated → analytics | Build report-ready tables: facts and dimensions (a **star schema**) and pre-aggregated summaries. | the star schema below |

```text
                   dim_date
                      │
 dim_branch ── dim_account ── fact_transaction        grain: one transaction
                      │                                measures: amount, unit_count
 dim_customer ── fact_loan                             grain: one loan (or a monthly loan snapshot)
                                                       measures: principal, annual_rate
```

---

## 6. How the reports work

There are two kinds of reports. Be ready to talk about both.

### 6a. Business reports (what managers read)

They run on the curated / analytics data (Athena, DuckDB) or on the RDS copy (SQL). The logic is the same. Examples in Postgres SQL on the RDS copy (`localhost:7001`, database `bank_harborstone`):

**1. Monthly transactions by branch city**

```sql
SELECT date_trunc('month', t.transaction_date)::date AS month,
       b.city,
       count(*)                                         AS transactions,
       sum(t.amount)                                    AS total_amount,
       count(*) FILTER (WHERE t.status <> 'Closed')     AS not_closed
FROM banking.transactions t
JOIN banking.accounts a ON a.account_id = t.account_id
JOIN banking.branches b ON b.branch_id = a.branch_id
GROUP BY 1, 2
ORDER BY 1, 2;
```

**2. Lending exposure per customer (no fan-out)**

```sql
WITH loan_totals AS (
  SELECT customer_id, count(*) AS loans, sum(principal) AS principal,
         sum(principal * annual_rate) / sum(principal) AS weighted_rate
  FROM banking.loans GROUP BY customer_id),
txn_totals AS (
  SELECT a.customer_id, count(*) AS transactions
  FROM banking.transactions t JOIN banking.accounts a ON a.account_id = t.account_id
  GROUP BY a.customer_id)
SELECT c.customer_id, c.customer_name,
       coalesce(l.loans, 0) AS loans, coalesce(l.principal, 0) AS principal,
       round(l.weighted_rate, 2) AS weighted_rate, coalesce(x.transactions, 0) AS transactions
FROM banking.customers c
LEFT JOIN loan_totals l ON l.customer_id = c.customer_id
LEFT JOIN txn_totals  x ON x.customer_id = c.customer_id
ORDER BY principal DESC;
```

Each path is aggregated in its own CTE **before** the join. Joining customers → loans and customers → accounts → transactions in one query would repeat each loan once per transaction and inflate the exposure. The weighted rate weights each loan's rate by its principal.

**3. Dormant accounts (an anti-join)**

```sql
SELECT a.account_id, a.account_number, a.region
FROM banking.accounts a
WHERE NOT EXISTS (SELECT 1 FROM banking.transactions t WHERE t.account_id = a.account_id);
```

**Other reports the business asks for**

| Report | Logic in one line |
|---|---|
| Pending backlog by region | `transactions` → `accounts`, `WHERE status = 'Pending'`, group by `region` |
| Reversal chains | recursive CTE on `parent_transaction_id` |
| Posting delay | `posted_at - transaction_date` per transaction type |
| Top customers by activity | `count(*)`, `sum(amount)` per customer, `DENSE_RANK()` |
| Customers with both accounts and loans | EXISTS on both child tables |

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
 Run report (page) ──POST /api/companies/bank-harborstone/stream/report──► control-tower-api
        │                                                    runs stream_report.report() in the background
        ▼
 1. Kafka:   boto3 "kafka" client → find cluster tinitiate-msk → get bootstrap brokers
             confluent-kafka consumer → assign every partition of every bank-harborstone.* topic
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
python clients/stream_report.py bank-harborstone --show 3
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
| **PII, PCI DSS, GLBA, SOX** (real world) | Customer names, emails and account numbers leak; nobody can prove who changed a figure | Encrypt at rest and in transit (KMS, TLS), mask account numbers and emails in analytics, least-privilege IAM, audit trails (CloudTrail), keep the raw zone immutable for audit, never log full account numbers. |

---

## 8. Interview kit

> **Be honest about where you did this.** Say it was a hands-on project on a simulated AWS environment during your training. Interviewers respect that, and the depth below is what they are actually testing.

### The 60-second pitch

> "I worked on a data platform for a retail bank. The source was the core banking database: branches, customers, accounts, transactions and loans, with transactions as the main fact. Batch: a full load and then daily delta files of inserts, updates and deletes land in an S3 landing zone and are loaded into RDS Postgres parent-first, one transaction per batch, so foreign keys always hold and reruns are safe. Real time: every change is published as a CDC event to Kafka on MSK, SQS and Kinesis, keyed by the primary key so each account's changes stay in order, then archived to S3 by date and hour. Reports cover monthly volumes by branch, dormant accounts, and lending exposure per customer, built so loan principal is never multiplied by transaction counts, plus pipeline reports that reconcile counts end to end."

### The 2-minute deep dive (whiteboard order)

1. **Business:** what Harborstone does; the flow of the business; who reads the reports.
2. **Model:** draw the 19 tables; say the grain of `Transactions`; masters vs transactions.
3. **Batch flow:** source → S3 landing (initial + deltas, manifest) → RDS (COPY, parent-first, one transaction per batch).
4. **Streaming flow:** CDC events → Kafka / SQS / Kinesis → archive to S3 (`date=`/`hour=`).
5. **Lake zones:** landing → raw → curated (dedupe, apply deltas) → analytics (star schema).
6. **Reports:** one business report (report 1 above), one pipeline report (stream report, reconciliation).
7. **Reliability:** at-least-once + dedupe on `seq`, ordering by key, DLQ, idempotent reloads.

### Questions you will be asked, with model answers

**Q: How did you calculate exposure without double counting?**
Loans and transactions are two separate one-to-many paths from the customer. I aggregate each one in its own CTE (total principal per customer, transaction count per customer) and only then join them. Joining the raw tables first would repeat each loan once per transaction.

**Q: How do you handle reversals?**
A reversal is its own transaction that points to the original through `parent_transaction_id`. Reports either net them out or show them separately; a recursive CTE walks the chain.

**Q: Why would a bank want CDC instead of nightly files?**
Fraud and AML checks need to see a transaction within seconds. The nightly batch is still useful for the warehouse, month-end reporting and reprocessing.

**Q: What is the grain of your main fact table?**
One row per one money movement on one account.

**Q: How did you handle incremental loads?**
Each delta file carries `change_type`, `change_ts` and `batch_id`. We apply a batch in one transaction: inserts parent-first, updates by primary key keeping the last one, deletes child-first. Batches are applied in order and recorded, so re-running is safe.

**Q: Why load parents first and delete children first?**
Because of foreign keys. `TransactionStatusHistory` needs its `Transactions` row to exist, and `Transactions` needs its master rows. Deleting in the other direction would leave orphans or be rejected.

**Q: What is CDC and why use it instead of daily files?**
Change data capture publishes each insert, update and delete as an event, usually by reading the database log, so other systems get changes in seconds without querying the source. Files are still useful for history and reprocessing.

**Q: Kafka vs Kinesis vs SQS: which would you pick?**
Kafka (MSK) when many teams need the same events and replay matters. Kinesis for an AWS-native log with no brokers, feeding Lambda or Firehose. SQS when each message is a job for exactly one worker, like "load this file". Kafka and Kinesis are logs (reading doesn't delete); SQS is a queue (the consumer deletes).

**Q: How do you keep events for the same row in order?**
The message key is the primary key. Kafka sends the same key to the same partition, Kinesis the same partition key (`transactions:5120`) to the same shard, and SQS FIFO keeps one message group in order. Order is guaranteed per key, not globally.

**Q: How do you handle duplicates?**
All three services deliver at least once. Every event has a sequence number (`source.seq`); the curated layer keeps the latest version per primary key, which makes reprocessing idempotent.

**Q: What happens when a consumer keeps failing on one message?**
On SQS, after 3 receives without a delete the message moves to the dead-letter queue, so the rest keeps flowing; fix the bug and redrive. On Kafka the consumer decides: retry, skip, or write to an error topic.

**Q: What are compacted topics and tombstones?**
A compacted topic keeps only the latest value per key; we used it for master tables like `branches`, `customers`. A tombstone is a message with a null value, sent after a delete, which tells compaction to remove the key.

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
| Source tables | 19 (12 master, 7 transaction) |
| Main event table | `Transactions` (key `TransactionID`) |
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
- [ ] **S3:** Generate two delta batches; open a `transactions` delta file and find an INSERT, an UPDATE and a DELETE.
- [ ] **RDS:** Load initial data from S3, then apply the delta batches; check the RDS **Report** tab.
- [ ] **Kafka, SQS, Kinesis:** create the topics, queues and stream.
- [ ] **Change stream:** publish the snapshot, then **Publish N changes** with 25; **Peek** a `transactions` event and read `op`, `after` and `seq`.
- [ ] **Kafka:** Read next 100 twice; watch the lag go down while the message count stays the same.
- [ ] **SQS:** Receive and delete 10 (count drops for good); Fail one message until it lands in the DLQ; move it back.
- [ ] **Deliver to data lake:** Deliver now from Kafka in Parquet; find `stream/parquet/transactions/date=…/hour=…/`.
- [ ] **Reports:** Run the stream report; explain why Kafka has more messages than SQS.
- [ ] **SQL:** run the business reports in [section 6a](#6a-business-reports-what-managers-read) against RDS (`localhost:7001`).
- [ ] **Explain it:** give the 60-second pitch out loud, then draw the architecture from memory.
