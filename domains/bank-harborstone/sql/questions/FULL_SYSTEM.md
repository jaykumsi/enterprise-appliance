# Harborstone Bank: full source system

[Domain guide](../../domain.html) · [Full data dictionary](../../lakehouse/README.md) · [Course table definitions](DOMAIN_GUIDE.md) · [All assignments](README.md)

These questions use the whole Harborstone source system, not only the five course tables: branch staff and their managers, customer KYC profiles, addresses and quarterly credit scores, the product catalog, account details and joint holders, debit and credit cards with their merchant transactions, loan terms, monthly loan payments and collateral, and the transaction status history. They are the questions a bank data team answers every week: balances that must reconcile, delinquency, loan-to-value, card spend and fraud, KYC gaps and customer 360 views. Read the [full data dictionary](../../lakehouse/README.md) first: it states the business rules (for example, how `CurrentBalance` is computed) that the questions rely on.

**Setup.** Run [`sql/full/schema_solution.sql`](../full/schema_solution.sql) and then [`sql/full/data_setup.sql`](../full/data_setup.sql) in an empty practice database. That creates all 19 tables of the `banking` schema with 5,100 rows. The course tables have the same rows as `sql/data_setup.sql`, so your other assignments still work on it.

Tables added around the course tables: `Employees`, `CustomerProfiles`, `CustomerAddresses`, `CreditScores`, `Products`, `AccountProfiles`, `AccountHolders`, `Cards`, `Merchants`, `CardTransactions`, `LoanTerms`, `LoanPayments`, `LoanCollateral`, `TransactionStatusHistory`.

**50 questions:** 15 Beginner, 15 Intermediate, 15 Advanced, 5 Expert. Beginner uses one idea, Intermediate combines tables, Advanced needs several steps and care with grain and NULLs, and Expert questions are small projects with the expected result stated, so you can check your own answer.

## Beginner

### BANKING-FULL-B01: Product catalog

*Reference data*

List the products with `ProductCode`, `ProductName`, `ProductCategory`, `BaseRatePercent` and `IsSecured`, ordered by category and then rate (highest first).

### BANKING-FULL-B02: Staff by job title

*Staff*

Count the employees per `JobTitle` and `EmploymentStatus`. Order by job title and status.

### BANKING-FULL-B03: KYC status and risk

*Customer profiles*

`CustomerProfiles` is one row per customer. Count customers per `KycStatus` and `RiskRating`.

### BANKING-FULL-B04: Primary address of every customer

*Addresses*

Show each customer's primary address: `CustomerName`, `Line1`, `City`, `State`, `PostalCode`. Order by customer name.

### BANKING-FULL-B05: Accounts by product

*Accounts*

Join `AccountProfiles` to `Products`: per product, the number of accounts and the total `CurrentBalance`. Largest balance first.

### BANKING-FULL-B06: Accounts per branch city

*Accounts*

Count the accounts per branch `City`, largest first, then city.

### BANKING-FULL-B07: Transactions by type and status

*Transactions*

`TransactionType` A = credit, B = debit, C = fee. Count the transactions and total `Amount` per type and status.

### BANKING-FULL-B08: Cards by type and status

*Cards*

Count the cards per `CardType` and `CardStatus`, with the total `CreditLimit` (NULL for debit cards).

### BANKING-FULL-B09: Merchants per category

*Cards*

Count the merchants per `MerchantCategory` and show one `CategoryCode` example (the smallest). Order by category.

### BANKING-FULL-B10: Authorizations

*Card transactions*

Count card transactions per `AuthorizationStatus`, with the total amount and the number flagged as fraud.

### BANKING-FULL-B11: Loan book by term

*Loans*

Join `Loans` to `LoanTerms`: per `TermMonths`, the number of loans, total principal and average annual rate (two decimals).

### BANKING-FULL-B12: Payment outcomes

*Loan payments*

Count the 2024 loan instalments per `PaymentStatus` (OnTime, Late, Missed) with the amount due and the amount paid.

### BANKING-FULL-B13: Collateral by type

*Collateral*

Per `CollateralType`, the number of items and the total and average `AppraisedValue` (average rounded to whole dollars).

### BANKING-FULL-B14: Score distribution by quarter

*Credit scores*

For each `ScoreDate`, the number of scores and the minimum, average (whole number) and maximum `Score`.

### BANKING-FULL-B15: Transaction workflow steps

*Status history*

`TransactionStatusHistory` records each step of a transaction's workflow. Count the rows per `FromStatus` -> `ToStatus` pair (a NULL `FromStatus` is the first step).

## Intermediate

### BANKING-FULL-I01: Who reports to whom

*Staff*

List every employee with a manager: `EmployeeName` (first and last name), `JobTitle`, `ManagerName` and the branch name. Self-join `Employees` on `ManagerEmployeeID`. Order by branch and employee name; show only active staff.

### BANKING-FULL-I02: Branch headcount

*Staff*

Per branch: active staff, staff on leave and terminated staff, and the branch manager's name. Order by active staff (largest first), then branch name.

### BANKING-FULL-I03: Latest credit score per customer

*Credit scores*

