"""Company-specific content for the domain & architecture guides (see domain_guides.py).

One entry per company (keys are the MODELS slugs). Everything that is the same for all companies (architecture,
data flows, platform reports, reliability, generic interview questions) lives in domain_guides.py.
SQL is Postgres, on the RDS copy that AWS Control Tower creates (snake_case names, schema = the SQL Server schema).
"""

GUIDES = {}

# --------------------------------------------------------------------------------------------- healthcare
GUIDES['healthcare'] = dict(
    codes='`EncounterType` A = office visit, B = follow-up, C = telehealth. In the large practice data all doctors practise Family Medicine (the small sample has several specialties).',
    event='Encounters', child='Prescriptions',
    intro='''**AmeriMed Healthcare** is a fictional network of clinics in four US regions (North, South, East, West). Patients visit a clinic, see a doctor, may get medications prescribed, and are charged for the visit. The company needs to know what is happening across all clinics: how many visits, how much revenue, which doctors are busiest, which visits are missing paperwork, and which charges look wrong.''',
    journey=[('Register', 'A new patient gets a row in `Patients` with a `PatientNumber` (the medical record number).'),
             ('Visit', 'The patient sees a doctor: one row in `Encounters` (status Open → Pending → Closed). A follow-up visit points to the earlier one through `ParentEncounterID`.'),
             ('Treat', 'The doctor prescribes medications: rows in `Prescriptions`, each pointing to a `Medications` catalog row.'),
             ('Charge', 'A charge is recorded on the encounter (`Charge`, `ServiceUnits`). It can be missing (NULL) for a while.'),
             ('Report', 'Managers see revenue, volume, missing paperwork and outliers.')],
    teams=[('Clinic operations', 'How many visits per day and region? How many are still Open or Pending?', 'Encounters, Patients'),
           ('Finance / revenue cycle', 'What did we charge per month, per doctor, per specialty? Are any charges duplicated or missing?', 'Encounters, Doctors'),
           ('Pharmacy', 'Which medications are prescribed most? What do they cost us?', 'Prescriptions, Medications'),
           ('Quality / compliance', 'Which encounters have no prescription or no charge? Which follow-ups point to the wrong visit?', 'Encounters, Prescriptions'),
           ('Medical staff management', 'Workload per doctor and specialty', 'Encounters, Doctors')],
    problems=['**One trusted copy of the clinic data** for reporting, instead of every team querying the live clinic database.',
              '**Fresh data:** new visits, status changes and cancellations reach the reporting side in daily batches and in real time.',
              '**Correct reports:** no lost rows, no double-counted charges, no prescriptions pointing at visits that don\'t exist.'],
    glossary=[('Patient', 'The person who receives care, identified by a medical record number (MRN).', '`Patients`; `PatientNumber` plays the MRN role'),
              ('Provider', 'Doctor or other clinician. In the US each has an NPI (10-digit National Provider Identifier).', '`Doctors`, `LicenseNumber`'),
              ('Encounter', 'One interaction between a patient and a provider: office visit, ER visit, hospital stay. The central event in healthcare data.', '`Encounters` (the fact table)'),
              ('Office visit / follow-up / telehealth', 'In-person visit / a visit that continues an earlier one / a video or phone visit.', '`EncounterType` A / B / C'),
              ('Inpatient / outpatient / emergency', 'Admitted overnight / seen and sent home / ER visit.', 'Python data: encounter `type`'),
              ('Follow-up visit', 'A visit that continues an earlier one.', '`ParentEncounterID`'),
              ('Prescription (Rx)', 'A medication ordered for a patient.', '`Prescriptions`'),
              ('Formulary', 'The list of medications an organisation stocks or covers.', '`Medications`'),
              ('Charge', 'The amount billed for an encounter (list price, not what was paid).', '`Encounters.Charge`'),
              ('Claim / payer / denial', 'The bill sent to the insurer (Medicare, Medicaid, Aetna, ...); the payer may deny it. Denial rate is a key KPI.', 'Python data: `CLAIMS`'),
              ('Revenue cycle', 'Registration → encounter → charge capture → claim → payment → collections.', 'The whole flow'),
              ('EHR / EMR', 'Electronic health record system (Epic, Oracle Health). The usual source system.', 'Our source database'),
              ('HL7 v2 / FHIR', 'Standards for exchanging clinical data; FHIR is the modern REST/JSON one.', 'Know the names'),
              ('ICD-10 / CPT', 'Diagnosis codes / procedure codes on encounters and claims.', 'Know the names'),
              ('837 / 835', 'EDI files: 837 = claim sent to the payer, 835 = remittance (payment) back.', 'Know the names'),
              ('PHI / HIPAA', 'Protected health information / the US law that protects it.', 'Drives masking and access rules')],
    grain={'Patients': 'one patient', 'Doctors': 'one doctor', 'Medications': 'one medication in the catalog',
           'Encounters': 'one visit by one patient with one doctor', 'Prescriptions': 'one medication on one encounter'},
    notes=['**Charge can be NULL.** NULL means *unknown* (not recorded yet), not zero. `SUM()` silently skips it, so report "charge missing" separately.',
           '**`EncounterReference` is messy on purpose** (`\'  Alpha-One  \'`, `\'beta-Two\'`): trim and standardise case before matching.',
           '**Follow-ups:** `ParentEncounterID` links a visit to an earlier one; walk the chain with a recursive CTE. A CHECK stops a visit being its own parent, but longer cycles are possible.'],
    example=dict(story='encounter 1042 is closed', op='u',
                 after={'encounter_id': 1042, 'patient_id': 17, 'encounter_reference': 'Echo-1042', 'encounter_type': 'B',
                        'status': 'Closed', 'charge': 180.00, 'service_units': 2, 'encounter_date': '2024-03-07',
                        'parent_encounter_id': None, 'doctor_id': 3}),
    clean='`encounter_reference = UPPER(TRIM(...))`; one current row per `encounter_id`',
    star='''                 dim_date
                    │
 dim_patient ── fact_encounter ── dim_doctor          grain: one encounter
                    │                                  measures: charge, service_units
              fact_prescription ── dim_medication      grain: one prescription line
                                                       measures: quantity, line_cost = quantity × unit_cost''',
    reports=[('Monthly revenue and volume by specialty', '''SELECT date_trunc('month', e.encounter_date)::date AS month,
       d.specialty,
       count(*)                                   AS encounters,
       sum(e.charge)                              AS total_charge,       -- NULL charges are skipped
       count(*) FILTER (WHERE e.charge IS NULL)   AS charge_missing
FROM healthcare.encounters e
JOIN healthcare.doctors d ON d.doctor_id = e.doctor_id
GROUP BY 1, 2
ORDER BY 1, 2;''', None),
             ('Encounters without a prescription (an anti-join)', '''SELECT e.encounter_id, e.encounter_reference, e.status
FROM healthcare.encounters e
WHERE NOT EXISTS (SELECT 1 FROM healthcare.prescriptions p WHERE p.encounter_id = e.encounter_id);''', None),
             ('Medication cost per encounter (aggregate the child first)', '''WITH rx AS (
  SELECT p.encounter_id, sum(p.quantity * m.unit_cost) AS medication_cost
  FROM healthcare.prescriptions p
  JOIN healthcare.medications m ON m.medication_id = p.medication_id
  GROUP BY p.encounter_id)
SELECT e.encounter_id, e.charge, coalesce(rx.medication_cost, 0) AS medication_cost
FROM healthcare.encounters e
LEFT JOIN rx ON rx.encounter_id = e.encounter_id;''',
              'Aggregating prescriptions **before** joining avoids the **fan-out** bug: join encounters to prescriptions first and then `SUM(e.charge)`, and an encounter with three prescriptions has its charge counted three times. This is the "avoid repeated encounter charges" problem in the SQL assignments.')],
    other_reports=[('Open / Pending backlog by region', '`encounters` joined to `patients`, `WHERE status <> \'Closed\'`, group by `region`'),
                   ('Doctor workload', 'encounters and `sum(service_units)` per doctor per week'),
                   ('Follow-up chains', 'recursive CTE on `parent_encounter_id`'),
                   ('Patients with no visits', 'anti-join `patients` → `encounters`'),
                   ('Top medications', '`count(*)`, `sum(quantity)` per medication, `RANK()` over the totals'),
                   ('Denial rate by payer (Python data)', '`Denied` claims ÷ all claims, per payer')],
    compliance=('PHI / HIPAA', 'Patient names, dates of birth and visit details leak to analysts or logs',
                'Encrypt at rest and in transit (KMS, TLS), least-privilege IAM, mask or tokenise names, emails and phone numbers in curated/analytics, audit access (CloudTrail), keep PHI out of logs.'),
    pitch='''I worked on a data platform for a healthcare clinic network. The source was an OLTP database with patients, doctors, medications, encounters and prescriptions; encounters are the central fact. I built two ingestion paths on AWS. The batch path exports a full load and then daily delta files to an S3 landing zone in CSV and Parquet and loads them into RDS Postgres parent-first, one transaction per batch, so foreign keys always hold and a failed batch can simply be re-run. The real-time path publishes change events, like Debezium CDC, to Kafka on MSK, SQS and Kinesis, keyed by primary key so each row's changes stay in order, and archives them to S3 partitioned by date and hour. On top we produce business reports, such as monthly revenue by specialty and encounters missing prescriptions, and pipeline reports that reconcile counts between source, S3, the streams and the database.''',
    qa=[('A report shows revenue too high. How do you debug it?',
         'First suspect a fan-out join: joining encounters to prescriptions before summing charges multiplies them. Aggregate the child table first, or sum at the encounter grain. Then check for duplicate events not removed by `seq`.'),
        ('How do you treat a NULL charge?',
         'As unknown, not zero. Totals skip it, so the report shows a separate "charge missing" count, and the data team follows up with the clinic.'),
        ('How would you protect patient data?',
         'Treat it as PHI under HIPAA: encryption at rest and in transit, least-privilege IAM, tokenise identifiers in analytics, keep PHI out of logs, audit access with CloudTrail, and give analysts de-identified data.')],
    extra='''### The Python practice data adds the revenue cycle

The Python assignments use a richer AmeriMed dataset ([`amerimed.py`](python/questions/DATA_GUIDE.md)): PATIENTS (with insurance), PROVIDERS, ENCOUNTERS (Inpatient / Outpatient / Emergency), **CLAIMS** (payer, billed, paid, Paid / Denied / Pending) and **VITALS** (blood pressure, heart rate, temperature). Use it to talk about the revenue cycle: billed vs paid (collection rate), denial rate by payer, and clinical measurements per visit.''',
)

