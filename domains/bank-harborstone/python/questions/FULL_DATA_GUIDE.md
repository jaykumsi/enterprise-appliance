# Full practice data — harborstone_full.py

[All topics](README.md)

The full Harborstone Bank source system: the same 19 tables and rows as the SQL Server scripts and the lakehouse files, as Python lists of dicts. Copy [harborstone_full.py](harborstone_full.py) next to your answer file and use `from harborstone_full import *`. Columns are snake_case; money is float, flags are bool, dates and timestamps are ISO strings (`datetime.fromisoformat` reads them) and missing values are `None`.

**19 tables, 5,100 rows.**

## How the tables join

Each line is child.column -> parent.column (many children to one parent).

```text
ACCOUNTS.customer_id -> CUSTOMERS.customer_id
ACCOUNTS.branch_id -> BRANCHES.branch_id
TRANSACTIONS.account_id -> ACCOUNTS.account_id
TRANSACTIONS.parent_transaction_id -> TRANSACTIONS.transaction_id
LOANS.customer_id -> CUSTOMERS.customer_id
LOANS.account_id -> ACCOUNTS.account_id
EMPLOYEES.branch_id -> BRANCHES.branch_id
EMPLOYEES.manager_employee_id -> EMPLOYEES.employee_id
CUSTOMER_PROFILES.customer_id -> CUSTOMERS.customer_id
CUSTOMER_ADDRESSES.customer_id -> CUSTOMERS.customer_id
CREDIT_SCORES.customer_id -> CUSTOMERS.customer_id
ACCOUNT_PROFILES.account_id -> ACCOUNTS.account_id
ACCOUNT_PROFILES.product_id -> PRODUCTS.product_id
ACCOUNT_HOLDERS.account_id -> ACCOUNTS.account_id
ACCOUNT_HOLDERS.customer_id -> CUSTOMERS.customer_id
CARDS.account_id -> ACCOUNTS.account_id
CARDS.customer_id -> CUSTOMERS.customer_id
CARD_TRANSACTIONS.card_id -> CARDS.card_id
CARD_TRANSACTIONS.merchant_id -> MERCHANTS.merchant_id
LOAN_TERMS.loan_id -> LOANS.loan_id
LOAN_TERMS.product_id -> PRODUCTS.product_id
LOAN_PAYMENTS.loan_id -> LOANS.loan_id
LOAN_COLLATERAL.loan_id -> LOANS.loan_id
TRANSACTION_STATUS_HISTORY.transaction_id -> TRANSACTIONS.transaction_id
```

