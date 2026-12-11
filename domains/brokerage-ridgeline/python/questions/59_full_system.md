# 59 · Full Source System (all 18 tables)

[All topics](README.md) · [Practice data](FULL_DATA_GUIDE.md)

These questions use the whole Ridgeline Securities source system: clients with suitability profiles and addresses, advisors and the history of who advised each account, account and security details, trade orders with their fills, commissions and status history, a full year of daily prices, year-end positions, dividends, cash movements and retirement-account beneficiaries, about 22,000 rows in all (the data is loaded from `ridgeline_full.json.gz`, so keep both files together). You join tables through dict indexes, parse dates, reconcile positions to fills and build report-ready outputs. Use only the standard library.

Rules the data follows (the questions rely on them):

- `routing_category` A = market, B = limit, C = scheduled. All orders are buys. Closed orders are fully filled, Open orders partially, Pending orders not at all: derive fill status from executed quantities.
- Commissions: ETFs trade free; stocks pay 0.05% of notional with a 1.00 minimum. Prices exclude charges.
- Positions (2024-12-31): quantity = executed quantity per account and security; `average_cost` = the quantity-weighted price; `market_value` = quantity x the 2024-12-31 close.
- Dividends: shares held **before** the ex-date x `amount_per_share`, paid on `pay_date` as a Dividend cash transaction. Cash amounts are unsigned: deposits and dividends add cash, advisory fees remove it.
- Advisor history is type-2: the current advisor has `end_date` None; about 15% of accounts changed advisor on 2024-07-01.

Put [ridgeline_full.py](ridgeline_full.py) in the same folder as your answer file and start with `from ridgeline_full import *`. The [full data guide](FULL_DATA_GUIDE.md) lists every table, column and join.

## Beginner

### FULL-B01 · Exploring the tables

Import the module and print every table with its row count, largest first (`vars(ridgeline_full)`, upper-case names
holding a list).

### FULL-B02 · Lookups by key

Build `by_symbol` from SECURITIES and `details` from SECURITY_DETAILS (both keyed for fast lookup). Print name, asset
class, sector and expense ratio of `SIM001`, `SIM026` and `SIM043`.

### FULL-B03 · Reference data

Count securities per `(asset_class, sector)` with `Counter` and print them sorted.

### FULL-B04 · Client profiles

Count clients per `risk_tolerance` and per `investment_objective` (two Counters).

### FULL-B05 · Addresses

Build `home = {client_id: "City, ST"}` from the primary addresses and print clients 1 to 3, then the number of
Mailing addresses.

### FULL-B06 · Accounts

Per `account_type` print the accounts, the margin-enabled ones and the tax treatments used.

### FULL-B07 · Advisors

Group ADVISORS by region into `{region: [full names sorted by hire date]}` and print it.

### FULL-B08 · Code lookups

`routing_category` A = market, B = limit, C = scheduled. Print per label the orders and their total
`estimated_value`.

### FULL-B09 · Executions

Per month (`executed_at[:7]`) print the fills, shares and notional (`executed_quantity * execution_price`, 2
decimals).

### FULL-B10 · Commissions

Sum `commission_amount` and `regulatory_fee` per asset class (COMMISSIONS -> EXECUTIONS -> TRADE_ORDERS ->
SECURITIES).

### FULL-B11 · Prices

Build `close = {(security_id, price_date): close_price}` from DAILY_PRICES and print the year-end (2024-12-31)
close of the five most expensive securities with their symbols.

### FULL-B12 · Positions

Print the five largest POSITIONS by `market_value` with account number and symbol.

### FULL-B13 · Dividends

Per dividend-paying symbol print the number of dividends and the yearly amount per share (4 decimals), largest
first.

### FULL-B14 · Cash

Per CASH_TRANSACTIONS `transaction_type` print the count and total amount. Which types add cash and which remove
it?

### FULL-B15 · Status history

