# Harborstone Bank (Banking / Finance)

A regional bank. Customers hold accounts at branches; accounts post transactions, and customers can take out loans serviced through an account.

**[Download the complete dataset (zip)](../lakehouse.zip)**: CSV, JSON, Parquet, SQL and this guide.

| | |
|---|---|
| Company | Harborstone Bank |
| Curriculum domain | `banking` (same tables and keys as the SQL course) |
| Tables | 19: 5 from the SQL course, 14 added for the project |
| Rows | 5,100 |
| Formats | CSV, newline-delimited JSON, Parquet (same rows in each) |
| Source system | `CORE_BANKING`, batch `BATCH_20260101_001` |
| Databricks catalog | `harborstone_bank` |

## What to do with it

Start with [PROJECT.md](PROJECT.md). It lists the Gold tables and reports to build.

## Data model

```mermaid
erDiagram
    CUSTOMERS ||--o{ ACCOUNTS : "customer_id"
    BRANCHES ||--o{ ACCOUNTS : "branch_id"
    ACCOUNTS ||--o{ TRANSACTIONS : "account_id"
    CUSTOMERS ||--o{ LOANS : "customer_id"
    ACCOUNTS ||--o{ LOANS : "account_id"
    BRANCHES ||--o{ EMPLOYEES : "branch_id"
    CUSTOMERS ||--|| CUSTOMER_PROFILES : "customer_id"
    CUSTOMERS ||--o{ CUSTOMER_ADDRESSES : "customer_id"
    CUSTOMERS ||--o{ CREDIT_SCORES : "customer_id"
    ACCOUNTS ||--|| ACCOUNT_PROFILES : "account_id"
    PRODUCTS ||--o{ ACCOUNT_PROFILES : "product_id"
    ACCOUNTS ||--o{ ACCOUNT_HOLDERS : "account_id"
    CUSTOMERS ||--o{ ACCOUNT_HOLDERS : "customer_id"
    ACCOUNTS ||--o{ CARDS : "account_id"
    CUSTOMERS ||--o{ CARDS : "customer_id"
    CARDS ||--o{ CARD_TRANSACTIONS : "card_id"
    MERCHANTS ||--o{ CARD_TRANSACTIONS : "merchant_id"
    LOANS ||--|| LOAN_TERMS : "loan_id"
    PRODUCTS ||--o{ LOAN_TERMS : "product_id"
    LOANS ||--o{ LOAN_PAYMENTS : "loan_id"
    LOANS ||--o{ LOAN_COLLATERAL : "loan_id"
    TRANSACTIONS ||--o{ TRANSACTION_STATUS_HISTORY : "transaction_id"
    BRANCHES {
        int branch_id PK
    }
    CUSTOMERS {
        int customer_id PK
    }
    ACCOUNTS {
        int account_id PK
        int customer_id FK
        int branch_id FK
    }
    TRANSACTIONS {
        int transaction_id PK
        int account_id FK
        int parent_transaction_id FK
    }
    LOANS {
        int loan_id PK
        int customer_id FK
        int account_id FK
    }
    EMPLOYEES {
        int employee_id PK
        int branch_id FK
        int manager_employee_id FK
    }
    CUSTOMER_PROFILES {
        int customer_id PK, FK
    }
    CUSTOMER_ADDRESSES {
        int address_id PK
        int customer_id FK
    }
    CREDIT_SCORES {
        int credit_score_id PK
        int customer_id FK
    }
    PRODUCTS {
        int product_id PK
    }
    ACCOUNT_PROFILES {
        int account_id PK, FK
        int product_id FK
    }
    ACCOUNT_HOLDERS {
        int account_holder_id PK
        int account_id FK
        int customer_id FK
    }
    CARDS {
        int card_id PK
        int account_id FK
        int customer_id FK
    }
    MERCHANTS {
        int merchant_id PK
    }
    CARD_TRANSACTIONS {
        int card_transaction_id PK
        int card_id FK
        int merchant_id FK
    }
    LOAN_TERMS {
        int loan_id PK, FK
        int product_id FK
    }
    LOAN_PAYMENTS {
        int loan_payment_id PK
        int loan_id FK
    }
    LOAN_COLLATERAL {
        int collateral_id PK
        int loan_id FK
    }
    TRANSACTION_STATUS_HISTORY {
        int status_history_id PK
        int transaction_id FK
    }
```

