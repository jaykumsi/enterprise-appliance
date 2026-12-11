# Ridgeline Securities: full source system

[Domain guide](../../domain.html) · [Full data dictionary](../../lakehouse/README.md) · [Course table definitions](DOMAIN_GUIDE.md) · [All assignments](README.md)

These questions use the whole Ridgeline source system, not only the five course tables: client suitability profiles and addresses, advisors and the history of who advised each account, account and security details, a full year of daily prices, commissions and regulatory fees on every fill, year-end positions, dividends, cash movements, retirement-account beneficiaries and the order status history. They are the questions a brokerage data team answers every week: fills against orders, weighted average prices, positions that must reconcile to executions, market value, dividends owed, advisor books and data-quality checks. Read the [full data dictionary](../../lakehouse/README.md) first: it states the business rules (for example, how commissions and dividends are computed) that the questions rely on.

**Setup.** Run [`sql/full/schema_solution.sql`](../full/schema_solution.sql) and then [`sql/full/data_setup.sql`](../full/data_setup.sql) in an empty practice database. That creates all 18 tables of the `brokerage` schema with 21,914 rows. The course tables have the same rows as `sql/data_setup.sql`, so your other assignments still work on it.

Tables added around the course tables: `ClientProfiles`, `ClientAddresses`, `Advisors`, `AccountAdvisors`, `AccountDetails`, `SecurityDetails`, `DailyPrices`, `Commissions`, `Positions`, `Dividends`, `CashTransactions`, `AccountBeneficiaries`, `TradeOrderStatusHistory`.

**50 questions:** 15 Beginner, 15 Intermediate, 15 Advanced, 5 Expert. Beginner uses one idea, Intermediate combines tables, Advanced needs several steps and care with grain and NULLs, and Expert questions are small projects with the expected result stated, so you can check your own answer.

## Beginner

### BROKERAGE-FULL-B01: Securities by asset class and sector

*Reference data*

Count the securities per `AssetClass` and `Sector` (from `SecurityDetails`). Order by asset class and count (largest first).

### BROKERAGE-FULL-B02: ETF expense ratios

*Reference data*

Only ETFs have an expense ratio. List the ETFs with `Symbol`, `SecurityName`, `Sector` and `ExpenseRatioPercent`, cheapest first.

### BROKERAGE-FULL-B03: Suitability mix

*Client profiles*

Count clients per `RiskTolerance` and `InvestmentObjective`.

### BROKERAGE-FULL-B04: Primary address of every client

*Addresses*

Show each client's primary address: `ClientName`, `City`, `State`, `PostalCode`, ordered by name.

### BROKERAGE-FULL-B05: Account types

*Accounts*

Per `AccountType` and `TaxTreatment`, the number of accounts and how many are margin-enabled.

### BROKERAGE-FULL-B06: Advisors per region

*Advisors*

List the advisors per `Region` with their full name and hire date, longest-serving first within a region.

### BROKERAGE-FULL-B07: Orders by routing and status

*Orders*

`RoutingCategory` A = market, B = limit, C = scheduled. Count orders per category and `WorkflowStatus` with the total `EstimatedValue`.

### BROKERAGE-FULL-B08: Fills per month

*Executions*

Per month of 2024, the number of executions, the shares executed and the notional (`ExecutedQuantity * ExecutionPrice`, two decimals).

### BROKERAGE-FULL-B09: Charges by asset class

*Commissions*

Join `Commissions` to the execution's security: per `AssetClass`, the fills, total commission and total regulatory fee.

### BROKERAGE-FULL-B10: Year-end closing prices

*Prices*

Show the 2024-12-31 `ClosePrice` of every security: `Symbol` and `ClosePrice`, highest first.

### BROKERAGE-FULL-B11: Biggest positions

*Positions*

List the ten largest positions by `MarketValue`: account number, symbol, quantity, average cost and market value.

### BROKERAGE-FULL-B12: Dividend calendar

*Dividends*

Per dividend-paying security, the number of dividends in 2024 and the total amount per share (four decimals). Order by total, largest first.

### BROKERAGE-FULL-B13: Cash movements by type

*Cash*

Per `TransactionType` in `CashTransactions`, the number of movements and the total amount.

### BROKERAGE-FULL-B14: Beneficiaries by relationship

*Beneficiaries*

Count the beneficiaries per `Relationship` and the number of distinct accounts they cover.

### BROKERAGE-FULL-B15: Order workflow steps

*Status history*

Count the rows of `TradeOrderStatusHistory` per `FromStatus` -> `ToStatus` (NULL `FromStatus` is the first step).

## Intermediate

### BROKERAGE-FULL-I01: Fill status from executions

*Executions*

Derive each order's fill status from its executions: `Filled` (executed = requested), `Partial` (some) or `Unfilled` (none). Count orders per `WorkflowStatus` and fill status.

### BROKERAGE-FULL-I02: Volume-weighted average price per order

*Executions*

