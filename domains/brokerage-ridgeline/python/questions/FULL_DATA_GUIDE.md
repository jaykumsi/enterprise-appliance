# Full practice data — ridgeline_full.py

[All topics](README.md)

The full Ridgeline Securities source system: the same 18 tables and rows as the SQL Server scripts and the lakehouse files, as Python lists of dicts. Copy [ridgeline_full.py](ridgeline_full.py) next to your answer file and use `from ridgeline_full import *`. Columns are snake_case; money is float, flags are bool, dates and timestamps are ISO strings (`datetime.fromisoformat` reads them) and missing values are `None`.

**18 tables, 21,914 rows.**

## How the tables join

Each line is child.column -> parent.column (many children to one parent).

```text
BROKERAGE_ACCOUNTS.client_id -> CLIENTS.client_id
TRADE_ORDERS.account_id -> BROKERAGE_ACCOUNTS.account_id
TRADE_ORDERS.parent_order_id -> TRADE_ORDERS.order_id
TRADE_ORDERS.security_id -> SECURITIES.security_id
EXECUTIONS.order_id -> TRADE_ORDERS.order_id
CLIENT_PROFILES.client_id -> CLIENTS.client_id
CLIENT_ADDRESSES.client_id -> CLIENTS.client_id
ACCOUNT_ADVISORS.account_id -> BROKERAGE_ACCOUNTS.account_id
ACCOUNT_ADVISORS.advisor_id -> ADVISORS.advisor_id
ACCOUNT_DETAILS.account_id -> BROKERAGE_ACCOUNTS.account_id
SECURITY_DETAILS.security_id -> SECURITIES.security_id
DAILY_PRICES.security_id -> SECURITIES.security_id
COMMISSIONS.execution_id -> EXECUTIONS.execution_id
POSITIONS.account_id -> BROKERAGE_ACCOUNTS.account_id
POSITIONS.security_id -> SECURITIES.security_id
DIVIDENDS.security_id -> SECURITIES.security_id
CASH_TRANSACTIONS.account_id -> BROKERAGE_ACCOUNTS.account_id
CASH_TRANSACTIONS.security_id -> SECURITIES.security_id
ACCOUNT_BENEFICIARIES.account_id -> BROKERAGE_ACCOUNTS.account_id
TRADE_ORDER_STATUS_HISTORY.order_id -> TRADE_ORDERS.order_id
```