# --------------------------------------------------------------------------------------------- banking
GUIDES['banking'] = dict(
    codes='`TransactionType` A = credit, B = debit, C = fee. Amounts are unsigned: net movement = credits − debits − fees. `UnitCount` is one posting.',
    event='Transactions', child='Loans',
    intro='''**Harborstone Bank** is a fictional retail bank with branches in several cities. Customers open accounts at a branch, money moves in and out of those accounts every day as transactions, and some customers also have loans serviced through an account. The bank needs to see transaction volumes per branch and region, the status of every transaction, and its lending exposure per customer, without double counting.''',
    journey=[('Onboard', 'A new customer gets a row in `Customers` (after KYC checks in a real bank).'),
             ('Open account', 'The customer opens an account at a branch: a row in `Accounts` linked to `Customers` and `Branches`.'),
             ('Transact', 'Every deposit, withdrawal or transfer is a row in `Transactions` (status Open → Pending → Closed). A reversal or correction points to the original through `ParentTransactionID`.'),
             ('Lend', 'A loan is a row in `Loans` with its principal and annual rate, linked to the borrower and a servicing account.'),
             ('Report', 'Branch managers, finance and risk see volumes, balances and exposure.')],
    teams=[('Branch operations', 'Transaction volume and amount per branch and city; how many are still Pending?', 'Transactions, Accounts, Branches'),
           ('Finance', 'Monthly totals by transaction type; reconciliation of posted vs recorded transactions', 'Transactions'),
           ('Credit risk', 'Total principal and weighted average rate per customer and region (exposure)', 'Loans, Customers, Accounts'),
           ('Fraud / AML', 'Unusual transaction counts or amounts per account; reversals', 'Transactions, Accounts'),
           ('Customer analytics', 'Dormant accounts with no transactions; customers with several products', 'Accounts, Transactions, Loans')],
    problems=['**One trusted copy of the core banking data** for reporting, so reports don\'t slow down the system that posts transactions.',
              '**Fresh data:** new transactions and status changes reach fraud checks in seconds and the warehouse daily.',
              '**Correct numbers:** exposure is never multiplied by transaction counts, and every transaction points at a real account.'],
    glossary=[('Core banking system', 'The system of record that posts transactions and keeps balances (e.g. Temenos, FIS, Fiserv). The usual source system.', 'Our source database'),
              ('Account', 'A customer\'s deposit account (checking, savings) held at a branch.', '`Accounts`, `AccountNumber`'),
              ('Credit / debit / fee', 'Money in / money out / a charge by the bank.', '`TransactionType` A / B / C'),
              ('Transaction date vs posting date', 'When it happened vs when the bank booked it.', '`TransactionDate`, `PostedAt`'),
              ('Reversal', 'A transaction that cancels an earlier one.', '`ParentTransactionID`'),
              ('Loan principal / annual rate', 'Amount lent / interest rate per year.', '`Loans.Principal`, `AnnualRate`'),
              ('Exposure', 'How much the bank stands to lose if a borrower defaults; here the total principal.', 'Report 2'),
              ('Delinquency / NPL', 'Late payments / non-performing loans (usually 90+ days past due).', 'Know the names'),
              ('KYC / AML', 'Know your customer / anti-money-laundering checks and monitoring.', 'Fraud / AML team'),
              ('General ledger (GL)', 'The accounting book that transactions are summarised into.', 'Know the name'),
              ('PCI DSS / GLBA / SOX', 'Card-data security standard / US financial privacy law / financial-reporting controls.', 'Drives security and audit')],
    grain={'Branches': 'one branch', 'Customers': 'one customer', 'Accounts': 'one account of one customer at one branch',
           'Transactions': 'one money movement on one account', 'Loans': 'one loan of one customer'},
    notes=['**Loans are a master table here.** They have no date column, so AWS Control Tower treats them like customers and branches: a compacted Kafka topic, and few new rows per batch. Their payments, collateral and history (`LoanPayments`, `LoanCollateral`) are the transaction tables; `LoanTerms` holds the dates of each loan, one row per loan.',
           '**Two paths from customer to money:** customer → accounts → transactions, and customer → loans. Joining both in one query multiplies loan principal by the number of transactions (the classic fan-out). Aggregate each path separately, then join.',
           '**Reversals:** `ParentTransactionID` links a correction to the original transaction. A CHECK stops a transaction being its own parent.',
           '**`Reference` is messy on purpose** (spaces, mixed case): trim and standardise before matching.'],
    example=dict(story='transaction 5120 is posted', op='u',
                 after={'transaction_id': 5120, 'account_id': 42, 'reference': 'Echo-5120', 'transaction_type': 'A',
                        'status': 'Closed', 'amount': 250.00, 'unit_count': 1, 'transaction_date': '2024-03-07',
                        'parent_transaction_id': None}),
    clean='`reference = UPPER(TRIM(...))`; one current row per `transaction_id`; reversals flagged',
    star='''                   dim_date
                      │
 dim_branch ── dim_account ── fact_transaction        grain: one transaction
                      │                                measures: amount, unit_count
 dim_customer ── fact_loan                             grain: one loan (or a monthly loan snapshot)
                                                       measures: principal, annual_rate''',
    reports=[('Monthly transactions by branch city', '''SELECT date_trunc('month', t.transaction_date)::date AS month,
       b.city,
       count(*)                                         AS transactions,
       sum(t.amount)                                    AS total_amount,
       count(*) FILTER (WHERE t.status <> 'Closed')     AS not_closed
FROM banking.transactions t
JOIN banking.accounts a ON a.account_id = t.account_id
JOIN banking.branches b ON b.branch_id = a.branch_id
GROUP BY 1, 2
ORDER BY 1, 2;''', None),
             ('Lending exposure per customer (no fan-out)', '''WITH loan_totals AS (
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
ORDER BY principal DESC;''',
              'Each path is aggregated in its own CTE **before** the join. Joining customers → loans and customers → accounts → transactions in one query would repeat each loan once per transaction and inflate the exposure. The weighted rate weights each loan\'s rate by its principal.'),
             ('Dormant accounts (an anti-join)', '''SELECT a.account_id, a.account_number, a.region
FROM banking.accounts a
WHERE NOT EXISTS (SELECT 1 FROM banking.transactions t WHERE t.account_id = a.account_id);''', None)],
    other_reports=[('Pending backlog by region', '`transactions` → `accounts`, `WHERE status = \'Pending\'`, group by `region`'),
                   ('Reversal chains', 'recursive CTE on `parent_transaction_id`'),
                   ('Posting delay', '`posted_at - transaction_date` per transaction type'),
                   ('Top customers by activity', '`count(*)`, `sum(amount)` per customer, `DENSE_RANK()`'),
                   ('Customers with both accounts and loans', 'EXISTS on both child tables')],
    compliance=('PII, PCI DSS, GLBA, SOX', 'Customer names, emails and account numbers leak; nobody can prove who changed a figure',
                'Encrypt at rest and in transit (KMS, TLS), mask account numbers and emails in analytics, least-privilege IAM, audit trails (CloudTrail), keep the raw zone immutable for audit, never log full account numbers.'),
    pitch='''I worked on a data platform for a retail bank. The source was the core banking database: branches, customers, accounts, transactions and loans, with transactions as the main fact. Batch: a full load and then daily delta files of inserts, updates and deletes land in an S3 landing zone and are loaded into RDS Postgres parent-first, one transaction per batch, so foreign keys always hold and reruns are safe. Real time: every change is published as a CDC event to Kafka on MSK, SQS and Kinesis, keyed by the primary key so each account's changes stay in order, then archived to S3 by date and hour. Reports cover monthly volumes by branch, dormant accounts, and lending exposure per customer, built so loan principal is never multiplied by transaction counts, plus pipeline reports that reconcile counts end to end.''',
    qa=[('How did you calculate exposure without double counting?',
         'Loans and transactions are two separate one-to-many paths from the customer. I aggregate each one in its own CTE (total principal per customer, transaction count per customer) and only then join them. Joining the raw tables first would repeat each loan once per transaction.'),
        ('How do you handle reversals?',
         'A reversal is its own transaction that points to the original through `parent_transaction_id`. Reports either net them out or show them separately; a recursive CTE walks the chain.'),
        ('Why would a bank want CDC instead of nightly files?',
         'Fraud and AML checks need to see a transaction within seconds. The nightly batch is still useful for the warehouse, month-end reporting and reprocessing.')],
)