Use `ROW_NUMBER()` to keep each customer's latest score. Return `CustomerName`, `ScoreDate`, `Bureau` and `Score`, lowest score first (ties by name).

### BANKING-FULL-I04: Score change over the year

*Credit scores*

For each customer compare the first and the last score of 2024. Count customers whose score went up, down or stayed the same, with the average change (one decimal).

### BANKING-FULL-I05: Joint accounts

*Account holders*

List the accounts with more than one holder: `AccountNumber`, the holders' names in one column (primary first) and the total `OwnershipPercent` (must be 100).

### BANKING-FULL-I06: Card spend by merchant category

*Card transactions*

Approved card spend per `MerchantCategory`: transactions, total amount and average ticket (two decimals). Declined authorizations are not spend. Largest total first.

### BANKING-FULL-I07: Debit versus credit card spend by month

*Card transactions*

Approved spend per month of 2024 split into debit and credit cards: `Month`, `DebitSpend`, `CreditSpend`.

### BANKING-FULL-I08: Delinquency rate per loan product

*Loan payments*

Per loan product (`ProductName` via `LoanTerms`), the instalments due, how many were Late or Missed and the delinquency rate in percent (one decimal). Highest rate first.

### BANKING-FULL-I09: Days late

*Loan payments*

For Late instalments, the days between `DueDate` and `PaidDate`: count, average (one decimal), minimum and maximum.

### BANKING-FULL-I10: Loan-to-value

*Collateral*

For secured loans, loan-to-value = `Principal / AppraisedValue`. Return `LoanReference`, `CollateralType`, `Principal`, `AppraisedValue` and `LtvPct` (one decimal), highest LTV first; only loans above 80%.

### BANKING-FULL-I11: Loans without collateral

*Collateral*

Secured products need collateral. List the loans of a secured product (`Products.IsSecured = 1`) with no `LoanCollateral` row, and count the unsecured (personal) loans that correctly have none.

### BANKING-FULL-I12: Age bands on 2024-12-31

*Customer profiles*

Count customers per age band on 2024-12-31 (`18-29`, `30-44`, `45-64`, `65+`), using the exact age (birthday already reached or not).

### BANKING-FULL-I13: Latest status matches the transaction

*Status history*

For each transaction take the latest history row and compare its `ToStatus` with `Transactions.Status`. Return the number of transactions checked and the number that disagree.

### BANKING-FULL-I14: Mail sent to another state

*Addresses*

For customers with a Mailing address, show the home and mailing city and state side by side, and only those where the states differ.

### BANKING-FULL-I15: Monthly net flow

*Transactions*

Per month of 2024, Closed credits, Closed debits plus fees, and the net flow (credits minus debits and fees).

## Advanced

### BANKING-FULL-A01: Balances reconcile to the ledger

*Reconciliation*

The rule: `CurrentBalance = OpeningBalance + Closed credits (A) - Closed debits (B) - Closed fees (C)`. Return, for every account, the computed balance and the difference to `CurrentBalance`; show the number of accounts checked, the number that differ by more than one cent and the largest difference.

### BANKING-FULL-A02: Pending exposure per account

*Reconciliation*

Not-yet-posted transactions (Open or Pending) will change balances. Per account with any, show the `CurrentBalance`, the pending credits, the pending debits and fees, and the projected balance. Order by projected balance.

### BANKING-FULL-A03: Running balance and lowest point

*Reconciliation*

Rebuild each account's balance through 2024 from `OpeningBalance` and its Closed transactions in `PostedAt` order (window `SUM`). Return, per account with transactions, the opening balance, the lowest running balance of the year and the closing balance; show the ten accounts with the lowest low point.

### BANKING-FULL-A04: Back-to-back delinquency

*Loan payments*

Collections watch loans that are delinquent (Late or Missed) two months **in a row**. Use `LAG` over `DueDate` to compare each instalment with the one before, and return `LoanReference`, the two due dates and the two statuses.

### BANKING-FULL-A05: Arrears per loan

*Loan payments*

Arrears = amount due minus amount paid on instalments due on or before 2024-12-31. Return the loans with arrears above zero: `LoanReference`, `CustomerName`, instalments missed and the arrears amount, largest first.

### BANKING-FULL-A06: Amortisation check

*Loans*

Check `MonthlyPayment` against the standard amortised payment `P * r / (1 - (1 + r)^-n)` with `r = AnnualRate / 1200` and `n = TermMonths`. Return the number of loans and how many differ by more than one dollar.

### BANKING-FULL-A07: Spend over the credit limit

*Card transactions*

For credit cards, compare the approved spend of each month with the card's `CreditLimit`. Return the card, the month, the spend and the utilization in percent (one decimal) for the ten highest utilizations.

### BANKING-FULL-A08: Fraud by merchant category

*Card transactions*

Fraud rate per merchant category: approved transactions, fraud-flagged ones, the rate in percent (two decimals) and the flagged amount. Only categories with at least one flag, highest rate first.

### BANKING-FULL-A09: Card holders are account holders

*Card transactions*

Rule: a card's `CustomerID` must hold the card's account (`AccountHolders`). Count the cards checked and those whose holder does not hold the account.

