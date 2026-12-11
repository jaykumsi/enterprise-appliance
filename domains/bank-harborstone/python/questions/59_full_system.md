# 59 · Full Source System (all 19 tables)

[All topics](README.md) · [Practice data](FULL_DATA_GUIDE.md)

These questions use the whole Harborstone Bank source system: branches and staff with their managers, customers with KYC profiles, addresses and quarterly credit scores, the product catalog, accounts with their details and joint holders, transactions and their status history, debit and credit cards with merchant transactions, and loans with terms, monthly payments and collateral, 5,100 rows in all. You join tables through dict indexes, parse dates, reconcile balances and build report-ready outputs. Use only the standard library.

Rules the data follows (the questions rely on them):

- `transaction_type` A = credit, B = debit, C = fee. Only **Closed** transactions are posted: `current_balance = opening_balance + Closed credits - Closed debits - Closed fees` (opening = 2024-01-01).
- Each account has one Primary holder (the account's `customer_id`); some add a Joint holder. Ownership per account sums to 100.
- Credit scores are quarterly: use the **latest** `score_date` per customer for current credit.
- Loan payments: Late = paid after the due date, Missed = not paid (`paid_date` None, `amount_paid` 0). Auto loans and mortgages are secured by collateral; personal loans are not. LTV = principal / appraised value.
- Only Approved card transactions are spend; fraud flags appear on approved rows only.
- Each branch has one Branch Manager (`manager_employee_id` None); everyone else reports to them.

Put [harborstone_full.py](harborstone_full.py) in the same folder as your answer file and start with `from harborstone_full import *`. The [full data guide](FULL_DATA_GUIDE.md) lists every table, column and join.

## Beginner

### FULL-B01 · Exploring the tables

Import the module and print every table name with its row count, largest first. Use `vars(harborstone_full)` and keep
only the upper-case names that hold a list.

### FULL-B02 · Lookups by key

Build `product_by_code` from PRODUCTS (product_code -> row) and print the name, category and base rate of `LN-MTG`,
`SAV-HY` and `CRD-CRE`.

### FULL-B03 · Staff

Count EMPLOYEES per `job_title` with `collections.Counter`, largest first, and print how many are not Active.

### FULL-B04 · Customer profiles

CUSTOMER_PROFILES is one row per customer. Print the names of the customers whose `kyc_status` is not `Verified`,
with their status and risk rating, sorted by name.

### FULL-B05 · Addresses

Every customer has exactly one primary address. Build `home = {customer_id: "City, ST"}` and print it for customers
1, 2 and 3, then the number of Mailing addresses.

### FULL-B06 · Accounts

Count the accounts per branch **city** (ACCOUNTS.branch_id -> BRANCHES.city) and print the five largest, ties by
city name.

### FULL-B07 · Code lookups

`transaction_type` is a code: A = credit, B = debit, C = fee. With a label dict, print per label the number of
transactions and their total amount (2 decimals).

### FULL-B08 · Cards

Count CARDS per `(card_type, card_status)` and add up the credit limits of credit cards. Debit cards have no limit
(`credit_limit` is None): skip them instead of crashing.

### FULL-B09 · Merchants

Group MERCHANTS into `{merchant_category: sorted set of category codes}` and print it.

### FULL-B10 · Card transactions

For CARD_TRANSACTIONS print, per `authorization_status`, the count and the total amount, and then how many approved
transactions are fraud-flagged.

### FULL-B11 · Loan payments

Count LOAN_PAYMENTS per `payment_status` and print each with its percentage (1 decimal).

### FULL-B12 · Collateral

Print the number of collateral items and the average `appraised_value` (whole dollars) per `collateral_type`.

### FULL-B13 · Dates and times

CREDIT_SCORES has one score per customer per quarter. Parse `score_date` with `date.fromisoformat`, label it `Q1` to
`Q4` from the month, and print the average score per quarter (whole number).

### FULL-B14 · Staff

Count the employees hired per year (from `hire_date`) and print the years in order.

### FULL-B15 · Status history

Count the rows of TRANSACTION_STATUS_HISTORY per `(from_status, to_status)` pair.

## Intermediate

### FULL-I01 · Credit scores

Build `latest = {customer_id: score row}` keeping the row with the largest `score_date` per customer (one pass, no
sorting of the whole list). Print the five customers with the lowest latest score.

### FULL-I02 · Dates and times

Write `age_on(dob, day)` (whole years; subtract one if the birthday has not come yet) and count customers per band on
2024-12-31: `18-29`, `30-44`, `45-64`, `65+`.

### FULL-I03 · Account holders

With `defaultdict(list)` list the holders of every account. Print the joint accounts (more than one holder) as
`account_number: [(name, role, percent), ...]` for the first three, and check that ownership sums to 100 for every
account.

### FULL-I04 · Staff

Map every employee to their manager's name (`manager_employee_id`). Print the five managers with the most **active**
direct reports, and check that every non-manager has a manager in the same branch.

### FULL-I05 · Card transactions

Approved card spend per merchant category: transactions, total and average ticket (2 decimals), largest total first.
Declined authorizations are not spend.

### FULL-I06 · Card transactions

Approved spend per month (`transaction_at[:7]`) split into debit and credit cards. Print a table with one line per
month.

### FULL-I07 · Loan payments

Delinquency rate per loan product (LOAN_PAYMENTS -> LOAN_TERMS.product_id -> PRODUCTS): instalments, Late or Missed,
and the rate in percent (1 decimal), highest first.

### FULL-I08 · Dates and times

For Late instalments compute the days between `due_date` and `paid_date`, then print the count, mean (1 decimal),
median and maximum with the `statistics` module. Missed instalments have no paid date: leave them out.

### FULL-I09 · Collateral

Loan-to-value = principal / appraised value. Join LOANS and LOAN_COLLATERAL and print the loans above 80% LTV (loan
reference, collateral type, LTV in percent with 1 decimal), highest first. How many loans have no collateral, and of
which product?

### FULL-I10 · Status history

For each transaction take the latest status-history row and compare its `to_status` with the transaction's
`status`. Print how many were checked and how many disagree.

### FULL-I11 · Addresses

For customers with a Mailing address, build `{name: {"Home": "City, ST", "Mailing": "City, ST"}}`. Print the first
three and how many receive mail in a different state.

### FULL-I12 · Transactions

Net flow per month of the **Closed** transactions: credits, debits plus fees, and net (credits minus the rest).
Print one line per month.

### FULL-I13 · Files

Write a branch directory to `branches.csv` with `csv.DictWriter`: branch code, name, city, number of accounts and
active staff. Read it back with `csv.DictReader` and print the row count and the first row.

### FULL-I14 · Credit scores

For each customer compare the first and the last score of the year (by `score_date`). Count customers whose score
went up, down or stayed the same, and print the five biggest drops.

### FULL-I15 · Credit scores

Compare the KYC `risk_rating` with the latest credit score: per rating print the customers, the average latest score
(whole number) and how many are below 620.

## Advanced

### FULL-A01 · Reconciliation

Reconcile every account: `opening_balance + Closed credits - Closed debits - Closed fees` must equal
`current_balance`. Use `Decimal` (convert floats through `str`) so cents add up exactly. Print the accounts checked,
the number that differ and the number of accounts with no transactions at all (their balance must equal the
opening balance).

### FULL-A02 · Running totals

Rebuild each account's running balance through the year with `itertools.accumulate`, starting from
`opening_balance` and applying Closed transactions in `posted_at` order. Print the five accounts whose balance went
lowest (account number, opening, lowest, closing) and confirm every closing balance equals `current_balance`.

### FULL-A03 · Loan payments

Collections watch loans that are delinquent (Late or Missed) two months **in a row**. Sort each loan's instalments by
`due_date`, compare neighbours with `itertools.pairwise`, and print every back-to-back pair (loan reference, both
due dates and statuses).

### FULL-A04 · Loan payments

Arrears = amount due minus amount paid. Per loan, sum the arrears and count the Missed instalments; print the five
loans with the highest arrears with the borrower's name.

### FULL-A05 · Functions and tests

Write `monthly_payment(principal, annual_rate, months)` for the standard amortised payment
`P * r / (1 - (1 + r) ** -n)` with `r = annual_rate / 1200` (handle a 0% rate: `P / n`). Check it against
`monthly_payment` in LOAN_TERMS (within one dollar) for every loan, and test the 0% case.

### FULL-A06 · Card transactions

Credit utilization: for each credit card and month, approved spend / credit limit. Print the five highest
utilizations (masked number, month, spend, limit, percent with 1 decimal).

### FULL-A07 · Avoiding fan-out

Build a per-customer exposure dict: deposits (sum of `current_balance` of their accounts), loan principal, cards and
approved card spend, each counted from its own table. Print the five customers with the most principal. Then show
the wrong total principal you get by adding the principal once per (loan, card) pair, as a join of LOANS and CARDS
on the customer would.

### FULL-A08 · Recursion

Write a recursive function `chain(employee_id)` that returns the list of names from an employee up to the top of
their management chain. Print the chain of three employees, then the maximum chain depth per job title.

### FULL-A09 · Nested JSON

Write `customer_360(customer_id)` returning a nested dict: name, KYC status and risk rating, latest credit score,
home address, accounts (number, product, role, balance), loans (reference, principal, status counts of payments) and
cards (type, status, approved spend). Print it for customer 1 with `json.dumps(..., indent=2)`.

### FULL-A10 · Data validation

Write a small data-quality framework: `{rule name: function returning the offending keys}` and a runner that prints
each rule, its count and up to three examples. Cover: one primary address per customer; ownership sums to 100; the
Primary holder is the account's customer; loans use the borrower's own account; card holders hold the card's account;
declined card transactions are never fraud-flagged; `customer_since` = earliest account `opened_date`; terminated
employees have a termination date.

### FULL-A11 · Dataclasses

Turn LOANS + LOAN_TERMS + LOAN_COLLATERAL into frozen, slotted `Loan` dataclasses with `Decimal` money, `date`
origination, an optional `appraised_value`, and an `ltv` property (None when there is no collateral). Print the five
highest-LTV loans and the number without collateral.

### FULL-A12 · Ranking with ties

Fraud rate per merchant category (flagged / approved transactions). Rank the categories with **dense ranking** (equal
rates share a rank) and print rank, category, approved, flagged and the rate (2 decimals).

### FULL-A13 · Reconciliation

Open and Pending transactions are not posted yet. For each account that has any, print the current balance, the
pending credits, the pending debits and fees, and the projected balance. Show the five lowest projected balances.

### FULL-A14 · Status history

Hours from a transaction's first status row to its Closed row (its posting). Per transaction label (credit, debit,
fee), print the count, average and slowest hours (1 decimal).