# --------------------------------------------------------------------------------------------- brokerage
GUIDES['brokerage'] = dict(
    codes='`RoutingCategory` A = market order, B = limit order, C = scheduled. All orders are Buy. Closed orders are fully filled, Open orders partly filled, Pending orders have no executions yet.',
    event='TradeOrders', child='Executions',
    intro='''**Ridgeline Securities** is a fictional brokerage. Clients hold brokerage accounts and place orders to buy stocks and ETFs. The market fills each order in one or more partial executions at different prices. The firm needs to know how much of each order was filled, at what average price, which orders were never filled or were overfilled, and how much was traded per security, client and region.''',
    journey=[('Onboard', 'A new client gets a row in `Clients`, then one or more `BrokerageAccounts`.'),
             ('Order', 'The client places a buy order for a security: a row in `TradeOrders` with the requested quantity (status Open → Pending → Closed). A replacement order points to the original through `ParentOrderID`.'),
             ('Execute', 'The market fills the order, often in several partial fills: rows in `Executions`, each with its own quantity, price and time.'),
             ('Reconcile', 'Filled quantity is compared with requested quantity; the average execution price is calculated.'),
             ('Report', 'Trading, operations and compliance see fills, volumes and exceptions.')],
    teams=[('Trading desk', 'Fill rate and average execution price per order and security', 'TradeOrders, Executions, Securities'),
           ('Operations', 'Orders not filled, partly filled or overfilled; orders still Open', 'TradeOrders, Executions'),
           ('Compliance', 'Best execution: did the client get a fair price? Audit trail of every order and fill', 'TradeOrders, Executions'),
           ('Client service', 'Activity per client and account; servicing region', 'Clients, BrokerageAccounts, TradeOrders'),
           ('Finance', 'Traded value (notional) per asset class and month', 'Executions, Securities')],
    problems=['**One trusted copy of the order and execution data** outside the order management system.',
              '**Fresh data:** fills reach operations and compliance in seconds through the change stream.',
              '**Correct reconciliation:** filled quantities and weighted average prices computed at the right grain, never double counted.'],
    glossary=[('OMS / EMS', 'Order management / execution management system. The usual source system.', 'Our source database'),
              ('Security / symbol', 'A tradable instrument and its ticker.', '`Securities`, `Symbol`'),
              ('Asset class', 'Type of instrument: stock, ETF, bond, option.', '`AssetClass` (Stock, ETF)'),
              ('Order / side', 'An instruction to buy or sell a quantity of a security.', '`TradeOrders`, `Side` (Buy only here)'),
              ('Market / limit order', 'Fill now at the market price / fill only at a given price or better.', '`RoutingCategory` A / B'),
              ('Execution / fill', 'One trade that fills part or all of an order.', '`Executions`'),
              ('Partial fill', 'An execution smaller than the remaining order quantity.', 'Several executions per order'),
              ('Average execution price / VWAP', 'Σ(quantity × price) ÷ Σ quantity across the fills.', 'Report 1'),
              ('Notional value', 'Quantity × price: the money value traded.', '`EstimatedValue`, executions'),
              ('Overfill', 'Filled quantity greater than requested: an exception to investigate.', 'Report 2'),
              ('FIX protocol', 'The standard message format for orders and executions between firms.', 'Know the name'),
              ('Settlement (T+1)', 'Securities and cash change hands one business day after the trade (US since May 2024).', 'Know the name'),
              ('Best execution', 'The duty to get clients the most favourable terms reasonably available.', 'Compliance'),
              ('SEC 17a-4 / FINRA', 'US record-keeping rules: keep trade records, tamper-proof, for years.', 'Drives retention')],
    grain={'Clients': 'one client', 'Securities': 'one security (instrument)', 'BrokerageAccounts': 'one account of one client',
           'TradeOrders': 'one order for one security in one account', 'Executions': 'one partial fill of one order'},
    notes=['**Total fills must not exceed the requested quantity**, but that is a rule across rows, so no CHECK can enforce it. It is checked by a reconciliation report instead (report 2). Good interview point.',
           '**Never average the prices.** The average execution price is weighted by quantity: Σ(q × p) ÷ Σ q. A plain `AVG(execution_price)` gives a small fill the same weight as a big one.',
           '**Quantities and prices are `decimal(12,4)`** (fractional shares, sub-cent prices). Keep that precision through every layer; don\'t store them as floats.',
           '**`OrderReference` is messy on purpose:** trim and standardise case before matching.'],
    example=dict(story='order 3305 gets a new partial fill', op='c', table='Executions',
                 after={'execution_id': 7741, 'order_id': 3305, 'execution_reference': 'EX-7741',
                        'executed_quantity': 40.0, 'execution_price': 187.2500, 'executed_at': '2024-03-07T14:31:05.120'}),
    clean='one current row per `execution_id`; quantities and prices kept as `numeric`, not float',
    star='''                     dim_date
                        │
 dim_client ── dim_account ── fact_order ── dim_security     grain: one order
                                   │                           measures: requested_quantity, estimated_value
                             fact_execution                    grain: one fill
                                                               measures: executed_quantity, notional = q × price''',
    reports=[('Fill status and average price per order', '''WITH fills AS (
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
LEFT JOIN fills f ON f.order_id = o.order_id;''',
              'Executions are aggregated per order **before** the join, so each order appears once. `LEFT JOIN` keeps unfilled orders. The average price is weighted by quantity.'),
             ('Overfilled orders (cross-row rule)', '''SELECT o.order_id, o.order_reference, o.requested_quantity, sum(e.executed_quantity) AS filled_qty
FROM brokerage.trade_orders o
JOIN brokerage.executions e ON e.order_id = o.order_id
GROUP BY o.order_id, o.order_reference, o.requested_quantity
HAVING sum(e.executed_quantity) > o.requested_quantity;''', None),
             ('Traded value by asset class and month', '''SELECT date_trunc('month', e.executed_at)::date AS month,
       s.asset_class,
       count(*)                                     AS fills,
       sum(e.executed_quantity * e.execution_price) AS notional
FROM brokerage.executions e
JOIN brokerage.trade_orders o ON o.order_id = e.order_id
JOIN brokerage.securities  s ON s.security_id = o.security_id
GROUP BY 1, 2
ORDER BY 1, 2;''', None)],
    other_reports=[('Open orders by region', '`trade_orders` → `brokerage_accounts`, `WHERE workflow_status <> \'Closed\'`'),
                   ('Most traded securities', 'notional per symbol, `RANK()`'),
                   ('Client activity', 'orders and notional per client, accounts per client'),
                   ('Replacement chains', 'recursive CTE on `parent_order_id`'),
                   ('Time to first fill', '`min(executed_at) - submitted_at` per order')],
    compliance=('PII, SEC 17a-4 / FINRA record keeping', 'Client data leaks; trade records are changed or lost',
                'Encrypt and mask client names and emails in analytics, least-privilege IAM, keep the raw zone write-once (S3 Object Lock, WORM) for the retention period, audit access with CloudTrail.'),
    pitch='''I worked on a data platform for a brokerage. The source was the order management database: clients, accounts, securities, trade orders and executions, where one order is filled by several partial executions. Batch: a full load plus daily delta files to an S3 landing zone, loaded into RDS Postgres parent-first, one transaction per batch. Real time: every new fill and status change is published as a CDC event to Kafka on MSK, SQS and Kinesis, keyed by primary key so an order's changes stay in order, and archived to S3 by date and hour. The key reports reconcile filled versus requested quantity, compute the quantity-weighted average execution price, flag unfilled and overfilled orders, and show traded value by asset class.''',
    qa=[('How do you compute the average execution price?',
         'Weighted by quantity: sum of quantity times price divided by total quantity, per order. A plain average of prices would let a 1-share fill count as much as a 1,000-share fill.'),
        ('Filled quantity must not exceed requested. Where do you enforce that?',
         'It spans many rows, so a CHECK constraint can\'t do it. We run a reconciliation query (sum of fills per order vs requested) after every load and alert on overfills.'),
        ('Why keep every partial fill instead of just the total?',
         'For audit and best-execution analysis: regulators and compliance need each fill\'s time, quantity and price. Totals can always be derived; fills can\'t be recovered from totals.')],
)

