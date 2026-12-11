# Ridgeline Securities: full source system — instructor solutions

[Student questions](../questions/FULL_SYSTEM.md) · [Instructor index](README.md)

Every reference answer below was run against the full data (sql/full/), and the result shown is the real one: the row count and the first rows. Any answer with the same rows is correct; column names and row order only matter where the question asks for them.

## Beginner

### BROKERAGE-FULL-B01: Securities by asset class and sector

*Reference data*

Count the securities per `AssetClass` and `Sector` (from `SecurityDetails`). Order by asset class and count (largest first).

**Reference answer**

```sql
SELECT s.AssetClass, sd.Sector, COUNT(*) AS Securities
FROM brokerage.Securities s
JOIN brokerage.SecurityDetails sd ON sd.SecurityID = s.SecurityID
GROUP BY s.AssetClass, sd.Sector
ORDER BY s.AssetClass, Securities DESC, sd.Sector;
```

**Result on the full data:** 12 rows; the first 5:

| AssetClass | Sector | Securities |
|---|---|---|
| ETF | Bond | 8 |
| ETF | Broad Market | 7 |
| ETF | International | 6 |
| ETF | Dividend | 4 |
| Stock | Healthcare | 6 |

### BROKERAGE-FULL-B02: ETF expense ratios

*Reference data*

Only ETFs have an expense ratio. List the ETFs with `Symbol`, `SecurityName`, `Sector` and `ExpenseRatioPercent`, cheapest first.

**Reference answer**

```sql
SELECT s.Symbol, s.SecurityName, sd.Sector, sd.ExpenseRatioPercent
FROM brokerage.Securities s
JOIN brokerage.SecurityDetails sd ON sd.SecurityID = s.SecurityID
WHERE s.AssetClass = 'ETF'
ORDER BY sd.ExpenseRatioPercent, s.Symbol;
```

**Result on the full data:** 25 rows; the first 5:

| Symbol | SecurityName | Sector | ExpenseRatioPercent |
|---|---|---|---|
| SIM043 | Juniper Hill Diversified Equity ETF | International | 0.05 |
| SIM048 | Lakeview Diversified Equity ETF | International | 0.10 |
| SIM040 | Stonebridge Diversified Equity ETF | Dividend | 0.18 |
| SIM035 | Meadow Glen Diversified Equity ETF | Dividend | 0.19 |
| SIM046 | Redwood Diversified Equity ETF | Bond | 0.22 |

### BROKERAGE-FULL-B03: Suitability mix

*Client profiles*

Count clients per `RiskTolerance` and `InvestmentObjective`.

**Reference answer**

```sql
SELECT RiskTolerance, InvestmentObjective, COUNT(*) AS Clients
FROM brokerage.ClientProfiles
GROUP BY RiskTolerance, InvestmentObjective
ORDER BY RiskTolerance, InvestmentObjective;
```

**Result on the full data:** 12 rows; the first 5:

| RiskTolerance | InvestmentObjective | Clients |
|---|---|---|
| Aggressive | Balanced | 8 |
| Aggressive | Growth | 10 |
| Aggressive | Income | 5 |
| Aggressive | Retirement | 5 |
| Conservative | Balanced | 4 |

### BROKERAGE-FULL-B04: Primary address of every client

*Addresses*

Show each client's primary address: `ClientName`, `City`, `State`, `PostalCode`, ordered by name.

**Reference answer**

```sql
SELECT c.ClientName, a.City, a.State, a.PostalCode
FROM brokerage.Clients c
JOIN brokerage.ClientAddresses a ON a.ClientID = c.ClientID AND a.IsPrimary = 1
ORDER BY c.ClientName;
```

**Result on the full data:** 100 rows; the first 5:

| ClientName | City | State | PostalCode |
|---|---|---|---|
| Alexander Chen | Miami | FL | 33106 |
| Alexander Davis | Pittsburgh | PA | 15260 |
| Alexander Reed | Atlanta | GA | 30385 |
| Amelia Bennett | Atlanta | GA | 30377 |
| Amelia Hughes | Nashville | TN | 37262 |

### BROKERAGE-FULL-B05: Account types

*Accounts*

Per `AccountType` and `TaxTreatment`, the number of accounts and how many are margin-enabled.

**Reference answer**

```sql
SELECT AccountType, TaxTreatment, COUNT(*) AS Accounts,
       SUM(CASE WHEN MarginEnabled = 1 THEN 1 ELSE 0 END) AS MarginEnabled
FROM brokerage.AccountDetails
GROUP BY AccountType, TaxTreatment
ORDER BY AccountType;
```

**Result on the full data:** 2 rows:

| AccountType | TaxTreatment | Accounts | MarginEnabled |
|---|---|---|---|
| Individual | Taxable | 67 | 24 |
| Retirement | TaxDeferred | 33 | 0 |

### BROKERAGE-FULL-B06: Advisors per region

*Advisors*

List the advisors per `Region` with their full name and hire date, longest-serving first within a region.

**Reference answer**

```sql
SELECT Region, CONCAT(FirstName, ' ', LastName) AS Advisor, HireDate
FROM brokerage.Advisors
ORDER BY Region, HireDate;
```

**Result on the full data:** 20 rows; the first 5:

| Region | Advisor | HireDate |
|---|---|---|
| East | Chloe Singh | 2009-08-28 |
| East | Noah Ahmed | 2011-03-07 |
| East | Joseph Robinson | 2012-12-13 |
| East | Joseph Garcia | 2016-02-02 |
| East | Amelia Singh | 2018-12-06 |

### BROKERAGE-FULL-B07: Orders by routing and status

*Orders*

`RoutingCategory` A = market, B = limit, C = scheduled. Count orders per category and `WorkflowStatus` with the total `EstimatedValue`.

**Reference answer**

```sql
SELECT RoutingCategory, WorkflowStatus, COUNT(*) AS Orders, SUM(EstimatedValue) AS EstimatedValue
FROM brokerage.TradeOrders
GROUP BY RoutingCategory, WorkflowStatus
ORDER BY RoutingCategory, WorkflowStatus;
```

**Result on the full data:** 9 rows; the first 5:

| RoutingCategory | WorkflowStatus | Orders | EstimatedValue |
|---|---|---|---|
| A | Closed | 113 | 813925.70 |
| A | Open | 11 | 95305.35 |
| A | Pending | 7 | 73350.30 |
| B | Closed | 44 | 236924.95 |
| B | Open | 6 | 77685.05 |

### BROKERAGE-FULL-B08: Fills per month

*Executions*

Per month of 2024, the number of executions, the shares executed and the notional (`ExecutedQuantity * ExecutionPrice`, two decimals).

**Reference answer**

```sql
SELECT MONTH(ExecutedAt) AS Month, COUNT(*) AS Fills, SUM(ExecutedQuantity) AS Shares,
       CAST(SUM(ExecutedQuantity * ExecutionPrice) AS decimal(14,2)) AS Notional
FROM brokerage.Executions
GROUP BY MONTH(ExecutedAt)
ORDER BY Month;
```

**Result on the full data:** 12 rows; the first 5:

| Month | Fills | Shares | Notional |
|---|---|---|---|
| 1 | 28 | 1025 | 165257.05 |
| 2 | 25 | 915 | 107997.20 |
| 3 | 27 | 1370 | 132417.35 |
| 4 | 26 | 1125 | 94350 |
| 5 | 27 | 1480 | 127969.30 |

### BROKERAGE-FULL-B09: Charges by asset class

*Commissions*

Join `Commissions` to the execution's security: per `AssetClass`, the fills, total commission and total regulatory fee.

**Reference answer**

```sql
SELECT s.AssetClass, COUNT(*) AS Fills, SUM(c.CommissionAmount) AS Commission, SUM(c.RegulatoryFee) AS RegulatoryFees
FROM brokerage.Commissions c
JOIN brokerage.Executions e ON e.ExecutionID = c.ExecutionID
JOIN brokerage.TradeOrders o ON o.OrderID = e.OrderID
JOIN brokerage.Securities s ON s.SecurityID = o.SecurityID
GROUP BY s.AssetClass
ORDER BY s.AssetClass;
```

**Result on the full data:** 2 rows:

| AssetClass | Fills | Commission | RegulatoryFees |
|---|---|---|---|
| ETF | 152 | 0 | 24.26 |
| Stock | 152 | 364.56 | 17.99 |

### BROKERAGE-FULL-B10: Year-end closing prices

*Prices*

Show the 2024-12-31 `ClosePrice` of every security: `Symbol` and `ClosePrice`, highest first.

**Reference answer**

```sql
SELECT s.Symbol, p.ClosePrice
FROM brokerage.DailyPrices p
JOIN brokerage.Securities s ON s.SecurityID = p.SecurityID
WHERE p.PriceDate = '2024-12-31'
ORDER BY p.ClosePrice DESC, s.Symbol;
```