### FULL-A15 · Sets

Use set operations to answer three questions at once: which customers have a loan but no card, which have a credit
card but a latest credit score under 620, and which joint holders also own an account of their own (Primary somewhere)?
Print the counts and up to three names each.

## Expert

Expert questions are job-ready challenges: each one combines several ideas, has traps in the data and ends with **acceptance checks**. Paste the checks under your answer and run it: if every `assert` passes, your answer is correct.

### FULL-E01 · Reporting layer: a customer 360 table

Build `customer_table()` returning **one dict per customer** with: `customer_id`, `name`, `kyc_status`,
`risk_rating`, `latest_score`, `home_state`, `accounts` (held as Primary or Joint), `deposits` (sum of
`current_balance` of the accounts where the customer is the account's customer), `loans`, `principal`,
`missed_payments`, `cards` and `card_spend` (approved). Build every lookup once; never scan a table inside the loop.
Write it to `customers.csv` and read it back.

Traps: joint holders hold an account without owning its deposits; Missed payments belong to loans, not customers;
declined card transactions are not spend.

Acceptance checks:

```python
import csv
rows = customer_table()
assert len(rows) == 100 and len({r["customer_id"] for r in rows}) == 100
assert sum(r["accounts"] for r in rows) == 120 and sum(r["cards"] for r in rows) == 114
assert round(sum(r["deposits"] for r in rows), 2) == round(sum(a["current_balance"] for a in ACCOUNT_PROFILES), 2)
assert sum(r["principal"] for r in rows) == sum(l["principal"] for l in LOANS)
assert sum(r["missed_payments"] for r in rows) == 32
assert len(list(csv.DictReader(open("customers.csv", newline="")))) == 100
```

### FULL-E02 · Credit risk: delinquency by score band

Write `band_report()` that puts every loan into a band by the borrower's **latest** credit score (`<620`,
`620-679`, `680-739`, `740+`) and returns `{band: {"loans", "principal", "instalments", "late", "missed",
"delinquency_pct", "avg_rate"}}` (percent and rate with 1 and 2 decimals). A borrower with two loans counts both;
each instalment belongs to one loan. Also write `band(score)` with the edges exactly as listed.

