# Harborstone Bank: full source system — instructor solutions

[Student questions](../questions/FULL_SYSTEM.md) · [Instructor index](README.md)

Every reference answer below was run against the full data (sql/full/), and the result shown is the real one: the row count and the first rows. Any answer with the same rows is correct; column names and row order only matter where the question asks for them.

## Beginner

### BANKING-FULL-B01: Product catalog

*Reference data*

List the products with `ProductCode`, `ProductName`, `ProductCategory`, `BaseRatePercent` and `IsSecured`, ordered by category and then rate (highest first).

**Reference answer**

```sql
SELECT ProductCode, ProductName, ProductCategory, BaseRatePercent, IsSecured
FROM banking.Products
ORDER BY ProductCategory, BaseRatePercent DESC;
```

**Result on the full data:** 9 rows; the first 5:

| ProductCode | ProductName | ProductCategory | BaseRatePercent | IsSecured |
|---|---|---|---|---|
| CRD-CRE | Rewards Credit Card | Card | 21.90 | False |
| CRD-DEB | Debit Card | Card | 0 | False |
| SAV-HY | High-Yield Savings | Deposit | 4.10 | False |
| SAV-STD | Standard Savings | Deposit | 0.50 | False |
| CHK-PRM | Premier Checking | Deposit | 0.25 | False |

### BANKING-FULL-B02: Staff by job title

*Staff*

Count the employees per `JobTitle` and `EmploymentStatus`. Order by job title and status.

**Reference answer**

```sql
SELECT JobTitle, EmploymentStatus, COUNT(*) AS Employees
FROM banking.Employees
GROUP BY JobTitle, EmploymentStatus
ORDER BY JobTitle, EmploymentStatus;
```

**Result on the full data:** 15 rows; the first 5:

| JobTitle | EmploymentStatus | Employees |
|---|---|---|
| Branch Manager | Active | 50 |
| Loan Officer | Active | 27 |
| Loan Officer | Terminated | 1 |
| Operations Associate | Active | 32 |
| Operations Associate | OnLeave | 3 |

### BANKING-FULL-B03: KYC status and risk

*Customer profiles*

`CustomerProfiles` is one row per customer. Count customers per `KycStatus` and `RiskRating`.

**Reference answer**

```sql
SELECT KycStatus, RiskRating, COUNT(*) AS Customers
FROM banking.CustomerProfiles
GROUP BY KycStatus, RiskRating
ORDER BY KycStatus, RiskRating;
```

**Result on the full data:** 7 rows; the first 5:

| KycStatus | RiskRating | Customers |
|---|---|---|
| Pending | High | 1 |
| Pending | Low | 4 |
| Pending | Medium | 3 |
| Review | Low | 2 |
| Verified | High | 10 |

### BANKING-FULL-B04: Primary address of every customer

*Addresses*

Show each customer's primary address: `CustomerName`, `Line1`, `City`, `State`, `PostalCode`. Order by customer name.

**Reference answer**

```sql
SELECT c.CustomerName, a.Line1, a.City, a.State, a.PostalCode
FROM banking.Customers c
JOIN banking.CustomerAddresses a ON a.CustomerID = c.CustomerID AND a.IsPrimary = 1
ORDER BY c.CustomerName;
```

**Result on the full data:** 100 rows; the first 5:

| CustomerName | Line1 | City | State | PostalCode |
|---|---|---|---|---|
| Alexander Chen | 7847 Lake Ln | Atlanta | GA | 30303 |
| Alexander Davis | 250 Mill St | Pittsburgh | PA | 15282 |
| Alexander Reed | 7800 Ridge Dr | Tulsa | OK | 74106 |
| Amelia Bennett | 8110 Main Way | Tampa | FL | 33671 |
| Amelia Hughes | 5082 Madison Ct | Miami | FL | 33183 |

### BANKING-FULL-B05: Accounts by product

*Accounts*

Join `AccountProfiles` to `Products`: per product, the number of accounts and the total `CurrentBalance`. Largest balance first.

**Reference answer**

```sql
SELECT p.ProductName, COUNT(*) AS Accounts, SUM(ap.CurrentBalance) AS TotalBalance
FROM banking.AccountProfiles ap
JOIN banking.Products p ON p.ProductID = ap.ProductID
GROUP BY p.ProductName
ORDER BY TotalBalance DESC;
```

**Result on the full data:** 4 rows:

| ProductName | Accounts | TotalBalance |
|---|---|---|
| Everyday Checking | 40 | 389046.61 |
| Premier Checking | 27 | 301254.31 |
| High-Yield Savings | 18 | 183270.60 |
| Standard Savings | 15 | 170001.31 |

### BANKING-FULL-B06: Accounts per branch city

*Accounts*

Count the accounts per branch `City`, largest first, then city.

**Reference answer**

```sql
SELECT b.City, COUNT(*) AS Accounts
FROM banking.Accounts a
JOIN banking.Branches b ON b.BranchID = a.BranchID
GROUP BY b.City
ORDER BY Accounts DESC, b.City;
```

**Result on the full data:** 25 rows; the first 5:

| City | Accounts |
|---|---|
| Atlanta | 4 |
| Austin | 4 |
| Baltimore | 4 |
| Boise | 4 |
| Boston | 4 |

### BANKING-FULL-B07: Transactions by type and status

*Transactions*

`TransactionType` A = credit, B = debit, C = fee. Count the transactions and total `Amount` per type and status.

**Reference answer**

```sql
SELECT TransactionType, Status, COUNT(*) AS Transactions, SUM(Amount) AS Amount
FROM banking.Transactions
GROUP BY TransactionType, Status
ORDER BY TransactionType, Status;
```

**Result on the full data:** 8 rows; the first 5:

| TransactionType | Status | Transactions | Amount |
|---|---|---|---|
| A | Closed | 78 | 290091.20 |
| A | Open | 12 | 54440.16 |
| A | Pending | 5 | 18247.16 |
| B | Closed | 115 | 38098.54 |
| B | Open | 12 | 4476.44 |

### BANKING-FULL-B08: Cards by type and status

*Cards*

Count the cards per `CardType` and `CardStatus`, with the total `CreditLimit` (NULL for debit cards).

**Reference answer**

```sql
SELECT CardType, CardStatus, COUNT(*) AS Cards, SUM(CreditLimit) AS TotalCreditLimit
FROM banking.Cards
GROUP BY CardType, CardStatus
ORDER BY CardType, CardStatus;
```

**Result on the full data:** 3 rows:

| CardType | CardStatus | Cards | TotalCreditLimit |
|---|---|---|---|
| Credit | Active | 26 | 212500 |
| Credit | Blocked | 1 | 7500 |
| Debit | Active | 87 | NULL |

### BANKING-FULL-B09: Merchants per category

*Cards*

Count the merchants per `MerchantCategory` and show one `CategoryCode` example (the smallest). Order by category.

**Reference answer**

```sql
SELECT MerchantCategory, COUNT(*) AS Merchants, MIN(CategoryCode) AS ExampleCode
FROM banking.Merchants
GROUP BY MerchantCategory
ORDER BY MerchantCategory;
```