**Result on the full data:** 50 rows; the first 5:

| Symbol | ClosePrice |
|---|---|
| SIM037 | 250.5773 |
| SIM032 | 244.7700 |
| SIM023 | 239.8832 |
| SIM050 | 239.1266 |
| SIM035 | 237.2279 |

### BROKERAGE-FULL-B11: Biggest positions

*Positions*

List the ten largest positions by `MarketValue`: account number, symbol, quantity, average cost and market value.

**Reference answer**

```sql
SELECT a.AccountNumber, s.Symbol, p.Quantity, p.AverageCost, p.MarketValue
FROM brokerage.Positions p
JOIN brokerage.BrokerageAccounts a ON a.AccountID = p.AccountID
JOIN brokerage.Securities s ON s.SecurityID = p.SecurityID
ORDER BY p.MarketValue DESC
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY;
```

**Result on the full data:** 10 rows; the first 5:

| AccountNumber | Symbol | Quantity | AverageCost | MarketValue |
|---|---|---|---|---|
| 82010000000036 | SIM032 | 200 | 244.0700 | 48954 |
| 82010000000021 | SIM031 | 200 | 216.8100 | 43151.52 |
| 82010000000022 | SIM031 | 200 | 214.0800 | 43151.52 |
| 82010000000052 | SIM017 | 200 | 226.6400 | 42489.16 |
| 82010000000048 | SIM044 | 200 | 211.1700 | 40158.66 |

### BROKERAGE-FULL-B12: Dividend calendar

*Dividends*

Per dividend-paying security, the number of dividends in 2024 and the total amount per share (four decimals). Order by total, largest first.

**Reference answer**

```sql
SELECT s.Symbol, COUNT(*) AS Dividends, CAST(SUM(d.AmountPerShare) AS decimal(10,4)) AS AnnualPerShare
FROM brokerage.Dividends d
JOIN brokerage.Securities s ON s.SecurityID = d.SecurityID
GROUP BY s.Symbol
ORDER BY AnnualPerShare DESC;
```

**Result on the full data:** 12 rows; the first 5:

| Symbol | Dividends | AnnualPerShare |
|---|---|---|
| SIM014 | 4 | 4.8158 |
| SIM013 | 4 | 4.4621 |
| SIM015 | 4 | 4.3720 |
| SIM006 | 4 | 3.7190 |
| SIM010 | 4 | 3.6821 |

### BROKERAGE-FULL-B13: Cash movements by type

*Cash*

Per `TransactionType` in `CashTransactions`, the number of movements and the total amount.

**Reference answer**

```sql
SELECT TransactionType, COUNT(*) AS Movements, SUM(Amount) AS Amount
FROM brokerage.CashTransactions
GROUP BY TransactionType
ORDER BY TransactionType;
```

**Result on the full data:** 3 rows:

| TransactionType | Movements | Amount |
|---|---|---|
| AdvisoryFee | 400 | 14953.35 |
| Deposit | 481 | 2247288.87 |
| Dividend | 123 | 4207.48 |

### BROKERAGE-FULL-B14: Beneficiaries by relationship

*Beneficiaries*

Count the beneficiaries per `Relationship` and the number of distinct accounts they cover.

**Reference answer**

```sql
SELECT Relationship, COUNT(*) AS Beneficiaries, COUNT(DISTINCT AccountID) AS Accounts
FROM brokerage.AccountBeneficiaries
GROUP BY Relationship
ORDER BY Beneficiaries DESC;
```

**Result on the full data:** 4 rows:

| Relationship | Beneficiaries | Accounts |
|---|---|---|
| Sibling | 15 | 14 |
| Parent | 13 | 11 |
| Child | 10 | 10 |
| Spouse | 8 | 7 |

### BROKERAGE-FULL-B15: Order workflow steps

*Status history*

Count the rows of `TradeOrderStatusHistory` per `FromStatus` -> `ToStatus` (NULL `FromStatus` is the first step).

**Reference answer**

```sql
SELECT ISNULL(FromStatus, '(start)') AS FromStatus, ToStatus, COUNT(*) AS Changes
FROM brokerage.TradeOrderStatusHistory
GROUP BY FromStatus, ToStatus
ORDER BY Changes DESC;
```

**Result on the full data:** 3 rows:

| FromStatus | ToStatus | Changes |
|---|---|---|
| (start) | Pending | 240 |
| Pending | Open | 228 |
| Open | Closed | 204 |

## Intermediate

### BROKERAGE-FULL-I01: Fill status from executions

*Executions*

Derive each order's fill status from its executions: `Filled` (executed = requested), `Partial` (some) or `Unfilled` (none). Count orders per `WorkflowStatus` and fill status.

**Reference answer**

```sql
WITH f AS (
    SELECT o.OrderID, o.WorkflowStatus, o.RequestedQuantity, ISNULL(SUM(e.ExecutedQuantity), 0) AS Filled
    FROM brokerage.TradeOrders o
    LEFT JOIN brokerage.Executions e ON e.OrderID = o.OrderID
    GROUP BY o.OrderID, o.WorkflowStatus, o.RequestedQuantity
)
SELECT WorkflowStatus,
       CASE WHEN Filled = 0 THEN 'Unfilled' WHEN Filled < RequestedQuantity THEN 'Partial' ELSE 'Filled' END AS FillStatus,
       COUNT(*) AS Orders
FROM f
GROUP BY WorkflowStatus, CASE WHEN Filled = 0 THEN 'Unfilled' WHEN Filled < RequestedQuantity THEN 'Partial' ELSE 'Filled' END
ORDER BY WorkflowStatus, FillStatus;
```

**Result on the full data:** 3 rows:

| WorkflowStatus | FillStatus | Orders |
|---|---|---|
| Closed | Filled | 204 |
| Open | Partial | 24 |
| Pending | Unfilled | 12 |

### BROKERAGE-FULL-I02: Volume-weighted average price per order

*Executions*

For orders with more than one fill, return the number of fills, the requested and executed quantity, the quantity still open and the VWAP `SUM(qty * price) / SUM(qty)` (four decimals). Show the ten orders with the most quantity still open, then by reference.

**Reference answer**

```sql
SELECT o.OrderReference, o.WorkflowStatus, COUNT(*) AS Fills, o.RequestedQuantity,
       SUM(e.ExecutedQuantity) AS Executed, o.RequestedQuantity - SUM(e.ExecutedQuantity) AS OpenQuantity,
       CAST(SUM(e.ExecutedQuantity * e.ExecutionPrice) / SUM(e.ExecutedQuantity) AS decimal(12,4)) AS Vwap
FROM brokerage.Executions e
JOIN brokerage.TradeOrders o ON o.OrderID = e.OrderID
GROUP BY o.OrderReference, o.WorkflowStatus, o.RequestedQuantity
HAVING COUNT(*) > 1
ORDER BY OpenQuantity DESC, o.OrderReference
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY;
```

**Result on the full data:** 10 rows; the first 5:

| OrderReference | WorkflowStatus | Fills | RequestedQuantity | Executed | OpenQuantity | Vwap |
|---|---|---|---|---|---|---|
| BRO-20241115-00210 | Open | 2 | 200 | 100 | 100 | 170.1400 |
| BRO-20241119-00213 | Open | 2 | 200 | 100 | 100 | 49.9300 |
| BRO-20241203-00222 | Open | 2 | 100 | 50 | 50 | 113.6300 |
| BRO-20241212-00228 | Open | 2 | 25 | 12 | 13 | 255.7800 |
| BRO-20241208-00225 | Open | 2 | 20 | 10 | 10 | 50.8700 |

**Teaching note:** Average the price weighted by quantity, never AVG(ExecutionPrice): a 1-share fill must not weigh as much as a 100-share fill.

### BROKERAGE-FULL-I03: Current advisor of every account

*Advisors*

The current advisor assignment has `EndDate` NULL. Per advisor, count the accounts they currently serve; include advisors with none.

**Reference answer**

```sql
SELECT CONCAT(ad.FirstName, ' ', ad.LastName) AS Advisor, ad.Region, COUNT(aa.AccountID) AS CurrentAccounts
FROM brokerage.Advisors ad
LEFT JOIN brokerage.AccountAdvisors aa ON aa.AdvisorID = ad.AdvisorID AND aa.EndDate IS NULL
GROUP BY ad.FirstName, ad.LastName, ad.Region
ORDER BY CurrentAccounts DESC, Advisor;
```

**Result on the full data:** 20 rows; the first 5:

| Advisor | Region | CurrentAccounts |
|---|---|---|
| Amelia Kim | South | 12 |
| Samuel Ahmed | South | 8 |
| Mason Martinez | West | 7 |
| Alexander Wilson | North | 6 |
| Amelia Martinez | North | 6 |

