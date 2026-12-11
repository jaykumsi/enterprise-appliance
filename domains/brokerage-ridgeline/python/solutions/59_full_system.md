# 59 · Full Source System (all 18 tables) — instructor solutions

[Instructor index](README.md) · [Student questions](../questions/59_full_system.md) · Source: [59_full_system.py](59_full_system.py)

Reference answers only: any answer that produces the same result is acceptable. Output shown is from an actual run against `ridgeline_full.py`.

## Beginner

### FULL-B01 · Exploring the tables

Import the module and print every table with its row count, largest first (`vars(ridgeline_full)`, upper-case names
holding a list).

```python
import ridgeline_full
tables = {n: r for n, r in vars(ridgeline_full).items() if n.isupper() and isinstance(r, list)}
for n, r in sorted(tables.items(), key=lambda kv: -len(kv[1])):
    print(f"{n:28} {len(r):>6}")
print("total", sum(len(r) for r in tables.values()))
```

Output:

```text
DAILY_PRICES                  18300
CASH_TRANSACTIONS              1004
TRADE_ORDER_STATUS_HISTORY      672
EXECUTIONS                      304
COMMISSIONS                     304
TRADE_ORDERS                    240
POSITIONS                       225
CLIENT_ADDRESSES                134
ACCOUNT_ADVISORS                117
CLIENTS                         100
BROKERAGE_ACCOUNTS              100
CLIENT_PROFILES                 100
ACCOUNT_DETAILS                 100
SECURITIES                       50
SECURITY_DETAILS                 50
DIVIDENDS                        48
ACCOUNT_BENEFICIARIES            46
ADVISORS                         20
total 21914
```

### FULL-B02 · Lookups by key

Build `by_symbol` from SECURITIES and `details` from SECURITY_DETAILS (both keyed for fast lookup). Print name, asset
class, sector and expense ratio of `SIM001`, `SIM026` and `SIM043`.

```python
from ridgeline_full import SECURITIES, SECURITY_DETAILS
by_symbol = {s["symbol"]: s for s in SECURITIES}
details = {d["security_id"]: d for d in SECURITY_DETAILS}
for sym in ("SIM001", "SIM026", "SIM043"):
    s = by_symbol[sym]
    d = details[s["security_id"]]
    print(sym, s["security_name"], s["asset_class"], d["sector"], d["expense_ratio_percent"])
```

Output:

```text
SIM001 Cedar Grove Industries Stock Industrials None
SIM026 Cedar Grove Diversified Equity ETF ETF International 0.23
SIM043 Juniper Hill Diversified Equity ETF ETF International 0.05
```

### FULL-B03 · Reference data

Count securities per `(asset_class, sector)` with `Counter` and print them sorted.

```python
from collections import Counter
from ridgeline_full import SECURITIES, SECURITY_DETAILS
sector = {d["security_id"]: d["sector"] for d in SECURITY_DETAILS}
for (ac, sec), n in sorted(Counter((s["asset_class"], sector[s["security_id"]]) for s in SECURITIES).items()):
    print(f"{ac:6} {sec:14} {n}")
```

Output:

```text
ETF    Bond           8
ETF    Broad Market   7
ETF    Dividend       4
ETF    International  6
Stock  Consumer       2
Stock  Energy         5
Stock  Financials     2
Stock  Healthcare     6
Stock  Industrials    4
Stock  Materials      2
Stock  Technology     2
Stock  Utilities      2
```

### FULL-B04 · Client profiles

Count clients per `risk_tolerance` and per `investment_objective` (two Counters).

```python
from collections import Counter
from ridgeline_full import CLIENT_PROFILES
print(dict(Counter(p["risk_tolerance"] for p in CLIENT_PROFILES)))
print(dict(Counter(p["investment_objective"] for p in CLIENT_PROFILES)))
```

Output:

```text
{'Moderate': 40, 'Conservative': 32, 'Aggressive': 28}
{'Retirement': 26, 'Income': 28, 'Balanced': 19, 'Growth': 27}
```

### FULL-B05 · Addresses

Build `home = {client_id: "City, ST"}` from the primary addresses and print clients 1 to 3, then the number of
Mailing addresses.

```python
from ridgeline_full import CLIENT_ADDRESSES
home = {a["client_id"]: f"{a['city']}, {a['state']}" for a in CLIENT_ADDRESSES if a["is_primary"]}
for cid in (1, 2, 3):
    print(cid, home[cid])
print("mailing:", sum(a["address_type"] == "Mailing" for a in CLIENT_ADDRESSES))
```

Output:

```text
1 Columbus, OH
2 Dallas, TX
3 Seattle, WA
mailing: 34
```

### FULL-B06 · Accounts

Per `account_type` print the accounts, the margin-enabled ones and the tax treatments used.

```python
from ridgeline_full import ACCOUNT_DETAILS
for t in sorted({a["account_type"] for a in ACCOUNT_DETAILS}):
    rows = [a for a in ACCOUNT_DETAILS if a["account_type"] == t]
    print(t, len(rows), "margin:", sum(a["margin_enabled"] for a in rows), {a["tax_treatment"] for a in rows})
```

Output:

```text
Individual 67 margin: 24 {'Taxable'}
Retirement 33 margin: 0 {'TaxDeferred'}
```

### FULL-B07 · Advisors

Group ADVISORS by region into `{region: [full names sorted by hire date]}` and print it.

```python
from collections import defaultdict
from ridgeline_full import ADVISORS
by_region = defaultdict(list)
for a in sorted(ADVISORS, key=lambda a: a["hire_date"]):
    by_region[a["region"]].append(f"{a['first_name']} {a['last_name']}")
for r in sorted(by_region):
    print(r, by_region[r])
```

Output:

```text
East ['Chloe Singh', 'Noah Ahmed', 'Joseph Robinson', 'Joseph Garcia', 'Amelia Singh']
North ['David Shah', 'Benjamin Clark', 'Amelia Martinez', 'Alexander Wilson', 'Liam Patel']
South ['Mason Garcia', 'Scarlett Garcia', 'Amelia Kim', 'Sophia Chen', 'Samuel Ahmed']
West ['Alexander Carter', 'Mason Walker', 'Ella Reed', 'Mason Martinez', 'Elijah Robinson']
```

### FULL-B08 · Code lookups

`routing_category` A = market, B = limit, C = scheduled. Print per label the orders and their total
`estimated_value`.

```python
from ridgeline_full import TRADE_ORDERS
label = {"A": "Market", "B": "Limit", "C": "Scheduled"}
for code, name in label.items():
    rows = [o for o in TRADE_ORDERS if o["routing_category"] == code]
    print(f"{name:9} {len(rows):>4} {sum(o['estimated_value'] for o in rows):12.2f}")
```

Output:

```text
Market     131    982581.35
Limit       53    328998.20
Scheduled   56    432594.70
```

### FULL-B09 · Executions

Per month (`executed_at[:7]`) print the fills, shares and notional (`executed_quantity * execution_price`, 2
decimals).

```python
from collections import defaultdict
from ridgeline_full import EXECUTIONS
m = defaultdict(lambda: [0, 0.0, 0.0])
for e in EXECUTIONS:
    row = m[e["executed_at"][:7]]
    row[0] += 1
    row[1] += e["executed_quantity"]
    row[2] += e["executed_quantity"] * e["execution_price"]
for k in sorted(m):
    print(k, m[k][0], int(m[k][1]), f"{m[k][2]:.2f}")
```

Output:

```text
2024-01 28 1025 165257.05
2024-02 25 915 107997.20
2024-03 27 1370 132417.35
2024-04 26 1125 94350.00
2024-05 27 1480 127969.30
2024-06 27 1090 163413.60
2024-07 26 1525 232729.95
2024-08 27 1265 151871.35
2024-09 27 1115 115434.95
2024-10 26 1055 97011.75
2024-11 27 589 74018.63
2024-12 11 312 53770.51
```

### FULL-B10 · Commissions

Sum `commission_amount` and `regulatory_fee` per asset class (COMMISSIONS -> EXECUTIONS -> TRADE_ORDERS ->
SECURITIES).

```python
from collections import defaultdict
from ridgeline_full import COMMISSIONS, EXECUTIONS, SECURITIES, TRADE_ORDERS
asset = {s["security_id"]: s["asset_class"] for s in SECURITIES}
sec_of_order = {o["order_id"]: o["security_id"] for o in TRADE_ORDERS}
order_of_exec = {e["execution_id"]: e["order_id"] for e in EXECUTIONS}
tot = defaultdict(lambda: [0, 0.0, 0.0])
for c in COMMISSIONS:
    row = tot[asset[sec_of_order[order_of_exec[c["execution_id"]]]]]
    row[0] += 1
    row[1] += c["commission_amount"]
    row[2] += c["regulatory_fee"]
for k, (n, com, fee) in sorted(tot.items()):
    print(f"{k:6} fills {n} commission {com:.2f} regulatory {fee:.2f}")
```

