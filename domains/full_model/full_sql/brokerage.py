"""Ridgeline Securities: SQL questions on the full source system (all 18 tables). Built by full_sql_bank.py."""
B, I, A, E = 'Beginner', 'Intermediate', 'Advanced', 'Expert'

COMPANY = 'Ridgeline Securities'
INTRO = ('These questions use the whole Ridgeline source system, not only the five course tables: client suitability '
         'profiles and addresses, advisors and the history of who advised each account, account and security details, '
         'a full year of daily prices, commissions and regulatory fees on every fill, year-end positions, dividends, '
         'cash movements, retirement-account beneficiaries and the order status history. They are the questions a '
         'brokerage data team answers every week: fills against orders, weighted average prices, positions that must '
         'reconcile to executions, market value, dividends owed, advisor books and data-quality checks. Read the '
         '[full data dictionary](../../lakehouse/README.md) first: it states the business rules (for example, how '
         'commissions and dividends are computed) that the questions rely on.')

QUESTIONS = [
    # ------------------------------------------------------------------ Beginner
    dict(level=B, sub='Reference data', title='Securities by asset class and sector',
         q='Count the securities per `AssetClass` and `Sector` (from `SecurityDetails`). Order by asset class and '
           'count (largest first).',
         sql='''SELECT s.AssetClass, sd.Sector, COUNT(*) AS Securities
FROM brokerage.Securities s
JOIN brokerage.SecurityDetails sd ON sd.SecurityID = s.SecurityID
GROUP BY s.AssetClass, sd.Sector
ORDER BY s.AssetClass, Securities DESC, sd.Sector'''),
    dict(level=B, sub='Reference data', title='ETF expense ratios',
         q='Only ETFs have an expense ratio. List the ETFs with `Symbol`, `SecurityName`, `Sector` and '
           '`ExpenseRatioPercent`, cheapest first.',
         sql='''SELECT s.Symbol, s.SecurityName, sd.Sector, sd.ExpenseRatioPercent
FROM brokerage.Securities s
JOIN brokerage.SecurityDetails sd ON sd.SecurityID = s.SecurityID
WHERE s.AssetClass = 'ETF'
ORDER BY sd.ExpenseRatioPercent, s.Symbol''',
         expect=lambda d: len(d) == 25),
    dict(level=B, sub='Client profiles', title='Suitability mix',
         q='Count clients per `RiskTolerance` and `InvestmentObjective`.',
         sql='''SELECT RiskTolerance, InvestmentObjective, COUNT(*) AS Clients
FROM brokerage.ClientProfiles
GROUP BY RiskTolerance, InvestmentObjective
ORDER BY RiskTolerance, InvestmentObjective'''),
    dict(level=B, sub='Addresses', title='Primary address of every client',
         q='Show each client\'s primary address: `ClientName`, `City`, `State`, `PostalCode`, ordered by name.',
         sql='''SELECT c.ClientName, a.City, a.State, a.PostalCode
FROM brokerage.Clients c
JOIN brokerage.ClientAddresses a ON a.ClientID = c.ClientID AND a.IsPrimary = 1
ORDER BY c.ClientName''',
         expect=lambda d: len(d) == 100),
    dict(level=B, sub='Accounts', title='Account types',
         q='Per `AccountType` and `TaxTreatment`, the number of accounts and how many are margin-enabled.',
         sql='''SELECT AccountType, TaxTreatment, COUNT(*) AS Accounts,
       SUM(CASE WHEN MarginEnabled = 1 THEN 1 ELSE 0 END) AS MarginEnabled
FROM brokerage.AccountDetails
GROUP BY AccountType, TaxTreatment
ORDER BY AccountType'''),
    dict(level=B, sub='Advisors', title='Advisors per region',
         q='List the advisors per `Region` with their full name and hire date, longest-serving first within a region.',
         sql='''SELECT Region, CONCAT(FirstName, ' ', LastName) AS Advisor, HireDate
FROM brokerage.Advisors
ORDER BY Region, HireDate''',
         expect=lambda d: len(d) == 20),
    dict(level=B, sub='Orders', title='Orders by routing and status',
         q='`RoutingCategory` A = market, B = limit, C = scheduled. Count orders per category and `WorkflowStatus` '
           'with the total `EstimatedValue`.',
         sql='''SELECT RoutingCategory, WorkflowStatus, COUNT(*) AS Orders, SUM(EstimatedValue) AS EstimatedValue
FROM brokerage.TradeOrders
GROUP BY RoutingCategory, WorkflowStatus
ORDER BY RoutingCategory, WorkflowStatus'''),
    dict(level=B, sub='Executions', title='Fills per month',
         q='Per month of 2024, the number of executions, the shares executed and the notional '
           '(`ExecutedQuantity * ExecutionPrice`, two decimals).',
         sql='''SELECT MONTH(ExecutedAt) AS Month, COUNT(*) AS Fills, SUM(ExecutedQuantity) AS Shares,
       CAST(SUM(ExecutedQuantity * ExecutionPrice) AS decimal(14,2)) AS Notional
FROM brokerage.Executions
GROUP BY MONTH(ExecutedAt)
ORDER BY Month'''),
    dict(level=B, sub='Commissions', title='Charges by asset class',
         q='Join `Commissions` to the execution\'s security: per `AssetClass`, the fills, total commission and total '
           'regulatory fee.',
         sql='''SELECT s.AssetClass, COUNT(*) AS Fills, SUM(c.CommissionAmount) AS Commission, SUM(c.RegulatoryFee) AS RegulatoryFees
FROM brokerage.Commissions c
JOIN brokerage.Executions e ON e.ExecutionID = c.ExecutionID
JOIN brokerage.TradeOrders o ON o.OrderID = e.OrderID
JOIN brokerage.Securities s ON s.SecurityID = o.SecurityID
GROUP BY s.AssetClass
ORDER BY s.AssetClass'''),
    dict(level=B, sub='Prices', title='Year-end closing prices',
         q='Show the 2024-12-31 `ClosePrice` of every security: `Symbol` and `ClosePrice`, highest first.',
         sql='''SELECT s.Symbol, p.ClosePrice
FROM brokerage.DailyPrices p
JOIN brokerage.Securities s ON s.SecurityID = p.SecurityID
WHERE p.PriceDate = '2024-12-31'
ORDER BY p.ClosePrice DESC, s.Symbol''',
         expect=lambda d: len(d) == 50),
    dict(level=B, sub='Positions', title='Biggest positions',
         q='List the ten largest positions by `MarketValue`: account number, symbol, quantity, average cost and '
           'market value.',
         sql='''SELECT a.AccountNumber, s.Symbol, p.Quantity, p.AverageCost, p.MarketValue
FROM brokerage.Positions p
JOIN brokerage.BrokerageAccounts a ON a.AccountID = p.AccountID
JOIN brokerage.Securities s ON s.SecurityID = p.SecurityID
ORDER BY p.MarketValue DESC
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY'''),
    dict(level=B, sub='Dividends', title='Dividend calendar',
         q='Per dividend-paying security, the number of dividends in 2024 and the total amount per share (four '
           'decimals). Order by total, largest first.',
         sql='''SELECT s.Symbol, COUNT(*) AS Dividends, CAST(SUM(d.AmountPerShare) AS decimal(10,4)) AS AnnualPerShare
FROM brokerage.Dividends d
JOIN brokerage.Securities s ON s.SecurityID = d.SecurityID
GROUP BY s.Symbol
ORDER BY AnnualPerShare DESC'''),
    dict(level=B, sub='Cash', title='Cash movements by type',
         q='Per `TransactionType` in `CashTransactions`, the number of movements and the total amount.',
         sql='''SELECT TransactionType, COUNT(*) AS Movements, SUM(Amount) AS Amount
FROM brokerage.CashTransactions
GROUP BY TransactionType
ORDER BY TransactionType'''),
    dict(level=B, sub='Beneficiaries', title='Beneficiaries by relationship',
         q='Count the beneficiaries per `Relationship` and the number of distinct accounts they cover.',
         sql='''SELECT Relationship, COUNT(*) AS Beneficiaries, COUNT(DISTINCT AccountID) AS Accounts
FROM brokerage.AccountBeneficiaries
GROUP BY Relationship
ORDER BY Beneficiaries DESC'''),
    dict(level=B, sub='Status history', title='Order workflow steps',
         q='Count the rows of `TradeOrderStatusHistory` per `FromStatus` -> `ToStatus` (NULL `FromStatus` is the '
           'first step).',
         sql='''SELECT ISNULL(FromStatus, '(start)') AS FromStatus, ToStatus, COUNT(*) AS Changes
FROM brokerage.TradeOrderStatusHistory
GROUP BY FromStatus, ToStatus
ORDER BY Changes DESC'''),

    # ------------------------------------------------------------------ Intermediate
    dict(level=I, sub='Executions', title='Fill status from executions',
         q='Derive each order\'s fill status from its executions: `Filled` (executed = requested), `Partial` '
           '(some) or `Unfilled` (none). Count orders per `WorkflowStatus` and fill status.',
         sql='''WITH f AS (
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
ORDER BY WorkflowStatus, FillStatus''',
         expect=lambda d: d['Orders'].sum() == 240),
    dict(level=I, sub='Executions', title='Volume-weighted average price per order',
         q='For orders with more than one fill, return the number of fills, the requested and executed quantity, '
           'the quantity still open and the VWAP `SUM(qty * price) / SUM(qty)` (four decimals). Show the ten orders '
           'with the most quantity still open, then by reference.',
         sql='''SELECT o.OrderReference, o.WorkflowStatus, COUNT(*) AS Fills, o.RequestedQuantity,
       SUM(e.ExecutedQuantity) AS Executed, o.RequestedQuantity - SUM(e.ExecutedQuantity) AS OpenQuantity,
       CAST(SUM(e.ExecutedQuantity * e.ExecutionPrice) / SUM(e.ExecutedQuantity) AS decimal(12,4)) AS Vwap
FROM brokerage.Executions e
JOIN brokerage.TradeOrders o ON o.OrderID = e.OrderID
GROUP BY o.OrderReference, o.WorkflowStatus, o.RequestedQuantity
HAVING COUNT(*) > 1
ORDER BY OpenQuantity DESC, o.OrderReference
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY''',
         note='Average the price weighted by quantity, never AVG(ExecutionPrice): a 1-share fill must not weigh as '
              'much as a 100-share fill.'),
    dict(level=I, sub='Advisors', title='Current advisor of every account',
         q='The current advisor assignment has `EndDate` NULL. Per advisor, count the accounts they currently serve; '
           'include advisors with none.',
         sql='''SELECT CONCAT(ad.FirstName, ' ', ad.LastName) AS Advisor, ad.Region, COUNT(aa.AccountID) AS CurrentAccounts
FROM brokerage.Advisors ad
LEFT JOIN brokerage.AccountAdvisors aa ON aa.AdvisorID = ad.AdvisorID AND aa.EndDate IS NULL
GROUP BY ad.FirstName, ad.LastName, ad.Region
ORDER BY CurrentAccounts DESC, Advisor''',
         expect=lambda d: d['CurrentAccounts'].sum() == 100 and len(d) == 20),
    dict(level=I, sub='Advisors', title='Advisor changes',
         q='List the accounts that changed advisor: account number, old advisor, new advisor and the change date '
           '(the new assignment\'s `StartDate`).',
         sql='''SELECT a.AccountNumber, CONCAT(o.FirstName, ' ', o.LastName) AS OldAdvisor,
       CONCAT(n.FirstName, ' ', n.LastName) AS NewAdvisor, cur.StartDate AS ChangedOn
FROM brokerage.AccountAdvisors cur
JOIN brokerage.AccountAdvisors prev ON prev.AccountID = cur.AccountID AND prev.EndDate IS NOT NULL
JOIN brokerage.Advisors n ON n.AdvisorID = cur.AdvisorID
JOIN brokerage.Advisors o ON o.AdvisorID = prev.AdvisorID
JOIN brokerage.BrokerageAccounts a ON a.AccountID = cur.AccountID
WHERE cur.EndDate IS NULL
ORDER BY a.AccountNumber''',
         expect=lambda d: len(d) == 17),
    dict(level=I, sub='Advisors', title='Advisors serve their own region',
         q='Check the rule that advisors serve accounts in their own region: count the assignments where '
           '`Advisors.Region` differs from `BrokerageAccounts.Region`, out of all assignments.',
         sql='''SELECT COUNT(*) AS Assignments, SUM(CASE WHEN ad.Region <> a.Region THEN 1 ELSE 0 END) AS OutOfRegion
FROM brokerage.AccountAdvisors aa
JOIN brokerage.Advisors ad ON ad.AdvisorID = aa.AdvisorID
JOIN brokerage.BrokerageAccounts a ON a.AccountID = aa.AccountID''',
         expect=lambda d: int(d['OutOfRegion'][0]) == 0),
    dict(level=I, sub='Prices', title='Monthly returns',
         q='For each security, the 2024 return in percent from the first to the last close of the year (two '
           'decimals). Show the five best and use `FIRST_VALUE` / `LAST_VALUE` or two lookups.',
         sql='''WITH yr AS (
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
OFFSET 0 ROWS FETCH NEXT 5 ROWS ONLY'''),
    dict(level=I, sub='Prices', title='Fills inside the day range',
         q='Every execution price must lie between that day\'s `LowPrice` and `HighPrice`. Join each fill to the '
           'price row of its security and date, and count the fills checked and those outside the range.',
         sql='''SELECT COUNT(*) AS Fills,
       SUM(CASE WHEN e.ExecutionPrice < p.LowPrice OR e.ExecutionPrice > p.HighPrice THEN 1 ELSE 0 END) AS OutsideRange
FROM brokerage.Executions e
JOIN brokerage.TradeOrders o ON o.OrderID = e.OrderID
JOIN brokerage.DailyPrices p ON p.SecurityID = o.SecurityID AND p.PriceDate = CAST(e.ExecutedAt AS date)''',
         expect=lambda d: int(d['Fills'][0]) == 304 and int(d['OutsideRange'][0]) == 0),
    dict(level=I, sub='Cash', title='Advisory fees per account type',
         q='Per `AccountType`, the accounts charged advisory fees, the number of fee movements and the total fees.',
         sql='''SELECT ad.AccountType, COUNT(DISTINCT ct.AccountID) AS Accounts, COUNT(*) AS Fees, SUM(ct.Amount) AS Total
FROM brokerage.CashTransactions ct
JOIN brokerage.AccountDetails ad ON ad.AccountID = ct.AccountID
WHERE ct.TransactionType = 'AdvisoryFee'
GROUP BY ad.AccountType
ORDER BY ad.AccountType'''),
    dict(level=I, sub='Beneficiaries', title='Beneficiary shares per account',
         q='Rule: retirement accounts list beneficiaries whose shares sum to 100. Return per account type the accounts, '
           'the accounts with beneficiaries and the accounts whose shares do not sum to 100.',
         sql='''WITH b AS (SELECT AccountID, SUM(SharePercent) AS Total FROM brokerage.AccountBeneficiaries GROUP BY AccountID)
SELECT ad.AccountType, COUNT(*) AS Accounts, COUNT(b.AccountID) AS WithBeneficiaries,
       SUM(CASE WHEN b.Total <> 100 THEN 1 ELSE 0 END) AS BadTotals
FROM brokerage.AccountDetails ad
LEFT JOIN b ON b.AccountID = ad.AccountID
GROUP BY ad.AccountType
ORDER BY ad.AccountType'''),
    dict(level=I, sub='Client profiles', title='Age bands on 2024-12-31',
         q='Count clients per age band on 2024-12-31 (`18-34`, `35-49`, `50-64`, `65+`) using the exact age.',
         sql='''WITH a AS (
    SELECT DATEDIFF(year, DateOfBirth, CAST('2024-12-31' AS date))
           - CASE WHEN DATEADD(year, DATEDIFF(year, DateOfBirth, CAST('2024-12-31' AS date)), DateOfBirth) > CAST('2024-12-31' AS date)
                  THEN 1 ELSE 0 END AS Age
    FROM brokerage.ClientProfiles
)
SELECT CASE WHEN Age < 35 THEN '18-34' WHEN Age < 50 THEN '35-49' WHEN Age < 65 THEN '50-64' ELSE '65+' END AS AgeBand,
       COUNT(*) AS Clients
FROM a
GROUP BY CASE WHEN Age < 35 THEN '18-34' WHEN Age < 50 THEN '35-49' WHEN Age < 65 THEN '50-64' ELSE '65+' END
ORDER BY AgeBand'''),
    dict(level=I, sub='Status history', title='Latest status matches the order',
         q='For each order compare the latest history row\'s `ToStatus` with `TradeOrders.WorkflowStatus`. Return '
           'the orders checked and the mismatches.',
         sql='''WITH last AS (
    SELECT OrderID, ToStatus,
           ROW_NUMBER() OVER (PARTITION BY OrderID ORDER BY ChangedAt DESC, StatusHistoryID DESC) AS rn
    FROM brokerage.TradeOrderStatusHistory
)
SELECT COUNT(*) AS Checked, SUM(CASE WHEN l.ToStatus <> o.WorkflowStatus THEN 1 ELSE 0 END) AS Mismatches
FROM brokerage.TradeOrders o
JOIN last l ON l.OrderID = o.OrderID AND l.rn = 1''',
         expect=lambda d: int(d['Mismatches'][0]) == 0),
    dict(level=I, sub='Addresses', title='Mail sent to another state',
         q='Clients whose Mailing address is in a different state from their Home address: name, home state and '
           'mailing state.',
         sql='''SELECT c.ClientName, h.State AS HomeState, m.State AS MailState
FROM brokerage.Clients c
JOIN brokerage.ClientAddresses h ON h.ClientID = c.ClientID AND h.AddressType = 'Home'
JOIN brokerage.ClientAddresses m ON m.ClientID = c.ClientID AND m.AddressType = 'Mailing'
WHERE h.State <> m.State
ORDER BY c.ClientName'''),
    dict(level=I, sub='Positions', title='Holdings by sector',
         q='Year-end market value per `Sector`, with the number of positions and the share of the total market value '
           'in percent (one decimal). Largest first.',
         sql='''SELECT sd.Sector, COUNT(*) AS Positions, SUM(p.MarketValue) AS MarketValue,
       CAST(100.0 * SUM(p.MarketValue) / SUM(SUM(p.MarketValue)) OVER () AS decimal(5,1)) AS SharePct
FROM brokerage.Positions p
JOIN brokerage.SecurityDetails sd ON sd.SecurityID = p.SecurityID
GROUP BY sd.Sector
ORDER BY MarketValue DESC'''),
    dict(level=I, sub='Positions', title='Clients without holdings',
         q='Which clients hold nothing at year-end? Use a LEFT JOIN from `Clients` through their accounts to '
           '`Positions`; return the count per `RiskTolerance` of clients with and without positions.',
         sql='''WITH held AS (
    SELECT DISTINCT a.ClientID FROM brokerage.Positions p JOIN brokerage.BrokerageAccounts a ON a.AccountID = p.AccountID
)
SELECT cp.RiskTolerance, COUNT(held.ClientID) AS WithPositions, COUNT(*) - COUNT(held.ClientID) AS WithoutPositions
FROM brokerage.ClientProfiles cp
LEFT JOIN held ON held.ClientID = cp.ClientID
GROUP BY cp.RiskTolerance
ORDER BY cp.RiskTolerance''',
         expect=lambda d: (d['WithPositions'] + d['WithoutPositions']).sum() == 100),
    dict(level=I, sub='Dividends', title='Dividend income per client',
         q='Total Dividend cash per client in 2024 (via the account), the number of dividend payments and the '
           'number of securities that paid. Show the ten largest.',
         sql='''SELECT c.ClientName, COUNT(*) AS Payments, COUNT(DISTINCT ct.SecurityID) AS Securities, SUM(ct.Amount) AS DividendIncome
FROM brokerage.CashTransactions ct
JOIN brokerage.BrokerageAccounts a ON a.AccountID = ct.AccountID
JOIN brokerage.Clients c ON c.ClientID = a.ClientID
WHERE ct.TransactionType = 'Dividend'
GROUP BY c.ClientName
ORDER BY DividendIncome DESC, c.ClientName
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY'''),

    # ------------------------------------------------------------------ Advanced
    dict(level=A, sub='Reconciliation', title='Fills never exceed the order',
         q='Cross-row rule: the total executed quantity of an order must not exceed `RequestedQuantity`, and Closed '
           'orders must be fully filled. Return the orders checked, the overfills and the Closed orders that are not '
           'fully filled.',
         sql='''WITH f AS (
    SELECT o.OrderID, o.WorkflowStatus, o.RequestedQuantity, ISNULL(SUM(e.ExecutedQuantity), 0) AS Filled
    FROM brokerage.TradeOrders o
    LEFT JOIN brokerage.Executions e ON e.OrderID = o.OrderID
    GROUP BY o.OrderID, o.WorkflowStatus, o.RequestedQuantity
)
SELECT COUNT(*) AS Orders,
       SUM(CASE WHEN Filled > RequestedQuantity THEN 1 ELSE 0 END) AS Overfilled,
       SUM(CASE WHEN WorkflowStatus = 'Closed' AND Filled <> RequestedQuantity THEN 1 ELSE 0 END) AS ClosedNotFilled
FROM f''',
         expect=lambda d: int(d['Overfilled'][0]) == 0 and int(d['ClosedNotFilled'][0]) == 0),
    dict(level=A, sub='Reconciliation', title='Positions reconcile to executions',
         q='Rebuild every position from the executions: quantity = sum of executed quantity per account and security, '
           'average cost = quantity-weighted price. Compare with `Positions` and return the positions checked, '
           'quantity mismatches and average-cost differences above one cent.',
         sql='''WITH rebuilt AS (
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
LEFT JOIN rebuilt r ON r.AccountID = p.AccountID AND r.SecurityID = p.SecurityID''',
         expect=lambda d: int(d['QuantityMismatches'][0]) == 0),
    dict(level=A, sub='Reconciliation', title='Market value at the year-end close',
         q='Rule: `MarketValue = Quantity * ClosePrice on 2024-12-31`. Return the positions checked and the largest '
           'absolute difference (two decimals).',
         sql='''SELECT COUNT(*) AS Positions,
       CAST(MAX(ABS(p.Quantity * pr.ClosePrice - p.MarketValue)) AS decimal(10,2)) AS LargestDifference
FROM brokerage.Positions p
JOIN brokerage.DailyPrices pr ON pr.SecurityID = p.SecurityID AND pr.PriceDate = '2024-12-31\'''',
         expect=lambda d: float(d['LargestDifference'][0]) <= 0.01),
    dict(level=A, sub='Commissions', title='Commission rule audit',
         q='Rule: ETFs trade commission-free; stocks pay 0.05% of notional with a 1.00 minimum. Recompute the '
           'commission of every fill and return the fills checked and those that differ by more than one cent, per '
           'asset class.',
         sql='''SELECT s.AssetClass, COUNT(*) AS Fills,
       SUM(CASE WHEN ABS(c.CommissionAmount -
                CASE WHEN s.AssetClass = 'ETF' THEN 0
                     WHEN 0.0005 * e.ExecutedQuantity * e.ExecutionPrice < 1 THEN 1
                     ELSE ROUND(0.0005 * e.ExecutedQuantity * e.ExecutionPrice, 2) END) > 0.01 THEN 1 ELSE 0 END) AS Differences
FROM brokerage.Commissions c
JOIN brokerage.Executions e ON e.ExecutionID = c.ExecutionID
JOIN brokerage.TradeOrders o ON o.OrderID = e.OrderID
JOIN brokerage.Securities s ON s.SecurityID = o.SecurityID
GROUP BY s.AssetClass
ORDER BY s.AssetClass''',
         expect=lambda d: d['Differences'].sum() == 0),
    dict(level=A, sub='Positions', title='Unrealized gain per account',
         q='Unrealized gain = market value minus cost (`Quantity * AverageCost`). Per account: positions, cost, '
           'market value, gain and gain in percent (two decimals). Show the five best and the five worst accounts.',
         sql='''WITH acct AS (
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
ORDER BY GainPct DESC'''),
    dict(level=A, sub='Dividends', title='Dividends owed versus paid',
         q='Rule: dividend cash = shares held **before** the ex-date x `AmountPerShare`, paid on `PayDate`. Rebuild '
           'the shares held per account and security from fills executed before each ex-date, compute the amount '
           'owed, and compare it with the Dividend rows in `CashTransactions` (same account, security and pay date). '
           'Return the dividends owed, the cash rows matched and the differences above one cent.',
         sql='''WITH owed AS (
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
      AND ct.TransactionType = 'Dividend\'''',
         note='Shares bought on or after the ex-date do not earn that dividend: the filter on ExecutedAt < ExDate is '
              'the whole question.'),
    dict(level=A, sub='Cash', title='Funded before the first trade',
         q='Rule: an account is funded (first Deposit) before its first execution. Per account with fills, compare the '
           'first deposit date with the first fill date and return the accounts checked and the violations.',
         sql='''WITH dep AS (SELECT AccountID, MIN(TransactionDate) AS FirstDeposit FROM brokerage.CashTransactions
             WHERE TransactionType = 'Deposit' GROUP BY AccountID),
     fill AS (SELECT o.AccountID, MIN(CAST(e.ExecutedAt AS date)) AS FirstFill
              FROM brokerage.Executions e JOIN brokerage.TradeOrders o ON o.OrderID = e.OrderID GROUP BY o.AccountID)
SELECT COUNT(*) AS Accounts,
       SUM(CASE WHEN dep.FirstDeposit IS NULL OR dep.FirstDeposit > fill.FirstFill THEN 1 ELSE 0 END) AS Violations
FROM fill
LEFT JOIN dep ON dep.AccountID = fill.AccountID''',
         expect=lambda d: int(d['Violations'][0]) == 0),
    dict(level=A, sub='Cash', title='Cash balance per account',
         q='Cash balance = deposits + dividends - advisory fees - the cost of fills (notional + commission + '
           'regulatory fee). Per account return each part and the balance; show the ten lowest balances.',
         sql='''WITH c AS (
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
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY'''),
    dict(level=A, sub='Prices', title='Moving average and volatility',
         q='For the security with the highest 2024 volume, compute the 20-day moving average of `ClosePrice` with a '
           'window function and return the last ten days of December with the close, the moving average (four '
           'decimals) and the day-over-day change in percent (two decimals, `LAG`).',
         sql='''WITH top1 AS (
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
ORDER BY PriceDate''',
         expect=lambda d: len(d) == 10),
    dict(level=A, sub='Advisors', title='Advisor book as of a date',
         q='Type-2 history: the advisor of an account on a date is the row with `StartDate <= date` and (`EndDate` '
           'NULL or `>= date`). Per advisor, count the accounts they served on 2024-03-31 and on 2024-12-31.',
         sql='''SELECT CONCAT(ad.FirstName, ' ', ad.LastName) AS Advisor,
       SUM(CASE WHEN aa.StartDate <= '2024-03-31' AND (aa.EndDate IS NULL OR aa.EndDate >= '2024-03-31') THEN 1 ELSE 0 END) AS AccountsMar31,
       SUM(CASE WHEN aa.StartDate <= '2024-12-31' AND (aa.EndDate IS NULL OR aa.EndDate >= '2024-12-31') THEN 1 ELSE 0 END) AS AccountsDec31
FROM brokerage.Advisors ad
LEFT JOIN brokerage.AccountAdvisors aa ON aa.AdvisorID = ad.AdvisorID
GROUP BY ad.FirstName, ad.LastName
ORDER BY AccountsDec31 DESC, Advisor''',
         expect=lambda d: d['AccountsMar31'].sum() == 100 and d['AccountsDec31'].sum() == 100),
    dict(level=A, sub='Status history', title='Submission to first fill',
         q='Minutes from an order\'s `SubmittedAt` to its first execution, per routing category: orders, average '
           'minutes (one decimal) and maximum.',
         sql='''WITH first_fill AS (SELECT OrderID, MIN(ExecutedAt) AS FirstFill FROM brokerage.Executions GROUP BY OrderID)
SELECT o.RoutingCategory, COUNT(*) AS Orders,
       CAST(AVG(1.0 * DATEDIFF(minute, o.SubmittedAt, f.FirstFill)) AS decimal(8,1)) AS AvgMinutes,
       MAX(DATEDIFF(minute, o.SubmittedAt, f.FirstFill)) AS MaxMinutes
FROM brokerage.TradeOrders o
JOIN first_fill f ON f.OrderID = o.OrderID
GROUP BY o.RoutingCategory
ORDER BY o.RoutingCategory'''),
    dict(level=A, sub='Suitability', title='Suitability exceptions',
         q='Compliance flags Conservative clients holding stocks worth more than 50% of their portfolio. Per such '
           'client return the stock value, total value and stock share in percent (one decimal), highest first.',
         sql='''WITH v AS (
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
ORDER BY StockPct DESC, c.ClientName'''),
    dict(level=A, sub='Data quality', title='Data-quality sweep',
         q='One query, one row per rule with its violations: one primary address per client; retirement accounts are '
           'tax-deferred and never margin-enabled; one current advisor per account; only ETFs have an expense ratio; '
           '`ClientSince` = the earliest account `OpenedDate`; beneficiaries only on retirement accounts.',
         sql='''SELECT 'one primary address' AS RuleName, COUNT(*) AS Violations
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
WHERE ad.AccountType <> 'Retirement\'''',
         expect=lambda d: d['Violations'].sum() == 0 and len(d) == 6,
         note='SQL Server cannot compare two conditions with <>, so "ETF if and only if it has an expense ratio" '
              'is written as two ANDed cases joined by OR.'),
    dict(level=A, sub='Prices', title='Largest daily moves',
         q='Across all securities, find the ten largest day-over-day close moves in absolute percent (`LAG` per '
           'security): symbol, date, previous close, close and the change in percent (two decimals).',
         sql='''WITH p AS (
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
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY'''),
    dict(level=A, sub='Positions', title='Concentration risk',
         q='Flag accounts where one position is more than 40% of the account\'s market value. Use a window `SUM` '
           'over the account; return account number, symbol, the position value, the account value and the share '
           'in percent (one decimal), largest share first.',
         sql='''WITH p AS (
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
ORDER BY SharePct DESC, a.AccountNumber''',
         note='Accounts with a single position are 100% concentrated by definition; the filter Positions > 1 keeps '
              'the report about real concentration choices.'),

    # ------------------------------------------------------------------ Expert
    dict(level=E, sub='Reporting layer', title='An order fact view',
         q='''Create the view `brokerage.vw_OrderFact` with **one row per order**: `OrderID`, `OrderDate`,
`RoutingCategory`, `WorkflowStatus`, `AccountID`, `ClientID`, `Symbol`, `AssetClass`, `RequestedQuantity`,
`FilledQuantity`, `FillStatus` (Filled, Partial, Unfilled), `Vwap` (NULL when unfilled), `Notional`, `Commission`,
`RegulatoryFees` and `CurrentAdvisorID`. Then query it: per `AssetClass` and `FillStatus`, the orders, the notional
and the charges.

Acceptance checks: the view has exactly 240 rows; the query returns {rows} rows, and the first one is: {first}.''',
         sql=['''CREATE VIEW brokerage.vw_OrderFact AS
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
LEFT JOIN brokerage.AccountAdvisors aa ON aa.AccountID = o.AccountID AND aa.EndDate IS NULL''',
              '''SELECT AssetClass, FillStatus, COUNT(*) AS Orders, CAST(SUM(Notional) AS decimal(14,2)) AS Notional,
       CAST(SUM(Commission + RegulatoryFees) AS decimal(10,2)) AS Charges,
       (SELECT COUNT(*) FROM brokerage.vw_OrderFact) AS ViewRows
FROM brokerage.vw_OrderFact
GROUP BY AssetClass, FillStatus
ORDER BY AssetClass, FillStatus'''],
         expect=lambda d: (d['ViewRows'] == 240).all() and d['Orders'].sum() == 240,
         note='Executions and commissions are aggregated to one row per order before the join; only the current '
              'advisor row (EndDate NULL) is joined, so accounts that changed advisor do not double.'),
    dict(level=E, sub='Performance', title='Advisor book of business',
         q='''Per **current** advisor: clients, accounts, year-end market value, unrealized gain, advisory fees
collected in 2024 and the fee as a percent of market value (two decimals). Rank the advisors by market value within
their region (`RANK()`), and return every advisor.

Acceptance checks: {rows} rows; the first is {first}.''',
         sql='''WITH cur AS (SELECT AccountID, AdvisorID FROM brokerage.AccountAdvisors WHERE EndDate IS NULL),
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
ORDER BY ad.Region, RegionRank, Advisor''',
         expect=lambda d: len(d) == 20 and d['Accounts'].sum() == 100),
    dict(level=E, sub='Reconciliation', title='Account statement for December',
         q='''Produce a December 2024 statement line per account: cash flows in the month (deposits, dividends, fees),
trade cost of December fills (notional + charges), December fills count, and the year-end market value. Show only
accounts with any December activity, ordered by account number.

Acceptance checks: {rows} rows; the first is {first}.''',
         sql='''WITH c AS (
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
ORDER BY a.AccountNumber''',
         note='Filter timestamps with a half-open range (>= Dec 1 and < Jan 1) so fills late on Dec 31 are kept.'),
    dict(level=E, sub='Performance', title='Best execution report',
         q='''For each filled order, compare the VWAP with that day's typical price `(High + Low + Close) / 3` of the
security. Per routing category, return the filled orders, the average slippage in basis points (one decimal:
`10000 * (Vwap - Typical) / Typical`), the share of orders filled **better** than the typical price (one decimal) and
the worst slippage (one decimal). Use the date of the first fill.

Acceptance checks: {rows} rows; the first is {first}.''',
         sql='''WITH f AS (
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
ORDER BY RoutingCategory''',
         note='For a buy, paying less than the typical price is good: negative slippage is better.'),
    dict(level=E, sub='Positions', title='Month-end portfolio value',
         q='''Rebuild each client's holdings at **every month-end of 2024** from the fills executed on or before that
day, and value them at that day's close (`EOMONTH`). Return per month the clients holding anything, the total shares
and the total market value (two decimals). The December value must equal the sum of `Positions.MarketValue`.

Acceptance checks: {rows} rows; the first is {first}.''',
         sql='''WITH months AS (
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
ORDER BY h.MonthEnd''',
         expect=lambda d: len(d) == 12),
]