Acceptance checks:

```python
report = band_report()
assert list(report) == ["<620", "620-679", "680-739", "740+"]
assert sum(b["loans"] for b in report.values()) == 100
assert sum(b["instalments"] for b in report.values()) == 1133
assert sum(b["late"] + b["missed"] for b in report.values()) == 106
assert (band(619), band(620), band(679), band(680), band(740)) == ("<620", "620-679", "620-679", "680-739", "740+")
```

### FULL-E03 · Collateral coverage report

Risk wants a loan-to-value report. Write `ltv_report()` returning `{(collateral_type, bucket): {"loans",
"principal", "appraised", "weighted_ltv", "arrears"}}` with buckets `<=60%`, `60-80%`, `80-95%`, `>95%` (a loan at
exactly 60% goes in `<=60%`). Weighted LTV is **total principal / total appraised value** in percent (1 decimal),
not the average of the ratios. Arrears = amount due minus amount paid on that loan's instalments. Loans without
collateral go under `("None", "missing")`. Compare with `Decimal`, not floats, at the bucket edges.

Acceptance checks:

```python
r = ltv_report()
assert sum(v["loans"] for v in r.values()) == 100
assert r[("None", "missing")]["loans"] == 5
assert all(v["weighted_ltv"] is None or 0 < v["weighted_ltv"] < 120 for v in r.values())
assert round(sum(v["arrears"] for v in r.values()), 2) == round(sum(p["amount_due"] - p["amount_paid"] for p in LOAN_PAYMENTS), 2)
assert bucket(Decimal("60"), Decimal("100")) == "<=60%" and bucket(Decimal("96"), Decimal("100")) == ">95%"
```