# --------------------------------------------------------------------------------------------- pharma
GUIDES['pharma'] = dict(
    codes='`BatchType` A = scheduled run, B = contract run, C = small run. Costs and stock are in 30-tablet packs. `Inventory` is a snapshot (2025-01-10); batches on hold have no released stock.',
    event='Batches', child='Inventory',
    intro='''**Novacrest Pharmaceuticals** is a fictional drug manufacturer and distributor. Suppliers produce batches (lots) of products, and the batches are stocked in warehouses. The company must know where every batch is, how much stock each warehouse holds, which batches were never stocked, and which locations have run out, because in pharma every unit must be traceable to its batch.''',
    journey=[('Source', 'A supplier is set up in `Suppliers`; products are defined in `Products` with a standard cost.'),
             ('Manufacture', 'A batch (lot) is made: a row in `Batches` with its manufacture date, cost and pack count (status Open → Pending → Closed). A rework or split batch points to the original through `ParentBatchID`.'),
             ('Stock', 'The batch is received into one or more warehouses: rows in `Inventory` (one per batch and warehouse) with the quantity on hand and the last count date.'),
             ('Count', 'Cycle counts update `QuantityOnHand` and `LastCountDate`.'),
             ('Report', 'Supply chain, quality and finance see stock, gaps and batch history.')],
    teams=[('Supply chain', 'Stock on hand per warehouse and product; warehouses near capacity', 'Inventory, Warehouses, Batches'),
           ('Quality assurance', 'Batch genealogy (which batch came from which); batches to recall', 'Batches'),
           ('Warehouse operations', 'Batches received but never stocked; zero-stock locations; overdue counts', 'Batches, Inventory, Warehouses'),
           ('Procurement', 'Batches and cost per supplier and month', 'Batches, Suppliers'),
           ('Finance', 'Inventory value: quantity on hand × standard cost', 'Inventory, Batches, Products')],
    problems=['**Full traceability:** every unit of stock can be traced to its batch, product and supplier.',
              '**Fresh data:** stock changes reach planners in seconds; history lands in the data lake daily.',
              '**Correct stock figures:** batches that were never stocked and empty locations are found, not hidden by inner joins.'],
    glossary=[('Batch / lot', 'A quantity of product made in one production run, with one batch code.', '`Batches`, `BatchCode`'),
              ('Batch genealogy', 'Which batches a batch came from (rework, split, repackaging).', '`ParentBatchID`'),
              ('ERP / MES / LIMS', 'Business system (SAP) / manufacturing execution system / lab information system. The usual sources.', 'Our source database'),
              ('Standard cost', 'The planned cost of one unit, used to value inventory.', '`Products.StandardCost`'),
              ('Quantity on hand', 'Units physically in a location now.', '`Inventory.QuantityOnHand`'),
              ('Cycle count', 'Counting a part of the stock regularly instead of all at once.', '`LastCountDate`'),
              ('FEFO', 'First expiry, first out: ship the batch that expires first.', 'Know the name'),
              ('Recall', 'Pulling a batch from the market; needs to know every location that holds it.', 'Batch → Inventory'),
              ('GMP / GxP', 'Good manufacturing (and other) practice regulations.', 'Drives audit trails'),
              ('FDA 21 CFR Part 11', 'US rules for trustworthy electronic records and signatures (audit trails).', 'Drives audit trails'),
              ('DSCSA / serialisation', 'US Drug Supply Chain Security Act: track packages through the supply chain.', 'Know the name')],
    grain={'Suppliers': 'one supplier', 'Products': 'one product', 'Warehouses': 'one warehouse (location)',
           'Batches': 'one manufactured batch of one product from one supplier', 'Inventory': 'one batch in one warehouse'},
    notes=['**`Inventory` is a bridge** between batches and warehouses with a composite unique key `(BatchID, WarehouseID)`: one stock row per batch per location.',
           '**Use LEFT JOIN to find gaps.** An inner join from batches to inventory silently drops batches that were never stocked, which is exactly what the warehouse team needs to see.',
           '**Zero is not missing.** A warehouse with an inventory row at 0 is empty; a warehouse with no inventory rows has never been stocked. Report both.',
           '**`BatchCode` is messy on purpose:** trim and standardise case before matching.'],
    example=dict(story='a cycle count changes the stock of batch 812 in warehouse 3', op='u', table='Inventory',
                 after={'inventory_id': 2045, 'batch_id': 812, 'warehouse_id': 3, 'quantity_on_hand': 1180,
                        'last_count_date': '2024-03-07'}),
    clean='`batch_code = UPPER(TRIM(...))`; one current row per `inventory_id`; counts older than 90 days flagged',
    star='''                    dim_date
                       │
 dim_supplier ── fact_batch ── dim_product            grain: one batch
                       │                                measures: batch_cost, pack_count
               fact_inventory ── dim_warehouse          grain: one batch in one warehouse (snapshot)
                                                        measures: quantity_on_hand, value = qty × standard_cost''',
    reports=[('Batches that were never stocked (an anti-join)', '''SELECT b.batch_id, b.batch_code, b.status, b.manufacture_date
FROM pharma.batches b
WHERE NOT EXISTS (SELECT 1 FROM pharma.inventory i WHERE i.batch_id = b.batch_id);''',
              'Batches on hold have no released stock, so they appear here; group the result by `status` to separate expected holds from real gaps.'),
             ('Stock and utilisation per warehouse', '''SELECT w.warehouse_code, w.capacity,
       coalesce(sum(i.quantity_on_hand), 0)                                AS on_hand,
       round(100.0 * coalesce(sum(i.quantity_on_hand), 0) / w.capacity, 1) AS pct_full
FROM pharma.warehouses w
LEFT JOIN pharma.inventory i ON i.warehouse_id = w.warehouse_id
GROUP BY w.warehouse_id, w.warehouse_code, w.capacity
ORDER BY pct_full DESC;''',
              '`LEFT JOIN` keeps warehouses with no stock (they show 0, not disappear). Capacity is a check `> 0`, so the division is safe.'),
             ('Zero-stock locations', '''SELECT w.warehouse_code,
       count(i.inventory_id)                AS stock_rows,
       coalesce(sum(i.quantity_on_hand), 0) AS on_hand
FROM pharma.warehouses w
LEFT JOIN pharma.inventory i ON i.warehouse_id = w.warehouse_id
GROUP BY w.warehouse_code
HAVING coalesce(sum(i.quantity_on_hand), 0) = 0;''',
              '`stock_rows = 0` means never stocked; `stock_rows > 0` with `on_hand = 0` means stocked and now empty. On the practice data this returns nothing; it starts returning rows as delta batches and the stream change stock.')],
    other_reports=[('Inventory value', '`sum(quantity_on_hand * standard_cost)` per warehouse (inventory → batches → products)'),
                   ('Batch cost per supplier and month', '`batches` → `suppliers`, group by month'),
                   ('Batch genealogy', 'recursive CTE on `parent_batch_id`'),
                   ('Overdue counts', '`last_count_date < current_date - 90`'),
                   ('Recall list for a batch', 'every warehouse holding the batch and its descendants')],
    compliance=('GxP, FDA 21 CFR Part 11', 'A stock or batch record is changed with no trace of who changed it',
                'Keep the raw zone immutable (S3 versioning / Object Lock), keep every change event (the stream archive is an audit trail), least-privilege IAM, CloudTrail for access, validated (tested and documented) pipelines.'),
    pitch='''I worked on a data platform for a pharmaceutical manufacturer. The source was the ERP database: suppliers, products, warehouses, manufactured batches and inventory per batch and warehouse. Batch: a full load and daily delta files land in an S3 landing zone and load into RDS Postgres parent-first, one transaction per batch, so every inventory row always points at a real batch and warehouse. Real time: stock changes and new batches are published as CDC events to Kafka on MSK, SQS and Kinesis, keyed by primary key, and archived to S3 by date and hour, which also gives us an audit trail. Reports find batches that were never stocked, zero-stock locations, warehouse utilisation and batch genealogy for recalls.''',
    qa=[('How would you support a recall?',
         'Start from the batch, walk its genealogy with a recursive CTE on `parent_batch_id` to include derived batches, then join inventory to list every warehouse and quantity holding them.'),
        ('Why does traceability matter for the data platform?',
         'Regulators (GMP, 21 CFR Part 11) expect complete, unaltered records. We keep the raw files and the change-event archive unchanged, so we can show every change to a batch or stock row.'),
        ('Why did you use LEFT JOINs in the stock reports?',
         'Because the interesting rows are the missing ones: batches with no inventory and warehouses with no stock. An inner join would hide them.')],
)