## Tables

Tables marked **Course** are the ones used in the SQL course assignments, unchanged. The **Added** tables extend the same company and join to the course tables by key.

| Table | Source | Rows | Primary key | Description |
|---|---|---:|---|---|
| [`branches`](#branches) | Course (Branches) | 50 | `branch_id` | A branch services many accounts. |
| [`customers`](#customers) | Course (Customers) | 100 | `customer_id` | A customer may own several accounts and loans. |
| [`accounts`](#accounts) | Course (Accounts) | 100 | `account_id` | Account-level servicing identity; each account belongs to one customer and branch. |
| [`transactions`](#transactions) | Course (Transactions) | 240 | `transaction_id` | The main business event. The optional parent ID links an event to a related earlier event. |
| [`loans`](#loans) | Course (Loans) | 100 | `loan_id` | Loans reference a borrower and a servicing account; the simplified model permits a different servicing-account owner. |
| [`employees`](#employees) | Added | 239 | `employee_id` | Staff. Each branch has one Branch Manager (manager_employee_id NULL) and the rest report to them. |
| [`customer_profiles`](#customer-profiles) | Added | 100 | `customer_id` | Know-your-customer details, one row per customer (1:1). customer_since = the earliest account opened_date. |
| [`customer_addresses`](#customer-addresses) | Added | 132 | `address_id` | Postal addresses. Each customer has exactly one primary address (Home); about 30% also have a Mailing address. |
| [`credit_scores`](#credit-scores) | Added | 400 | `credit_score_id` | Quarterly credit-bureau scores for 2024. Use the latest score_date per customer for current credit. |
| [`products`](#products) | Added | 9 | `product_id` | Bank product catalog for accounts, loans and cards. |
| [`account_profiles`](#account-profiles) | Added | 100 | `account_id` | Account details (1:1 with accounts). opening_balance is the balance on 2024-01-01; current_balance = opening_balance + Closed credits (type A) − Closed debits (B) − Closed fees (C). Open and Pending transactions are not yet posted. |
| [`account_holders`](#account-holders) | Added | 120 | `account_holder_id` | Who holds each account. The Primary holder is the accounts.customer_id; about a quarter of checking accounts add a Joint holder. Ownership per account sums to 100. |
| [`cards`](#cards) | Added | 114 | `card_id` | Debit cards for every checking account holder, plus credit cards for about 40% of checking customers. The card holder is always a holder of the linked account. |
| [`merchants`](#merchants) | Added | 60 | `merchant_id` | Card merchants with a four-digit merchant category code. |
| [`card_transactions`](#card-transactions) | Added | 1,236 | `card_transaction_id` | Card authorisations in 2024 on Active cards. Only Approved rows are spend; fraud flags appear on approved rows only. |
| [`loan_terms`](#loan-terms) | Added | 100 | `loan_id` | Loan terms (1:1 with loans). Product by principal: under 30,000 personal, under 90,000 auto, else mortgage. monthly_payment is the standard amortised payment. |
| [`loan_payments`](#loan-payments) | Added | 1,133 | `loan_payment_id` | Monthly 2024 instalments. Late = paid more than a few days after due_date; Missed = not paid. |
| [`loan_collateral`](#loan-collateral) | Added | 95 | `collateral_id` | Collateral for secured loans (auto and mortgage). Personal loans have none. Loan-to-value = principal / appraised_value. |
| [`transaction_status_history`](#transaction-status-history) | Added | 672 | `status_history_id` | Workflow history of transactions: Pending → Open → Closed. The latest row per transaction matches its current status. Closed means posted to the balance. |

## Business rules

Trace transactions to accounts, customers and branches, then summarize lending exposure without multiplying loan balances by transaction counts.

`transaction_type` A=credit, B=debit, C=fee. Amounts are unsigned; `unit_count` is one posting. Related postings share an account; loans use the account owner.

- Amounts on header rows are already totals. Do not multiply them by package, unit or item counts.
- Every foreign key matches a parent row. NULLs are real NULLs, not zero.
- All data is fictional. Emails use example.com. Amounts are illustrative training values.

## Column dictionary

### branches

| Column | Type | Null | Notes |
|---|---|---|---|
| `branch_id` | INT | No | Primary key |
| `branch_name` | STRING | No |  |
| `branch_code` | STRING | No |  |
| `city` | STRING | No |  |

Rules: Unique: `branch_code`; `branch_name` is not blank.

### customers

| Column | Type | Null | Notes |
|---|---|---|---|
| `customer_id` | INT | No | Primary key |
| `customer_name` | STRING | No |  |
| `email` | STRING | No |  |

Rules: Unique: `email`; `customer_name` is not blank.

### accounts

| Column | Type | Null | Notes |
|---|---|---|---|
| `account_id` | INT | No | Primary key |
| `account_name` | STRING | No |  |
| `account_number` | STRING | No |  |
| `region` | STRING | No |  |
| `customer_id` | INT | No | → `customers.customer_id` |
| `branch_id` | INT | No | → `branches.branch_id` |

Rules: Unique: `account_number`; `account_name` is not blank.

### transactions

| Column | Type | Null | Notes |
|---|---|---|---|
| `transaction_id` | INT | No | Primary key |
| `account_id` | INT | No | → `accounts.account_id` |
| `reference` | STRING | No |  |
| `transaction_type` | STRING | No |  |
| `status` | STRING | No |  |
| `amount` | DECIMAL(12,2) | Yes |  |
| `unit_count` | INT | No |  |
| `transaction_date` | DATE | No |  |
| `posted_at` | TIMESTAMP | No |  |
| `recorded_at` | TIMESTAMP | No |  |
| `note` | STRING | Yes |  |
| `backup_note` | STRING | Yes |  |
| `parent_transaction_id` | INT | Yes | → `transactions.transaction_id` |

Rules: Unique: `reference`; `transaction_type IN ('A','B','C')`; `status IN ('Open','Closed','Pending')`; `amount >= 0`; `unit_count > 0`; `parent_transaction_id IS NULL OR parent_transaction_id <> transaction_id`; `reference` is not blank.

### loans

| Column | Type | Null | Notes |
|---|---|---|---|
| `loan_id` | INT | No | Primary key |
| `customer_id` | INT | No | → `customers.customer_id` |
| `account_id` | INT | No | → `accounts.account_id` |
| `loan_reference` | STRING | No |  |
| `principal` | DECIMAL(12,2) | No |  |
| `annual_rate` | DECIMAL(5,2) | No |  |

Rules: Unique: `loan_reference`; `principal > 0`; `annual_rate BETWEEN 0 AND 100`; `loan_reference` is not blank.

### employees

| Column | Type | Null | Notes |
|---|---|---|---|
| `employee_id` | INT | No | Primary key |
| `branch_id` | INT | No | → `branches.branch_id` |
| `manager_employee_id` | INT | Yes | → `employees.employee_id` |
| `first_name` | STRING | No |  |
| `last_name` | STRING | No |  |
| `job_title` | STRING | No |  |
| `email` | STRING | No |  |
| `hire_date` | DATE | No |  |
| `termination_date` | DATE | Yes |  |
| `employment_status` | STRING | No |  |

Rules: Unique: `email`; `employment_status IN ('Active','OnLeave','Terminated')`; `termination_date IS NULL OR termination_date >= hire_date`; `manager_employee_id IS NULL OR manager_employee_id <> employee_id`.

### customer_profiles

| Column | Type | Null | Notes |
|---|---|---|---|
| `customer_id` | INT | No | Primary key; → `customers.customer_id` |
| `date_of_birth` | DATE | No |  |
| `phone` | STRING | No |  |
| `tax_id_masked` | STRING | No |  |
| `kyc_status` | STRING | No |  |
| `risk_rating` | STRING | No |  |
| `customer_since` | DATE | No |  |

Rules: `kyc_status IN ('Verified','Pending','Review')`; `risk_rating IN ('Low','Medium','High')`.

### customer_addresses

| Column | Type | Null | Notes |
|---|---|---|---|
| `address_id` | INT | No | Primary key |
| `customer_id` | INT | No | → `customers.customer_id` |
| `address_type` | STRING | No |  |
| `line1` | STRING | No |  |
| `line2` | STRING | Yes |  |
| `city` | STRING | No |  |
| `state` | STRING | No |  |
| `postal_code` | STRING | No |  |
| `country_code` | STRING | No |  |
| `is_primary` | BOOLEAN | No |  |

Rules: Unique: `customer_id, address_type`.

### credit_scores

| Column | Type | Null | Notes |
|---|---|---|---|
| `credit_score_id` | INT | No | Primary key |
| `customer_id` | INT | No | → `customers.customer_id` |
| `score_date` | DATE | No |  |
| `bureau` | STRING | No |  |
| `score` | INT | No |  |
| `score_model` | STRING | No |  |

Rules: Unique: `customer_id, score_date`; `score BETWEEN 300 AND 850`.

### products

| Column | Type | Null | Notes |
|---|---|---|---|
| `product_id` | INT | No | Primary key |
| `product_code` | STRING | No |  |
| `product_name` | STRING | No |  |
| `product_category` | STRING | No |  |
| `base_rate_percent` | DECIMAL(5,2) | No |  |
| `is_secured` | BOOLEAN | No |  |

Rules: Unique: `product_code`; `product_category IN ('Deposit','Loan','Card')`; `base_rate_percent BETWEEN 0 AND 100`.

### account_profiles

| Column | Type | Null | Notes |
|---|---|---|---|
| `account_id` | INT | No | Primary key; → `accounts.account_id` |
| `product_id` | INT | No | → `products.product_id` |
| `opened_date` | DATE | No |  |
| `account_status` | STRING | No |  |
| `currency_code` | STRING | No |  |
| `opening_balance` | DECIMAL(14,2) | No |  |
| `current_balance` | DECIMAL(14,2) | No |  |
| `overdraft_limit` | DECIMAL(12,2) | No |  |

Rules: `opening_balance >= 0`; `current_balance >= 0`; `overdraft_limit >= 0`.

### account_holders

| Column | Type | Null | Notes |
|---|---|---|---|
| `account_holder_id` | INT | No | Primary key |
| `account_id` | INT | No | → `accounts.account_id` |
| `customer_id` | INT | No | → `customers.customer_id` |
| `holder_role` | STRING | No |  |
| `ownership_percent` | DECIMAL(5,2) | No |  |

Rules: Unique: `account_id, customer_id`; `holder_role IN ('Primary','Joint')`; `ownership_percent > 0 AND ownership_percent <= 100`.

### cards

| Column | Type | Null | Notes |
|---|---|---|---|
| `card_id` | INT | No | Primary key |
| `account_id` | INT | No | → `accounts.account_id` |
| `customer_id` | INT | No | → `customers.customer_id` |
| `card_type` | STRING | No |  |
| `card_number_masked` | STRING | No |  |
| `credit_limit` | DECIMAL(12,2) | Yes |  |
| `issued_date` | DATE | No |  |
| `expiry_date` | DATE | No |  |
| `card_status` | STRING | No |  |

Rules: `card_type IN ('Debit','Credit')`; `card_status IN ('Active','Blocked')`; `expiry_date > issued_date`; `(card_type = 'Credit' AND credit_limit > 0) OR (card_type = 'Debit' AND credit_limit IS NULL)`.

### merchants

| Column | Type | Null | Notes |
|---|---|---|---|
| `merchant_id` | INT | No | Primary key |
| `merchant_name` | STRING | No |  |
| `merchant_category` | STRING | No |  |
| `category_code` | STRING | No |  |
| `city` | STRING | No |  |

Rules: Unique: `merchant_name`.

### card_transactions

| Column | Type | Null | Notes |
|---|---|---|---|
| `card_transaction_id` | INT | No | Primary key |
| `card_id` | INT | No | → `cards.card_id` |
| `merchant_id` | INT | No | → `merchants.merchant_id` |
| `transaction_at` | TIMESTAMP | No |  |
| `amount` | DECIMAL(12,2) | No |  |
| `authorization_status` | STRING | No |  |
| `is_fraud_flagged` | BOOLEAN | No |  |

Rules: `amount > 0`; `authorization_status IN ('Approved','Declined')`.

### loan_terms

| Column | Type | Null | Notes |
|---|---|---|---|
| `loan_id` | INT | No | Primary key; → `loans.loan_id` |
| `product_id` | INT | No | → `products.product_id` |
| `origination_date` | DATE | No |  |
| `term_months` | INT | No |  |
| `monthly_payment` | DECIMAL(12,2) | No |  |
| `maturity_date` | DATE | No |  |
| `loan_status` | STRING | No |  |

Rules: `term_months > 0`; `monthly_payment > 0`; `maturity_date > origination_date`.

### loan_payments

| Column | Type | Null | Notes |
|---|---|---|---|
| `loan_payment_id` | INT | No | Primary key |
| `loan_id` | INT | No | → `loans.loan_id` |
| `due_date` | DATE | No |  |
| `amount_due` | DECIMAL(12,2) | No |  |
| `paid_date` | DATE | Yes |  |
| `amount_paid` | DECIMAL(12,2) | No |  |
| `payment_status` | STRING | No |  |

Rules: Unique: `loan_id, due_date`; `payment_status IN ('OnTime','Late','Missed')`; `amount_due > 0`; `amount_paid >= 0`; `(payment_status = 'Missed' AND paid_date IS NULL) OR (payment_status <> 'Missed' AND paid_date IS NOT NULL)`.

### loan_collateral

| Column | Type | Null | Notes |
|---|---|---|---|
| `collateral_id` | INT | No | Primary key |
| `loan_id` | INT | No | → `loans.loan_id` |
| `collateral_type` | STRING | No |  |
| `description` | STRING | No |  |
| `appraised_value` | DECIMAL(14,2) | No |  |
| `appraisal_date` | DATE | No |  |

Rules: Unique: `loan_id`; `collateral_type IN ('Vehicle','Property')`; `appraised_value > 0`.

### transaction_status_history

| Column | Type | Null | Notes |
|---|---|---|---|
| `status_history_id` | INT | No | Primary key |
| `transaction_id` | INT | No | → `transactions.transaction_id` |
| `from_status` | STRING | Yes |  |
| `to_status` | STRING | No |  |
| `changed_at` | TIMESTAMP | No |  |

Rules: Unique: `transaction_id, to_status`; `to_status IN ('Pending','Open','Closed')`; `from_status IS NULL OR from_status IN ('Pending','Open')`.

### CDC envelope (every table)

| Column | Meaning |
|---|---|
| `op` | `I` insert, `U` update, `D` delete. The initial load is all `I`. |
| `source_updated_at` | When the source system changed the row (UTC). Latest wins in Silver. |
| `source_system` | Name of the system that sent the row. |
| `source_batch_id` | Delivery the row arrived in. (Named source_batch_id so it never clashes with a business column such as pharma `batches.batch_id`.) |

## Files

```text
banking/
├── README.md        this guide
├── PROJECT.md       the assignment
├── csv/<table>/<table>_batch_001.csv
├── json/<table>/<table>_batch_001.json      (one JSON object per line)
├── parquet/<table>/<table>_batch_001.parquet
└── sql/
    ├── 01_bronze_ddl.sql        catalog, landing volume and Bronze tables
    ├── 02_bronze_load.sql       COPY INTO from the landing volume
    ├── 03_silver_ddl.sql        typed Silver tables
    └── 04_silver_cdc_merge.sql  dedupe + MERGE with soft deletes
```

Format sizes: CSV 587.1 KB, JSON 1.4 MB, Parquet 209.3 KB.

## Run it on Databricks

1. Run `sql/01_bronze_ddl.sql`. It creates the `harborstone_bank` catalog and the landing volume.
2. Upload the `csv`, `json` and `parquet` folders to `/Volumes/harborstone_bank/landing/source_data/`.
3. Run `sql/02_bronze_load.sql` and check the row counts match the table above.
4. Run `sql/03_silver_ddl.sql`, then `sql/04_silver_cdc_merge.sql`.
5. Build Gold from [PROJECT.md](PROJECT.md).

Other engines: the CSV files load into PostgreSQL, SQL Server, Snowflake or DuckDB as-is. For SQL Server, the course `schema_solution.sql` creates matching tables with the course column names.
