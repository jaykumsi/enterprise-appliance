# Ridgeline Securities (Brokerage)

A retail brokerage. Clients hold brokerage accounts and place buy orders for securities; each order can be filled by several partial executions.

**[Download the complete dataset (zip)](../lakehouse.zip)**: CSV, JSON, Parquet, SQL and this guide.

| | |
|---|---|
| Company | Ridgeline Securities |
| Curriculum domain | `brokerage` (same tables and keys as the SQL course) |
| Tables | 18: 5 from the SQL course, 13 added for the project |
| Rows | 21,914 |
| Formats | CSV, newline-delimited JSON, Parquet (same rows in each) |
| Source system | `ORDER_MGMT`, batch `BATCH_20260101_001` |
| Databricks catalog | `ridgeline_securities` |

## What to do with it

Start with [PROJECT.md](PROJECT.md). It lists the Gold tables and reports to build.

## Data model

```mermaid
erDiagram
    CLIENTS ||--o{ BROKERAGE_ACCOUNTS : "client_id"
    BROKERAGE_ACCOUNTS ||--o{ TRADE_ORDERS : "account_id"
    SECURITIES ||--o{ TRADE_ORDERS : "security_id"
    TRADE_ORDERS ||--o{ EXECUTIONS : "order_id"
    CLIENTS ||--|| CLIENT_PROFILES : "client_id"
    CLIENTS ||--o{ CLIENT_ADDRESSES : "client_id"
    BROKERAGE_ACCOUNTS ||--o{ ACCOUNT_ADVISORS : "account_id"
    ADVISORS ||--o{ ACCOUNT_ADVISORS : "advisor_id"
    BROKERAGE_ACCOUNTS ||--|| ACCOUNT_DETAILS : "account_id"
    SECURITIES ||--|| SECURITY_DETAILS : "security_id"
    SECURITIES ||--o{ DAILY_PRICES : "security_id"
    EXECUTIONS ||--o{ COMMISSIONS : "execution_id"
    BROKERAGE_ACCOUNTS ||--o{ POSITIONS : "account_id"
    SECURITIES ||--o{ POSITIONS : "security_id"
    SECURITIES ||--o{ DIVIDENDS : "security_id"
    BROKERAGE_ACCOUNTS ||--o{ CASH_TRANSACTIONS : "account_id"
    SECURITIES ||--o{ CASH_TRANSACTIONS : "security_id"
    BROKERAGE_ACCOUNTS ||--o{ ACCOUNT_BENEFICIARIES : "account_id"
    TRADE_ORDERS ||--o{ TRADE_ORDER_STATUS_HISTORY : "order_id"
    CLIENTS {
        int client_id PK
    }
    SECURITIES {
        int security_id PK
    }
    BROKERAGE_ACCOUNTS {
        int account_id PK
        int client_id FK
    }
    TRADE_ORDERS {
        int order_id PK
        int account_id FK
        int parent_order_id FK
        int security_id FK
    }
    EXECUTIONS {
        int execution_id PK
        int order_id FK
    }
    CLIENT_PROFILES {
        int client_id PK, FK
    }
    CLIENT_ADDRESSES {
        int address_id PK
        int client_id FK
    }
    ADVISORS {
        int advisor_id PK
    }
    ACCOUNT_ADVISORS {
        int account_advisor_id PK
        int account_id FK
        int advisor_id FK
    }
    ACCOUNT_DETAILS {
        int account_id PK, FK
    }
    SECURITY_DETAILS {
        int security_id PK, FK
    }
    DAILY_PRICES {
        int price_id PK
        int security_id FK
    }
    COMMISSIONS {
        int commission_id PK
        int execution_id FK
    }
    POSITIONS {
        int position_id PK
        int account_id FK
        int security_id FK
    }
    DIVIDENDS {
        int dividend_id PK
        int security_id FK
    }
    CASH_TRANSACTIONS {
        int cash_transaction_id PK
        int account_id FK
        int security_id FK
    }
    ACCOUNT_BENEFICIARIES {
        int beneficiary_id PK
        int account_id FK
    }
    TRADE_ORDER_STATUS_HISTORY {
        int status_history_id PK
        int order_id FK
    }
```

## Tables

Tables marked **Course** are the ones used in the SQL course assignments, unchanged. The **Added** tables extend the same company and join to the course tables by key.