# --------------------------------------------------------------------------------------------- oil
GUIDES['oil'] = dict(
    codes='`ShipmentType` A = contract delivery, B = spot delivery, C = terminal transfer. In the practice data the products are packaged lubricants: quantity is containers, and the shipment value equals the sum of its lines.',
    event='Shipments', child='ShipmentItems',
    intro='''**Permian Ridge Energy** is a fictional oil and gas company. Its sites (well pads, terminals) dispatch shipments of products (in the practice data, packaged lubricants counted in containers), moved by carriers such as trucking, pipeline and rail companies. Each shipment has a header value and product line items. The company must reconcile shipment values against their lines, find shipments with missing detail, and see volumes per site, region and carrier.''',
    journey=[('Set up', 'Sites, carriers and products (with a price per unit) are the master data.'),
             ('Dispatch', 'A site dispatches a shipment with a carrier: a row in `Shipments` with its value and unit count (status Open → Pending → Closed). A split or re-shipment points to the original through `ParentShipmentID`.'),
             ('Detail', 'The products and quantities on the shipment: rows in `ShipmentItems`, each with the price at that time.'),
             ('Reconcile', 'The shipment header value is compared with the sum of its lines.'),
             ('Report', 'Operations, logistics and finance see volumes, values and exceptions.')],
    teams=[('Field operations', 'Shipments and units dispatched per site and region per day', 'Shipments, Sites'),
           ('Logistics', 'Volume and value per carrier; inactive carriers still in use', 'Shipments, Carriers'),
           ('Finance / revenue accounting', 'Header value vs line value; shipments missing line detail', 'Shipments, ShipmentItems'),
           ('Marketing / trading', 'Volume and value per product and month', 'ShipmentItems, Products'),
           ('Audit', 'Price used on each line vs the catalog price', 'ShipmentItems, Products')],
    problems=['**One trusted copy of the shipment data** from the field and terminal systems.',
              '**Fresh data:** dispatches reach operations dashboards in seconds through the change stream.',
              '**Correct values:** header and line values reconciled, shipments with missing detail found.'],
    glossary=[('Upstream / midstream / downstream', 'Production / transport and storage / refining and selling.', 'Shipments are midstream'),
              ('Site', 'A well pad, tank battery or terminal where product is picked up.', '`Sites`'),
              ('Carrier', 'The company or mode that moves the product: truck, pipeline, rail, barge.', '`Carriers` (`Active` flag)'),
              ('Shipment / lifting', 'One movement of product from a site.', '`Shipments`'),
              ('Run ticket / bill of lading (BOL)', 'The document recording what was picked up and moved.', '`ShipmentReference`'),
              ('Barrel (bbl)', 'The volume unit for crude oil: 42 US gallons.', 'Real-world unit; our practice products are packaged lubricants counted in containers'),
              ('Crude / condensate / NGL / lubricants', 'Product types moved and sold.', '`Products` (packaged lubricants here)'),
              ('Price per unit', 'The price applied to a line; lines keep the historical price.', '`ShipmentItems.PricePerUnit`'),
              ('SCADA', 'Field sensors and control systems that measure volumes and pressures.', 'Know the name'),
              ('ETRM', 'Energy trading and risk management system.', 'Know the name'),
              ('SOX', 'Financial-reporting controls: revenue must be traceable to source records.', 'Drives reconciliation')],
    grain={'Sites': 'one origin site', 'Carriers': 'one carrier', 'Products': 'one product',
           'Shipments': 'one shipment from one site with one carrier', 'ShipmentItems': 'one product on one shipment'},
    notes=['**Header vs lines:** `Shipments.ShipmentValue` is the recorded header value; `ShipmentItems` hold quantity × price per product. In the practice data every shipment has lines and the header equals the lines, so the two reconciliation reports should return nothing: any row they return (for example after a bad delta) is a defect to investigate.',
           '**Lines keep the historical price.** `ShipmentItems.PricePerUnit` is the price at the time; `Products.PricePerUnit` is today\'s price. Don\'t value old shipments with today\'s price.',
           '**`(ShipmentID, ProductID)` is unique:** one line per product per shipment.',
           '**`Carriers.Active` is a bit (boolean in Postgres):** reports can flag shipments assigned to inactive carriers.'],
    example=dict(story='shipment 2210 is delivered and closed', op='u',
                 after={'shipment_id': 2210, 'site_id': 4, 'shipment_reference': 'Echo-2210', 'shipment_type': 'B',
                        'status': 'Closed', 'shipment_value': 48250.00, 'unit_count': 120, 'ship_date': '2024-03-07',
                        'parent_shipment_id': None, 'carrier_id': 2}),
    clean='`shipment_reference = UPPER(TRIM(...))`; one current row per `shipment_id`; `active` as boolean',
    star='''                 dim_date
                    │
 dim_site ── fact_shipment ── dim_carrier          grain: one shipment
                    │                               measures: shipment_value, unit_count
           fact_shipment_item ── dim_product        grain: one product line
                                                    measures: quantity, line_value = quantity × price_per_unit''',
    reports=[('Header value vs line value (reconciliation)', '''WITH lines AS (
  SELECT shipment_id, count(*) AS lines, sum(quantity * price_per_unit) AS line_value
  FROM oil.shipment_items GROUP BY shipment_id)
SELECT s.shipment_id, s.shipment_reference, s.shipment_value, l.line_value,
       s.shipment_value - l.line_value AS difference
FROM oil.shipments s
JOIN lines l ON l.shipment_id = s.shipment_id
WHERE s.shipment_value IS DISTINCT FROM l.line_value;''',
              'Lines are summed per shipment **before** joining, so each shipment\'s header value appears once. `IS DISTINCT FROM` also catches a NULL header value.'),
             ('Shipments with missing line detail', '''SELECT s.shipment_id, s.shipment_reference, s.status, s.shipment_value
FROM oil.shipments s
WHERE NOT EXISTS (SELECT 1 FROM oil.shipment_items i WHERE i.shipment_id = s.shipment_id);''', None),
             ('Monthly value by region and carrier', '''SELECT date_trunc('month', s.ship_date)::date AS month,
       st.region, c.carrier_name,
       count(*)              AS shipments,
       sum(s.unit_count)     AS units,
       sum(s.shipment_value) AS shipment_value
FROM oil.shipments s
JOIN oil.sites    st ON st.site_id   = s.site_id
JOIN oil.carriers c  ON c.carrier_id = s.carrier_id
GROUP BY 1, 2, 3
ORDER BY 1, 2, 3;''', None)],
    other_reports=[('Price drift', 'line `price_per_unit` vs current `products.price_per_unit`'),
                   ('Inactive carriers in use', '`shipments` → `carriers` `WHERE NOT active`'),
                   ('Product mix', '`sum(quantity)` per product per month'),
                   ('Split shipments', 'recursive CTE on `parent_shipment_id`'),
                   ('Open shipments per site', '`status <> \'Closed\'` per site')],
    compliance=('SOX, commercial confidentiality', 'Revenue figures can\'t be traced back to source records; prices and volumes leak to competitors',
                'Keep raw files and change events unchanged as the audit trail, reconcile header vs lines after every load, least-privilege IAM, encrypt at rest and in transit, CloudTrail for access.'),
    pitch='''I worked on a data platform for an oil and gas company's midstream shipments. The source database held sites, carriers, products, shipments and shipment line items. Batch: a full load and daily delta files land in an S3 landing zone and load into RDS Postgres parent-first, one transaction per batch. Real time: dispatches and status changes are published as CDC events to Kafka on MSK, SQS and Kinesis, keyed by primary key so each shipment's changes stay in order, and archived to S3 by date and hour. The main reports reconcile each shipment's header value against its line items, find shipments with missing detail, and show volume and value by site, region and carrier.''',
    qa=[('How did you reconcile shipment values?',
         'Sum quantity × line price per shipment in a CTE, then compare with the header value. Aggregating first avoids repeating the header per line; `IS DISTINCT FROM` catches NULLs.'),
        ('Why keep the price on the line item?',
         'Prices change. The line keeps the price that was actually applied, so historical revenue doesn\'t change when the catalog price does.'),
        ('What would real-time data be used for here?',
         'Operations dashboards of what is moving now, alerts on shipments stuck in Pending, and feeding the trading or nomination systems.')],
)

