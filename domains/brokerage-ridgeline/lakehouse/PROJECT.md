# Ridgeline Securities: lakehouse project

Dataset guide: [README.md](README.md). Catalog: `ridgeline_securities`.

## Goal

Build a Bronze → Silver → Gold pipeline for Ridgeline Securities and answer the business questions below from Gold.

## Part 1: Bronze and Silver (scripts provided)

Run `sql/01` to `sql/04`. Then check:

- Row counts in Bronze and Silver match the table counts in the README.
- Running `02_bronze_load.sql` and `04_silver_cdc_merge.sql` a second time changes nothing.
- Every foreign key in Silver finds its parent row (write one anti-join per relationship).

## Part 2: Data quality checks

Write one query per rule that returns the rows breaking it. All should return zero rows on this data.

- `clients`: Unique: `client_reference`; Unique: `email`; `client_name` is not blank
- `securities`: Unique: `symbol`; `asset_class IN ('Stock','ETF')`; `security_name` is not blank
- `brokerage_accounts`: Unique: `account_number`; `account_name` is not blank
- `trade_orders`: Unique: `order_reference`; `routing_category IN ('A','B','C')`; `workflow_status IN ('Open','Closed','Pending')`; `estimated_value >= 0`; `requested_quantity > 0`; `parent_order_id IS NULL OR parent_order_id <> order_id`; `side = 'Buy'`; `order_reference` is not blank
- `executions`: Unique: `execution_reference`; `executed_quantity > 0`; `execution_price > 0`; `execution_reference` is not blank
- `client_profiles`: `risk_tolerance IN ('Conservative','Moderate','Aggressive')`
- `client_addresses`: Unique: `client_id, address_type`
- `advisors`: Unique: `license_number`
- `account_advisors`: Unique: `account_id, start_date`; `end_date IS NULL OR end_date >= start_date`
- `account_details`: `account_type IN ('Individual','Retirement')`; `tax_treatment IN ('Taxable','TaxDeferred')`
- `daily_prices`: Unique: `security_id, price_date`; `low_price > 0`; `high_price >= low_price`; `open_price BETWEEN low_price AND high_price`; `close_price BETWEEN low_price AND high_price`; `volume >= 0`
- `commissions`: Unique: `execution_id`; `commission_amount >= 0`; `regulatory_fee >= 0`
- `positions`: Unique: `account_id, security_id, as_of_date`; `quantity > 0`; `average_cost > 0`
- `dividends`: Unique: `security_id, ex_date`; `amount_per_share > 0`; `pay_date > ex_date`
- `cash_transactions`: `transaction_type IN ('Deposit','AdvisoryFee','Dividend')`; `amount > 0`; `(transaction_type = 'Dividend' AND security_id IS NOT NULL) OR (transaction_type <> 'Dividend' AND security_id IS NULL)`
- `account_beneficiaries`: `share_percent > 0 AND share_percent <= 100`
- `trade_order_status_history`: Unique: `order_id, to_status`; `to_status IN ('Pending','Open','Closed')`; `from_status IS NULL OR from_status IN ('Pending','Open')`

## Part 3: Gold tables (`ridgeline_securities.gold`)

Create each table, then fill it from Silver with `INSERT OVERWRITE` or `MERGE`. Exclude soft-deleted rows.

| Table | Grain and contents |
|---|---|
| `dim_account` | One row per brokerage account with client name and region. |
| `fact_order_fill` | One row per trade order: requested quantity, executed quantity, fill status derived from quantities, weighted average execution price (NULL when unfilled) and executed notional. |
| `fact_daily_security_activity` | One row per execution date and security: executions, quantity and gross executed value. |
| `fact_position_daily` | One row per account, security and day: shares held, close price and market value. |
| `fact_account_cash` | One row per account and month: deposits, dividends, fees and net cash flow. |

## Part 4: Reports

Answer from Gold where you can. Save each query as `sql/report_NN.sql`.

1. Fill status (Filled, Partial, Unfilled) derived from quantities, compared with `workflow_status`.
2. Weighted average execution price per order. Leave it NULL for unfilled orders, not zero.
3. Gross executed value by security and month.
4. Client activity: orders, executed notional and distinct securities per client.
5. Orders whose executed quantity exceeds the requested quantity (there should be none).
6. Portfolio value per client on 2024-12-31 from Positions and `daily_prices`.
7. Unrealised gain or loss per position: `market_value` − Quantity × `average_cost`.
8. Dividend income per account and security, recomputed from Dividends and execution history.
9. Commission revenue by month and asset class; share of trades that were commission-free.

## Part 5: Change data (stretch)

Create a `batch_002` file for one table with a few `U` rows (a later `source_updated_at`), one `D` row and one repeated row from batch 001. Load it, rerun the merge and show the Change Data Feed with `table_changes('ridgeline_securities.silver.<table>', 1)`.

## What to submit

- Your Gold DDL and transform SQL.
- The data-quality and report queries, with a screenshot or export of each result.
- A short note on one design decision (for example, how you avoided double-counting).
