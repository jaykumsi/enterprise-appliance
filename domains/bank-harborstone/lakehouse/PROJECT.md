# Harborstone Bank: lakehouse project

Dataset guide: [README.md](README.md). Catalog: `harborstone_bank`.

## Goal

Build a Bronze → Silver → Gold pipeline for Harborstone Bank and answer the business questions below from Gold.

## Part 1: Bronze and Silver (scripts provided)

Run `sql/01` to `sql/04`. Then check:

- Row counts in Bronze and Silver match the table counts in the README.
- Running `02_bronze_load.sql` and `04_silver_cdc_merge.sql` a second time changes nothing.
- Every foreign key in Silver finds its parent row (write one anti-join per relationship).

## Part 2: Data quality checks

Write one query per rule that returns the rows breaking it. All should return zero rows on this data.

- `branches`: Unique: `branch_code`; `branch_name` is not blank
- `customers`: Unique: `email`; `customer_name` is not blank
- `accounts`: Unique: `account_number`; `account_name` is not blank
- `transactions`: Unique: `reference`; `transaction_type IN ('A','B','C')`; `status IN ('Open','Closed','Pending')`; `amount >= 0`; `unit_count > 0`; `parent_transaction_id IS NULL OR parent_transaction_id <> transaction_id`; `reference` is not blank
- `loans`: Unique: `loan_reference`; `principal > 0`; `annual_rate BETWEEN 0 AND 100`; `loan_reference` is not blank
- `employees`: Unique: `email`; `employment_status IN ('Active','OnLeave','Terminated')`; `termination_date IS NULL OR termination_date >= hire_date`; `manager_employee_id IS NULL OR manager_employee_id <> employee_id`
- `customer_profiles`: `kyc_status IN ('Verified','Pending','Review')`; `risk_rating IN ('Low','Medium','High')`
- `customer_addresses`: Unique: `customer_id, address_type`
- `credit_scores`: Unique: `customer_id, score_date`; `score BETWEEN 300 AND 850`
- `products`: Unique: `product_code`; `product_category IN ('Deposit','Loan','Card')`; `base_rate_percent BETWEEN 0 AND 100`
- `account_profiles`: `opening_balance >= 0`; `current_balance >= 0`; `overdraft_limit >= 0`
- `account_holders`: Unique: `account_id, customer_id`; `holder_role IN ('Primary','Joint')`; `ownership_percent > 0 AND ownership_percent <= 100`
- `cards`: `card_type IN ('Debit','Credit')`; `card_status IN ('Active','Blocked')`; `expiry_date > issued_date`; `(card_type = 'Credit' AND credit_limit > 0) OR (card_type = 'Debit' AND credit_limit IS NULL)`
- `merchants`: Unique: `merchant_name`
- `card_transactions`: `amount > 0`; `authorization_status IN ('Approved','Declined')`
- `loan_terms`: `term_months > 0`; `monthly_payment > 0`; `maturity_date > origination_date`
- `loan_payments`: Unique: `loan_id, due_date`; `payment_status IN ('OnTime','Late','Missed')`; `amount_due > 0`; `amount_paid >= 0`; `(payment_status = 'Missed' AND paid_date IS NULL) OR (payment_status <> 'Missed' AND paid_date IS NOT NULL)`
- `loan_collateral`: Unique: `loan_id`; `collateral_type IN ('Vehicle','Property')`; `appraised_value > 0`
- `transaction_status_history`: Unique: `transaction_id, to_status`; `to_status IN ('Pending','Open','Closed')`; `from_status IS NULL OR from_status IN ('Pending','Open')`

## Part 3: Gold tables (`harborstone_bank.gold`)

Create each table, then fill it from Silver with `INSERT OVERWRITE` or `MERGE`. Exclude soft-deleted rows.

| Table | Grain and contents |
|---|---|
| `dim_branch` | One row per branch with city and the number of accounts it holds. |
| `dim_account` | One row per account with owner name, branch name and region. |
| `fact_daily_account_activity` | One row per account and transaction date: credits, debits, fees, net flow and posting count. |
| `fact_loan_exposure` | One row per loan with borrower, servicing account, branch, principal and annual rate. |
| `dim_customer` | Customer 360: profile, primary address, latest credit score and band, products held. |
| `fact_card_spend_daily` | One row per day, card type and merchant category: approved spend, declines, fraud flags. |
| `fact_loan_payment` | One row per instalment with days late and an aging bucket. |

## Part 4: Reports

Answer from Gold where you can. Save each query as `sql/report_NN.sql`.

1. Monthly credits, debits and fees by branch (`transaction_type` A = credit, B = debit, C = fee). Amounts are unsigned, so apply the sign yourself.
2. Net flow per account for 2024 and the 10 accounts with the largest outflow.
3. Loan principal and principal-weighted average rate by branch.
4. Customer exposure: transaction total and loan principal per customer. Aggregate each measure separately before joining so loan principal is not multiplied by the number of transactions.
5. Accounts with no transactions, and branches with no accounts.
6. Customer 360: one row per customer with total deposit balance, loan principal, card count and latest credit score.
7. Loan delinquency aging (on time, 1-30, 31-60, 60+ days late or missed) by loan product.
8. Monthly approved card spend by merchant category, approval rate and fraud rate.
9. Recalculate every `current_balance` from `opening_balance` and Closed Transactions; list any mismatch.

## Part 5: Change data (stretch)

Create a `batch_002` file for one table with a few `U` rows (a later `source_updated_at`), one `D` row and one repeated row from batch 001. Load it, rerun the merge and show the Change Data Feed with `table_changes('harborstone_bank.silver.<table>', 1)`.

## What to submit

- Your Gold DDL and transform SQL.
- The data-quality and report queries, with a screenshot or export of each result.
- A short note on one design decision (for example, how you avoided double-counting).
