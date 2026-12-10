"""Build the full source system of every company: the course tables plus the tables in extensions.py.

Run from the repository root:

    python domains/full_model/build_domains.py
    python domains/full_model/test_domains.py      # checks every stated business rule (needs duckdb)

The course table definitions and practice rows come from the SQL curriculum in domains/SQL/Excerises (read only;
override with TINITIATE_SQL_DIR). For each company folder domains/<company>/ it rewrites:

    lakehouse/            README, PROJECT, csv/ json/ parquet/ copies of every table, Databricks sql/
    lakehouse.zip         the lakehouse folder as one download
    sql/full/             schema_solution.sql + data_setup.sql (SQL Server, every table) and model.json
                          (table definitions without rows). AWS Control Tower, the Domain guide and the site use these.

and domains/LAKEHOUSE.md, the catalog of all nine datasets. The course files in sql/ are not touched.
"""
from __future__ import annotations

import csv
import json
import os
import re
import shutil
import sys
import zipfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

HERE = Path(__file__).resolve().parent
DOMAINS_DIR = HERE.parent
CURRICULUM = Path(os.environ.get('TINITIATE_SQL_DIR', DOMAINS_DIR / 'SQL' / 'Excerises'))
sys.path.insert(0, str(DOMAINS_DIR / 'SQL' / 'Excerises'))
from company_paths import FOLDERS     # noqa: E402  (slug -> company folder, e.g. banking -> bank-harborstone)
BATCH_ID = 'BATCH_20260101_001'
EXTRACT_START = datetime(2026, 1, 1, 0, 0, 0, tzinfo=timezone.utc)
FORMATS = ('csv', 'json', 'parquet')

# Retired company names in the curriculum rows and the names that replace them.
RENAMES = {'Maple & Main Private Label Plant': 'Maple & Main Supply Chain Plant',
           'Private Label plant': 'Supply Chain plant',
           'Private label production receipt': 'Plant production receipt'}

# Curriculum descriptions are written for the small 5-row fixture. These fix the
# ones that name small-fixture IDs or retired names, so they describe this data.
TEXT_FIXES = {
    'Supplier 4 is the in-house Private Label plant': 'Supplier 50 is the in-house Maple & Main Supply Chain Plant',
    'produced in the Private Label plant': 'produced in the company plant',
    'receives private label production': 'receives finished goods from the company plant',
    'opening stock plus the signed seed movements equals QuantityOnHand':
        'opening stock plus the signed Closed movements equals QuantityOnHand',
    'The main business event; linked to its master and optionally to a related earlier event. '
    'The parent link is for teaching hierarchy traversal, not a guarantee of an acyclic graph.':
        'The main business event. The optional parent ID links an event to a related earlier event.',
}


def fix_text(s: str) -> str:
    for old, new in {**TEXT_FIXES, **RENAMES}.items():
        s = s.replace(old, new)
    return s


def snake_prose(text: str, model) -> str:
    """Rewrite course identifiers in prose (SupplierID, QuantityPerUnit, BillOfMaterials)
    as the file names students see (`supplier_id`, `quantity_per_unit`, `bill_of_materials`).
    Single words such as Status or Region are left alone because they read as plain English."""
    names = {c['name'] for t in model['tables'] for c in t['columns']} | {t['name'] for t in model['tables']}
    def sub(mm):
        word = mm[0]
        return f'`{snake(word)}`' if word in names else word
    return re.sub(r'(?<![`\w])[A-Z][a-z]+(?:[A-Z][a-z]*|ID)+(?![`\w])', sub, text)