Output:

```text
ETF    fills 152 commission 0.00 regulatory 24.26
Stock  fills 152 commission 364.56 regulatory 17.99
```

### FULL-B11 · Prices

Build `close = {(security_id, price_date): close_price}` from DAILY_PRICES and print the year-end (2024-12-31)
close of the five most expensive securities with their symbols.

```python
from ridgeline_full import DAILY_PRICES, SECURITIES
close = {(p["security_id"], p["price_date"]): p["close_price"] for p in DAILY_PRICES}
sym = {s["security_id"]: s["symbol"] for s in SECURITIES}
year_end = sorted(((close[sid, "2024-12-31"], sym[sid]) for sid in sym), reverse=True)
for price, s in year_end[:5]:
    print(s, price)
```

Output:

```text
SIM037 250.5773
SIM032 244.77
SIM023 239.8832
SIM050 239.1266
SIM035 237.2279
```

### FULL-B12 · Positions

Print the five largest POSITIONS by `market_value` with account number and symbol.

```python
from ridgeline_full import BROKERAGE_ACCOUNTS, POSITIONS, SECURITIES
acct = {a["account_id"]: a["account_number"] for a in BROKERAGE_ACCOUNTS}
sym = {s["security_id"]: s["symbol"] for s in SECURITIES}
for p in sorted(POSITIONS, key=lambda p: -p["market_value"])[:5]:
    print(acct[p["account_id"]], sym[p["security_id"]], p["quantity"], p["average_cost"], p["market_value"])
```

Output:

```text
82010000000036 SIM032 200.0 244.07 48954.0
82010000000021 SIM031 200.0 216.81 43151.52
82010000000022 SIM031 200.0 214.08 43151.52
82010000000052 SIM017 200.0 226.64 42489.16
82010000000048 SIM044 200.0 211.17 40158.66
```

### FULL-B13 · Dividends

Per dividend-paying symbol print the number of dividends and the yearly amount per share (4 decimals), largest
first.

```python
from collections import defaultdict
from ridgeline_full import DIVIDENDS, SECURITIES
sym = {s["security_id"]: s["symbol"] for s in SECURITIES}
per = defaultdict(list)
for d in DIVIDENDS:
    per[sym[d["security_id"]]].append(d["amount_per_share"])
for s, v in sorted(per.items(), key=lambda kv: -sum(kv[1])):
    print(s, len(v), f"{sum(v):.4f}")
```

Output:

```text
SIM014 4 4.8158
SIM013 4 4.4621
SIM015 4 4.3720
SIM006 4 3.7190
SIM010 4 3.6821
SIM021 4 2.3834
SIM007 4 2.2266
SIM022 4 1.9031
SIM003 4 1.1882
SIM016 4 1.1543
SIM025 4 0.5493
SIM018 4 0.3747
```

### FULL-B14 · Cash

Per CASH_TRANSACTIONS `transaction_type` print the count and total amount. Which types add cash and which remove
it?

```python
from ridgeline_full import CASH_TRANSACTIONS
sign = {"Deposit": "+", "Dividend": "+", "AdvisoryFee": "-"}
for t in sorted({c["transaction_type"] for c in CASH_TRANSACTIONS}):
    rows = [c["amount"] for c in CASH_TRANSACTIONS if c["transaction_type"] == t]
    print(f"{sign[t]} {t:12} {len(rows):>4} {sum(rows):12.2f}")
```

Output:

```text
- AdvisoryFee   400     14953.35
+ Deposit       481   2247288.87
+ Dividend      123      4207.48
```

### FULL-B15 · Status history

Count TRADE_ORDER_STATUS_HISTORY rows per `(from_status, to_status)` pair.

```python
from collections import Counter
from ridgeline_full import TRADE_ORDER_STATUS_HISTORY
for (a, b), n in Counter((h["from_status"], h["to_status"]) for h in TRADE_ORDER_STATUS_HISTORY).items():
    print(f"{str(a):8} -> {b:8} {n}")
```

Output:

```text
None     -> Pending  240
Pending  -> Open     228
Open     -> Closed   204
```

## Intermediate

### FULL-I01 · Executions

Derive each order's fill status from EXECUTIONS: `Filled` (executed = requested), `Partial` or `Unfilled`. Count
orders per `(workflow_status, fill status)`.

```python
from collections import Counter, defaultdict
from ridgeline_full import EXECUTIONS, TRADE_ORDERS
filled = defaultdict(float)
for e in EXECUTIONS:
    filled[e["order_id"]] += e["executed_quantity"]

def status(o):
    q = filled[o["order_id"]]
    return "Unfilled" if q == 0 else "Partial" if q < o["requested_quantity"] else "Filled"

print(dict(Counter((o["workflow_status"], status(o)) for o in TRADE_ORDERS)))
```

Output:

```text
{('Closed', 'Filled'): 204, ('Open', 'Partial'): 24, ('Pending', 'Unfilled'): 12}
```

### FULL-I02 · Executions

For orders with more than one fill print the requested quantity, the executed quantity, the quantity still open and
the VWAP (`sum(qty * price) / sum(qty)`, 4 decimals). Show the five with the most quantity open.

```python
from collections import defaultdict
from ridgeline_full import EXECUTIONS, TRADE_ORDERS
fills = defaultdict(list)
for e in EXECUTIONS:
    fills[e["order_id"]].append((e["executed_quantity"], e["execution_price"]))
order = {o["order_id"]: o for o in TRADE_ORDERS}
rows = []
for oid, fs in fills.items():
    if len(fs) > 1:
        qty = sum(q for q, _ in fs)
        rows.append((order[oid]["requested_quantity"] - qty, order[oid]["order_reference"],
                     order[oid]["requested_quantity"], qty, sum(q * p for q, p in fs) / qty))
for open_q, ref, req, qty, vwap in sorted(rows, key=lambda r: (-r[0], r[1]))[:5]:
    print(f"{ref} requested {req} executed {qty:g} open {open_q:g} vwap {vwap:.4f}")
```

**Note:** Weight the price by quantity: the plain average of fill prices is wrong when fills differ in size.

Output:

```text
BRO-20241115-00210 requested 200 executed 100 open 100 vwap 170.1400
BRO-20241119-00213 requested 200 executed 100 open 100 vwap 49.9300
BRO-20241203-00222 requested 100 executed 50 open 50 vwap 113.6300
BRO-20241212-00228 requested 25 executed 12 open 13 vwap 255.7800
BRO-20241208-00225 requested 20 executed 10 open 10 vwap 50.8700
```

### FULL-I03 · Advisors

The current advisor row has `end_date` None. Count each advisor's current accounts (include advisors with none) and
check that every account has exactly one current advisor.

```python
from collections import Counter
from ridgeline_full import ACCOUNT_ADVISORS, ADVISORS
current = Counter(a["advisor_id"] for a in ACCOUNT_ADVISORS if a["end_date"] is None)
per_account = Counter(a["account_id"] for a in ACCOUNT_ADVISORS if a["end_date"] is None)
for a in sorted(ADVISORS, key=lambda a: (-current[a["advisor_id"]], a["last_name"]))[:5]:
    print(f"{a['first_name']} {a['last_name']:10} {a['region']:6} {current[a['advisor_id']]}")
print("one current advisor per account:", set(per_account.values()) == {1} and len(per_account) == 100)
```

Output:

```text
Amelia Kim        South  12
Samuel Ahmed      South  8
Mason Martinez   West   7
Scarlett Garcia     South  6
Amelia Martinez   North  6
one current advisor per account: True
```

### FULL-I04 · Advisors

List the accounts that changed advisor: old advisor, new advisor and the change date. Check that both advisors serve
the account's region.

```python
from collections import defaultdict
from ridgeline_full import ACCOUNT_ADVISORS, ADVISORS, BROKERAGE_ACCOUNTS
adv = {a["advisor_id"]: a for a in ADVISORS}
region = {a["account_id"]: a["region"] for a in BROKERAGE_ACCOUNTS}
hist = defaultdict(list)
for a in ACCOUNT_ADVISORS:
    hist[a["account_id"]].append(a)
changes = []
for acct, rows in sorted(hist.items()):
    rows.sort(key=lambda r: r["start_date"])
    for old, new in zip(rows, rows[1:]):
        changes.append((acct, adv[old["advisor_id"]]["last_name"], adv[new["advisor_id"]]["last_name"], new["start_date"],
                        adv[old["advisor_id"]]["region"] == adv[new["advisor_id"]]["region"] == region[acct]))
for c in changes[:5]:
    print(*c)
print(len(changes), "changes; all in region:", all(c[-1] for c in changes))
```

