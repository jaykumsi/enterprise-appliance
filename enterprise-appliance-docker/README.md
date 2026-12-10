# Enterprise appliance Docker environment

One Compose file that runs a local AWS emulator and the Tinitiate enterprise-appliance training website. You can do the AWS exercises without an AWS account and without cloud charges.

## What is included

| Service | What it does | URL |
|---|---|---|
| `website` | The [enterprise-appliance](https://github.com/jaykumsi/enterprise-appliance) training site: company pages, SQL assignments and docs, served by nginx | <http://localhost:8081> |
| `floci` | Emulates AWS APIs such as S3, SQS, DynamoDB and Lambda | <http://localhost:4566> |
| Floci UI | Browser dashboard for the emulated AWS resources. Floci starts it on demand (see below) | <http://localhost:4500> |
| `control-tower-api` | Backend for the AWS Control Tower buttons. It creates each company's RDS, S3, DynamoDB, DocumentDB, Kafka (MSK), SQS and Kinesis resources in Floci and streams change events | Reached through the website at `/api/` |
| RDS (Postgres) | The shared RDS instance that Control Tower creates in Floci | `localhost:7001` |
| `dynamodb-admin` | Browser UI for the DynamoDB tables in Floci (the Floci UI has no DynamoDB page) | <http://localhost:8001> |
| `docdb-proxy` | Forwards `localhost:27017` to the DocumentDB (MongoDB-compatible) cluster that Control Tower creates in Floci | `localhost:27017` |
| Kafka (Amazon MSK) | The shared Kafka cluster `tinitiate-msk` that Control Tower creates in Floci (a Redpanda broker, Kafka-compatible) | `localhost:9300` |
| `kafka-ui` | Browser UI for the Kafka topics and messages ([Kafbat Kafka UI](https://github.com/kafbat/kafka-ui), read-only) | <http://localhost:8090> |
| `msk-keeper` | Starts the Kafka broker again after Docker or your machine restarts (Floci doesn't), gives it the fixed name `msk` that Kafka UI connects to, and restarts Kafka UI when the cluster gets a new broker | — |

## Start

This setup lives in the `enterprise-appliance-docker/` folder of the [enterprise-appliance](https://github.com/jaykumsi/enterprise-appliance) repository:

```bash
git clone https://github.com/jaykumsi/enterprise-appliance.git
cd enterprise-appliance/enterprise-appliance-docker
```

Docker Desktop must be running. From this folder, run:

```bash
docker compose up -d --build
```

The first build downloads the website from GitHub, so it takes a few minutes. Later builds are quicker.

Check that everything is running:

```bash
docker compose ps
```

`floci`, `website`, `control-tower-api`, `dynamodb-admin`, `docdb-proxy`, `kafka-ui` and `msk-keeper` should show `Up`. Then open the URLs in the table above. Floci also starts its own containers for the resources Control Tower creates, such as `floci-aws-rds-<id>`, `floci-aws-docdb-tinitiate-docdb` and `floci-aws-msk-<id>`; they appear outside the `tinitiate-aws` group.

### Open the Floci UI

The Floci UI isn't part of the Compose file. Floci starts it itself the first time you ask for it:

1. Open <http://localhost:4566>.
2. Select **Open Floci UI**.

Floci then starts a container named `floci-ui` on port 4500. In Docker Desktop it appears on its own, outside the `tinitiate-aws` group. Leave port 4500 free for it.

## AWS Control Tower

Each company's **AWS Control Tower** tab (for example <http://localhost:8081/domains/bank-harborstone/control-tower.html>) builds that company's data platform on AWS, in Floci. Each service has its own card with the official AWS icon. A button is disabled once its resource exists, and the page always shows the current state.

| Card | Button | What it does |
|---|---|---|
| Amazon RDS | **Create data model (DDL)** | Creates the shared Postgres RDS instance `tinitiate-rds` if it doesn't exist yet, then a database for the company (for example `bank_harborstone`) with all of its tables. |
| Amazon RDS | **Download DDL script** | Downloads the Postgres DDL (`<company>-postgres-ddl.sql`). |
| Amazon RDS | **Load from S3** tab: **Load initial data from S3** | Pick a size that has an initial load in the S3 landing zone. Empties the RDS tables, then COPYs every part file into them, parent tables first, like `aws_s3.table_import_from_s3`. Reads CSV, else zipped CSV, JSON Lines or Parquet (not XML). See [Load RDS from S3](#load-rds-from-s3). |
| Amazon RDS | **Load from S3** tab: **Apply N new delta batches** | Applies the S3 delta batches of the loaded size that RDS doesn't have yet, in order, one transaction per batch. **Delete loaded data** empties the tables so you can load again, for example another size. |
| Amazon RDS | **Python script** tab: **Download rds_load_from_s3.py** | Downloads [`clients/rds_load_from_s3.py`](#load-rds-from-s3) with the company filled in, plus the commands to install its libraries and run it. It does the same load from your machine. |
| Amazon DynamoDB | **Create data model (DDL)** | Creates one table per company table, named `<company>-<table>`. The key is the table's primary key, and each foreign key gets a global secondary index. |
| Amazon DynamoDB | **Download DDL script** | Downloads the CreateTable definitions as JSON (`<company>-dynamodb-ddl.json`). |
| Amazon DynamoDB | **Browse tables** | Opens DynamoDB Admin. |
| Amazon DocumentDB | **Create data model (DDL)** | Creates the shared DocumentDB cluster `tinitiate-docdb` if it doesn't exist yet, then a database for the company with one collection per table. Each collection has a validator built from the table's columns (types, required fields, allowed values), a unique index for each unique constraint and an index for each foreign key. |
| Amazon DocumentDB | **Download DDL script** | Downloads a mongosh script that recreates the collections, validators and indexes (`<company>-documentdb-ddl.js`). |
| DynamoDB and DocumentDB | **Load initial data** | Loads the initial load for the chosen data size (see [Data sizes and loads](#data-sizes-and-loads)). The size is then fixed for that company. |
| DynamoDB and DocumentDB | **Apply delta batch N** | Applies the next delta batch with the number of records picked on the slider. New rows are added, changed rows replace the old ones, and deleted rows are removed. You can apply as many batches as you like, after the initial load. Tick formats under **Also export this batch as files** to save the batch as files too (CSV is ticked by default). Untick them all to load the database only. |
| DynamoDB and DocumentDB | **Download** (in the batch history) | Downloads an exported batch as a .zip, laid out as `<format>/<table>/part-NNNNN.<ext>` with a `_manifest.json` per format. It appears only for batches that were exported. |
| DynamoDB and DocumentDB | **Delete loaded data** | Asks first, then deletes every row in the company's tables, all its delta batches and their exported files. The tables, indexes and validators stay, so you can pick a size and select **Load initial data** again. |
| Amazon S3 | **Create landing-zone bucket** | Creates `s3://<company>-landing-zone`. |
| Amazon S3 | **Create folders + data** (one per format) | Writes the initial load for the chosen size as part files under `<format>/<size>/initial/<table>/part-NNNNN.<ext>`, plus a `_manifest.json`. Formats: zipped (CSV in a .zip), CSV, Parquet, JSON Lines and XML. |
| Amazon S3 | **Generate delta batch N** | Writes the next delta batch, with the number of records picked on the slider, on top of the chosen size's initial load. It's written only in the formats you tick above the slider (any format that has that initial load), under `<format>/<size>/delta/batch-NNNN/<table>/`. You can generate as many batches as you like. |
| Amazon S3 | **Download** | Downloads one format's initial load, or one delta batch, as a .zip. |
| Amazon S3 | **Delete** (next to a created format) | Asks first, then deletes that format's initial load for the chosen size, so you can create it again. Delta batches stay while another format still has that size's initial load. Deleting the last one also deletes that size's delta batches, and the next delta starts again at batch 1. |
| Amazon S3 | **Add zone buckets (raw · curated · analytics)** | Creates the data-lake zone buckets `s3://<company>-raw`, `<company>-curated` and `<company>-analytics` next to the landing zone. Loads still go to the landing zone; the zones are for students' own jobs (Glue, Athena, Spark). **Delete zone buckets** asks first, then deletes them and every file in them. See [Zone buckets](#zone-buckets). |
| Amazon S3 | **Report** tab | The bucket report: totals (buckets, objects, size, records), each bucket with its objects, size and records, records per table (initial and delta, per size) and the load folders. See [Bucket report](#bucket-report). |
| Amazon MSK · Kafka | **Create Kafka topics** | Starts the shared Kafka cluster `tinitiate-msk` if it doesn't exist yet (a few seconds), then creates one topic per table, `<company>.<schema>.<table>`, with 3 partitions. Master tables get compacted topics; transaction tables keep messages for 7 days. |
| Amazon MSK · Kafka | **Browse topics** | Opens Kafka UI on the company's topics: messages, partitions, offsets, consumer groups and topic settings. |
| Amazon MSK · Kafka | **Read next 100** / **Read next 1,000** | Sample consumer: reads the next messages from the company's topics as consumer group `<company>-sample-consumer` and commits how far it got. The card shows what it read and, per partition, the committed offset, the end offset and the lag. Each click carries on from there, and the group appears on Kafka UI's **Consumers** page. **Reset consumer group** starts it again from the first message. |
| Amazon MSK · Kafka | **Peek** (next to a topic) | Shows the newest 5 messages of the topic: partition, offset, key and value. An open peek refreshes whenever the page reloads its status. |
| Amazon SQS | **Create SQS queues** | Creates a Standard queue `<company>-changes`, a FIFO queue `<company>-changes.fifo` and a queue `<company>-landing-events`, each with a dead-letter queue (messages move there after 3 failed receives). If the S3 bucket exists, its new files start sending events to the landing-events queue; otherwise that happens when you create the bucket. The card shows each queue's **waiting** and **in flight** messages (see [Consuming the data](#consuming-the-data)). |
| Amazon SQS | Sample consumer: **Receive and delete 10 / 100** | Works like a worker on the picked queue: receives messages (10 per call), then deletes them so nobody gets them again. The card shows what it read, per table and change type (or the S3 files, for the landing-events queue). |
| Amazon SQS | Sample consumer: **Fail one message** | Receives the queue's next message without deleting it, as a consumer that keeps crashing would. After 3 tries SQS moves it to the queue's dead-letter queue. The move happens on the next receive, which counts as a try for the message after it. |
| Amazon SQS | Sample consumer: **Move messages back** (for a dead-letter queue) | Moves every message in the dead-letter queue back to its original queue (redrive), for example after fixing the consumer. |
| Amazon SQS | **Peek** (next to a queue) | Shows the newest 5 waiting messages without receiving them, so they stay in the queue. |
| Amazon Kinesis Data Streams | **Create data stream** | Creates the company's stream `<company>-changes`, with 2 shards and 7-day retention. |
| Amazon Kinesis Data Streams | **Peek** | Shows the newest 5 records: shard, sequence number, partition key and change event. |
| Amazon Kinesis Data Streams | Sample consumer: **Read next 100 / 1,000** | Works like the Kinesis Client Library (KCL): reads each shard after its checkpoint, then saves the new checkpoint in a DynamoDB lease table, `<company>-kinesis-sample-consumer`. The card shows each shard's records read, checkpoint and records left. **Reset checkpoints** deletes the lease table, so it starts again from the oldest record. |
| Real-time change stream | **Publish snapshot** | Publishes every row of the starting data (Small ~200, Medium ~2,000 or Large ~10,000 records) as read events to the ticked destinations: Kafka topics, the SQS Standard queue, the SQS FIFO queue and the Kinesis data stream. |
| Real-time change stream | **Publish N changes** (slider: 1 to 10,000) | Sends exactly that many inserts, updates and deletes to the ticked destinations, at the picked rate, then stops. Each queue gets exactly that many more messages, which makes it easy to demo a queue holding, say, 25 messages. |
| Real-time change stream | **Start stream** / **Stop stream** | Sends inserts, updates and deletes at the picked rate (1 to 1,000 events per second) for 1, 5, 15 or 60 minutes, or until you stop it. While it runs, the message counts on the Kafka, SQS and Kinesis cards update every 5 seconds. See [Real-time streaming](#real-time-streaming). |
| Real-time change stream | **Deliver now** (Kafka panel) / **Kafka → S3** every minute | Writes the change events from Kafka to the landing-zone bucket under `stream/<format>/`, as JSON Lines, CSV and/or Parquet files per table, date and hour. **Delete files** (Kafka panel) removes the files so the archive can be rewritten, for example in other formats. See [Deliver to data lake](#deliver-to-data-lake). |
| Real-time change stream | **Deliver now** (SQS panel) / **SQS → S3** every minute | Receives the messages of the picked SQS change queue (Standard or FIFO), writes them to the landing-zone bucket under `sqs/<queue>/<format>/`, then deletes them from the queue. This empties the queue. **Delete files** (SQS panel) removes the files. See [From SQS](#from-sqs). |
| Real-time change stream | **Deliver now** (Kinesis panel) / **Kinesis → S3** every minute | Like Amazon Data Firehose: writes the Kinesis records to the landing-zone bucket under `kinesis/<format>/`. **Delete files** (Kinesis panel) removes the files and checkpoints so the archive can be rebuilt. See [From Kinesis](#from-kinesis). |
| Amazon MSK · Kafka, Amazon SQS, Kinesis | **Report** tab: **Run report** | Runs the client program [`clients/stream_report.py`](#client-program-count-what-has-been-published) in the background. One run fills all three Report tabs: messages per Kafka topic and partition (with snapshot, insert, update, delete and tombstone counts) and the newest messages; waiting, in-flight and delayed messages per SQS queue; records per Kinesis shard and table and the newest records. Read-only. |
| Real-time change stream | **Reset stream** | Asks first, then empties the company's topics, queues and Kinesis stream, deletes the S3 archives, the demo consumer groups and the Kinesis lease table, and forgets the snapshot, so you can publish a new one. |

Kafka, SQS, Kinesis and the change stream are explained in [Real-time streaming](#real-time-streaming).

**Layout.** The page opens on the **Overview**: first **Batch ingestion** (Amazon RDS, DynamoDB, DocumentDB, Amazon S3), then **Real-time ingestion** (MSK · Kafka, Amazon SQS, Kinesis, Change stream), with a tile per service showing whether it's set up and its key numbers. Select a tile, or a service in the fixed menu on the left, to show just that service, so each fits on one screen. **Overview** at the top of the menu brings you back. A dot next to each name shows its state: green when created, purple and pulsing while a job runs, grey when not created yet. On narrow screens the menu moves above the service.

**Sub-tabs.** Longer services are split into sub-tabs under the main tabs:

| Service | Control Tower sub-tabs | Report sub-tabs |
|---|---|---|
| DynamoDB, DocumentDB | Data model · Initial load · Delta loads | — |
| Amazon S3 | Buckets · Initial load · Delta loads | Buckets · Records per table · Folders |
| MSK · Kafka | Topics · Sample consumer | Topics · Newest messages |
| Amazon SQS | Queues · Sample consumer | — |
| Kinesis | Data stream · Sample consumer | Shards · Per table · Newest records |
| Change stream | 1 · Snapshot · 2 · Change stream · 3 · Deliver to data lake | Recent runs · Deliveries to S3 |

A job's progress bar shows at the top of its service, whichever sub-tab is open. The page remembers the service, tab and sub-tabs you last picked.

**Two tabs on every card,** in the strip under its header. **Control Tower** (sliders icon) has the card's buttons. **Report** (chart icon) shows counts for what's there now, in compact tables:

| Card | Report |
|---|---|
| Amazon RDS | Tables found, rows and size per table (after **Load from S3**), columns, foreign keys, and the database size. |
| Amazon DynamoDB | Items per table, key, indexes, and the initial load and delta batches applied. |
| Amazon DocumentDB | Documents, size and indexes per collection, the data size, and the loads applied. |
| Amazon S3 | The [bucket report](#bucket-report). |
| Amazon MSK · Kafka, Amazon SQS, Kinesis | The parts of the [stream report](#client-program-count-what-has-been-published): select **Run report** on any of the three. |
| Real-time change stream | Snapshot rows, change events (inserts, updates, deletes), held-back changes, recent runs, and the files and events in the three S3 archives. |

The RDS, DynamoDB, DocumentDB and S3 reports count when you open the tab, again with **Refresh**, and again after any load finishes. The page remembers which tab each card shows.

Loads, deletes, snapshots, streams and archive runs work in the background with a progress bar, so you can leave the page while they run. Only one at a time runs per company and service.

### How the data model is translated

The company scripts are written for SQL Server, which Floci's RDS doesn't run. Control Tower translates them to Postgres: names become snake_case (`BranchID` becomes `branch_id`), and types, keys, unique constraints, checks and defaults are converted. The original T-SQL scripts are still on the website under `domains/<company>/sql/`.

### Data sizes and loads

Record counts are totals across all of a company's tables.

| Initial load | S3 and DocumentDB | DynamoDB | Files per big table (S3) |
|---|---:|---:|---:|
| Small | about 200 | about 50 | 1 |
| Medium | about 100,000 | about 500 | 10 |
| Large | about 1,000,000 | about 5,000 | 100 |

Each company's data is its full source system: every table in `domains/<company>/sql/full/` on the website (16 to 19 tables per company, the SQL course's tables plus the ones a real system has around them).

- **Master tables stay small.** These are tables without dates, such as customers, products, branches and accounts. Three kinds of table with dates are master tables too:
  - reference data whose dates describe the thing itself: employees (hire date), stores and clinics (opening date), drivers, advisors, and coupons, promotions, insurance coverages and loyalty memberships (validity window);
  - one-to-one tables that describe a master row, such as a customer's profile or a product's specs. Their key is the master row's key. A new profile always belongs to a customer the same batch inserts.
- **Transaction tables grow.** These are tables with dates (orders, transactions, encounters, shipments, price history) and the tables that belong to them (order items, payments, status history). Each table grows in proportion to its size in the sample data, so orders grow fast and safety incidents slowly. A child row with no parent (a stock movement without a production order) grows as an event of its own.
- **Large example:** Harborstone Bank's Large load is 999,650 transactions with only 50 branches, 100 customers, 100 accounts and 100 loans.
- **Small and Medium datasets that fit in the company's sample data** (`sql/full/data_setup.sql`) are cut from it, keeping only the master rows they use. A second link to a transaction row that isn't in the cut (an order line's batch) is emptied, or the row is left out when the link is required.
- **Bigger sizes add generated rows.** Each generated row is a copy of a real transaction with a new ID and rebuilt references (for example `BAN-20231007-989704`). Its dates move back one to three years, so the data covers several years of history. A copied order brings its own order items and payments.
- **Part files.** Big tables are split into 10 or 100 files, with at least 1,000 records per file. Small tables stay in one file. Each load folder has a `_manifest.json` that lists every file with its table, row count and size.

**Delta batches** recur. Each click adds the next batch (1, 2, 3 and so on), sized by the slider: 10 to 1,000,000 records for S3 and DocumentDB, and 10 to 5,000 for DynamoDB.

Each batch mixes all three kinds of change, so you can show students full CRUD (create, read, update, delete). **Every table, and so every table's delta file, gets at least one insert, one update and one delete in every batch.** Very small batches (10 records) can come out a little larger than the slider, to make room for that.

- **About 70% inserts (new rows).** Mostly new transactions with their child rows. Every master table gets at least two new rows too, capped at about 2% of the table per batch. A new row whose unique key is a combination of master rows (one count per warehouse and product, one address per customer and type) uses a master row inserted in the same batch, so it never repeats a combination from an earlier batch.
- **About 20% updates.** These are rows from anywhere in the initial load, including generated rows, with one value changed. The value is a status if the table has one; otherwise an amount, a count, a yes/no flag, a text value such as a region or city taken from another row, or else a date moved a few days later. The change always passes the table's CHECK constraints: a return is only Refunded with a refund amount, a missed loan payment has no paid date. Tables with nothing to change but keys (a shipment's assignment of vehicle and driver) get no updates.
- **About 10% deletes.** No delete ever leaves a foreign key pointing at a missing row:
  - **Transaction tables** (orders, encounters, shipments, payments, ...): a row is deleted together with its child rows, like a cancelled order with its order items and payments. A row that another row points to sideways (for example a transaction that a reversal refers to) is never deleted.
  - **Master tables** (customers, products, branches, ...): only rows that an earlier batch inserted and that nothing uses yet, like a customer who never ordered. Batch 1 has none yet, so it inserts one such row and deletes it again at the end of the batch.
  - **Small datasets:** at most half of a table's initial rows are ever deleted. After that, deletes (and, if needed, updates) use rows that earlier batches inserted.
  - **Deleted rows:** a deleted row carries its last values, so students can see what was removed. It's never updated or deleted again by a later batch.
- **Batch dates.** A batch's data date is the day after the previous batch's.
- **Extra columns.** Delta rows have `change_type` (`INSERT`, `UPDATE` or `DELETE`), `change_ts` and `batch_id`.
- **Applying a batch** to a copy of the data (for example in Postgres with foreign keys):
  1. Insert the `INSERT` rows, parent tables first.
  2. Replace the `UPDATE` rows by primary key.
  3. Delete the `DELETE` rows by primary key, child tables first.

  Within one file, rows are in the order they happened, so a row can be inserted and then deleted, or updated and then deleted, in the same batch.
- **File size.** S3 delta files hold up to 10,000 records each.

Every load keeps all keys, unique constraints, checks and foreign keys valid. S3, DynamoDB and DocumentDB each keep their own batch numbering and IDs.

**How long loads take** (one company, on a typical laptop):

| Load | Time |
|---|---|
| S3, 1,000,000 records, CSV or Parquet | about 30 seconds |
| S3, 1,000,000 records, XML | about 40 seconds |
| DocumentDB, 100,000 records | about 10 seconds |
| DynamoDB, 5,000 records | about 2 seconds |
| A delta on a Medium or Large dataset | at least 5–20 seconds |

Deltas on Medium and Large datasets take that minimum even when small: choosing which generated rows to update means rebuilding the initial load in memory.

#### Zone buckets

**Add zone buckets** creates three more buckets next to the landing zone, the usual data-lake layers:

| Bucket | Zone | Holds |
|---|---|---|
| `<company>-landing-zone` | landing | Files as they arrive: the loads and the stream archives. |
| `<company>-raw` | raw | The data kept as received, for example copied from the landing zone. |
| `<company>-curated` | curated | Cleaned, typed and de-duplicated data, with the deltas applied. |
| `<company>-analytics` | analytics | Tables ready for reports and dashboards. |

Control Tower doesn't write to the zones. They are for the students' own jobs, for example `aws s3 cp s3://bank-harborstone-landing-zone/csv/ s3://bank-harborstone-raw/csv/ --recursive`.

#### Bucket report

Select the **Report** tab on the S3 card (once the bucket exists). It counts when the tab opens, again with **Refresh**, and again after a load finishes. It only reads the bucket listings and manifests.

- **Totals.** Buckets, objects, size and records across the company's buckets.
- **Buckets.** The landing zone and each zone bucket, with objects, size and records.
- **Records per table.** Initial and delta (Δ) records per size for every table, plus files and size across all formats.
- **Load folders.** Each initial load and delta batch per format, and the stream archives (`stream/`, `sqs/`, `kinesis/`), with files, size and records.

Records come from each load folder's `_manifest.json`. In the bucket total every format counts, because each format holds its own copy of the rows. **Records per table** counts each load once. Files without a manifest, such as those you copy into a zone bucket, count as objects only (shown as —). The same numbers are at `GET /api/companies/<company>/s3/report` as JSON.

**Disk space.** A Large initial load in all five formats is roughly 1.2 GB per company in the Floci volume: about 140 MB as CSV, 18 MB as Parquet, 30 MB zipped, and 400–550 MB each as JSON and XML. Use `docker compose down -v` or the commands in [Start again](#start-again) to free it.

### Real-time streaming

The **Real-time change stream** card sends the company's data as change events, the way a change data capture (CDC) tool such as Debezium streams a database into Kafka:

1. **Create Kafka topics** (Kafka card), **Create SQS queues** (SQS card) and/or **Create data stream** (Kinesis card).
2. **Publish snapshot** sends every starting row once, as a read event (`op: "r"`). A consumer builds its tables from it.
3. **Start stream** then sends changes as they happen: about 70% inserts, 20% updates and 10% deletes, dated today, at the rate you pick (1 to 1,000 events per second). You can start it again as often as you like; it carries on from where it stopped.
   Or use the **Or publish an exact number of changes** slider and **Publish N changes** to send exactly that many (1 to 10,000), for example to put exactly 25 messages in a queue.
4. Watch it: the message counts on the Kafka, SQS and Kinesis cards update every 5 seconds while a stream runs, and **Peek** shows the newest messages.
5. Consume it: with your own code, or with the sample consumers on the Kafka, SQS and Kinesis cards (see [Consuming the data](#consuming-the-data)).
6. Deliver it to the S3 data lake, from Kafka, an SQS queue and/or Kinesis, as JSON Lines, CSV or Parquet (see [Deliver to data lake](#deliver-to-data-lake)).

New to streaming? Read [How it all fits together](#how-it-all-fits-together) first, then follow the [classroom walkthrough](#classroom-walkthrough).

#### How it all fits together

**The story.** A bank's database changes all day: new customers, new transactions, updated loans, closed accounts. Other systems need to know about those changes as they happen: fraud checks, notifications, reports and the data lake. Rather than have every system keep querying the database, each change is published once, as a small message called a **change event**. Capturing changes this way is called **change data capture (CDC)**. In real companies a tool such as Debezium or AWS DMS reads the database's log and publishes the events. Here, the **Real-time change stream** card plays both parts: it invents realistic changes and publishes them.

The events can go to three AWS services, and the page lets you send the same events to all three so students can compare them:

```text
                                   ┌─► Kafka (Amazon MSK)     one topic per table, 3 partitions ─► consumer groups, Kafka UI,  archive → s3://<bucket>/stream/
 Change stream card                │
 (inserts, updates, deletes) ──────┼─► SQS                    Standard + FIFO queue ─────────────► workers that delete messages, archive → s3://<bucket>/sqs/
 as change events                  │
                                   └─► Kinesis Data Streams   one stream, 2 shards ──────────────► KCL consumers,             archive → s3://<bucket>/kinesis/

 Landing-zone bucket ── every new file ──► SQS landing-events queue ──► "a file arrived" worker (for example, a loader)
```

**The one idea to teach first: a log versus a queue.**

- **Kafka and Kinesis are logs.** Think of a ledger book or a TV recording. New messages are added to the end and **stay there** (here for 7 days). Every reader keeps its own bookmark: an **offset** in Kafka, a **checkpoint** in Kinesis. Reading moves your bookmark but doesn't erase anything, so ten different systems can read the same messages, and a reader can rewind and read them again.
- **SQS is a queue.** Think of the ticket rail in a restaurant kitchen. A worker takes a ticket, cooks the order and throws the ticket away. Each message is handled by **one** worker and then **deleted**. If the worker drops it (doesn't delete it within 30 seconds), the ticket goes back on the rail. After 3 failed tries it goes to the **dead-letter queue**, the "problem tray" someone looks at later.

Everything else follows from that:

| Question | Kafka | Kinesis | SQS |
|---|---|---|---|
| Where messages go | Topic → **partition** (3 per topic) | Stream → **shard** (2 per stream) | Queue (FIFO: **message group**) |
| What picks the place | Message key = primary key | Partition key = `<table>:<id>` | FIFO group = `<table>:<id>` |
| Why that matters | All changes to one row stay in order | All changes to one row stay in order | FIFO: all changes to one row stay in order |
| After reading | Still there | Still there | Deleted by the consumer |
| Reader's position | Offset per partition, kept by Kafka for the **consumer group** | Checkpoint per shard, kept by the consumer (KCL: in DynamoDB) | None needed: what's left is what's not done |
| Many independent readers? | Yes, one group each | Yes | No: one queue per reader (fan out with SNS) |
| Who runs it in AWS | Amazon MSK (you choose brokers) | Fully managed (you choose shards) | Fully managed (nothing to size) |
| Typical use | Company-wide event backbone, CDC | Clickstream, IoT, logs, CDC that stays inside AWS; feeds Lambda and Firehose | Background jobs, decoupling one service from another, "a file arrived" events |

**Where S3 comes in.** None of the three services is long-term storage. To keep the history for analytics, events are copied into the landing-zone bucket as files (JSON Lines, CSV or Parquet). That's what the **Deliver to data lake** section does, and it works the way real tools do: the Kafka Connect S3 sink for Kafka, an SQS-triggered Lambda for SQS, and Amazon Data Firehose for Kinesis. Data is **in S3 only after it has been archived**. Streaming alone doesn't write to S3.

**The landing-events queue** shows the other direction: S3 → SQS. Every new file in the bucket (the S3 card's files and the archive files) sends an "object created" event to `<company>-landing-events`. A loader would receive that event, load the file named in it, and delete the message. That's the usual event-driven way to ingest files.

**Which one would a company choose?** Usually one, not all three:
- **Kafka (MSK):** many teams need the same events, you want to replay history, or you already use the Kafka ecosystem (Kafka Connect, Debezium, Flink).
- **Kinesis:** you want a log with no brokers to manage, and the consumers are AWS services (Lambda, Firehose, Managed Flink).
- **SQS:** each message is a job that exactly one worker should do, such as sending an email or loading a file. There's no replay and no history.

#### Classroom walkthrough

Use one company, for example Harborstone (`bank-harborstone`). Each step says what to click, what to look at, and the idea it shows.

1. **Create the destinations.** On the Kafka card select **Create Kafka topics**, on the SQS card **Create SQS queues**, and on the Kinesis card **Create data stream**. Also create the S3 bucket.
   - *Look:* **Browse topics** (Kafka UI) shows one empty topic per table. The SQS card shows 6 queues (3 queues plus their dead-letter queues). The Kinesis card shows 2 shards.
   - *Idea:* a topic, queue or stream is just a place to put messages; it starts empty.
2. **Publish the snapshot.** On the change stream card, pick **Small**, tick all four destinations, then select **Publish snapshot**.
   - *Look:* about 200 messages appear on every card. In Kafka UI, open a topic, then **Messages**: every message has `"op": "r"`.
   - *Idea:* the snapshot is the starting state of the database. A consumer that starts from scratch builds its tables from the snapshot, then applies the changes.
3. **Start the stream.** Pick a slow rate (10 per second), 1 minute, and select **Start stream**.
   - *Look:* the counts rise every 5 seconds. **Peek** shows `c` (insert), `u` (update) and `d` (delete) events with `before` and `after`.
   - *Idea:* each message is one row change. In Kafka UI, search a topic for one key (for example `"loan_id":66`): all its changes are in the same partition, in order. A Kinesis record's partition key (`loans:66`) does the same for shards.
4. **Read from Kafka.** On the Kafka card, select **Read next 100** twice.
   - *Look:* per partition, the committed offset moves forward and the **lag** goes down. The topic's message count **doesn't** go down. Kafka UI's **Consumers** page now lists `<company>-sample-consumer`.
   - *Idea:* reading a log doesn't remove anything. **Reset consumer group** rewinds the bookmark and you can read the same messages again. A second group would read everything independently.
5. **Read from Kinesis.** On the Kinesis card, select **Read next 100**.
   - *Look:* each shard's checkpoint and records left. Open DynamoDB Admin (**Browse tables** on the DynamoDB card) and the table `<company>-kinesis-sample-consumer`: one item per shard, holding the checkpoint.
   - *Idea:* the same as Kafka, but Kinesis doesn't keep the bookmark for you; the consumer stores it (the KCL uses DynamoDB).
6. **Work through SQS.** Tip: note the **waiting** count, then select **Publish N changes** with the slider at 25: the queue grows by exactly 25. On the SQS card, **Peek** the Standard queue, then select **Receive and delete 10**.
   - *Look:* **waiting** drops by 10, for good. Peek doesn't change the count; receiving and deleting does.
   - *Idea:* a queue is a to-do list; done work is removed.
   - Then select **Fail one message** a few times. The message ends up in `<company>-changes-dlq`. Pick the dead-letter queue and select **Move messages back** (redrive).
   - *Idea:* failures don't block the queue; they're set aside for later.
7. **Deliver to the data lake.** In **3 · Deliver to data lake**, tick **JSON Lines** and **Parquet**, then select **Deliver now** on the Kafka panel, **Deliver now** on the Kinesis panel and **Deliver now** on the SQS panel.
   - *Look:* in the Floci UI's S3 page, the bucket has `stream/`, `kinesis/` and `sqs/` folders, split by table, `date=` and `hour=`. The Kafka and Kinesis counts are unchanged, but the archived SQS queue is now **empty**.
   - *Idea:* logs can be archived again and again; a queue is emptied by whoever consumes it. Query the Parquet files with the DuckDB example in [Deliver to data lake](#deliver-to-data-lake).
8. **See the file events.** Peek the `<company>-landing-events` queue.
   - *Look:* one S3 event per archive file just written, naming the bucket and key.
   - *Idea:* S3 → SQS is how a pipeline learns that a new file has arrived.
9. **Start again.** Select **Reset stream** to empty everything and run the class again.

**Questions students usually ask**
- *Why are SQS messages still "waiting"?* Nobody has received and deleted them yet. They stay until a consumer (or the SQS archive) deletes them, or until they expire after 4 days.
- *Why does the Kafka count never go down?* Because it's a log: messages are removed only by retention (7 days) or compaction, never by reading.
- *Is the stream in S3?* Only what you've archived. Kafka, SQS and Kinesis hold the live messages; S3 holds the archived files.
- *Why is every event in Kafka, SQS and Kinesis at once?* Only so that you can compare them here. A real pipeline usually picks one.
- *Can a consumer get a message twice?* Yes, all three deliver at least once: a consumer that crashes before saving its position reads the message again. Use `source.seq` to remove duplicates.
- *Does the order of events matter?* Yes. A loan can't be inserted before its customer, and a customer can't be deleted while its loans remain. The stream sends inserts parent-first and deletes child-first, so a consumer that applies events in the order it receives them never breaks a foreign key (see [How the stream keeps the data valid](#how-the-stream-keeps-the-data-valid)).

#### Change events

Every message, in Kafka, SQS and Kinesis, is the same JSON change event:

```json
{
  "op": "u",
  "before": null,
  "after": {"loan_id": 66, "customer_id": 66, "account_id": 66, "loan_reference": "LN-2024-000066", "principal": 160680, "annual_rate": 4.87},
  "ts_ms": 1795926193710,
  "source": {"company": "bank-harborstone", "db": "bank_harborstone", "schema": "banking", "table": "loans", "snapshot": false, "batch_id": 30, "seq": 1424}
}
```

- `op`: `r` snapshot read, `c` insert, `u` update, `d` delete.
- `after`: the row after the change (null for a delete). `before`: the deleted row, for a delete; null otherwise (as with Postgres' default replica identity).
- Columns are snake_case, like the RDS tables. `source.seq` rises by one with every event.

#### Kafka

- **Topics and keys:** each table has a topic `<company>.<schema>.<table>` with 3 partitions. The message key is the primary key (for example `{"loan_id":66}`), so every change to a row goes to the same partition, in order.
- **Master tables** (customers, accounts, branches) use compacted topics, which keep the latest value per key. Each delete is followed by a tombstone, a message with a null value, that lets compaction remove the key.
- **Transaction tables** keep every message for 7 days.
- **Producer settings:** idempotent, `acks=all`, LZ4 compression, and the Java client's partitioner (`murmur2`), so other clients put a key on the same partition.
- **Message headers:** `op` and `table`.
- **Cluster:** one shared cluster, `tinitiate-msk`, for all companies. Floci runs it as a Redpanda broker (Kafka-compatible) in its own container, `floci-aws-msk-<id>`.

**Kafka UI** at <http://localhost:8090> (the **Browse topics** button) is the easiest way to look around:
- **Topics:** pick one, then **Messages**, to see keys, values, headers, partitions and offsets, and to filter or search them.
- **Consumers:** each consumer group and its lag.
- **Read-only:** topics can't be changed or deleted from it.
- **Topic list refresh:** every 30 seconds, so new topics can take that long to appear.
- **Before the cluster exists:** until the first **Create Kafka topics** click, it shows the cluster as offline.

Connect from your machine with `localhost:9300` (no authentication). For example, with [kcat](https://github.com/edenhill/kcat):

```bash
kcat -b localhost:9300 -L                                              # list topics
kcat -b localhost:9300 -t bank-harborstone.banking.loans -C -o beginning -K '\t'
```

Or in Python (`pip install confluent-kafka`):

```python
from confluent_kafka import Consumer
c = Consumer({"bootstrap.servers": "localhost:9300", "group.id": "my-app", "auto.offset.reset": "earliest"})
c.subscribe(["bank-harborstone.banking.loans"])
while True:
    m = c.poll(1)
    if m and not m.error():
        print(m.key(), m.value())   # value is None for a tombstone
```

Other containers reach the broker at the first address of `aws kafka get-bootstrap-brokers` (for example `floci-aws-msk-d96166:9092`), or at `msk:9092`. The card shows the addresses.

#### SQS

- **Two change queues:** the Standard queue and the FIFO queue get the same events.
  - **Standard** (`<company>-changes`): at-least-once delivery in best-effort order.
  - **FIFO** (`<company>-changes.fifo`): each row's changes are delivered in order, because `MessageGroupId` is `<table>:<id>`. Every message has its own `MessageDeduplicationId`.
- **Landing-events queue** (`<company>-landing-events`): receives an S3 event notification for every new file in the landing-zone bucket. That covers the S3 card's folders (`zipped/`, `csv/`, `parquet/`, `json/`, `xml/`) and the archive folders (`stream/`, `sqs/`, `kinesis/`), but not the `_control_tower/` state files. Each event names the file: bucket, key and size. S3 sends a test event (`s3:TestEvent`) when notifications are set up; Control Tower removes those, so the queue holds only real file events.
- **Dead-letter queues:** each queue has one (`…-dlq`, `…-dlq.fifo`). A message moves there after 3 failed receives.
- **Settings:** messages are kept for 4 days (14 days in dead-letter queues), and a received message is hidden from other consumers for 30 seconds (the visibility timeout).
- **Message attributes:** `op` and `table`.

```bash
aws sqs receive-message --queue-url http://localhost:4566/000000000000/bank-harborstone-changes.fifo \
  --max-number-of-messages 10 --attribute-names MessageGroupId --message-attribute-names All
aws sqs delete-message --queue-url http://localhost:4566/000000000000/bank-harborstone-changes.fifo --receipt-handle <handle>
```

#### Kinesis

Amazon Kinesis Data Streams is AWS's own streaming service. It works much like Kafka: records are kept for a set time (here 7 days), any number of consumers can read them, each at its own pace, and order is kept per key.

| Kinesis | Kafka equivalent |
|---|---|
| Data stream `<company>-changes` (one for all the company's tables) | Topic (here, one per table) |
| Shard (2 here) | Partition |
| Partition key `<table>:<id>` (picks the shard) | Message key |
| Sequence number | Offset |
| Checkpoint in a DynamoDB lease table (Kinesis Client Library) | Committed offset of a consumer group |
| `MillisBehindLatest` (lag as time) | Consumer lag (as a message count) |
| Amazon Data Firehose (delivery to S3) | Kafka Connect S3 sink |

Differences students will notice:
- **No compaction and no tombstones.** A Kinesis stream is a plain log, so a delete is just a record with `op: "d"`.
- **No consumer groups in the service.** A consumer keeps its own checkpoints; the KCL stores them in DynamoDB, one item per shard.
- **Capacity is per shard:** in AWS, about 1 MB/s or 1,000 records/s in per shard. You add shards to scale (or use on-demand mode). Floci doesn't enforce these limits.
- **Emptying a stream** means deleting and recreating it, which is what **Reset stream** does.

Records are written with PutRecords (up to 500 per call) with partition key `<table>:<id>`, so a row's changes stay in order on one shard. Read them from your machine with any AWS SDK (endpoint `http://localhost:4566`):

```python
import boto3, json
k = boto3.client("kinesis", endpoint_url="http://localhost:4566", region_name="us-east-1",
                 aws_access_key_id="test", aws_secret_access_key="test")
stream = "bank-harborstone-changes"
for shard in k.list_shards(StreamName=stream)["Shards"]:
    it = k.get_shard_iterator(StreamName=stream, ShardId=shard["ShardId"], ShardIteratorType="TRIM_HORIZON")["ShardIterator"]
    for r in k.get_records(ShardIterator=it, Limit=10)["Records"]:
        print(shard["ShardId"], r["SequenceNumber"], r["PartitionKey"], json.loads(r["Data"])["op"])
```

```bash
aws kinesis list-shards --stream-name bank-harborstone-changes
aws kinesis get-shard-iterator --stream-name bank-harborstone-changes --shard-id shardId-000000000000 --shard-iterator-type TRIM_HORIZON
aws kinesis get-records --shard-iterator <iterator> --limit 10   # Data is base64-encoded
```

Floci reports `MillisBehindLatest` as 0, so the sample consumer shows the records left to read instead.

#### Consuming the data

Kafka and Kinesis (logs) treat consumers very differently from SQS (a queue), which is the main thing to show students:

| | Kafka | Kinesis | SQS |
|---|---|---|---|
| Reading a message | Doesn't remove it. Any number of consumer groups can read the same messages, each at its own pace. | Doesn't remove it. Any number of consumers can read the stream, each at its own pace. | Hides it for 30 seconds. The consumer deletes it once processed, and then it's gone for everyone. |
| Keeping your place | Each consumer group commits an offset per partition. **Lag** is how many messages it hasn't read yet. | Each consumer saves a checkpoint (sequence number) per shard, with the KCL in a DynamoDB lease table. Lag is `MillisBehindLatest`. | The queue itself is the place: whatever is still waiting hasn't been processed. |
| What the cards show | Messages per topic, which only grows (until retention or compaction). | Records written to the stream. | **Waiting** messages (not received yet) and **in flight** (received, not deleted yet). |
| When processing fails | The consumer decides: retry, skip, or write to its own error topic. | The consumer decides; it doesn't move its checkpoint until it succeeds. | After 3 receives without a delete, SQS moves the message to the dead-letter queue. |
| Ordering | Per partition, so per key (per row). | Per shard, so per partition key (per row). | FIFO: per message group (per row). Standard: best effort. |
| Kept for | 7 days (transaction topics) or latest per key (compacted) | 7 days here (24 hours to 365 days in AWS) | Until consumed, up to 4 days |

So "3,243 waiting" on an SQS queue means nobody has consumed those messages yet. They stay until a consumer deletes them (including the SQS archive), they fail 3 times, they expire after 4 days, or Floci restarts (SQS is kept in memory).

**Sample consumers.** The Kafka, Kinesis and SQS cards each have one, so you can demo this without writing code:
- **Kafka card:** **Read next 100** / **Read next 1,000**.
  - **Group and position:** reads as consumer group `<company>-sample-consumer` and commits how far it got. The card shows what it read and, per partition, the committed offset, end offset and lag. Each click carries on from there.
  - **Reset:** **Reset consumer group** starts it again from the first message.
  - **No rebalance wait:** it assigns the partitions itself rather than subscribing, which avoids the few seconds a group needs to rebalance. Committed offsets and lag are the same; your own consumers should subscribe.
- **Kinesis card:** **Read next 100** / **Read next 1,000** reads each shard after its checkpoint and saves the new checkpoints in the DynamoDB lease table `<company>-kinesis-sample-consumer`, the way the KCL does. Open that table in DynamoDB Admin to see one item per shard. **Reset checkpoints** deletes it.
- **SQS card:** pick a queue, then:
  - **Receive and delete 10 / 100:** works like a worker. The messages are gone afterwards, so use **Peek** if you only want to look.
  - **Fail one message:** receives the next message without deleting it until SQS moves it to the dead-letter queue. The move happens on the next receive, which counts as a try for the message after it, so a later failure can need fewer tries.
  - **Move messages back** (on a dead-letter queue): sends all its messages back to the original queue (redrive).

Kafka UI's **Consumers** page is empty until a consumer group commits an offset. Peeking, Kafka UI's own message view and the stream itself don't create groups. The sample consumer, the Kafka archive to S3 and your own consumers do. (The SQS archive reads SQS, not Kafka, so it doesn't create one.)

#### Client program: count what has been published

[`clients/stream_report.py`](clients/stream_report.py) is a Python client that reports what the Control Tower page has published, per company:

- **Kafka:** finds the `tinitiate-msk` cluster and its bootstrap brokers with boto3 (`kafka` client), then reads every topic from the beginning. It shows messages per topic and per partition, with snapshot, insert, update, delete and tombstone counts, and the newest messages with `--show N`.
- **SQS:** each queue's waiting, in-flight and delayed messages.
- **Kinesis:** reads each shard from the oldest record (`TRIM_HORIZON`), with record counts per shard and per table.

```bash
pip install boto3 confluent-kafka
python clients/stream_report.py                                   # every company
python clients/stream_report.py healthcare-amerimed --show 3      # one company, plus the 3 newest events per topic/stream
python clients/stream_report.py healthcare-amerimed --offsets-only --only kafka   # Kafka counts from offsets only (fast)
python clients/stream_report.py healthcare-amerimed --sqs-consume 10              # receive AND delete 10 SQS messages
```

Things to point out to students:
- **boto3 can't read Kafka messages.** boto3 covers the AWS management API (MSK: list clusters, get the brokers). The messages travel over Kafka's own protocol, so the script uses a Kafka client (`confluent-kafka`) for them. SQS and Kinesis messages are read with boto3 itself.
- **Kafka and Kinesis can be read without changing anything.** The script assigns partitions itself and commits nothing, so it doesn't create a consumer group. For Kinesis it saves no checkpoint.
- **SQS can't be read without side effects.** Every receive counts as a delivery try, and 3 tries move a message to the dead-letter queue. So by default the script shows only counts. `--sqs-consume N` works like a real worker: it receives N messages from `<company>-changes` and deletes them.
- **Kafka has more messages than SQS or Kinesis:** each delete on a Kafka topic is followed by a tombstone. For example, after a 198-row snapshot and 300 changes (52 of them deletes), Kafka has 550 messages, and SQS and Kinesis have 498 each.

**On the page:** **Run report**, on the **Report** tab of the Kafka, SQS or Kinesis card, runs the same script in the `control-tower-api` container, in the background, and shows each service's part on its card (a few seconds). The last report is kept, so it's still there after a reload. Compose copies the script into the API image (`additional_contexts` in `compose.yaml`), so after changing it, run `docker compose up -d --build control-tower-api`.

The script connects to Floci at `http://localhost:4566`. Set `AWS_ENDPOINT_URL`, or `KAFKA_BOOTSTRAP` for the Kafka brokers, to use another endpoint.

#### Deliver to data lake

The **3 · Deliver to data lake** section copies the change events into the company's landing-zone bucket, from Kafka, an SQS queue or Kinesis, so the stream history can be queried later, for example with Athena, Spark or DuckDB. It has one panel per source (Amazon MSK, Amazon SQS, Amazon Kinesis), each showing its S3 folder, what's been delivered, the files, what's still waiting, its last three runs and a **How it works** note.

**Formats** (shared by all three archives): tick any of **JSON Lines**, **CSV** and **Parquet** (JSON Lines is ticked by default). Each run writes every ticked format, and the choice applies to events archived from then on.
- **JSON Lines:** one change event per line, exactly as sent.
- **CSV and Parquet:** one row per event, with the table's columns plus `change_type` (`SNAPSHOT`, `INSERT`, `UPDATE` or `DELETE`), `change_ts`, `batch_id` and `seq`, like the S3 delta files. A delete row carries the deleted row's values. Parquet columns keep their types (integers, decimals, dates, timestamps).

Files are split by table and by the date and hour the event happened (UTC), and new files send an S3 event to the landing-events queue. Across files, sort by `seq` (in JSON: `source.seq`) for the overall order.

##### From Kafka

**Deliver now** (Kafka panel), or **Kafka → S3** under **Deliver to data lake every minute** when starting a stream. It works like the Kafka Connect S3 sink or Amazon Data Firehose.

- **File layout:** `stream/<format>/<table>/date=YYYY-MM-DD/hour=HH/<table>+<partition>+<first offset>.<ext>`, with `<format>` being `json`, `csv` or `parquet` and `<ext>` being `jsonl`, `csv` or `parquet`. A file holds at most 10,000 events, in Kafka order for its partition.
- **How it keeps its place:** it's a Kafka consumer, group `<company>-s3-archive`. It commits its position only after the files are in S3, so each run carries on where the last one stopped, and a failed run is simply redone. The card shows how many Kafka messages aren't archived yet.
- **Tombstones** (null values) are skipped, because a file has nothing to write for them.
- **Delete archive:** deletes the files and starts the consumer group again from the oldest message still in Kafka. Because Kafka keeps the messages, you can rebuild the archive, for example in newly ticked formats: tick the formats, select **Delete files** (Kafka panel), then **Deliver now** (Kafka panel).
- **Download archive** gets the whole `stream/` folder as a .zip.

##### From SQS

**Deliver now** (SQS panel), or **SQS → S3** under **Deliver to data lake every minute** when starting a stream (the picked queue must be ticked under **Send to**). It works like an SQS-triggered Lambda that writes batches to S3:

1. Receive up to 1,000 messages from the picked change queue, `<company>-changes` (Standard) or `<company>-changes.fifo` (FIFO). They're hidden from other consumers for 5 minutes while it works.
2. Write the change events to S3, sorted by `seq` within each file: `sqs/<queue>/<format>/<table>/date=YYYY-MM-DD/hour=HH/<table>+<run time>+<part>.<ext>`.
3. Delete those messages from the queue, only after the files are in S3. If it fails in between, the messages come back and are archived again (at least once, never lost).
4. Repeat until the queue is empty.

How it differs from the Kafka archive:
- **It empties the queue.** Archived messages are gone from SQS, so other consumers won't get them and they can't be archived again. **Delete files** (SQS panel) deletes only the files.
- **Pick one queue.** The Standard and FIFO queues hold the same events, so archiving both gives you every event twice (in separate `sqs/<queue>/` folders).
- **Duplicates and order:** a Standard queue can deliver a message twice and doesn't keep the order; use `seq` to sort and de-duplicate. On a FIFO queue, a row's next change is only handed out after the previous one is deleted, so the archive keeps each row's changes in order.
- **Other messages:** messages that aren't change events stay in the queue; after 3 tries SQS moves them to the dead-letter queue.
- **Download SQS archive** gets the whole `sqs/` folder as a .zip.

##### From Kinesis

**Deliver now** (Kinesis panel), or **Kinesis → S3** under **Deliver to data lake every minute** when starting a stream (tick **Kinesis data stream** under **Send to**). It works like Amazon Data Firehose, AWS's managed delivery from Kinesis to S3:

- **File layout:** `kinesis/<format>/<table>/date=YYYY-MM-DD/hour=HH/<table>+<shard>+<first sequence number>.<ext>`.
- **How it keeps its place:** a checkpoint per shard, saved only after the files are in S3, so a failed run is simply redone.
- **Like Kafka, unlike SQS:** the records stay in the stream, so **Delete files** (Kinesis panel) (files and checkpoints) followed by **Deliver now** (Kinesis panel) rebuilds it from everything still in the stream.
- **Download Kinesis archive** gets the whole `kinesis/` folder as a .zip.

**Reset stream** deletes all three archive folders but keeps the format choice and the picked queue.

For example, query the Parquet archive straight from Floci's S3 with [DuckDB](https://duckdb.org/):

```sql
INSTALL httpfs; LOAD httpfs;
SET s3_endpoint = 'localhost:4566'; SET s3_url_style = 'path'; SET s3_use_ssl = false;
SET s3_access_key_id = 'test'; SET s3_secret_access_key = 'test'; SET s3_region = 'us-east-1';

SELECT change_type, count(*)
FROM read_parquet('s3://healthcare-amerimed-landing-zone/stream/parquet/encounters/*/*/*.parquet', hive_partitioning = true)
GROUP BY change_type;
```

`hive_partitioning` turns the `date=` and `hour=` folders into `date` and `hour` columns, so you can filter on them. For the SQS archive, use `sqs/<queue>/parquet/<table>/*/*/*.parquet`; for Kinesis, `kinesis/parquet/<table>/*/*/*.parquet`.

#### How the stream keeps the data valid

- **Micro-batches:** the stream works in micro-batches of about 2 seconds of events (at least 50, at most a tenth of the snapshot), so updates and deletes keep finding rows.
- **Order:** inside each micro-batch, inserts come parent-first, then updates, then deletes child-first. A consumer that applies events in the order it receives them never breaks a foreign key; this was tested in Postgres with every constraint on, for every company.
- **Stopping:** **Stop** finishes the current micro-batch first.
- **Exact numbers:** **Publish N changes** sends exactly N events. Its micro-batches are no bigger than needed, but each has at least about 15 events, because a delta always includes some updates and deletes. The rest of the last micro-batch is held back (already numbered, in the safe order) and sent first by the next publish or stream, so the order is exactly as if the batch had been sent whole. The card shows how many are held back. **Stop** during a publish holds back the rest as well; **Reset stream** discards them.
- **Speed:** Kafka, Kinesis and the Standard queue keep up with 1,000 events per second.
  - **FIFO queue:** Floci's FIFO queue slows down as messages pass through it (about 2,000/s when new, under 1,000/s after a few thousand messages), so with FIFO ticked, use about 200/s or less. **Reset stream** restores its speed.
  - **Slowest destination sets the pace:** the stream runs at the speed of its slowest destination. The run history shows the rate it actually reached.
- **Reset stream:** empties the topics, queues and Kinesis stream (deleted and created again), deletes the S3 archives, the Kinesis lease table and the demo consumer groups (`<company>-sample-consumer`, `<company>-s3-archive`), and forgets the snapshot. Groups your students created may still hold offsets from before the reset; if a consumer reads nothing afterwards, have it use a new group ID.

#### Where the data is stored

| Data | Stored in | Kept |
|---|---|---|
| Kafka messages | The broker's Docker volume, `floci-aws-msk-<id>` | 7 days for transaction topics; master topics keep the latest value per key. Survives restarts. |
| Kinesis records | Floci's data volume (`aws_floci_data`) | 7 days. Survives restarts. |
| SQS messages | Floci's memory | Until consumed, up to 4 days. **Lost when Floci restarts:** select **Create SQS queues** again. Set `FLOCI_SQS_STORAGE_MODE=hybrid` in `.env` to keep them, at the cost of speed as queues fill. |
| S3 archives (`stream/<format>/` from Kafka, `sqs/<queue>/<format>/` from SQS, `kinesis/<format>/` from Kinesis) | The landing-zone bucket, in the `aws_floci_data` volume | Until **Delete files** (Kafka panel) / **Delete files** (SQS panel) / **Delete files** (Kinesis panel) or **Reset stream**. |
| Kinesis sample consumer checkpoints | DynamoDB table `<company>-kinesis-sample-consumer`, in the `aws_floci_data` volume | Until **Reset checkpoints** or **Reset stream**. |
| Stream progress (snapshot, runs, held-back changes, the last stream report, archive totals and settings, Kinesis record count and archive checkpoints) | The `control_tower_exports` volume | Until **Reset stream** (the archive formats and picked queue are kept). |

### Load RDS from S3

The RDS card's **Load from S3** tab loads the company's S3 landing zone into the Postgres tables, the way `aws_s3.table_import_from_s3` does on RDS for PostgreSQL:

1. **Data model** tab: **Create data model (DDL)**.
2. Amazon S3: create the bucket and an initial load (CSV is simplest), and as many delta batches as you like.
3. **Load from S3** tab: pick the size and select **Load initial data from S3**. The tables are emptied, then every part file is copied in, parent tables first.
4. Generate more delta batches on the S3 card, then select **Apply N new delta batches**. Each batch runs in one transaction: `INSERT` rows parent tables first, then `UPDATE` rows (the last one per row), then `DELETE` rows child tables first, so every foreign key stays valid.

**From your machine: `clients/rds_load_from_s3.py`.** The same load as a Python script, for students to read and run. Download it from the RDS card's **Python script** tab (the company is filled in), or run it from this folder with `--company`:

```powershell
pip install boto3 "psycopg[binary]" pyarrow        # pyarrow only for Parquet files
python rds_load_from_s3.py --size small             # the initial load if it isn't there yet, then every new delta batch
python rds_load_from_s3.py --deltas-only            # later: only the new delta batches
python rds_load_from_s3.py --status                 # what's loaded and what's waiting in S3; changes nothing
python rds_load_from_s3.py --size medium --reload   # empty the tables and load another size
python clients\rds_load_from_s3.py --company bank-harborstone --size small   # from this folder
```

It connects to S3 at `http://localhost:4566` and to Postgres at `localhost:7001` as `tinitiate`. `--endpoint`, `--host`, `--port`, `--user` and `--password` (or `AWS_ENDPOINT_URL`, `PGHOST`, `PGPORT`, `PGUSER`, `PGPASSWORD`) change that. It finds the tables and their order from the database itself.

What's been loaded (the size, format and applied batches) is kept in `<database>.public.control_tower_loads`. The page and the script both use it, so you can load with one and carry on with the other. **Delete loaded data** empties the tables and forgets it. The **Report** tab shows the rows per table. A Medium load (100,000 rows) takes about 2 seconds, and a 5,000-record delta batch about 5.

### Connect to RDS

From a SQL client on your machine (for example, pgAdmin, DBeaver or psql):

| Setting | Value |
|---|---|
| Host | `localhost` |
| Port | `7001` |
| User | `tinitiate` |
| Password | `Tinitiate23456` |
| Database | the company's database, for example `bank_harborstone` |

```bash
psql -h localhost -p 7001 -U tinitiate -d bank_harborstone -c "\dt banking.*"
```

### Check DynamoDB

Open **DynamoDB Admin** at <http://localhost:8001> (or select **Browse tables** on the Control Tower DynamoDB card) to browse tables and items. The Floci UI has no DynamoDB page.

Or use the AWS CLI (set up as shown in [Use the AWS emulator](#use-the-aws-emulator)):

```bash
aws dynamodb list-tables
aws dynamodb scan --table-name bank-harborstone-accounts --max-items 5
aws dynamodb get-item --table-name bank-harborstone-accounts --key '{"account_id":{"N":"1"}}'
aws dynamodb query --table-name bank-harborstone-transactions --index-name gsi_account_id   --key-condition-expression "account_id = :a" --expression-attribute-values '{":a":{"N":"8"}}'
```

Items use snake_case attribute names. Numbers are stored as numbers and dates as ISO strings. Empty (null) columns are left out of the item. Control Tower records each company's initial load and delta batches in the `tinitiate-control-tower-loads` table.

Loads are quick for most companies. Ecommerce is the exception: its Large loads take about a minute and a half each.

### Connect to DocumentDB

DocumentDB is AWS's MongoDB-compatible database, so any MongoDB tool works. In MongoDB Compass, or with mongosh, use:

```text
mongodb://tinitiate:Tinitiate23456@localhost:27017/?authSource=admin&directConnection=true
```

```bash
mongosh "mongodb://tinitiate:Tinitiate23456@localhost:27017/bank_harborstone?authSource=admin&directConnection=true"
```

Then, for example:

```js
show collections
db.transactions.countDocuments()
db.transactions.find({ status: "Pending" }).limit(5)
db.accounts.aggregate([{ $lookup: { from: "customers", localField: "customer_id", foreignField: "_id", as: "customer" } }])
```

Each document's `_id` is the table's primary key, and field names are snake_case like the Postgres tables. Amounts are stored as `Decimal128` and dates as dates. The database also holds a `_control_tower_loads` collection, which records the initial load and the delta batches.

### Start again

To reset a company, delete its resources with the AWS CLI (set up as shown in [Use the AWS emulator](#use-the-aws-emulator)) and reload the page:

```bash
aws s3 rb s3://bank-harborstone-landing-zone --force   # includes _control_tower/ and the stream/, sqs/ and kinesis/ archives
for z in raw curated analytics; do aws s3 rb s3://bank-harborstone-$z --force; done   # zone buckets, if you added them
aws dynamodb delete-table --table-name bank-harborstone-branches   # repeat for each table
aws dynamodb delete-item --table-name tinitiate-control-tower-loads --key '{"company":{"S":"bank-harborstone"}}'
```

For DocumentDB, drop the company's database in mongosh (`db.getSiblingDB("bank_harborstone").dropDatabase()`), or remove the whole shared cluster:

```bash
aws docdb delete-db-cluster --db-cluster-identifier tinitiate-docdb --skip-final-snapshot
```

For Kafka, SQS, Kinesis and the S3 archives, select **Reset stream** to empty them, or delete them:

```bash
aws sqs delete-queue --queue-url http://localhost:4566/000000000000/bank-harborstone-changes   # repeat for each queue
aws kinesis delete-stream --stream-name bank-harborstone-changes
aws dynamodb delete-table --table-name bank-harborstone-kinesis-sample-consumer
aws kafka delete-cluster --cluster-arn $(aws kafka list-clusters --query "ClusterInfoList[?ClusterName=='tinitiate-msk'].ClusterArn" --output text)
```

Deleting the Kafka cluster deletes every company's topics. Floci keeps the broker's data volume (`floci-aws-msk-<id>`); remove it with `docker volume rm` if you don't need it.

For RDS, drop the company's database from a SQL client, or remove the whole shared instance:

```bash
aws rds delete-db-instance --db-instance-identifier tinitiate-rds --skip-final-snapshot
```

## Use the AWS emulator

Install [AWS CLI v2](https://docs.aws.amazon.com/cli/latest/userguide/getting-started-install.html) on your machine, then point it at Floci.

PowerShell:

```powershell
$env:AWS_ACCESS_KEY_ID = "test"
$env:AWS_SECRET_ACCESS_KEY = "test"
$env:AWS_DEFAULT_REGION = "us-east-1"
$env:AWS_ENDPOINT_URL = "http://localhost:4566"
```

Bash:

```bash
export AWS_ACCESS_KEY_ID=test AWS_SECRET_ACCESS_KEY=test
export AWS_DEFAULT_REGION=us-east-1 AWS_ENDPOINT_URL=http://localhost:4566
```

Try S3:

```bash
aws sts get-caller-identity
aws s3 mb s3://student-demo
aws s3 ls
```

Because `AWS_ENDPOINT_URL` is set, these commands go to Floci, not real AWS. The `test` credentials work because Floci doesn't need a real account. In Python, boto3 reads the same environment variables.

## Update the website

The website is downloaded from the `main` branch when the image is built. To get the latest content:

```bash
docker compose up -d --build website
```

## Settings

Create a `.env` file next to `compose.yaml` to change any of these:

| Variable | Default | Purpose |
|---|---|---|
| `WEBSITE_PORT` | `8081` | Port for the website |
| `FLOCI_AWS_PORT` | `4566` | Port for the Floci AWS API |
| `FLOCI_RDS_PORT` | `7001` | Port on your machine for the RDS instance |
| `RDS_MASTER_USERNAME` | `tinitiate` | RDS master user, used when the instance is first created |
| `RDS_MASTER_PASSWORD` | `Tinitiate23456` | RDS master password, used when the instance is first created |
| `DYNAMODB_ADMIN_PORT` | `8001` | Port for DynamoDB Admin |
| `DOCDB_PORT` | `27017` | Port on your machine for DocumentDB |
| `DOCDB_MASTER_USERNAME` | `tinitiate` | DocumentDB master user, used when the cluster is first created |
| `DOCDB_MASTER_PASSWORD` | `Tinitiate23456` | DocumentDB master password, used when the cluster is first created |
| `AWS_DEFAULT_REGION` | `us-east-1` | Default region for Floci |
| `KAFKA_UI_PORT` | `8090` | Port for Kafka UI |
| `FLOCI_VERSION` | `2.5.0` | Floci image version. 2.x is needed for Kafka on `localhost:9300` |
| `FLOCI_SQS_STORAGE_MODE` | `memory` | `memory` keeps SQS fast but empties it when Floci restarts; `hybrid` saves queues and messages but slows down as queues fill |
| `SITE_REPO` | `https://github.com/jaykumsi/enterprise-appliance.git` | Git repository the website is built from |
| `SITE_REF` | `main` | Branch or tag of the website to build |

## Useful commands

```bash
docker compose ps                  # show status
docker compose logs -f floci       # follow Floci logs
docker compose logs -f website     # follow website logs
docker compose logs -f control-tower-api   # follow Control Tower API logs
docker compose logs -f kafka-ui    # follow Kafka UI logs
docker compose logs -f msk-keeper  # see when the Kafka broker was restarted or renamed
docker compose restart             # restart everything
docker compose down                # stop and remove containers (data is kept)
```

`docker compose down -v` also deletes the `aws_floci_data` volume, which erases every emulated AWS resource, and the `control_tower_exports` volume, which holds the files exported from DynamoDB and DocumentDB delta batches and the stream progress. Use it only when you want to start fresh.

Floci starts its own containers and volumes for RDS, DocumentDB and Kafka (`floci-aws-*`), so Compose doesn't remove them. To remove them too:

```bash
docker rm -f $(docker ps -aq --filter label=io.floci=aws)
docker volume ls -q --filter name=floci-aws   # check the list, then remove what you don't need with docker volume rm
```

## Important points

- Emulated AWS resources are saved in the `aws_floci_data` volume, so they survive restarts. SQS is the exception: it's kept in memory (see [Where the data is stored](#where-the-data-is-stored)). Kafka data is in a volume Floci creates for the cluster, `floci-aws-msk-<id>`. Files exported from DynamoDB and DocumentDB delta batches, and the stream progress, are saved in the `control_tower_exports` volume.
- Floci is pinned to version 2.5.0 (`FLOCI_VERSION`). Version 2 names the containers it starts `floci-aws-<service>-<id>`; the `docdb-proxy` service expects that name.
- The Docker socket is mounted into Floci so it can start containers for services such as Lambda, databases and Kafka, and into `msk-keeper` so it can restart the Kafka broker and Kafka UI. Use only trusted course code and images.
- The website includes each company's `sql/solutions` folder. Anyone who can open the site can read the instructor solutions.

## Troubleshooting

- **A port is already in use:** set a different port in `.env` (see [Settings](#settings)), then run `docker compose up -d` again.
- **Floci can't create containers (for example, for Lambda):** make sure Docker Desktop is running and allows access to its Docker socket.
- **"Floci UI unavailable … port is already allocated":** something else is using port 4500. Stop it (for example, an old `floci-ui` container from another Compose project), then select **Open Floci UI** again.
- **An emulated AWS service doesn't respond:** check `docker compose logs floci`.
- **AWS Control Tower says "Can't reach the Control Tower API":** check `docker compose ps` and `docker compose logs control-tower-api`.
- **An RDS button reports the instance is still starting:** wait a minute and select it again. The first start can take longer while Docker downloads the Postgres image.
- **Compass or mongosh can't connect to `localhost:27017`:** the cluster only exists after the first DocumentDB **Create data model** click. If you already run MongoDB locally on 27017, set `DOCDB_PORT` in `.env`.
- **The website shows old content:** rebuild it with `docker compose up -d --build website`.
- **A Kafka client can't connect to `localhost:9300`:** the cluster only exists after the first **Create Kafka topics** click. If something else uses port 9300, Floci picks the next free port up to 9399; the Kafka card shows the address.
- **The SQS queues are gone:** SQS is kept in memory, so queues disappear when Floci restarts. Select **Create SQS queues** again.
- **The stream runs slower than the rate you picked:** the SQS FIFO queue is the slow one. Untick it for high rates, or select **Reset stream** to restore its speed.
- **Kafka UI shows the cluster offline (red dot) or loads forever:** if no Kafka cluster exists yet, select **Create Kafka topics**. If the cluster was deleted and created again, `msk-keeper` restarts Kafka UI within 15 seconds; otherwise run `docker restart tinitiate-aws-kafka-ui-1`.
- **Kafka UI's Consumers page is empty:** no consumer group has committed an offset yet. Select **Read next 100** on the Kafka card, archive Kafka to S3, or run your own consumer.
- **SQS messages stay "waiting":** that's normal. Nobody has received and deleted them yet; see [Consuming the data](#consuming-the-data).
- **SQS messages disappeared:** something consumed them: the SQS archive (**Deliver now** (SQS panel) or **SQS → S3** every minute), **Receive and delete**, a student's consumer, or **Reset stream**. They may also have expired after 4 days, or been lost when Floci restarted. Archived messages are in `sqs/<queue>/` in the landing-zone bucket.
- **The Kafka broker doesn't come back after a restart:** check `docker compose logs msk-keeper`; it starts stopped brokers every 15 seconds.