# --------------------------------------------------------------------------------------------- ecommerce
GUIDES['ecommerce'] = dict(
    codes='`SalesChannel` A = mobile app, B = website, C = voice assistant. Closed = delivered and paid; Open = in progress (cash-on-delivery orders are unpaid until delivery); Pending = awaiting payment. `OrderTotal` equals the sum of its items.',
    event='Orders', child='OrderItems',
    intro='''**Everyday Bazaar** is a fictional online marketplace. Third-party sellers list products in departments; customers place tens of thousands of orders a year. Each order has line items and one or more payments (an order can be split between a gift card and a card, or be unpaid). The business needs daily volume, sales per seller and department, and a reconciliation of order totals, line totals and payments that never double counts.''',
    journey=[('Browse', 'Customers, sellers and products (with a listing price and department) are the master data.'),
             ('Order', 'A customer places an order with one seller: a row in `Orders` (status Open → Pending → Closed). A replacement or exchange order points to the original through `ParentOrderID`.'),
             ('Lines', 'Each product bought is a row in `OrderItems`, with the price actually charged (after any deal discount).'),
             ('Pay', 'The customer pays: one or more rows in `Payments` (Card, Wallet, GiftCard or COD), or none yet.'),
             ('Report', 'Marketplace, seller and finance teams see GMV, orders and reconciliation.')],
    teams=[('Marketplace / growth', 'Daily orders, GMV and average order value; repeat customers', 'Orders, Customers'),
           ('Seller management', 'Orders and sales per seller and department', 'Orders, Sellers'),
           ('Merchandising', 'Top products; listing price vs price charged (discount depth)', 'OrderItems, Products'),
           ('Finance / payments', 'Order total vs line total vs amount paid; unpaid and split-tender orders', 'Orders, OrderItems, Payments'),
           ('Customer service', 'Exchanges and replacements; open orders', 'Orders')],
    problems=['**One trusted copy of the order data** for analytics, so heavy reports don\'t slow the checkout database.',
              '**Fresh data:** orders and payments reach dashboards and fraud checks in seconds.',
              '**Correct money figures:** order totals, line totals and payments reconciled without double counting.'],
    glossary=[('Marketplace / 3P seller', 'A platform where third-party sellers sell to customers (1P = the platform sells its own stock).', '`Sellers`'),
              ('SKU', 'Stock-keeping unit: the product identifier.', '`Products.SKU`'),
              ('GMV', 'Gross merchandise value: total value of orders placed.', '`sum(order_total)`'),
              ('AOV', 'Average order value = GMV ÷ number of orders.', 'Report 1'),
              ('Order line', 'One product on an order with its quantity and price charged.', '`OrderItems`'),
              ('Split tender', 'One order paid with several payment methods.', 'Several `Payments` rows'),
              ('COD', 'Cash on delivery.', '`PaymentMethod = \'COD\'`'),
              ('Take rate / commission', 'The marketplace\'s share of each sale.', 'Know the name'),
              ('Conversion rate', 'Orders ÷ visits.', 'Know the name'),
              ('Returns / refunds', 'Money and goods coming back after an order.', 'Exchanges via `ParentOrderID`'),
              ('PCI DSS / GDPR / CCPA', 'Card-data security / EU and California privacy laws.', 'Drives masking')],
    grain={'Customers': 'one customer', 'Sellers': 'one seller', 'Products': 'one listed product',
           'Orders': 'one order by one customer from one seller', 'OrderItems': 'one product on one order',
           'Payments': 'one payment towards one order'},
    notes=['**Two children of `Orders`:** items and payments. Joining both to the order in one query multiplies every amount (3 lines × 2 payments = 6 rows per order). Aggregate each child separately, then join. This is the most common money bug in e-commerce reporting.',
           '**Price charged vs list price:** `OrderItems.UnitPrice` is what the customer paid after discounts; `Products.UnitPrice` is today\'s listing price.',
           '**An order can have no payment** (unpaid or COD not collected yet). Use LEFT JOIN and treat missing payments as 0 paid, not as missing orders.',
           '**Volume:** this company has the most orders of all nine; it\'s the one to use for performance and partitioning discussions.'],
    example=dict(story='a customer pays part of order 88412 with a gift card', op='c', table='Payments',
                 after={'payment_id': 120544, 'order_id': 88412, 'payment_method': 'GiftCard', 'paid_amount': 25.00,
                        'paid_at': '2024-03-07T19:02:11.400'}),
    clean='`order_reference = UPPER(TRIM(...))`; one current row per key; payments summed per order',
    star='''                     dim_date
                        │
 dim_customer ── fact_order ── dim_seller          grain: one order
                        │                            measures: order_total, item_count
     fact_order_item ── dim_product                  grain: one order line
     fact_payment                                    grain: one payment (measure: paid_amount)''',
    reports=[('Daily orders, GMV and average order value', '''SELECT order_date,
       count(*)                   AS orders,
       sum(order_total)           AS gmv,
       round(avg(order_total), 2) AS aov
FROM ecommerce.orders
GROUP BY order_date
ORDER BY order_date;''', None),
             ('Order vs lines vs payments (three-way reconciliation)', '''WITH lines AS (
  SELECT order_id, sum(quantity * unit_price) AS line_total
  FROM ecommerce.order_items GROUP BY order_id),
paid AS (
  SELECT order_id, count(*) AS payments, sum(paid_amount) AS paid_total
  FROM ecommerce.payments GROUP BY order_id)
SELECT o.order_id, o.order_total,
       coalesce(l.line_total, 0) AS line_total,
       coalesce(p.paid_total, 0) AS paid_total,
       coalesce(p.payments, 0)   AS payments
FROM ecommerce.orders o
LEFT JOIN lines l ON l.order_id = o.order_id
LEFT JOIN paid  p ON p.order_id = o.order_id
WHERE o.order_total IS DISTINCT FROM coalesce(l.line_total, 0)
   OR o.order_total IS DISTINCT FROM coalesce(p.paid_total, 0);''',
              'Each child table is aggregated in its own CTE **before** the join, so the order total is never multiplied by lines or payments. On the practice data the line totals always match; the rows returned are Open cash-on-delivery and Pending orders that are not paid yet. A Closed order in this list is a real problem.'),
             ('Sales per seller and department', '''SELECT s.department, s.seller_name,
       count(*)           AS orders,
       sum(o.order_total) AS gmv
FROM ecommerce.orders o
JOIN ecommerce.sellers s ON s.seller_id = o.seller_id
GROUP BY s.department, s.seller_name
ORDER BY gmv DESC;''', None)],
    other_reports=[('Payment method mix', '`count(*)`, `sum(paid_amount)` per `payment_method`'),
                   ('Unpaid orders', 'orders with no payments (anti-join)'),
                   ('Discount depth', 'list `products.unit_price` vs charged `order_items.unit_price`'),
                   ('Repeat customers', 'customers with orders in several weeks; `LAG()` for days between orders'),
                   ('Top products per department', '`RANK()` over quantity sold')],
    compliance=('PII, PCI DSS, GDPR / CCPA', 'Customer names leak; card data ends up in the lake; a deletion request can\'t be honoured',
                'Never store card numbers (only payment method and amount), mask customer data in analytics, least-privilege IAM, encrypt at rest and in transit, and design the lake so a customer\'s rows can be found and deleted.'),
    pitch='''I worked on a data platform for an online marketplace with tens of thousands of orders a year. The source was the order database: customers, sellers, products, orders, order items and payments, where one order can have several lines and be split across payment methods. Batch: a full load and daily delta files land in an S3 landing zone in CSV and Parquet and load into RDS Postgres parent-first, one transaction per batch. Real time: orders and payments are published as CDC events to Kafka on MSK, SQS and Kinesis, keyed by primary key, and archived to S3 by date and hour. Reports show daily GMV and average order value, sales per seller and department, and a three-way reconciliation of order totals, line totals and payments built to avoid fan-out double counting.''',
    qa=[('An order has 3 lines and 2 payments. What goes wrong if you join everything and sum?',
         'You get 6 rows for that order, so the order total is counted 6 times, line totals twice and payments three times. Aggregate lines and payments per order separately, then join.'),
        ('How would you handle split payments in a report?',
         'Sum payments per order first; for the method mix, report at the payment grain. Never put payment method on the order row, because an order can have several.'),
        ('How would you scale this to millions of orders a day?',
         'Partition the lake by order date, use Parquet, more Kafka partitions or Kinesis shards keyed by order ID, incremental (delta) processing in the curated zone, and pre-aggregated daily tables for dashboards.')],
)

# --------------------------------------------------------------------------------------------- retail
GUIDES['retail'] = dict(
    codes='`SalesChannel` A = web, B = store, C = phone. Order totals equal line values before tax and shipping. Closed = fully paid, Open = partly paid, Pending = unpaid.',
    event='Orders', child='OrderItems',
    intro='''**Maple & Main Stores** is the selling division of a fictional retailer (its sister companies handle supply chain and distribution). Customers buy products in store and online; every order has line items and is settled by one or more payments. The business needs sales by channel and region, product performance and stock, and a reconciliation of order totals, line totals and payments without double counting.''',
    journey=[('Customer', 'A customer is registered in `Customers` (loyalty member, online account).'),
             ('Order', 'The customer places an order in a sales channel (store, web, app): a row in `Orders` (status Open → Pending → Closed). A return or exchange points to the original through `ParentOrderID`.'),
             ('Lines', 'Each product bought is a row in `OrderItems` with the price at the time.'),
             ('Pay', 'The order is settled by one or more `Payments` (or not yet).'),
             ('Report', 'Store, merchandising and finance teams see sales, stock and reconciliation.')],
    teams=[('Store / channel managers', 'Sales and orders by channel and region per month', 'Orders, Customers'),
           ('Merchandising', 'Best and worst sellers; price changes; low stock', 'OrderItems, Products'),
           ('Finance', 'Order total vs line total vs payments; unpaid orders', 'Orders, OrderItems, Payments'),
           ('Marketing / loyalty', 'Repeat customers and basket size', 'Orders, Customers'),
           ('Customer service', 'Returns and exchanges', 'Orders')],
    problems=['**One trusted copy of sales data** across stores and online, outside the POS and e-commerce systems.',
              '**Fresh data:** sales reach dashboards and the sister divisions (supply chain, distribution) in seconds.',
              '**Correct money figures:** totals, lines and payments reconciled without fan-out double counting.'],
    glossary=[('POS', 'Point of sale: the till system in stores. A typical source system.', 'Our source database'),
              ('Omnichannel', 'Selling through stores, web and app with one view of the customer.', '`SalesChannel` (training codes A/B/C)'),
              ('SKU', 'Stock-keeping unit: the product identifier.', '`Products.SKU`'),
              ('Basket / AOV', 'The products in one order / average order value.', 'Orders, OrderItems'),
              ('Line item', 'One product on an order with quantity and price.', '`OrderItems`'),
              ('Tender', 'A way of paying: card, cash, gift card.', '`Payments`'),
              ('Stock on hand', 'Units available to sell.', '`Products.StockQuantity`'),
              ('Shrink', 'Stock lost to theft, damage or errors.', 'Know the name'),
              ('Like-for-like (same-store) sales', 'Sales growth counting only stores open in both periods.', 'Know the name'),
              ('PCI DSS / GDPR / CCPA', 'Card-data security / privacy laws.', 'Drives masking')],
    grain={'Customers': 'one customer', 'Products': 'one product (SKU)', 'Orders': 'one order by one customer',
           'OrderItems': 'one product on one order', 'Payments': 'one payment towards one order'},
    notes=['**Two children of `Orders`:** items and payments. Joining both in one query multiplies amounts. Aggregate each child separately, then join.',
           '**Order lines keep the historical price;** `Products.UnitPrice` is the current price.',
           '**`Products.StockQuantity` is a current value, not history.** Updates overwrite it; to see stock over time, use the change events or daily snapshots in the lake.',
           '**Sister companies:** Maple & Main Supply Chain buys and makes the products; Maple & Main Distribution delivers them. Same retailer, separate databases: a good "data domains / data mesh" talking point.'],
    example=dict(story='order 6120 is paid and closed', op='u',
                 after={'order_id': 6120, 'customer_id': 58, 'order_reference': 'Echo-6120', 'sales_channel': 'B',
                        'order_status': 'Closed', 'order_total': 89.97, 'package_count': 1, 'order_date': '2024-03-07',
                        'parent_order_id': None}),
    clean='`order_reference = UPPER(TRIM(...))`; one current row per key; daily stock snapshot from `products`',
    star='''                     dim_date
                        │
 dim_customer ── fact_order ── dim_channel          grain: one order
                        │                             measures: order_total, package_count
       fact_order_line ── dim_product                 grain: one order line
       fact_payment                                   grain: one payment''',
    reports=[('Monthly sales by channel and region', '''SELECT date_trunc('month', o.order_date)::date AS month,
       o.sales_channel, c.region,
       count(*)           AS orders,
       sum(o.order_total) AS sales
FROM retail.orders o
JOIN retail.customers c ON c.customer_id = o.customer_id
GROUP BY 1, 2, 3
ORDER BY 1, 2, 3;''', None),
             ('Order vs lines vs payments (reconciliation)', '''WITH lines AS (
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
   OR o.order_total IS DISTINCT FROM coalesce(p.paid_total, 0);''',
              'Each child is aggregated **before** the join, so nothing is multiplied. On the practice data the rows returned are Open (partly paid) and Pending (unpaid) orders; a Closed order in this list is a real problem.'),
             ('Top products and current stock', '''SELECT p.sku, p.product_name, p.stock_quantity,
       sum(oi.quantity)                 AS units_sold,
       sum(oi.quantity * oi.unit_price) AS revenue,
       rank() OVER (ORDER BY sum(oi.quantity * oi.unit_price) DESC) AS revenue_rank
FROM retail.order_items oi
JOIN retail.products p ON p.product_id = oi.product_id
GROUP BY p.product_id, p.sku, p.product_name, p.stock_quantity
ORDER BY revenue_rank;''', None)],
    other_reports=[('Unpaid or under-paid orders', 'payments per order < `order_total`'),
                   ('Returns and exchanges', 'orders with a `parent_order_id`'),
                   ('Price changes', 'charged `order_items.unit_price` vs current `products.unit_price`'),
                   ('Basket size', '`avg(lines per order)` per channel'),
                   ('Customers with no orders', 'anti-join `customers` → `orders`')],
    compliance=('PII, PCI DSS, GDPR / CCPA', 'Customer details leak; card data ends up in the lake',
                'Store only payment references and amounts (never card numbers), mask customer data in analytics, least-privilege IAM, encrypt at rest and in transit, support deletion requests.'),
    pitch='''I worked on a data platform for a retailer's stores division. The source was the sales database: customers, products, orders, order items and payments. Batch: a full load and daily delta files land in an S3 landing zone and load into RDS Postgres parent-first, one transaction per batch. Real time: sales and payments are published as CDC events to Kafka on MSK, SQS and Kinesis, keyed by primary key, and archived to S3 by date and hour, so the supply-chain and distribution divisions can react to sales as they happen. Reports cover sales by channel and region, top products with stock, and a reconciliation of order totals, line totals and payments that avoids fan-out double counting.''',
    qa=[('How do you reconcile orders, lines and payments?',
         'Aggregate lines per order and payments per order in separate CTEs, LEFT JOIN both to orders, and list orders where the totals differ. Never join both children directly.'),
        ('Stock quantity is overwritten on every update. How do you report stock history?',
         'Keep it in the lake: the change events (every update with `before`/`after`) or a daily snapshot table in the curated zone, so you can rebuild stock for any date.'),
        ('Three divisions, three databases: how would you combine them?',
         'Treat each as a data domain with its own pipeline, then join in the analytics zone on shared keys such as product SKU, with clear ownership per domain (a data-mesh style).')],
)