Output:

```text
3 Martinez Robinson 2024-07-01 True
4 Robinson Garcia 2024-07-01 True
13 Kim Ahmed 2024-07-01 True
19 Wilson Shah 2024-07-01 True
25 Singh Ahmed 2024-07-01 True
17 changes; all in region: True
```

### FULL-I05 · Prices

For every security compute the 2024 return from the first close (2024-01-01) to the last (2024-12-31) in percent.
Print the three best and the three worst with their asset class.

```python
from ridgeline_full import DAILY_PRICES, SECURITIES
close = {(p["security_id"], p["price_date"]): p["close_price"] for p in DAILY_PRICES}
ret = sorted(((100 * (close[s["security_id"], "2024-12-31"] / close[s["security_id"], "2024-01-01"] - 1),
               s["symbol"], s["asset_class"]) for s in SECURITIES), reverse=True)
for r, sym, ac in ret[:3] + ret[-3:]:
    print(f"{sym} {ac:5} {r:6.2f}%")
```

Output:

```text
SIM041 ETF     8.68%
SIM034 ETF     6.49%
SIM049 ETF     6.26%
SIM026 ETF    -5.55%
SIM010 Stock  -5.69%
SIM017 Stock  -6.76%
```

### FULL-I06 · Prices

Every execution price must lie between that day's `low_price` and `high_price`. Index DAILY_PRICES by
`(security_id, date)` and count the fills outside the range.

```python
from ridgeline_full import DAILY_PRICES, EXECUTIONS, TRADE_ORDERS
day = {(p["security_id"], p["price_date"]): p for p in DAILY_PRICES}
sec = {o["order_id"]: o["security_id"] for o in TRADE_ORDERS}
outside = [e["execution_id"] for e in EXECUTIONS
           if not day[sec[e["order_id"]], e["executed_at"][:10]]["low_price"] <= e["execution_price"]
           <= day[sec[e["order_id"]], e["executed_at"][:10]]["high_price"]]
print("fills", len(EXECUTIONS), "outside the day's range", outside)
```

Output:

```text
fills 304 outside the day's range []
```

### FULL-I07 · Cash

Advisory fees per account type: accounts charged, number of fees and total.

```python
from collections import defaultdict
from ridgeline_full import ACCOUNT_DETAILS, CASH_TRANSACTIONS
atype = {a["account_id"]: a["account_type"] for a in ACCOUNT_DETAILS}
agg = defaultdict(lambda: [set(), 0, 0.0])
for c in CASH_TRANSACTIONS:
    if c["transaction_type"] == "AdvisoryFee":
        row = agg[atype[c["account_id"]]]
        row[0].add(c["account_id"])
        row[1] += 1
        row[2] += c["amount"]
for t, (accts, n, total) in sorted(agg.items()):
    print(f"{t:11} accounts {len(accts)} fees {n} total {total:.2f}")
```

Output:

```text
Individual  accounts 67 fees 268 total 9949.66
Retirement  accounts 33 fees 132 total 5003.69
```

### FULL-I08 · Beneficiaries

Check that beneficiaries exist only on Retirement accounts and that each account's shares sum to 100. Print the
number of accounts with beneficiaries per account type and any bad totals.

```python
from collections import Counter, defaultdict
from ridgeline_full import ACCOUNT_BENEFICIARIES, ACCOUNT_DETAILS
atype = {a["account_id"]: a["account_type"] for a in ACCOUNT_DETAILS}
total = defaultdict(float)
for b in ACCOUNT_BENEFICIARIES:
    total[b["account_id"]] += b["share_percent"]
print(dict(Counter(atype[a] for a in total)))
print("bad totals:", {a: t for a, t in total.items() if round(t, 2) != 100})
```

Output:

```text
{'Retirement': 33}
bad totals: {}
```

### FULL-I09 · Dates and times

Count clients per age band on 2024-12-31 (`18-34`, `35-49`, `50-64`, `65+`) with an exact `age_on(dob, day)`.

```python
from collections import Counter
from datetime import date
from ridgeline_full import CLIENT_PROFILES

def age_on(dob, day):
    b = date.fromisoformat(dob)
    return day.year - b.year - ((day.month, day.day) < (b.month, b.day))

band = lambda a: "18-34" if a < 35 else "35-49" if a < 50 else "50-64" if a < 65 else "65+"  # noqa: E731
print(dict(sorted(Counter(band(age_on(p["date_of_birth"], date(2024, 12, 31))) for p in CLIENT_PROFILES).items())))
```

Output:

```text
{'18-34': 30, '35-49': 21, '50-64': 29, '65+': 20}
```

### FULL-I10 · Status history

Compare the latest status-history row of each order with its `workflow_status`; print checked and mismatches.

```python
from ridgeline_full import TRADE_ORDER_STATUS_HISTORY, TRADE_ORDERS
latest = {}
for h in TRADE_ORDER_STATUS_HISTORY:
    if h["order_id"] not in latest or h["changed_at"] > latest[h["order_id"]]["changed_at"]:
        latest[h["order_id"]] = h
bad = [o["order_id"] for o in TRADE_ORDERS if latest[o["order_id"]]["to_status"] != o["workflow_status"]]
print("checked", len(latest), "mismatches", len(bad))
```

Output:

```text
checked 240 mismatches 0
```

### FULL-I11 · Addresses

How many clients with a Mailing address receive mail in another state? Print three examples.

```python
from collections import defaultdict
from ridgeline_full import CLIENT_ADDRESSES, CLIENTS
name = {c["client_id"]: c["client_name"] for c in CLIENTS}
st = defaultdict(dict)
for a in CLIENT_ADDRESSES:
    st[a["client_id"]][a["address_type"]] = a["state"]
diff = sorted(name[c] for c, k in st.items() if "Mailing" in k and k["Mailing"] != k["Home"])
print(len(diff), diff[:3])
```

Output:

```text
31 ['Alexander Davis', 'Amelia Hughes', 'Avery Patel']
```

### FULL-I12 · Positions

Year-end market value per sector with its share of the total (1 decimal), largest first.

```python
from collections import defaultdict
from ridgeline_full import POSITIONS, SECURITY_DETAILS
sector = {d["security_id"]: d["sector"] for d in SECURITY_DETAILS}
mv = defaultdict(float)
for p in POSITIONS:
    mv[sector[p["security_id"]]] += p["market_value"]
total = sum(mv.values())
for s, v in sorted(mv.items(), key=lambda kv: -kv[1]):
    print(f"{s:14} {v:12.2f} {100 * v / total:5.1f}%")
```

Output:

```text
Bond              268695.49  17.7%
Broad Market      257329.34  17.0%
International     215197.25  14.2%
Energy            167047.20  11.0%
Healthcare        151478.59  10.0%
Dividend          133623.84   8.8%
Consumer          111678.86   7.4%
Industrials       102028.63   6.7%
Financials         42935.03   2.8%
Materials          37164.38   2.5%
Utilities          22872.25   1.5%
Technology          3834.85   0.3%
```

### FULL-I13 · Files

Write each client's holdings summary to `holdings.json` (`{client_name: {"positions": n, "market_value": x}}`, only
clients with positions) with `json.dump`, read it back and print the number of clients and the largest one.

```python
import json
from collections import defaultdict
from ridgeline_full import BROKERAGE_ACCOUNTS, CLIENTS, POSITIONS
client_of = {a["account_id"]: a["client_id"] for a in BROKERAGE_ACCOUNTS}
name = {c["client_id"]: c["client_name"] for c in CLIENTS}
summary = defaultdict(lambda: {"positions": 0, "market_value": 0.0})
for p in POSITIONS:
    s = summary[name[client_of[p["account_id"]]]]
    s["positions"] += 1
    s["market_value"] = round(s["market_value"] + p["market_value"], 2)
with open("holdings.json", "w", encoding="utf-8") as f:
    json.dump(summary, f, indent=2)
with open("holdings.json", encoding="utf-8") as f:
    back = json.load(f)
print(len(back), max(back.items(), key=lambda kv: kv[1]["market_value"]))
```

Output:

```text
85 ('Avery Lewis', {'positions': 3, 'market_value': 90071.92})
```

### FULL-I14 · Sets