**Result on the full data:** 8 rows; the first 5:

| MerchantCategory | Merchants | ExampleCode |
|---|---|---|
| Entertainment | 7 | 7832 |
| Fuel | 8 | 5541 |
| Grocery | 8 | 5411 |
| Healthcare | 7 | 8011 |
| Online Retail | 7 | 5942 |

### BANKING-FULL-B10: Authorizations

*Card transactions*

Count card transactions per `AuthorizationStatus`, with the total amount and the number flagged as fraud.

**Reference answer**

```sql
SELECT AuthorizationStatus, COUNT(*) AS Transactions, SUM(Amount) AS Amount,
       SUM(CASE WHEN IsFraudFlagged = 1 THEN 1 ELSE 0 END) AS FraudFlagged
FROM banking.CardTransactions
GROUP BY AuthorizationStatus
ORDER BY AuthorizationStatus;
```

**Result on the full data:** 2 rows:

| AuthorizationStatus | Transactions | Amount | FraudFlagged |
|---|---|---|---|
| Approved | 1195 | 198735.71 | 19 |
| Declined | 41 | 6042.86 | 0 |

### BANKING-FULL-B11: Loan book by term

*Loans*

Join `Loans` to `LoanTerms`: per `TermMonths`, the number of loans, total principal and average annual rate (two decimals).

**Reference answer**

```sql
SELECT lt.TermMonths, COUNT(*) AS Loans, SUM(l.Principal) AS Principal,
       CAST(AVG(l.AnnualRate) AS decimal(5,2)) AS AvgRate
FROM banking.Loans l
JOIN banking.LoanTerms lt ON lt.LoanID = l.LoanID
GROUP BY lt.TermMonths
ORDER BY lt.TermMonths;
```

**Result on the full data:** 5 rows:

| TermMonths | Loans | Principal | AvgRate |
|---|---|---|---|
| 36 | 1 | 18000 | 11.75 |
| 60 | 18 | 851500 | 9.42 |
| 72 | 13 | 695500 | 8.90 |
| 180 | 30 | 5716500 | 8.49 |
| 360 | 38 | 7082500 | 8.30 |

### BANKING-FULL-B12: Payment outcomes

*Loan payments*

Count the 2024 loan instalments per `PaymentStatus` (OnTime, Late, Missed) with the amount due and the amount paid.

**Reference answer**

```sql
SELECT PaymentStatus, COUNT(*) AS Instalments, SUM(AmountDue) AS AmountDue, SUM(AmountPaid) AS AmountPaid
FROM banking.LoanPayments
GROUP BY PaymentStatus
ORDER BY PaymentStatus;
```

**Result on the full data:** 3 rows:

| PaymentStatus | Instalments | AmountDue | AmountPaid |
|---|---|---|---|
| Late | 74 | 102831.42 | 102831.42 |
| Missed | 32 | 46883.02 | 0 |
| OnTime | 1027 | 1477991.64 | 1477991.64 |

### BANKING-FULL-B13: Collateral by type

*Collateral*

Per `CollateralType`, the number of items and the total and average `AppraisedValue` (average rounded to whole dollars).

**Reference answer**

```sql
SELECT CollateralType, COUNT(*) AS Items, SUM(AppraisedValue) AS TotalValue,
       CAST(AVG(AppraisedValue) AS decimal(12,0)) AS AvgValue
FROM banking.LoanCollateral
GROUP BY CollateralType
ORDER BY CollateralType;
```

**Result on the full data:** 2 rows:

| CollateralType | Items | TotalValue | AvgValue |
|---|---|---|---|
| Property | 68 | 20271536.57 | 298111 |
| Vehicle | 27 | 1883387.03 | 69755 |

### BANKING-FULL-B14: Score distribution by quarter

*Credit scores*

For each `ScoreDate`, the number of scores and the minimum, average (whole number) and maximum `Score`.

**Reference answer**

```sql
SELECT ScoreDate, COUNT(*) AS Scores, MIN(Score) AS MinScore, CAST(AVG(1.0 * Score) AS decimal(5,0)) AS AvgScore,
       MAX(Score) AS MaxScore
FROM banking.CreditScores
GROUP BY ScoreDate
ORDER BY ScoreDate;
```

**Result on the full data:** 4 rows:

| ScoreDate | Scores | MinScore | AvgScore | MaxScore |
|---|---|---|---|---|
| 2024-01-15 | 100 | 546 | 698 | 829 |
| 2024-04-15 | 100 | 555 | 700 | 848 |
| 2024-07-15 | 100 | 556 | 699 | 831 |
| 2024-10-15 | 100 | 551 | 701 | 850 |

### BANKING-FULL-B15: Transaction workflow steps

*Status history*

`TransactionStatusHistory` records each step of a transaction's workflow. Count the rows per `FromStatus` -> `ToStatus` pair (a NULL `FromStatus` is the first step).

**Reference answer**

```sql
SELECT ISNULL(FromStatus, '(start)') AS FromStatus, ToStatus, COUNT(*) AS Changes
FROM banking.TransactionStatusHistory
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

### BANKING-FULL-I01: Who reports to whom

*Staff*

List every employee with a manager: `EmployeeName` (first and last name), `JobTitle`, `ManagerName` and the branch name. Self-join `Employees` on `ManagerEmployeeID`. Order by branch and employee name; show only active staff.

**Reference answer**

```sql
SELECT b.BranchName, CONCAT(e.FirstName, ' ', e.LastName) AS EmployeeName, e.JobTitle,
       CONCAT(m.FirstName, ' ', m.LastName) AS ManagerName
FROM banking.Employees e
JOIN banking.Employees m ON m.EmployeeID = e.ManagerEmployeeID
JOIN banking.Branches b ON b.BranchID = e.BranchID
WHERE e.EmploymentStatus = 'Active'
ORDER BY b.BranchName, EmployeeName;
```

**Result on the full data:** 167 rows; the first 5:

| BranchName | EmployeeName | JobTitle | ManagerName |
|---|---|---|---|
| Atlanta Downtown | Daniel Davis | Personal Banker | Ethan Robinson |
| Atlanta Downtown | Liam Kim | Loan Officer | Ethan Robinson |
| Atlanta Downtown | Olivia Martinez | Relationship Manager | Ethan Robinson |
| Atlanta Westside | Charlotte Parker | Teller | Liam Reed |
| Atlanta Westside | Samuel Lewis | Teller | Liam Reed |

### BANKING-FULL-I02: Branch headcount

*Staff*

Per branch: active staff, staff on leave and terminated staff, and the branch manager's name. Order by active staff (largest first), then branch name.

**Reference answer**

```sql
SELECT b.BranchName,
       SUM(CASE WHEN e.EmploymentStatus = 'Active' THEN 1 ELSE 0 END) AS Active,
       SUM(CASE WHEN e.EmploymentStatus = 'OnLeave' THEN 1 ELSE 0 END) AS OnLeave,
       SUM(CASE WHEN e.EmploymentStatus = 'Terminated' THEN 1 ELSE 0 END) AS Terminated,
       MAX(CASE WHEN e.ManagerEmployeeID IS NULL THEN CONCAT(e.FirstName, ' ', e.LastName) END) AS BranchManager