# --------------------------------------------------------------------------------------------- retail supply chain
GUIDES['retail_supply_chain'] = dict(
    codes='`MovementCategory` A = receipt, B = dispatch, C = return. **Only Closed movements affect balances.** Products 1–50 are Bought; 51–100 are Made in the Private Label plant (supplier 50 in the practice data).',
    event='StockMovements', child='StockBalances',
    intro='''**Maple & Main Supply Chain** is the division of a fictional retailer that buys and makes products and moves stock through warehouses. "Bought" products come from outside suppliers; "Made" products are produced in the company\'s own Private Label plant from a recipe (bill of materials). Every receipt and dispatch is a stock movement. The business must reconcile production, material usage, receipts, dispatches and stock balances.''',
    journey=[('Plan', 'Products (Bought or Made), materials, suppliers and warehouses are the master data. `BillOfMaterials` is the recipe: how much of each material one Made unit needs.'),
             ('Make', 'A production order runs in the plant for a Made product: a row in `ProductionOrders` (Planned → InProgress → Completed). Actual consumption is recorded in `MaterialUsage`.'),
             ('Buy / receive', 'Stock comes in from a supplier or from production: a `StockMovements` row with `Direction = \'IN\'`.'),
             ('Dispatch', 'Stock goes out to stores: a `StockMovements` row with `Direction = \'OUT\'`.'),
             ('Balance', '`StockBalances` holds the opening quantity, quantity on hand and reorder level per warehouse and product.'),
             ('Report', 'Planning, production and finance reconcile and act.')],
    teams=[('Inventory planning', 'Products below reorder level per warehouse; on-hand vs movements', 'StockBalances, StockMovements'),
           ('Production', 'Planned vs actual material usage; production lead time', 'ProductionOrders, MaterialUsage, BillOfMaterials'),
           ('Procurement', 'Receipts and value per supplier; supplier lead times', 'StockMovements, Suppliers'),
           ('Warehouse operations', 'Movements in and out per warehouse per day', 'StockMovements, Warehouses'),
           ('Finance', 'Inventory value and production cost', 'StockBalances, Products, ProductionOrders')],
    problems=['**One trusted copy of stock and production data** across warehouses and the plant.',
              '**Fresh data:** movements reach planners in seconds, so reorders are triggered on time.',
              '**Reconciled stock:** opening stock + receipts − dispatches = on hand, and actual material use vs the recipe.'],
    glossary=[('ERP / WMS / MRP', 'Business system / warehouse management system / material requirements planning. The usual sources.', 'Our source database'),
              ('Buy vs make', 'Bought from a supplier or produced in-house.', '`Products.Sourcing` (Bought, Made)'),
              ('Bill of materials (BOM)', 'The recipe: materials and quantities per unit produced.', '`BillOfMaterials`'),
              ('Production / work order', 'One factory run producing a product.', '`ProductionOrders`'),
              ('Material usage / consumption', 'What was actually used, vs the BOM plan; the difference is variance.', '`MaterialUsage`'),
              ('Stock movement', 'A receipt (IN) or issue/dispatch (OUT) of stock.', '`StockMovements.Direction`'),
              ('On hand / opening stock', 'Units in the warehouse now / at the start of the period.', '`StockBalances`'),
              ('Reorder level (reorder point)', 'When on hand falls to it, order more.', '`ReorderLevel`'),
              ('Lead time', 'Days from ordering to receiving.', '`Suppliers.LeadTimeDays`'),
              ('Safety stock', 'Extra stock kept against uncertainty.', 'Know the name'),
              ('Inventory valuation', 'On hand × unit cost (FIFO, weighted average, standard).', 'Finance report')],
    grain={'Warehouses': 'one warehouse', 'Suppliers': 'one supplier (one of them is the in-house Private Label plant)', 'Products': 'one product',
           'Materials': 'one raw material', 'BillOfMaterials': 'one material in the recipe of one Made product',
           'ProductionOrders': 'one production run of one product', 'MaterialUsage': 'one material used on one production order',
           'StockMovements': 'one receipt or dispatch of one product at one warehouse', 'StockBalances': 'one product in one warehouse'},
    notes=['**Nine tables, the richest model of the nine companies.** Master: warehouses, suppliers, products, materials, the BOM recipe and stock balances (no dates). Transaction: production orders, material usage and stock movements.',
           '**`StockBalances` is not updated automatically.** No trigger changes it when a movement is added, so after new movements it drifts from opening + IN − OUT. The reconciliation report (report 1) finds that; a real system would update balances in the same transaction or rebuild them in the curated zone.',
           '**Signed quantities:** `MovedUnits` is always positive; `Direction` says IN or OUT. Convert to +/− before summing, and count only Closed movements.',
           '**Planned vs actual:** planned material = `PlannedUnits × QuantityPerUnit` from the BOM; actual = `MaterialUsage.QuantityUsed`.'],
    example=dict(story='300 units of product 14 are dispatched from warehouse 2', op='c',
                 after={'movement_id': 9310, 'warehouse_id': 2, 'movement_reference': 'Echo-9310', 'movement_category': 'B',
                        'status': 'Open', 'movement_value': 4500.00, 'moved_units': 300, 'movement_date': '2024-03-07',
                        'parent_movement_id': None, 'product_id': 14, 'supplier_id': None, 'direction': 'OUT',
                        'production_order_id': None}),
    clean='signed units (`IN` = +, `OUT` = −); one current row per key; balances rebuilt from movements',
    star='''                         dim_date
                            │
 dim_warehouse ── fact_stock_movement ── dim_product ── dim_supplier     grain: one movement (signed units)
        │                                     │
 fact_stock_balance (daily snapshot)    fact_production ── fact_material_usage ── dim_material
                                         grain: one run     grain: one material per run''',
    reports=[('Stock reconciliation: opening + IN − OUT = on hand?', '''WITH net AS (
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
WHERE b.opening_quantity + coalesce(n.net_units, 0) <> b.quantity_on_hand;''',
              'Only Closed movements count. On the practice data this returns no rows. After delta batches or the stream add or close movements, rows appear, because nothing updates the balances: that is the point of the report.'),
             ('Material variance: recipe vs actual', '''WITH plan AS (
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
FULL JOIN used u ON u.production_order_id = p.production_order_id AND u.material_id = p.material_id;''',
              '`FULL JOIN` shows both planned materials that were never used and materials used that are not in the recipe.'),
             ('Products at or below the reorder level', '''SELECT w.warehouse_code, p.sku, p.sourcing, b.quantity_on_hand, b.reorder_level
FROM retail_supply_chain.stock_balances b
JOIN retail_supply_chain.warehouses w ON w.warehouse_id = b.warehouse_id
JOIN retail_supply_chain.products   p ON p.product_id   = b.product_id
WHERE b.quantity_on_hand <= b.reorder_level
ORDER BY w.warehouse_code, p.sku;''', None)],
    other_reports=[('Production lead time', '`completed_date - start_date` per product'),
                   ('Receipts per supplier', 'IN movements with a `supplier_id`, value and units per month'),
                   ('Inventory value', '`quantity_on_hand * unit_cost` per warehouse'),
                   ('Made vs bought', 'movements and value by `products.sourcing`'),
                   ('Open production orders', '`production_status <> \'Completed\'`')],
    compliance=('SOX (inventory valuation), supplier confidentiality', 'Inventory value can\'t be traced to movements; supplier prices leak',
                'Reconcile balances to movements after every load, keep raw files and change events as the audit trail, least-privilege IAM, encrypt at rest and in transit.'),
    pitch='''I worked on a data platform for a retailer's supply-chain division: buying products, making private-label products from a bill of materials, and moving stock through warehouses. The source had nine tables, from suppliers and materials to production orders, material usage, stock movements and balances. Batch: a full load and daily deltas land in an S3 landing zone and load into RDS Postgres parent-first, one transaction per batch. Real time: every stock movement is published as a CDC event to Kafka on MSK, SQS and Kinesis and archived to S3 by date and hour. The key reports reconcile opening stock plus receipts minus dispatches against on-hand balances, compare actual material usage with the recipe, and flag products at the reorder level.''',
    qa=[('How do you reconcile stock?',
         'Sum signed movements (IN positive, OUT negative) per warehouse and product, add the opening quantity, and compare with quantity on hand. Any difference is investigated.'),
        ('How do you compare planned and actual material usage?',
         'Planned quantity = planned units × quantity per unit from the BOM; actual = material usage. A FULL JOIN on production order and material shows variances, unplanned materials and unused ones.'),
        ('The balance table isn\'t updated by movements. How would you fix that in the platform?',
         'Either update balances in the same source transaction, or treat balances as derived: rebuild them in the curated zone from opening stock and the movement stream, so they can never drift.')],
)