Which clients hold nothing at year-end, and which accounts have dividends paid but no current position in that
security (they sold... or never could)? Use sets.

```python
from ridgeline_full import BROKERAGE_ACCOUNTS, CASH_TRANSACTIONS, CLIENTS, POSITIONS
client_of = {a["account_id"]: a["client_id"] for a in BROKERAGE_ACCOUNTS}
holders = {client_of[p["account_id"]] for p in POSITIONS}
print("clients without positions:", len({c["client_id"] for c in CLIENTS} - holders))
held = {(p["account_id"], p["security_id"]) for p in POSITIONS}
paid = {(c["account_id"], c["security_id"]) for c in CASH_TRANSACTIONS if c["transaction_type"] == "Dividend"}
print("dividend pairs not held at year-end:", len(paid - held), "of", len(paid))
```

Output:

```text
clients without positions: 15
dividend pairs not held at year-end: 0 of 55
```

### FULL-I15 · Cash

Deposits per month (`transaction_date[:7]`): the number of deposits, the total and the largest single deposit. Some
accounts were funded in December 2023, before the first trade: include them.

```python
from collections import defaultdict
from ridgeline_full import CASH_TRANSACTIONS
months = defaultdict(list)
for c in CASH_TRANSACTIONS:
    if c["transaction_type"] == "Deposit":
        months[c["transaction_date"][:7]].append(c["amount"])
for m in sorted(months):
    v = months[m]
    print(f"{m} {len(v):>3} {sum(v):12.2f} max {max(v):10.2f}")
```

Output:

```text
2023-12  10    392885.30 max   69583.16
2024-01  51    404951.14 max   67915.91
2024-02  41    186093.19 max   58876.24
2024-03  43    347661.26 max   90604.86
2024-04  43    214147.21 max   64101.23
2024-05  39    224791.72 max  132039.17
2024-06  38     74065.53 max   44574.76
2024-07  41    223420.44 max   86691.11
2024-08  37     59626.63 max   38250.68
2024-09  36     78763.92 max   31239.28
2024-10  34     12097.72 max    3847.72
2024-11  35     20534.81 max   11992.28
2024-12  33      8250.00 max     250.00
```

## Advanced

### FULL-A01 · Concentration risk

Flag accounts with more than one position where a single position is over 40% of the account's market value. Print
account number, symbol, the share (1 decimal) and the number of positions, largest share first (top five), and the
count of flagged accounts.

```python
from collections import defaultdict
from ridgeline_full import BROKERAGE_ACCOUNTS, POSITIONS, SECURITIES
by_account = defaultdict(list)
for p in POSITIONS:
    by_account[p["account_id"]].append(p)
number = {a["account_id"]: a["account_number"] for a in BROKERAGE_ACCOUNTS}
sym = {s["security_id"]: s["symbol"] for s in SECURITIES}
flags = []
for acct, ps in by_account.items():
    total = sum(p["market_value"] for p in ps)
    top = max(ps, key=lambda p: p["market_value"])
    if len(ps) > 1 and top["market_value"] > 0.4 * total:
        flags.append((100 * top["market_value"] / total, number[acct], sym[top["security_id"]], len(ps)))
for share, acct, s, n in sorted(flags, reverse=True)[:5]:
    print(f"{acct} {s} {share:5.1f}% of {n} positions")
print(len(flags), "accounts flagged")
```

Output:

```text
82010000000070 SIM043  98.2% of 2 positions
82010000000063 SIM004  97.1% of 2 positions
82010000000094 SIM014  97.0% of 3 positions
82010000000043 SIM011  96.9% of 2 positions
82010000000042 SIM028  96.8% of 2 positions
64 accounts flagged
```

### FULL-A02 · Reconciliation

Rebuild POSITIONS from EXECUTIONS: per `(account_id, security_id)` the quantity and the quantity-weighted average
cost. Compare with POSITIONS (quantity exactly, average cost within one cent) and report mismatches, plus positions
missing on either side.

```python
from collections import defaultdict
from ridgeline_full import EXECUTIONS, POSITIONS, TRADE_ORDERS
order = {o["order_id"]: o for o in TRADE_ORDERS}
agg = defaultdict(lambda: [0.0, 0.0])
for e in EXECUTIONS:
    o = order[e["order_id"]]
    row = agg[o["account_id"], o["security_id"]]
    row[0] += e["executed_quantity"]
    row[1] += e["executed_quantity"] * e["execution_price"]
pos = {(p["account_id"], p["security_id"]): p for p in POSITIONS}
qty_bad = [k for k in pos if k in agg and agg[k][0] != pos[k]["quantity"]]
cost_bad = [k for k in pos if k in agg and abs(agg[k][1] / agg[k][0] - pos[k]["average_cost"]) > 0.01]
print("positions", len(pos), "rebuilt", len(agg))
print("missing in rebuild", set(pos) - set(agg), "missing in positions", set(agg) - set(pos))
print("quantity mismatches", qty_bad, "cost mismatches", cost_bad)
```

Output:

```text
positions 225 rebuilt 225
missing in rebuild set() missing in positions set()
quantity mismatches [] cost mismatches []
```

### FULL-A03 · Functions and tests