### FULL-E04 · Fraud case report

Write a class `FraudCases` built once from the card data. `cases()` returns one dict per card with at least one
fraud flag: `card`, `card_type`, `card_status`, `holder`, `account`, `first_flag_at`, `flags`, `tx_after` and
`amount_after` (approved transactions on the card **after** the first flag: how long the card stayed open), largest
`amount_after` first. `exposure(card_id, since)` returns the approved amount on a card after a timestamp.

Traps: count flags and later transactions separately (a card with 2 flags must not double its exposure); the first
flag is the earliest by time, not by id.

Acceptance checks:

```python
fc = FraudCases()
cases = fc.cases()
assert len(cases) == 17 and sum(c["flags"] for c in cases) == 19
assert cases == sorted(cases, key=lambda c: (-c["amount_after"], c["card"]))
assert all(c["tx_after"] >= 0 for c in cases)
c0 = cases[0]
assert fc.exposure(c0["card_id"], c0["first_flag_at"]) == c0["amount_after"]
```

### FULL-E05 · Event replay: balance as of any moment

A transaction changes the balance when it is **posted**: the moment its status history reaches `Closed`. Write
`balance_on(account_id, moment)` that starts from `opening_balance` (the balance at 2024-01-01T00:00:00) and applies
the transactions whose Closed history row is at or before `moment` (an ISO timestamp string). Build the posting
index once. Then print the total of all balances at the end of each quarter of 2024.

Traps: `posted_at` on the transaction is not the posting moment used here; Open and Pending transactions never post;
a timestamp string compares correctly with another only when both use the same format.

Acceptance checks:

```python
start = "2024-01-01T00:00:00"
assert all(balance_on(a["account_id"], start) == a["opening_balance"] for a in ACCOUNT_PROFILES)
assert all(abs(balance_on(a["account_id"], "2099-12-31T23:59:59") - a["current_balance"]) < 0.005 for a in ACCOUNT_PROFILES)
ends = [f"2024-{m}T23:59:59" for m in ("03-31", "06-30", "09-30", "12-31")]
totals = [round(sum(balance_on(a["account_id"], t) for a in ACCOUNT_PROFILES), 2) for t in ends]
assert len(set(totals)) == 4
```