# ---------------------------------------------------------------------------
# Per-company settings and project briefs. Tables and columns come from the
# curriculum; everything below is the lakehouse project built on top of them.
# ---------------------------------------------------------------------------
DOMAINS = {
    'retail': dict(
        company='Maple & Main Stores', catalog='maple_main_stores', source='STORE_POS',
        story='A chain of home-goods stores. Customers place orders through the web, in store or by phone; '
              'each order has line items and one or more payments.',
        gold=[
            ('dim_customer', 'One row per customer with region, first and latest order date, order count and lifetime order total.'),
            ('dim_product', 'One row per product with current catalog price and stock quantity.'),
            ('fact_order', 'One row per order: channel, status, order total, sum of line values, amount paid and balance due.'),
            ('fact_daily_sales', 'One row per order date and sales channel: order count, units, order total and amount paid.'),
        ],
        reports=[
            'Monthly order total by sales channel (A = web, B = store, C = phone) for 2024.',
            'Top 10 products by line revenue (Quantity × line UnitPrice). Use the historical line price, not the current catalog price.',
            'Payment reconciliation: for each order status, count orders that are fully paid, partly paid and unpaid. Closed should be fully paid, Open partly paid, Pending unpaid; list any exceptions.',
            'Orders whose total does not equal the sum of their line values.',
            'Customers with no orders, and customers with three or more orders (repeat buyers).',
        ]),
    'banking': dict(
        company='Harborstone Bank', catalog='harborstone_bank', source='CORE_BANKING',
        story='A regional bank. Customers hold accounts at branches; accounts post transactions, and customers can '
              'take out loans serviced through an account.',
        gold=[
            ('dim_branch', 'One row per branch with city and the number of accounts it holds.'),
            ('dim_account', 'One row per account with owner name, branch name and region.'),
            ('fact_daily_account_activity', 'One row per account and transaction date: credits, debits, fees, net flow and posting count.'),
            ('fact_loan_exposure', 'One row per loan with borrower, servicing account, branch, principal and annual rate.'),
        ],
        reports=[
            'Monthly credits, debits and fees by branch (TransactionType A = credit, B = debit, C = fee). Amounts are unsigned, so apply the sign yourself.',
            'Net flow per account for 2024 and the 10 accounts with the largest outflow.',
            'Loan principal and principal-weighted average rate by branch.',
            'Customer exposure: transaction total and loan principal per customer. Aggregate each measure separately before joining so loan principal is not multiplied by the number of transactions.',
            'Accounts with no transactions, and branches with no accounts.',
        ]),
    'pharma': dict(
        company='Novacrest Pharmaceuticals', catalog='novacrest_pharma', source='MFG_EXECUTION',
        story='A drug manufacturer. Suppliers produce batches of products; released batches are stocked in warehouses.',
        gold=[
            ('dim_product', 'One row per product with standard cost.'),
            ('fact_batch', 'One row per batch: supplier, product, type, status, cost, pack count and manufacture date.'),
            ('fact_inventory_snapshot', 'One row per batch and warehouse from the 2025-01-10 count, with product and supplier attached.'),
        ],
        reports=[
            'Batch cost and pack count by supplier and month (BatchType A = scheduled run, B = contract run, C = small run).',
            'Stock on hand by warehouse compared with warehouse capacity, as a utilisation percentage.',
            'Batches with no inventory rows. Check their status: held batches have no released stock.',
            'Products with zero stock across all warehouses.',
            'Average cost per pack by product, compared with the product standard cost.',
        ]),
    'healthcare': dict(
        company='AmeriMed Healthcare', catalog='amerimed_healthcare', source='EHR',
        story='A primary-care provider. Patients have encounters with doctors, and some encounters produce prescriptions.',
        gold=[
            ('dim_patient', 'One row per patient with region, first and latest encounter date and encounter count.'),
            ('fact_encounter', 'One row per encounter with patient, doctor, type, status, charge and service units.'),
            ('fact_prescription', 'One row per prescription with encounter date, doctor, medication and line cost (Quantity × UnitCost).'),
        ],
        reports=[
            'Encounters and total charges by month and encounter type (A = office visit, B = follow-up, C = telehealth).',
            'Doctor workload: encounters, distinct patients and charges per doctor.',
            'Encounters with no prescription, as a count and a percentage of all encounters.',
            'Top 10 medications by prescribed quantity and by estimated cost.',
            'Patients with four or more encounters in 2024.',
        ]),
    'oil': dict(
        company='Permian Ridge Energy', catalog='permian_ridge_energy', source='TERMINAL_MGMT',
        story='A lubricants distributor. Shipments leave terminal sites with a carrier and carry packaged product lines.',
        gold=[
            ('dim_site', 'One row per site with region and shipment count.'),
            ('dim_carrier', 'One row per carrier with active flag and shipment count.'),
            ('fact_shipment', 'One row per shipment: site, carrier, type, status, header value, sum of item values and item count.'),
            ('fact_daily_product_volume', 'One row per ship date and product: containers shipped and value.'),
        ],
        reports=[
            'Shipment value by site and month (ShipmentType A = contract, B = spot, C = terminal transfer).',
            'Carrier ranking by shipment count and value, active carriers only.',
            'Shipments whose header value does not equal the sum of their item extensions (Quantity × PricePerUnit), and shipments with no items.',
            'Top 10 products by containers shipped.',
            'Sites with no shipments.',
        ]),
    'retail_supply_chain': dict(
        company='Maple & Main Supply Chain', catalog='maple_main_supply_chain', source='ERP',
        story='The supply-chain arm of Maple & Main. Products are either bought from suppliers or made in the '
              'company plant from a bill of materials; warehouses record every stock movement and hold a balance per product.',
        gold=[
            ('fact_stock_movement', 'One row per movement with a signed quantity (+ for IN, − for OUT). Only Closed movements affect balances.'),
            ('fact_stock_position', 'One row per warehouse and product: opening quantity, net closed movements, calculated on hand, recorded on hand and reorder level.'),
            ('fact_production_material', 'One row per production order and material: required quantity (QuantityPerUnit × PlannedUnits) and actual quantity used.'),
        ],
        reports=[
            'Stock reconciliation: calculated on hand (opening + net closed movements) against the recorded QuantityOnHand, with any differences listed.',
            'Warehouse/product positions at or below the reorder level.',
            'Material variance per production order: actual usage minus required quantity. A missing usage row means no consumption was recorded.',
            'Receipts by supplier and month (MovementCategory A = receipt, B = dispatch, C = return).',
            'Made products (Sourcing = Made) with no completed production order.',
        ]),
    'retail_logistics': dict(
        company='Maple & Main Distribution', catalog='maple_main_distribution', source='TRANSPORT_MGMT',
        story='The delivery arm of Maple & Main. Shipments go to customers with a carrier; each shipment has packages '
              'and each package collects tracking scans.',
        gold=[
            ('fact_shipment', 'One row per shipment: customer, carrier, category, status, freight charge, declared packages and actual package count.'),
            ('fact_package_status', 'One row per package: latest scan status and time, first Delivered time, promised date and days late.'),
            ('fact_daily_freight', 'One row per ship date and carrier: shipments, packages and freight charge.'),
        ],
        reports=[
            'On-time delivery rate by carrier, using the first Delivered scan against PromisedDate.',
            'Current status of every package from its latest scan, with packages that have no scans shown separately.',
            'Freight charge by month and shipment category (A = standard, B = express, C = freight).',
            'Shipments where DeclaredPackages differs from the number of package rows.',
            'Carriers by average transit days (first PickedUp scan to first Delivered scan).',
        ]),
    'ecommerce': dict(
        company='Everyday Bazaar', catalog='everyday_bazaar', source='MARKETPLACE',
        story='An online marketplace with high daily order volume: about 32,000 orders in 2024 from 2,000 customers '
              'and 80 sellers, with evening and weekend peaks, a Bazaar Days sale on 16–17 July and a holiday rush.',
        gold=[
            ('dim_customer', 'One row per customer with first order date, order count and lifetime value.'),
            ('dim_seller', 'One row per seller with department, order count and sales.'),
            ('fact_order', 'One row per order: customer, seller, channel, status, order total, line value and paid amount. Partition by order date.'),
            ('fact_hourly_orders', 'One row per order date and hour: orders, items and order total.'),
        ],
        reports=[
            'Daily order count and order total for 2024, and the 10 busiest days. Check that Bazaar Days (16–17 July) stand out.',
            'Orders by hour of day and day of week, to show the evening and weekend peaks.',
            'Repeat-buyer rate by month: customers whose order that month was not their first.',
            'Seller league table by department: orders, sales and average order value.',
            'Payment reconciliation by status and payment method. Open cash-on-delivery (COD) orders are expected to be unpaid.',
        ]),
    'brokerage': dict(
        company='Ridgeline Securities', catalog='ridgeline_securities', source='ORDER_MGMT',
        story='A retail brokerage. Clients hold brokerage accounts and place buy orders for securities; each order can '
              'be filled by several partial executions.',
        gold=[
            ('dim_account', 'One row per brokerage account with client name and region.'),
            ('fact_order_fill', 'One row per trade order: requested quantity, executed quantity, fill status derived from quantities, '
                                'weighted average execution price (NULL when unfilled) and executed notional.'),
            ('fact_daily_security_activity', 'One row per execution date and security: executions, quantity and gross executed value.'),
        ],
        reports=[
            'Fill status (Filled, Partial, Unfilled) derived from quantities, compared with WorkflowStatus.',
            'Weighted average execution price per order. Leave it NULL for unfilled orders, not zero.',
            'Gross executed value by security and month.',
            'Client activity: orders, executed notional and distinct securities per client.',
            'Orders whose executed quantity exceeds the requested quantity (there should be none).',
        ]),
}