Write `commission(asset_class, qty, price)` for the rule (ETF free; stocks 0.05% of notional, minimum 1.00, rounded
half-up to cents, as the broker's system does). Audit every fill in COMMISSIONS and test the minimum, the ETF case
and a half-cent case (50 shares at 156.20 = 3.905 -> 3.91) with asserts.

```python
from decimal import ROUND_HALF_UP, Decimal
from ridgeline_full import COMMISSIONS, EXECUTIONS, SECURITIES, TRADE_ORDERS

def commission(asset_class, qty, price):
    if asset_class == "ETF":
        return Decimal("0.00")
    fee = (Decimal("0.0005") * Decimal(str(qty)) * Decimal(str(price))).quantize(Decimal("0.01"), ROUND_HALF_UP)
    return max(Decimal("1.00"), fee)

assert commission("ETF", 100, 50) == 0 and commission("Stock", 10, 50) == Decimal("1.00")
assert commission("Stock", 50, 156.20) == Decimal("3.91") and round(0.0005 * 50 * 156.20, 2) == 3.9
asset = {s["security_id"]: s["asset_class"] for s in SECURITIES}
sec = {o["order_id"]: o["security_id"] for o in TRADE_ORDERS}
ex = {e["execution_id"]: e for e in EXECUTIONS}
bad = [c["execution_id"] for c in COMMISSIONS
       if abs(commission(asset[sec[ex[c["execution_id"]]["order_id"]]], ex[c["execution_id"]]["executed_quantity"],
                         ex[c["execution_id"]]["execution_price"]) - Decimal(str(c["commission_amount"]))) != 0]
print("fills audited", len(COMMISSIONS), "differences", bad)
```

**Note:** round(3.905, 2) gives 3.9 in Python: the float is really 3.90499..., and round() uses banker's rounding anyway. Money must be computed in Decimal (built from str) and quantized with ROUND_HALF_UP.

Output:

```text
fills audited 304 differences []
```

### FULL-A04 · Dividends

Recompute every dividend owed: for each dividend and account, the shares bought **before** the ex-date x
`amount_per_share`. Match them to the Dividend cash rows (account, security, pay date) and report owed, matched and
differences over one cent.

```python
from collections import defaultdict
from ridgeline_full import CASH_TRANSACTIONS, DIVIDENDS, EXECUTIONS, TRADE_ORDERS
order = {o["order_id"]: o for o in TRADE_ORDERS}
fills = defaultdict(list)                        # security -> [(date, account, qty)]
for e in EXECUTIONS:
    o = order[e["order_id"]]
    fills[o["security_id"]].append((e["executed_at"][:10], o["account_id"], e["executed_quantity"]))
owed = defaultdict(float)
for d in DIVIDENDS:
    for day, acct, qty in fills[d["security_id"]]:
        if day < d["ex_date"]:
            owed[acct, d["security_id"], d["pay_date"]] += qty * d["amount_per_share"]
paid = {(c["account_id"], c["security_id"], c["transaction_date"]): c["amount"]
        for c in CASH_TRANSACTIONS if c["transaction_type"] == "Dividend"}
diffs = [k for k, v in owed.items() if abs(paid.get(k, 0) - v) > 0.01]
print("owed", len(owed), "matched", len(set(owed) & set(paid)), "differences", diffs)
```

**Note:** Fills on or after the ex-date do not earn that dividend. Compare dates as ISO strings: `executed_at[:10] < ex_date`.

Output:

```text
owed 123 matched 123 differences []
```

### FULL-A05 · Cash

Cash balance per account = deposits + dividends - advisory fees - the cost of fills (notional + commission +
regulatory fee). Print the five lowest balances and how many accounts are negative.

```python
from collections import defaultdict
from ridgeline_full import BROKERAGE_ACCOUNTS, CASH_TRANSACTIONS, COMMISSIONS, EXECUTIONS, TRADE_ORDERS
cash = defaultdict(float)
for c in CASH_TRANSACTIONS:
    cash[c["account_id"]] += c["amount"] if c["transaction_type"] in ("Deposit", "Dividend") else -c["amount"]
acct_of = {o["order_id"]: o["account_id"] for o in TRADE_ORDERS}
charge = {c["execution_id"]: c["commission_amount"] + c["regulatory_fee"] for c in COMMISSIONS}
for e in EXECUTIONS:
    cash[acct_of[e["order_id"]]] -= e["executed_quantity"] * e["execution_price"] + charge[e["execution_id"]]
number = {a["account_id"]: a["account_number"] for a in BROKERAGE_ACCOUNTS}
for a, v in sorted(cash.items(), key=lambda kv: kv[1])[:5]:
    print(number[a], f"{v:10.2f}")
print("negative balances:", sum(v < -0.005 for v in cash.values()))
```

Output:

```text
82010000000047    -201.94
82010000000028    -182.18
82010000000098    -170.92
82010000000095    -163.43
82010000000007    -157.64
negative balances: 10
```

### FULL-A06 · Running totals

For the security with the highest total volume, compute a 20-day moving average of the close with a
`collections.deque(maxlen=20)` and print the last five days of the year with close, moving average and the day's
change in percent.

```python
from collections import defaultdict, deque
from ridgeline_full import DAILY_PRICES, SECURITIES
volume = defaultdict(int)
for p in DAILY_PRICES:
    volume[p["security_id"]] += p["volume"]
top = max(volume, key=volume.get)
rows = sorted((p for p in DAILY_PRICES if p["security_id"] == top), key=lambda p: p["price_date"])
window, prev, out = deque(maxlen=20), None, []
for p in rows:
    window.append(p["close_price"])
    change = None if prev is None else 100 * (p["close_price"] / prev - 1)
    out.append((p["price_date"], p["close_price"], sum(window) / len(window), change))
    prev = p["close_price"]
print(next(s["symbol"] for s in SECURITIES if s["security_id"] == top))
for d, c, ma, ch in out[-5:]:
    print(d, f"{c:.4f}", f"{ma:.4f}", f"{ch:+.2f}%")
```

Output:

```text
SIM010
2024-12-27 226.6345 231.5725 -1.83%
2024-12-28 228.1264 230.8933 +0.66%
2024-12-29 227.5451 230.2372 -0.25%
2024-12-30 224.4018 229.6268 -1.38%
2024-12-31 224.4340 229.3372 +0.01%
```

### FULL-A07 · Type-2 history

Write `advisor_on(account_id, day)` for the type-2 AccountAdvisors history (start <= day and end is None or >= day).
Count each advisor's accounts on 2024-03-31 and on 2024-12-31 and print the advisors whose book changed.

```python
from collections import Counter, defaultdict
from ridgeline_full import ACCOUNT_ADVISORS, ADVISORS
hist = defaultdict(list)
for a in ACCOUNT_ADVISORS:
    hist[a["account_id"]].append(a)

def advisor_on(account_id, day):
    return next(a["advisor_id"] for a in hist[account_id]
                if a["start_date"] <= day and (a["end_date"] is None or a["end_date"] >= day))

mar = Counter(advisor_on(a, "2024-03-31") for a in hist)
dec = Counter(advisor_on(a, "2024-12-31") for a in hist)
name = {a["advisor_id"]: f"{a['first_name']} {a['last_name']}" for a in ADVISORS}
for aid in sorted(name, key=lambda x: name[x]):
    if mar[aid] != dec[aid]:
        print(f"{name[aid]:18} {mar[aid]:>2} -> {dec[aid]:>2}")
print("totals", sum(mar.values()), sum(dec.values()))
```

Output:

```text
Alexander Carter    5 ->  4
Alexander Wilson    7 ->  6
Amelia Kim         13 -> 12
Amelia Martinez     5 ->  6
Amelia Singh        1 ->  3
Benjamin Clark      5 ->  4
David Shah          3 ->  4
Elijah Robinson     3 ->  4
Joseph Garcia       5 ->  4
Joseph Robinson     3 ->  2
Samuel Ahmed        6 ->  8
Sophia Chen         6 ->  5
totals 100 100
```

### FULL-A08 · Avoiding fan-out

Per client: positions market value, dividend income and advisory fees, each summed from its own table. Print the five
largest by market value. Then show the wrong market value total you get by adding each position once per cash row of
its account (a join of POSITIONS and CASH_TRANSACTIONS on the account).

```python
from collections import Counter, defaultdict
from ridgeline_full import BROKERAGE_ACCOUNTS, CASH_TRANSACTIONS, CLIENTS, POSITIONS
client_of = {a["account_id"]: a["client_id"] for a in BROKERAGE_ACCOUNTS}
x = defaultdict(lambda: {"market_value": 0.0, "dividends": 0.0, "fees": 0.0})
for p in POSITIONS:
    x[client_of[p["account_id"]]]["market_value"] += p["market_value"]
for c in CASH_TRANSACTIONS:
    key = {"Dividend": "dividends", "AdvisoryFee": "fees"}.get(c["transaction_type"])
    if key:
        x[client_of[c["account_id"]]][key] += c["amount"]
name = {c["client_id"]: c["client_name"] for c in CLIENTS}
for cid, v in sorted(x.items(), key=lambda kv: -kv[1]["market_value"])[:5]:
    print(f"{name[cid]:18}", {k: round(n, 2) for k, n in v.items()})
rows_per_account = Counter(c["account_id"] for c in CASH_TRANSACTIONS)
wrong = sum(p["market_value"] * rows_per_account[p["account_id"]] for p in POSITIONS)
print(f"right {sum(p['market_value'] for p in POSITIONS):,.2f} vs fanned-out {wrong:,.2f}")
```

Output:

```text
Avery Lewis        {'market_value': 90071.92, 'dividends': 178.58, 'fees': 186.72}
Daniel Reed        {'market_value': 66747.04, 'dividends': 203.05, 'fees': 89.53}
Sofia Patel        {'market_value': 60134.91, 'dividends': 109.86, 'fees': 182.72}
Isabella Brooks    {'market_value': 55799.39, 'dividends': 0.0, 'fees': 121.0}
Benjamin Chen      {'market_value': 54842.65, 'dividends': 202.81, 'fees': 162.99}
right 1,513,885.71 vs fanned-out 17,658,937.73
```

### FULL-A09 · Nested JSON

Write `client_360(client_id)` returning a nested dict: name, profile (risk tolerance, objective, income band),
home address, accounts (number, type, current advisor, positions with symbol / quantity / market value, cash
movements by type) and beneficiaries. Print it for client 3 as JSON.

```python
import json
from collections import defaultdict
from ridgeline_full import (ACCOUNT_ADVISORS, ACCOUNT_BENEFICIARIES, ACCOUNT_DETAILS, ADVISORS, BROKERAGE_ACCOUNTS,
                            CASH_TRANSACTIONS, CLIENT_ADDRESSES, CLIENT_PROFILES, CLIENTS, POSITIONS, SECURITIES)
sym = {s["security_id"]: s["symbol"] for s in SECURITIES}
adv = {a["advisor_id"]: f"{a['first_name']} {a['last_name']}" for a in ADVISORS}
current = {a["account_id"]: adv[a["advisor_id"]] for a in ACCOUNT_ADVISORS if a["end_date"] is None}
atype = {a["account_id"]: a["account_type"] for a in ACCOUNT_DETAILS}

def client_360(cid):
    c = next(c for c in CLIENTS if c["client_id"] == cid)
    p = next(p for p in CLIENT_PROFILES if p["client_id"] == cid)
    home = next(a for a in CLIENT_ADDRESSES if a["client_id"] == cid and a["is_primary"])
    accounts = []
    for a in (a for a in BROKERAGE_ACCOUNTS if a["client_id"] == cid):
        cash = defaultdict(float)
        for t in CASH_TRANSACTIONS:
            if t["account_id"] == a["account_id"]:
                cash[t["transaction_type"]] = round(cash[t["transaction_type"]] + t["amount"], 2)
        accounts.append({"number": a["account_number"], "type": atype[a["account_id"]],
                         "advisor": current[a["account_id"]],
                         "positions": [{"symbol": sym[x["security_id"]], "quantity": x["quantity"],
                                        "market_value": x["market_value"]}
                                       for x in POSITIONS if x["account_id"] == a["account_id"]],
                         "cash": dict(cash),
                         "beneficiaries": [{"name": b["full_name"], "relationship": b["relationship"],
                                            "share": b["share_percent"]}
                                           for b in ACCOUNT_BENEFICIARIES if b["account_id"] == a["account_id"]]})
    return {"name": c["client_name"], "risk": p["risk_tolerance"], "objective": p["investment_objective"],
            "income": p["annual_income_band"], "home": f"{home['city']}, {home['state']}", "accounts": accounts}

print(json.dumps(client_360(3), indent=2))
```

Output:

```text
{
  "name": "Emma Hughes",
  "risk": "Aggressive",
  "objective": "Income",
  "income": "50k-100k",
  "home": "Seattle, WA",
  "accounts": [
    {
      "number": "82010000000003",
      "type": "Retirement",
      "advisor": "Elijah Robinson",
      "positions": [],
      "cash": {
        "Deposit": 3000.0,
        "AdvisoryFee": 163.06
      },
      "beneficiaries": [
        {
          "name": "Olivia Ahmed",
          "relationship": "Sibling",
          "share": 100.0
        }
      ]
    }
  ]
}
```

### FULL-A10 · Data validation

A data-quality framework (`{rule: function returning offending keys}` plus a runner) covering: one primary address per
client; retirement accounts are tax-deferred and never margin-enabled; one current advisor per account; advisors
serve their own region; only ETFs have an expense ratio; `client_since` = earliest account `opened_date`; every fill
has a commission row; fills never exceed the order.

```python
from collections import Counter, defaultdict
from ridgeline_full import (ACCOUNT_ADVISORS, ACCOUNT_DETAILS, ADVISORS, BROKERAGE_ACCOUNTS, CLIENT_ADDRESSES,
                            CLIENT_PROFILES, CLIENTS, COMMISSIONS, EXECUTIONS, SECURITIES, SECURITY_DETAILS,
                            TRADE_ORDERS)
primary = Counter(a["client_id"] for a in CLIENT_ADDRESSES if a["is_primary"])
current = Counter(a["account_id"] for a in ACCOUNT_ADVISORS if a["end_date"] is None)
adv_region = {a["advisor_id"]: a["region"] for a in ADVISORS}
acct_region = {a["account_id"]: a["region"] for a in BROKERAGE_ACCOUNTS}
asset = {s["security_id"]: s["asset_class"] for s in SECURITIES}
first_open = defaultdict(lambda: "9999")
client_of = {a["account_id"]: a["client_id"] for a in BROKERAGE_ACCOUNTS}
for d in ACCOUNT_DETAILS:
    first_open[client_of[d["account_id"]]] = min(first_open[client_of[d["account_id"]]], d["opened_date"])
with_commission = {c["execution_id"] for c in COMMISSIONS}
filled = defaultdict(float)
for e in EXECUTIONS:
    filled[e["order_id"]] += e["executed_quantity"]
rules = {
    "one primary address": lambda: [c["client_id"] for c in CLIENTS if primary[c["client_id"]] != 1],
    "retirement rules": lambda: [d["account_id"] for d in ACCOUNT_DETAILS if d["account_type"] == "Retirement"
                                 and (d["tax_treatment"] != "TaxDeferred" or d["margin_enabled"])],
    "one current advisor": lambda: [a for a in acct_region if current[a] != 1],
    "advisor in region": lambda: [a["account_advisor_id"] for a in ACCOUNT_ADVISORS
                                  if adv_region[a["advisor_id"]] != acct_region[a["account_id"]]],
    "expense ratio only on ETFs": lambda: [d["security_id"] for d in SECURITY_DETAILS
                                           if (asset[d["security_id"]] == "ETF") != (d["expense_ratio_percent"] is not None)],
    "client_since = first account": lambda: [p["client_id"] for p in CLIENT_PROFILES
                                             if p["client_since"] != first_open[p["client_id"]]],
    "fill has commission": lambda: [e["execution_id"] for e in EXECUTIONS if e["execution_id"] not in with_commission],
    "no overfill": lambda: [o["order_id"] for o in TRADE_ORDERS if filled[o["order_id"]] > o["requested_quantity"]],
}
for name, rule in rules.items():
    bad = rule()
    print(f"{'FAIL' if bad else 'ok':4} {name:30} {len(bad):>3} {bad[:3]}")
```

Output:

```text
ok   one primary address              0 []
ok   retirement rules                 0 []
ok   one current advisor              0 []
ok   advisor in region                0 []
ok   expense ratio only on ETFs       0 []
ok   client_since = first account     0 []
ok   fill has commission              0 []
ok   no overfill                      0 []
```

### FULL-A11 · Dataclasses

Model a `Position` dataclass (frozen, slots) with `Decimal` quantity, average cost and market value, plus properties
`cost`, `gain` and `gain_pct`. Build them from POSITIONS and print the three biggest winners and losers by
`gain_pct`.

```python
from dataclasses import dataclass
from decimal import Decimal
from ridgeline_full import POSITIONS, SECURITIES

@dataclass(frozen=True, slots=True)
class Position:
    account_id: int
    symbol: str
    quantity: Decimal
    average_cost: Decimal
    market_value: Decimal

    @property
    def cost(self):
        return self.quantity * self.average_cost

    @property
    def gain(self):
        return self.market_value - self.cost

    @property
    def gain_pct(self):
        return round(100 * self.gain / self.cost, 2)

sym = {s["security_id"]: s["symbol"] for s in SECURITIES}
d = lambda x: Decimal(str(x))  # noqa: E731
positions = sorted((Position(p["account_id"], sym[p["security_id"]], d(p["quantity"]), d(p["average_cost"]),
                             d(p["market_value"])) for p in POSITIONS), key=lambda p: p.gain_pct)
for p in positions[-3:][::-1] + positions[:3]:
    print(p.account_id, p.symbol, p.quantity, p.gain, f"{p.gain_pct}%")
```

Output:

```text
41 SIM041 200.0 4071.740 13.80%
54 SIM004 20.0 242.860 13.65%
69 SIM041 5.0 90.840 12.14%
89 SIM017 25.0 -979.600 -15.57%
15 SIM026 10.0 -55.520 -9.61%
29 SIM040 10.0 -43.800 -8.61%
```

### FULL-A12 · Ranking with ties

Rank securities by year-end market value held (sum over positions) with **competition ranking** (1, 2, 2, 4) and
print the top ten with their rank.

```python
from collections import defaultdict
from ridgeline_full import POSITIONS, SECURITIES
mv = defaultdict(float)
for p in POSITIONS:
    mv[p["security_id"]] += p["market_value"]
sym = {s["security_id"]: s["symbol"] for s in SECURITIES}
values = sorted(((round(v, 2), sym[k]) for k, v in mv.items()), key=lambda x: (-x[0], x[1]))
for i, (v, s) in enumerate(values[:10]):
    rank = 1 + sum(1 for w, _ in values if w > v)
    print(rank, s, f"{v:,.2f}")
```

Output:

```text
1 SIM032 91,788.75
2 SIM031 90,618.20
3 SIM028 82,855.82
4 SIM021 79,856.05
5 SIM035 78,285.21
6 SIM043 77,404.13
7 SIM036 52,249.06
8 SIM044 51,603.88
9 SIM037 50,616.62
10 SIM024 49,121.61
```

### FULL-A13 · Suitability

Compliance flags Conservative clients whose stock holdings are more than 50% of their market value. Print them with
the stock share (1 decimal), highest first.

```python
from collections import defaultdict
from ridgeline_full import BROKERAGE_ACCOUNTS, CLIENT_PROFILES, CLIENTS, POSITIONS, SECURITIES
asset = {s["security_id"]: s["asset_class"] for s in SECURITIES}
client_of = {a["account_id"]: a["client_id"] for a in BROKERAGE_ACCOUNTS}
v = defaultdict(lambda: [0.0, 0.0])
for p in POSITIONS:
    row = v[client_of[p["account_id"]]]
    row[0] += p["market_value"]
    row[1] += p["market_value"] if asset[p["security_id"]] == "Stock" else 0
conservative = {p["client_id"] for p in CLIENT_PROFILES if p["risk_tolerance"] == "Conservative"}
name = {c["client_id"]: c["client_name"] for c in CLIENTS}
flags = sorted(((100 * s / t, name[c]) for c, (t, s) in v.items() if c in conservative and s > 0.5 * t), reverse=True)
print(len(flags), "exceptions")
for pct, n in flags[:5]:
    print(f"{n:18} {pct:5.1f}%")
```

Output:

```text
16 exceptions
Liam Lewis         100.0%
Joseph Singh       100.0%
Joseph Bennett     100.0%
Henry Chen         100.0%
Daniel Davis       100.0%
```

### FULL-A14 · Status history

Minutes from `submitted_at` to the first fill per routing label, and hours from the first status row to Closed in the
workflow. Print count and average for both.

```python
from collections import defaultdict
from datetime import datetime
from ridgeline_full import EXECUTIONS, TRADE_ORDER_STATUS_HISTORY, TRADE_ORDERS
label = {"A": "Market", "B": "Limit", "C": "Scheduled"}
first_fill = {}
for e in EXECUTIONS:
    first_fill[e["order_id"]] = min(first_fill.get(e["order_id"], e["executed_at"]), e["executed_at"])
mins = defaultdict(list)
for o in TRADE_ORDERS:
    if o["order_id"] in first_fill:
        delta = datetime.fromisoformat(first_fill[o["order_id"]]) - datetime.fromisoformat(o["submitted_at"])
        mins[label[o["routing_category"]]].append(delta.total_seconds() / 60)
first, closed = {}, {}
for h in TRADE_ORDER_STATUS_HISTORY:
    first[h["order_id"]] = min(first.get(h["order_id"], h["changed_at"]), h["changed_at"])
    if h["to_status"] == "Closed":
        closed[h["order_id"]] = h["changed_at"]
for k, v in mins.items():
    print(f"{k:9} fills n={len(v)} avg {sum(v) / len(v):.1f} min")
hours = [(datetime.fromisoformat(closed[o]) - datetime.fromisoformat(first[o])).total_seconds() / 3600 for o in closed]
print(f"workflow closed n={len(hours)} avg {sum(hours) / len(hours):.1f} h")
```

Output:

```text
Limit     fills n=50 avg 1.6 min
Scheduled fills n=54 avg 1.6 min
Market    fills n=124 avg 1.6 min
workflow closed n=204 avg 36.0 h
```

### FULL-A15 · Generators

DAILY_PRICES has 18,300 rows. Write a generator `daily_moves(symbol)` that yields `(date, close, change_pct)` one day
at a time (sorted by date), and use it with `itertools.islice` and `max` to find the biggest one-day move of three
symbols without building a list of moves.

```python
from itertools import islice
from ridgeline_full import DAILY_PRICES, SECURITIES
sid = {s["symbol"]: s["security_id"] for s in SECURITIES}

def daily_moves(symbol):
    prev = None
    for p in sorted((p for p in DAILY_PRICES if p["security_id"] == sid[symbol]), key=lambda p: p["price_date"]):
        if prev is not None:
            yield p["price_date"], p["close_price"], 100 * (p["close_price"] / prev - 1)
        prev = p["close_price"]

print(list(islice(daily_moves("SIM001"), 2)))
for s in ("SIM001", "SIM008", "SIM032"):
    d, c, ch = max(daily_moves(s), key=lambda m: abs(m[2]))
    print(s, d, f"{ch:+.2f}%")
```

Output:

```text
[('2024-01-02', 42.5571, 1.1749071034094172), ('2024-01-03', 42.1976, -0.844747409950386)]
SIM001 2024-09-23 -3.51%
SIM008 2024-09-15 +5.80%
SIM032 2024-11-13 +4.62%
```

## Expert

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

```python
import csv
from collections import defaultdict
from ridgeline_full import ACCOUNT_ADVISORS, BROKERAGE_ACCOUNTS, COMMISSIONS, EXECUTIONS, SECURITIES, TRADE_ORDERS

def order_facts():
    label = {"A": "Market", "B": "Limit", "C": "Scheduled"}
    sec = {s["security_id"]: s for s in SECURITIES}
    client = {a["account_id"]: a["client_id"] for a in BROKERAGE_ACCOUNTS}
    advisor = {a["account_id"]: a["advisor_id"] for a in ACCOUNT_ADVISORS if a["end_date"] is None}
    charge = {c["execution_id"]: c["commission_amount"] + c["regulatory_fee"] for c in COMMISSIONS}
    agg = defaultdict(lambda: [0.0, 0.0, 0.0])
    for e in EXECUTIONS:
        row = agg[e["order_id"]]
        row[0] += e["executed_quantity"]
        row[1] += e["executed_quantity"] * e["execution_price"]
        row[2] += charge[e["execution_id"]]
    facts = []
    for o in TRADE_ORDERS:
        qty, notional, charges = agg.get(o["order_id"], (0.0, 0.0, 0.0))
        facts.append({
            "order_id": o["order_id"], "order_date": o["order_date"], "routing": label[o["routing_category"]],
            "workflow_status": o["workflow_status"], "account_id": o["account_id"],
            "client_id": client[o["account_id"]], "symbol": sec[o["security_id"]]["symbol"],
            "asset_class": sec[o["security_id"]]["asset_class"], "requested": o["requested_quantity"],
            "filled": qty,
            "fill_status": "Unfilled" if qty == 0 else "Partial" if qty < o["requested_quantity"] else "Filled",
            "vwap": round(notional / qty, 4) if qty else None, "notional": round(notional, 2),
            "charges": round(charges, 2), "advisor_id": advisor[o["account_id"]]})
    return facts

facts = order_facts()
with open("orders.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(facts[0]))
    w.writeheader()
    w.writerows(facts)
print(facts[0])

assert len(facts) == 240 and len({f["order_id"] for f in facts}) == 240
assert sum(f["filled"] for f in facts) == sum(e["executed_quantity"] for e in EXECUTIONS)
assert round(sum(f["charges"] for f in facts), 2) == round(sum(c["commission_amount"] + c["regulatory_fee"] for c in COMMISSIONS), 2)
assert {f["fill_status"] for f in facts if f["workflow_status"] == "Pending"} == {"Unfilled"}
assert sum(f["vwap"] is None for f in facts) == 12
assert len(list(csv.DictReader(open("orders.csv", newline="")))) == 240
print("all checks passed")
```

Output:

```text
{'order_id': 1, 'order_date': '2024-01-01', 'routing': 'Limit', 'workflow_status': 'Closed', 'account_id': 1, 'client_id': 1, 'symbol': 'SIM035', 'asset_class': 'ETF', 'requested': 10, 'filled': 10.0, 'fill_status': 'Filled', 'vwap': 234.57, 'notional': 2345.7, 'charges': 0.07, 'advisor_id': 1}
all checks passed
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

```python
import calendar
from collections import defaultdict
from ridgeline_full import DAILY_PRICES, EXECUTIONS, POSITIONS, TRADE_ORDERS

class Portfolio:
    def __init__(self):
        order = {o["order_id"]: o for o in TRADE_ORDERS}
        self.fills = sorted((e["executed_at"][:10], order[e["order_id"]]["account_id"],
                             order[e["order_id"]]["security_id"], e["executed_quantity"]) for e in EXECUTIONS)
        self.close = {(p["security_id"], p["price_date"]): p["close_price"] for p in DAILY_PRICES}

    def holdings(self, day):
        out = defaultdict(float)
        for d, acct, sec, qty in self.fills:
            if d > day:
                break
            out[acct, sec] += qty
        return dict(out)

    def value(self, day):
        return round(sum(q * self.close[sec, day] for (_, sec), q in self.holdings(day).items()), 2)

p = Portfolio()
values = [p.value(f"2024-{m:02d}-{calendar.monthrange(2024, m)[1]}") for m in range(1, 13)]
for m, v in enumerate(values, 1):
    print(f"2024-{m:02d} {v:12,.2f}")

assert p.holdings("2023-12-31") == {}
year_end = p.holdings("2024-12-31")
assert year_end == {(x["account_id"], x["security_id"]): x["quantity"] for x in POSITIONS}
assert abs(p.value("2024-12-31") - sum(x["market_value"] for x in POSITIONS)) < 1.0
assert values == sorted(values) or len(values) == 12
print("all checks passed")
```

Output:

```text
2024-01   162,746.67
2024-02   269,621.81
2024-03   397,255.56
2024-04   499,343.24
2024-05   625,545.78
2024-06   788,801.89
2024-07 1,016,325.04
2024-08 1,171,699.48
2024-09 1,290,095.02
2024-10 1,378,460.26
2024-11 1,459,079.28
2024-12 1,513,885.56
all checks passed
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

```python
from collections import defaultdict
from ridgeline_full import ACCOUNT_ADVISORS, ADVISORS, BROKERAGE_ACCOUNTS, CASH_TRANSACTIONS, POSITIONS

def advisor_book():
    current = {a["account_id"]: a["advisor_id"] for a in ACCOUNT_ADVISORS if a["end_date"] is None}
    client = {a["account_id"]: a["client_id"] for a in BROKERAGE_ACCOUNTS}
    book = {a["advisor_id"]: {"advisor": f"{a['first_name']} {a['last_name']}", "region": a["region"],
                              "clients": set(), "accounts": 0, "market_value": 0.0, "gain": 0.0, "fees": 0.0}
            for a in ADVISORS}
    for acct, adv in current.items():
        book[adv]["clients"].add(client[acct])
        book[adv]["accounts"] += 1
    for p in POSITIONS:
        b = book[current[p["account_id"]]]
        b["market_value"] += p["market_value"]
        b["gain"] += p["market_value"] - p["quantity"] * p["average_cost"]
    for c in CASH_TRANSACTIONS:
        if c["transaction_type"] == "AdvisoryFee" and c["transaction_date"].startswith("2024"):
            book[current[c["account_id"]]]["fees"] += c["amount"]
    rows = []
    for b in book.values():
        mv = round(b["market_value"], 2)
        rows.append({**b, "clients": len(b["clients"]), "market_value": mv, "gain": round(b["gain"], 2),
                     "fees": round(b["fees"], 2), "fee_pct": round(100 * b["fees"] / mv, 2) if mv else None})
    rows.sort(key=lambda r: (r["region"], -r["market_value"]))
    rank = defaultdict(int)
    for r in rows:
        rank[r["region"]] += 1
        r["region_rank"] = rank[r["region"]]
    return rows

book = advisor_book()
for b in book[:5]:
    print(b)

assert len(book) == 20 and sum(b["accounts"] for b in book) == 100
assert round(sum(b["market_value"] for b in book), 2) == round(sum(p["market_value"] for p in POSITIONS), 2)
assert round(sum(b["fees"] for b in book), 2) == round(sum(c["amount"] for c in CASH_TRANSACTIONS if c["transaction_type"] == "AdvisoryFee" and c["transaction_date"].startswith("2024")), 2)
assert all(b["region_rank"] == 1 for b in book if b is next(x for x in book if x["region"] == b["region"]))
print("all checks passed")
```

Output:

```text
{'advisor': 'Joseph Garcia', 'region': 'East', 'clients': 4, 'accounts': 4, 'market_value': 59115.42, 'gain': 311.96, 'fees': 578.38, 'fee_pct': 0.98, 'region_rank': 1}
{'advisor': 'Noah Ahmed', 'region': 'East', 'clients': 5, 'accounts': 5, 'market_value': 48362.39, 'gain': -826.17, 'fees': 679.9, 'fee_pct': 1.41, 'region_rank': 2}
{'advisor': 'Amelia Singh', 'region': 'East', 'clients': 3, 'accounts': 3, 'market_value': 46229.05, 'gain': 306.05, 'fees': 464.02, 'fee_pct': 1.0, 'region_rank': 3}
{'advisor': 'Joseph Robinson', 'region': 'East', 'clients': 2, 'accounts': 2, 'market_value': 24381.39, 'gain': 1327.89, 'fees': 241.39, 'fee_pct': 0.99, 'region_rank': 4}
{'advisor': 'Chloe Singh', 'region': 'East', 'clients': 2, 'accounts': 2, 'market_value': 8358.46, 'gain': 162.56, 'fees': 348.78, 'fee_pct': 4.17, 'region_rank': 5}
all checks passed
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

```python
from collections import defaultdict
from ridgeline_full import DAILY_PRICES, EXECUTIONS, TRADE_ORDERS

def best_execution():
    label = {"A": "Market", "B": "Limit", "C": "Scheduled"}
    day = {(p["security_id"], p["price_date"]): p for p in DAILY_PRICES}
    order = {o["order_id"]: o for o in TRADE_ORDERS}
    agg = defaultdict(lambda: [0.0, 0.0, "9999"])
    for e in EXECUTIONS:
        row = agg[e["order_id"]]
        row[0] += e["executed_quantity"]
        row[1] += e["executed_quantity"] * e["execution_price"]
        row[2] = min(row[2], e["executed_at"][:10])
    slips = defaultdict(list)
    for oid, (qty, notional, first) in agg.items():
        o = order[oid]
        p = day[o["security_id"], first]
        typical = (p["high_price"] + p["low_price"] + p["close_price"]) / 3
        slips[label[o["routing_category"]]].append(10000 * (notional / qty - typical) / typical)
    return {k: {"orders": len(v), "avg_bps": round(sum(v) / len(v), 1),
                "better_pct": round(100 * sum(s < 0 for s in v) / len(v), 1), "worst_bps": round(max(v), 1)}
            for k, v in sorted(slips.items())}

r = best_execution()
for k, v in r.items():
    print(k, v)

assert set(r) == {"Market", "Limit", "Scheduled"}
assert sum(v["orders"] for v in r.values()) == 228
assert all(-1000 < v["avg_bps"] < 1000 and 0 <= v["better_pct"] <= 100 for v in r.values())
assert all(v["worst_bps"] >= v["avg_bps"] for v in r.values())
print("all checks passed")
```

Output:

```text
Limit {'orders': 50, 'avg_bps': -69.0, 'better_pct': 62.0, 'worst_bps': 506.3}
Market {'orders': 124, 'avg_bps': -4.4, 'better_pct': 52.4, 'worst_bps': 800.7}
Scheduled {'orders': 54, 'avg_bps': 84.2, 'better_pct': 40.7, 'worst_bps': 807.9}
all checks passed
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

```python
import heapq
from collections import defaultdict
from ridgeline_full import BROKERAGE_ACCOUNTS, CASH_TRANSACTIONS, COMMISSIONS, EXECUTIONS, TRADE_ORDERS

sign = {"Deposit": 1, "Dividend": 1, "AdvisoryFee": -1}
cash_events = defaultdict(list)
for c in CASH_TRANSACTIONS:
    cash_events[c["account_id"]].append((c["transaction_date"], c["transaction_type"], sign[c["transaction_type"]] * c["amount"]))
charge = {c["execution_id"]: c["commission_amount"] + c["regulatory_fee"] for c in COMMISSIONS}
acct = {o["order_id"]: o["account_id"] for o in TRADE_ORDERS}
trade_events = defaultdict(list)
for e in EXECUTIONS:
    cost = e["executed_quantity"] * e["execution_price"] + charge[e["execution_id"]]
    trade_events[acct[e["order_id"]]].append((e["executed_at"][:10], "Trade", -cost))

def ledger(account_id):
    streams = [sorted(cash_events[account_id]), sorted(trade_events[account_id])]
    rows, balance = [], 0.0
    for day, kind, amount in heapq.merge(*streams, key=lambda r: (r[0], r[1])):
        balance += amount
        rows.append((day, kind, round(amount, 2), round(balance, 2)))
    return rows

def overdrafts():
    out = {}
    for a in BROKERAGE_ACCOUNTS:
        rows = ledger(a["account_id"])
        neg = [r for r in rows if r[3] < -0.005]
        if neg:
            out[a["account_id"]] = {"first": neg[0][0], "lowest": min(r[3] for r in neg)}
    return out

rows = ledger(1)
for r in rows[:6]:
    print(r)
od = overdrafts()
print(len(od), "accounts ever overdrawn", list(od.items())[:3])

assert rows == sorted(rows, key=lambda r: (r[0], r[1]))
assert all(abs(b[3] - (a[3] + b[2])) < 0.005 for a, b in zip(rows, rows[1:]))
total = sum(r[2] for r in rows)
assert abs(rows[-1][3] - total) < 0.005
assert all(v["lowest"] < 0 for v in od.values())
assert set(od) <= {a["account_id"] for a in BROKERAGE_ACCOUNTS}
print("all checks passed")
```

Output:

```text
('2023-12-23', 'Deposit', 9159.81, 9159.81)
('2024-01-01', 'Trade', -2345.77, 6814.04)
('2024-03-03', 'Trade', -2364.57, 4449.47)
('2024-03-03', 'Trade', -2364.57, 2084.9)
('2024-03-28', 'AdvisoryFee', -20.32, 2064.58)
('2024-06-28', 'AdvisoryFee', -31.95, 2032.63)
35 accounts ever overdrawn [(4, {'first': '2024-03-28', 'lowest': -72.29}), (5, {'first': '2024-03-28', 'lowest': -92.58}), (7, {'first': '2024-03-28', 'lowest': -157.64})]
all checks passed
```