FROM banking.Branches b
JOIN banking.Employees e ON e.BranchID = b.BranchID
GROUP BY b.BranchName
ORDER BY Active DESC, b.BranchName;
```

**Result on the full data:** 50 rows; the first 5:

| BranchName | Active | OnLeave | Terminated | BranchManager |
|---|---|---|---|---|
| Austin Downtown | 6 | 0 | 0 | Olivia Kim |
| Boise Westside | 6 | 0 | 0 | Isabella Ahmed |
| Detroit Downtown | 6 | 0 | 0 | James Shah |
| Pittsburgh Downtown | 6 | 0 | 0 | Benjamin Carter |
| Pittsburgh Westside | 6 | 0 | 0 | Avery Garcia |

### BANKING-FULL-I03: Latest credit score per customer

*Credit scores*

Use `ROW_NUMBER()` to keep each customer's latest score. Return `CustomerName`, `ScoreDate`, `Bureau` and `Score`, lowest score first (ties by name).

**Reference answer**

```sql
WITH s AS (
    SELECT cs.*, ROW_NUMBER() OVER (PARTITION BY cs.CustomerID ORDER BY cs.ScoreDate DESC, cs.CreditScoreID DESC) AS rn
    FROM banking.CreditScores cs
)
SELECT c.CustomerName, s.ScoreDate, s.Bureau, s.Score
FROM s
JOIN banking.Customers c ON c.CustomerID = s.CustomerID
WHERE s.rn = 1
ORDER BY s.Score, c.CustomerName;
```

**Result on the full data:** 100 rows; the first 5:

| CustomerName | ScoreDate | Bureau | Score |
|---|---|---|---|
| Emma Bennett | 2024-10-15 | Keystone Credit | 551 |
| Alexander Davis | 2024-10-15 | Keystone Credit | 554 |
| Amelia Kim | 2024-10-15 | Keystone Credit | 561 |
| Elijah Shah | 2024-10-15 | Keystone Credit | 561 |
| Charlotte Brooks | 2024-10-15 | Keystone Credit | 566 |

### BANKING-FULL-I04: Score change over the year

*Credit scores*

For each customer compare the first and the last score of 2024. Count customers whose score went up, down or stayed the same, with the average change (one decimal).

**Reference answer**

```sql
WITH firstlast AS (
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
ORDER BY Direction;
```

**Result on the full data:** 2 rows:

| Direction | Customers | AvgChange |
|---|---|---|
| Down | 48 | -21.2 |
| Up | 52 | 24.2 |

### BANKING-FULL-I05: Joint accounts

*Account holders*

List the accounts with more than one holder: `AccountNumber`, the holders' names in one column (primary first) and the total `OwnershipPercent` (must be 100).

**Reference answer**

```sql
SELECT a.AccountNumber,
       STRING_AGG(CONCAT(c.CustomerName, ' (', ah.HolderRole, ')'), ', ') WITHIN GROUP (ORDER BY ah.HolderRole DESC) AS Holders,
       SUM(ah.OwnershipPercent) AS TotalOwnership
FROM banking.AccountHolders ah
JOIN banking.Accounts a ON a.AccountID = ah.AccountID
JOIN banking.Customers c ON c.CustomerID = ah.CustomerID
GROUP BY a.AccountNumber
HAVING COUNT(*) > 1
ORDER BY a.AccountNumber;
```

**Result on the full data:** 20 rows; the first 5:

| AccountNumber | Holders | TotalOwnership |
|---|---|---|
| 71020000000004 | Noah Turner (Primary), Henry Rivera (Joint) | 100 |
| 71020000000007 | Sophia Parker (Primary), Charlotte Parker (Joint) | 100 |
| 71020000000008 | James Walker (Primary), Lucas Carter (Joint) | 100 |
| 71020000000013 | Mia Nguyen (Primary), Elijah Wilson (Joint) | 100 |
| 71020000000028 | David Hughes (Primary), Isabella Robinson (Joint) | 100 |

### BANKING-FULL-I06: Card spend by merchant category

*Card transactions*

Approved card spend per `MerchantCategory`: transactions, total amount and average ticket (two decimals). Declined authorizations are not spend. Largest total first.

**Reference answer**

```sql
SELECT m.MerchantCategory, COUNT(*) AS Transactions, SUM(ct.Amount) AS Spend,
       CAST(AVG(ct.Amount) AS decimal(10,2)) AS AvgTicket
FROM banking.CardTransactions ct
JOIN banking.Merchants m ON m.MerchantID = ct.MerchantID
WHERE ct.AuthorizationStatus = 'Approved'
GROUP BY m.MerchantCategory
ORDER BY Spend DESC;
```

**Result on the full data:** 8 rows; the first 5:

| MerchantCategory | Transactions | Spend | AvgTicket |
|---|---|---|---|
| Travel | 172 | 86980.79 | 505.70 |
| Healthcare | 132 | 28672.42 | 217.22 |
| Online Retail | 136 | 21291.48 | 156.56 |
| Utilities | 130 | 18764.76 | 144.34 |
| Grocery | 149 | 15308.09 | 102.74 |

### BANKING-FULL-I07: Debit versus credit card spend by month

*Card transactions*

Approved spend per month of 2024 split into debit and credit cards: `Month`, `DebitSpend`, `CreditSpend`.

**Reference answer**

```sql
SELECT MONTH(ct.TransactionAt) AS Month,
       SUM(CASE WHEN cd.CardType = 'Debit' THEN ct.Amount ELSE 0 END) AS DebitSpend,
       SUM(CASE WHEN cd.CardType = 'Credit' THEN ct.Amount ELSE 0 END) AS CreditSpend
FROM banking.CardTransactions ct
JOIN banking.Cards cd ON cd.CardID = ct.CardID
WHERE ct.AuthorizationStatus = 'Approved'
GROUP BY MONTH(ct.TransactionAt)
ORDER BY Month;
```

**Result on the full data:** 12 rows; the first 5:

| Month | DebitSpend | CreditSpend |
|---|---|---|
| 1 | 11831.36 | 4498.14 |
| 2 | 14816.37 | 4143.06 |
| 3 | 9782.40 | 3904.75 |
| 4 | 10827.48 | 2982.87 |
| 5 | 16407.62 | 5219.37 |

### BANKING-FULL-I08: Delinquency rate per loan product

*Loan payments*

Per loan product (`ProductName` via `LoanTerms`), the instalments due, how many were Late or Missed and the delinquency rate in percent (one decimal). Highest rate first.

**Reference answer**

```sql
SELECT p.ProductName, COUNT(*) AS Instalments,
       SUM(CASE WHEN lp.PaymentStatus IN ('Late', 'Missed') THEN 1 ELSE 0 END) AS Delinquent,
       CAST(100.0 * SUM(CASE WHEN lp.PaymentStatus IN ('Late', 'Missed') THEN 1 ELSE 0 END) / COUNT(*) AS decimal(5,1)) AS DelinquencyPct
FROM banking.LoanPayments lp
JOIN banking.LoanTerms lt ON lt.LoanID = lp.LoanID
JOIN banking.Products p ON p.ProductID = lt.ProductID
GROUP BY p.ProductName
ORDER BY DelinquencyPct DESC;
```

**Result on the full data:** 3 rows:

| ProductName | Instalments | Delinquent | DelinquencyPct |
|---|---|---|---|
| Auto Loan | 282 | 29 | 10.3 |
| Home Mortgage | 816 | 74 | 9.1 |
| Personal Loan | 35 | 3 | 8.6 |

### BANKING-FULL-I09: Days late

*Loan payments*

For Late instalments, the days between `DueDate` and `PaidDate`: count, average (one decimal), minimum and maximum.

**Reference answer**

```sql
SELECT COUNT(*) AS LateInstalments,
       CAST(AVG(1.0 * DATEDIFF(day, DueDate, PaidDate)) AS decimal(5,1)) AS AvgDaysLate,
       MIN(DATEDIFF(day, DueDate, PaidDate)) AS MinDays, MAX(DATEDIFF(day, DueDate, PaidDate)) AS MaxDays
FROM banking.LoanPayments
WHERE PaymentStatus = 'Late';
```

**Result on the full data:** 1 row:

| LateInstalments | AvgDaysLate | MinDays | MaxDays |
|---|---|---|---|
| 74 | 22.7 | 5 | 38 |

### BANKING-FULL-I10: Loan-to-value

*Collateral*

For secured loans, loan-to-value = `Principal / AppraisedValue`. Return `LoanReference`, `CollateralType`, `Principal`, `AppraisedValue` and `LtvPct` (one decimal), highest LTV first; only loans above 80%.

**Reference answer**

```sql
SELECT l.LoanReference, lc.CollateralType, l.Principal, lc.AppraisedValue,
       CAST(100.0 * l.Principal / lc.AppraisedValue AS decimal(6,1)) AS LtvPct
FROM banking.Loans l
JOIN banking.LoanCollateral lc ON lc.LoanID = l.LoanID
WHERE 100.0 * l.Principal / lc.AppraisedValue > 80
ORDER BY LtvPct DESC, l.LoanReference;
```

**Result on the full data:** 9 rows; the first 5:

| LoanReference | CollateralType | Principal | AppraisedValue | LtvPct |
|---|---|---|---|---|
| LN-2024-000016 | Vehicle | 59000 | 65040.64 | 90.7 |
| LN-2024-000019 | Vehicle | 65500 | 73885.01 | 88.7 |
| LN-2024-000043 | Vehicle | 38000 | 43014.50 | 88.3 |
| LN-2024-000083 | Vehicle | 41000 | 46671.75 | 87.8 |
| LN-2024-000012 | Vehicle | 79000 | 90830.41 | 87 |

### BANKING-FULL-I11: Loans without collateral

*Collateral*

Secured products need collateral. List the loans of a secured product (`Products.IsSecured = 1`) with no `LoanCollateral` row, and count the unsecured (personal) loans that correctly have none.

**Reference answer**

```sql
SELECT p.ProductName, p.IsSecured,
       SUM(CASE WHEN lc.LoanID IS NULL THEN 1 ELSE 0 END) AS WithoutCollateral, COUNT(*) AS Loans
FROM banking.LoanTerms lt
JOIN banking.Products p ON p.ProductID = lt.ProductID
LEFT JOIN banking.LoanCollateral lc ON lc.LoanID = lt.LoanID
GROUP BY p.ProductName, p.IsSecured
ORDER BY p.ProductName;
```

**Result on the full data:** 3 rows:

| ProductName | IsSecured | WithoutCollateral | Loans |
|---|---|---|---|
| Auto Loan | True | 0 | 27 |
| Home Mortgage | True | 0 | 68 |
| Personal Loan | False | 5 | 5 |

### BANKING-FULL-I12: Age bands on 2024-12-31

*Customer profiles*

Count customers per age band on 2024-12-31 (`18-29`, `30-44`, `45-64`, `65+`), using the exact age (birthday already reached or not).

**Reference answer**

```sql
WITH a AS (
    SELECT DATEDIFF(year, DateOfBirth, CAST('2024-12-31' AS date))
           - CASE WHEN DATEADD(year, DATEDIFF(year, DateOfBirth, CAST('2024-12-31' AS date)), DateOfBirth) > CAST('2024-12-31' AS date)
                  THEN 1 ELSE 0 END AS Age
    FROM banking.CustomerProfiles
)
SELECT CASE WHEN Age < 30 THEN '18-29' WHEN Age < 45 THEN '30-44' WHEN Age < 65 THEN '45-64' ELSE '65+' END AS AgeBand,
       COUNT(*) AS Customers
FROM a
GROUP BY CASE WHEN Age < 30 THEN '18-29' WHEN Age < 45 THEN '30-44' WHEN Age < 65 THEN '45-64' ELSE '65+' END
ORDER BY AgeBand;
```

**Result on the full data:** 4 rows:

| AgeBand | Customers |
|---|---|
| 18-29 | 14 |
| 30-44 | 42 |
| 45-64 | 33 |
| 65+ | 11 |

**Teaching note:** DATEDIFF(year, ...) counts year boundaries, not birthdays: subtract one when the birthday falls after the reference date.

### BANKING-FULL-I13: Latest status matches the transaction

*Status history*

For each transaction take the latest history row and compare its `ToStatus` with `Transactions.Status`. Return the number of transactions checked and the number that disagree.

**Reference answer**

```sql
WITH last AS (
    SELECT TransactionID, ToStatus,
           ROW_NUMBER() OVER (PARTITION BY TransactionID ORDER BY ChangedAt DESC, StatusHistoryID DESC) AS rn
    FROM banking.TransactionStatusHistory
)
SELECT COUNT(*) AS Checked, SUM(CASE WHEN l.ToStatus <> t.Status THEN 1 ELSE 0 END) AS Mismatches
FROM banking.Transactions t
JOIN last l ON l.TransactionID = t.TransactionID AND l.rn = 1;
```

**Result on the full data:** 1 row:

| Checked | Mismatches |
|---|---|
| 240 | 0 |

### BANKING-FULL-I14: Mail sent to another state

*Addresses*

For customers with a Mailing address, show the home and mailing city and state side by side, and only those where the states differ.

**Reference answer**

```sql
SELECT c.CustomerName, h.City AS HomeCity, h.State AS HomeState, m.City AS MailCity, m.State AS MailState
FROM banking.Customers c
JOIN banking.CustomerAddresses h ON h.CustomerID = c.CustomerID AND h.AddressType = 'Home'
JOIN banking.CustomerAddresses m ON m.CustomerID = c.CustomerID AND m.AddressType = 'Mailing'
WHERE h.State <> m.State
ORDER BY c.CustomerName;
```

**Result on the full data:** 30 rows; the first 5:

| CustomerName | HomeCity | HomeState | MailCity | MailState |
|---|---|---|---|---|
| Alexander Reed | Tulsa | OK | Baltimore | MD |
| Benjamin Chen | Sacramento | CA | Charlotte | NC |
| Benjamin Davis | Boise | ID | Richmond | VA |
| Charlotte Brooks | Austin | TX | Baltimore | MD |
| Charlotte Hughes | Baltimore | MD | Atlanta | GA |

### BANKING-FULL-I15: Monthly net flow

*Transactions*

Per month of 2024, Closed credits, Closed debits plus fees, and the net flow (credits minus debits and fees).

**Reference answer**

```sql
SELECT MONTH(TransactionDate) AS Month,
       SUM(CASE WHEN TransactionType = 'A' THEN Amount ELSE 0 END) AS Credits,
       SUM(CASE WHEN TransactionType IN ('B', 'C') THEN Amount ELSE 0 END) AS DebitsAndFees,
       SUM(CASE WHEN TransactionType = 'A' THEN Amount ELSE -Amount END) AS NetFlow
FROM banking.Transactions
WHERE Status = 'Closed'
GROUP BY MONTH(TransactionDate)
ORDER BY Month;
```

**Result on the full data:** 11 rows; the first 5:

| Month | Credits | DebitsAndFees | NetFlow |
|---|---|---|---|
| 1 | 14133.12 | 4965.62 | 9167.50 |
| 2 | 32391.19 | 3194.21 | 29196.98 |
| 3 | 49528.41 | 1501.70 | 48026.71 |
| 4 | 32963.44 | 3440.21 | 29523.23 |
| 5 | 23526.61 | 3370.30 | 20156.31 |

## Advanced

### BANKING-FULL-A01: Balances reconcile to the ledger

*Reconciliation*

The rule: `CurrentBalance = OpeningBalance + Closed credits (A) - Closed debits (B) - Closed fees (C)`. Return, for every account, the computed balance and the difference to `CurrentBalance`; show the number of accounts checked, the number that differ by more than one cent and the largest difference.

**Reference answer**

```sql
WITH posted AS (
    SELECT AccountID, SUM(CASE WHEN TransactionType = 'A' THEN Amount ELSE -Amount END) AS Net
    FROM banking.Transactions
    WHERE Status = 'Closed'
    GROUP BY AccountID
)
SELECT COUNT(*) AS Accounts,
       SUM(CASE WHEN ABS(ap.OpeningBalance + ISNULL(p.Net, 0) - ap.CurrentBalance) > 0.01 THEN 1 ELSE 0 END) AS Differences,
       MAX(ABS(ap.OpeningBalance + ISNULL(p.Net, 0) - ap.CurrentBalance)) AS LargestDifference
FROM banking.AccountProfiles ap
LEFT JOIN posted p ON p.AccountID = ap.AccountID;
```

**Result on the full data:** 1 row:

| Accounts | Differences | LargestDifference |
|---|---|---|
| 100 | 0 | 0 |

**Teaching note:** The LEFT JOIN and ISNULL keep the accounts with no transactions: their balance must equal the opening balance. Open and Pending transactions are not posted, so they are left out.

### BANKING-FULL-A02: Pending exposure per account

*Reconciliation*

Not-yet-posted transactions (Open or Pending) will change balances. Per account with any, show the `CurrentBalance`, the pending credits, the pending debits and fees, and the projected balance. Order by projected balance.

**Reference answer**

```sql
SELECT a.AccountNumber, ap.CurrentBalance,
       SUM(CASE WHEN t.TransactionType = 'A' THEN t.Amount ELSE 0 END) AS PendingCredits,
       SUM(CASE WHEN t.TransactionType IN ('B', 'C') THEN t.Amount ELSE 0 END) AS PendingDebits,
       ap.CurrentBalance + SUM(CASE WHEN t.TransactionType = 'A' THEN t.Amount ELSE -t.Amount END) AS ProjectedBalance
FROM banking.Transactions t
JOIN banking.Accounts a ON a.AccountID = t.AccountID
JOIN banking.AccountProfiles ap ON ap.AccountID = t.AccountID
WHERE t.Status IN ('Open', 'Pending')
GROUP BY a.AccountNumber, ap.CurrentBalance
ORDER BY ProjectedBalance, a.AccountNumber;
```

**Result on the full data:** 30 rows; the first 5:

| AccountNumber | CurrentBalance | PendingCredits | PendingDebits | ProjectedBalance |
|---|---|---|---|---|
| 71020000000003 | 3151.12 | 0 | 2.50 | 3148.62 |
| 71020000000041 | 4947.02 | 0 | 501 | 4446.02 |
| 71020000000040 | 5667.23 | 0 | 914.43 | 4752.80 |
| 71020000000060 | 6343.84 | 0 | 32.93 | 6310.91 |
| 71020000000065 | 7283.74 | 0 | 875.24 | 6408.50 |

### BANKING-FULL-A03: Running balance and lowest point

*Reconciliation*

Rebuild each account's balance through 2024 from `OpeningBalance` and its Closed transactions in `PostedAt` order (window `SUM`). Return, per account with transactions, the opening balance, the lowest running balance of the year and the closing balance; show the ten accounts with the lowest low point.

**Reference answer**

```sql
WITH run AS (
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
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY;
```

**Result on the full data:** 10 rows; the first 5:

| AccountNumber | OpeningBalance | LowestBalance | ClosingBalance |
|---|---|---|---|
| 71020000000095 | 885.14 | 845.13 | 845.13 |
| 71020000000069 | 1582.86 | 923.81 | 2902.63 |
| 71020000000086 | 1604.73 | 1157.20 | 1157.20 |
| 71020000000061 | 2130.98 | 1556.97 | 1556.97 |
| 71020000000060 | 2253.69 | 2031.05 | 6343.84 |

**Teaching note:** The closing balance must equal AccountProfiles.CurrentBalance: a good self-check.

### BANKING-FULL-A04: Back-to-back delinquency

*Loan payments*

Collections watch loans that are delinquent (Late or Missed) two months **in a row**. Use `LAG` over `DueDate` to compare each instalment with the one before, and return `LoanReference`, the two due dates and the two statuses.

**Reference answer**

```sql
WITH p AS (
    SELECT LoanID, DueDate, PaymentStatus,
           LAG(PaymentStatus) OVER (PARTITION BY LoanID ORDER BY DueDate) AS PrevStatus,
           LAG(DueDate) OVER (PARTITION BY LoanID ORDER BY DueDate) AS PrevDue
    FROM banking.LoanPayments
)
SELECT l.LoanReference, p.PrevDue, p.PrevStatus, p.DueDate, p.PaymentStatus
FROM p
JOIN banking.Loans l ON l.LoanID = p.LoanID
WHERE p.PaymentStatus IN ('Late', 'Missed') AND p.PrevStatus IN ('Late', 'Missed')
ORDER BY l.LoanReference, p.DueDate;
```

**Result on the full data:** 11 rows; the first 5:

| LoanReference | PrevDue | PrevStatus | DueDate | PaymentStatus |
|---|---|---|---|---|
| LN-2024-000001 | 2024-02-18 | Missed | 2024-03-18 | Late |
| LN-2024-000006 | 2024-08-28 | Late | 2024-09-28 | Late |
| LN-2024-000013 | 2024-04-20 | Missed | 2024-05-20 | Late |
| LN-2024-000018 | 2024-05-24 | Late | 2024-06-24 | Missed |
| LN-2024-000027 | 2024-09-16 | Late | 2024-10-16 | Missed |

### BANKING-FULL-A05: Arrears per loan

*Loan payments*

Arrears = amount due minus amount paid on instalments due on or before 2024-12-31. Return the loans with arrears above zero: `LoanReference`, `CustomerName`, instalments missed and the arrears amount, largest first.

**Reference answer**

```sql
SELECT l.LoanReference, c.CustomerName,
       SUM(CASE WHEN lp.PaymentStatus = 'Missed' THEN 1 ELSE 0 END) AS Missed,
       SUM(lp.AmountDue - lp.AmountPaid) AS Arrears
FROM banking.LoanPayments lp
JOIN banking.Loans l ON l.LoanID = lp.LoanID
JOIN banking.Customers c ON c.CustomerID = l.CustomerID
WHERE lp.DueDate <= '2024-12-31'
GROUP BY l.LoanReference, c.CustomerName
HAVING SUM(lp.AmountDue - lp.AmountPaid) > 0
ORDER BY Arrears DESC, l.LoanReference;
```

**Result on the full data:** 30 rows; the first 5:

| LoanReference | CustomerName | Missed | Arrears |
|---|---|---|---|
| LN-2024-000049 | Sofia Foster | 2 | 3345.78 |
| LN-2024-000026 | Joseph Bennett | 1 | 3169.74 |
| LN-2024-000085 | Scarlett Lewis | 1 | 2684.42 |
| LN-2024-000079 | Sofia Clark | 2 | 2605.74 |
| LN-2024-000096 | Isabella Robinson | 1 | 2516.81 |

### BANKING-FULL-A06: Amortisation check

*Loans*

Check `MonthlyPayment` against the standard amortised payment `P * r / (1 - (1 + r)^-n)` with `r = AnnualRate / 1200` and `n = TermMonths`. Return the number of loans and how many differ by more than one dollar.

**Reference answer**

```sql
WITH x AS (
    SELECT l.LoanID, lt.MonthlyPayment,
           l.Principal * (l.AnnualRate / 1200.0) / (1 - POWER(1 + l.AnnualRate / 1200.0, -lt.TermMonths)) AS Expected
    FROM banking.Loans l
    JOIN banking.LoanTerms lt ON lt.LoanID = l.LoanID
)
SELECT COUNT(*) AS Loans, SUM(CASE WHEN ABS(MonthlyPayment - Expected) > 1 THEN 1 ELSE 0 END) AS Differences
FROM x;
```

**Result on the full data:** 1 row:

| Loans | Differences |
|---|---|
| 100 | 0 |

### BANKING-FULL-A07: Spend over the credit limit

*Card transactions*

For credit cards, compare the approved spend of each month with the card's `CreditLimit`. Return the card, the month, the spend and the utilization in percent (one decimal) for the ten highest utilizations.

**Reference answer**

```sql
SELECT cd.CardNumberMasked, MONTH(ct.TransactionAt) AS Month, SUM(ct.Amount) AS Spend, cd.CreditLimit,
       CAST(100.0 * SUM(ct.Amount) / cd.CreditLimit AS decimal(6,1)) AS UtilizationPct
FROM banking.CardTransactions ct
JOIN banking.Cards cd ON cd.CardID = ct.CardID
WHERE cd.CardType = 'Credit' AND ct.AuthorizationStatus = 'Approved'
GROUP BY cd.CardNumberMasked, MONTH(ct.TransactionAt), cd.CreditLimit
ORDER BY UtilizationPct DESC, cd.CardNumberMasked, Month
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY;
```

**Result on the full data:** 10 rows; the first 5:

| CardNumberMasked | Month | Spend | CreditLimit | UtilizationPct |
|---|---|---|---|---|
| **** **** **** 5824 | 3 | 847.66 | 2000 | 42.4 |
| **** **** **** 7869 | 1 | 679.98 | 2000 | 34 |
| **** **** **** 6866 | 4 | 675.09 | 2000 | 33.8 |
| **** **** **** 3783 | 2 | 547.33 | 2000 | 27.4 |
| **** **** **** 3783 | 1 | 494.83 | 2000 | 24.7 |

### BANKING-FULL-A08: Fraud by merchant category

*Card transactions*

Fraud rate per merchant category: approved transactions, fraud-flagged ones, the rate in percent (two decimals) and the flagged amount. Only categories with at least one flag, highest rate first.

**Reference answer**

```sql
SELECT m.MerchantCategory, COUNT(*) AS Approved,
       SUM(CASE WHEN ct.IsFraudFlagged = 1 THEN 1 ELSE 0 END) AS Flagged,
       CAST(100.0 * SUM(CASE WHEN ct.IsFraudFlagged = 1 THEN 1 ELSE 0 END) / COUNT(*) AS decimal(5,2)) AS FraudPct,
       SUM(CASE WHEN ct.IsFraudFlagged = 1 THEN ct.Amount ELSE 0 END) AS FlaggedAmount
FROM banking.CardTransactions ct
JOIN banking.Merchants m ON m.MerchantID = ct.MerchantID
WHERE ct.AuthorizationStatus = 'Approved'
GROUP BY m.MerchantCategory
HAVING SUM(CASE WHEN ct.IsFraudFlagged = 1 THEN 1 ELSE 0 END) > 0
ORDER BY FraudPct DESC;
```

**Result on the full data:** 8 rows; the first 5:

| MerchantCategory | Approved | Flagged | FraudPct | FlaggedAmount |
|---|---|---|---|---|
| Fuel | 182 | 6 | 3.30 | 329.14 |
| Entertainment | 128 | 3 | 2.34 | 180.07 |
| Restaurants | 166 | 3 | 1.81 | 254.61 |
| Online Retail | 136 | 2 | 1.47 | 436.19 |
| Grocery | 149 | 2 | 1.34 | 136.75 |

### BANKING-FULL-A09: Card holders are account holders

*Card transactions*

Rule: a card's `CustomerID` must hold the card's account (`AccountHolders`). Count the cards checked and those whose holder does not hold the account.

**Reference answer**

```sql
SELECT COUNT(*) AS Cards,
       SUM(CASE WHEN ah.AccountHolderID IS NULL THEN 1 ELSE 0 END) AS Violations
FROM banking.Cards cd
LEFT JOIN banking.AccountHolders ah ON ah.AccountID = cd.AccountID AND ah.CustomerID = cd.CustomerID;
```

**Result on the full data:** 1 row:

| Cards | Violations |
|---|---|
| 114 | 0 |

### BANKING-FULL-A10: Customer since matches the first account

*Customer profiles*

Rule: `CustomerSince` = the earliest `OpenedDate` of the customer's accounts. Count customers checked and mismatches.

**Reference answer**

```sql
WITH firstacct AS (
    SELECT a.CustomerID, MIN(ap.OpenedDate) AS FirstOpened
    FROM banking.Accounts a
    JOIN banking.AccountProfiles ap ON ap.AccountID = a.AccountID
    GROUP BY a.CustomerID
)
SELECT COUNT(*) AS Customers, SUM(CASE WHEN cp.CustomerSince <> f.FirstOpened THEN 1 ELSE 0 END) AS Mismatches
FROM banking.CustomerProfiles cp
JOIN firstacct f ON f.CustomerID = cp.CustomerID;
```

**Result on the full data:** 1 row:

| Customers | Mismatches |
|---|---|
| 100 | 0 |

### BANKING-FULL-A11: Exposure per customer without fan-out

*Lending exposure*

Per customer: deposit balance, loan principal, number of cards and approved card spend. Each measure comes from a different table, so aggregate each one separately before joining. Return the ten customers with the highest loan principal.

**Reference answer**

```sql
WITH dep AS (SELECT a.CustomerID, SUM(ap.CurrentBalance) AS Deposits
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
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY;
```

**Result on the full data:** 10 rows; the first 5:

| CustomerName | Deposits | LoanPrincipal | Cards | CardSpend |
|---|---|---|---|---|
| Isabella Robinson | 14216.54 | 526500 | 2 | 1307.10 |
| Lucas Garcia | 12336.83 | 496500 | 2 | 2740.59 |
| Ethan Ahmed | 11620.28 | 436000 | 2 | 3108.82 |
| James Walker | 15424.96 | 417500 | 2 | 3297.44 |
| Amelia Kim | 1477.48 | 366500 | 2 | 1137.93 |

**Teaching note:** Joining Loans, Cards and CardTransactions directly to Customers multiplies rows: a customer with two loans and 30 card transactions would count each loan 30 times. Aggregate each table to the customer first.

### BANKING-FULL-A12: Management chain depth

*Staff*

Write a recursive CTE that walks from every employee up to the top of the chain and returns, per job title, the number of employees and the maximum depth (the branch manager is depth 0).

**Reference answer**

```sql
WITH chain AS (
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
ORDER BY MaxDepth, JobTitle;
```

**Result on the full data:** 6 rows; the first 5:

| JobTitle | Employees | MaxDepth |
|---|---|---|
| Branch Manager | 50 | 0 |
| Loan Officer | 28 | 1 |
| Operations Associate | 38 | 1 |
| Personal Banker | 28 | 1 |
| Relationship Manager | 31 | 1 |

### BANKING-FULL-A13: Risk rating against credit score

*Credit scores*

Compare the KYC `RiskRating` with the latest credit score: per rating, customers, the average latest score (whole number) and how many have a latest score under 620.

**Reference answer**

```sql
WITH s AS (
    SELECT CustomerID, Score, ROW_NUMBER() OVER (PARTITION BY CustomerID ORDER BY ScoreDate DESC) AS rn
    FROM banking.CreditScores
)
SELECT cp.RiskRating, COUNT(*) AS Customers, CAST(AVG(1.0 * s.Score) AS decimal(5,0)) AS AvgLatestScore,
       SUM(CASE WHEN s.Score < 620 THEN 1 ELSE 0 END) AS Subprime
FROM banking.CustomerProfiles cp
JOIN s ON s.CustomerID = cp.CustomerID AND s.rn = 1
GROUP BY cp.RiskRating
ORDER BY AvgLatestScore;
```

**Result on the full data:** 3 rows:

| RiskRating | Customers | AvgLatestScore | Subprime |
|---|---|---|---|
| High | 11 | 692 | 3 |
| Low | 57 | 700 | 11 |
| Medium | 32 | 706 | 6 |

### BANKING-FULL-A14: Time to post

*Status history*

Hours from a transaction's first status row to its Closed row (posting). Per `TransactionType`, the posted transactions, the average hours (one decimal) and the slowest (one decimal).

**Reference answer**

```sql
WITH span AS (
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
ORDER BY t.TransactionType;
```

**Result on the full data:** 3 rows:

| TransactionType | Posted | AvgHours | SlowestHours |
|---|---|---|---|
| A | 78 | 36.4 | 67 |
| B | 115 | 37.4 | 66.4 |
| C | 11 | 32.1 | 52.1 |

### BANKING-FULL-A15: Data-quality sweep

*Data quality*

Write one query that returns a row per rule with the number of violations: one primary address per customer; account ownership sums to 100; every account has a Primary holder equal to `Accounts.CustomerID`; loans use the borrower's own account; declined card transactions are never fraud-flagged; terminated employees have a termination date.

**Reference answer**

```sql
SELECT 'one primary address' AS RuleName, COUNT(*) AS Violations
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
FROM banking.Employees WHERE EmploymentStatus = 'Terminated' AND TerminationDate IS NULL;
```

**Result on the full data:** 6 rows; the first 5:

| RuleName | Violations |
|---|---|
| one primary address | 0 |
| ownership sums to 100 | 0 |
| primary holder is the account customer | 0 |
| loan on borrower account | 0 |
| declined never fraud-flagged | 0 |

## Expert

### BANKING-FULL-E01: A customer 360 view

*Reporting layer*

Create the view `banking.vw_Customer360` with **one row per customer**: `CustomerID`, `CustomerName`,
`KycStatus`, `RiskRating`, `LatestScore` (latest credit score), `HomeState` (primary address), `Accounts` (accounts the
customer holds as Primary or Joint), `DepositBalance` (sum of `CurrentBalance` of the accounts where the customer is
Primary), `Loans`, `LoanPrincipal`, `MissedPayments` (Missed instalments on their loans), `Cards` and `CardSpend`
(approved). Then query it: per `RiskRating`, the customers, the total loan principal and the missed payments.

Acceptance checks: the view has exactly 100 rows; the query returns 3 rows, and the first one is: RiskRating = High, Customers = 11, LoanPrincipal = 1998500, MissedPayments = 1, ViewRows = 100.

**Reference answer**

```sql
CREATE VIEW banking.vw_Customer360 AS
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
LEFT JOIN spend ON spend.CustomerID = c.CustomerID;
GO
SELECT RiskRating, COUNT(*) AS Customers, SUM(LoanPrincipal) AS LoanPrincipal, SUM(MissedPayments) AS MissedPayments,
       (SELECT COUNT(*) FROM banking.vw_Customer360) AS ViewRows
FROM banking.vw_Customer360
GROUP BY RiskRating
ORDER BY RiskRating;
```

**Result on the full data:** 3 rows:

| RiskRating | Customers | LoanPrincipal | MissedPayments | ViewRows |
|---|---|---|---|---|
| High | 11 | 1998500 | 1 | 100 |
| Low | 57 | 7937000 | 15 | 100 |
| Medium | 32 | 4428500 | 16 | 100 |

**Teaching note:** Every CTE is aggregated to one row per customer before the join, so nothing fans out. ViewRows proves the grain. In SQL Server, CREATE VIEW must be alone in its batch (GO before the SELECT).

### BANKING-FULL-E02: Delinquency by credit-score band

*Credit risk*

Banks price risk by credit band. Using each borrower's **latest** credit score, put loans into bands
`<620`, `620-679`, `680-739`, `740+`. Per band return the loans, total principal, instalments, Late and Missed
instalments, the delinquency rate in percent (one decimal) and the average annual rate (two decimals). A borrower with
two loans counts both loans; an instalment belongs to one loan only.

Acceptance checks: 4 rows; the first is Band = 620-679, Loans = 23, Principal = 3335000, Instalments = 258, Late = 19, Missed = 4, DelinquencyPct = 8.9, AvgRate = 8.44.

**Reference answer**

```sql
WITH latest AS (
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
ORDER BY loan.Band;
```

**Result on the full data:** 4 rows:

| Band | Loans | Principal | Instalments | Late | Missed | DelinquencyPct | AvgRate |
|---|---|---|---|---|---|---|---|
| 620-679 | 23 | 3335000 | 258 | 19 | 4 | 8.9 | 8.44 |
| 680-739 | 24 | 3559000 | 262 | 11 | 9 | 7.6 | 8.97 |
| 740+ | 36 | 5068000 | 409 | 38 | 12 | 12.2 | 8.60 |
| <620 | 17 | 2402000 | 204 | 6 | 7 | 6.4 | 8.70 |

### BANKING-FULL-E03: Collateral coverage report

*Collateral*

Risk wants a loan-to-value report for secured loans. Per collateral type and LTV bucket (`<=60%`,
`60-80%`, `80-95%`, `>95%`), return the loans, the principal, the appraised value, the weighted LTV in percent (one
decimal: total principal / total appraised value) and the arrears on those loans (amount due minus paid). Also add one
row per secured product whose loans have **no** collateral, with the bucket `missing`.

Acceptance checks: 4 rows; the first is CollateralType = Property, LtvBucket = 60-80%, Loans = 40, Principal = 7429000, AppraisedValue = 10449116.33, WeightedLtvPct = 71.1, Arrears = 15850.98.

**Reference answer**

```sql
WITH arrears AS (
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
ORDER BY CollateralType, LtvBucket;
```

**Result on the full data:** 4 rows:

| CollateralType | LtvBucket | Loans | Principal | AppraisedValue | WeightedLtvPct | Arrears |
|---|---|---|---|---|---|---|
| Property | 60-80% | 40 | 7429000 | 10449116.33 | 71.1 | 15850.98 |
| Property | <=60% | 28 | 5370000 | 9822420.24 | 54.7 | 16686.99 |
| Vehicle | 60-80% | 18 | 951000 | 1251722.61 | 76 | 8197.99 |
| Vehicle | 80-95% | 9 | 543000 | 631664.42 | 86 | 6147.06 |

**Teaching note:** Weighted LTV is the ratio of the sums, not the average of the ratios: a large mortgage should weigh more than a small car loan.

### BANKING-FULL-E04: Fraud case report

*Cards*

The fraud team opens a case for every card with at least one fraud-flagged transaction. For each such
card return `CardNumberMasked`, `CardType`, `CardStatus`, the holder's name, the account number, the time of the
**first** flag, the number of flags, and the **exposure after the first flag**: approved transactions on that card
after the first flag and their amount. Largest exposure amount first, then card number.

Acceptance checks: 17 rows; the first is CardNumberMasked = **** **** **** 5257, CardType = Credit, CardStatus = Active, CustomerName = Ella Patel, AccountNumber = 71020000000083, FirstFlagAt = 2024-02-09 10:00:14, Flags = 1, TxAfter = 12, AmountAfter = 2476.01.

**Reference answer**

```sql
WITH firstflag AS (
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
ORDER BY af.AmountAfter DESC, cd.CardNumberMasked;
```

**Result on the full data:** 17 rows; the first 5:

| CardNumberMasked | CardType | CardStatus | CustomerName | AccountNumber | FirstFlagAt | Flags | TxAfter | AmountAfter |
|---|---|---|---|---|---|---|---|---|
| **** **** **** 5257 | Credit | Active | Ella Patel | 71020000000083 | 2024-02-09 10:00:14 | 1 | 12 | 2476.01 |
| **** **** **** 4226 | Debit | Active | James Shah | 71020000000098 | 2024-02-29 00:20:28 | 2 | 13 | 2065.07 |
| **** **** **** 5366 | Debit | Active | Sofia Patel | 71020000000056 | 2024-05-23 22:55:50 | 1 | 10 | 2036.41 |
| **** **** **** 1123 | Debit | Active | Mia Nguyen | 71020000000013 | 2024-06-11 03:26:27 | 1 | 8 | 1885.79 |
| **** **** **** 9166 | Credit | Active | Scarlett Morgan | 71020000000055 | 2024-03-22 17:28:45 | 2 | 8 | 1617.45 |

**Teaching note:** Aggregate the flags and the later transactions separately (two CTEs): joining them in one step would multiply the exposure by the number of flags. The LEFT JOIN keeps cards with no later spend.

### BANKING-FULL-E05: Branch scorecard

*Operations*

Build a branch scorecard: per branch, active staff, accounts, deposit balance (`CurrentBalance`), loans
on those accounts, loan principal, the loan delinquency rate (Late + Missed instalments over all instalments, one
decimal) and approved card spend on cards linked to the branch's accounts. Rank the branches by deposit balance
(`RANK()`), and return the top ten.

Acceptance checks: 10 rows; the first is DepositRank = 1, BranchName = Wichita Downtown, ActiveStaff = 2, Accounts = 2, Deposits = 37259.52, Loans = 2, Principal = 462500, DelinquencyPct = 8.3, CardSpend = 2802.81.

**Reference answer**

```sql
WITH staff AS (SELECT BranchID, COUNT(*) AS ActiveStaff FROM banking.Employees WHERE EmploymentStatus = 'Active' GROUP BY BranchID),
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
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY;
```

**Result on the full data:** 10 rows; the first 5:

| DepositRank | BranchName | ActiveStaff | Accounts | Deposits | Loans | Principal | DelinquencyPct | CardSpend |
|---|---|---|---|---|---|---|---|---|
| 1 | Wichita Downtown | 2 | 2 | 37259.52 | 2 | 462500 | 8.3 | 2802.81 |
| 2 | Boise Westside | 6 | 2 | 36339.17 | 1 | 38000 | 25 | 2507.54 |
| 3 | Chicago Downtown | 4 | 2 | 35606.11 | 3 | 239000 | 16.7 | 2458.45 |
| 4 | Boston Downtown | 4 | 2 | 33886.97 | 3 | 383000 | 5.6 | 2894.64 |
| 5 | Dallas Downtown | 5 | 2 | 33037.73 | 3 | 445500 | 8.3 | 4463.49 |
