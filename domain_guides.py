"""Write domains/<company>/domain-and-architecture.md for every company.

The guide explains a company's business, data model, AWS architecture, how data moves from source to target, how the
reports work, and how to talk about it in an interview. Company-specific content is in domain_guides_data.py; the
rest is computed from the company's full source system (sql/full/model.json, written by
domains/full_model/build_domains.py) the same way AWS Control Tower does it (enterprise-appliance-docker):
  - snake_case names (tsql.snake), Postgres types (models.py), database = folder with '_' for '-'
  - master tables = no date column and no transactional parent, plus reference tables and one-to-one tables of a
    master row; the rest are transaction tables (datasets.transactional)
  - Kafka topic <company>.<schema>.<table>, DynamoDB table <company>-<table-with-dashes>

Called by build_site.py; run it alone with: python domain_guides.py
"""
import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent
DOMAINS = REPO / 'domains'
EX = DOMAINS / 'SQL' / 'Excerises'
sys.path[:0] = [str(EX), str(EX / 'domain_workbooks'), str(REPO)]

import render_hub as hub                      # noqa: E402
from wb_domains import DOMAINS as WB_DOMAINS  # noqa: E402
from company_paths import FOLDERS             # noqa: E402
from domain_guides_data import GUIDES         # noqa: E402

FILE = 'domain-and-architecture.md'
GH = 'https://github.com/jaykumsi/enterprise-appliance/blob/main/enterprise-appliance-docker/'
DATE_TYPES = ('date', 'datetime', 'datetime2', 'smalldatetime', 'datetimeoffset')
# Same list as REFERENCE_TABLES in enterprise-appliance-docker/control-tower-api/datasets.py
REFERENCE_TABLES = {'Employees', 'Stores', 'Clinics', 'Drivers', 'Advisors', 'Coupons', 'Promotions',
                    'PatientCoverages', 'LoyaltyMembers'}


def full_model(folder):
    """The company's full source system: every table, with definitions and row counts (no rows)."""
    return json.loads((DOMAINS / folder / 'sql' / 'full' / 'model.json').read_text(encoding='utf-8'))


def one_to_one(t):
    """The table t describes one-to-one (its key is also a foreign key), or None."""
    return next((f['parent'] for f in t['fks'] if f['column'] == t['key'] and f['parent'] != t['name']), None)


def snake(name):
    s = re.sub(r'([A-Z]+)([A-Z][a-z])', r'\1_\2', name)
    return re.sub(r'([a-z0-9])([A-Z])', r'\1_\2', s).lower()


def pg_type(t):
    """SQL Server type -> the Postgres type Control Tower creates (models.py)."""
    m = re.match(r'(\w+)(?:\((.*)\))?', t)
    base, args = m.group(1).lower(), [a.strip() for a in (m.group(2) or '').split(',') if a.strip()]
    if base == 'int':
        return 'integer'
    if base == 'tinyint':
        return 'smallint'
    if base == 'bit':
        return 'boolean'
    if base in ('decimal', 'numeric'):
        return f'numeric({args[0]},{args[1]})' if len(args) == 2 else 'numeric'
    if base in ('datetime', 'datetime2', 'smalldatetime'):
        return f'timestamp({min(int(args[0]), 6)})' if args else 'timestamp'
    if base == 'datetimeoffset':
        return f'timestamptz({min(int(args[0]), 6)})' if args else 'timestamptz'
    if base in ('varchar', 'nvarchar', 'char', 'nchar'):
        kind = 'char' if base in ('char', 'nchar') else 'varchar'
        return 'text' if not args or args[0].lower() == 'max' else f'{kind}({args[0]})'
    return base


def cfg(slug):
    return hub.HEALTHCARE if slug == 'healthcare' else WB_DOMAINS[slug]


def schema_of(folder):
    sql = (DOMAINS / folder / 'sql' / 'schema_solution.sql').read_text(encoding='utf-8')
    return re.search(r"SCHEMA_ID\(N'(\w+)'\)", sql).group(1)