Count TRADE_ORDER_STATUS_HISTORY rows per `(from_status, to_status)` pair.

## Intermediate

### FULL-I01 · Executions

Derive each order's fill status from EXECUTIONS: `Filled` (executed = requested), `Partial` or `Unfilled`. Count
orders per `(workflow_status, fill status)`.

### FULL-I02 · Executions

For orders with more than one fill print the requested quantity, the executed quantity, the quantity still open and
the VWAP (`sum(qty * price) / sum(qty)`, 4 decimals). Show the five with the most quantity open.

### FULL-I03 · Advisors

The current advisor row has `end_date` None. Count each advisor's current accounts (include advisors with none) and
check that every account has exactly one current advisor.

### FULL-I04 · Advisors

List the accounts that changed advisor: old advisor, new advisor and the change date. Check that both advisors serve
the account's region.

### FULL-I05 · Prices

For every security compute the 2024 return from the first close (2024-01-01) to the last (2024-12-31) in percent.
Print the three best and the three worst with their asset class.

### FULL-I06 · Prices

Every execution price must lie between that day's `low_price` and `high_price`. Index DAILY_PRICES by
`(security_id, date)` and count the fills outside the range.

### FULL-I07 · Cash

Advisory fees per account type: accounts charged, number of fees and total.

### FULL-I08 · Beneficiaries

Check that beneficiaries exist only on Retirement accounts and that each account's shares sum to 100. Print the
number of accounts with beneficiaries per account type and any bad totals.

### FULL-I09 · Dates and times

Count clients per age band on 2024-12-31 (`18-34`, `35-49`, `50-64`, `65+`) with an exact `age_on(dob, day)`.

### FULL-I10 · Status history

Compare the latest status-history row of each order with its `workflow_status`; print checked and mismatches.

### FULL-I11 · Addresses

How many clients with a Mailing address receive mail in another state? Print three examples.

### FULL-I12 · Positions

Year-end market value per sector with its share of the total (1 decimal), largest first.

### FULL-I13 · Files

Write each client's holdings summary to `holdings.json` (`{client_name: {"positions": n, "market_value": x}}`, only
clients with positions) with `json.dump`, read it back and print the number of clients and the largest one.

### FULL-I14 · Sets

Which clients hold nothing at year-end, and which accounts have dividends paid but no current position in that
security (they sold... or never could)? Use sets.

### FULL-I15 · Cash

Deposits per month (`transaction_date[:7]`): the number of deposits, the total and the largest single deposit. Some
accounts were funded in December 2023, before the first trade: include them.

## Advanced

### FULL-A01 · Concentration risk

Flag accounts with more than one position where a single position is over 40% of the account's market value. Print
account number, symbol, the share (1 decimal) and the number of positions, largest share first (top five), and the
count of flagged accounts.

### FULL-A02 · Reconciliation

Rebuild POSITIONS from EXECUTIONS: per `(account_id, security_id)` the quantity and the quantity-weighted average
cost. Compare with POSITIONS (quantity exactly, average cost within one cent) and report mismatches, plus positions
missing on either side.

### FULL-A03 · Functions and tests