# Gold tables and reports that use the added tables (extensions.py).
EXTRA_GOLD = {
    'retail': [('dim_store', 'One row per store with format, region, active staff count and stock units on hand.'),
               ('fact_returns', 'One row per returned line with product category, reason, refund and days from delivery.')],
    'banking': [('dim_customer', 'Customer 360: profile, primary address, latest credit score and band, products held.'),
                ('fact_card_spend_daily', 'One row per day, card type and merchant category: approved spend, declines, fraud flags.'),
                ('fact_loan_payment', 'One row per instalment with days late and an aging bucket.')],
    'pharma': [('fact_quality_test', 'One row per test with batch, product, ingredient class and pass/fail.'),
               ('fact_sales_line', 'One row per sales line with customer type, warehouse, product, packs and revenue.')],
    'healthcare': [('fact_claim', 'One row per claim with payer, payer type, billed, allowed, paid and days to adjudicate.'),
                   ('fact_appointment', 'One row per appointment with clinic, doctor, mode and outcome (completed / no-show / cancelled).')],
    'oil': [('fact_invoice', 'One row per invoice: customer, amount, paid to date, balance and days past due on 2025-01-31.'),
            ('fact_shipment_assignment', 'One row per shipment with carrier, vehicle type, capacity used % and driver.')],
    'retail_supply_chain': [('fact_purchase_order', 'One row per PO line: supplier, ordered vs received units, lead time planned vs actual.'),
                            ('fact_cycle_count', 'One row per count with variance units and variance value at unit cost.')],
    'retail_logistics': [('fact_delivery_attempt', 'One row per attempt with carrier, driver, outcome and attempt number.'),
                         ('fact_carrier_billing', 'One row per carrier and month: billed amount vs rated cost from the rate card.')],
    'ecommerce': [('fact_seller_month', 'One row per seller and month: orders, gross sales, commission, net payout, returns.'),
                  ('fact_review', 'One row per review with product category, brand, rating and whether the line was returned.')],
    'brokerage': [('fact_position_daily', 'One row per account, security and day: shares held, close price and market value.'),
                  ('fact_account_cash', 'One row per account and month: deposits, dividends, fees and net cash flow.')],
}
EXTRA_REPORTS = {
    'retail': ['Return rate and refund value by product category; flag categories above 8%.',
               'Average rating per product with at least five reviews, and how returned lines rate compared with kept ones.',
               'Loyalty tier mix: members per tier and their share of Closed order value. Check points_balance against Orders.',
               'Revenue uplift during each promotion window compared with the four weeks before it.'],
    'banking': ['Customer 360: one row per customer with total deposit balance, loan principal, card count and latest credit score.',
                'Loan delinquency aging (on time, 1-30, 31-60, 60+ days late or missed) by loan product.',
                'Monthly approved card spend by merchant category, approval rate and fraud rate.',
                'Recalculate every CurrentBalance from OpeningBalance and Closed Transactions; list any mismatch.'],
    'pharma': ['First-pass yield: share of batches with no failed quality test, by supplier and BatchType.',
               'Days from manufacture to release per product; the slowest 10 batches.',
               'Q1 2025 revenue by customer type and warehouse, and the five best-selling products.',
               'Temperature excursions per warehouse in 2024, and stock held at those warehouses.'],
    'healthcare': ['No-show and cancellation rate by clinic and visit mode.',
                   'Claim denial rate and average days to adjudicate by payer.',
                   'Top 10 primary diagnoses, and the share of them with a prescription.',
                   'Average blood pressure by age band (from PatientDemographics) for in-person visits.'],
    'oil': ['Accounts receivable aging on 2025-01-31: current, 1-30, 31-60, 60+ days past due, by customer.',
            'Days sales outstanding (DSO) by customer industry.',
            'Average vehicle capacity utilisation (UnitCount / CapacityContainers) by carrier and vehicle type.',
            'Safety incidents and lost work days per site; incident rate per 100 shipments.'],
    'retail_supply_chain': ['Supplier on-time rate: receipts on or before ExpectedDate, by supplier.',
                            'Cycle-count accuracy by warehouse: share of counts with zero variance and total variance value.',
                            'Dispatched units by store and month.',
                            'Open purchase orders (not yet received) and the stock positions they will top up.'],
    'retail_logistics': ['First-attempt delivery rate by carrier (packages delivered without a failed attempt).',
                         'Rated cost from CarrierRates vs FreightCharge per shipment, summarised by carrier.',
                         'Claim value by claim type and carrier, and approval rate.',
                         'Average rating by carrier, and whether late packages rate lower.'],
    'ecommerce': ['Return rate by department and category; the 10 most-returned products.',
                  'Coupon performance: orders, discount given and average order value per coupon. Check Bazaar Days.',
                  'Seller payout reconciliation: recompute GrossSales from Orders and compare with SellerPayouts.',
                  'Delivery time (PlacedAt to DeliveredAt) by delivery method and month.'],
    'brokerage': ['Portfolio value per client on 2024-12-31 from Positions and DailyPrices.',
                  'Unrealised gain or loss per position: MarketValue − Quantity × AverageCost.',
                  'Dividend income per account and security, recomputed from Dividends and execution history.',
                  'Commission revenue by month and asset class; share of trades that were commission-free.'],
}


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def snake(name: str) -> str:
    name = re.sub(r'ID$', 'Id', name)
    return re.sub(r'(?<=[a-z0-9])(?=[A-Z])|(?<=[A-Z])(?=[A-Z][a-z])', '_', name).lower()