# --------------------------------------------------------------------------------------------- retail logistics
GUIDES['retail_logistics'] = dict(
    codes='`ShipmentCategory` A = standard, B = express, C = freight. Closed = delivered, Open = in transit, Pending = picked up, awaiting linehaul. Declared packages match the package rows.',
    event='Shipments', child='ShipmentPackages',
    intro='''**Maple & Main Distribution** is the delivery division of a fictional retailer. Each customer shipment is handed to a carrier, split into physical packages with their own tracking numbers and promised dates, and every package is scanned along the way (picked up, in transit, delivered). The business must know where every package is, which deliveries are late or missing scans, and what freight costs per carrier, without multiplying freight charges.''',
    journey=[('Book', 'A customer shipment is created with a carrier: a row in `Shipments` with the freight charge and declared packages (status Open → Pending → Closed). A re-delivery points to the original through `ParentShipmentID`.'),
             ('Pack', 'Each physical parcel is a row in `ShipmentPackages` with a tracking number, weight and promised date.'),
             ('Scan', 'Every scan is appended to `TrackingEvents`: PickedUp → InTransit → Delivered, with time and location.'),
             ('Deliver', 'The latest scan gives the package\'s current status; Delivered vs the promised date tells if it was on time.'),
             ('Report', 'Operations, carrier management and finance see status, lateness and cost.')],
    teams=[('Delivery operations', 'Current status of every package; packages with no scans', 'ShipmentPackages, TrackingEvents'),
           ('Carrier management', 'On-time delivery rate and freight per carrier and service level', 'Shipments, Carriers, TrackingEvents'),
           ('Customer service', 'Where is my parcel? Late and missing parcels', 'TrackingEvents, ShipmentPackages'),
           ('Finance', 'Freight charges per carrier and month', 'Shipments, Carriers'),
           ('Network planning', 'Volumes and weight per region and location', 'Shipments, ShipmentPackages, Customers')],
    problems=['**One trusted copy of shipment and tracking data** across carriers.',
              '**Fresh data:** scans reach customer service and dashboards in seconds through the change stream.',
              '**Correct figures:** current status from the latest scan, late deliveries found, freight never multiplied by packages or scans.'],
    glossary=[('TMS / WMS', 'Transportation / warehouse management system. The usual sources.', 'Our source database'),
              ('Shipment', 'One delivery request for a customer, handed to one carrier.', '`Shipments`'),
              ('Package / parcel', 'One physical box with its own tracking number.', '`ShipmentPackages`'),
              ('Tracking (scan) event', 'One scan of a package at a point in its journey.', '`TrackingEvents` (append-only)'),
              ('Service level', 'The delivery speed bought: standard, express, next day.', '`Carriers.ServiceLevel`'),
              ('Promised date', 'The delivery date promised to the customer.', '`ShipmentPackages.PromisedDate`'),
              ('OTD (on-time delivery)', 'Share of packages delivered on or before the promised date.', 'Report 2'),
              ('First / last mile', 'Pickup from the warehouse / final delivery to the customer.', 'Know the names'),
              ('Proof of delivery (POD)', 'Evidence that the parcel was delivered.', 'Delivered scan'),
              ('Freight charge', 'What the carrier charges for the shipment.', '`Shipments.FreightCharge`'),
              ('EDI 214', 'The standard carrier shipment-status message.', 'Know the name')],
    grain={'Customers': 'one customer', 'Carriers': 'one carrier service', 'Shipments': 'one shipment for one customer with one carrier',
           'ShipmentPackages': 'one physical package', 'TrackingEvents': 'one scan of one package'},
    notes=['**Three levels:** shipment → packages → scans. Freight is on the shipment; weight is on the package; status is on the scan. Each measure must be summed at its own grain.',
           '**`TrackingEvents` is append-only history.** The current status is the **latest** scan per package (`ROW_NUMBER()`), not a count of scans. Counting scans as packages is a classic mistake.',
           '**`DeclaredPackages` vs actual packages:** the shipment says how many packages to expect; `ShipmentPackages` holds the real ones. Comparing them finds missing parcels.',
           '**A package with no scans** has not been picked up yet, or a scan is missing: report it.'],
    example=dict(story='package 5531 is scanned as delivered', op='c', table='TrackingEvents',
                 after={'tracking_event_id': 40877, 'package_id': 5531, 'scan_reference': 'SCN-40877', 'event_status': 'Delivered',
                        'scan_time': '2024-03-07T16:45:00.000', 'location_name': 'Customer door'}),
    clean='latest scan per package; `shipment_reference = UPPER(TRIM(...))`; freight kept at shipment grain',
    star='''                      dim_date
                         │
 dim_customer ── fact_shipment ── dim_carrier             grain: one shipment (measure: freight_charge)
                         │
                 fact_package ── (current status, delivered_at, late flag)   grain: one package (measure: weight_kg)
                         │
                 fact_tracking_event ── dim_location     grain: one scan''',
    reports=[('Current status of every package (latest scan)', '''WITH ranked AS (
  SELECT e.*, row_number() OVER (PARTITION BY e.package_id
                                 ORDER BY e.scan_time DESC, e.tracking_event_id DESC) AS rn
  FROM retail_logistics.tracking_events e)
SELECT p.tracking_number, p.promised_date,
       coalesce(r.event_status, 'No scans') AS current_status,
       r.scan_time, r.location_name
FROM retail_logistics.shipment_packages p
LEFT JOIN ranked r ON r.package_id = p.package_id AND r.rn = 1;''',
              '`ROW_NUMBER()` picks one latest scan per package; `LEFT JOIN` keeps packages with no scans at all.'),
             ('Late and overdue deliveries', '''WITH delivered AS (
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
LEFT JOIN delivered d ON d.package_id = p.package_id;''', None),
             ('Freight per carrier (no multiplication)', '''WITH pk AS (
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
ORDER BY freight DESC;''',
              'Packages are aggregated per shipment **before** the join, so each freight charge is counted once, not once per package (or per scan).')],
    other_reports=[('On-time delivery rate per carrier', 'share of packages with status On time, per carrier'),
                   ('Missing packages', '`declared_packages` vs `count(*)` of packages per shipment'),
                   ('Packages with no scans', 'anti-join `shipment_packages` → `tracking_events`'),
                   ('Transit time', 'Delivered `scan_time` − PickedUp `scan_time` per package'),
                   ('Re-deliveries', 'shipments with a `parent_shipment_id`')],
    compliance=('PII, GDPR / CCPA', 'Customer names and delivery locations leak',
                'Mask customer data in analytics, least-privilege IAM, encrypt at rest and in transit, and limit how long location history is kept.'),
    pitch='''I worked on a data platform for a retailer's distribution division. The source tracked customers, carriers, shipments, packages and an append-only stream of package scans. Batch: a full load and daily deltas land in an S3 landing zone and load into RDS Postgres parent-first, one transaction per batch. Real time: every scan and status change is published as a CDC event to Kafka on MSK, SQS and Kinesis, keyed by primary key so a package's scans stay in order, and archived to S3 by date and hour. Reports give each package's current status from its latest scan, late and overdue deliveries against the promised date, and freight per carrier computed at the shipment grain so it is never multiplied by packages or scans.''',
    qa=[('How do you get the current status of a package?',
         'Rank its scans by time with `ROW_NUMBER()` partitioned by package, newest first, and keep rank 1. Counting or joining all scans would multiply packages.'),
        ('Why does the grain matter for freight?',
         'Freight is per shipment, weight per package and status per scan. Joining shipments to packages or scans before summing freight repeats the charge, so aggregate the lower level first.'),
        ('What does streaming add here?',
         'Customer service and "where is my parcel" pages see scans within seconds, and alerts can fire when a package misses its promised date.')],
)