| Table | Source | Rows | Primary key | Description |
|---|---|---:|---|---|
| [`clients`](#clients) | Course (Clients) | 100 | `client_id` | Synthetic individual brokerage clients; each can hold multiple accounts. |
| [`securities`](#securities) | Course (Securities) | 50 | `security_id` | Fictitious stock and ETF instruments with unique symbols. |
| [`brokerage_accounts`](#brokerage-accounts) | Course (BrokerageAccounts) | 100 | `account_id` | Each brokerage account belongs to one client; Region is the servicing region. |
| [`trade_orders`](#trade-orders) | Course (TradeOrders) | 240 | `order_id` | The main business event. The optional parent ID links an event to a related earlier event. |
| [`executions`](#executions) | Course (Executions) | 304 | `execution_id` | Individual partial fills. Total fills must not exceed the requested order quantity; this cross-row rule is validated by reconciliation. |
| [`client_profiles`](#client-profiles) | Added | 100 | `client_id` | Suitability profile (1:1 with clients). client_since = the earliest account opened_date. |
| [`client_addresses`](#client-addresses) | Added | 134 | `address_id` | Postal addresses. Each client has exactly one primary address (Home); about 30% also have a Mailing address. |
| [`advisors`](#advisors) | Added | 20 | `advisor_id` | Financial advisors, five per region. |
| [`account_advisors`](#account-advisors) | Added | 117 | `account_advisor_id` | Advisor assignment history (type-2 style). The current advisor has end_date NULL; about 15% of accounts changed advisor on 2024-07-01. Advisors serve their own region. |
| [`account_details`](#account-details) | Added | 100 | `account_id` | Account details (1:1). Retirement accounts are tax-deferred and never margin-enabled. |
| [`security_details`](#security-details) | Added | 50 | `security_id` | Sector and listing details (1:1 with securities). Only ETFs have an expense ratio. RDX is a fictional exchange. |
| [`daily_prices`](#daily-prices) | Added | 18,300 | `price_id` | Daily OHLC prices for every calendar day of 2024 (this fictional market trades daily). Every execution price lies between that day's low_price and high_price. |
| [`commissions`](#commissions) | Added | 304 | `commission_id` | Charges per execution: ETFs trade commission-free; stocks pay 0.05% of notional with a 1.00 minimum. Execution prices exclude these charges. |
| [`positions`](#positions) | Added | 225 | `position_id` | Holdings on 2024-12-31. quantity = sum of executed quantity per account and security (all orders are buys); average_cost = the quantity-weighted execution price; market_value = quantity × the 2024-12-31 close. |
| [`dividends`](#dividends) | Added | 48 | `dividend_id` | Quarterly cash dividends declared by dividend-paying stocks. |
| [`cash_transactions`](#cash-transactions) | Added | 1,004 | `cash_transaction_id` | Cash movements. Accounts are funded before their first trade. Dividend amount = shares held before the ex_date × amount_per_share, paid on pay_date. Amounts are unsigned: deposits and dividends add cash, fees remove it. |
| [`account_beneficiaries`](#account-beneficiaries) | Added | 46 | `beneficiary_id` | Beneficiaries of retirement accounts. Shares per account sum to 100. |
| [`trade_order_status_history`](#trade-order-status-history) | Added | 672 | `status_history_id` | Workflow history of trade orders: Pending → Open → Closed. The latest row per trade order matches its current status. This is the administrative workflow; derive fill status from executed quantities. |

## Business rules

Trace clients and accounts through securities, trade orders and partial executions. Reconcile filled quantities and weighted average execution prices.

`routing_category` A=market, B=limit, C=scheduled. All orders are Buy per the schema. Securities and prices are fictional; Closed orders fully fill, Open partially fill, Pending have no executions.

- Amounts on header rows are already totals. Do not multiply them by package, unit or item counts.
- Every foreign key matches a parent row. NULLs are real NULLs, not zero.
- All data is fictional. Emails use example.com. Amounts are illustrative training values.

## Column dictionary

### clients

| Column | Type | Null | Notes |
|---|---|---|---|
| `client_id` | INT | No | Primary key |
| `client_name` | STRING | No |  |
| `client_reference` | STRING | No |  |
| `email` | STRING | No |  |

Rules: Unique: `client_reference`; Unique: `email`; `client_name` is not blank.

### securities

| Column | Type | Null | Notes |
|---|---|---|---|
| `security_id` | INT | No | Primary key |
| `security_name` | STRING | No |  |
| `symbol` | STRING | No |  |
| `asset_class` | STRING | No |  |

Rules: Unique: `symbol`; `asset_class IN ('Stock','ETF')`; `security_name` is not blank.

### brokerage_accounts

| Column | Type | Null | Notes |
|---|---|---|---|
| `account_id` | INT | No | Primary key |
| `account_name` | STRING | No |  |
| `account_number` | STRING | No |  |
| `region` | STRING | No |  |
| `client_id` | INT | No | → `clients.client_id` |

Rules: Unique: `account_number`; `account_name` is not blank.

### trade_orders

| Column | Type | Null | Notes |
|---|---|---|---|
| `order_id` | INT | No | Primary key |
| `account_id` | INT | No | → `brokerage_accounts.account_id` |
| `order_reference` | STRING | No |  |
| `routing_category` | STRING | No |  |
| `workflow_status` | STRING | No |  |
| `estimated_value` | DECIMAL(12,2) | Yes |  |
| `requested_quantity` | INT | No |  |
| `order_date` | DATE | No |  |
| `submitted_at` | TIMESTAMP | No |  |
| `recorded_at` | TIMESTAMP | No |  |
| `note` | STRING | Yes |  |
| `backup_note` | STRING | Yes |  |
| `parent_order_id` | INT | Yes | → `trade_orders.order_id` |
| `security_id` | INT | No | → `securities.security_id` |
| `side` | STRING | No |  |

Rules: Unique: `order_reference`; `routing_category IN ('A','B','C')`; `workflow_status IN ('Open','Closed','Pending')`; `estimated_value >= 0`; `requested_quantity > 0`; `parent_order_id IS NULL OR parent_order_id <> order_id`; `side = 'Buy'`; `order_reference` is not blank.

### executions

| Column | Type | Null | Notes |
|---|---|---|---|
| `execution_id` | INT | No | Primary key |
| `order_id` | INT | No | → `trade_orders.order_id` |
| `execution_reference` | STRING | No |  |
| `executed_quantity` | DECIMAL(12,4) | No |  |
| `execution_price` | DECIMAL(12,4) | No |  |
| `executed_at` | TIMESTAMP | No |  |

Rules: Unique: `execution_reference`; `executed_quantity > 0`; `execution_price > 0`; `execution_reference` is not blank.

### client_profiles

| Column | Type | Null | Notes |
|---|---|---|---|
| `client_id` | INT | No | Primary key; → `clients.client_id` |
| `date_of_birth` | DATE | No |  |
| `phone` | STRING | No |  |
| `tax_id_masked` | STRING | No |  |
| `kyc_status` | STRING | No |  |
| `risk_tolerance` | STRING | No |  |
| `investment_objective` | STRING | No |  |
| `annual_income_band` | STRING | No |  |
| `client_since` | DATE | No |  |

Rules: `risk_tolerance IN ('Conservative','Moderate','Aggressive')`.

### client_addresses

| Column | Type | Null | Notes |
|---|---|---|---|
| `address_id` | INT | No | Primary key |
| `client_id` | INT | No | → `clients.client_id` |
| `address_type` | STRING | No |  |
| `line1` | STRING | No |  |
| `line2` | STRING | Yes |  |
| `city` | STRING | No |  |
| `state` | STRING | No |  |
| `postal_code` | STRING | No |  |
| `country_code` | STRING | No |  |
| `is_primary` | BOOLEAN | No |  |

Rules: Unique: `client_id, address_type`.

### advisors

| Column | Type | Null | Notes |
|---|---|---|---|
| `advisor_id` | INT | No | Primary key |
| `first_name` | STRING | No |  |
| `last_name` | STRING | No |  |
| `region` | STRING | No |  |
| `license_number` | STRING | No |  |
| `hire_date` | DATE | No |  |

Rules: Unique: `license_number`.

### account_advisors

| Column | Type | Null | Notes |
|---|---|---|---|
| `account_advisor_id` | INT | No | Primary key |
| `account_id` | INT | No | → `brokerage_accounts.account_id` |
| `advisor_id` | INT | No | → `advisors.advisor_id` |
| `start_date` | DATE | No |  |
| `end_date` | DATE | Yes |  |

Rules: Unique: `account_id, start_date`; `end_date IS NULL OR end_date >= start_date`.

### account_details

| Column | Type | Null | Notes |
|---|---|---|---|
| `account_id` | INT | No | Primary key; → `brokerage_accounts.account_id` |
| `account_type` | STRING | No |  |
| `opened_date` | DATE | No |  |
| `account_status` | STRING | No |  |
| `margin_enabled` | BOOLEAN | No |  |
| `tax_treatment` | STRING | No |  |

Rules: `account_type IN ('Individual','Retirement')`; `tax_treatment IN ('Taxable','TaxDeferred')`.

### security_details

| Column | Type | Null | Notes |
|---|---|---|---|
| `security_id` | INT | No | Primary key; → `securities.security_id` |
| `sector` | STRING | No |  |
| `exchange_code` | STRING | No |  |
| `currency_code` | STRING | No |  |
| `listing_date` | DATE | No |  |
| `expense_ratio_percent` | DECIMAL(5,2) | Yes |  |

### daily_prices

| Column | Type | Null | Notes |
|---|---|---|---|
| `price_id` | INT | No | Primary key |
| `security_id` | INT | No | → `securities.security_id` |
| `price_date` | DATE | No |  |
| `open_price` | DECIMAL(12,4) | No |  |
| `high_price` | DECIMAL(12,4) | No |  |
| `low_price` | DECIMAL(12,4) | No |  |
| `close_price` | DECIMAL(12,4) | No |  |
| `volume` | INT | No |  |

Rules: Unique: `security_id, price_date`; `low_price > 0`; `high_price >= low_price`; `open_price BETWEEN low_price AND high_price`; `close_price BETWEEN low_price AND high_price`; `volume >= 0`.

### commissions

| Column | Type | Null | Notes |
|---|---|---|---|
| `commission_id` | INT | No | Primary key |
| `execution_id` | INT | No | → `executions.execution_id` |
| `commission_amount` | DECIMAL(10,2) | No |  |
| `regulatory_fee` | DECIMAL(10,2) | No |  |

Rules: Unique: `execution_id`; `commission_amount >= 0`; `regulatory_fee >= 0`.

### positions

| Column | Type | Null | Notes |
|---|---|---|---|
| `position_id` | INT | No | Primary key |
| `account_id` | INT | No | → `brokerage_accounts.account_id` |
| `security_id` | INT | No | → `securities.security_id` |
| `as_of_date` | DATE | No |  |
| `quantity` | DECIMAL(14,4) | No |  |
| `average_cost` | DECIMAL(12,4) | No |  |
| `market_value` | DECIMAL(14,2) | No |  |

Rules: Unique: `account_id, security_id, as_of_date`; `quantity > 0`; `average_cost > 0`.

### dividends

| Column | Type | Null | Notes |
|---|---|---|---|
| `dividend_id` | INT | No | Primary key |
| `security_id` | INT | No | → `securities.security_id` |
| `ex_date` | DATE | No |  |
| `pay_date` | DATE | No |  |
| `amount_per_share` | DECIMAL(10,4) | No |  |

Rules: Unique: `security_id, ex_date`; `amount_per_share > 0`; `pay_date > ex_date`.

### cash_transactions

| Column | Type | Null | Notes |
|---|---|---|---|
| `cash_transaction_id` | INT | No | Primary key |
| `account_id` | INT | No | → `brokerage_accounts.account_id` |
| `transaction_date` | DATE | No |  |
| `transaction_type` | STRING | No |  |
| `amount` | DECIMAL(14,2) | No |  |
| `description` | STRING | No |  |
| `security_id` | INT | Yes | → `securities.security_id` |

Rules: `transaction_type IN ('Deposit','AdvisoryFee','Dividend')`; `amount > 0`; `(transaction_type = 'Dividend' AND security_id IS NOT NULL) OR (transaction_type <> 'Dividend' AND security_id IS NULL)`.

### account_beneficiaries

| Column | Type | Null | Notes |
|---|---|---|---|
| `beneficiary_id` | INT | No | Primary key |
| `account_id` | INT | No | → `brokerage_accounts.account_id` |
| `full_name` | STRING | No |  |
| `relationship` | STRING | No |  |
| `share_percent` | DECIMAL(5,2) | No |  |

Rules: `share_percent > 0 AND share_percent <= 100`.

### trade_order_status_history

| Column | Type | Null | Notes |
|---|---|---|---|
| `status_history_id` | INT | No | Primary key |
| `order_id` | INT | No | → `trade_orders.order_id` |
| `from_status` | STRING | Yes |  |
| `to_status` | STRING | No |  |
| `changed_at` | TIMESTAMP | No |  |

Rules: Unique: `order_id, to_status`; `to_status IN ('Pending','Open','Closed')`; `from_status IS NULL OR from_status IN ('Pending','Open')`.

### CDC envelope (every table)

| Column | Meaning |
|---|---|
| `op` | `I` insert, `U` update, `D` delete. The initial load is all `I`. |
| `source_updated_at` | When the source system changed the row (UTC). Latest wins in Silver. |
| `source_system` | Name of the system that sent the row. |
| `source_batch_id` | Delivery the row arrived in. (Named source_batch_id so it never clashes with a business column such as pharma `batches.batch_id`.) |

## Files

```text
brokerage/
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

Format sizes: CSV 2.5 MB, JSON 6.0 MB, Parquet 1.0 MB.

## Run it on Databricks

1. Run `sql/01_bronze_ddl.sql`. It creates the `ridgeline_securities` catalog and the landing volume.
2. Upload the `csv`, `json` and `parquet` folders to `/Volumes/ridgeline_securities/landing/source_data/`.
3. Run `sql/02_bronze_load.sql` and check the row counts match the table above.
4. Run `sql/03_silver_ddl.sql`, then `sql/04_silver_cdc_merge.sql`.
5. Build Gold from [PROJECT.md](PROJECT.md).

Other engines: the CSV files load into PostgreSQL, SQL Server, Snowflake or DuckDB as-is. For SQL Server, the course `schema_solution.sql` creates matching tables with the course column names.