def kind(sql_type: str) -> str:
    t = sql_type.lower()
    if t == 'int':
        return 'int'
    if t == 'bit':
        return 'bool'
    if t.startswith('decimal'):
        return 'decimal'
    if t == 'date':
        return 'date'
    if t.startswith('datetime'):
        return 'timestamp'
    return 'string'


def spark_type(sql_type: str) -> str:
    k = kind(sql_type)
    if k == 'decimal':
        return sql_type.upper().replace(' ', '')
    return {'int': 'INT', 'bool': 'BOOLEAN', 'date': 'DATE', 'timestamp': 'TIMESTAMP', 'string': 'STRING'}[k]


def clean(value, sql_type):
    """Normalise a curriculum value to the file representation."""
    if value is None:
        return None
    k = kind(sql_type)
    if k == 'date':
        s = str(value)
        return f'{s[:4]}-{s[4:6]}-{s[6:8]}' if re.fullmatch(r'\d{8}', s) else s
    if k == 'bool':
        return bool(value)
    if k == 'decimal':
        return float(value)
    if k == 'int':
        return int(value)
    s = str(value)
    for old, new in RENAMES.items():
        s = s.replace(old, new)
    return s


def load_models():
    if not CURRICULUM.is_dir():
        sys.exit(f'Curriculum folder not found: {CURRICULUM}\nSet TINITIATE_SQL_DIR to its location.')
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(CURRICULUM))
    from realistic_data import build           # noqa: E402  (curriculum module)
    from large_data_setup import validate      # noqa: E402
    sys.path.insert(0, str(HERE))
    from extensions import extend               # noqa: E402  (extra tables around the course ones)
    models = json.loads((CURRICULUM / 'domain_models.json').read_text(encoding='utf-8'))
    out = []
    for m in models:
        big = build(m)
        validate(big)                           # course tables: keys, FKs, CHECKs, lengths, minimum counts
        big['tables'] += extend(big)
        validate_all(big)                       # every table, course and extended together
        out.append(big)
    return out


def validate_all(model):
    """Load every table into SQLite with its PK, UNIQUE, CHECK and FK rules and fail on any violation."""
    import sqlite3
    db = sqlite3.connect(':memory:')
    names = [t['name'] for t in model['tables']]
    assert len(names) == len(set(names)), f'duplicate table names in {model["slug"]}'
    for t in model['tables']:
        cols = []
        for c in t['columns']:
            typ = 'INTEGER' if c['type'] in ('int', 'bit') else 'NUMERIC' if c['type'].startswith('decimal') else 'TEXT'
            cols.append(f'[{c["name"]}] {typ} {"NOT NULL" if "NOT NULL" in (c.get("rule") or "") else ""}')
        cols.append(f'PRIMARY KEY ([{t["key"]}])')
        cols += [f'UNIQUE ({u})' for u in t['unique']]
        cols += [f'CHECK ({c})' for c in t['checks'] if not c.startswith('LEN(')]
        cols += [f'FOREIGN KEY ([{f["column"]}]) REFERENCES [{f["parent"]}] ([{f["key"]}])' for f in t['fks']]
        db.execute(f'CREATE TABLE [{t["name"]}] (' + ','.join(cols) + ')')
    for t in model['tables']:
        for r in t['rows']:
            for c, v in zip(t['columns'], r):
                size = re.fullmatch(r'n?varchar\((\d+)\)', c['type'])
                assert not size or v is None or len(str(v)) <= int(size[1]), (model['slug'], t['name'], c['name'], v)
        db.executemany(f'INSERT INTO [{t["name"]}] VALUES (' + ','.join('?' * len(t['columns'])) + ')', t['rows'])
    bad = db.execute('PRAGMA foreign_key_check').fetchall()
    assert not bad, (model['slug'], bad[:5])
    db.close()


# ---------------------------------------------------------------------------
# Data files
# ---------------------------------------------------------------------------
def table_records(table, cfg):
    cols = table['columns']
    names = [snake(c['name']) for c in cols]
    records = []
    recorded = next((i for i, c in enumerate(cols) if c['name'] == 'RecordedAt'), None)
    for n, row in enumerate(table['rows']):
        rec = {name: clean(v, c['type']) for name, v, c in zip(names, row, cols)}
        if recorded is not None and row[recorded]:
            updated = rec[names[recorded]]
        else:
            updated = (EXTRACT_START + timedelta(seconds=n)).isoformat(timespec='seconds')
        rec.update(op='I', source_updated_at=updated, source_system=cfg['source'], source_batch_id=BATCH_ID)
        records.append(rec)
    return names, records


def arrow_schema(table):
    fields = []
    for c in table['columns']:
        k = kind(c['type'])
        typ = {'int': pa.int64(), 'bool': pa.bool_(), 'decimal': pa.float64()}.get(k, pa.string())
        fields.append(pa.field(snake(c['name']), typ))
    fields += [pa.field(f, pa.string()) for f in ('op', 'source_updated_at', 'source_system', 'source_batch_id')]
    return pa.schema(fields)


def csv_value(v):
    if v is None:
        return ''
    if isinstance(v, bool):
        return 'true' if v else 'false'
    if isinstance(v, float):
        return f'{v:.4f}'.rstrip('0').rstrip('.') if v != int(v) else f'{v:.2f}'
    return v