### BROKERAGE-FULL-I04: Advisor changes

*Advisors*

List the accounts that changed advisor: account number, old advisor, new advisor and the change date (the new assignment's `StartDate`).

**Reference answer**

```sql
SELECT a.AccountNumber, CONCAT(o.FirstName, ' ', o.LastName) AS OldAdvisor,
       CONCAT(n.FirstName, ' ', n.LastName) AS NewAdvisor, cur.StartDate AS ChangedOn
FROM brokerage.AccountAdvisors cur
JOIN brokerage.AccountAdvisors prev ON prev.AccountID = cur.AccountID AND prev.EndDate IS NOT NULL
JOIN brokerage.Advisors n ON n.AdvisorID = cur.AdvisorID
JOIN brokerage.Advisors o ON o.AdvisorID = prev.AdvisorID
JOIN brokerage.BrokerageAccounts a ON a.AccountID = cur.AccountID
WHERE cur.EndDate IS NULL
ORDER BY a.AccountNumber;
```

**Result on the full data:** 17 rows; the first 5:

| AccountNumber | OldAdvisor | NewAdvisor | ChangedOn |
|---|---|---|---|
| 82010000000003 | Mason Martinez | Elijah Robinson | 2024-07-01 |
| 82010000000004 | Joseph Robinson | Joseph Garcia | 2024-07-01 |
| 82010000000013 | Amelia Kim | Samuel Ahmed | 2024-07-01 |
| 82010000000019 | Alexander Wilson | David Shah | 2024-07-01 |
| 82010000000025 | Chloe Singh | Noah Ahmed | 2024-07-01 |

### BROKERAGE-FULL-I05: Advisors serve their own region

*Advisors*

Check the rule that advisors serve accounts in their own region: count the assignments where `Advisors.Region` differs from `BrokerageAccounts.Region`, out of all assignments.

**Reference answer**

```sql
SELECT COUNT(*) AS Assignments, SUM(CASE WHEN ad.Region <> a.Region THEN 1 ELSE 0 END) AS OutOfRegion
FROM brokerage.AccountAdvisors aa
JOIN brokerage.Advisors ad ON ad.AdvisorID = aa.AdvisorID
JOIN brokerage.BrokerageAccounts a ON a.AccountID = aa.AccountID;
```

**Result on the full data:** 1 row:

| Assignments | OutOfRegion |
|---|---|
| 117 | 0 |

### BROKERAGE-FULL-I06: Monthly returns

*Prices*

For each security, the 2024 return in percent from the first to the last close of the year (two decimals). Show the five best and use `FIRST_VALUE` / `LAST_VALUE` or two lookups.

**Reference answer**

```sql
WITH yr AS (
    SELECT SecurityID,
           MAX(CASE WHEN PriceDate = '2024-01-01' THEN ClosePrice END) AS FirstClose,
           MAX(CASE WHEN PriceDate = '2024-12-31' THEN ClosePrice END) AS LastClose
    FROM brokerage.DailyPrices
    GROUP BY SecurityID
)
SELECT s.Symbol, s.AssetClass, yr.FirstClose, yr.LastClose,
       CAST(100.0 * (yr.LastClose - yr.FirstClose) / yr.FirstClose AS decimal(7,2)) AS ReturnPct
FROM yr
JOIN brokerage.Securities s ON s.SecurityID = yr.SecurityID
ORDER BY ReturnPct DESC
OFFSET 0 ROWS FETCH NEXT 5 ROWS ONLY;
```

**Result on the full data:** 5 rows:

| Symbol | AssetClass | FirstClose | LastClose | ReturnPct |
|---|---|---|---|---|
| SIM041 | ETF | 154.4696 | 167.8787 | 8.68 |
| SIM034 | ETF | 79.5967 | 84.7634 | 6.49 |
| SIM049 | ETF | 156.4513 | 166.2445 | 6.26 |
| SIM036 | ETF | 108.1699 | 113.5849 | 5.01 |
| SIM038 | ETF | 103.1709 | 108.1384 | 4.81 |

### BROKERAGE-FULL-I07: Fills inside the day range

*Prices*

Every execution price must lie between that day's `LowPrice` and `HighPrice`. Join each fill to the price row of its security and date, and count the fills checked and those outside the range.

**Reference answer**

```sql
SELECT COUNT(*) AS Fills,
       SUM(CASE WHEN e.ExecutionPrice < p.LowPrice OR e.ExecutionPrice > p.HighPrice THEN 1 ELSE 0 END) AS OutsideRange
FROM brokerage.Executions e
JOIN brokerage.TradeOrders o ON o.OrderID = e.OrderID
JOIN brokerage.DailyPrices p ON p.SecurityID = o.SecurityID AND p.PriceDate = CAST(e.ExecutedAt AS date);
```

**Result on the full data:** 1 row:

| Fills | OutsideRange |
|---|---|
| 304 | 0 |

### BROKERAGE-FULL-I08: Advisory fees per account type

*Cash*

Per `AccountType`, the accounts charged advisory fees, the number of fee movements and the total fees.

**Reference answer**

```sql
SELECT ad.AccountType, COUNT(DISTINCT ct.AccountID) AS Accounts, COUNT(*) AS Fees, SUM(ct.Amount) AS Total
FROM brokerage.CashTransactions ct
JOIN brokerage.AccountDetails ad ON ad.AccountID = ct.AccountID
WHERE ct.TransactionType = 'AdvisoryFee'
GROUP BY ad.AccountType
ORDER BY ad.AccountType;
```

**Result on the full data:** 2 rows:

| AccountType | Accounts | Fees | Total |
|---|---|---|---|
| Individual | 67 | 268 | 9949.66 |
| Retirement | 33 | 132 | 5003.69 |

### BROKERAGE-FULL-I09: Beneficiary shares per account

*Beneficiaries*

Rule: retirement accounts list beneficiaries whose shares sum to 100. Return per account type the accounts, the accounts with beneficiaries and the accounts whose shares do not sum to 100.

**Reference answer**

```sql
WITH b AS (SELECT AccountID, SUM(SharePercent) AS Total FROM brokerage.AccountBeneficiaries GROUP BY AccountID)
SELECT ad.AccountType, COUNT(*) AS Accounts, COUNT(b.AccountID) AS WithBeneficiaries,
       SUM(CASE WHEN b.Total <> 100 THEN 1 ELSE 0 END) AS BadTotals
FROM brokerage.AccountDetails ad
LEFT JOIN b ON b.AccountID = ad.AccountID
GROUP BY ad.AccountType
ORDER BY ad.AccountType;
```

**Result on the full data:** 2 rows:

| AccountType | Accounts | WithBeneficiaries | BadTotals |
|---|---|---|---|
| Individual | 67 | 0 | 0 |
| Retirement | 33 | 33 | 0 |

### BROKERAGE-FULL-I10: Age bands on 2024-12-31

*Client profiles*

Count clients per age band on 2024-12-31 (`18-34`, `35-49`, `50-64`, `65+`) using the exact age.

**Reference answer**

```sql
WITH a AS (
    SELECT DATEDIFF(year, DateOfBirth, CAST('2024-12-31' AS date))
           - CASE WHEN DATEADD(year, DATEDIFF(year, DateOfBirth, CAST('2024-12-31' AS date)), DateOfBirth) > CAST('2024-12-31' AS date)
                  THEN 1 ELSE 0 END AS Age
    FROM brokerage.ClientProfiles
)
SELECT CASE WHEN Age < 35 THEN '18-34' WHEN Age < 50 THEN '35-49' WHEN Age < 65 THEN '50-64' ELSE '65+' END AS AgeBand,
       COUNT(*) AS Clients
FROM a
GROUP BY CASE WHEN Age < 35 THEN '18-34' WHEN Age < 50 THEN '35-49' WHEN Age < 65 THEN '50-64' ELSE '65+' END
ORDER BY AgeBand;
```

**Result on the full data:** 4 rows:

| AgeBand | Clients |
|---|---|
| 18-34 | 30 |
| 35-49 | 21 |
| 50-64 | 29 |
| 65+ | 20 |

### BROKERAGE-FULL-I11: Latest status matches the order

*Status history*

For each order compare the latest history row's `ToStatus` with `TradeOrders.WorkflowStatus`. Return the orders checked and the mismatches.

**Reference answer**

```sql
WITH last AS (
    SELECT OrderID, ToStatus,
           ROW_NUMBER() OVER (PARTITION BY OrderID ORDER BY ChangedAt DESC, StatusHistoryID DESC) AS rn
    FROM brokerage.TradeOrderStatusHistory
)
SELECT COUNT(*) AS Checked, SUM(CASE WHEN l.ToStatus <> o.WorkflowStatus THEN 1 ELSE 0 END) AS Mismatches
FROM brokerage.TradeOrders o
JOIN last l ON l.OrderID = o.OrderID AND l.rn = 1;
```

**Result on the full data:** 1 row:

| Checked | Mismatches |
|---|---|
| 240 | 0 |

### BROKERAGE-FULL-I12: Mail sent to another state

*Addresses*

Clients whose Mailing address is in a different state from their Home address: name, home state and mailing state.

**Reference answer**

```sql
SELECT c.ClientName, h.State AS HomeState, m.State AS MailState
FROM brokerage.Clients c
JOIN brokerage.ClientAddresses h ON h.ClientID = c.ClientID AND h.AddressType = 'Home'
JOIN brokerage.ClientAddresses m ON m.ClientID = c.ClientID AND m.AddressType = 'Mailing'
WHERE h.State <> m.State
ORDER BY c.ClientName;
```

**Result on the full data:** 31 rows; the first 5:

| ClientName | HomeState | MailState |
|---|---|---|
| Alexander Davis | PA | ID |
| Amelia Hughes | TN | KS |
| Avery Patel | KS | TN |
| Chloe Shah | NC | WA |
| Chloe Turner | MD | TX |

### BROKERAGE-FULL-I13: Holdings by sector

*Positions*

Year-end market value per `Sector`, with the number of positions and the share of the total market value in percent (one decimal). Largest first.

**Reference answer**

```sql
SELECT sd.Sector, COUNT(*) AS Positions, SUM(p.MarketValue) AS MarketValue,
       CAST(100.0 * SUM(p.MarketValue) / SUM(SUM(p.MarketValue)) OVER () AS decimal(5,1)) AS SharePct
FROM brokerage.Positions p
JOIN brokerage.SecurityDetails sd ON sd.SecurityID = p.SecurityID
GROUP BY sd.Sector
ORDER BY MarketValue DESC;
```

**Result on the full data:** 12 rows; the first 5:

| Sector | Positions | MarketValue | SharePct |
|---|---|---|---|
| Bond | 29 | 268695.49 | 17.7 |
| Broad Market | 37 | 257329.34 | 17 |
| International | 27 | 215197.25 | 14.2 |
| Energy | 19 | 167047.20 | 11 |
| Healthcare | 31 | 151478.59 | 10 |

### BROKERAGE-FULL-I14: Clients without holdings

*Positions*

Which clients hold nothing at year-end? Use a LEFT JOIN from `Clients` through their accounts to `Positions`; return the count per `RiskTolerance` of clients with and without positions.

**Reference answer**

```sql
WITH held AS (
    SELECT DISTINCT a.ClientID FROM brokerage.Positions p JOIN brokerage.BrokerageAccounts a ON a.AccountID = p.AccountID
)
SELECT cp.RiskTolerance, COUNT(held.ClientID) AS WithPositions, COUNT(*) - COUNT(held.ClientID) AS WithoutPositions
FROM brokerage.ClientProfiles cp
LEFT JOIN held ON held.ClientID = cp.ClientID
GROUP BY cp.RiskTolerance
ORDER BY cp.RiskTolerance;
```

**Result on the full data:** 3 rows:

| RiskTolerance | WithPositions | WithoutPositions |
|---|---|---|
| Aggressive | 22 | 6 |
| Conservative | 27 | 5 |
| Moderate | 36 | 4 |

### BROKERAGE-FULL-I15: Dividend income per client

*Dividends*

Total Dividend cash per client in 2024 (via the account), the number of dividend payments and the number of securities that paid. Show the ten largest.

**Reference answer**

```sql
SELECT c.ClientName, COUNT(*) AS Payments, COUNT(DISTINCT ct.SecurityID) AS Securities, SUM(ct.Amount) AS DividendIncome
FROM brokerage.CashTransactions ct
JOIN brokerage.BrokerageAccounts a ON a.AccountID = ct.AccountID
JOIN brokerage.Clients c ON c.ClientID = a.ClientID
WHERE ct.TransactionType = 'Dividend'
GROUP BY c.ClientName
ORDER BY DividendIncome DESC, c.ClientName
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY;
```

**Result on the full data:** 10 rows; the first 5:

| ClientName | Payments | Securities | DividendIncome |
|---|---|---|---|
| Avery Foster | 2 | 1 | 383.84 |
| Daniel Davis | 5 | 2 | 317.26 |
| Mason Rivera | 7 | 3 | 283.42 |
| Emma Bennett | 7 | 2 | 246.29 |
| Isabella Parker | 2 | 1 | 235.30 |

## Advanced

### BROKERAGE-FULL-A01: Fills never exceed the order

*Reconciliation*

Cross-row rule: the total executed quantity of an order must not exceed `RequestedQuantity`, and Closed orders must be fully filled. Return the orders checked, the overfills and the Closed orders that are not fully filled.

**Reference answer**

```sql
WITH f AS (
    SELECT o.OrderID, o.WorkflowStatus, o.RequestedQuantity, ISNULL(SUM(e.ExecutedQuantity), 0) AS Filled
    FROM brokerage.TradeOrders o
    LEFT JOIN brokerage.Executions e ON e.OrderID = o.OrderID
    GROUP BY o.OrderID, o.WorkflowStatus, o.RequestedQuantity
)
SELECT COUNT(*) AS Orders,
       SUM(CASE WHEN Filled > RequestedQuantity THEN 1 ELSE 0 END) AS Overfilled,
       SUM(CASE WHEN WorkflowStatus = 'Closed' AND Filled <> RequestedQuantity THEN 1 ELSE 0 END) AS ClosedNotFilled
FROM f;
```

**Result on the full data:** 1 row:

| Orders | Overfilled | ClosedNotFilled |
|---|---|---|
| 240 | 0 | 0 |

### BROKERAGE-FULL-A02: Positions reconcile to executions

*Reconciliation*

Rebuild every position from the executions: quantity = sum of executed quantity per account and security, average cost = quantity-weighted price. Compare with `Positions` and return the positions checked, quantity mismatches and average-cost differences above one cent.

**Reference answer**

```sql
WITH rebuilt AS (
    SELECT o.AccountID, o.SecurityID, SUM(e.ExecutedQuantity) AS Qty,
           SUM(e.ExecutedQuantity * e.ExecutionPrice) / SUM(e.ExecutedQuantity) AS AvgCost
    FROM brokerage.Executions e
    JOIN brokerage.TradeOrders o ON o.OrderID = e.OrderID
    GROUP BY o.AccountID, o.SecurityID
)
SELECT COUNT(*) AS Positions,
       SUM(CASE WHEN r.Qty IS NULL OR r.Qty <> p.Quantity THEN 1 ELSE 0 END) AS QuantityMismatches,
       SUM(CASE WHEN ABS(r.AvgCost - p.AverageCost) > 0.01 THEN 1 ELSE 0 END) AS CostDifferences
FROM brokerage.Positions p
LEFT JOIN rebuilt r ON r.AccountID = p.AccountID AND r.SecurityID = p.SecurityID;
```

**Result on the full data:** 1 row:

| Positions | QuantityMismatches | CostDifferences |
|---|---|---|
| 225 | 0 | 0 |

### BROKERAGE-FULL-A03: Market value at the year-end close

*Reconciliation*

Rule: `MarketValue = Quantity * ClosePrice on 2024-12-31`. Return the positions checked and the largest absolute difference (two decimals).

**Reference answer**

```sql
SELECT COUNT(*) AS Positions,
       CAST(MAX(ABS(p.Quantity * pr.ClosePrice - p.MarketValue)) AS decimal(10,2)) AS LargestDifference
FROM brokerage.Positions p
JOIN brokerage.DailyPrices pr ON pr.SecurityID = p.SecurityID AND pr.PriceDate = '2024-12-31';
```

**Result on the full data:** 1 row:

| Positions | LargestDifference |
|---|---|
| 225 | 0.01 |

### BROKERAGE-FULL-A04: Commission rule audit

*Commissions*

Rule: ETFs trade commission-free; stocks pay 0.05% of notional with a 1.00 minimum. Recompute the commission of every fill and return the fills checked and those that differ by more than one cent, per asset class.

**Reference answer**

```sql
SELECT s.AssetClass, COUNT(*) AS Fills,
       SUM(CASE WHEN ABS(c.CommissionAmount -
                CASE WHEN s.AssetClass = 'ETF' THEN 0
                     WHEN 0.0005 * e.ExecutedQuantity * e.ExecutionPrice < 1 THEN 1
                     ELSE ROUND(0.0005 * e.ExecutedQuantity * e.ExecutionPrice, 2) END) > 0.01 THEN 1 ELSE 0 END) AS Differences
FROM brokerage.Commissions c
JOIN brokerage.Executions e ON e.ExecutionID = c.ExecutionID
JOIN brokerage.TradeOrders o ON o.OrderID = e.OrderID
JOIN brokerage.Securities s ON s.SecurityID = o.SecurityID
GROUP BY s.AssetClass
ORDER BY s.AssetClass;
```

**Result on the full data:** 2 rows:

| AssetClass | Fills | Differences |
|---|---|---|
| ETF | 152 | 0 |
| Stock | 152 | 0 |

### BROKERAGE-FULL-A05: Unrealized gain per account

*Positions*

Unrealized gain = market value minus cost (`Quantity * AverageCost`). Per account: positions, cost, market value, gain and gain in percent (two decimals). Show the five best and the five worst accounts.

**Reference answer**

```sql
WITH acct AS (
    SELECT a.AccountNumber, COUNT(*) AS Positions, SUM(p.Quantity * p.AverageCost) AS Cost, SUM(p.MarketValue) AS MarketValue
    FROM brokerage.Positions p
    JOIN brokerage.BrokerageAccounts a ON a.AccountID = p.AccountID
    GROUP BY a.AccountNumber
),
ranked AS (
    SELECT *, MarketValue - Cost AS Gain, CAST(100.0 * (MarketValue - Cost) / Cost AS decimal(7,2)) AS GainPct,
           ROW_NUMBER() OVER (ORDER BY (MarketValue - Cost) / Cost DESC) AS best,
           ROW_NUMBER() OVER (ORDER BY (MarketValue - Cost) / Cost) AS worst
    FROM acct
)
SELECT AccountNumber, Positions, CAST(Cost AS decimal(12,2)) AS Cost, MarketValue, CAST(Gain AS decimal(12,2)) AS Gain, GainPct
FROM ranked
WHERE best <= 5 OR worst <= 5
ORDER BY GainPct DESC;
```

**Result on the full data:** 10 rows; the first 5:

| AccountNumber | Positions | Cost | MarketValue | Gain | GainPct |
|---|---|---|---|---|---|
| 82010000000054 | 1 | 1779.40 | 2022.26 | 242.86 | 13.65 |
| 82010000000068 | 1 | 747.65 | 831.22 | 83.57 | 11.18 |
| 82010000000070 | 2 | 9574.30 | 10511.99 | 937.69 | 9.79 |
| 82010000000041 | 5 | 51874 | 55799.39 | 3925.39 | 7.57 |
| 82010000000011 | 3 | 3721.60 | 4003.43 | 281.83 | 7.57 |

### BROKERAGE-FULL-A06: Dividends owed versus paid

*Dividends*

Rule: dividend cash = shares held **before** the ex-date x `AmountPerShare`, paid on `PayDate`. Rebuild the shares held per account and security from fills executed before each ex-date, compute the amount owed, and compare it with the Dividend rows in `CashTransactions` (same account, security and pay date). Return the dividends owed, the cash rows matched and the differences above one cent.

**Reference answer**

```sql
WITH owed AS (
    SELECT o.AccountID, d.SecurityID, d.PayDate, d.AmountPerShare * SUM(e.ExecutedQuantity) AS Owed
    FROM brokerage.Dividends d
    JOIN brokerage.TradeOrders o ON o.SecurityID = d.SecurityID
    JOIN brokerage.Executions e ON e.OrderID = o.OrderID AND CAST(e.ExecutedAt AS date) < d.ExDate
    GROUP BY o.AccountID, d.SecurityID, d.PayDate, d.AmountPerShare
)
SELECT COUNT(*) AS Owed, COUNT(ct.CashTransactionID) AS Matched,
       SUM(CASE WHEN ABS(ISNULL(ct.Amount, 0) - ow.Owed) > 0.01 THEN 1 ELSE 0 END) AS Differences
FROM owed ow
LEFT JOIN brokerage.CashTransactions ct
       ON ct.AccountID = ow.AccountID AND ct.SecurityID = ow.SecurityID AND ct.TransactionDate = ow.PayDate
      AND ct.TransactionType = 'Dividend';
```

**Result on the full data:** 1 row:

| Owed | Matched | Differences |
|---|---|---|
| 123 | 123 | 0 |

**Teaching note:** Shares bought on or after the ex-date do not earn that dividend: the filter on ExecutedAt < ExDate is the whole question.

### BROKERAGE-FULL-A07: Funded before the first trade

*Cash*

Rule: an account is funded (first Deposit) before its first execution. Per account with fills, compare the first deposit date with the first fill date and return the accounts checked and the violations.

**Reference answer**

```sql
WITH dep AS (SELECT AccountID, MIN(TransactionDate) AS FirstDeposit FROM brokerage.CashTransactions
             WHERE TransactionType = 'Deposit' GROUP BY AccountID),
     fill AS (SELECT o.AccountID, MIN(CAST(e.ExecutedAt AS date)) AS FirstFill
              FROM brokerage.Executions e JOIN brokerage.TradeOrders o ON o.OrderID = e.OrderID GROUP BY o.AccountID)
SELECT COUNT(*) AS Accounts,
       SUM(CASE WHEN dep.FirstDeposit IS NULL OR dep.FirstDeposit > fill.FirstFill THEN 1 ELSE 0 END) AS Violations
FROM fill
LEFT JOIN dep ON dep.AccountID = fill.AccountID;
```

**Result on the full data:** 1 row:

| Accounts | Violations |
|---|---|
| 85 | 0 |

### BROKERAGE-FULL-A08: Cash balance per account

*Cash*

Cash balance = deposits + dividends - advisory fees - the cost of fills (notional + commission + regulatory fee). Per account return each part and the balance; show the ten lowest balances.

**Reference answer**

```sql
WITH c AS (
    SELECT AccountID,
           SUM(CASE WHEN TransactionType IN ('Deposit', 'Dividend') THEN Amount ELSE -Amount END) AS CashFlows
    FROM brokerage.CashTransactions GROUP BY AccountID
),
t AS (
    SELECT o.AccountID, SUM(e.ExecutedQuantity * e.ExecutionPrice + cm.CommissionAmount + cm.RegulatoryFee) AS TradeCost
    FROM brokerage.Executions e
    JOIN brokerage.TradeOrders o ON o.OrderID = e.OrderID
    JOIN brokerage.Commissions cm ON cm.ExecutionID = e.ExecutionID
    GROUP BY o.AccountID
)
SELECT a.AccountNumber, ISNULL(c.CashFlows, 0) AS CashFlows, CAST(ISNULL(t.TradeCost, 0) AS decimal(12,2)) AS TradeCost,
       CAST(ISNULL(c.CashFlows, 0) - ISNULL(t.TradeCost, 0) AS decimal(12,2)) AS CashBalance
FROM brokerage.BrokerageAccounts a
LEFT JOIN c ON c.AccountID = a.AccountID
LEFT JOIN t ON t.AccountID = a.AccountID
ORDER BY CashBalance, a.AccountNumber
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY;
```

**Result on the full data:** 10 rows; the first 5:

| AccountNumber | CashFlows | TradeCost | CashBalance |
|---|---|---|---|
| 82010000000047 | -201.94 | 0 | -201.94 |
| 82010000000028 | -182.18 | 0 | -182.18 |
| 82010000000098 | -170.92 | 0 | -170.92 |
| 82010000000095 | -163.43 | 0 | -163.43 |
| 82010000000007 | -157.64 | 0 | -157.64 |

### BROKERAGE-FULL-A09: Moving average and volatility

*Prices*

For the security with the highest 2024 volume, compute the 20-day moving average of `ClosePrice` with a window function and return the last ten days of December with the close, the moving average (four decimals) and the day-over-day change in percent (two decimals, `LAG`).

**Reference answer**

```sql
WITH top1 AS (
    SELECT SecurityID FROM brokerage.DailyPrices GROUP BY SecurityID ORDER BY SUM(Volume) DESC OFFSET 0 ROWS FETCH NEXT 1 ROWS ONLY
),
p AS (
    SELECT dp.PriceDate, dp.ClosePrice,
           AVG(dp.ClosePrice) OVER (ORDER BY dp.PriceDate ROWS BETWEEN 19 PRECEDING AND CURRENT ROW) AS Ma20,
           LAG(dp.ClosePrice) OVER (ORDER BY dp.PriceDate) AS PrevClose
    FROM brokerage.DailyPrices dp
    JOIN top1 ON top1.SecurityID = dp.SecurityID
)
SELECT PriceDate, ClosePrice, CAST(Ma20 AS decimal(12,4)) AS Ma20,
       CAST(100.0 * (ClosePrice - PrevClose) / PrevClose AS decimal(7,2)) AS ChangePct
FROM p
WHERE PriceDate >= '2024-12-22'
ORDER BY PriceDate;
```

**Result on the full data:** 10 rows; the first 5:

| PriceDate | ClosePrice | Ma20 | ChangePct |
|---|---|---|---|
| 2024-12-22 | 230.0993 | 233.7689 | 0.71 |
| 2024-12-23 | 229.1012 | 233.6692 | -0.43 |
| 2024-12-24 | 229.2639 | 233.5187 | 0.07 |
| 2024-12-25 | 229.4936 | 233.0397 | 0.10 |
| 2024-12-26 | 230.8520 | 232.4447 | 0.59 |

### BROKERAGE-FULL-A10: Advisor book as of a date

*Advisors*

Type-2 history: the advisor of an account on a date is the row with `StartDate <= date` and (`EndDate` NULL or `>= date`). Per advisor, count the accounts they served on 2024-03-31 and on 2024-12-31.

**Reference answer**

```sql
SELECT CONCAT(ad.FirstName, ' ', ad.LastName) AS Advisor,
       SUM(CASE WHEN aa.StartDate <= '2024-03-31' AND (aa.EndDate IS NULL OR aa.EndDate >= '2024-03-31') THEN 1 ELSE 0 END) AS AccountsMar31,
       SUM(CASE WHEN aa.StartDate <= '2024-12-31' AND (aa.EndDate IS NULL OR aa.EndDate >= '2024-12-31') THEN 1 ELSE 0 END) AS AccountsDec31
FROM brokerage.Advisors ad
LEFT JOIN brokerage.AccountAdvisors aa ON aa.AdvisorID = ad.AdvisorID
GROUP BY ad.FirstName, ad.LastName
ORDER BY AccountsDec31 DESC, Advisor;
```

**Result on the full data:** 20 rows; the first 5:

| Advisor | AccountsMar31 | AccountsDec31 |
|---|---|---|
| Amelia Kim | 13 | 12 |
| Samuel Ahmed | 6 | 8 |
| Mason Martinez | 7 | 7 |
| Alexander Wilson | 7 | 6 |
| Amelia Martinez | 5 | 6 |

### BROKERAGE-FULL-A11: Submission to first fill

*Status history*

Minutes from an order's `SubmittedAt` to its first execution, per routing category: orders, average minutes (one decimal) and maximum.

**Reference answer**

```sql
WITH first_fill AS (SELECT OrderID, MIN(ExecutedAt) AS FirstFill FROM brokerage.Executions GROUP BY OrderID)
SELECT o.RoutingCategory, COUNT(*) AS Orders,
       CAST(AVG(1.0 * DATEDIFF(minute, o.SubmittedAt, f.FirstFill)) AS decimal(8,1)) AS AvgMinutes,
       MAX(DATEDIFF(minute, o.SubmittedAt, f.FirstFill)) AS MaxMinutes
FROM brokerage.TradeOrders o
JOIN first_fill f ON f.OrderID = o.OrderID
GROUP BY o.RoutingCategory
ORDER BY o.RoutingCategory;
```

**Result on the full data:** 3 rows:

| RoutingCategory | Orders | AvgMinutes | MaxMinutes |
|---|---|---|---|
| A | 124 | 1.6 | 2 |
| B | 50 | 1.7 | 2 |
| C | 54 | 1.6 | 2 |

### BROKERAGE-FULL-A12: Suitability exceptions

*Suitability*

Compliance flags Conservative clients holding stocks worth more than 50% of their portfolio. Per such client return the stock value, total value and stock share in percent (one decimal), highest first.

**Reference answer**

```sql
WITH v AS (
    SELECT a.ClientID, SUM(p.MarketValue) AS Total,
           SUM(CASE WHEN s.AssetClass = 'Stock' THEN p.MarketValue ELSE 0 END) AS StockValue
    FROM brokerage.Positions p
    JOIN brokerage.BrokerageAccounts a ON a.AccountID = p.AccountID
    JOIN brokerage.Securities s ON s.SecurityID = p.SecurityID
    GROUP BY a.ClientID
)
SELECT c.ClientName, v.StockValue, v.Total, CAST(100.0 * v.StockValue / v.Total AS decimal(5,1)) AS StockPct
FROM v
JOIN brokerage.ClientProfiles cp ON cp.ClientID = v.ClientID AND cp.RiskTolerance = 'Conservative'
JOIN brokerage.Clients c ON c.ClientID = v.ClientID
WHERE v.StockValue > 0.5 * v.Total
ORDER BY StockPct DESC, c.ClientName;
```

**Result on the full data:** 16 rows; the first 5:

| ClientName | StockValue | Total | StockPct |
|---|---|---|---|
| Amelia Hughes | 4012.26 | 4012.26 | 100 |
| Avery Patel | 5419.58 | 5419.58 | 100 |
| Daniel Davis | 29359.87 | 29359.87 | 100 |
| Henry Chen | 2607.39 | 2607.39 | 100 |
| Joseph Bennett | 7966.51 | 7966.51 | 100 |

### BROKERAGE-FULL-A13: Data-quality sweep

*Data quality*

One query, one row per rule with its violations: one primary address per client; retirement accounts are tax-deferred and never margin-enabled; one current advisor per account; only ETFs have an expense ratio; `ClientSince` = the earliest account `OpenedDate`; beneficiaries only on retirement accounts.

**Reference answer**

```sql
SELECT 'one primary address' AS RuleName, COUNT(*) AS Violations
FROM (SELECT c.ClientID FROM brokerage.Clients c
      LEFT JOIN brokerage.ClientAddresses a ON a.ClientID = c.ClientID AND a.IsPrimary = 1
      GROUP BY c.ClientID HAVING COUNT(a.AddressID) <> 1) x
UNION ALL
SELECT 'retirement rules', COUNT(*) FROM brokerage.AccountDetails
WHERE AccountType = 'Retirement' AND (TaxTreatment <> 'TaxDeferred' OR MarginEnabled = 1)
UNION ALL
SELECT 'one current advisor', COUNT(*)
FROM (SELECT a.AccountID FROM brokerage.BrokerageAccounts a
      LEFT JOIN brokerage.AccountAdvisors aa ON aa.AccountID = a.AccountID AND aa.EndDate IS NULL
      GROUP BY a.AccountID HAVING COUNT(aa.AccountAdvisorID) <> 1) x
UNION ALL
SELECT 'expense ratio only on ETFs', COUNT(*)
FROM brokerage.SecurityDetails sd JOIN brokerage.Securities s ON s.SecurityID = sd.SecurityID
WHERE (s.AssetClass = 'ETF' AND sd.ExpenseRatioPercent IS NULL)
   OR (s.AssetClass <> 'ETF' AND sd.ExpenseRatioPercent IS NOT NULL)
UNION ALL
SELECT 'client since = first account', COUNT(*)
FROM brokerage.ClientProfiles cp
JOIN (SELECT a.ClientID, MIN(ad.OpenedDate) AS FirstOpened FROM brokerage.BrokerageAccounts a
      JOIN brokerage.AccountDetails ad ON ad.AccountID = a.AccountID GROUP BY a.ClientID) f ON f.ClientID = cp.ClientID
WHERE cp.ClientSince <> f.FirstOpened
UNION ALL
SELECT 'beneficiaries on retirement only', COUNT(*)
FROM brokerage.AccountBeneficiaries b JOIN brokerage.AccountDetails ad ON ad.AccountID = b.AccountID
WHERE ad.AccountType <> 'Retirement';
```

**Result on the full data:** 6 rows; the first 5:

| RuleName | Violations |
|---|---|
| one primary address | 0 |
| retirement rules | 0 |
| one current advisor | 0 |
| expense ratio only on ETFs | 0 |
| client since = first account | 0 |

**Teaching note:** SQL Server cannot compare two conditions with <>, so "ETF if and only if it has an expense ratio" is written as two ANDed cases joined by OR.

### BROKERAGE-FULL-A14: Largest daily moves

*Prices*

Across all securities, find the ten largest day-over-day close moves in absolute percent (`LAG` per security): symbol, date, previous close, close and the change in percent (two decimals).

**Reference answer**

```sql
WITH p AS (
    SELECT SecurityID, PriceDate, ClosePrice,
           LAG(ClosePrice) OVER (PARTITION BY SecurityID ORDER BY PriceDate) AS PrevClose
    FROM brokerage.DailyPrices
)
SELECT s.Symbol, p.PriceDate, p.PrevClose, p.ClosePrice,
       CAST(100.0 * (p.ClosePrice - p.PrevClose) / p.PrevClose AS decimal(7,2)) AS ChangePct
FROM p
JOIN brokerage.Securities s ON s.SecurityID = p.SecurityID
WHERE p.PrevClose IS NOT NULL
ORDER BY ABS(p.ClosePrice - p.PrevClose) / p.PrevClose DESC, s.Symbol
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY;
```

**Result on the full data:** 10 rows; the first 5:

| Symbol | PriceDate | PrevClose | ClosePrice | ChangePct |
|---|---|---|---|---|
| SIM008 | 2024-09-15 | 71.1786 | 75.3079 | 5.80 |
| SIM032 | 2024-11-13 | 220.1650 | 230.3310 | 4.62 |
| SIM008 | 2024-06-19 | 70.0598 | 73.2825 | 4.60 |
| SIM023 | 2024-03-22 | 232.0929 | 242.5705 | 4.51 |
| SIM030 | 2024-07-26 | 160.4147 | 167.5444 | 4.44 |

### BROKERAGE-FULL-A15: Concentration risk

*Positions*

Flag accounts where one position is more than 40% of the account's market value. Use a window `SUM` over the account; return account number, symbol, the position value, the account value and the share in percent (one decimal), largest share first.

**Reference answer**

```sql
WITH p AS (
    SELECT AccountID, SecurityID, MarketValue,
           SUM(MarketValue) OVER (PARTITION BY AccountID) AS AccountValue,
           COUNT(*) OVER (PARTITION BY AccountID) AS Positions
    FROM brokerage.Positions
)
SELECT a.AccountNumber, s.Symbol, p.Positions, p.MarketValue, p.AccountValue,
       CAST(100.0 * p.MarketValue / p.AccountValue AS decimal(5,1)) AS SharePct
FROM p
JOIN brokerage.BrokerageAccounts a ON a.AccountID = p.AccountID
JOIN brokerage.Securities s ON s.SecurityID = p.SecurityID
WHERE p.MarketValue > 0.4 * p.AccountValue AND p.Positions > 1
ORDER BY SharePct DESC, a.AccountNumber;
```

**Result on the full data:** 71 rows; the first 5:

| AccountNumber | Symbol | Positions | MarketValue | AccountValue | SharePct |
|---|---|---|---|---|---|
| 82010000000070 | SIM043 | 2 | 10320.55 | 10511.99 | 98.2 |
| 82010000000063 | SIM004 | 2 | 10111.32 | 10417.18 | 97.1 |
| 82010000000094 | SIM014 | 3 | 9359.65 | 9646.63 | 97 |
| 82010000000043 | SIM011 | 2 | 3518.10 | 3630.82 | 96.9 |
| 82010000000042 | SIM028 | 2 | 16909.35 | 17460.09 | 96.8 |

**Teaching note:** Accounts with a single position are 100% concentrated by definition; the filter Positions > 1 keeps the report about real concentration choices.

## Expert

### BROKERAGE-FULL-E01: An order fact view

*Reporting layer*

Create the view `brokerage.vw_OrderFact` with **one row per order**: `OrderID`, `OrderDate`,
`RoutingCategory`, `WorkflowStatus`, `AccountID`, `ClientID`, `Symbol`, `AssetClass`, `RequestedQuantity`,
`FilledQuantity`, `FillStatus` (Filled, Partial, Unfilled), `Vwap` (NULL when unfilled), `Notional`, `Commission`,
`RegulatoryFees` and `CurrentAdvisorID`. Then query it: per `AssetClass` and `FillStatus`, the orders, the notional
and the charges.

Acceptance checks: the view has exactly 240 rows; the query returns 6 rows, and the first one is: AssetClass = ETF, FillStatus = Filled, Orders = 101, Notional = 790533.75, Charges = 22.05, ViewRows = 240.

**Reference answer**

```sql
CREATE VIEW brokerage.vw_OrderFact AS
WITH fills AS (
    SELECT e.OrderID, SUM(e.ExecutedQuantity) AS Qty, SUM(e.ExecutedQuantity * e.ExecutionPrice) AS Notional,
           SUM(c.CommissionAmount) AS Commission, SUM(c.RegulatoryFee) AS RegulatoryFees
    FROM brokerage.Executions e
    JOIN brokerage.Commissions c ON c.ExecutionID = e.ExecutionID
    GROUP BY e.OrderID
)
SELECT o.OrderID, o.OrderDate, o.RoutingCategory, o.WorkflowStatus, o.AccountID, a.ClientID, s.Symbol, s.AssetClass,
       o.RequestedQuantity, ISNULL(f.Qty, 0) AS FilledQuantity,
       CASE WHEN f.Qty IS NULL THEN 'Unfilled' WHEN f.Qty < o.RequestedQuantity THEN 'Partial' ELSE 'Filled' END AS FillStatus,
       f.Notional / f.Qty AS Vwap, ISNULL(f.Notional, 0) AS Notional, ISNULL(f.Commission, 0) AS Commission,
       ISNULL(f.RegulatoryFees, 0) AS RegulatoryFees, aa.AdvisorID AS CurrentAdvisorID
FROM brokerage.TradeOrders o
JOIN brokerage.BrokerageAccounts a ON a.AccountID = o.AccountID
JOIN brokerage.Securities s ON s.SecurityID = o.SecurityID
LEFT JOIN fills f ON f.OrderID = o.OrderID
LEFT JOIN brokerage.AccountAdvisors aa ON aa.AccountID = o.AccountID AND aa.EndDate IS NULL;
GO
SELECT AssetClass, FillStatus, COUNT(*) AS Orders, CAST(SUM(Notional) AS decimal(14,2)) AS Notional,
       CAST(SUM(Commission + RegulatoryFees) AS decimal(10,2)) AS Charges,
       (SELECT COUNT(*) FROM brokerage.vw_OrderFact) AS ViewRows
FROM brokerage.vw_OrderFact
GROUP BY AssetClass, FillStatus
ORDER BY AssetClass, FillStatus;
```

**Result on the full data:** 6 rows; the first 5:

| AssetClass | FillStatus | Orders | Notional | Charges | ViewRows |
|---|---|---|---|---|---|
| ETF | Filled | 101 | 790533.75 | 22.05 | 240 |
| ETF | Partial | 14 | 78780.25 | 2.21 | 240 |
| ETF | Unfilled | 3 | 0 | 0 | 240 |
| Stock | Filled | 103 | 608052.15 | 359.35 | 240 |
| Stock | Partial | 10 | 38875.49 | 23.20 | 240 |

**Teaching note:** Executions and commissions are aggregated to one row per order before the join; only the current advisor row (EndDate NULL) is joined, so accounts that changed advisor do not double.

### BROKERAGE-FULL-E02: Advisor book of business

*Performance*

Per **current** advisor: clients, accounts, year-end market value, unrealized gain, advisory fees
collected in 2024 and the fee as a percent of market value (two decimals). Rank the advisors by market value within
their region (`RANK()`), and return every advisor.

Acceptance checks: 20 rows; the first is Region = East, RegionRank = 1, Advisor = Joseph Garcia, Clients = 4, Accounts = 4, MarketValue = 59115.42, Gain = 311.96, Fees = 578.38, FeePct = 0.98.

**Reference answer**

```sql
WITH cur AS (SELECT AccountID, AdvisorID FROM brokerage.AccountAdvisors WHERE EndDate IS NULL),
pos AS (SELECT AccountID, SUM(MarketValue) AS MarketValue, SUM(MarketValue - Quantity * AverageCost) AS Gain
        FROM brokerage.Positions GROUP BY AccountID),
fees AS (SELECT AccountID, SUM(Amount) AS Fees FROM brokerage.CashTransactions
         WHERE TransactionType = 'AdvisoryFee' AND YEAR(TransactionDate) = 2024 GROUP BY AccountID),
book AS (
    SELECT cur.AdvisorID, COUNT(DISTINCT a.ClientID) AS Clients, COUNT(*) AS Accounts,
           SUM(ISNULL(pos.MarketValue, 0)) AS MarketValue, SUM(ISNULL(pos.Gain, 0)) AS Gain, SUM(ISNULL(fees.Fees, 0)) AS Fees
    FROM cur
    JOIN brokerage.BrokerageAccounts a ON a.AccountID = cur.AccountID
    LEFT JOIN pos ON pos.AccountID = cur.AccountID
    LEFT JOIN fees ON fees.AccountID = cur.AccountID
    GROUP BY cur.AdvisorID
)
SELECT ad.Region, RANK() OVER (PARTITION BY ad.Region ORDER BY ISNULL(b.MarketValue, 0) DESC) AS RegionRank,
       CONCAT(ad.FirstName, ' ', ad.LastName) AS Advisor, ISNULL(b.Clients, 0) AS Clients, ISNULL(b.Accounts, 0) AS Accounts,
       CAST(ISNULL(b.MarketValue, 0) AS decimal(14,2)) AS MarketValue, CAST(ISNULL(b.Gain, 0) AS decimal(14,2)) AS Gain,
       CAST(ISNULL(b.Fees, 0) AS decimal(12,2)) AS Fees,
       CAST(100.0 * b.Fees / NULLIF(b.MarketValue, 0) AS decimal(6,2)) AS FeePct
FROM brokerage.Advisors ad
LEFT JOIN book b ON b.AdvisorID = ad.AdvisorID
ORDER BY ad.Region, RegionRank, Advisor;
```

**Result on the full data:** 20 rows; the first 5:

| Region | RegionRank | Advisor | Clients | Accounts | MarketValue | Gain | Fees | FeePct |
|---|---|---|---|---|---|---|---|---|
| East | 1 | Joseph Garcia | 4 | 4 | 59115.42 | 311.96 | 578.38 | 0.98 |
| East | 2 | Noah Ahmed | 5 | 5 | 48362.39 | -826.17 | 679.90 | 1.41 |
| East | 3 | Amelia Singh | 3 | 3 | 46229.05 | 306.05 | 464.02 | 1 |
| East | 4 | Joseph Robinson | 2 | 2 | 24381.39 | 1327.89 | 241.39 | 0.99 |
| East | 5 | Chloe Singh | 2 | 2 | 8358.46 | 162.56 | 348.78 | 4.17 |

### BROKERAGE-FULL-E03: Account statement for December

*Reconciliation*

Produce a December 2024 statement line per account: cash flows in the month (deposits, dividends, fees),
trade cost of December fills (notional + charges), December fills count, and the year-end market value. Show only
accounts with any December activity, ordered by account number.

Acceptance checks: 100 rows; the first is AccountNumber = 82010000000001, Deposits = 0, Dividends = 0, Fees = 29.13, Fills = 0, TradeCost = 0, MarketValue = 7073.41.

**Reference answer**

```sql
WITH c AS (
    SELECT AccountID,
           SUM(CASE WHEN TransactionType = 'Deposit' THEN Amount ELSE 0 END) AS Deposits,
           SUM(CASE WHEN TransactionType = 'Dividend' THEN Amount ELSE 0 END) AS Dividends,
           SUM(CASE WHEN TransactionType = 'AdvisoryFee' THEN Amount ELSE 0 END) AS Fees
    FROM brokerage.CashTransactions
    WHERE TransactionDate >= '2024-12-01' AND TransactionDate <= '2024-12-31'
    GROUP BY AccountID
),
t AS (
    SELECT o.AccountID, COUNT(*) AS Fills,
           SUM(e.ExecutedQuantity * e.ExecutionPrice + cm.CommissionAmount + cm.RegulatoryFee) AS TradeCost
    FROM brokerage.Executions e
    JOIN brokerage.TradeOrders o ON o.OrderID = e.OrderID
    JOIN brokerage.Commissions cm ON cm.ExecutionID = e.ExecutionID
    WHERE e.ExecutedAt >= '2024-12-01' AND e.ExecutedAt < '2025-01-01'
    GROUP BY o.AccountID
),
mv AS (SELECT AccountID, SUM(MarketValue) AS MarketValue FROM brokerage.Positions GROUP BY AccountID)
SELECT a.AccountNumber, ISNULL(c.Deposits, 0) AS Deposits, ISNULL(c.Dividends, 0) AS Dividends, ISNULL(c.Fees, 0) AS Fees,
       ISNULL(t.Fills, 0) AS Fills, CAST(ISNULL(t.TradeCost, 0) AS decimal(12,2)) AS TradeCost,
       ISNULL(mv.MarketValue, 0) AS MarketValue
FROM brokerage.BrokerageAccounts a
LEFT JOIN c ON c.AccountID = a.AccountID
LEFT JOIN t ON t.AccountID = a.AccountID
LEFT JOIN mv ON mv.AccountID = a.AccountID
WHERE c.AccountID IS NOT NULL OR t.AccountID IS NOT NULL
ORDER BY a.AccountNumber;
```

**Result on the full data:** 100 rows; the first 5:

| AccountNumber | Deposits | Dividends | Fees | Fills | TradeCost | MarketValue |
|---|---|---|---|---|---|---|
| 82010000000001 | 0 | 0 | 29.13 | 0 | 0 | 7073.41 |
| 82010000000002 | 0 | 0 | 53.47 | 0 | 0 | 3875.66 |
| 82010000000003 | 250 | 0 | 52.75 | 0 | 0 | 0 |
| 82010000000004 | 0 | 0 | 22.53 | 0 | 0 | 263.11 |
| 82010000000005 | 0 | 0 | 18.02 | 0 | 0 | 0 |

**Teaching note:** Filter timestamps with a half-open range (>= Dec 1 and < Jan 1) so fills late on Dec 31 are kept.

### BROKERAGE-FULL-E04: Best execution report

*Performance*

For each filled order, compare the VWAP with that day's typical price `(High + Low + Close) / 3` of the
security. Per routing category, return the filled orders, the average slippage in basis points (one decimal:
`10000 * (Vwap - Typical) / Typical`), the share of orders filled **better** than the typical price (one decimal) and
the worst slippage (one decimal). Use the date of the first fill.

Acceptance checks: 3 rows; the first is RoutingCategory = A, FilledOrders = 124, AvgSlippageBps = -4.4, BetterPct = 52.4, WorstBps = 800.7.

**Reference answer**

```sql
WITH f AS (
    SELECT e.OrderID, SUM(e.ExecutedQuantity * e.ExecutionPrice) / SUM(e.ExecutedQuantity) AS Vwap,
           CAST(MIN(e.ExecutedAt) AS date) AS FillDate
    FROM brokerage.Executions e
    GROUP BY e.OrderID
),
s AS (
    SELECT o.RoutingCategory,
           10000.0 * (f.Vwap - (p.HighPrice + p.LowPrice + p.ClosePrice) / 3) / ((p.HighPrice + p.LowPrice + p.ClosePrice) / 3) AS SlipBps
    FROM f
    JOIN brokerage.TradeOrders o ON o.OrderID = f.OrderID
    JOIN brokerage.DailyPrices p ON p.SecurityID = o.SecurityID AND p.PriceDate = f.FillDate
)
SELECT RoutingCategory, COUNT(*) AS FilledOrders, CAST(AVG(SlipBps) AS decimal(8,1)) AS AvgSlippageBps,
       CAST(100.0 * SUM(CASE WHEN SlipBps < 0 THEN 1 ELSE 0 END) / COUNT(*) AS decimal(5,1)) AS BetterPct,
       CAST(MAX(SlipBps) AS decimal(8,1)) AS WorstBps
FROM s
GROUP BY RoutingCategory
ORDER BY RoutingCategory;
```

**Result on the full data:** 3 rows:

| RoutingCategory | FilledOrders | AvgSlippageBps | BetterPct | WorstBps |
|---|---|---|---|---|
| A | 124 | -4.4 | 52.4 | 800.7 |
| B | 50 | -69 | 62 | 506.3 |
| C | 54 | 84.2 | 40.7 | 807.9 |

**Teaching note:** For a buy, paying less than the typical price is good: negative slippage is better.

### BROKERAGE-FULL-E05: Month-end portfolio value

*Positions*

Rebuild each client's holdings at **every month-end of 2024** from the fills executed on or before that
day, and value them at that day's close (`EOMONTH`). Return per month the clients holding anything, the total shares
and the total market value (two decimals). The December value must equal the sum of `Positions.MarketValue`.

Acceptance checks: 12 rows; the first is MonthEnd = 2024-01-31, Clients = 20, Shares = 1025, MarketValue = 162746.67.

**Reference answer**

```sql
WITH months AS (
    SELECT DISTINCT EOMONTH(PriceDate) AS MonthEnd FROM brokerage.DailyPrices
),
holdings AS (
    SELECT m.MonthEnd, a.ClientID, o.SecurityID, SUM(e.ExecutedQuantity) AS Qty
    FROM months m
    JOIN brokerage.Executions e ON CAST(e.ExecutedAt AS date) <= m.MonthEnd
    JOIN brokerage.TradeOrders o ON o.OrderID = e.OrderID
    JOIN brokerage.BrokerageAccounts a ON a.AccountID = o.AccountID
    GROUP BY m.MonthEnd, a.ClientID, o.SecurityID
)
SELECT h.MonthEnd, COUNT(DISTINCT h.ClientID) AS Clients, SUM(h.Qty) AS Shares,
       CAST(SUM(h.Qty * p.ClosePrice) AS decimal(14,2)) AS MarketValue
FROM holdings h
JOIN brokerage.DailyPrices p ON p.SecurityID = h.SecurityID AND p.PriceDate = h.MonthEnd
GROUP BY h.MonthEnd
ORDER BY h.MonthEnd;
```

**Result on the full data:** 12 rows; the first 5:

| MonthEnd | Clients | Shares | MarketValue |
|---|---|---|---|
| 2024-01-31 | 20 | 1025 | 162746.67 |
| 2024-02-29 | 35 | 1940 | 269621.81 |
| 2024-03-31 | 42 | 3310 | 397255.56 |
| 2024-04-30 | 52 | 4435 | 499343.24 |
| 2024-05-31 | 59 | 5915 | 625545.78 |