| Table | Rows | What one row is |
|---|---:|---|
| [BRANCHES](#branches) | 50 | A branch services many accounts. |
| [CUSTOMERS](#customers) | 100 | A customer may own several accounts and loans. |
| [ACCOUNTS](#accounts) | 100 | Account-level servicing identity; each account belongs to one customer and branch. |
| [TRANSACTIONS](#transactions) | 240 | The main business event. The optional parent ID links an event to a related earlier event. |
| [LOANS](#loans) | 100 | Loans reference a borrower and a servicing account; the simplified model permits a different servicing-account owner. |
| [EMPLOYEES](#employees) | 239 | Staff. Each branch has one Branch Manager (manager_employee_id NULL) and the rest report to them. |
| [CUSTOMER_PROFILES](#customer_profiles) | 100 | Know-your-customer details, one row per customer (1:1). customer_since = the earliest account opened_date. |
| [CUSTOMER_ADDRESSES](#customer_addresses) | 132 | Postal addresses. Each customer has exactly one primary address (Home); about 30% also have a Mailing address. |
| [CREDIT_SCORES](#credit_scores) | 400 | Quarterly credit-bureau scores for 2024. Use the latest score_date per customer for current credit. |
| [PRODUCTS](#products) | 9 | Bank product catalog for accounts, loans and cards. |
| [ACCOUNT_PROFILES](#account_profiles) | 100 | Account details (1:1 with accounts). opening_balance is the balance on 2024-01-01; current_balance = opening_balance + Closed credits (type A) − Closed debits (B) − Closed fees (C). Open and Pending transactions are not yet posted. |
| [ACCOUNT_HOLDERS](#account_holders) | 120 | Who holds each account. The Primary holder is the accounts.customer_id; about a quarter of checking accounts add a Joint holder. Ownership per account sums to 100. |
| [CARDS](#cards) | 114 | Debit cards for every checking account holder, plus credit cards for about 40% of checking customers. The card holder is always a holder of the linked account. |
| [MERCHANTS](#merchants) | 60 | Card merchants with a four-digit merchant category code. |
| [CARD_TRANSACTIONS](#card_transactions) | 1236 | Card authorisations in 2024 on Active cards. Only Approved rows are spend; fraud flags appear on approved rows only. |
| [LOAN_TERMS](#loan_terms) | 100 | Loan terms (1:1 with loans). Product by principal: under 30,000 personal, under 90,000 auto, else mortgage. monthly_payment is the standard amortised payment. |
| [LOAN_PAYMENTS](#loan_payments) | 1133 | Monthly 2024 instalments. Late = paid more than a few days after due_date; Missed = not paid. |
| [LOAN_COLLATERAL](#loan_collateral) | 95 | Collateral for secured loans (auto and mortgage). Personal loans have none. Loan-to-value = principal / appraised_value. |
| [TRANSACTION_STATUS_HISTORY](#transaction_status_history) | 672 | Workflow history of transactions: Pending → Open → Closed. The latest row per transaction matches its current status. Closed means posted to the balance. |

## BRANCHES

50 rows. A branch services many accounts.

First 5 rows:

| branch_id | branch_name | branch_code | city |
|---|---|---|---|
| 1 | Chicago Downtown | BR-0001 | Chicago |
| 2 | Dallas Downtown | BR-0002 | Dallas |
| 3 | Seattle Downtown | BR-0003 | Seattle |
| 4 | Boston Downtown | BR-0004 | Boston |
| 5 | Atlanta Downtown | BR-0005 | Atlanta |

## CUSTOMERS

100 rows. A customer may own several accounts and loans.

First 5 rows:

| customer_id | customer_name | email |
|---|---|---|
| 1 | Olivia Bennett | olivia.bennett@example.com |
| 2 | Liam Shah | liam.shah@example.com |
| 3 | Emma Hughes | emma.hughes@example.com |
| 4 | Noah Turner | noah.turner@example.com |
| 5 | Amelia Kim | amelia.kim@example.com |

## ACCOUNTS

100 rows. Account-level servicing identity; each account belongs to one customer and branch.

First 5 rows:

| account_id | account_name | account_number | region | customer_id | branch_id |
|---|---|---|---|---|---|
| 1 | Olivia Bennett - Checking | 71020000000001 | North | 1 | 1 |
| 2 | Liam Shah - Checking | 71020000000002 | South | 2 | 2 |
| 3 | Emma Hughes - Savings | 71020000000003 | West | 3 | 3 |
| 4 | Noah Turner - Checking | 71020000000004 | East | 4 | 4 |
| 5 | Amelia Kim - Checking | 71020000000005 | South | 5 | 5 |

## TRANSACTIONS

240 rows. The main business event. The optional parent ID links an event to a related earlier event.

First 5 rows:

| transaction_id | account_id | reference | transaction_type | status | amount | unit_count | transaction_date | posted_at | recorded_at | note | backup_note | parent_transaction_id |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 80 | BAN-20240101-00001 | B | Closed | 600.83 | 1 | 2024-01-01 | 2024-01-01T12:47:02 | 2024-01-01T12:47:25+00:00 | Utility bill payment | None | None |
| 2 | 94 | BAN-20240102-00002 | B | Closed | 617.33 | 1 | 2024-01-02 | 2024-01-02T09:51:30 | 2024-01-02T09:52:27+00:00 | Grocery card purchase | None | None |
| 3 | 58 | BAN-20240104-00003 | B | Closed | 494.11 | 1 | 2024-01-04 | 2024-01-04T09:54:21 | 2024-01-04T09:54:29+00:00 | Utility bill payment | None | None |
| 4 | 37 | BAN-20240105-00004 | A | Closed | 2791.78 | 1 | 2024-01-05 | 2024-01-05T08:29:58 | 2024-01-05T08:30:32+00:00 | ACH transfer received | None | None |
| 5 | 66 | BAN-20240107-00005 | B | Closed | 136.62 | 1 | 2024-01-07 | 2024-01-07T08:45:16 | 2024-01-07T08:45:37+00:00 | Utility bill payment | None | None |

## LOANS

100 rows. Loans reference a borrower and a servicing account; the simplified model permits a different servicing-account owner.

First 5 rows:

| loan_id | customer_id | account_id | loan_reference | principal | annual_rate |
|---|---|---|---|---|---|
| 1 | 1 | 1 | LN-2024-000001 | 144000.0 | 7.48 |
| 2 | 2 | 2 | LN-2024-000002 | 212000.0 | 4.83 |
| 3 | 3 | 3 | LN-2024-000003 | 57000.0 | 5.31 |
| 4 | 4 | 4 | LN-2024-000004 | 172000.0 | 7.67 |
| 5 | 5 | 5 | LN-2024-000005 | 179500.0 | 6.57 |

## EMPLOYEES

239 rows. Staff. Each branch has one Branch Manager (manager_employee_id NULL) and the rest report to them.

First 5 rows:

| employee_id | branch_id | manager_employee_id | first_name | last_name | job_title | email | hire_date | termination_date | employment_status |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | None | Sophia | Ahmed | Branch Manager | sophia.ahmed.1@harborstone.example.com | 2014-08-20 | None | Active |
| 2 | 1 | 1 | Emma | Hughes | Operations Associate | emma.hughes.2@harborstone.example.com | 2024-08-10 | None | Active |
| 3 | 1 | 1 | Leo | Wilson | Operations Associate | leo.wilson.3@harborstone.example.com | 2021-02-22 | None | Active |
| 4 | 1 | 1 | Emma | Singh | Loan Officer | emma.singh.4@harborstone.example.com | 2019-02-11 | None | Active |
| 5 | 2 | None | Avery | Ahmed | Branch Manager | avery.ahmed.5@harborstone.example.com | 2011-06-12 | None | Active |

## CUSTOMER_PROFILES

100 rows. Know-your-customer details, one row per customer (1:1). customer_since = the earliest account opened_date.

First 5 rows:

| customer_id | date_of_birth | phone | tax_id_masked | kyc_status | risk_rating | customer_since |
|---|---|---|---|---|---|---|
| 1 | 1980-02-25 | +1-555-8075 | ***-**-3546 | Verified | Medium | 2018-12-09 |
| 2 | 1981-08-17 | +1-555-5970 | ***-**-5057 | Pending | Low | 2021-02-06 |
| 3 | 1983-02-19 | +1-555-6416 | ***-**-2005 | Verified | Low | 2022-06-30 |
| 4 | 1973-08-07 | +1-555-1115 | ***-**-4859 | Verified | Medium | 2014-03-20 |
| 5 | 1970-10-14 | +1-555-8329 | ***-**-3505 | Verified | Low | 2017-08-09 |

## CUSTOMER_ADDRESSES

132 rows. Postal addresses. Each customer has exactly one primary address (Home); about 30% also have a Mailing address.

First 5 rows:

| address_id | customer_id | address_type | line1 | line2 | city | state | postal_code | country_code | is_primary |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | Home | 2016 River Dr | None | Chicago | IL | 60694 | US | True |
| 2 | 2 | Home | 7661 Hill Ct | Apt 27 | Dallas | TX | 75285 | US | True |
| 3 | 3 | Home | 684 Franklin Way | None | Seattle | WA | 98181 | US | True |
| 4 | 4 | Home | 7204 Hill Ln | Apt 39 | Boston | MA | 02193 | US | True |
| 5 | 5 | Home | 663 Meadow Blvd | None | Atlanta | GA | 30329 | US | True |

## CREDIT_SCORES

400 rows. Quarterly credit-bureau scores for 2024. Use the latest score_date per customer for current credit.

First 5 rows:

| credit_score_id | customer_id | score_date | bureau | score | score_model |
|---|---|---|---|---|---|
| 1 | 1 | 2024-01-15 | Keystone Credit | 725 | FICO-like 8 |
| 2 | 1 | 2024-04-15 | Meridian Data | 749 | FICO-like 8 |
| 3 | 1 | 2024-07-15 | Northfield Bureau | 773 | FICO-like 8 |
| 4 | 1 | 2024-10-15 | Keystone Credit | 779 | FICO-like 8 |
| 5 | 2 | 2024-01-15 | Keystone Credit | 789 | FICO-like 8 |

## PRODUCTS

9 rows. Bank product catalog for accounts, loans and cards.

First 5 rows:

| product_id | product_code | product_name | product_category | base_rate_percent | is_secured |
|---|---|---|---|---|---|
| 1 | CHK-STD | Everyday Checking | Deposit | 0.05 | False |
| 2 | CHK-PRM | Premier Checking | Deposit | 0.25 | False |
| 3 | SAV-STD | Standard Savings | Deposit | 0.5 | False |
| 4 | SAV-HY | High-Yield Savings | Deposit | 4.1 | False |
| 5 | LN-PER | Personal Loan | Loan | 11.5 | False |

## ACCOUNT_PROFILES

100 rows. Account details (1:1 with accounts). opening_balance is the balance on 2024-01-01; current_balance = opening_balance + Closed credits (type A) − Closed debits (B) − Closed fees (C). Open and Pending transactions are not yet posted.

First 5 rows:

| account_id | product_id | opened_date | account_status | currency_code | opening_balance | current_balance | overdraft_limit |
|---|---|---|---|---|---|---|---|
| 1 | 1 | 2018-12-09 | Active | USD | 8216.54 | 12958.72 | 0.0 |
| 2 | 1 | 2021-02-06 | Active | USD | 7137.78 | 15152.83 | 0.0 |
| 3 | 4 | 2022-06-30 | Active | USD | 1676.28 | 3151.12 | 0.0 |
| 4 | 1 | 2014-03-20 | Active | USD | 3530.68 | 12077.14 | 0.0 |
| 5 | 2 | 2017-08-09 | Active | USD | 1477.48 | 1477.48 | 500.0 |

## ACCOUNT_HOLDERS

120 rows. Who holds each account. The Primary holder is the accounts.customer_id; about a quarter of checking accounts add a Joint holder. Ownership per account sums to 100.

First 5 rows:

| account_holder_id | account_id | customer_id | holder_role | ownership_percent |
|---|---|---|---|---|
| 1 | 1 | 1 | Primary | 100.0 |
| 2 | 2 | 2 | Primary | 100.0 |
| 3 | 3 | 3 | Primary | 100.0 |
| 4 | 4 | 4 | Primary | 50.0 |
| 5 | 5 | 5 | Primary | 100.0 |

## CARDS

114 rows. Debit cards for every checking account holder, plus credit cards for about 40% of checking customers. The card holder is always a holder of the linked account.

First 5 rows:

| card_id | account_id | customer_id | card_type | card_number_masked | credit_limit | issued_date | expiry_date | card_status |
|---|---|---|---|---|---|---|---|---|
| 1 | 1 | 1 | Debit | **** **** **** 7773 | None | 2023-05-27 | 2027-05-27 | Active |
| 2 | 1 | 1 | Credit | **** **** **** 5713 | 7500.0 | 2023-08-11 | 2028-08-11 | Active |
| 3 | 2 | 2 | Debit | **** **** **** 6048 | None | 2023-03-17 | 2027-03-17 | Active |
| 4 | 2 | 2 | Credit | **** **** **** 7272 | 15000.0 | 2020-08-16 | 2025-08-16 | Active |
| 5 | 4 | 4 | Debit | **** **** **** 2671 | None | 2023-04-07 | 2027-04-07 | Active |

## MERCHANTS

60 rows. Card merchants with a four-digit merchant category code.

First 5 rows:

| merchant_id | merchant_name | merchant_category | category_code | city |
|---|---|---|---|---|
| 1 | Cedar Grove Market | Grocery | 5411 | Tampa |
| 2 | Northstar Bistro | Restaurants | 5812 | Columbus |
| 3 | Riverbend Fuel Stop | Fuel | 5541 | Atlanta |
| 4 | Summit Ridge Air | Travel | 4511 | Charlotte |
| 5 | Oak Harbor Online | Online Retail | 5942 | Phoenix |

## CARD_TRANSACTIONS

1236 rows. Card authorisations in 2024 on Active cards. Only Approved rows are spend; fraud flags appear on approved rows only.

First 5 rows:

| card_transaction_id | card_id | merchant_id | transaction_at | amount | authorization_status | is_fraud_flagged |
|---|---|---|---|---|---|---|
| 1 | 60 | 25 | 2024-01-01T00:42:03 | 145.35 | Approved | False |
| 2 | 60 | 21 | 2024-01-01T05:22:41 | 47.89 | Approved | False |
| 3 | 99 | 26 | 2024-01-01T17:15:32 | 15.38 | Approved | False |
| 4 | 84 | 4 | 2024-01-01T17:44:27 | 438.34 | Approved | False |
| 5 | 65 | 40 | 2024-01-01T23:21:45 | 69.97 | Approved | False |

## LOAN_TERMS

100 rows. Loan terms (1:1 with loans). Product by principal: under 30,000 personal, under 90,000 auto, else mortgage. monthly_payment is the standard amortised payment.

First 5 rows:

| loan_id | product_id | origination_date | term_months | monthly_payment | maturity_date | loan_status |
|---|---|---|---|---|---|---|
| 1 | 7 | 2023-04-18 | 360 | 1004.9 | 2053-04-18 | Active |
| 2 | 7 | 2022-03-04 | 180 | 1657.77 | 2037-03-04 | Active |
| 3 | 6 | 2022-02-18 | 60 | 1083.77 | 2027-02-18 | Active |
| 4 | 7 | 2018-04-17 | 360 | 1222.73 | 2048-04-17 | Active |
| 5 | 7 | 2023-08-12 | 180 | 1570.55 | 2038-08-12 | Active |

## LOAN_PAYMENTS

1133 rows. Monthly 2024 instalments. Late = paid more than a few days after due_date; Missed = not paid.

First 5 rows:

| loan_payment_id | loan_id | due_date | amount_due | paid_date | amount_paid | payment_status |
|---|---|---|---|---|---|---|
| 1 | 1 | 2024-01-18 | 1004.9 | 2024-01-16 | 1004.9 | OnTime |
| 2 | 1 | 2024-02-18 | 1004.9 | None | 0.0 | Missed |
| 3 | 1 | 2024-03-18 | 1004.9 | 2024-04-13 | 1004.9 | Late |
| 4 | 1 | 2024-04-18 | 1004.9 | 2024-04-16 | 1004.9 | OnTime |
| 5 | 1 | 2024-05-18 | 1004.9 | 2024-05-16 | 1004.9 | OnTime |

## LOAN_COLLATERAL

95 rows. Collateral for secured loans (auto and mortgage). Personal loans have none. Loan-to-value = principal / appraised_value.

First 5 rows:

| collateral_id | loan_id | collateral_type | description | appraised_value | appraisal_date |
|---|---|---|---|---|---|
| 1 | 1 | Property | Single-family home | 188547.27 | 2023-03-27 |
| 2 | 2 | Property | Single-family home | 267674.14 | 2022-02-02 |
| 3 | 3 | Vehicle | Passenger vehicle | 71561.14 | 2022-02-06 |
| 4 | 4 | Property | Single-family home | 296122.18 | 2018-04-05 |
| 5 | 5 | Property | Single-family home | 349457.92 | 2023-08-05 |

## TRANSACTION_STATUS_HISTORY

672 rows. Workflow history of transactions: Pending → Open → Closed. The latest row per transaction matches its current status. Closed means posted to the balance.

First 5 rows:

| status_history_id | transaction_id | from_status | to_status | changed_at |
|---|---|---|---|---|
| 1 | 1 | None | Pending | 2024-01-01T12:47:02 |
| 2 | 1 | Pending | Open | 2024-01-01T23:46:02 |
| 3 | 1 | Open | Closed | 2024-01-03T03:45:02 |
| 4 | 2 | None | Pending | 2024-01-02T09:51:30 |
| 5 | 2 | Pending | Open | 2024-01-03T10:40:30 |