def write_data(root: Path, table, cfg):
    tname = snake(table['name'])
    names, records = table_records(table, cfg)
    header = names + ['op', 'source_updated_at', 'source_system', 'source_batch_id']
    stem = f'{tname}_batch_001'
    for fmt in FORMATS:
        (root / fmt / tname).mkdir(parents=True, exist_ok=True)
    with open(root / 'csv' / tname / f'{stem}.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(header)
        for r in records:
            w.writerow([csv_value(r[h]) for h in header])
    with open(root / 'json' / tname / f'{stem}.json', 'w', encoding='utf-8', newline='\n') as f:
        for r in records:
            f.write(json.dumps(r, ensure_ascii=False, separators=(',', ':')) + '\n')
    pq.write_table(pa.Table.from_pylist(records, schema=arrow_schema(table)),
                   root / 'parquet' / tname / f'{stem}.parquet', compression='snappy')
    return len(records)


# ---------------------------------------------------------------------------
# SQL (Databricks / Spark SQL, same pattern as data-appliance-retail_banking)
# ---------------------------------------------------------------------------
META_BRONZE = ('op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,\n'
               '  bronze_ingested_at TIMESTAMP, source_file STRING')
META_SILVER = ('is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,\n'
               '  silver_updated_at TIMESTAMP')


def wrap(items, indent='  ', width=88):
    lines, line = [], indent
    for i, item in enumerate(items):
        piece = item + (', ' if i < len(items) - 1 else '')
        if len(line) + len(piece) > width and line.strip():
            lines.append(line.rstrip())
            line = indent
        line += piece
    lines.append(line.rstrip().rstrip(','))
    return '\n'.join(lines)


def table_format(i):
    return FORMATS[i % 3]


def sql_files(m, cfg):
    cat = cfg['catalog']
    tables = m['tables']
    files = {}

    ddl = [f'-- {cfg["company"]}: Bronze tables (Databricks / Spark SQL).',
           f'-- Replace `{cat}` if you use another catalog.',
           f'CREATE CATALOG IF NOT EXISTS {cat};',
           f'CREATE SCHEMA IF NOT EXISTS {cat}.landing;',
           f'CREATE VOLUME IF NOT EXISTS {cat}.landing.source_data;',
           f'CREATE SCHEMA IF NOT EXISTS {cat}.bronze;', '',
           '-- Bronze keeps every source value as a string, plus the CDC envelope and load metadata.',
           '-- Typing and validation happen in Silver.']
    for t in tables:
        cols = [f'{snake(c["name"])} STRING' for c in t['columns']]
        ddl += ['', f'CREATE TABLE IF NOT EXISTS {cat}.bronze.{snake(t["name"])} (',
                wrap(cols) + ',', '  ' + META_BRONZE, ') USING DELTA;']
    files['01_bronze_ddl.sql'] = '\n'.join(ddl) + '\n'

    load = [f'-- {cfg["company"]}: load the landing files into Bronze.',
            f'-- Upload the csv/, json/ and parquet/ folders to /Volumes/{cat}/landing/source_data/',
            '-- (or change the path prefix below to your landing location).',
            '--',
            '-- Tables are deliberately routed through different formats so you practise all three.',
            '-- Every table exists in every format: swap the folder and FILEFORMAT to change it.',
            '-- Columns are cast to STRING explicitly, so typed Parquet/JSON values land safely.',
            "-- COPY INTO skips files it has already loaded ('force'='false'), so reruns are safe."]
    for i, t in enumerate(tables):
        fmt = table_format(i)
        tname = snake(t['name'])
        cols = [f'CAST({snake(c["name"])} AS STRING) {snake(c["name"])}' for c in t['columns']]
        cols += ['op', 'source_updated_at', 'source_system', 'source_batch_id',
                 'current_timestamp() bronze_ingested_at', '_metadata.file_path source_file']
        opts = "FORMAT_OPTIONS ('header'='true') " if fmt == 'csv' else ''
        load += ['', f'COPY INTO {cat}.bronze.{tname}', 'FROM (', '  SELECT', wrap(cols, '    '),
                 f"  FROM '/Volumes/{cat}/landing/source_data/{fmt}/{tname}'", ')',
                 f"FILEFORMAT = {fmt.upper()} {opts}COPY_OPTIONS ('force'='false');"]
    load += ['', '-- Row counts after the initial load.',
             '\nUNION ALL\n'.join(f"SELECT '{snake(t['name'])}' table_name, count(*) row_count "
                                  f"FROM {cat}.bronze.{snake(t['name'])}" for t in tables) + ';']
    files['02_bronze_load.sql'] = '\n'.join(load) + '\n'

    sdl = [f'-- {cfg["company"]}: Silver tables. Typed, deduplicated current state per business key.',
           '-- Change Data Feed keeps row-level history for downstream Gold jobs.',
           f'CREATE SCHEMA IF NOT EXISTS {cat}.silver;']
    for t in tables:
        cols = []
        for c in t['columns']:
            nn = ' NOT NULL' if c['name'] == t['key'] else ''
            cols.append(f'{snake(c["name"])} {spark_type(c["type"])}{nn}')
        sdl += ['', f'CREATE TABLE IF NOT EXISTS {cat}.silver.{snake(t["name"])} (',
                wrap(cols) + ',', '  ' + META_SILVER,
                ') USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);']
    files['03_silver_ddl.sql'] = '\n'.join(sdl) + '\n'

    mg = [f'-- {cfg["company"]}: Bronze to Silver CDC merge. Safe to rerun.',
          '--   I/U: insert or replace with the latest image per key',
          '--   D  : keep the row with is_deleted = true (soft delete)',
          '-- Only a newer source_updated_at replaces a Silver row, so replaying a batch changes nothing.',
          '-- Timestamps without an offset are UTC.']
    for t in tables:
        tname = snake(t['name'])
        key = snake(t['key'])
        exprs = []
        for c in t['columns']:
            n, k = snake(c['name']), kind(c['type'])
            if k == 'string':
                exprs.append(f"nullif(trim({n}), '') AS {n}")
            else:
                exprs.append(f'try_cast({n} AS {spark_type(c["type"])}) AS {n}')
        exprs += ["op = 'D' AS is_deleted", 'try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at',
                  'source_system', 'source_batch_id', 'current_timestamp() AS silver_updated_at']
        mg += ['', f'CREATE OR REPLACE TEMP VIEW stg_{tname} AS', 'SELECT', wrap(exprs),
               f'FROM {cat}.bronze.{tname}',
               f'WHERE try_cast({key} AS INT) IS NOT NULL',
               f'QUALIFY row_number() OVER (PARTITION BY try_cast({key} AS INT)',
               '  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;',
               f'MERGE INTO {cat}.silver.{tname} t USING stg_{tname} s ON t.{key} = s.{key}',
               'WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *',
               'WHEN NOT MATCHED THEN INSERT *;']
    files['04_silver_cdc_merge.sql'] = '\n'.join(mg) + '\n'
    return files


# ---------------------------------------------------------------------------
# Documentation
# ---------------------------------------------------------------------------
def mermaid(m):
    lines = ['erDiagram']
    for t in m['tables']:
        for f in t['fks']:
            if f['parent'] == t['name']:
                continue
            col = snake(f['column'])
            card = '||--||' if f['column'] == t['key'] else '||--o{'     # 1:1 extension tables share the parent key
            lines.append(f'    {snake(f["parent"]).upper()} {card} {snake(t["name"]).upper()} : "{col}"')
    # Keys only: with 15+ tables a full column list makes the diagram unreadable.
    # Every column is in the column dictionary below.
    for t in m['tables']:
        lines.append(f'    {snake(t["name"]).upper()} {{')
        fk_cols = {f['column'] for f in t['fks']}
        for c in t['columns']:
            if c['name'] == t['key'] or c['name'] in fk_cols:
                tag = 'PK' if c['name'] == t['key'] else 'FK'
                if c['name'] == t['key'] and c['name'] in fk_cols:
                    tag = 'PK, FK'
                lines.append(f'        {spark_type(c["type"]).split("(")[0].lower()} {snake(c["name"])} {tag}')
        lines.append('    }')
    return '\n'.join(lines)


def rule_text(t):
    rules = []
    rules += [f'Unique: `{", ".join(snake(x.strip()) for x in u.split(","))}`' for u in t['unique']]
    for chk in t['checks']:
        if chk.startswith('LEN(LTRIM(RTRIM('):
            col = re.search(r'RTRIM\((\w+)\)', chk)[1]
            rules.append(f'`{snake(col)}` is not blank')
            continue
        parts = re.split(r"('[^']*')", chk)          # leave quoted literals alone
        parts = [p if p.startswith("'") else re.sub(
            r'\b[A-Z][A-Za-z]*\b',
            lambda mm: mm[0] if mm[0] in ('IN', 'IS', 'NULL', 'NOT', 'OR', 'AND', 'BETWEEN') else snake(mm[0]), p)
            for p in parts]
        rules.append('`' + ''.join(parts) + '`')
    return rules


def domain_readme(m, cfg, counts, sizes):
    slug = m['slug']
    out = [f'# {cfg["company"]} ({m["title"]})', '',
           cfg['story'], '',
           f'**[Download the complete dataset (zip)](../lakehouse.zip)**: CSV, JSON, Parquet, SQL and this guide.', '',
           '| | |', '|---|---|',
           f'| Company | {cfg["company"]} |',
           f'| Curriculum domain | `{slug}` (same tables and keys as the SQL course) |',
           f'| Tables | {len(m["tables"])}: {sum(not t.get("extension") for t in m["tables"])} from the SQL course, '
           f'{sum(bool(t.get("extension")) for t in m["tables"])} added for the project |',
           f'| Rows | {sum(counts.values()):,} |',
           f'| Formats | CSV, newline-delimited JSON, Parquet (same rows in each) |',
           f'| Source system | `{cfg["source"]}`, batch `{BATCH_ID}` |',
           f'| Databricks catalog | `{cfg["catalog"]}` |', '',
           '## What to do with it', '',
           'Start with [PROJECT.md](PROJECT.md). It lists the Gold tables and reports to build.', '',
           '## Data model', '',
           '```mermaid', mermaid(m), '```', '',
           '## Tables', '',
           'Tables marked **Course** are the ones used in the SQL course assignments, unchanged. '
           'The **Added** tables extend the same company and join to the course tables by key.', '',
           '| Table | Source | Rows | Primary key | Description |', '|---|---|---:|---|---|']
    for t in m['tables']:
        desc = (t.get('purpose') or '').replace('|', '/')
        source = 'Added' if t.get('extension') else f'Course ({t["name"]})'
        out.append(f'| [`{snake(t["name"])}`](#{snake(t["name"]).replace("_", "-")}) | {source} | '
                   f'{counts[t["name"]]:,} | `{snake(t["key"])}` | {desc} |')
    out += ['', '## Business rules', '', m['business'], '']
    if m.get('fixture_notes'):
        out += [m['fixture_notes'], '']
    out += ['- Amounts on header rows are already totals. Do not multiply them by package, unit or item counts.',
            '- Every foreign key matches a parent row. NULLs are real NULLs, not zero.',
            '- All data is fictional. Emails use example.com. Amounts are illustrative training values.', '']
    out += ['## Column dictionary', '']
    for t in m['tables']:
        fks = {f['column']: f for f in t['fks']}
        out += [f'### {snake(t["name"])}', '',
                '| Column | Type | Null | Notes |', '|---|---|---|---|']
        for c in t['columns']:
            notes = []
            if c['name'] == t['key']:
                notes.append('Primary key')
            if c['name'] in fks:
                notes.append(f'→ `{snake(fks[c["name"]]["parent"])}.{snake(fks[c["name"]]["key"])}`')
            null = 'No' if 'NOT NULL' in (c.get('rule') or '') or c['name'] == t['key'] else 'Yes'
            out.append(f'| `{snake(c["name"])}` | {spark_type(c["type"])} | {null} | {"; ".join(notes)} |')
        rules = rule_text(t)
        if rules:
            out += ['', 'Rules: ' + '; '.join(rules) + '.']
        out.append('')
    out += ['### CDC envelope (every table)', '',
            '| Column | Meaning |', '|---|---|',
            '| `op` | `I` insert, `U` update, `D` delete. The initial load is all `I`. |',
            '| `source_updated_at` | When the source system changed the row (UTC). Latest wins in Silver. |',
            '| `source_system` | Name of the system that sent the row. |',
            '| `source_batch_id` | Delivery the row arrived in. (Named source_batch_id so it never clashes with a business column such as pharma `batches.batch_id`.) |', '',
            '## Files', '',
            '```text',
            f'{slug}/',
            '├── README.md        this guide',
            '├── PROJECT.md       the assignment',
            '├── csv/<table>/<table>_batch_001.csv',
            '├── json/<table>/<table>_batch_001.json      (one JSON object per line)',
            '├── parquet/<table>/<table>_batch_001.parquet',
            '└── sql/',
            '    ├── 01_bronze_ddl.sql        catalog, landing volume and Bronze tables',
            '    ├── 02_bronze_load.sql       COPY INTO from the landing volume',
            '    ├── 03_silver_ddl.sql        typed Silver tables',
            '    └── 04_silver_cdc_merge.sql  dedupe + MERGE with soft deletes',
            '```', '',
            f'Format sizes: CSV {sizes["csv"]}, JSON {sizes["json"]}, Parquet {sizes["parquet"]}.', '',
            '## Run it on Databricks', '',
            f'1. Run `sql/01_bronze_ddl.sql`. It creates the `{cfg["catalog"]}` catalog and the landing volume.',
            f'2. Upload the `csv`, `json` and `parquet` folders to `/Volumes/{cfg["catalog"]}/landing/source_data/`.',
            '3. Run `sql/02_bronze_load.sql` and check the row counts match the table above.',
            '4. Run `sql/03_silver_ddl.sql`, then `sql/04_silver_cdc_merge.sql`.',
            '5. Build Gold from [PROJECT.md](PROJECT.md).', '',
            'Other engines: the CSV files load into PostgreSQL, SQL Server, Snowflake or DuckDB as-is. '
            'For SQL Server, the course `schema_solution.sql` creates matching tables with the course column names.', '']
    return '\n'.join(out)


def project_md(m, cfg):
    cat = cfg['catalog']
    out = [f'# {cfg["company"]}: lakehouse project', '',
           f'Dataset guide: [README.md](README.md). Catalog: `{cat}`.', '',
           '## Goal', '',
           f'Build a Bronze → Silver → Gold pipeline for {cfg["company"]} and answer the business questions below from Gold.', '',
           '## Part 1: Bronze and Silver (scripts provided)', '',
           'Run `sql/01` to `sql/04`. Then check:', '',
           '- Row counts in Bronze and Silver match the table counts in the README.',
           '- Running `02_bronze_load.sql` and `04_silver_cdc_merge.sql` a second time changes nothing.',
           '- Every foreign key in Silver finds its parent row (write one anti-join per relationship).', '',
           '## Part 2: Data quality checks', '',
           'Write one query per rule that returns the rows breaking it. All should return zero rows on this data.', '']
    for t in m['tables']:
        rules = rule_text(t)
        if rules:
            out.append(f'- `{snake(t["name"])}`: ' + '; '.join(rules))
    out += ['', f'## Part 3: Gold tables (`{cat}.gold`)', '',
            'Create each table, then fill it from Silver with `INSERT OVERWRITE` or `MERGE`. Exclude soft-deleted rows.', '',
            '| Table | Grain and contents |', '|---|---|']
    out += [f'| `{name}` | {desc} |' for name, desc in cfg['gold']]
    out += ['', '## Part 4: Reports', '', 'Answer from Gold where you can. Save each query as `sql/report_NN.sql`.', '']
    out += [f'{i}. {r}' for i, r in enumerate(cfg['reports'], 1)]
    out += ['', '## Part 5: Change data (stretch)', '',
            'Create a `batch_002` file for one table with a few `U` rows (a later `source_updated_at`), one `D` row and one '
            'repeated row from batch 001. Load it, rerun the merge and show the Change Data Feed with '
            f'`table_changes(\'{cat}.silver.<table>\', 1)`.', '',
            '## What to submit', '',
            '- Your Gold DDL and transform SQL.',
            '- The data-quality and report queries, with a screenshot or export of each result.',
            '- A short note on one design decision (for example, how you avoided double-counting).', '']
    return '\n'.join(out)


def human(n):
    for unit in ('B', 'KB', 'MB', 'GB'):
        if n < 1024 or unit == 'GB':
            return f'{n:.0f} {unit}' if unit == 'B' else f'{n:.1f} {unit}'
        n /= 1024


def folder_size(p: Path):
    return sum(f.stat().st_size for f in p.rglob('*') if f.is_file())


def catalog_readme(rows):
    out = ['# Company datasets', '',
           'Nine fictional companies from the Tinitiate SQL course, each packaged as a downloadable lakehouse project. '
           'Every company keeps its course tables unchanged, so the SQL you practised carries straight over, and adds '
           'ten or more related tables (staff, addresses, history, billing and more) so the data looks like a real '
           'source system.', '',
           'Each dataset has the same layout: CSV, JSON and Parquet copies of every table, Databricks Bronze/Silver scripts, '
           'a data guide and a project brief.', '',
           '| Company | Domain | Tables | Rows | Guide | Project | Download |', '|---|---|---:|---:|---|---|---|']
    for r in rows:
        out.append(f'| {r["company"]} | {r["title"]} | {r["tables"]} | {r["rows"]:,} | '
                   f'[README]({r["folder"]}/lakehouse/README.md) | [PROJECT]({r["folder"]}/lakehouse/PROJECT.md) | '
                   f'[lakehouse.zip]({r["folder"]}/lakehouse.zip) ({r["zip"]}) |')
    out += ['', '## For students', '',
            '1. Download the zip for the company you were assigned and unzip it.',
            '2. Read `README.md` for the tables and rules, then `PROJECT.md` for the tasks.',
            '3. Load the files on Databricks with the scripts in `sql/`, or into any database from the CSV files.', '',
            '## For instructors', '',
            'Rebuild everything from the course definitions with:', '',
            '```bash', 'python domains/full_model/build_domains.py', 'python domains/full_model/test_domains.py   # checks every stated business rule (needs duckdb)', 'python build_site.py                          # refresh the site pages', '```', '',
            'The course tables come straight from the course. The added tables are generated in `domains/full_model/extensions.py`.', '',
            'The script reads the course in `domains/SQL/Excerises` (set `TINITIATE_SQL_DIR` to use another copy), '
            'validates keys, foreign keys and CHECK rules, and rewrites each company\'s `lakehouse/`, `lakehouse.zip` and `sql/full/`. '
            'It needs Python 3.9+ and `pyarrow`.', '',
            'All data is fictional and for training only.', '']
    return '\n'.join(out)


def sqlserver_files(m):
    """sql/full/: SQL Server DDL and data for every table (same writers as the course's data_setup.sql)."""
    from domain_projects import ddl, insert   # curriculum module
    slug = m['slug']

    def rows(t):   # bit columns hold True/False in the extension rows; SQL Server wants 1/0
        bits = [i for i, c in enumerate(t['columns']) if c['type'] == 'bit']
        return [[(int(v) if i in bits and isinstance(v, bool) else v) for i, v in enumerate(r)] for r in t['rows']]

    head = [f'-- {m["title"]}: full source system, {len(m["tables"])} tables '
            f'({sum(not t.get("extension") for t in m["tables"])} from the SQL course, '
            f'{sum(bool(t.get("extension")) for t in m["tables"])} added). Generated by domains/full_model/build_domains.py.',
            f"IF SCHEMA_ID(N'{slug}') IS NULL EXEC(N'CREATE SCHEMA [{slug}] AUTHORIZATION dbo;');"]
    schema = head + [ddl(m, t) for t in m['tables']]
    data = head[:1] + ['-- Run schema_solution.sql first, in an empty practice database. Parent tables load first.',
                       'SET NOCOUNT ON;', 'SET XACT_ABORT ON;', 'BEGIN TRANSACTION;']
    for t in m['tables']:
        data.append(f"-- {t['name']}: {len(t['rows'])} rows")
        r = rows(t)
        for start in range(0, len(r), 1000):    # SQL Server allows 1,000 row constructors per INSERT
            data.append(insert(m, t, r[start:start + 1000]))
    data.append('COMMIT TRANSACTION;')
    model = {'slug': slug, 'title': m['title'], 'business': m['business'], 'fixture_notes': m.get('fixture_notes', ''),
             'tables': [{k: v for k, v in t.items() if k != 'rows'} | {'row_count': len(t['rows']), 'extension': bool(t.get('extension'))}
                        for t in m['tables']]}
    return {'schema_solution.sql': '\n'.join(schema) + '\n', 'data_setup.sql': '\n'.join(data) + '\n',
            'model.json': json.dumps(model, indent=1, ensure_ascii=False) + '\n'}


def main():
    models = load_models()
    summary = []
    for m in models:
        slug = m['slug']
        cfg = dict(DOMAINS[slug])
        prose = lambda s: snake_prose(fix_text(s or ''), m)
        m['fixture_notes'] = prose(m.get('fixture_notes'))
        m['business'] = prose(m['business'])
        for t in m['tables']:
            t['purpose'] = prose(t.get('purpose'))
        cfg['gold'] = [(name, prose(desc)) for name, desc in cfg['gold'] + EXTRA_GOLD.get(slug, [])]
        cfg['reports'] = [prose(r) for r in cfg['reports'] + EXTRA_REPORTS.get(slug, [])]
        company = DOMAINS_DIR / FOLDERS[slug]
        full = company / 'sql' / 'full'
        full.mkdir(parents=True, exist_ok=True)
        for name, text in sqlserver_files(m).items():
            (full / name).write_text(text, encoding='utf-8', newline='\n')
        root = company / 'lakehouse'
        if root.exists():
            shutil.rmtree(root)
        root.mkdir()
        counts = {t['name']: write_data(root, t, cfg) for t in m['tables']}
        (root / 'sql').mkdir()
        for name, text in sql_files(m, cfg).items():
            (root / 'sql' / name).write_text(text, encoding='utf-8', newline='\n')
        (root / 'PROJECT.md').write_text(project_md(m, cfg), encoding='utf-8', newline='\n')
        sizes = {fmt: human(folder_size(root / fmt)) for fmt in FORMATS}
        (root / 'README.md').write_text(domain_readme(m, cfg, counts, sizes), encoding='utf-8', newline='\n')
        zpath = company / 'lakehouse.zip'
        with zipfile.ZipFile(zpath, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
            for f in sorted(root.rglob('*')):
                if f.is_file():
                    # Fixed timestamp so rebuilding identical data gives an identical zip.
                    info = zipfile.ZipInfo(f'{slug}/{f.relative_to(root).as_posix()}', (2026, 1, 1, 0, 0, 0))
                    info.compress_type = zipfile.ZIP_DEFLATED
                    info.external_attr = 0o644 << 16
                    z.writestr(info, f.read_bytes(), compresslevel=9)
        sizes['zip'] = human(zpath.stat().st_size)
        summary.append(dict(slug=slug, folder=FOLDERS[slug], company=cfg['company'], title=m['title'], tables=len(m['tables']),
                            rows=sum(counts.values()), zip=sizes['zip']))
        print(f'{slug:20s} {len(counts)} tables {sum(counts.values()):>8,} rows  zip {sizes["zip"]}')
    (DOMAINS_DIR / 'LAKEHOUSE.md').write_text(catalog_readme(summary), encoding='utf-8', newline='\n')


if __name__ == '__main__':
    main()