### BANKING-FULL-A10: Customer since matches the first account

*Customer profiles*

Rule: `CustomerSince` = the earliest `OpenedDate` of the customer's accounts. Count customers checked and mismatches.

### BANKING-FULL-A11: Exposure per customer without fan-out

*Lending exposure*

Per customer: deposit balance, loan principal, number of cards and approved card spend. Each measure comes from a different table, so aggregate each one separately before joining. Return the ten customers with the highest loan principal.

### BANKING-FULL-A12: Management chain depth

*Staff*

Write a recursive CTE that walks from every employee up to the top of the chain and returns, per job title, the number of employees and the maximum depth (the branch manager is depth 0).

### BANKING-FULL-A13: Risk rating against credit score

*Credit scores*

Compare the KYC `RiskRating` with the latest credit score: per rating, customers, the average latest score (whole number) and how many have a latest score under 620.

### BANKING-FULL-A14: Time to post

*Status history*

Hours from a transaction's first status row to its Closed row (posting). Per `TransactionType`, the posted transactions, the average hours (one decimal) and the slowest (one decimal).

### BANKING-FULL-A15: Data-quality sweep

*Data quality*

Write one query that returns a row per rule with the number of violations: one primary address per customer; account ownership sums to 100; every account has a Primary holder equal to `Accounts.CustomerID`; loans use the borrower's own account; declined card transactions are never fraud-flagged; terminated employees have a termination date.

## Expert

### BANKING-FULL-E01: A customer 360 view

*Reporting layer*

Create the view `banking.vw_Customer360` with **one row per customer**: `CustomerID`, `CustomerName`,
`KycStatus`, `RiskRating`, `LatestScore` (latest credit score), `HomeState` (primary address), `Accounts` (accounts the
customer holds as Primary or Joint), `DepositBalance` (sum of `CurrentBalance` of the accounts where the customer is
Primary), `Loans`, `LoanPrincipal`, `MissedPayments` (Missed instalments on their loans), `Cards` and `CardSpend`
(approved). Then query it: per `RiskRating`, the customers, the total loan principal and the missed payments.

Acceptance checks: the view has exactly 100 rows; the query returns 3 rows, and the first one is: RiskRating = High, Customers = 11, LoanPrincipal = 1998500, MissedPayments = 1, ViewRows = 100.

### BANKING-FULL-E02: Delinquency by credit-score band

*Credit risk*

Banks price risk by credit band. Using each borrower's **latest** credit score, put loans into bands
`<620`, `620-679`, `680-739`, `740+`. Per band return the loans, total principal, instalments, Late and Missed
instalments, the delinquency rate in percent (one decimal) and the average annual rate (two decimals). A borrower with
two loans counts both loans; an instalment belongs to one loan only.

Acceptance checks: 4 rows; the first is Band = 620-679, Loans = 23, Principal = 3335000, Instalments = 258, Late = 19, Missed = 4, DelinquencyPct = 8.9, AvgRate = 8.44.

### BANKING-FULL-E03: Collateral coverage report

*Collateral*

Risk wants a loan-to-value report for secured loans. Per collateral type and LTV bucket (`<=60%`,
`60-80%`, `80-95%`, `>95%`), return the loans, the principal, the appraised value, the weighted LTV in percent (one
decimal: total principal / total appraised value) and the arrears on those loans (amount due minus paid). Also add one
row per secured product whose loans have **no** collateral, with the bucket `missing`.

Acceptance checks: 4 rows; the first is CollateralType = Property, LtvBucket = 60-80%, Loans = 40, Principal = 7429000, AppraisedValue = 10449116.33, WeightedLtvPct = 71.1, Arrears = 15850.98.

### BANKING-FULL-E04: Fraud case report

*Cards*

The fraud team opens a case for every card with at least one fraud-flagged transaction. For each such
card return `CardNumberMasked`, `CardType`, `CardStatus`, the holder's name, the account number, the time of the
**first** flag, the number of flags, and the **exposure after the first flag**: approved transactions on that card
after the first flag and their amount. Largest exposure amount first, then card number.

Acceptance checks: 17 rows; the first is CardNumberMasked = **** **** **** 5257, CardType = Credit, CardStatus = Active, CustomerName = Ella Patel, AccountNumber = 71020000000083, FirstFlagAt = 2024-02-09 10:00:14, Flags = 1, TxAfter = 12, AmountAfter = 2476.01.

### BANKING-FULL-E05: Branch scorecard

*Operations*

Build a branch scorecard: per branch, active staff, accounts, deposit balance (`CurrentBalance`), loans
on those accounts, loan principal, the loan delinquency rate (Late + Missed instalments over all instalments, one
decimal) and approved card spend on cards linked to the branch's accounts. Rank the branches by deposit balance
(`RANK()`), and return the top ten.

Acceptance checks: 10 rows; the first is DepositRank = 1, BranchName = Wichita Downtown, ActiveStaff = 2, Accounts = 2, Deposits = 37259.52, Loans = 2, Principal = 462500, DelinquencyPct = 8.3, CardSpend = 2802.81.