| Table | Rows | What one row is |
|---|---:|---|
| [CLIENTS](#clients) | 100 | Synthetic individual brokerage clients; each can hold multiple accounts. |
| [SECURITIES](#securities) | 50 | Fictitious stock and ETF instruments with unique symbols. |
| [BROKERAGE_ACCOUNTS](#brokerage_accounts) | 100 | Each brokerage account belongs to one client; Region is the servicing region. |
| [TRADE_ORDERS](#trade_orders) | 240 | The main business event. The optional parent ID links an event to a related earlier event. |
| [EXECUTIONS](#executions) | 304 | Individual partial fills. Total fills must not exceed the requested order quantity; this cross-row rule is validated by reconciliation. |
| [CLIENT_PROFILES](#client_profiles) | 100 | Suitability profile (1:1 with clients). client_since = the earliest account opened_date. |
| [CLIENT_ADDRESSES](#client_addresses) | 134 | Postal addresses. Each client has exactly one primary address (Home); about 30% also have a Mailing address. |
| [ADVISORS](#advisors) | 20 | Financial advisors, five per region. |
| [ACCOUNT_ADVISORS](#account_advisors) | 117 | Advisor assignment history (type-2 style). The current advisor has end_date NULL; about 15% of accounts changed advisor on 2024-07-01. Advisors serve their own region. |
| [ACCOUNT_DETAILS](#account_details) | 100 | Account details (1:1). Retirement accounts are tax-deferred and never margin-enabled. |
| [SECURITY_DETAILS](#security_details) | 50 | Sector and listing details (1:1 with securities). Only ETFs have an expense ratio. RDX is a fictional exchange. |
| [DAILY_PRICES](#daily_prices) | 18300 | Daily OHLC prices for every calendar day of 2024 (this fictional market trades daily). Every execution price lies between that day's low_price and high_price. |
| [COMMISSIONS](#commissions) | 304 | Charges per execution: ETFs trade commission-free; stocks pay 0.05% of notional with a 1.00 minimum. Execution prices exclude these charges. |
| [POSITIONS](#positions) | 225 | Holdings on 2024-12-31. quantity = sum of executed quantity per account and security (all orders are buys); average_cost = the quantity-weighted execution price; market_value = quantity × the 2024-12-31 close. |
| [DIVIDENDS](#dividends) | 48 | Quarterly cash dividends declared by dividend-paying stocks. |
| [CASH_TRANSACTIONS](#cash_transactions) | 1004 | Cash movements. Accounts are funded before their first trade. Dividend amount = shares held before the ex_date × amount_per_share, paid on pay_date. Amounts are unsigned: deposits and dividends add cash, fees remove it. |
| [ACCOUNT_BENEFICIARIES](#account_beneficiaries) | 46 | Beneficiaries of retirement accounts. Shares per account sum to 100. |
| [TRADE_ORDER_STATUS_HISTORY](#trade_order_status_history) | 672 | Workflow history of trade orders: Pending → Open → Closed. The latest row per trade order matches its current status. This is the administrative workflow; derive fill status from executed quantities. |

## CLIENTS

100 rows. Synthetic individual brokerage clients; each can hold multiple accounts.

First 5 rows:

| client_id | client_name | client_reference | email |
|---|---|---|---|
| 1 | Olivia Bennett | CL-000001 | olivia.bennett@example.com |
| 2 | Liam Shah | CL-000002 | liam.shah@example.com |
| 3 | Emma Hughes | CL-000003 | emma.hughes@example.com |
| 4 | Noah Turner | CL-000004 | noah.turner@example.com |
| 5 | Amelia Kim | CL-000005 | amelia.kim@example.com |

## SECURITIES

50 rows. Fictitious stock and ETF instruments with unique symbols.

First 5 rows:

| security_id | security_name | symbol | asset_class |
|---|---|---|---|
| 1 | Cedar Grove Industries | SIM001 | Stock |
| 2 | Northstar Industries | SIM002 | Stock |
| 3 | Riverbend Industries | SIM003 | Stock |
| 4 | Summit Ridge Industries | SIM004 | Stock |
| 5 | Oak Harbor Industries | SIM005 | Stock |

## BROKERAGE_ACCOUNTS

100 rows. Each brokerage account belongs to one client; Region is the servicing region.

First 5 rows:

| account_id | account_name | account_number | region | client_id |
|---|---|---|---|---|
| 1 | Olivia Bennett - Individual | 82010000000001 | North | 1 |
| 2 | Liam Shah - Individual | 82010000000002 | South | 2 |
| 3 | Emma Hughes - Retirement | 82010000000003 | West | 3 |
| 4 | Noah Turner - Individual | 82010000000004 | East | 4 |
| 5 | Amelia Kim - Individual | 82010000000005 | South | 5 |

## TRADE_ORDERS

240 rows. The main business event. The optional parent ID links an event to a related earlier event.

First 5 rows:

| order_id | account_id | order_reference | routing_category | workflow_status | estimated_value | requested_quantity | order_date | submitted_at | recorded_at | note | backup_note | parent_order_id | security_id | side |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | BRO-20240101-00001 | B | Closed | 2345.7 | 10 | 2024-01-01 | 2024-01-01T08:49:34 | 2024-01-01T08:50:16+00:00 | Buy allocation; execution prices exclude fees | None | None | 35 | Buy |
| 2 | 48 | BRO-20240102-00002 | C | Closed | 2079.0 | 50 | 2024-01-02 | 2024-01-02T12:45:27 | 2024-01-02T12:46:23+00:00 | Buy allocation; execution prices exclude fees | None | None | 29 | Buy |
| 3 | 40 | BRO-20240104-00003 | A | Closed | 2210.2 | 20 | 2024-01-04 | 2024-01-04T13:09:12 | 2024-01-04T13:09:34+00:00 | Buy allocation; execution prices exclude fees | None | None | 6 | Buy |
| 4 | 10 | BRO-20240105-00004 | B | Closed | 13653.0 | 100 | 2024-01-05 | 2024-01-05T08:49:08 | 2024-01-05T08:50:38+00:00 | Buy allocation; execution prices exclude fees | None | None | 46 | Buy |
| 5 | 88 | BRO-20240107-00005 | A | Closed | 32416.0 | 200 | 2024-01-07 | 2024-01-07T15:08:01 | 2024-01-07T15:09:00+00:00 | Buy allocation; execution prices exclude fees | None | None | 30 | Buy |

## EXECUTIONS

304 rows. Individual partial fills. Total fills must not exceed the requested order quantity; this cross-row rule is validated by reconciliation.

First 5 rows:

| execution_id | order_id | execution_reference | executed_quantity | execution_price | executed_at |
|---|---|---|---|---|---|
| 1 | 1 | EX-000001-1 | 10.0 | 234.57 | 2024-01-01T08:51:09 |
| 2 | 2 | EX-000002-1 | 50.0 | 41.58 | 2024-01-02T12:47:02 |
| 3 | 3 | EX-000003-1 | 10.0 | 110.51 | 2024-01-04T13:10:47 |
| 4 | 3 | EX-000003-2 | 10.0 | 110.51 | 2024-01-04T13:11:17 |
| 5 | 4 | EX-000004-1 | 100.0 | 136.53 | 2024-01-05T08:50:43 |

## CLIENT_PROFILES

100 rows. Suitability profile (1:1 with clients). client_since = the earliest account opened_date.

First 5 rows:

| client_id | date_of_birth | phone | tax_id_masked | kyc_status | risk_tolerance | investment_objective | annual_income_band | client_since |
|---|---|---|---|---|---|---|---|---|
| 1 | 1999-06-12 | +1-555-6214 | ***-**-3099 | Verified | Moderate | Retirement | 50k-100k | 2015-04-03 |
| 2 | 1986-07-07 | +1-555-9446 | ***-**-7740 | Verified | Conservative | Income | Over 250k | 2022-01-28 |
| 3 | 1957-11-03 | +1-555-6287 | ***-**-4413 | Verified | Aggressive | Income | 50k-100k | 2012-08-09 |
| 4 | 2001-01-12 | +1-555-3256 | ***-**-4981 | Verified | Moderate | Retirement | Under 50k | 2021-02-07 |
| 5 | 1968-05-26 | +1-555-7120 | ***-**-6141 | Verified | Aggressive | Balanced | Under 50k | 2017-08-28 |

## CLIENT_ADDRESSES

134 rows. Postal addresses. Each client has exactly one primary address (Home); about 30% also have a Mailing address.

First 5 rows:

| address_id | client_id | address_type | line1 | line2 | city | state | postal_code | country_code | is_primary |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | Home | 6606 Washington St | None | Columbus | OH | 43269 | US | True |
| 2 | 1 | Mailing | 3148 Elm Way | None | Richmond | VA | 23288 | US | False |
| 3 | 2 | Home | 245 Pine Ln | Apt 12 | Dallas | TX | 75269 | US | True |
| 4 | 3 | Home | 1668 Franklin Rd | None | Seattle | WA | 98105 | US | True |
| 5 | 3 | Mailing | 3744 Meadow Ln | None | Seattle | WA | 98101 | US | False |

## ADVISORS

20 rows. Financial advisors, five per region.

First 5 rows:

| advisor_id | first_name | last_name | region | license_number | hire_date |
|---|---|---|---|---|---|
| 1 | David | Shah | North | CRD5001371 | 2006-02-24 |
| 2 | Amelia | Kim | South | CRD5002742 | 2014-03-13 |
| 3 | Ella | Reed | West | CRD5004113 | 2013-07-26 |
| 4 | Chloe | Singh | East | CRD5005484 | 2009-08-28 |
| 5 | Amelia | Martinez | North | CRD5006855 | 2012-11-11 |

## ACCOUNT_ADVISORS

117 rows. Advisor assignment history (type-2 style). The current advisor has end_date NULL; about 15% of accounts changed advisor on 2024-07-01. Advisors serve their own region.

First 5 rows:

| account_advisor_id | account_id | advisor_id | start_date | end_date |
|---|---|---|---|---|
| 1 | 1 | 1 | 2015-04-03 | None |
| 2 | 2 | 6 | 2022-01-28 | None |
| 3 | 3 | 19 | 2012-08-09 | 2024-06-30 |
| 4 | 3 | 11 | 2024-07-01 | None |
| 5 | 4 | 12 | 2021-02-07 | 2024-06-30 |

## ACCOUNT_DETAILS

100 rows. Account details (1:1). Retirement accounts are tax-deferred and never margin-enabled.

First 5 rows:

| account_id | account_type | opened_date | account_status | margin_enabled | tax_treatment |
|---|---|---|---|---|---|
| 1 | Individual | 2015-04-03 | Active | False | Taxable |
| 2 | Individual | 2022-01-28 | Active | False | Taxable |
| 3 | Retirement | 2012-08-09 | Active | False | TaxDeferred |
| 4 | Individual | 2021-02-07 | Active | False | Taxable |
| 5 | Individual | 2017-08-28 | Active | False | Taxable |

## SECURITY_DETAILS

50 rows. Sector and listing details (1:1 with securities). Only ETFs have an expense ratio. RDX is a fictional exchange.

First 5 rows:

| security_id | sector | exchange_code | currency_code | listing_date | expense_ratio_percent |
|---|---|---|---|---|---|
| 1 | Industrials | RDX | USD | 1992-11-13 | None |
| 2 | Technology | RDX | USD | 2010-04-15 | None |
| 3 | Healthcare | RDX | USD | 2004-02-07 | None |
| 4 | Materials | RDX | USD | 2010-09-25 | None |
| 5 | Energy | RDX | USD | 1998-10-20 | None |

## DAILY_PRICES

18300 rows. Daily OHLC prices for every calendar day of 2024 (this fictional market trades daily). Every execution price lies between that day's low_price and high_price.

First 5 rows:

| price_id | security_id | price_date | open_price | high_price | low_price | close_price | volume |
|---|---|---|---|---|---|---|---|
| 1 | 1 | 2024-01-01 | 42.1979 | 42.3872 | 42.0215 | 42.0629 | 392997 |
| 2 | 1 | 2024-01-02 | 42.4036 | 42.8766 | 41.9854 | 42.5571 | 227762 |
| 3 | 1 | 2024-01-03 | 42.2542 | 42.2834 | 42.0071 | 42.1976 | 106979 |
| 4 | 1 | 2024-01-04 | 41.9245 | 42.4001 | 41.4255 | 42.1422 | 51025 |
| 5 | 1 | 2024-01-05 | 42.669 | 42.8008 | 42.3808 | 42.5602 | 515623 |

## COMMISSIONS

304 rows. Charges per execution: ETFs trade commission-free; stocks pay 0.05% of notional with a 1.00 minimum. Execution prices exclude these charges.

First 5 rows:

| commission_id | execution_id | commission_amount | regulatory_fee |
|---|---|---|---|
| 1 | 1 | 0.0 | 0.07 |
| 2 | 2 | 0.0 | 0.06 |
| 3 | 3 | 1.0 | 0.03 |
| 4 | 4 | 1.0 | 0.03 |
| 5 | 5 | 0.0 | 0.38 |

## POSITIONS

225 rows. Holdings on 2024-12-31. quantity = sum of executed quantity per account and security (all orders are buys); average_cost = the quantity-weighted execution price; market_value = quantity × the 2024-12-31 close.

First 5 rows:

| position_id | account_id | security_id | as_of_date | quantity | average_cost | market_value |
|---|---|---|---|---|---|---|
| 1 | 1 | 35 | 2024-12-31 | 10.0 | 234.57 | 2372.28 |
| 2 | 1 | 39 | 2024-12-31 | 20.0 | 236.45 | 4701.13 |
| 3 | 2 | 4 | 2024-12-31 | 25.0 | 98.89 | 2527.83 |
| 4 | 2 | 22 | 2024-12-31 | 20.0 | 57.46 | 1133.53 |
| 5 | 2 | 45 | 2024-12-31 | 5.0 | 44.29 | 214.3 |

## DIVIDENDS

48 rows. Quarterly cash dividends declared by dividend-paying stocks.

First 5 rows:

| dividend_id | security_id | ex_date | pay_date | amount_per_share |
|---|---|---|---|---|
| 1 | 3 | 2024-02-17 | 2024-03-02 | 0.3168 |
| 2 | 3 | 2024-05-14 | 2024-05-28 | 0.2885 |
| 3 | 3 | 2024-08-18 | 2024-09-01 | 0.3004 |
| 4 | 3 | 2024-11-06 | 2024-11-20 | 0.2825 |
| 5 | 6 | 2024-02-12 | 2024-02-26 | 0.8707 |

## CASH_TRANSACTIONS

1004 rows. Cash movements. Accounts are funded before their first trade. Dividend amount = shares held before the ex_date × amount_per_share, paid on pay_date. Amounts are unsigned: deposits and dividends add cash, fees remove it.

First 5 rows:

| cash_transaction_id | account_id | transaction_date | transaction_type | amount | description | security_id |
|---|---|---|---|---|---|---|
| 1 | 10 | 2023-12-16 | Deposit | 21806.75 | Funding deposit | None |
| 2 | 40 | 2023-12-18 | Deposit | 8018.58 | Funding deposit | None |
| 3 | 1 | 2023-12-23 | Deposit | 9159.81 | Funding deposit | None |
| 4 | 48 | 2023-12-25 | Deposit | 69463.48 | Funding deposit | None |
| 5 | 31 | 2023-12-28 | Deposit | 23085.0 | Funding deposit | None |

## ACCOUNT_BENEFICIARIES

46 rows. Beneficiaries of retirement accounts. Shares per account sum to 100.

First 5 rows:

| beneficiary_id | account_id | full_name | relationship | share_percent |
|---|---|---|---|---|
| 1 | 3 | Olivia Ahmed | Sibling | 100.0 |
| 2 | 6 | Scarlett Foster | Child | 60.0 |
| 3 | 6 | Elijah Parker | Parent | 40.0 |
| 4 | 9 | Isabella Bennett | Parent | 100.0 |
| 5 | 12 | Sofia Ahmed | Spouse | 100.0 |

## TRADE_ORDER_STATUS_HISTORY

672 rows. Workflow history of trade orders: Pending → Open → Closed. The latest row per trade order matches its current status. This is the administrative workflow; derive fill status from executed quantities.

First 5 rows:

| status_history_id | order_id | from_status | to_status | changed_at |
|---|---|---|---|---|
| 1 | 1 | None | Pending | 2024-01-01T08:49:34 |
| 2 | 1 | Pending | Open | 2024-01-02T13:13:34 |
| 3 | 1 | Open | Closed | 2024-01-03T09:56:34 |
| 4 | 2 | None | Pending | 2024-01-02T12:45:27 |
| 5 | 2 | Pending | Open | 2024-01-02T13:54:27 |