Write `commission(asset_class, qty, price)` for the rule (ETF free; stocks 0.05% of notional, minimum 1.00, rounded
half-up to cents, as the broker's system does). Audit every fill in COMMISSIONS and test the minimum, the ETF case
and a half-cent case (50 shares at 156.20 = 3.905 -> 3.91) with asserts.

### FULL-A04 · Dividends

Recompute every dividend owed: for each dividend and account, the shares bought **before** the ex-date x
`amount_per_share`. Match them to the Dividend cash rows (account, security, pay date) and report owed, matched and
differences over one cent.

### FULL-A05 · Cash

Cash balance per account = deposits + dividends - advisory fees - the cost of fills (notional + commission +
regulatory fee). Print the five lowest balances and how many accounts are negative.

### FULL-A06 · Running totals

For the security with the highest total volume, compute a 20-day moving average of the close with a
`collections.deque(maxlen=20)` and print the last five days of the year with close, moving average and the day's
change in percent.

### FULL-A07 · Type-2 history

Write `advisor_on(account_id, day)` for the type-2 AccountAdvisors history (start <= day and end is None or >= day).
Count each advisor's accounts on 2024-03-31 and on 2024-12-31 and print the advisors whose book changed.

### FULL-A08 · Avoiding fan-out

Per client: positions market value, dividend income and advisory fees, each summed from its own table. Print the five
largest by market value. Then show the wrong market value total you get by adding each position once per cash row of
its account (a join of POSITIONS and CASH_TRANSACTIONS on the account).

### FULL-A09 · Nested JSON

Write `client_360(client_id)` returning a nested dict: name, profile (risk tolerance, objective, income band),
home address, accounts (number, type, current advisor, positions with symbol / quantity / market value, cash
movements by type) and beneficiaries. Print it for client 3 as JSON.

### FULL-A10 · Data validation

A data-quality framework (`{rule: function returning offending keys}` plus a runner) covering: one primary address per
client; retirement accounts are tax-deferred and never margin-enabled; one current advisor per account; advisors
serve their own region; only ETFs have an expense ratio; `client_since` = earliest account `opened_date`; every fill
has a commission row; fills never exceed the order.

### FULL-A11 · Dataclasses

Model a `Position` dataclass (frozen, slots) with `Decimal` quantity, average cost and market value, plus properties
`cost`, `gain` and `gain_pct`. Build them from POSITIONS and print the three biggest winners and losers by
`gain_pct`.

### FULL-A12 · Ranking with ties

Rank securities by year-end market value held (sum over positions) with **competition ranking** (1, 2, 2, 4) and
print the top ten with their rank.

### FULL-A13 · Suitability

Compliance flags Conservative clients whose stock holdings are more than 50% of their market value. Print them with
the stock share (1 decimal), highest first.

### FULL-A14 · Status history

Minutes from `submitted_at` to the first fill per routing label, and hours from the first status row to Closed in the
workflow. Print count and average for both.

### FULL-A15 · Generators

DAILY_PRICES has 18,300 rows. Write a generator `daily_moves(symbol)` that yields `(date, close, change_pct)` one day
at a time (sorted by date), and use it with `itertools.islice` and `max` to find the biggest one-day move of three
symbols without building a list of moves.

## Expert

Expert questions are job-ready challenges: each one combines several ideas, has traps in the data and ends with **acceptance checks**. Paste the checks under your answer and run it: if every `assert` passes, your answer is correct.

### FULL-E01 · Reporting layer: an order fact table

Build `order_facts()` with **one dict per order**: `order_id`, `order_date`, `routing` (label), `workflow_status`,
`account_id`, `client_id`, `symbol`, `asset_class`, `requested`, `filled`, `fill_status` (Filled, Partial,
Unfilled), `vwap` (None when unfilled), `notional`, `charges` (commission + regulatory fee) and `advisor_id` (the
**current** advisor). Every lookup once. Write the facts to `orders.csv` and read them back.

Traps: two fills must not double the order; accounts that changed advisor have two history rows; Pending orders have
no fills (VWAP None, not a ZeroDivisionError).

Acceptance checks:

```python
import csv
facts = order_facts()
assert len(facts) == 240 and len({f["order_id"] for f in facts}) == 240
assert sum(f["filled"] for f in facts) == sum(e["executed_quantity"] for e in EXECUTIONS)
assert round(sum(f["charges"] for f in facts), 2) == round(sum(c["commission_amount"] + c["regulatory_fee"] for c in COMMISSIONS), 2)
assert {f["fill_status"] for f in facts if f["workflow_status"] == "Pending"} == {"Unfilled"}
assert sum(f["vwap"] is None for f in facts) == 12
assert len(list(csv.DictReader(open("orders.csv", newline="")))) == 240
```

### FULL-E02 · Positions as of any date

Write a class `Portfolio` built once from EXECUTIONS, TRADE_ORDERS and DAILY_PRICES. `holdings(day)` returns
`{(account_id, security_id): quantity}` from the fills executed on or before `day`; `value(day)` returns the total
market value at that day's close (2 decimals). Print the value at every month-end of 2024.

Traps: a fill at 15:00 on the 31st counts for the 31st (compare dates, not timestamps); months have 28-31 days (use
`calendar.monthrange`); the year-end value must match POSITIONS.

Acceptance checks:

```python
p = Portfolio()
assert p.holdings("2023-12-31") == {}
year_end = p.holdings("2024-12-31")
assert year_end == {(x["account_id"], x["security_id"]): x["quantity"] for x in POSITIONS}
assert abs(p.value("2024-12-31") - sum(x["market_value"] for x in POSITIONS)) < 1.0
values = [p.value(f"2024-{m:02d}-{calendar.monthrange(2024, m)[1]}") for m in range(1, 13)]
assert values == sorted(values) or len(values) == 12
```

### FULL-E03 · Advisor book of business

Write `advisor_book()` returning one dict per advisor (all 20, including any with no accounts) with `advisor`,
`region`, `clients`, `accounts`, `market_value`, `gain` (market value - quantity x average cost), `fees` (advisory
fees of 2024) and `fee_pct` (fees / market value in percent, 2 decimals, None when there is no market value), using
the **current** advisor of each account. Sort by region, then market value (largest first), and add `region_rank`
(1 = largest in its region).

Acceptance checks:

```python
book = advisor_book()
assert len(book) == 20 and sum(b["accounts"] for b in book) == 100
assert round(sum(b["market_value"] for b in book), 2) == round(sum(p["market_value"] for p in POSITIONS), 2)
assert round(sum(b["fees"] for b in book), 2) == round(sum(c["amount"] for c in CASH_TRANSACTIONS if c["transaction_type"] == "AdvisoryFee" and c["transaction_date"].startswith("2024")), 2)
assert all(b["region_rank"] == 1 for b in book if b is next(x for x in book if x["region"] == b["region"]))
```

### FULL-E04 · Best execution report

For each order with fills compare its VWAP with the **typical price** `(high + low + close) / 3` of its security on
the date of its first fill. Slippage in basis points = `10000 * (vwap - typical) / typical` (negative is better for
a buy). Write `best_execution()` returning `{routing label: {"orders", "avg_bps", "better_pct", "worst_bps"}}` (1
decimal each).

Acceptance checks:

```python
r = best_execution()
assert set(r) == {"Market", "Limit", "Scheduled"}
assert sum(v["orders"] for v in r.values()) == 228
assert all(-1000 < v["avg_bps"] < 1000 and 0 <= v["better_pct"] <= 100 for v in r.values())
assert all(v["worst_bps"] >= v["avg_bps"] for v in r.values())
```

### FULL-E05 · Cash ledger with an audit trail

Build `ledger(account_id)`: every cash event of an account in time order (deposits, dividends, advisory fees and the
cost of each fill = notional + commission + regulatory fee) as `(date, kind, signed amount, running balance)`, using
`heapq.merge` over the already-sorted event streams. Add `overdrafts()` returning the accounts whose running balance
ever drops below zero, with the first date and the lowest balance.

Acceptance checks:

```python
rows = ledger(1)
assert rows == sorted(rows, key=lambda r: (r[0], r[1]))
assert all(abs(b[3] - (a[3] + b[2])) < 0.005 for a, b in zip(rows, rows[1:]))
total = sum(r[2] for r in rows)
assert abs(rows[-1][3] - total) < 0.005
od = overdrafts()
assert all(v["lowest"] < 0 for v in od.values())
assert set(od) <= {a["account_id"] for a in BROKERAGE_ACCOUNTS}
```
