"""Harborstone Bank: SQL questions on the full source system (all 19 tables). Built by full_sql_bank.py."""
B, I, A, E = 'Beginner', 'Intermediate', 'Advanced', 'Expert'

COMPANY = 'Harborstone Bank'
INTRO = ('These questions use the whole Harborstone source system, not only the five course tables: branch staff and '
         'their managers, customer KYC profiles, addresses and quarterly credit scores, the product catalog, account '
         'details and joint holders, debit and credit cards with their merchant transactions, loan terms, monthly '
         'loan payments and collateral, and the transaction status history. They are the questions a bank data team '
         'answers every week: balances that must reconcile, delinquency, loan-to-value, card spend and fraud, KYC '
         'gaps and customer 360 views. Read the [full data dictionary](../../lakehouse/README.md) first: it states '
         'the business rules (for example, how `CurrentBalance` is computed) that the questions rely on.')

QUESTIONS = [
    # ------------------------------------------------------------------ Beginner
    dict(level=B, sub='Reference data', title='Product catalog',
         q='List the products with `ProductCode`, `ProductName`, `ProductCategory`, `BaseRatePercent` and '
           '`IsSecured`, ordered by category and then rate (highest first).',
         sql='''SELECT ProductCode, ProductName, ProductCategory, BaseRatePercent, IsSecured
FROM banking.Products
ORDER BY ProductCategory, BaseRatePercent DESC''',
         expect=lambda d: len(d) == 9),
    dict(level=B, sub='Staff', title='Staff by job title',
         q='Count the employees per `JobTitle` and `EmploymentStatus`. Order by job title and status.',
         sql='''SELECT JobTitle, EmploymentStatus, COUNT(*) AS Employees
FROM banking.Employees
GROUP BY JobTitle, EmploymentStatus
ORDER BY JobTitle, EmploymentStatus'''),
    dict(level=B, sub='Customer profiles', title='KYC status and risk',
         q='`CustomerProfiles` is one row per customer. Count customers per `KycStatus` and `RiskRating`.',
         sql='''SELECT KycStatus, RiskRating, COUNT(*) AS Customers
FROM banking.CustomerProfiles
GROUP BY KycStatus, RiskRating
ORDER BY KycStatus, RiskRating'''),
    dict(level=B, sub='Addresses', title='Primary address of every customer',
         q='Show each customer\'s primary address: `CustomerName`, `Line1`, `City`, `State`, `PostalCode`. Order by '
           'customer name.',
         sql='''SELECT c.CustomerName, a.Line1, a.City, a.State, a.PostalCode
FROM banking.Customers c
JOIN banking.CustomerAddresses a ON a.CustomerID = c.CustomerID AND a.IsPrimary = 1
ORDER BY c.CustomerName''',
         expect=lambda d: len(d) == 100),
    dict(level=B, sub='Accounts', title='Accounts by product',
         q='Join `AccountProfiles` to `Products`: per product, the number of accounts and the total '
           '`CurrentBalance`. Largest balance first.',
         sql='''SELECT p.ProductName, COUNT(*) AS Accounts, SUM(ap.CurrentBalance) AS TotalBalance
FROM banking.AccountProfiles ap
JOIN banking.Products p ON p.ProductID = ap.ProductID
GROUP BY p.ProductName
ORDER BY TotalBalance DESC'''),
    dict(level=B, sub='Accounts', title='Accounts per branch city',
         q='Count the accounts per branch `City`, largest first, then city.',
         sql='''SELECT b.City, COUNT(*) AS Accounts
FROM banking.Accounts a
JOIN banking.Branches b ON b.BranchID = a.BranchID
GROUP BY b.City
ORDER BY Accounts DESC, b.City'''),
    dict(level=B, sub='Transactions', title='Transactions by type and status',
         q='`TransactionType` A = credit, B = debit, C = fee. Count the transactions and total `Amount` per type and '
           'status.',
         sql='''SELECT TransactionType, Status, COUNT(*) AS Transactions, SUM(Amount) AS Amount
FROM banking.Transactions
GROUP BY TransactionType, Status
ORDER BY TransactionType, Status'''),
    dict(level=B, sub='Cards', title='Cards by type and status',
         q='Count the cards per `CardType` and `CardStatus`, with the total `CreditLimit` (NULL for debit cards).',
         sql='''SELECT CardType, CardStatus, COUNT(*) AS Cards, SUM(CreditLimit) AS TotalCreditLimit
FROM banking.Cards
GROUP BY CardType, CardStatus
ORDER BY CardType, CardStatus'''),
    dict(level=B, sub='Cards', title='Merchants per category',
         q='Count the merchants per `MerchantCategory` and show one `CategoryCode` example (the smallest). Order by '
           'category.',
         sql='''SELECT MerchantCategory, COUNT(*) AS Merchants, MIN(CategoryCode) AS ExampleCode
FROM banking.Merchants
GROUP BY MerchantCategory
ORDER BY MerchantCategory'''),
    dict(level=B, sub='Card transactions', title='Authorizations',
         q='Count card transactions per `AuthorizationStatus`, with the total amount and the number flagged as fraud.',
         sql='''SELECT AuthorizationStatus, COUNT(*) AS Transactions, SUM(Amount) AS Amount,
       SUM(CASE WHEN IsFraudFlagged = 1 THEN 1 ELSE 0 END) AS FraudFlagged
FROM banking.CardTransactions
GROUP BY AuthorizationStatus
ORDER BY AuthorizationStatus'''),
    dict(level=B, sub='Loans', title='Loan book by term',
         q='Join `Loans` to `LoanTerms`: per `TermMonths`, the number of loans, total principal and average annual '
           'rate (two decimals).',
         sql='''SELECT lt.TermMonths, COUNT(*) AS Loans, SUM(l.Principal) AS Principal,
       CAST(AVG(l.AnnualRate) AS decimal(5,2)) AS AvgRate
FROM banking.Loans l
JOIN banking.LoanTerms lt ON lt.LoanID = l.LoanID
GROUP BY lt.TermMonths
ORDER BY lt.TermMonths'''),
    dict(level=B, sub='Loan payments', title='Payment outcomes',
         q='Count the 2024 loan instalments per `PaymentStatus` (OnTime, Late, Missed) with the amount due and the '
           'amount paid.',
         sql='''SELECT PaymentStatus, COUNT(*) AS Instalments, SUM(AmountDue) AS AmountDue, SUM(AmountPaid) AS AmountPaid
FROM banking.LoanPayments
GROUP BY PaymentStatus
ORDER BY PaymentStatus'''),
    dict(level=B, sub='Collateral', title='Collateral by type',
         q='Per `CollateralType`, the number of items and the total and average `AppraisedValue` (average rounded '
           'to whole dollars).',
         sql='''SELECT CollateralType, COUNT(*) AS Items, SUM(AppraisedValue) AS TotalValue,
       CAST(AVG(AppraisedValue) AS decimal(12,0)) AS AvgValue
FROM banking.LoanCollateral
GROUP BY CollateralType
ORDER BY CollateralType'''),
    dict(level=B, sub='Credit scores', title='Score distribution by quarter',
         q='For each `ScoreDate`, the number of scores and the minimum, average (whole number) and maximum `Score`.',
         sql='''SELECT ScoreDate, COUNT(*) AS Scores, MIN(Score) AS MinScore, CAST(AVG(1.0 * Score) AS decimal(5,0)) AS AvgScore,
       MAX(Score) AS MaxScore
FROM banking.CreditScores
GROUP BY ScoreDate
ORDER BY ScoreDate'''),
    dict(level=B, sub='Status history', title='Transaction workflow steps',
         q='`TransactionStatusHistory` records each step of a transaction\'s workflow. Count the rows per '
           '`FromStatus` -> `ToStatus` pair (a NULL `FromStatus` is the first step).',
         sql='''SELECT ISNULL(FromStatus, '(start)') AS FromStatus, ToStatus, COUNT(*) AS Changes
FROM banking.TransactionStatusHistory
GROUP BY FromStatus, ToStatus
ORDER BY Changes DESC'''),

    # ------------------------------------------------------------------ Intermediate
    dict(level=I, sub='Staff', title='Who reports to whom',
         q='List every employee with a manager: `EmployeeName` (first and last name), `JobTitle`, `ManagerName` and '
           'the branch name. Self-join `Employees` on `ManagerEmployeeID`. Order by branch and employee name; show '
           'only active staff.',
         sql='''SELECT b.BranchName, CONCAT(e.FirstName, ' ', e.LastName) AS EmployeeName, e.JobTitle,
       CONCAT(m.FirstName, ' ', m.LastName) AS ManagerName
FROM banking.Employees e
JOIN banking.Employees m ON m.EmployeeID = e.ManagerEmployeeID
JOIN banking.Branches b ON b.BranchID = e.BranchID
WHERE e.EmploymentStatus = 'Active'
ORDER BY b.BranchName, EmployeeName'''),
    dict(level=I, sub='Staff', title='Branch headcount',
         q='Per branch: active staff, staff on leave and terminated staff, and the branch manager\'s name. Order by '
           'active staff (largest first), then branch name.',
         sql='''SELECT b.BranchName,
       SUM(CASE WHEN e.EmploymentStatus = 'Active' THEN 1 ELSE 0 END) AS Active,
       SUM(CASE WHEN e.EmploymentStatus = 'OnLeave' THEN 1 ELSE 0 END) AS OnLeave,
       SUM(CASE WHEN e.EmploymentStatus = 'Terminated' THEN 1 ELSE 0 END) AS Terminated,
       MAX(CASE WHEN e.ManagerEmployeeID IS NULL THEN CONCAT(e.FirstName, ' ', e.LastName) END) AS BranchManager
FROM banking.Branches b
JOIN banking.Employees e ON e.BranchID = b.BranchID
GROUP BY b.BranchName
ORDER BY Active DESC, b.BranchName'''),
    dict(level=I, sub='Credit scores', title='Latest credit score per customer',
         q='Use `ROW_NUMBER()` to keep each customer\'s latest score. Return `CustomerName`, `ScoreDate`, `Bureau` and '
           '`Score`, lowest score first (ties by name).',
         sql='''WITH s AS (
    SELECT cs.*, ROW_NUMBER() OVER (PARTITION BY cs.CustomerID ORDER BY cs.ScoreDate DESC, cs.CreditScoreID DESC) AS rn
    FROM banking.CreditScores cs
)
SELECT c.CustomerName, s.ScoreDate, s.Bureau, s.Score
FROM s
JOIN banking.Customers c ON c.CustomerID = s.CustomerID
WHERE s.rn = 1
ORDER BY s.Score, c.CustomerName''',
         expect=lambda d: len(d) == 100),
    dict(level=I, sub='Credit scores', title='Score change over the year',
         q='For each customer compare the first and the last score of 2024. Count customers whose score went up, '
           'down or stayed the same, with the average change (one decimal).',
         sql='''WITH firstlast AS (
    SELECT CustomerID,
           MAX(CASE WHEN rn_first = 1 THEN Score END) AS FirstScore,
           MAX(CASE WHEN rn_last = 1 THEN Score END) AS LastScore
    FROM (SELECT CustomerID, Score,
                 ROW_NUMBER() OVER (PARTITION BY CustomerID ORDER BY ScoreDate) AS rn_first,
                 ROW_NUMBER() OVER (PARTITION BY CustomerID ORDER BY ScoreDate DESC) AS rn_last
          FROM banking.CreditScores) x
    GROUP BY CustomerID
)
SELECT CASE WHEN LastScore > FirstScore THEN 'Up' WHEN LastScore < FirstScore THEN 'Down' ELSE 'Same' END AS Direction,
       COUNT(*) AS Customers, CAST(AVG(1.0 * (LastScore - FirstScore)) AS decimal(6,1)) AS AvgChange
FROM firstlast
GROUP BY CASE WHEN LastScore > FirstScore THEN 'Up' WHEN LastScore < FirstScore THEN 'Down' ELSE 'Same' END
ORDER BY Direction'''),
    dict(level=I, sub='Account holders', title='Joint accounts',
         q='List the accounts with more than one holder: `AccountNumber`, the holders\' names in one column (primary '
           'first) and the total `OwnershipPercent` (must be 100).',
         sql='''SELECT a.AccountNumber,
       STRING_AGG(CONCAT(c.CustomerName, ' (', ah.HolderRole, ')'), ', ') WITHIN GROUP (ORDER BY ah.HolderRole DESC) AS Holders,
       SUM(ah.OwnershipPercent) AS TotalOwnership
FROM banking.AccountHolders ah
JOIN banking.Accounts a ON a.AccountID = ah.AccountID
JOIN banking.Customers c ON c.CustomerID = ah.CustomerID
GROUP BY a.AccountNumber
HAVING COUNT(*) > 1
ORDER BY a.AccountNumber''',
         expect=lambda d: (d['TotalOwnership'] == 100).all() and len(d) == 20),
    dict(level=I, sub='Card transactions', title='Card spend by merchant category',
         q='Approved card spend per `MerchantCategory`: transactions, total amount and average ticket (two '
           'decimals). Declined authorizations are not spend. Largest total first.',
         sql='''SELECT m.MerchantCategory, COUNT(*) AS Transactions, SUM(ct.Amount) AS Spend,
       CAST(AVG(ct.Amount) AS decimal(10,2)) AS AvgTicket
FROM banking.CardTransactions ct
JOIN banking.Merchants m ON m.MerchantID = ct.MerchantID
WHERE ct.AuthorizationStatus = 'Approved'
GROUP BY m.MerchantCategory
ORDER BY Spend DESC'''),
    dict(level=I, sub='Card transactions', title='Debit versus credit card spend by month',
         q='Approved spend per month of 2024 split into debit and credit cards: `Month`, `DebitSpend`, `CreditSpend`.',
         sql='''SELECT MONTH(ct.TransactionAt) AS Month,
       SUM(CASE WHEN cd.CardType = 'Debit' THEN ct.Amount ELSE 0 END) AS DebitSpend,
       SUM(CASE WHEN cd.CardType = 'Credit' THEN ct.Amount ELSE 0 END) AS CreditSpend
FROM banking.CardTransactions ct
JOIN banking.Cards cd ON cd.CardID = ct.CardID
WHERE ct.AuthorizationStatus = 'Approved'
GROUP BY MONTH(ct.TransactionAt)
ORDER BY Month''',
         expect=lambda d: len(d) == 12),
    dict(level=I, sub='Loan payments', title='Delinquency rate per loan product',
         q='Per loan product (`ProductName` via `LoanTerms`), the instalments due, how many were Late or Missed and '
           'the delinquency rate in percent (one decimal). Highest rate first.',
         sql='''SELECT p.ProductName, COUNT(*) AS Instalments,
       SUM(CASE WHEN lp.PaymentStatus IN ('Late', 'Missed') THEN 1 ELSE 0 END) AS Delinquent,
       CAST(100.0 * SUM(CASE WHEN lp.PaymentStatus IN ('Late', 'Missed') THEN 1 ELSE 0 END) / COUNT(*) AS decimal(5,1)) AS DelinquencyPct
FROM banking.LoanPayments lp
JOIN banking.LoanTerms lt ON lt.LoanID = lp.LoanID
JOIN banking.Products p ON p.ProductID = lt.ProductID
GROUP BY p.ProductName
ORDER BY DelinquencyPct DESC'''),
    dict(level=I, sub='Loan payments', title='Days late',
         q='For Late instalments, the days between `DueDate` and `PaidDate`: count, average (one decimal), minimum '
           'and maximum.',
         sql='''SELECT COUNT(*) AS LateInstalments,
       CAST(AVG(1.0 * DATEDIFF(day, DueDate, PaidDate)) AS decimal(5,1)) AS AvgDaysLate,
       MIN(DATEDIFF(day, DueDate, PaidDate)) AS MinDays, MAX(DATEDIFF(day, DueDate, PaidDate)) AS MaxDays
FROM banking.LoanPayments
WHERE PaymentStatus = 'Late\''''),
    dict(level=I, sub='Collateral', title='Loan-to-value',
         q='For secured loans, loan-to-value = `Principal / AppraisedValue`. Return `LoanReference`, `CollateralType`, '
           '`Principal`, `AppraisedValue` and `LtvPct` (one decimal), highest LTV first; only loans above 80%.',
         sql='''SELECT l.LoanReference, lc.CollateralType, l.Principal, lc.AppraisedValue,
       CAST(100.0 * l.Principal / lc.AppraisedValue AS decimal(6,1)) AS LtvPct
FROM banking.Loans l
JOIN banking.LoanCollateral lc ON lc.LoanID = l.LoanID
WHERE 100.0 * l.Principal / lc.AppraisedValue > 80
ORDER BY LtvPct DESC, l.LoanReference'''),
    dict(level=I, sub='Collateral', title='Loans without collateral',
         q='Secured products need collateral. List the loans of a secured product (`Products.IsSecured = 1`) with no '
           '`LoanCollateral` row, and count the unsecured (personal) loans that correctly have none.',
         sql='''SELECT p.ProductName, p.IsSecured,
       SUM(CASE WHEN lc.LoanID IS NULL THEN 1 ELSE 0 END) AS WithoutCollateral, COUNT(*) AS Loans
FROM banking.LoanTerms lt
JOIN banking.Products p ON p.ProductID = lt.ProductID
LEFT JOIN banking.LoanCollateral lc ON lc.LoanID = lt.LoanID
GROUP BY p.ProductName, p.IsSecured
ORDER BY p.ProductName'''),
    dict(level=I, sub='Customer profiles', title='Age bands on 2024-12-31',
         q='Count customers per age band on 2024-12-31 (`18-29`, `30-44`, `45-64`, `65+`), using the exact age '
           '(birthday already reached or not).',
         sql='''WITH a AS (
    SELECT DATEDIFF(year, DateOfBirth, CAST('2024-12-31' AS date))
           - CASE WHEN DATEADD(year, DATEDIFF(year, DateOfBirth, CAST('2024-12-31' AS date)), DateOfBirth) > CAST('2024-12-31' AS date)
                  THEN 1 ELSE 0 END AS Age
    FROM banking.CustomerProfiles
)
SELECT CASE WHEN Age < 30 THEN '18-29' WHEN Age < 45 THEN '30-44' WHEN Age < 65 THEN '45-64' ELSE '65+' END AS AgeBand,
       COUNT(*) AS Customers
FROM a
GROUP BY CASE WHEN Age < 30 THEN '18-29' WHEN Age < 45 THEN '30-44' WHEN Age < 65 THEN '45-64' ELSE '65+' END
ORDER BY AgeBand''',
         note='DATEDIFF(year, ...) counts year boundaries, not birthdays: subtract one when the birthday falls after '
              'the reference date.'),
    dict(level=I, sub='Status history', title='Latest status matches the transaction',
         q='For each transaction take the latest history row and compare its `ToStatus` with `Transactions.Status`. '
           'Return the number of transactions checked and the number that disagree.',
         sql='''WITH last AS (
    SELECT TransactionID, ToStatus,
           ROW_NUMBER() OVER (PARTITION BY TransactionID ORDER BY ChangedAt DESC, StatusHistoryID DESC) AS rn
    FROM banking.TransactionStatusHistory
)
SELECT COUNT(*) AS Checked, SUM(CASE WHEN l.ToStatus <> t.Status THEN 1 ELSE 0 END) AS Mismatches
FROM banking.Transactions t
JOIN last l ON l.TransactionID = t.TransactionID AND l.rn = 1''',
         expect=lambda d: int(d['Mismatches'][0]) == 0),
    dict(level=I, sub='Addresses', title='Mail sent to another state',
         q='For customers with a Mailing address, show the home and mailing city and state side by side, and only '
           'those where the states differ.',
         sql='''SELECT c.CustomerName, h.City AS HomeCity, h.State AS HomeState, m.City AS MailCity, m.State AS MailState
FROM banking.Customers c
JOIN banking.CustomerAddresses h ON h.CustomerID = c.CustomerID AND h.AddressType = 'Home'
JOIN banking.CustomerAddresses m ON m.CustomerID = c.CustomerID AND m.AddressType = 'Mailing'
WHERE h.State <> m.State
ORDER BY c.CustomerName'''),
    dict(level=I, sub='Transactions', title='Monthly net flow',
         q='Per month of 2024, Closed credits, Closed debits plus fees, and the net flow (credits minus debits and '
           'fees).',
         sql='''SELECT MONTH(TransactionDate) AS Month,
       SUM(CASE WHEN TransactionType = 'A' THEN Amount ELSE 0 END) AS Credits,
       SUM(CASE WHEN TransactionType IN ('B', 'C') THEN Amount ELSE 0 END) AS DebitsAndFees,
       SUM(CASE WHEN TransactionType = 'A' THEN Amount ELSE -Amount END) AS NetFlow
FROM banking.Transactions
WHERE Status = 'Closed'
GROUP BY MONTH(TransactionDate)
ORDER BY Month'''),

    # ------------------------------------------------------------------ Advanced
    dict(level=A, sub='Reconciliation', title='Balances reconcile to the ledger',
         q='The rule: `CurrentBalance = OpeningBalance + Closed credits (A) - Closed debits (B) - Closed fees (C)`. '
           'Return, for every account, the computed balance and the difference to `CurrentBalance`; show the number '
           'of accounts checked, the number that differ by more than one cent and the largest difference.',
         sql='''WITH posted AS (
    SELECT AccountID, SUM(CASE WHEN TransactionType = 'A' THEN Amount ELSE -Amount END) AS Net
    FROM banking.Transactions
    WHERE Status = 'Closed'
    GROUP BY AccountID
)
SELECT COUNT(*) AS Accounts,
       SUM(CASE WHEN ABS(ap.OpeningBalance + ISNULL(p.Net, 0) - ap.CurrentBalance) > 0.01 THEN 1 ELSE 0 END) AS Differences,
       MAX(ABS(ap.OpeningBalance + ISNULL(p.Net, 0) - ap.CurrentBalance)) AS LargestDifference
FROM banking.AccountProfiles ap
LEFT JOIN posted p ON p.AccountID = ap.AccountID''',
         expect=lambda d: int(d['Accounts'][0]) == 100 and int(d['Differences'][0]) == 0,
         note='The LEFT JOIN and ISNULL keep the accounts with no transactions: their balance must equal the opening '
              'balance. Open and Pending transactions are not posted, so they are left out.'),
    dict(level=A, sub='Reconciliation', title='Pending exposure per account',
         q='Not-yet-posted transactions (Open or Pending) will change balances. Per account with any, show the '
           '`CurrentBalance`, the pending credits, the pending debits and fees, and the projected balance. Order by '
           'projected balance.',
         sql='''SELECT a.AccountNumber, ap.CurrentBalance,
       SUM(CASE WHEN t.TransactionType = 'A' THEN t.Amount ELSE 0 END) AS PendingCredits,
       SUM(CASE WHEN t.TransactionType IN ('B', 'C') THEN t.Amount ELSE 0 END) AS PendingDebits,
       ap.CurrentBalance + SUM(CASE WHEN t.TransactionType = 'A' THEN t.Amount ELSE -t.Amount END) AS ProjectedBalance
FROM banking.Transactions t
JOIN banking.Accounts a ON a.AccountID = t.AccountID
JOIN banking.AccountProfiles ap ON ap.AccountID = t.AccountID
WHERE t.Status IN ('Open', 'Pending')
GROUP BY a.AccountNumber, ap.CurrentBalance
ORDER BY ProjectedBalance, a.AccountNumber'''),
    dict(level=A, sub='Reconciliation', title='Running balance and lowest point',
         q='Rebuild each account\'s balance through 2024 from `OpeningBalance` and its Closed transactions in '
           '`PostedAt` order (window `SUM`). Return, per account with transactions, the opening balance, the lowest '
           'running balance of the year and the closing balance; show the ten accounts with the lowest low point.',
         sql='''WITH run AS (
    SELECT t.AccountID, ap.OpeningBalance,
           ap.OpeningBalance + SUM(CASE WHEN t.TransactionType = 'A' THEN t.Amount ELSE -t.Amount END)
               OVER (PARTITION BY t.AccountID ORDER BY t.PostedAt, t.TransactionID ROWS UNBOUNDED PRECEDING) AS Balance,
           ROW_NUMBER() OVER (PARTITION BY t.AccountID ORDER BY t.PostedAt DESC, t.TransactionID DESC) AS rn_last
    FROM banking.Transactions t
    JOIN banking.AccountProfiles ap ON ap.AccountID = t.AccountID
    WHERE t.Status = 'Closed'
)
SELECT a.AccountNumber, MAX(r.OpeningBalance) AS OpeningBalance, MIN(r.Balance) AS LowestBalance,
       MAX(CASE WHEN r.rn_last = 1 THEN r.Balance END) AS ClosingBalance
FROM run r
JOIN banking.Accounts a ON a.AccountID = r.AccountID
GROUP BY a.AccountNumber
ORDER BY LowestBalance, a.AccountNumber
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY''',
         note='The closing balance must equal AccountProfiles.CurrentBalance: a good self-check.'),
    dict(level=A, sub='Loan payments', title='Back-to-back delinquency',
         q='Collections watch loans that are delinquent (Late or Missed) two months **in a row**. Use `LAG` over '
           '`DueDate` to compare each instalment with the one before, and return `LoanReference`, the two due dates '
           'and the two statuses.',
         sql='''WITH p AS (
    SELECT LoanID, DueDate, PaymentStatus,
           LAG(PaymentStatus) OVER (PARTITION BY LoanID ORDER BY DueDate) AS PrevStatus,
           LAG(DueDate) OVER (PARTITION BY LoanID ORDER BY DueDate) AS PrevDue
    FROM banking.LoanPayments
)
SELECT l.LoanReference, p.PrevDue, p.PrevStatus, p.DueDate, p.PaymentStatus
FROM p
JOIN banking.Loans l ON l.LoanID = p.LoanID
WHERE p.PaymentStatus IN ('Late', 'Missed') AND p.PrevStatus IN ('Late', 'Missed')
ORDER BY l.LoanReference, p.DueDate''',
         expect=lambda d: len(d) == 11),
    dict(level=A, sub='Loan payments', title='Arrears per loan',
         q='Arrears = amount due minus amount paid on instalments due on or before 2024-12-31. Return the loans with '
           'arrears above zero: `LoanReference`, `CustomerName`, instalments missed and the arrears amount, largest '
           'first.',
         sql='''SELECT l.LoanReference, c.CustomerName,
       SUM(CASE WHEN lp.PaymentStatus = 'Missed' THEN 1 ELSE 0 END) AS Missed,
       SUM(lp.AmountDue - lp.AmountPaid) AS Arrears
FROM banking.LoanPayments lp
JOIN banking.Loans l ON l.LoanID = lp.LoanID
JOIN banking.Customers c ON c.CustomerID = l.CustomerID
WHERE lp.DueDate <= '2024-12-31'
GROUP BY l.LoanReference, c.CustomerName
HAVING SUM(lp.AmountDue - lp.AmountPaid) > 0
ORDER BY Arrears DESC, l.LoanReference'''),
    dict(level=A, sub='Loans', title='Amortisation check',
         q='Check `MonthlyPayment` against the standard amortised payment '
           '`P * r / (1 - (1 + r)^-n)` with `r = AnnualRate / 1200` and `n = TermMonths`. Return the number of loans '
           'and how many differ by more than one dollar.',
         sql='''WITH x AS (
    SELECT l.LoanID, lt.MonthlyPayment,
           l.Principal * (l.AnnualRate / 1200.0) / (1 - POWER(1 + l.AnnualRate / 1200.0, -lt.TermMonths)) AS Expected
    FROM banking.Loans l
    JOIN banking.LoanTerms lt ON lt.LoanID = l.LoanID
)
SELECT COUNT(*) AS Loans, SUM(CASE WHEN ABS(MonthlyPayment - Expected) > 1 THEN 1 ELSE 0 END) AS Differences
FROM x''',
         expect=lambda d: int(d['Loans'][0]) == 100),
    dict(level=A, sub='Card transactions', title='Spend over the credit limit',
         q='For credit cards, compare the approved spend of each month with the card\'s `CreditLimit`. Return the '
           'card, the month, the spend and the utilization in percent (one decimal) for the ten highest '
           'utilizations.',
         sql='''SELECT cd.CardNumberMasked, MONTH(ct.TransactionAt) AS Month, SUM(ct.Amount) AS Spend, cd.CreditLimit,
       CAST(100.0 * SUM(ct.Amount) / cd.CreditLimit AS decimal(6,1)) AS UtilizationPct
FROM banking.CardTransactions ct
JOIN banking.Cards cd ON cd.CardID = ct.CardID
WHERE cd.CardType = 'Credit' AND ct.AuthorizationStatus = 'Approved'
GROUP BY cd.CardNumberMasked, MONTH(ct.TransactionAt), cd.CreditLimit
ORDER BY UtilizationPct DESC, cd.CardNumberMasked, Month
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY'''),
    dict(level=A, sub='Card transactions', title='Fraud by merchant category',
         q='Fraud rate per merchant category: approved transactions, fraud-flagged ones, the rate in percent (two '
           'decimals) and the flagged amount. Only categories with at least one flag, highest rate first.',
         sql='''SELECT m.MerchantCategory, COUNT(*) AS Approved,
       SUM(CASE WHEN ct.IsFraudFlagged = 1 THEN 1 ELSE 0 END) AS Flagged,
       CAST(100.0 * SUM(CASE WHEN ct.IsFraudFlagged = 1 THEN 1 ELSE 0 END) / COUNT(*) AS decimal(5,2)) AS FraudPct,
       SUM(CASE WHEN ct.IsFraudFlagged = 1 THEN ct.Amount ELSE 0 END) AS FlaggedAmount
FROM banking.CardTransactions ct
JOIN banking.Merchants m ON m.MerchantID = ct.MerchantID
WHERE ct.AuthorizationStatus = 'Approved'
GROUP BY m.MerchantCategory
HAVING SUM(CASE WHEN ct.IsFraudFlagged = 1 THEN 1 ELSE 0 END) > 0
ORDER BY FraudPct DESC'''),
    dict(level=A, sub='Card transactions', title='Card holders are account holders',
         q='Rule: a card\'s `CustomerID` must hold the card\'s account (`AccountHolders`). Count the cards checked '
           'and those whose holder does not hold the account.',
         sql='''SELECT COUNT(*) AS Cards,
       SUM(CASE WHEN ah.AccountHolderID IS NULL THEN 1 ELSE 0 END) AS Violations
FROM banking.Cards cd
LEFT JOIN banking.AccountHolders ah ON ah.AccountID = cd.AccountID AND ah.CustomerID = cd.CustomerID''',
         expect=lambda d: int(d['Violations'][0]) == 0),
    dict(level=A, sub='Customer profiles', title='Customer since matches the first account',
         q='Rule: `CustomerSince` = the earliest `OpenedDate` of the customer\'s accounts. Count customers checked '
           'and mismatches.',
         sql='''WITH firstacct AS (
    SELECT a.CustomerID, MIN(ap.OpenedDate) AS FirstOpened
    FROM banking.Accounts a
    JOIN banking.AccountProfiles ap ON ap.AccountID = a.AccountID
    GROUP BY a.CustomerID
)
SELECT COUNT(*) AS Customers, SUM(CASE WHEN cp.CustomerSince <> f.FirstOpened THEN 1 ELSE 0 END) AS Mismatches
FROM banking.CustomerProfiles cp
JOIN firstacct f ON f.CustomerID = cp.CustomerID''',
         expect=lambda d: int(d['Mismatches'][0]) == 0),
    dict(level=A, sub='Lending exposure', title='Exposure per customer without fan-out',
         q='Per customer: deposit balance, loan principal, number of cards and approved card spend. Each measure '
           'comes from a different table, so aggregate each one separately before joining. Return the ten customers '
           'with the highest loan principal.',
         sql='''WITH dep AS (SELECT a.CustomerID, SUM(ap.CurrentBalance) AS Deposits
             FROM banking.Accounts a JOIN banking.AccountProfiles ap ON ap.AccountID = a.AccountID GROUP BY a.CustomerID),
     ln AS (SELECT CustomerID, SUM(Principal) AS LoanPrincipal FROM banking.Loans GROUP BY CustomerID),
     cd AS (SELECT CustomerID, COUNT(*) AS Cards FROM banking.Cards GROUP BY CustomerID),
     sp AS (SELECT cd.CustomerID, SUM(ct.Amount) AS CardSpend
            FROM banking.CardTransactions ct JOIN banking.Cards cd ON cd.CardID = ct.CardID
            WHERE ct.AuthorizationStatus = 'Approved' GROUP BY cd.CustomerID)
SELECT c.CustomerName, ISNULL(dep.Deposits, 0) AS Deposits, ISNULL(ln.LoanPrincipal, 0) AS LoanPrincipal,
       ISNULL(cd.Cards, 0) AS Cards, ISNULL(sp.CardSpend, 0) AS CardSpend
FROM banking.Customers c
LEFT JOIN dep ON dep.CustomerID = c.CustomerID
LEFT JOIN ln ON ln.CustomerID = c.CustomerID
LEFT JOIN cd ON cd.CustomerID = c.CustomerID
LEFT JOIN sp ON sp.CustomerID = c.CustomerID
ORDER BY LoanPrincipal DESC, c.CustomerName
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY''',
         note='Joining Loans, Cards and CardTransactions directly to Customers multiplies rows: a customer with two '
              'loans and 30 card transactions would count each loan 30 times. Aggregate each table to the customer '
              'first.'),
    dict(level=A, sub='Staff', title='Management chain depth',
         q='Write a recursive CTE that walks from every employee up to the top of the chain and returns, per job '
           'title, the number of employees and the maximum depth (the branch manager is depth 0).',
         sql='''WITH chain AS (
    SELECT EmployeeID, JobTitle, ManagerEmployeeID, 0 AS Depth
    FROM banking.Employees
    WHERE ManagerEmployeeID IS NULL
    UNION ALL
    SELECT e.EmployeeID, e.JobTitle, e.ManagerEmployeeID, c.Depth + 1
    FROM banking.Employees e
    JOIN chain c ON e.ManagerEmployeeID = c.EmployeeID
)
SELECT JobTitle, COUNT(*) AS Employees, MAX(Depth) AS MaxDepth
FROM chain
GROUP BY JobTitle
ORDER BY MaxDepth, JobTitle''',
         expect=lambda d: d['Employees'].sum() == 239),
    dict(level=A, sub='Credit scores', title='Risk rating against credit score',
         q='Compare the KYC `RiskRating` with the latest credit score: per rating, customers, the average latest '
           'score (whole number) and how many have a latest score under 620.',
         sql='''WITH s AS (
    SELECT CustomerID, Score, ROW_NUMBER() OVER (PARTITION BY CustomerID ORDER BY ScoreDate DESC) AS rn
    FROM banking.CreditScores
)
SELECT cp.RiskRating, COUNT(*) AS Customers, CAST(AVG(1.0 * s.Score) AS decimal(5,0)) AS AvgLatestScore,
       SUM(CASE WHEN s.Score < 620 THEN 1 ELSE 0 END) AS Subprime
FROM banking.CustomerProfiles cp
JOIN s ON s.CustomerID = cp.CustomerID AND s.rn = 1
GROUP BY cp.RiskRating
ORDER BY AvgLatestScore'''),
    dict(level=A, sub='Status history', title='Time to post',
         q='Hours from a transaction\'s first status row to its Closed row (posting). Per `TransactionType`, the '
           'posted transactions, the average hours (one decimal) and the slowest (one decimal).',
         sql='''WITH span AS (
    SELECT TransactionID,
           DATEDIFF(minute, MIN(ChangedAt), MAX(CASE WHEN ToStatus = 'Closed' THEN ChangedAt END)) AS Minutes
    FROM banking.TransactionStatusHistory
    GROUP BY TransactionID
    HAVING MAX(CASE WHEN ToStatus = 'Closed' THEN 1 ELSE 0 END) = 1
)
SELECT t.TransactionType, COUNT(*) AS Posted, CAST(AVG(s.Minutes / 60.0) AS decimal(6,1)) AS AvgHours,
       CAST(MAX(s.Minutes) / 60.0 AS decimal(6,1)) AS SlowestHours
FROM span s
JOIN banking.Transactions t ON t.TransactionID = s.TransactionID
GROUP BY t.TransactionType
ORDER BY t.TransactionType'''),
    dict(level=A, sub='Data quality', title='Data-quality sweep',
         q='Write one query that returns a row per rule with the number of violations: one primary address per '
           'customer; account ownership sums to 100; every account has a Primary holder equal to '
           '`Accounts.CustomerID`; loans use the borrower\'s own account; declined card transactions are never '
           'fraud-flagged; terminated employees have a termination date.',
         sql='''SELECT 'one primary address' AS RuleName, COUNT(*) AS Violations
FROM (SELECT c.CustomerID FROM banking.Customers c
      LEFT JOIN banking.CustomerAddresses a ON a.CustomerID = c.CustomerID AND a.IsPrimary = 1
      GROUP BY c.CustomerID HAVING COUNT(a.AddressID) <> 1) x
UNION ALL
SELECT 'ownership sums to 100', COUNT(*)
FROM (SELECT AccountID FROM banking.AccountHolders GROUP BY AccountID HAVING SUM(OwnershipPercent) <> 100) x
UNION ALL
SELECT 'primary holder is the account customer', COUNT(*)
FROM banking.Accounts a
LEFT JOIN banking.AccountHolders ah ON ah.AccountID = a.AccountID AND ah.HolderRole = 'Primary' AND ah.CustomerID = a.CustomerID
WHERE ah.AccountHolderID IS NULL
UNION ALL
SELECT 'loan on borrower account', COUNT(*)
FROM banking.Loans l JOIN banking.Accounts a ON a.AccountID = l.AccountID
WHERE a.CustomerID <> l.CustomerID
UNION ALL
SELECT 'declined never fraud-flagged', COUNT(*)
FROM banking.CardTransactions WHERE AuthorizationStatus = 'Declined' AND IsFraudFlagged = 1
UNION ALL
SELECT 'terminated has a date', COUNT(*)
FROM banking.Employees WHERE EmploymentStatus = 'Terminated' AND TerminationDate IS NULL''',
         expect=lambda d: d['Violations'].sum() == 0 and len(d) == 6),

    # ------------------------------------------------------------------ Expert
    dict(level=E, sub='Reporting layer', title='A customer 360 view',
         q='''Create the view `banking.vw_Customer360` with **one row per customer**: `CustomerID`, `CustomerName`,
`KycStatus`, `RiskRating`, `LatestScore` (latest credit score), `HomeState` (primary address), `Accounts` (accounts the
customer holds as Primary or Joint), `DepositBalance` (sum of `CurrentBalance` of the accounts where the customer is
Primary), `Loans`, `LoanPrincipal`, `MissedPayments` (Missed instalments on their loans), `Cards` and `CardSpend`
(approved). Then query it: per `RiskRating`, the customers, the total loan principal and the missed payments.

Acceptance checks: the view has exactly 100 rows; the query returns {rows} rows, and the first one is: {first}.''',
         sql=['''CREATE VIEW banking.vw_Customer360 AS
WITH latest AS (
    SELECT CustomerID, Score, ROW_NUMBER() OVER (PARTITION BY CustomerID ORDER BY ScoreDate DESC) AS rn
    FROM banking.CreditScores
),
held AS (SELECT CustomerID, COUNT(*) AS Accounts FROM banking.AccountHolders GROUP BY CustomerID),
dep AS (SELECT a.CustomerID, SUM(ap.CurrentBalance) AS DepositBalance
        FROM banking.Accounts a JOIN banking.AccountProfiles ap ON ap.AccountID = a.AccountID GROUP BY a.CustomerID),
ln AS (SELECT l.CustomerID, COUNT(*) AS Loans, SUM(l.Principal) AS LoanPrincipal FROM banking.Loans l GROUP BY l.CustomerID),
missed AS (SELECT l.CustomerID, COUNT(*) AS MissedPayments
           FROM banking.LoanPayments lp JOIN banking.Loans l ON l.LoanID = lp.LoanID
           WHERE lp.PaymentStatus = 'Missed' GROUP BY l.CustomerID),
cards AS (SELECT CustomerID, COUNT(*) AS Cards FROM banking.Cards GROUP BY CustomerID),
spend AS (SELECT cd.CustomerID, SUM(ct.Amount) AS CardSpend
          FROM banking.CardTransactions ct JOIN banking.Cards cd ON cd.CardID = ct.CardID
          WHERE ct.AuthorizationStatus = 'Approved' GROUP BY cd.CustomerID)
SELECT c.CustomerID, c.CustomerName, cp.KycStatus, cp.RiskRating, latest.Score AS LatestScore, addr.State AS HomeState,
       ISNULL(held.Accounts, 0) AS Accounts, ISNULL(dep.DepositBalance, 0) AS DepositBalance,
       ISNULL(ln.Loans, 0) AS Loans, ISNULL(ln.LoanPrincipal, 0) AS LoanPrincipal,
       ISNULL(missed.MissedPayments, 0) AS MissedPayments, ISNULL(cards.Cards, 0) AS Cards,
       ISNULL(spend.CardSpend, 0) AS CardSpend
FROM banking.Customers c
JOIN banking.CustomerProfiles cp ON cp.CustomerID = c.CustomerID
LEFT JOIN latest ON latest.CustomerID = c.CustomerID AND latest.rn = 1
LEFT JOIN banking.CustomerAddresses addr ON addr.CustomerID = c.CustomerID AND addr.IsPrimary = 1
LEFT JOIN held ON held.CustomerID = c.CustomerID
LEFT JOIN dep ON dep.CustomerID = c.CustomerID
LEFT JOIN ln ON ln.CustomerID = c.CustomerID
LEFT JOIN missed ON missed.CustomerID = c.CustomerID
LEFT JOIN cards ON cards.CustomerID = c.CustomerID
LEFT JOIN spend ON spend.CustomerID = c.CustomerID''',
              '''SELECT RiskRating, COUNT(*) AS Customers, SUM(LoanPrincipal) AS LoanPrincipal, SUM(MissedPayments) AS MissedPayments,
       (SELECT COUNT(*) FROM banking.vw_Customer360) AS ViewRows
FROM banking.vw_Customer360
GROUP BY RiskRating
ORDER BY RiskRating'''],
         expect=lambda d: (d['ViewRows'] == 100).all() and d['Customers'].sum() == 100,
         note='Every CTE is aggregated to one row per customer before the join, so nothing fans out. ViewRows proves '
              'the grain. In SQL Server, CREATE VIEW must be alone in its batch (GO before the SELECT).'),
    dict(level=E, sub='Credit risk', title='Delinquency by credit-score band',
         q='''Banks price risk by credit band. Using each borrower's **latest** credit score, put loans into bands
`<620`, `620-679`, `680-739`, `740+`. Per band return the loans, total principal, instalments, Late and Missed
instalments, the delinquency rate in percent (one decimal) and the average annual rate (two decimals). A borrower with
two loans counts both loans; an instalment belongs to one loan only.

Acceptance checks: {rows} rows; the first is {first}.''',
         sql='''WITH latest AS (
    SELECT CustomerID, Score, ROW_NUMBER() OVER (PARTITION BY CustomerID ORDER BY ScoreDate DESC) AS rn
    FROM banking.CreditScores
),
loan AS (
    SELECT l.LoanID, l.Principal, l.AnnualRate,
           CASE WHEN s.Score < 620 THEN '<620' WHEN s.Score < 680 THEN '620-679'
                WHEN s.Score < 740 THEN '680-739' ELSE '740+' END AS Band
    FROM banking.Loans l
    JOIN latest s ON s.CustomerID = l.CustomerID AND s.rn = 1
),
pay AS (
    SELECT LoanID, COUNT(*) AS Instalments,
           SUM(CASE WHEN PaymentStatus = 'Late' THEN 1 ELSE 0 END) AS Late,
           SUM(CASE WHEN PaymentStatus = 'Missed' THEN 1 ELSE 0 END) AS Missed
    FROM banking.LoanPayments GROUP BY LoanID
)
SELECT loan.Band, COUNT(*) AS Loans, SUM(loan.Principal) AS Principal, SUM(ISNULL(pay.Instalments, 0)) AS Instalments,
       SUM(ISNULL(pay.Late, 0)) AS Late, SUM(ISNULL(pay.Missed, 0)) AS Missed,
       CAST(100.0 * SUM(ISNULL(pay.Late, 0) + ISNULL(pay.Missed, 0)) / NULLIF(SUM(ISNULL(pay.Instalments, 0)), 0) AS decimal(5,1)) AS DelinquencyPct,
       CAST(AVG(loan.AnnualRate) AS decimal(5,2)) AS AvgRate
FROM loan
LEFT JOIN pay ON pay.LoanID = loan.LoanID
GROUP BY loan.Band
ORDER BY loan.Band''',
         expect=lambda d: d['Loans'].sum() == 100 and d['Instalments'].sum() == 1133),
    dict(level=E, sub='Collateral', title='Collateral coverage report',
         q='''Risk wants a loan-to-value report for secured loans. Per collateral type and LTV bucket (`<=60%`,
`60-80%`, `80-95%`, `>95%`), return the loans, the principal, the appraised value, the weighted LTV in percent (one
decimal: total principal / total appraised value) and the arrears on those loans (amount due minus paid). Also add one
row per secured product whose loans have **no** collateral, with the bucket `missing`.

Acceptance checks: {rows} rows; the first is {first}.''',
         sql='''WITH arrears AS (
    SELECT LoanID, SUM(AmountDue - AmountPaid) AS Arrears FROM banking.LoanPayments GROUP BY LoanID
),
secured AS (
    SELECT l.LoanID, l.Principal, lc.CollateralType, lc.AppraisedValue, p.ProductName
    FROM banking.Loans l
    JOIN banking.LoanTerms lt ON lt.LoanID = l.LoanID
    JOIN banking.Products p ON p.ProductID = lt.ProductID AND p.IsSecured = 1
    LEFT JOIN banking.LoanCollateral lc ON lc.LoanID = l.LoanID
)
SELECT ISNULL(s.CollateralType, s.ProductName) AS CollateralType,
       CASE WHEN s.AppraisedValue IS NULL THEN 'missing'
            WHEN s.Principal <= 0.60 * s.AppraisedValue THEN '<=60%'
            WHEN s.Principal <= 0.80 * s.AppraisedValue THEN '60-80%'
            WHEN s.Principal <= 0.95 * s.AppraisedValue THEN '80-95%' ELSE '>95%' END AS LtvBucket,
       COUNT(*) AS Loans, SUM(s.Principal) AS Principal, SUM(s.AppraisedValue) AS AppraisedValue,
       CAST(100.0 * SUM(s.Principal) / NULLIF(SUM(s.AppraisedValue), 0) AS decimal(6,1)) AS WeightedLtvPct,
       SUM(ISNULL(a.Arrears, 0)) AS Arrears
FROM secured s
LEFT JOIN arrears a ON a.LoanID = s.LoanID
GROUP BY ISNULL(s.CollateralType, s.ProductName),
         CASE WHEN s.AppraisedValue IS NULL THEN 'missing'
              WHEN s.Principal <= 0.60 * s.AppraisedValue THEN '<=60%'
              WHEN s.Principal <= 0.80 * s.AppraisedValue THEN '60-80%'
              WHEN s.Principal <= 0.95 * s.AppraisedValue THEN '80-95%' ELSE '>95%' END
ORDER BY CollateralType, LtvBucket''',
         note='Weighted LTV is the ratio of the sums, not the average of the ratios: a large mortgage should weigh '
              'more than a small car loan.'),
    dict(level=E, sub='Cards', title='Fraud case report',
         q='''The fraud team opens a case for every card with at least one fraud-flagged transaction. For each such
card return `CardNumberMasked`, `CardType`, `CardStatus`, the holder's name, the account number, the time of the
**first** flag, the number of flags, and the **exposure after the first flag**: approved transactions on that card
after the first flag and their amount. Largest exposure amount first, then card number.

Acceptance checks: {rows} rows; the first is {first}.''',
         sql='''WITH firstflag AS (
    SELECT CardID, MIN(TransactionAt) AS FirstFlagAt, COUNT(*) AS Flags
    FROM banking.CardTransactions
    WHERE IsFraudFlagged = 1
    GROUP BY CardID
),
after AS (
    SELECT f.CardID, COUNT(ct.CardTransactionID) AS TxAfter, ISNULL(SUM(ct.Amount), 0) AS AmountAfter
    FROM firstflag f
    LEFT JOIN banking.CardTransactions ct
           ON ct.CardID = f.CardID AND ct.TransactionAt > f.FirstFlagAt AND ct.AuthorizationStatus = 'Approved'
    GROUP BY f.CardID
)
SELECT cd.CardNumberMasked, cd.CardType, cd.CardStatus, c.CustomerName, a.AccountNumber,
       f.FirstFlagAt, f.Flags, af.TxAfter, af.AmountAfter
FROM firstflag f
JOIN after af ON af.CardID = f.CardID
JOIN banking.Cards cd ON cd.CardID = f.CardID
JOIN banking.Customers c ON c.CustomerID = cd.CustomerID
JOIN banking.Accounts a ON a.AccountID = cd.AccountID
ORDER BY af.AmountAfter DESC, cd.CardNumberMasked''',
         note='Aggregate the flags and the later transactions separately (two CTEs): joining them in one step would '
              'multiply the exposure by the number of flags. The LEFT JOIN keeps cards with no later spend.'),
    dict(level=E, sub='Operations', title='Branch scorecard',
         q='''Build a branch scorecard: per branch, active staff, accounts, deposit balance (`CurrentBalance`), loans
on those accounts, loan principal, the loan delinquency rate (Late + Missed instalments over all instalments, one
decimal) and approved card spend on cards linked to the branch's accounts. Rank the branches by deposit balance
(`RANK()`), and return the top ten.

Acceptance checks: {rows} rows; the first is {first}.''',
         sql='''WITH staff AS (SELECT BranchID, COUNT(*) AS ActiveStaff FROM banking.Employees WHERE EmploymentStatus = 'Active' GROUP BY BranchID),
acct AS (SELECT a.BranchID, COUNT(*) AS Accounts, SUM(ap.CurrentBalance) AS Deposits
         FROM banking.Accounts a JOIN banking.AccountProfiles ap ON ap.AccountID = a.AccountID GROUP BY a.BranchID),
loans AS (SELECT a.BranchID, COUNT(*) AS Loans, SUM(l.Principal) AS Principal
          FROM banking.Loans l JOIN banking.Accounts a ON a.AccountID = l.AccountID GROUP BY a.BranchID),
pay AS (SELECT a.BranchID, COUNT(*) AS Instalments,
               SUM(CASE WHEN lp.PaymentStatus IN ('Late', 'Missed') THEN 1 ELSE 0 END) AS Delinquent
        FROM banking.LoanPayments lp JOIN banking.Loans l ON l.LoanID = lp.LoanID
        JOIN banking.Accounts a ON a.AccountID = l.AccountID GROUP BY a.BranchID),
spend AS (SELECT a.BranchID, SUM(ct.Amount) AS CardSpend
          FROM banking.CardTransactions ct JOIN banking.Cards cd ON cd.CardID = ct.CardID
          JOIN banking.Accounts a ON a.AccountID = cd.AccountID
          WHERE ct.AuthorizationStatus = 'Approved' GROUP BY a.BranchID)
SELECT RANK() OVER (ORDER BY acct.Deposits DESC) AS DepositRank, b.BranchName,
       ISNULL(staff.ActiveStaff, 0) AS ActiveStaff, acct.Accounts, acct.Deposits,
       ISNULL(loans.Loans, 0) AS Loans, ISNULL(loans.Principal, 0) AS Principal,
       CAST(100.0 * ISNULL(pay.Delinquent, 0) / NULLIF(pay.Instalments, 0) AS decimal(5,1)) AS DelinquencyPct,
       ISNULL(spend.CardSpend, 0) AS CardSpend
FROM banking.Branches b
JOIN acct ON acct.BranchID = b.BranchID
LEFT JOIN staff ON staff.BranchID = b.BranchID
LEFT JOIN loans ON loans.BranchID = b.BranchID
LEFT JOIN pay ON pay.BranchID = b.BranchID
LEFT JOIN spend ON spend.BranchID = b.BranchID
ORDER BY DepositRank, b.BranchName
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY'''),
]