def table_kinds(tables):
    """(transactional names, master names), as AWS Control Tower decides them."""
    tx = set()
    for t in tables:   # tables are in creation order: parents first
        if any(f['parent'] in tx for f in t['fks'] if f['parent'] != t['name']):
            tx.add(t['name'])
        elif (any(c['type'].split('(')[0].lower() in DATE_TYPES for c in t['columns'])
              and not one_to_one(t) and t['name'] not in REFERENCE_TABLES):
            tx.add(t['name'])
    return tx, [t['name'] for t in tables if t['name'] not in tx]


def anchor(text):
    """The heading id docs.js / the Domain tab give a heading."""
    return re.sub(r'[^\w\- ]+', '', text.strip().lower()).replace(' ', '-')


def singular(word):
    if word.endswith(('ches', 'shes', 'sses')):
        return word[:-2]
    if word.endswith('ies'):
        return word[:-3] + 'y'
    return word[:-1] if word.endswith('s') else word


def table(rows, head):
    out = ['| ' + ' | '.join(head) + ' |', '|' + '---|' * len(head)]
    out += ['| ' + ' | '.join(str(c) for c in r) + ' |' for r in rows]
    return '\n'.join(out)


def code_list(names):
    return ', '.join(f'`{n}`' for n in names)


def guide(slug):
    g, c = GUIDES[slug], cfg(slug)
    folder = FOLDERS[slug]
    m = full_model(folder)
    co, short = c['company'], c['short']
    schema, db = schema_of(folder), folder.replace('-', '_')
    tables = m['tables']
    course = [t['name'] for t in tables if not t['extension']]
    by = {t['name']: t for t in tables}
    tx, masters = table_kinds(tables)
    order = [t['name'] for t in tables]
    ev, child = g['event'], g['child']
    evs, childs = snake(ev), snake(child)
    ex_table = g['example'].get('table', ev)
    s3 = f'{folder}-landing-zone'
    kafka = lambda t: f'{folder}.{schema}.{snake(t)}'                            # noqa: E731
    ddb = lambda t: f"{folder}-{snake(t).replace('_', '-')}"                     # noqa: E731
    has_py = (DOMAINS / folder / 'python' / 'questions' / 'DATA_GUIDE.md').is_file()
    kids = [t['name'] for t in tables if any(f['parent'] == ev for f in t['fks'] if t['name'] != ev)]
    self_fk = next((f['column'] for f in by[ev]['fks'] if f['parent'] == ev), None)

    # ---------------------------------------------------------------- 1. business
    links = [f'[{short} home](index.html)', '[Table definitions](sql/questions/DOMAIN_GUIDE.md)',
             '[Full data dictionary](lakehouse/README.md)', '[Lakehouse project](lakehouse/PROJECT.md)']
    if has_py:
        links.append('[Python practice data](python/questions/DATA_GUIDE.md)')
    links.append('[AWS Control Tower](control-tower.html)')
    journey = '\n'.join(f'{n}. **{step}.** {text}' for n, (step, text) in enumerate(g['journey'], 1))
    problems = '\n'.join(f'{n}. {p}' for n, p in enumerate(g['problems'], 1))
    sensitive = g['compliance'][0]

    # ---------------------------------------------------------------- 3. data model
    rels = []
    w = max(len(n) for n in order)
    for t in tables:
        for f in t['fks']:
            note = '   (self-reference: links to an earlier row)' if f['parent'] == t['name'] else ''
            card = '1 ──── 1  ' if f['column'] == t['key'] else '1 ──< many'
            rels.append(f"{f['parent']:<{w}}  {card}  {t['name']:<{w}}  via {f['column']}{note}")
    grain_rows = []
    for t in tables:
        rules = [r for r in t['checks'] if not r.startswith('LEN(')]
        uniq = ', '.join(f'`{u}`' for u in t['unique']) or '—'
        keys = f"PK `{t['key']}`" + (f'; unique {uniq}' if t['unique'] else '')
        grain = g['grain'].get(t['name']) or t['purpose']
        name = f"`{t['name']}`" + ('' if t['extension'] else ' ★')
        grain_rows.append([name, 'Transaction' if t['name'] in tx else 'Master', grain,
                           keys, '<br>'.join(f'`{r}`' for r in rules) or '—'])
    ev_cols = {col['name']: col['type'] for col in by[ev]['columns']}
    pick = [next(iter(ev_cols))]
    pick += [n for n, t in ev_cols.items() if t.startswith('nvarchar') and n not in pick][:1]
    pick += [n for n, t in ev_cols.items() if t.startswith('decimal')][:1]
    pick += [n for n, t in ev_cols.items() if t.startswith('datetime2')][:1]
    pick += [n for n, t in ev_cols.items() if t.startswith('datetimeoffset')][:1]
    mapping = [[f"`{n} {ev_cols[n]}`", f"`{snake(n)} {pg_type(ev_cols[n])}`"] for n in pick if n]
    status = next((col for col in by[ev]['columns'] if 'DEFAULT' in col['rule']), None)
    if status:
        mapping.append([f"`{status['name']} ... {status['rule'].split('NOT NULL ')[-1]}`",
                        f"`{snake(status['name'])} ... {status['rule'].split('NOT NULL ')[-1].replace('(', '').replace(')', '')}`"])
    notes = '\n'.join(f'- {n}' for n in g['notes'])

    # ---------------------------------------------------------------- 5. flows
    files = '\n'.join(f'                       ├── {snake(t)}/part-00000.csv' + ('   (… part-00099 for Large)' if t == ev else '')
                      for t in order)
    ex = g['example']
    event_json = json.dumps({'op': ex['op'], 'before': None, 'after': ex['after'], 'ts_ms': 1795926193710,
                             'source': {'company': folder, 'db': db, 'schema': schema, 'table': snake(ex_table),
                                        'snapshot': False, 'seq': 1424}}, indent=2)
    ex_pk = next(iter(ex['after']))
    ex_id = ex['after'][ex_pk]

    # ---------------------------------------------------------------- 6. reports
    reports = []
    for n, (title, sql, note) in enumerate(g['reports'], 1):
        reports.append(f'**{n}. {title}**\n\n```sql\n{sql}\n```' + (f'\n\n{note}' if note else ''))
    reports = '\n\n'.join(reports)
    other = table(g['other_reports'], ['Report', 'Logic in one line'])

    # ---------------------------------------------------------------- 8. interview
    qa_generic = [
        ('What is the grain of your main fact table?',
         f'One row per {g["grain"][ev]}' + (f'. {child} is a separate fact at the grain of {g["grain"][child]}.' if child in tx else '.')),
        ('How did you handle incremental loads?',
         'Each delta file carries `change_type`, `change_ts` and `batch_id`. We apply a batch in one transaction: inserts parent-first, updates by primary key keeping the last one, deletes child-first. Batches are applied in order and recorded, so re-running is safe.'),
        ('Why load parents first and delete children first?',
         f'Because of foreign keys. {", ".join(f"`{k}`" for k in kids) or "A child row"} needs its `{ev}` row to exist, and `{ev}` needs its master rows. Deleting in the other direction would leave orphans or be rejected.'),
        ('What is CDC and why use it instead of daily files?',
         'Change data capture publishes each insert, update and delete as an event, usually by reading the database log, so other systems get changes in seconds without querying the source. Files are still useful for history and reprocessing.'),
        ('Kafka vs Kinesis vs SQS: which would you pick?',
         'Kafka (MSK) when many teams need the same events and replay matters. Kinesis for an AWS-native log with no brokers, feeding Lambda or Firehose. SQS when each message is a job for exactly one worker, like "load this file". Kafka and Kinesis are logs (reading doesn\'t delete); SQS is a queue (the consumer deletes).'),
        ('How do you keep events for the same row in order?',
         f'The message key is the primary key. Kafka sends the same key to the same partition, Kinesis the same partition key (`{snake(ex_table)}:{ex_id}`) to the same shard, and SQS FIFO keeps one message group in order. Order is guaranteed per key, not globally.'),
        ('How do you handle duplicates?',
         'All three services deliver at least once. Every event has a sequence number (`source.seq`); the curated layer keeps the latest version per primary key, which makes reprocessing idempotent.'),
        ('What happens when a consumer keeps failing on one message?',
         'On SQS, after 3 receives without a delete the message moves to the dead-letter queue, so the rest keeps flowing; fix the bug and redrive. On Kafka the consumer decides: retry, skip, or write to an error topic.'),
        ('What are compacted topics and tombstones?',
         f'A compacted topic keeps only the latest value per key; we used it for master tables like {", ".join(f"`{snake(x)}`" for x in masters[:2])}. A tombstone is a message with a null value, sent after a delete, which tells compaction to remove the key.'),
        ('Why Parquet in the lake?',
         'Columnar and compressed: a Large load is roughly 140 MB as CSV but under 20 MB as Parquet. Queries read only the columns they need, and types are preserved.'),
        ('How did you partition the S3 data?',
         'By table, then `date=YYYY-MM-DD/hour=HH`. Athena, Spark and DuckDB use those folders as partition columns, so a query for one day reads only that day\'s files.'),
        ('How do you prove the target matches the source?',
         'Row counts per table from the manifests vs the target tables, snapshot + inserts − deletes per table for the stream, and business checks such as monthly totals in both places.'),
        ('How would you scale this?',
         'More Kafka partitions or Kinesis shards (per-key order still holds), many part files loaded in parallel, Glue or EMR (Spark) for the curated layer, Athena or Redshift for analytics, and orchestration with Step Functions or Airflow (MWAA) with alerts on failures and freshness.'),
        ('What would you do differently?',
         'Add a schema registry (Avro/Protobuf) so producers can\'t break consumers; data-quality checks as a pipeline step (Great Expectations / Glue Data Quality); SCD Type 2 history for master data; real CDC (Debezium / DMS) on the source log.'),
    ]
    qa = '\n\n'.join(f'**Q: {q}**\n{a}' for q, a in g['qa'] + qa_generic)

    pk = by[ev]['key']
    thing = singular(snake(ev)).replace('_', ' ')
    L = lambda text: text.ljust(23)   # noqa: E731  (diagram column)
    md = f'''# {co}: domain, architecture and data flow

{' · '.join(links)}

This guide is the story behind the {short} data. Read it once from top to bottom, then do the hands-on checklist at the end. After that you should be able to answer the interview request *"Walk me through a project you worked on"* with confidence: the business, the data model, the architecture, how data moves from source to target, and how the reports are produced.

**Contents**

1. [The business in one page](#1-the-business-in-one-page)
2. [{c["industry"]} words you must know](#{anchor(f'2. {c["industry"]} words you must know')})
3. [The data model](#3-the-data-model)
4. [The architecture](#4-the-architecture)
5. [How data moves from source to target](#5-how-data-moves-from-source-to-target)
6. [How the reports work](#6-how-the-reports-work)
7. [Data quality and reliability](#7-data-quality-and-reliability)
8. [Interview kit](#8-interview-kit)
9. [Hands-on checklist](#9-hands-on-checklist)

---

## 1. The business in one page

{g['intro']}

### The flow of the business

{journey}

### Who uses the data

{table(g['teams'], ['Team', 'What they ask', 'Tables they need'])}

### The core business problems this project solves

{problems}

> The data is synthetic (fictional companies and people). In a real company this data would be protected ({sensitive}); see [section 7](#7-data-quality-and-reliability).

---

## 2. {c["industry"]} words you must know

Interviewers in this industry use these words. Our tables use some of them directly; the others are real-world context you should recognise.

{table(g['glossary'], ['Term', 'Meaning', f'In {short}'])}

---

## 3. The data model

The source is a normalised **OLTP** (transaction processing) database: {len(tables)} tables in the `{schema}` schema of SQL Server, {sum(t['row_count'] for t in tables):,} rows in the sample data. This is the whole source system, the way a real {c["industry"].lower()} company has it. The SQL course questions use {len(course)} of these tables (marked ★ below: {code_list(course)}); the other {len(tables) - len(course)} are the systems around them (people, reference data, details, history). Every target (S3, RDS, DynamoDB, DocumentDB, the streams) gets all {len(tables)}.

The scripts: [`sql/full/schema_solution.sql`](sql/full/schema_solution.sql) creates every table and [`sql/full/data_setup.sql`](sql/full/data_setup.sql) loads the rows, in SQL Server. The same data as CSV, JSON and Parquet, with a column dictionary and a Databricks project, is in the [lakehouse folder](lakehouse/README.md).

```text
{chr(10).join(rels)}
```

Read each line as "one parent row has many child rows" (`1 ──── 1`: exactly one, a detail table that shares the parent's key). Every foreign key uses NO ACTION: a parent can't be deleted while children point to it.

### The tables and their grain

**Grain** means "one row = one what?". Always say the grain when you describe a table in an interview.

{table(grain_rows, ['Table', 'Kind', 'Grain (one row is…)', 'Keys', 'Rules (CHECK)'])}

- **Master tables** ({code_list(masters)}) change slowly. Most have no dates; the ones that do are reference data whose dates describe the thing itself (a hire date, an opening date, a validity window) or one-to-one detail tables of a master row (`1 ──── 1` above). In a warehouse they become **dimensions**.
- **Transaction tables** ({code_list([n for n in order if n in tx])}) have dates and grow every day. In a warehouse they become **facts**. `{ev}` is the main business event.
- **Load order** is parents first: {' → '.join(f'`{n}`' for n in order)}. Deletes go the other way, children first. You will see this rule again in every flow below.
- **Codes in the practice data:** {g['codes']}
{notes}

### Source → target naming

The source scripts are SQL Server. The AWS platform runs Postgres, so AWS Control Tower translates the model: names become snake_case and types are mapped. Defaults, CHECKs, keys and foreign keys are carried over.

| Source (SQL Server) | Target (RDS Postgres) |
|---|---|
| `[{schema}].[{ev}]` | `{schema}.{evs}` in database `{db}` |
{chr(10).join(f'| {a} | {b} |' for a, b in mapping)}

Download the generated script from the RDS card (**Download DDL script**) and compare it with `sql/full/schema_solution.sql`.

---

## 4. The architecture

### The big picture

```text
 SOURCE                     INGESTION                       STORAGE / SERVING                        CONSUMPTION
 ──────                     ─────────                       ─────────────────                        ───────────

                       ┌─ Batch ───────────────────┐
{L(' Source database')}│ initial load + daily      │      ┌─ S3 data lake ───────────────────┐
{L(' (OLTP, SQL Server),')}│ delta batches as files    ├────► │ landing → raw → curated →        │ ───► Athena / Spark /
{L(f' {len(tables)} tables in schema')}│ CSV · Parquet · JSON ·    │      │ analytics                        │      DuckDB SQL,
{L('  ' + schema)}│ XML · zipped CSV          │      └──────┬───────────────────────────┘      dashboards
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

| Layer | Component | {short} name | Why it exists |
|---|---|---|---|
| Source | SQL Server OLTP database | schema `{schema}` | Where the business writes data. Optimised for many small writes, not for reports. |
| Batch ingestion | S3 landing-zone bucket | `s3://{s3}` | The drop zone for files exported from the source: one initial (full) load, then delta (incremental) batches. |
| Data lake zones | S3 zone buckets | `{folder}-raw`, `-curated`, `-analytics` | The medallion layers (bronze/silver/gold): as received → cleaned and de-duplicated → report-ready. |
| Relational store | Amazon RDS for PostgreSQL | database `{db}` on instance `tinitiate-rds` | A full relational copy with all keys and FKs, for SQL reporting and joins. |
| Key-value store | Amazon DynamoDB | one table per source table, e.g. `{ddb(ev)}` | Fast lookups by key for apps. Each foreign key gets a global secondary index. |
| Document store | Amazon DocumentDB (MongoDB-compatible) | one collection per table, with a JSON-schema validator | Flexible JSON documents for apps; validators enforce types and allowed values. |
| Streaming log | Amazon MSK (Kafka) | topics `{folder}.{schema}.<table>`, 3 partitions | Company-wide event backbone: many teams read the same changes; replayable for 7 days. |
| Queue | Amazon SQS | `{folder}-changes` (Standard), `…-changes.fifo`, `…-landing-events`, each with a dead-letter queue | Work items that exactly one worker should process, e.g. "a new file arrived, load it". |
| Streaming log (AWS-native) | Kinesis Data Streams | `{folder}-changes`, 2 shards | Same idea as Kafka with no brokers to manage; feeds Lambda / Firehose. |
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
| "Totals by month and region, joined across {len(tables)} tables" | RDS Postgres (SQL, joins) or the S3 analytics zone (Athena) |
| "Show {thing} {ex_id if ex_table == ev else 1042} to the app in 5 ms" | DynamoDB (key lookup) |
| "Store the whole {thing} with its child rows nested inside, as one JSON document" | DocumentDB |

---

## 5. How data moves from source to target

There are six flows. Learn them in this order.

### Flow 1 — Initial (full) load: source → S3 → RDS

```text
 source tables ──export──► s3://{s3}/csv/small/initial/
{files}
                       └── _manifest.json   ← every file: table, row count, size
                                        │
                                        ▼  COPY, parent tables first
                  RDS {db}: {' → '.join(snake(n) for n in order)}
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

A batch is about **70% inserts** (new `{ev}` rows with their child rows, and a few new master rows), **20% updates** (a status moves on, an amount is corrected) and **10% deletes** (a cancelled `{ev}` row is removed together with its child rows). Every table gets at least one insert, update and delete in every batch.

Applying a batch to the target, in **one transaction**:

1. Insert the `INSERT` rows, **parent tables first**.
2. Replace the `UPDATE` rows by primary key (the last update per row wins).
3. Delete the `DELETE` rows, **child tables first**.

If anything fails, the transaction rolls back and the batch can be run again: the load is **idempotent**. Batches are applied **in order**; the loader records which batches it has applied so it never applies one twice. The same logic is in [`rds_load_from_s3.py`]({GH}clients/rds_load_from_s3.py), which you can download from the RDS card and read.

### Flow 3 — Real-time change data capture (CDC): source → Kafka / SQS / Kinesis

Instead of waiting for tomorrow's file, every change is published as soon as it happens, as a **change event**. In a real company a CDC tool (Debezium, AWS DMS) reads the database's transaction log; here the **Real-time change stream** card produces the events.

A {short} change event, when {ex['story']} (values are illustrative):

```json
{event_json}
```

- `op`: `r` snapshot read, `c` insert, `u` update, `d` delete. `after` is the new row; for a delete, `before` holds the deleted row.
- `source.seq` rises by one with every event: it gives the overall order and lets consumers remove duplicates.
- **Snapshot first, then changes.** The stream first publishes every existing row once (`op: "r"`), then live changes. A new consumer builds its tables from the snapshot and then applies the changes.

Where each event goes, and how order is kept **per row**:

| Destination | Name | Ordering key | Notes |
|---|---|---|---|
| Kafka (MSK) | topic `{kafka(ex_table)}` (one per table) | message key = primary key `{{"{ex_pk}":{ex_id}}}` → same partition | Master tables ({code_list(snake(x) for x in masters)}) are **compacted** topics (latest value per key); a delete is followed by a **tombstone** (null value). Transaction topics keep 7 days. |
| SQS FIFO | `{folder}-changes.fifo` | `MessageGroupId = {snake(ex_table)}:{ex_id}` | Each message processed by one worker, then deleted. 3 failures → dead-letter queue. |
| SQS Standard | `{folder}-changes` | none (best effort) | At-least-once, may arrive out of order: sort by `seq`. |
| Kinesis | `{folder}-changes` (one stream, 2 shards) | partition key `{snake(ex_table)}:{ex_id}` → same shard | Plain log, no compaction. Consumers keep checkpoints (KCL: in DynamoDB). |

**Safe order inside each micro-batch:** inserts parent-first, then updates, then deletes child-first. A consumer that applies events in the order received never breaks a foreign key.

### Flow 4 — Stream → data lake (archive to S3)

Kafka, SQS and Kinesis are not long-term storage. To keep history for analytics, events are written to S3 as files, partitioned by table, date and hour:

```text
 Kafka   ─ Kafka Connect S3 sink style ─► stream/<format>/{evs}/date=2024-03-07/hour=14/{evs}+<partition>+<offset>.parquet
 SQS     ─ SQS-triggered Lambda style  ─► sqs/<queue>/<format>/{evs}/date=…/hour=…/…
 Kinesis ─ Amazon Data Firehose style  ─► kinesis/<format>/{evs}/date=…/hour=…/…
```

- **Commit after write.** The archiver saves its position (Kafka offset, Kinesis checkpoint, SQS delete) only **after** the file is safely in S3. If it crashes, it redoes the work: **at-least-once**, never lost. Duplicates are removed later using `seq`.
- **Logs vs queue:** Kafka and Kinesis keep the messages, so you can delete the archive and rebuild it. Archiving SQS **empties the queue**.
- `date=`/`hour=` folders are **Hive-style partitions**: Athena, Spark and DuckDB turn them into columns, so a query for one day reads only that day's files.

```sql
-- DuckDB, straight from Floci's S3 (see the Docker README for the SET lines)
SELECT change_type, count(*)
FROM read_parquet('s3://{s3}/stream/parquet/{evs}/*/*/*.parquet', hive_partitioning = true)
GROUP BY change_type;
```

### Flow 5 — Event-driven ingestion: S3 → SQS → loader

Every new file in the landing zone sends an S3 "object created" event to `{folder}-landing-events`. A loader receives the message, loads the file named in it (bucket + key), then deletes the message. No polling, no schedule: **the file's arrival triggers the load**. If the loader fails 3 times, the message goes to the dead-letter queue for someone to inspect.

### Flow 6 — Through the lake zones: landing → raw → curated → analytics

AWS Control Tower fills the **landing** zone. Moving data through the other zones is the students' own job (Glue, Spark, Athena, DuckDB or Python):

| Step | From → to | What happens | {short} example |
|---|---|---|---|
| Ingest | landing → raw | Copy as received, add load metadata (file name, load time). Never change the data. | `aws s3 cp s3://{s3}/csv/ s3://{folder}-raw/csv/ --recursive` |
| Clean & conform | raw → curated | Fix types, trim and standardise text, de-duplicate on `seq`, apply deltas (latest row per key, drop deleted keys), validate FKs. Store as Parquet. | {g['clean']} |
| Model | curated → analytics | Build report-ready tables: facts and dimensions (a **star schema**) and pre-aggregated summaries. | the star schema below |

```text
{g['star']}
```

---

## 6. How the reports work

There are two kinds of reports. Be ready to talk about both.

### 6a. Business reports (what managers read)

They run on the curated / analytics data (Athena, DuckDB) or on the RDS copy (SQL). The logic is the same. Examples in Postgres SQL on the RDS copy (`localhost:7001`, database `{db}`):

{reports}

**Other reports the business asks for**

{other}

### 6b. Platform reports (how engineers prove the pipeline works)

Every card on the **AWS Control Tower** page has a **Report** tab. These answer *"did the data arrive, and is it complete?"*

| Report | What it shows | How it is computed |
|---|---|---|
| **RDS** | tables, rows and size per table, columns, foreign keys, database size | `count(*)` and `pg_total_relation_size()` per table, `pg_database_size()` for the database; columns and keys come from the data model |
| **DynamoDB** | items per table, key, indexes, loads applied | DynamoDB `DescribeTable` and the load history |
| **DocumentDB** | documents, size and indexes per collection | collection statistics |
| **S3 bucket report** | buckets, objects, size and records; records per table (initial and delta); every load folder | lists the buckets and reads each folder's `_manifest.json` (it never opens the data files, so it's fast) |
| **Stream report** (Kafka, SQS, Kinesis) | messages per topic and partition with snapshot / insert / update / delete / tombstone counts; SQS waiting, in-flight, delayed; Kinesis records per shard and table; the newest messages | runs the client program [`stream_report.py`]({GH}clients/stream_report.py) |
| **Change stream** | snapshot rows, events sent, held-back changes, recent runs, files in the three S3 archives | the stream's own counters |

**How the stream report works, step by step** (a good "explain some code" answer):

```text
 Run report (page) ──POST /api/companies/{folder}/stream/report──► control-tower-api
        │                                                    runs stream_report.report() in the background
        ▼
 1. Kafka:   boto3 "kafka" client → find cluster tinitiate-msk → get bootstrap brokers
             confluent-kafka consumer → assign every partition of every {folder}.* topic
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
python clients/stream_report.py {folder} --show 3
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
| **{g['compliance'][0]}** (real world) | {g['compliance'][1]} | {g['compliance'][2]} |

---

## 8. Interview kit

> **Be honest about where you did this.** Say it was a hands-on project on a simulated AWS environment during your training. Interviewers respect that, and the depth below is what they are actually testing.

### The 60-second pitch

> "{g['pitch']}"

### The 2-minute deep dive (whiteboard order)

1. **Business:** what {short} does; the flow of the business; who reads the reports.
2. **Model:** draw the {len(tables)} tables; say the grain of `{ev}`; masters vs transactions.
3. **Batch flow:** source → S3 landing (initial + deltas, manifest) → RDS (COPY, parent-first, one transaction per batch).
4. **Streaming flow:** CDC events → Kafka / SQS / Kinesis → archive to S3 (`date=`/`hour=`).
5. **Lake zones:** landing → raw → curated (dedupe, apply deltas) → analytics (star schema).
6. **Reports:** one business report (report 1 above), one pipeline report (stream report, reconciliation).
7. **Reliability:** at-least-once + dedupe on `seq`, ordering by key, DLQ, idempotent reloads.

### Questions you will be asked, with model answers

{qa}

### Numbers to remember

| Fact | Value |
|---|---|
| Source tables | {len(tables)} ({len(masters)} master, {len(tables) - len(masters)} transaction) |
| Main event table | `{ev}` (key `{pk}`) |
| Load sizes (S3 / DocumentDB) | Small ≈ 200, Medium ≈ 100,000, Large ≈ 1,000,000 records |
| Delta mix | ~70% inserts, ~20% updates, ~10% deletes |
| Kafka | 1 topic per table, 3 partitions, 7-day retention (masters compacted) |
| Kinesis | 1 stream, 2 shards, 7-day retention |
| SQS | Standard + FIFO + landing-events, DLQ after 3 tries, 30 s visibility, 4-day retention |
| Stream rate | 1 to 1,000 events per second |

---

## 9. Hands-on checklist

Do these once on the **AWS Control Tower** tab (Docker setup: [`enterprise-appliance-docker/README.md`]({GH}README.md)). Then you can say *"I did this"* and describe what you saw.

- [ ] **RDS:** Create data model; download the DDL and compare it with `sql/full/schema_solution.sql`.
- [ ] **S3:** Create the landing-zone bucket; create a Small initial load in CSV and Parquet; open `_manifest.json`.
- [ ] **S3:** Generate two delta batches; open a `{evs}` delta file and find an INSERT, an UPDATE and a DELETE.
- [ ] **RDS:** Load initial data from S3, then apply the delta batches; check the RDS **Report** tab.
- [ ] **Kafka, SQS, Kinesis:** create the topics, queues and stream.
- [ ] **Change stream:** publish the snapshot, then **Publish N changes** with 25; **Peek** a `{evs}` event and read `op`, `after` and `seq`.
- [ ] **Kafka:** Read next 100 twice; watch the lag go down while the message count stays the same.
- [ ] **SQS:** Receive and delete 10 (count drops for good); Fail one message until it lands in the DLQ; move it back.
- [ ] **Deliver to data lake:** Deliver now from Kafka in Parquet; find `stream/parquet/{evs}/date=…/hour=…/`.
- [ ] **Reports:** Run the stream report; explain why Kafka has more messages than SQS.
- [ ] **SQL:** run the business reports in [section 6a](#6a-business-reports-what-managers-read) against RDS (`localhost:7001`).
- [ ] **Explain it:** give the 60-second pitch out loud, then draw the architecture from memory.
'''
    if g.get('extra'):
        md = md.replace('\n### Source → target naming', f'\n{g["extra"]}\n\n### Source → target naming', 1)
    return md


def build():
    for slug in hub.ORDER:
        (DOMAINS / FOLDERS[slug] / FILE).write_text(guide(slug), encoding='utf-8', newline='\n')


if __name__ == '__main__':
    build()
    print(f'Wrote {FILE} for {len(hub.ORDER)} companies.')