For orders with more than one fill, return the number of fills, the requested and executed quantity, the quantity still open and the VWAP `SUM(qty * price) / SUM(qty)` (four decimals). Show the ten orders with the most quantity still open, then by reference.

### BROKERAGE-FULL-I03: Current advisor of every account

*Advisors*

The current advisor assignment has `EndDate` NULL. Per advisor, count the accounts they currently serve; include advisors with none.

### BROKERAGE-FULL-I04: Advisor changes

*Advisors*

List the accounts that changed advisor: account number, old advisor, new advisor and the change date (the new assignment's `StartDate`).

### BROKERAGE-FULL-I05: Advisors serve their own region

*Advisors*

Check the rule that advisors serve accounts in their own region: count the assignments where `Advisors.Region` differs from `BrokerageAccounts.Region`, out of all assignments.

### BROKERAGE-FULL-I06: Monthly returns

*Prices*

For each security, the 2024 return in percent from the first to the last close of the year (two decimals). Show the five best and use `FIRST_VALUE` / `LAST_VALUE` or two lookups.

### BROKERAGE-FULL-I07: Fills inside the day range

*Prices*

Every execution price must lie between that day's `LowPrice` and `HighPrice`. Join each fill to the price row of its security and date, and count the fills checked and those outside the range.

### BROKERAGE-FULL-I08: Advisory fees per account type

*Cash*

Per `AccountType`, the accounts charged advisory fees, the number of fee movements and the total fees.

### BROKERAGE-FULL-I09: Beneficiary shares per account

*Beneficiaries*

Rule: retirement accounts list beneficiaries whose shares sum to 100. Return per account type the accounts, the accounts with beneficiaries and the accounts whose shares do not sum to 100.

### BROKERAGE-FULL-I10: Age bands on 2024-12-31

*Client profiles*

Count clients per age band on 2024-12-31 (`18-34`, `35-49`, `50-64`, `65+`) using the exact age.

### BROKERAGE-FULL-I11: Latest status matches the order

*Status history*

For each order compare the latest history row's `ToStatus` with `TradeOrders.WorkflowStatus`. Return the orders checked and the mismatches.

### BROKERAGE-FULL-I12: Mail sent to another state

*Addresses*

Clients whose Mailing address is in a different state from their Home address: name, home state and mailing state.

### BROKERAGE-FULL-I13: Holdings by sector

*Positions*

Year-end market value per `Sector`, with the number of positions and the share of the total market value in percent (one decimal). Largest first.

### BROKERAGE-FULL-I14: Clients without holdings

*Positions*

Which clients hold nothing at year-end? Use a LEFT JOIN from `Clients` through their accounts to `Positions`; return the count per `RiskTolerance` of clients with and without positions.

### BROKERAGE-FULL-I15: Dividend income per client

*Dividends*

Total Dividend cash per client in 2024 (via the account), the number of dividend payments and the number of securities that paid. Show the ten largest.

## Advanced

### BROKERAGE-FULL-A01: Fills never exceed the order

*Reconciliation*

Cross-row rule: the total executed quantity of an order must not exceed `RequestedQuantity`, and Closed orders must be fully filled. Return the orders checked, the overfills and the Closed orders that are not fully filled.

### BROKERAGE-FULL-A02: Positions reconcile to executions

*Reconciliation*

Rebuild every position from the executions: quantity = sum of executed quantity per account and security, average cost = quantity-weighted price. Compare with `Positions` and return the positions checked, quantity mismatches and average-cost differences above one cent.

### BROKERAGE-FULL-A03: Market value at the year-end close

*Reconciliation*

Rule: `MarketValue = Quantity * ClosePrice on 2024-12-31`. Return the positions checked and the largest absolute difference (two decimals).

### BROKERAGE-FULL-A04: Commission rule audit

*Commissions*

Rule: ETFs trade commission-free; stocks pay 0.05% of notional with a 1.00 minimum. Recompute the commission of every fill and return the fills checked and those that differ by more than one cent, per asset class.

### BROKERAGE-FULL-A05: Unrealized gain per account

*Positions*

Unrealized gain = market value minus cost (`Quantity * AverageCost`). Per account: positions, cost, market value, gain and gain in percent (two decimals). Show the five best and the five worst accounts.

### BROKERAGE-FULL-A06: Dividends owed versus paid

*Dividends*

Rule: dividend cash = shares held **before** the ex-date x `AmountPerShare`, paid on `PayDate`. Rebuild the shares held per account and security from fills executed before each ex-date, compute the amount owed, and compare it with the Dividend rows in `CashTransactions` (same account, security and pay date). Return the dividends owed, the cash rows matched and the differences above one cent.

### BROKERAGE-FULL-A07: Funded before the first trade

*Cash*

Rule: an account is funded (first Deposit) before its first execution. Per account with fills, compare the first deposit date with the first fill date and return the accounts checked and the violations.

### BROKERAGE-FULL-A08: Cash balance per account

*Cash*

Cash balance = deposits + dividends - advisory fees - the cost of fills (notional + commission + regulatory fee). Per account return each part and the balance; show the ten lowest balances.

### BROKERAGE-FULL-A09: Moving average and volatility

*Prices*

For the security with the highest 2024 volume, compute the 20-day moving average of `ClosePrice` with a window function and return the last ten days of December with the close, the moving average (four decimals) and the day-over-day change in percent (two decimals, `LAG`).

### BROKERAGE-FULL-A10: Advisor book as of a date

*Advisors*

Type-2 history: the advisor of an account on a date is the row with `StartDate <= date` and (`EndDate` NULL or `>= date`). Per advisor, count the accounts they served on 2024-03-31 and on 2024-12-31.

### BROKERAGE-FULL-A11: Submission to first fill

*Status history*

Minutes from an order's `SubmittedAt` to its first execution, per routing category: orders, average minutes (one decimal) and maximum.

### BROKERAGE-FULL-A12: Suitability exceptions

*Suitability*

Compliance flags Conservative clients holding stocks worth more than 50% of their portfolio. Per such client return the stock value, total value and stock share in percent (one decimal), highest first.

### BROKERAGE-FULL-A13: Data-quality sweep

*Data quality*

One query, one row per rule with its violations: one primary address per client; retirement accounts are tax-deferred and never margin-enabled; one current advisor per account; only ETFs have an expense ratio; `ClientSince` = the earliest account `OpenedDate`; beneficiaries only on retirement accounts.

### BROKERAGE-FULL-A14: Largest daily moves

*Prices*

Across all securities, find the ten largest day-over-day close moves in absolute percent (`LAG` per security): symbol, date, previous close, close and the change in percent (two decimals).

### BROKERAGE-FULL-A15: Concentration risk

*Positions*

Flag accounts where one position is more than 40% of the account's market value. Use a window `SUM` over the account; return account number, symbol, the position value, the account value and the share in percent (one decimal), largest share first.

## Expert

### BROKERAGE-FULL-E01: An order fact view

*Reporting layer*

Create the view `brokerage.vw_OrderFact` with **one row per order**: `OrderID`, `OrderDate`,
`RoutingCategory`, `WorkflowStatus`, `AccountID`, `ClientID`, `Symbol`, `AssetClass`, `RequestedQuantity`,
`FilledQuantity`, `FillStatus` (Filled, Partial, Unfilled), `Vwap` (NULL when unfilled), `Notional`, `Commission`,
`RegulatoryFees` and `CurrentAdvisorID`. Then query it: per `AssetClass` and `FillStatus`, the orders, the notional
and the charges.

Acceptance checks: the view has exactly 240 rows; the query returns 6 rows, and the first one is: AssetClass = ETF, FillStatus = Filled, Orders = 101, Notional = 790533.75, Charges = 22.05, ViewRows = 240.

### BROKERAGE-FULL-E02: Advisor book of business

*Performance*

Per **current** advisor: clients, accounts, year-end market value, unrealized gain, advisory fees
collected in 2024 and the fee as a percent of market value (two decimals). Rank the advisors by market value within
their region (`RANK()`), and return every advisor.

Acceptance checks: 20 rows; the first is Region = East, RegionRank = 1, Advisor = Joseph Garcia, Clients = 4, Accounts = 4, MarketValue = 59115.42, Gain = 311.96, Fees = 578.38, FeePct = 0.98.

### BROKERAGE-FULL-E03: Account statement for December

*Reconciliation*

Produce a December 2024 statement line per account: cash flows in the month (deposits, dividends, fees),
trade cost of December fills (notional + charges), December fills count, and the year-end market value. Show only
accounts with any December activity, ordered by account number.

Acceptance checks: 100 rows; the first is AccountNumber = 82010000000001, Deposits = 0, Dividends = 0, Fees = 29.13, Fills = 0, TradeCost = 0, MarketValue = 7073.41.

### BROKERAGE-FULL-E04: Best execution report

*Performance*

For each filled order, compare the VWAP with that day's typical price `(High + Low + Close) / 3` of the
security. Per routing category, return the filled orders, the average slippage in basis points (one decimal:
`10000 * (Vwap - Typical) / Typical`), the share of orders filled **better** than the typical price (one decimal) and
the worst slippage (one decimal). Use the date of the first fill.

Acceptance checks: 3 rows; the first is RoutingCategory = A, FilledOrders = 124, AvgSlippageBps = -4.4, BetterPct = 52.4, WorstBps = 800.7.

### BROKERAGE-FULL-E05: Month-end portfolio value

*Positions*

Rebuild each client's holdings at **every month-end of 2024** from the fills executed on or before that
day, and value them at that day's close (`EOMONTH`). Return per month the clients holding anything, the total shares
and the total market value (two decimals). The December value must equal the sum of `Positions.MarketValue`.

Acceptance checks: 12 rows; the first is MonthEnd = 2024-01-31, Clients = 20, Shares = 1025, MarketValue = 162746.67.
