# 59 · Full Source System (all 19 tables) — instructor solutions

[Instructor index](README.md) · [Student questions](../questions/59_full_system.md) · Source: [59_full_system.py](59_full_system.py)

Reference answers only: any answer that produces the same result is acceptable. Output shown is from an actual run against `harborstone_full.py`.

## Beginner

### FULL-B01 · Exploring the tables

Import the module and print every table name with its row count, largest first. Use `vars(harborstone_full)` and keep
only the upper-case names that hold a list.

```python
import harborstone_full
tables = {n: rows for n, rows in vars(harborstone_full).items() if n.isupper() and isinstance(rows, list)}
for name, rows in sorted(tables.items(), key=lambda kv: -len(kv[1])):
    print(f"{name:28} {len(rows):>5}")
print("total", sum(len(r) for r in tables.values()))
```

Output:

```text
CARD_TRANSACTIONS             1236
LOAN_PAYMENTS                 1133
TRANSACTION_STATUS_HISTORY     672
CREDIT_SCORES                  400
TRANSACTIONS                   240
EMPLOYEES                      239
CUSTOMER_ADDRESSES             132
ACCOUNT_HOLDERS                120
CARDS                          114
CUSTOMERS                      100
ACCOUNTS                       100
LOANS                          100
CUSTOMER_PROFILES              100
ACCOUNT_PROFILES               100
LOAN_TERMS                     100
LOAN_COLLATERAL                 95
MERCHANTS                       60
BRANCHES                        50
PRODUCTS                         9
total 5100
```

### FULL-B02 · Lookups by key

Build `product_by_code` from PRODUCTS (product_code -> row) and print the name, category and base rate of `LN-MTG`,
`SAV-HY` and `CRD-CRE`.

```python
from harborstone_full import PRODUCTS
product_by_code = {p["product_code"]: p for p in PRODUCTS}
for code in ("LN-MTG", "SAV-HY", "CRD-CRE"):
    p = product_by_code[code]
    print(code, p["product_name"], p["product_category"], p["base_rate_percent"])
```

Output:

```text
LN-MTG Home Mortgage Loan 6.6
SAV-HY High-Yield Savings Deposit 4.1
CRD-CRE Rewards Credit Card Card 21.9
```

### FULL-B03 · Staff

Count EMPLOYEES per `job_title` with `collections.Counter`, largest first, and print how many are not Active.

```python
from collections import Counter
from harborstone_full import EMPLOYEES
for title, n in Counter(e["job_title"] for e in EMPLOYEES).most_common():
    print(f"{title:22} {n}")
print("not active:", sum(e["employment_status"] != "Active" for e in EMPLOYEES))
```

Output:

```text
Teller                 64
Branch Manager         50
Operations Associate   38
Relationship Manager   31
Loan Officer           28
Personal Banker        28
not active: 22
```

### FULL-B04 · Customer profiles

CUSTOMER_PROFILES is one row per customer. Print the names of the customers whose `kyc_status` is not `Verified`,
with their status and risk rating, sorted by name.

```python
from harborstone_full import CUSTOMER_PROFILES, CUSTOMERS
name = {c["customer_id"]: c["customer_name"] for c in CUSTOMERS}
rows = sorted((name[p["customer_id"]], p["kyc_status"], p["risk_rating"])
              for p in CUSTOMER_PROFILES if p["kyc_status"] != "Verified")
for r in rows:
    print(*r)
print(len(rows), "customers to follow up")
```

Output:

```text
Charlotte Kim Review Low
Emma Bennett Pending Low
Harper Nguyen Pending Medium
Leo Bennett Review Low
Liam Shah Pending Low
Mia Nguyen Pending Medium
Noah Wilson Pending High
Scarlett Morgan Pending Medium
Sofia Clark Pending Low
Sophia Parker Pending Low
10 customers to follow up
```

### FULL-B05 · Addresses

Every customer has exactly one primary address. Build `home = {customer_id: "City, ST"}` and print it for customers
1, 2 and 3, then the number of Mailing addresses.

```python
from harborstone_full import CUSTOMER_ADDRESSES
home = {a["customer_id"]: f"{a['city']}, {a['state']}" for a in CUSTOMER_ADDRESSES if a["is_primary"]}
for cid in (1, 2, 3):
    print(cid, home[cid])
print("mailing addresses:", sum(a["address_type"] == "Mailing" for a in CUSTOMER_ADDRESSES))
```

Output:

```text
1 Chicago, IL
2 Dallas, TX
3 Seattle, WA
mailing addresses: 32
```

### FULL-B06 · Accounts

Count the accounts per branch **city** (ACCOUNTS.branch_id -> BRANCHES.city) and print the five largest, ties by
city name.

```python
from collections import Counter
from harborstone_full import ACCOUNTS, BRANCHES
city = {b["branch_id"]: b["city"] for b in BRANCHES}
counts = Counter(city[a["branch_id"]] for a in ACCOUNTS)
for c, n in sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))[:5]:
    print(c, n)
```

Output:

```text
Atlanta 4
Austin 4
Baltimore 4
Boise 4
Boston 4
```

### FULL-B07 · Code lookups

`transaction_type` is a code: A = credit, B = debit, C = fee. With a label dict, print per label the number of
transactions and their total amount (2 decimals).

```python
from harborstone_full import TRANSACTIONS
label = {"A": "Credit", "B": "Debit", "C": "Fee"}
for code, name in label.items():
    amounts = [t["amount"] for t in TRANSACTIONS if t["transaction_type"] == code]
    print(f"{name:7} {len(amounts):>4} {sum(amounts):12.2f}")
```

Output:

```text
Credit    95    362778.52
Debit    133     44568.85
Fee       12        96.50
```

### FULL-B08 · Cards

Count CARDS per `(card_type, card_status)` and add up the credit limits of credit cards. Debit cards have no limit
(`credit_limit` is None): skip them instead of crashing.

```python
from collections import Counter
from harborstone_full import CARDS
print(dict(Counter((c["card_type"], c["card_status"]) for c in CARDS)))
print("total credit limit:", sum(c["credit_limit"] for c in CARDS if c["credit_limit"] is not None))
```

Output:

```text
{('Debit', 'Active'): 87, ('Credit', 'Active'): 26, ('Credit', 'Blocked'): 1}
total credit limit: 220000.0
```

### FULL-B09 · Merchants

Group MERCHANTS into `{merchant_category: sorted set of category codes}` and print it.

```python
from harborstone_full import MERCHANTS
codes = {}
for m in MERCHANTS:
    codes.setdefault(m["merchant_category"], set()).add(m["category_code"])
for cat in sorted(codes):
    print(f"{cat:14} {sorted(codes[cat])}")
```

Output:

```text
Entertainment  ['7832']
Fuel           ['5541']
Grocery        ['5411']
Healthcare     ['8011']
Online Retail  ['5942']
Restaurants    ['5812']
Travel         ['4511']
Utilities      ['4900']
```

### FULL-B10 · Card transactions

For CARD_TRANSACTIONS print, per `authorization_status`, the count and the total amount, and then how many approved
transactions are fraud-flagged.

```python
from harborstone_full import CARD_TRANSACTIONS
for status in ("Approved", "Declined"):
    rows = [c for c in CARD_TRANSACTIONS if c["authorization_status"] == status]
    print(f"{status:9} {len(rows):>5} {sum(c['amount'] for c in rows):11.2f}")
print("fraud-flagged:", sum(c["is_fraud_flagged"] for c in CARD_TRANSACTIONS))
```

Output:

```text
Approved   1195   198735.71
Declined     41     6042.86
fraud-flagged: 19
```

### FULL-B11 · Loan payments

Count LOAN_PAYMENTS per `payment_status` and print each with its percentage (1 decimal).

```python
from collections import Counter
from harborstone_full import LOAN_PAYMENTS
counts = Counter(p["payment_status"] for p in LOAN_PAYMENTS)
for status, n in counts.most_common():
    print(f"{status:7} {n:>5} {100 * n / len(LOAN_PAYMENTS):5.1f}%")
```

Output:

```text
OnTime   1027  90.6%
Late       74   6.5%
Missed     32   2.8%
```

### FULL-B12 · Collateral

Print the number of collateral items and the average `appraised_value` (whole dollars) per `collateral_type`.

```python
from harborstone_full import LOAN_COLLATERAL
for ctype in sorted({c["collateral_type"] for c in LOAN_COLLATERAL}):
    values = [c["appraised_value"] for c in LOAN_COLLATERAL if c["collateral_type"] == ctype]
    print(f"{ctype:9} {len(values):>3} {sum(values) / len(values):12,.0f}")
```

Output:

```text
Property   68      298,111
Vehicle    27       69,755
```

### FULL-B13 · Dates and times

CREDIT_SCORES has one score per customer per quarter. Parse `score_date` with `date.fromisoformat`, label it `Q1` to
`Q4` from the month, and print the average score per quarter (whole number).

```python
from collections import defaultdict
from datetime import date
from harborstone_full import CREDIT_SCORES
by_q = defaultdict(list)
for s in CREDIT_SCORES:
    d = date.fromisoformat(s["score_date"])
    by_q[f"Q{(d.month - 1) // 3 + 1}"].append(s["score"])
for q in sorted(by_q):
    print(q, len(by_q[q]), round(sum(by_q[q]) / len(by_q[q])))
```

Output:

```text
Q1 100 698
Q2 100 700
Q3 100 699
Q4 100 701
```

### FULL-B14 · Staff

Count the employees hired per year (from `hire_date`) and print the years in order.

```python
from collections import Counter
from harborstone_full import EMPLOYEES
for year, n in sorted(Counter(e["hire_date"][:4] for e in EMPLOYEES).items()):
    print(year, n)
```

Output:

```text
2008 5
2009 1
2010 5
2011 1
2012 24
2013 15
2014 20
2015 20
2016 22
2017 21
2018 25
2019 24
2020 10
2021 16
2022 12
2023 9
2024 9
```

### FULL-B15 · Status history

Count the rows of TRANSACTION_STATUS_HISTORY per `(from_status, to_status)` pair.

```python
from collections import Counter
from harborstone_full import TRANSACTION_STATUS_HISTORY
for (a, b), n in Counter((h["from_status"], h["to_status"]) for h in TRANSACTION_STATUS_HISTORY).items():
    print(f"{str(a):8} -> {b:8} {n}")
```

Output:

```text
None     -> Pending  240
Pending  -> Open     228
Open     -> Closed   204
```

## Intermediate

### FULL-I01 · Credit scores

Build `latest = {customer_id: score row}` keeping the row with the largest `score_date` per customer (one pass, no
sorting of the whole list). Print the five customers with the lowest latest score.

```python
from harborstone_full import CREDIT_SCORES, CUSTOMERS
latest = {}
for s in CREDIT_SCORES:
    cur = latest.get(s["customer_id"])
    if cur is None or s["score_date"] > cur["score_date"]:
        latest[s["customer_id"]] = s
name = {c["customer_id"]: c["customer_name"] for c in CUSTOMERS}
for s in sorted(latest.values(), key=lambda s: (s["score"], name[s["customer_id"]]))[:5]:
    print(f"{name[s['customer_id']]:20} {s['score']} {s['bureau']}")
```

Output:

```text
Emma Bennett         551 Keystone Credit
Alexander Davis      554 Keystone Credit
Amelia Kim           561 Keystone Credit
Elijah Shah          561 Keystone Credit
Charlotte Brooks     566 Keystone Credit
```

### FULL-I02 · Dates and times

Write `age_on(dob, day)` (whole years; subtract one if the birthday has not come yet) and count customers per band on
2024-12-31: `18-29`, `30-44`, `45-64`, `65+`.

```python
from collections import Counter
from datetime import date
from harborstone_full import CUSTOMER_PROFILES

def age_on(dob, day):
    born = date.fromisoformat(dob)
    return day.year - born.year - ((day.month, day.day) < (born.month, born.day))

def band(age):
    return "18-29" if age < 30 else "30-44" if age < 45 else "45-64" if age < 65 else "65+"

day = date(2024, 12, 31)
print(dict(sorted(Counter(band(age_on(p["date_of_birth"], day)) for p in CUSTOMER_PROFILES).items())))
```

Output:

```text
{'18-29': 14, '30-44': 42, '45-64': 33, '65+': 11}
```

### FULL-I03 · Account holders

With `defaultdict(list)` list the holders of every account. Print the joint accounts (more than one holder) as
`account_number: [(name, role, percent), ...]` for the first three, and check that ownership sums to 100 for every
account.

```python
from collections import defaultdict
from harborstone_full import ACCOUNT_HOLDERS, ACCOUNTS, CUSTOMERS
name = {c["customer_id"]: c["customer_name"] for c in CUSTOMERS}
number = {a["account_id"]: a["account_number"] for a in ACCOUNTS}
holders = defaultdict(list)
for h in ACCOUNT_HOLDERS:
    holders[h["account_id"]].append((name[h["customer_id"]], h["holder_role"], h["ownership_percent"]))
joint = {number[a]: sorted(hs, key=lambda h: h[1] != "Primary") for a, hs in sorted(holders.items()) if len(hs) > 1}
print(len(joint), "joint accounts")
for acct, hs in list(joint.items())[:3]:
    print(acct, hs)
print("all sum to 100:", all(sum(h[2] for h in hs) == 100 for hs in holders.values()))
```

Output:

```text
20 joint accounts
71020000000004 [('Noah Turner', 'Primary', 50.0), ('Henry Rivera', 'Joint', 50.0)]
71020000000007 [('Sophia Parker', 'Primary', 50.0), ('Charlotte Parker', 'Joint', 50.0)]
71020000000008 [('James Walker', 'Primary', 50.0), ('Lucas Carter', 'Joint', 50.0)]
all sum to 100: True
```

### FULL-I04 · Staff

Map every employee to their manager's name (`manager_employee_id`). Print the five managers with the most **active**
direct reports, and check that every non-manager has a manager in the same branch.

```python
from collections import Counter
from harborstone_full import EMPLOYEES
by_id = {e["employee_id"]: e for e in EMPLOYEES}
full = lambda e: f"{e['first_name']} {e['last_name']}"  # noqa: E731
reports = Counter(e["manager_employee_id"] for e in EMPLOYEES
                  if e["manager_employee_id"] is not None and e["employment_status"] == "Active")
for mid, n in sorted(reports.items(), key=lambda kv: (-kv[1], kv[0]))[:5]:
    print(f"{full(by_id[mid]):20} {n}")
same_branch = all(by_id[e["manager_employee_id"]]["branch_id"] == e["branch_id"]
                  for e in EMPLOYEES if e["manager_employee_id"] is not None)
print("managers in the same branch:", same_branch)
```

Output:

```text
Olivia Kim           5
James Shah           5
Amelia Hughes        5
Benjamin Carter      5
Daniel Reed          5
managers in the same branch: True
```

### FULL-I05 · Card transactions

Approved card spend per merchant category: transactions, total and average ticket (2 decimals), largest total first.
Declined authorizations are not spend.

```python
from collections import defaultdict
from harborstone_full import CARD_TRANSACTIONS, MERCHANTS
cat = {m["merchant_id"]: m["merchant_category"] for m in MERCHANTS}
spend = defaultdict(list)
for c in CARD_TRANSACTIONS:
    if c["authorization_status"] == "Approved":
        spend[cat[c["merchant_id"]]].append(c["amount"])
for k, v in sorted(spend.items(), key=lambda kv: -sum(kv[1])):
    print(f"{k:14} {len(v):>4} {sum(v):10.2f} {sum(v) / len(v):8.2f}")
```

Output:

```text
Travel          172   86980.79   505.70
Healthcare      132   28672.42   217.22
Online Retail   136   21291.48   156.56
Utilities       130   18764.76   144.34
Grocery         149   15308.09   102.74
Restaurants     166   11189.50    67.41
Fuel            182   10428.54    57.30
Entertainment   128    6100.13    47.66
```

### FULL-I06 · Card transactions

Approved spend per month (`transaction_at[:7]`) split into debit and credit cards. Print a table with one line per
month.

```python
from collections import defaultdict
from harborstone_full import CARD_TRANSACTIONS, CARDS
ctype = {c["card_id"]: c["card_type"] for c in CARDS}
spend = defaultdict(lambda: {"Debit": 0.0, "Credit": 0.0})
for c in CARD_TRANSACTIONS:
    if c["authorization_status"] == "Approved":
        spend[c["transaction_at"][:7]][ctype[c["card_id"]]] += c["amount"]
print("month      debit    credit")
for m in sorted(spend):
    print(f"{m} {spend[m]['Debit']:9.2f} {spend[m]['Credit']:9.2f}")
```

Output:

```text
month      debit    credit
2024-01  11831.36   4498.14
2024-02  14816.37   4143.06
2024-03   9782.40   3904.75
2024-04  10827.48   2982.87
2024-05  16407.62   5219.37
2024-06  13067.86   3162.99
2024-07  12267.02   1956.71
2024-08  12327.30   3114.86
2024-09  12269.16   5440.82
2024-10  13860.99   2682.53
2024-11  10755.46   2340.76
2024-12  14736.98   6338.85
```

### FULL-I07 · Loan payments

Delinquency rate per loan product (LOAN_PAYMENTS -> LOAN_TERMS.product_id -> PRODUCTS): instalments, Late or Missed,
and the rate in percent (1 decimal), highest first.

```python
from collections import defaultdict
from harborstone_full import LOAN_PAYMENTS, LOAN_TERMS, PRODUCTS
pname = {p["product_id"]: p["product_name"] for p in PRODUCTS}
product_of = {t["loan_id"]: pname[t["product_id"]] for t in LOAN_TERMS}
stats = defaultdict(lambda: [0, 0])
for p in LOAN_PAYMENTS:
    s = stats[product_of[p["loan_id"]]]
    s[0] += 1
    s[1] += p["payment_status"] in ("Late", "Missed")
for name, (n, bad) in sorted(stats.items(), key=lambda kv: -kv[1][1] / kv[1][0]):
    print(f"{name:14} {n:>4} {bad:>3} {100 * bad / n:5.1f}%")
```

Output:

```text
Auto Loan       282  29  10.3%
Home Mortgage   816  74   9.1%
Personal Loan    35   3   8.6%
```

### FULL-I08 · Dates and times

For Late instalments compute the days between `due_date` and `paid_date`, then print the count, mean (1 decimal),
median and maximum with the `statistics` module. Missed instalments have no paid date: leave them out.

```python
from datetime import date
from statistics import mean, median
from harborstone_full import LOAN_PAYMENTS
days = [(date.fromisoformat(p["paid_date"]) - date.fromisoformat(p["due_date"])).days
        for p in LOAN_PAYMENTS if p["payment_status"] == "Late"]
print(f"n={len(days)} mean={mean(days):.1f} median={median(days)} max={max(days)}")
```

Output:

```text
n=74 mean=22.7 median=23.0 max=38
```

### FULL-I09 · Collateral

Loan-to-value = principal / appraised value. Join LOANS and LOAN_COLLATERAL and print the loans above 80% LTV (loan
reference, collateral type, LTV in percent with 1 decimal), highest first. How many loans have no collateral, and of
which product?

```python
from collections import Counter
from harborstone_full import LOAN_COLLATERAL, LOAN_TERMS, LOANS, PRODUCTS
coll = {c["loan_id"]: c for c in LOAN_COLLATERAL}
ltv = sorted(((100 * l["principal"] / coll[l["loan_id"]]["appraised_value"], l["loan_reference"],
               coll[l["loan_id"]]["collateral_type"]) for l in LOANS if l["loan_id"] in coll), reverse=True)
for pct, ref, ctype in ltv:
    if pct > 80:
        print(f"{ref} {ctype:8} {pct:5.1f}%")
pname = {p["product_id"]: p["product_name"] for p in PRODUCTS}
product_of = {t["loan_id"]: pname[t["product_id"]] for t in LOAN_TERMS}
print("no collateral:", dict(Counter(product_of[l["loan_id"]] for l in LOANS if l["loan_id"] not in coll)))
```

Output:

```text
LN-2024-000016 Vehicle   90.7%
LN-2024-000019 Vehicle   88.7%
LN-2024-000043 Vehicle   88.3%
LN-2024-000083 Vehicle   87.8%
LN-2024-000012 Vehicle   87.0%
LN-2024-000046 Vehicle   86.1%
LN-2024-000038 Vehicle   85.1%
LN-2024-000009 Vehicle   84.1%
LN-2024-000049 Vehicle   80.0%
no collateral: {'Personal Loan': 5}
```

### FULL-I10 · Status history

For each transaction take the latest status-history row and compare its `to_status` with the transaction's
`status`. Print how many were checked and how many disagree.

```python
from harborstone_full import TRANSACTION_STATUS_HISTORY, TRANSACTIONS
latest = {}
for h in TRANSACTION_STATUS_HISTORY:
    cur = latest.get(h["transaction_id"])
    if cur is None or h["changed_at"] > cur["changed_at"]:
        latest[h["transaction_id"]] = h
bad = [t["transaction_id"] for t in TRANSACTIONS if latest[t["transaction_id"]]["to_status"] != t["status"]]
print("checked", len(latest), "mismatches", len(bad))
```

Output:

```text
checked 240 mismatches 0
```

### FULL-I11 · Addresses

For customers with a Mailing address, build `{name: {"Home": "City, ST", "Mailing": "City, ST"}}`. Print the first
three and how many receive mail in a different state.

```python
from collections import defaultdict
from harborstone_full import CUSTOMER_ADDRESSES, CUSTOMERS
name = {c["customer_id"]: c["customer_name"] for c in CUSTOMERS}
addr = defaultdict(dict)
for a in CUSTOMER_ADDRESSES:
    addr[a["customer_id"]][a["address_type"]] = f"{a['city']}, {a['state']}"
both = {name[c]: k for c, k in sorted(addr.items()) if "Mailing" in k}
for n, k in list(both.items())[:3]:
    print(n, k)
print("different state:", sum(k["Home"][-2:] != k["Mailing"][-2:] for k in both.values()), "of", len(both))
```

Output:

```text
Charlotte Brooks {'Home': 'Austin, TX', 'Mailing': 'Baltimore, MD'}
Evelyn Clark {'Home': 'Tampa, FL', 'Mailing': 'Portland, OR'}
Henry Chen {'Home': 'Raleigh, NC', 'Mailing': 'Wichita, KS'}
different state: 30 of 32
```

### FULL-I12 · Transactions

Net flow per month of the **Closed** transactions: credits, debits plus fees, and net (credits minus the rest).
Print one line per month.

```python
from collections import defaultdict
from harborstone_full import TRANSACTIONS
flow = defaultdict(lambda: [0.0, 0.0])
for t in TRANSACTIONS:
    if t["status"] == "Closed":
        flow[t["transaction_date"][:7]][t["transaction_type"] != "A"] += t["amount"]
for m in sorted(flow):
    credits, debits = flow[m]
    print(f"{m} {credits:10.2f} {debits:10.2f} {credits - debits:10.2f}")
```

Output:

```text
2024-01   14133.12    4965.62    9167.50
2024-02   32391.19    3194.21   29196.98
2024-03   49528.41    1501.70   48026.71
2024-04   32963.44    3440.21   29523.23
2024-05   23526.61    3370.30   20156.31
2024-06   25631.85    4931.63   20700.22
2024-07   24041.42    4258.57   19782.85
2024-08   34233.46    2064.12   32169.34
2024-09   18699.40    4200.61   14498.79
2024-10   23763.96    5931.56   17832.40
2024-11   11178.34     334.01   10844.33
```

### FULL-I13 · Files

Write a branch directory to `branches.csv` with `csv.DictWriter`: branch code, name, city, number of accounts and
active staff. Read it back with `csv.DictReader` and print the row count and the first row.

```python
import csv
from collections import Counter
from harborstone_full import ACCOUNTS, BRANCHES, EMPLOYEES
accounts = Counter(a["branch_id"] for a in ACCOUNTS)
staff = Counter(e["branch_id"] for e in EMPLOYEES if e["employment_status"] == "Active")
rows = [{"branch_code": b["branch_code"], "branch_name": b["branch_name"], "city": b["city"],
         "accounts": accounts[b["branch_id"]], "active_staff": staff[b["branch_id"]]} for b in BRANCHES]
with open("branches.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
with open("branches.csv", newline="", encoding="utf-8") as f:
    back = list(csv.DictReader(f))
print(len(back), back[0])
```

Output:

```text
50 {'branch_code': 'BR-0001', 'branch_name': 'Chicago Downtown', 'city': 'Chicago', 'accounts': '2', 'active_staff': '4'}
```

### FULL-I14 · Credit scores

For each customer compare the first and the last score of the year (by `score_date`). Count customers whose score
went up, down or stayed the same, and print the five biggest drops.

```python
from collections import Counter, defaultdict
from harborstone_full import CREDIT_SCORES, CUSTOMERS
scores = defaultdict(list)
for s in CREDIT_SCORES:
    scores[s["customer_id"]].append((s["score_date"], s["score"]))
change = {cid: sorted(v)[-1][1] - sorted(v)[0][1] for cid, v in scores.items()}
print(dict(Counter("up" if d > 0 else "down" if d < 0 else "same" for d in change.values())))
name = {c["customer_id"]: c["customer_name"] for c in CUSTOMERS}
for cid, d in sorted(change.items(), key=lambda kv: kv[1])[:5]:
    print(f"{name[cid]:20} {d}")
```

Output:

```text
{'up': 52, 'down': 48}
Joseph Singh         -53
Evelyn Clark         -51
Mason Garcia         -50
Sofia Foster         -46
Isabella Brooks      -45
```

### FULL-I15 · Credit scores

Compare the KYC `risk_rating` with the latest credit score: per rating print the customers, the average latest score
(whole number) and how many are below 620.

```python
from collections import defaultdict
from harborstone_full import CREDIT_SCORES, CUSTOMER_PROFILES
latest = {}
for s in CREDIT_SCORES:
    if s["customer_id"] not in latest or s["score_date"] > latest[s["customer_id"]]["score_date"]:
        latest[s["customer_id"]] = s
by_rating = defaultdict(list)
for p in CUSTOMER_PROFILES:
    by_rating[p["risk_rating"]].append(latest[p["customer_id"]]["score"])
for r, v in sorted(by_rating.items()):
    print(f"{r:6} {len(v):>3} {round(sum(v) / len(v))} below 620: {sum(x < 620 for x in v)}")
```

Output:

```text
High    11 692 below 620: 3
Low     57 700 below 620: 11
Medium  32 706 below 620: 6
```

## Advanced

### FULL-A01 · Reconciliation

Reconcile every account: `opening_balance + Closed credits - Closed debits - Closed fees` must equal
`current_balance`. Use `Decimal` (convert floats through `str`) so cents add up exactly. Print the accounts checked,
the number that differ and the number of accounts with no transactions at all (their balance must equal the
opening balance).

```python
from collections import defaultdict
from decimal import Decimal
from harborstone_full import ACCOUNT_PROFILES, TRANSACTIONS
net = defaultdict(Decimal)
seen = set()
for t in TRANSACTIONS:
    seen.add(t["account_id"])
    if t["status"] == "Closed":
        amount = Decimal(str(t["amount"]))
        net[t["account_id"]] += amount if t["transaction_type"] == "A" else -amount
diffs = [a["account_id"] for a in ACCOUNT_PROFILES
         if Decimal(str(a["opening_balance"])) + net[a["account_id"]] != Decimal(str(a["current_balance"]))]
print("checked", len(ACCOUNT_PROFILES), "differences", diffs,
      "accounts without transactions", sum(a["account_id"] not in seen for a in ACCOUNT_PROFILES))
```

Output:

```text
checked 100 differences [] accounts without transactions 13
```

### FULL-A02 · Running totals

Rebuild each account's running balance through the year with `itertools.accumulate`, starting from
`opening_balance` and applying Closed transactions in `posted_at` order. Print the five accounts whose balance went
lowest (account number, opening, lowest, closing) and confirm every closing balance equals `current_balance`.

```python
from collections import defaultdict
from itertools import accumulate
from harborstone_full import ACCOUNT_PROFILES, ACCOUNTS, TRANSACTIONS
posted = defaultdict(list)
for t in sorted(TRANSACTIONS, key=lambda t: (t["posted_at"], t["transaction_id"])):
    if t["status"] == "Closed":
        posted[t["account_id"]].append(t["amount"] if t["transaction_type"] == "A" else -t["amount"])
number = {a["account_id"]: a["account_number"] for a in ACCOUNTS}
result, ok = [], True
for a in ACCOUNT_PROFILES:
    path = list(accumulate(posted[a["account_id"]], initial=a["opening_balance"]))
    ok &= round(path[-1], 2) == round(a["current_balance"], 2)
    result.append((min(path), number[a["account_id"]], a["opening_balance"], path[-1]))
for low, acct, opening, closing in sorted(result)[:5]:
    print(f"{acct} opening {opening:9.2f} lowest {low:9.2f} closing {closing:9.2f}")
print("closing = current_balance for every account:", ok)
```

Output:

```text
71020000000097 opening    502.97 lowest    502.97 closing    502.97
71020000000095 opening    885.14 lowest    845.13 closing    845.13
71020000000090 opening    848.78 lowest    848.78 closing   2517.55
71020000000069 opening   1582.86 lowest    923.81 closing   2902.63
71020000000073 opening   1038.25 lowest   1038.25 closing   7204.28
closing = current_balance for every account: True
```

### FULL-A03 · Loan payments

Collections watch loans that are delinquent (Late or Missed) two months **in a row**. Sort each loan's instalments by
`due_date`, compare neighbours with `itertools.pairwise`, and print every back-to-back pair (loan reference, both
due dates and statuses).

```python
from collections import defaultdict
from itertools import pairwise
from harborstone_full import LOAN_PAYMENTS, LOANS
ref = {l["loan_id"]: l["loan_reference"] for l in LOANS}
by_loan = defaultdict(list)
for p in LOAN_PAYMENTS:
    by_loan[p["loan_id"]].append(p)
bad = {"Late", "Missed"}
pairs = [(ref[lid], a["due_date"], a["payment_status"], b["due_date"], b["payment_status"])
         for lid, ps in by_loan.items()
         for a, b in pairwise(sorted(ps, key=lambda p: p["due_date"]))
         if a["payment_status"] in bad and b["payment_status"] in bad]
for row in sorted(pairs):
    print(*row)
print(len(pairs), "pairs")
```

Output:

```text
LN-2024-000001 2024-02-18 Missed 2024-03-18 Late
LN-2024-000006 2024-08-28 Late 2024-09-28 Late
LN-2024-000013 2024-04-20 Missed 2024-05-20 Late
LN-2024-000018 2024-05-24 Late 2024-06-24 Missed
LN-2024-000027 2024-09-16 Late 2024-10-16 Missed
LN-2024-000036 2024-03-03 Late 2024-04-03 Late
LN-2024-000043 2024-08-11 Late 2024-09-11 Late
LN-2024-000053 2024-07-10 Late 2024-08-10 Late
LN-2024-000055 2024-10-09 Late 2024-11-09 Late
LN-2024-000061 2024-10-27 Late 2024-11-27 Missed
LN-2024-000080 2024-04-24 Late 2024-05-24 Late
11 pairs
```

### FULL-A04 · Loan payments

Arrears = amount due minus amount paid. Per loan, sum the arrears and count the Missed instalments; print the five
loans with the highest arrears with the borrower's name.

```python
from collections import defaultdict
from harborstone_full import CUSTOMERS, LOAN_PAYMENTS, LOANS
arrears = defaultdict(lambda: [0.0, 0])
for p in LOAN_PAYMENTS:
    arrears[p["loan_id"]][0] += p["amount_due"] - p["amount_paid"]
    arrears[p["loan_id"]][1] += p["payment_status"] == "Missed"
loan = {l["loan_id"]: l for l in LOANS}
name = {c["customer_id"]: c["customer_name"] for c in CUSTOMERS}
top = sorted(((round(v[0], 2), v[1], lid) for lid, v in arrears.items() if v[0] > 0.005), reverse=True)[:5]
for amount, missed, lid in top:
    print(f"{loan[lid]['loan_reference']} {name[loan[lid]['customer_id']]:18} missed {missed} arrears {amount:9.2f}")
```

Output:

```text
LN-2024-000049 Sofia Foster       missed 2 arrears   3345.78
LN-2024-000026 Joseph Bennett     missed 1 arrears   3169.74
LN-2024-000085 Scarlett Lewis     missed 1 arrears   2684.42
LN-2024-000079 Sofia Clark        missed 2 arrears   2605.74
LN-2024-000096 Isabella Robinson  missed 1 arrears   2516.81
```

### FULL-A05 · Functions and tests

Write `monthly_payment(principal, annual_rate, months)` for the standard amortised payment
`P * r / (1 - (1 + r) ** -n)` with `r = annual_rate / 1200` (handle a 0% rate: `P / n`). Check it against
`monthly_payment` in LOAN_TERMS (within one dollar) for every loan, and test the 0% case.

```python
from harborstone_full import LOAN_TERMS, LOANS

def monthly_payment(principal, annual_rate, months):
    r = annual_rate / 1200
    return principal / months if r == 0 else principal * r / (1 - (1 + r) ** -months)

terms = {t["loan_id"]: t for t in LOAN_TERMS}
off = [l["loan_reference"] for l in LOANS
       if abs(monthly_payment(l["principal"], l["annual_rate"], terms[l["loan_id"]]["term_months"])
              - terms[l["loan_id"]]["monthly_payment"]) > 1]
print("loans checked", len(LOANS), "off by more than $1:", off)
assert monthly_payment(12000, 0, 12) == 1000
print(round(monthly_payment(200000, 6.0, 360), 2))
```

Output:

```text
loans checked 100 off by more than $1: []
1199.1
```

### FULL-A06 · Card transactions

Credit utilization: for each credit card and month, approved spend / credit limit. Print the five highest
utilizations (masked number, month, spend, limit, percent with 1 decimal).

```python
from collections import defaultdict
from harborstone_full import CARD_TRANSACTIONS, CARDS
credit = {c["card_id"]: c for c in CARDS if c["card_type"] == "Credit"}
spend = defaultdict(float)
for t in CARD_TRANSACTIONS:
    if t["card_id"] in credit and t["authorization_status"] == "Approved":
        spend[t["card_id"], t["transaction_at"][:7]] += t["amount"]
util = sorted(((100 * s / credit[cid]["credit_limit"], cid, m, s) for (cid, m), s in spend.items()), reverse=True)
for pct, cid, m, s in util[:5]:
    print(f"{credit[cid]['card_number_masked']} {m} {s:8.2f} / {credit[cid]['credit_limit']:8.0f} = {pct:5.1f}%")
```

Output:

```text
**** **** **** 5824 2024-03   847.66 /     2000 =  42.4%
**** **** **** 7869 2024-01   679.98 /     2000 =  34.0%
**** **** **** 6866 2024-04   675.09 /     2000 =  33.8%
**** **** **** 3783 2024-02   547.33 /     2000 =  27.4%
**** **** **** 3783 2024-01   494.83 /     2000 =  24.7%
```

### FULL-A07 · Avoiding fan-out

Build a per-customer exposure dict: deposits (sum of `current_balance` of their accounts), loan principal, cards and
approved card spend, each counted from its own table. Print the five customers with the most principal. Then show
the wrong total principal you get by adding the principal once per (loan, card) pair, as a join of LOANS and CARDS
on the customer would.

```python
from collections import Counter, defaultdict
from harborstone_full import ACCOUNT_PROFILES, ACCOUNTS, CARD_TRANSACTIONS, CARDS, CUSTOMERS, LOANS
owner = {a["account_id"]: a["customer_id"] for a in ACCOUNTS}
card_owner = {c["card_id"]: c["customer_id"] for c in CARDS}
x = defaultdict(lambda: {"deposits": 0.0, "principal": 0.0, "cards": 0, "spend": 0.0})
for a in ACCOUNT_PROFILES:
    x[owner[a["account_id"]]]["deposits"] += a["current_balance"]
for l in LOANS:
    x[l["customer_id"]]["principal"] += l["principal"]
for c in CARDS:
    x[c["customer_id"]]["cards"] += 1
for t in CARD_TRANSACTIONS:
    if t["authorization_status"] == "Approved":
        x[card_owner[t["card_id"]]]["spend"] += t["amount"]
name = {c["customer_id"]: c["customer_name"] for c in CUSTOMERS}
for cid, v in sorted(x.items(), key=lambda kv: -kv[1]["principal"])[:5]:
    print(f"{name[cid]:18} {({k: round(n, 2) for k, n in v.items()})}")
cards_per = Counter(c["customer_id"] for c in CARDS)
wrong = sum(l["principal"] * cards_per[l["customer_id"]] for l in LOANS)
print(f"right principal {sum(l['principal'] for l in LOANS):,.0f} vs fanned-out {wrong:,.0f}")
```

**Note:** A customer with two loans and three cards appears six times after joining both tables, so every loan is counted three times. Aggregate each table to the customer first.

Output:

```text
Isabella Robinson  {'deposits': 14216.54, 'principal': 526500.0, 'cards': 2, 'spend': 1307.1}
Lucas Garcia       {'deposits': 12336.83, 'principal': 496500.0, 'cards': 2, 'spend': 2740.59}
Ethan Ahmed        {'deposits': 11620.28, 'principal': 436000.0, 'cards': 2, 'spend': 3108.82}
James Walker       {'deposits': 15424.96, 'principal': 417500.0, 'cards': 2, 'spend': 3297.44}
Amelia Kim         {'deposits': 1477.48, 'principal': 366500.0, 'cards': 2, 'spend': 1137.93}
right principal 14,364,000 vs fanned-out 17,139,000
```

### FULL-A08 · Recursion

Write a recursive function `chain(employee_id)` that returns the list of names from an employee up to the top of
their management chain. Print the chain of three employees, then the maximum chain depth per job title.

```python
from collections import defaultdict
from harborstone_full import EMPLOYEES
by_id = {e["employee_id"]: e for e in EMPLOYEES}

def chain(eid):
    e = by_id[eid]
    me = [f"{e['first_name']} {e['last_name']} ({e['job_title']})"]
    return me if e["manager_employee_id"] is None else me + chain(e["manager_employee_id"])

for eid in (2, 3, 4):
    print(" -> ".join(chain(eid)))
depth = defaultdict(int)
for e in EMPLOYEES:
    depth[e["job_title"]] = max(depth[e["job_title"]], len(chain(e["employee_id"])) - 1)
print(dict(sorted(depth.items(), key=lambda kv: (kv[1], kv[0]))))
```

Output:

```text
Emma Hughes (Operations Associate) -> Sophia Ahmed (Branch Manager)
Leo Wilson (Operations Associate) -> Sophia Ahmed (Branch Manager)
Emma Singh (Loan Officer) -> Sophia Ahmed (Branch Manager)
{'Branch Manager': 0, 'Loan Officer': 1, 'Operations Associate': 1, 'Personal Banker': 1, 'Relationship Manager': 1, 'Teller': 1}
```

### FULL-A09 · Nested JSON

Write `customer_360(customer_id)` returning a nested dict: name, KYC status and risk rating, latest credit score,
home address, accounts (number, product, role, balance), loans (reference, principal, status counts of payments) and
cards (type, status, approved spend). Print it for customer 1 with `json.dumps(..., indent=2)`.

```python
import json
from collections import Counter
from harborstone_full import (ACCOUNT_HOLDERS, ACCOUNT_PROFILES, ACCOUNTS, CARD_TRANSACTIONS, CARDS,
                              CREDIT_SCORES, CUSTOMER_ADDRESSES, CUSTOMER_PROFILES, CUSTOMERS, LOAN_PAYMENTS,
                              LOANS, PRODUCTS)
product = {p["product_id"]: p["product_name"] for p in PRODUCTS}
profile = {a["account_id"]: a for a in ACCOUNT_PROFILES}
number = {a["account_id"]: a["account_number"] for a in ACCOUNTS}

def customer_360(cid):
    c = next(c for c in CUSTOMERS if c["customer_id"] == cid)
    p = next(p for p in CUSTOMER_PROFILES if p["customer_id"] == cid)
    score = max((s for s in CREDIT_SCORES if s["customer_id"] == cid), key=lambda s: s["score_date"])
    home = next(a for a in CUSTOMER_ADDRESSES if a["customer_id"] == cid and a["is_primary"])
    return {
        "name": c["customer_name"], "kyc": p["kyc_status"], "risk": p["risk_rating"],
        "latest_score": {"score": score["score"], "date": score["score_date"]},
        "home": f"{home['line1']}, {home['city']}, {home['state']} {home['postal_code']}",
        "accounts": [{"number": number[h["account_id"]], "product": product[profile[h["account_id"]]["product_id"]],
                      "role": h["holder_role"], "balance": profile[h["account_id"]]["current_balance"]}
                     for h in ACCOUNT_HOLDERS if h["customer_id"] == cid],
        "loans": [{"reference": l["loan_reference"], "principal": l["principal"],
                   "payments": dict(Counter(lp["payment_status"] for lp in LOAN_PAYMENTS if lp["loan_id"] == l["loan_id"]))}
                  for l in LOANS if l["customer_id"] == cid],
        "cards": [{"type": k["card_type"], "status": k["card_status"],
                   "spend": round(sum(t["amount"] for t in CARD_TRANSACTIONS
                                      if t["card_id"] == k["card_id"] and t["authorization_status"] == "Approved"), 2)}
                  for k in CARDS if k["customer_id"] == cid],
    }

print(json.dumps(customer_360(1), indent=2))
```

Output:

```text
{
  "name": "Olivia Bennett",
  "kyc": "Verified",
  "risk": "Medium",
  "latest_score": {
    "score": 779,
    "date": "2024-10-15"
  },
  "home": "2016 River Dr, Chicago, IL 60694",
  "accounts": [
    {
      "number": "71020000000001",
      "product": "Everyday Checking",
      "role": "Primary",
      "balance": 12958.72
    }
  ],
  "loans": [
    {
      "reference": "LN-2024-000001",
      "principal": 144000.0,
      "payments": {
        "OnTime": 9,
        "Missed": 1,
        "Late": 2
      }
    },
    {
      "reference": "LN-2024-000086",
      "principal": 32500.0,
      "payments": {}
    }
  ],
  "cards": [
    {
      "type": "Debit",
      "status": "Active",
      "spend": 1374.34
    },
    {
... (6 more lines)
```

### FULL-A10 · Data validation

Write a small data-quality framework: `{rule name: function returning the offending keys}` and a runner that prints
each rule, its count and up to three examples. Cover: one primary address per customer; ownership sums to 100; the
Primary holder is the account's customer; loans use the borrower's own account; card holders hold the card's account;
declined card transactions are never fraud-flagged; `customer_since` = earliest account `opened_date`; terminated
employees have a termination date.

```python
from collections import Counter, defaultdict
from harborstone_full import (ACCOUNT_HOLDERS, ACCOUNT_PROFILES, ACCOUNTS, CARD_TRANSACTIONS, CARDS,
                              CUSTOMER_ADDRESSES, CUSTOMER_PROFILES, CUSTOMERS, EMPLOYEES, LOANS)
owner = {a["account_id"]: a["customer_id"] for a in ACCOUNTS}
holds = {(h["account_id"], h["customer_id"]) for h in ACCOUNT_HOLDERS}
primary = Counter(a["customer_id"] for a in CUSTOMER_ADDRESSES if a["is_primary"])
share = defaultdict(float)
for h in ACCOUNT_HOLDERS:
    share[h["account_id"]] += h["ownership_percent"]
first_open = {}
for a in ACCOUNT_PROFILES:
    cid = owner[a["account_id"]]
    first_open[cid] = min(first_open.get(cid, "9999"), a["opened_date"])
rules = {
    "one primary address": lambda: [c["customer_id"] for c in CUSTOMERS if primary[c["customer_id"]] != 1],
    "ownership sums to 100": lambda: [a for a, s in share.items() if s != 100],
    "primary holder = account customer": lambda: [h["account_id"] for h in ACCOUNT_HOLDERS
                                                  if h["holder_role"] == "Primary" and h["customer_id"] != owner[h["account_id"]]],
    "loan on borrower account": lambda: [l["loan_id"] for l in LOANS if owner[l["account_id"]] != l["customer_id"]],
    "card holder holds account": lambda: [c["card_id"] for c in CARDS if (c["account_id"], c["customer_id"]) not in holds],
    "declined never flagged": lambda: [t["card_transaction_id"] for t in CARD_TRANSACTIONS
                                       if t["authorization_status"] == "Declined" and t["is_fraud_flagged"]],
    "customer_since = first account": lambda: [p["customer_id"] for p in CUSTOMER_PROFILES
                                               if p["customer_since"] != first_open[p["customer_id"]]],
    "terminated has a date": lambda: [e["employee_id"] for e in EMPLOYEES
                                      if e["employment_status"] == "Terminated" and not e["termination_date"]],
}
for name, rule in rules.items():
    bad = rule()
    print(f"{'FAIL' if bad else 'ok':4} {name:34} {len(bad):>3} {bad[:3]}")
```

Output:

```text
ok   one primary address                  0 []
ok   ownership sums to 100                0 []
ok   primary holder = account customer    0 []
ok   loan on borrower account             0 []
ok   card holder holds account            0 []
ok   declined never flagged               0 []
ok   customer_since = first account       0 []
ok   terminated has a date                0 []
```

### FULL-A11 · Dataclasses

Turn LOANS + LOAN_TERMS + LOAN_COLLATERAL into frozen, slotted `Loan` dataclasses with `Decimal` money, `date`
origination, an optional `appraised_value`, and an `ltv` property (None when there is no collateral). Print the five
highest-LTV loans and the number without collateral.

```python
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from harborstone_full import LOAN_COLLATERAL, LOAN_TERMS, LOANS

@dataclass(frozen=True, slots=True)
class Loan:
    reference: str
    principal: Decimal
    annual_rate: Decimal
    originated: date
    term_months: int
    appraised_value: Decimal | None

    @property
    def ltv(self):
        return None if self.appraised_value is None else round(100 * self.principal / self.appraised_value, 1)

terms = {t["loan_id"]: t for t in LOAN_TERMS}
coll = {c["loan_id"]: c for c in LOAN_COLLATERAL}
loans = [Loan(l["loan_reference"], Decimal(str(l["principal"])), Decimal(str(l["annual_rate"])),
              date.fromisoformat(terms[l["loan_id"]]["origination_date"]), terms[l["loan_id"]]["term_months"],
              Decimal(str(coll[l["loan_id"]]["appraised_value"])) if l["loan_id"] in coll else None)
         for l in LOANS]
for loan in sorted((x for x in loans if x.ltv is not None), key=lambda x: -x.ltv)[:5]:
    print(loan.reference, loan.originated, loan.term_months, loan.ltv)
print("without collateral:", sum(x.ltv is None for x in loans))
```

Output:

```text
LN-2024-000016 2023-08-12 72 90.7
LN-2024-000019 2023-05-18 60 88.7
LN-2024-000043 2020-03-11 72 88.3
LN-2024-000083 2020-03-11 72 87.8
LN-2024-000012 2018-01-30 60 87.0
without collateral: 5
```

### FULL-A12 · Ranking with ties

Fraud rate per merchant category (flagged / approved transactions). Rank the categories with **dense ranking** (equal
rates share a rank) and print rank, category, approved, flagged and the rate (2 decimals).

```python
from collections import defaultdict
from harborstone_full import CARD_TRANSACTIONS, MERCHANTS
cat = {m["merchant_id"]: m["merchant_category"] for m in MERCHANTS}
stats = defaultdict(lambda: [0, 0])
for t in CARD_TRANSACTIONS:
    if t["authorization_status"] == "Approved":
        stats[cat[t["merchant_id"]]][0] += 1
        stats[cat[t["merchant_id"]]][1] += t["is_fraud_flagged"]
rates = {k: round(100 * f / n, 2) for k, (n, f) in stats.items()}
distinct = sorted(set(rates.values()), reverse=True)
for k in sorted(rates, key=lambda k: (-rates[k], k)):
    print(f"{distinct.index(rates[k]) + 1:>2} {k:14} {stats[k][0]:>4} {stats[k][1]:>2} {rates[k]:5.2f}%")
```

Output:

```text
 1 Fuel            182  6  3.30%
 2 Entertainment   128  3  2.34%
 3 Restaurants     166  3  1.81%
 4 Online Retail   136  2  1.47%
 5 Grocery         149  2  1.34%
 6 Utilities       130  1  0.77%
 7 Healthcare      132  1  0.76%
 8 Travel          172  1  0.58%
```

### FULL-A13 · Reconciliation

Open and Pending transactions are not posted yet. For each account that has any, print the current balance, the
pending credits, the pending debits and fees, and the projected balance. Show the five lowest projected balances.

```python
from collections import defaultdict
from harborstone_full import ACCOUNT_PROFILES, ACCOUNTS, TRANSACTIONS
pending = defaultdict(lambda: [0.0, 0.0])
for t in TRANSACTIONS:
    if t["status"] in ("Open", "Pending"):
        pending[t["account_id"]][t["transaction_type"] != "A"] += t["amount"]
balance = {a["account_id"]: a["current_balance"] for a in ACCOUNT_PROFILES}
number = {a["account_id"]: a["account_number"] for a in ACCOUNTS}
rows = sorted((balance[a] + cr - db, number[a], balance[a], cr, db) for a, (cr, db) in pending.items())
print(len(rows), "accounts with unposted transactions")
for proj, acct, cur, cr, db in rows[:5]:
    print(f"{acct} current {cur:9.2f} +{cr:8.2f} -{db:8.2f} projected {proj:9.2f}")
```

Output:

```text
30 accounts with unposted transactions
71020000000003 current   3151.12 +    0.00 -    2.50 projected   3148.62
71020000000041 current   4947.02 +    0.00 -  501.00 projected   4446.02
71020000000040 current   5667.23 +    0.00 -  914.43 projected   4752.80
71020000000060 current   6343.84 +    0.00 -   32.93 projected   6310.91
71020000000065 current   7283.74 +    0.00 -  875.24 projected   6408.50
```

### FULL-A14 · Status history

Hours from a transaction's first status row to its Closed row (its posting). Per transaction label (credit, debit,
fee), print the count, average and slowest hours (1 decimal).

```python
from collections import defaultdict
from datetime import datetime
from harborstone_full import TRANSACTION_STATUS_HISTORY, TRANSACTIONS
label = {"A": "Credit", "B": "Debit", "C": "Fee"}
first, closed = {}, {}
for h in TRANSACTION_STATUS_HISTORY:
    at = datetime.fromisoformat(h["changed_at"])
    first[h["transaction_id"]] = min(first.get(h["transaction_id"], at), at)
    if h["to_status"] == "Closed":
        closed[h["transaction_id"]] = at
hours = defaultdict(list)
ttype = {t["transaction_id"]: t["transaction_type"] for t in TRANSACTIONS}
for tid, at in closed.items():
    hours[label[ttype[tid]]].append((at - first[tid]).total_seconds() / 3600)
for k, v in hours.items():
    print(f"{k:7} n={len(v):>3} avg={sum(v) / len(v):5.1f}h max={max(v):5.1f}h")
```

Output:

```text
Debit   n=115 avg= 37.4h max= 66.4h
Credit  n= 78 avg= 36.4h max= 67.0h
Fee     n= 11 avg= 32.1h max= 52.0h
```

### FULL-A15 · Sets

Use set operations to answer three questions at once: which customers have a loan but no card, which have a credit
card but a latest credit score under 620, and which joint holders also own an account of their own (Primary somewhere)?
Print the counts and up to three names each.

```python
from harborstone_full import ACCOUNT_HOLDERS, CARDS, CREDIT_SCORES, CUSTOMERS, LOANS
name = {c["customer_id"]: c["customer_name"] for c in CUSTOMERS}
latest = {}
for s in CREDIT_SCORES:
    if s["customer_id"] not in latest or s["score_date"] > latest[s["customer_id"]]["score_date"]:
        latest[s["customer_id"]] = s
borrowers = {l["customer_id"] for l in LOANS}
cardholders = {c["customer_id"] for c in CARDS}
credit = {c["customer_id"] for c in CARDS if c["card_type"] == "Credit"}
subprime = {cid for cid, s in latest.items() if s["score"] < 620}
primary = {h["customer_id"] for h in ACCOUNT_HOLDERS if h["holder_role"] == "Primary"}
joint = {h["customer_id"] for h in ACCOUNT_HOLDERS if h["holder_role"] == "Joint"}
for label, ids in (("loan but no card", borrowers - cardholders), ("credit card and subprime", credit & subprime),
                   ("joint and own account", joint & primary)):
    print(f"{label:26} {len(ids):>3} {sorted(name[i] for i in ids)[:3]}")
```

Output:

```text
loan but no card            21 ['Avery Foster', 'Avery Lewis', 'Avery Patel']
credit card and subprime     4 ['Amelia Hughes', 'Amelia Kim', 'Ella Morgan']
joint and own account       19 ['Charlotte Parker', 'Chloe Turner', 'Elijah Wilson']
```

## Expert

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

```python
import csv
from collections import Counter, defaultdict
from harborstone_full import (ACCOUNT_HOLDERS, ACCOUNT_PROFILES, ACCOUNTS, CARD_TRANSACTIONS, CARDS,
                              CREDIT_SCORES, CUSTOMER_ADDRESSES, CUSTOMER_PROFILES, CUSTOMERS, LOAN_PAYMENTS, LOANS)

def customer_table():
    profile = {p["customer_id"]: p for p in CUSTOMER_PROFILES}
    latest = {}
    for s in CREDIT_SCORES:
        if s["customer_id"] not in latest or s["score_date"] > latest[s["customer_id"]]["score_date"]:
            latest[s["customer_id"]] = s
    home = {a["customer_id"]: a["state"] for a in CUSTOMER_ADDRESSES if a["is_primary"]}
    held = Counter(h["customer_id"] for h in ACCOUNT_HOLDERS)
    owner = {a["account_id"]: a["customer_id"] for a in ACCOUNTS}
    deposits = defaultdict(float)
    for a in ACCOUNT_PROFILES:
        deposits[owner[a["account_id"]]] += a["current_balance"]
    loans, principal = Counter(), defaultdict(float)
    borrower = {}
    for l in LOANS:
        loans[l["customer_id"]] += 1
        principal[l["customer_id"]] += l["principal"]
        borrower[l["loan_id"]] = l["customer_id"]
    missed = Counter(borrower[p["loan_id"]] for p in LOAN_PAYMENTS if p["payment_status"] == "Missed")
    cards = Counter(c["customer_id"] for c in CARDS)
    card_owner = {c["card_id"]: c["customer_id"] for c in CARDS}
    spend = defaultdict(float)
    for t in CARD_TRANSACTIONS:
        if t["authorization_status"] == "Approved":
            spend[card_owner[t["card_id"]]] += t["amount"]
    return [{"customer_id": c["customer_id"], "name": c["customer_name"],
             "kyc_status": profile[c["customer_id"]]["kyc_status"],
             "risk_rating": profile[c["customer_id"]]["risk_rating"],
             "latest_score": latest[c["customer_id"]]["score"], "home_state": home[c["customer_id"]],
             "accounts": held[c["customer_id"]], "deposits": round(deposits[c["customer_id"]], 2),
             "loans": loans[c["customer_id"]], "principal": principal[c["customer_id"]],
             "missed_payments": missed[c["customer_id"]], "cards": cards[c["customer_id"]],
             "card_spend": round(spend[c["customer_id"]], 2)} for c in CUSTOMERS]

rows = customer_table()
with open("customers.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
print(rows[0])

assert len(rows) == 100 and len({r["customer_id"] for r in rows}) == 100
assert sum(r["accounts"] for r in rows) == 120 and sum(r["cards"] for r in rows) == 114
assert round(sum(r["deposits"] for r in rows), 2) == round(sum(a["current_balance"] for a in ACCOUNT_PROFILES), 2)
assert sum(r["principal"] for r in rows) == sum(l["principal"] for l in LOANS)
assert sum(r["missed_payments"] for r in rows) == 32
assert len(list(csv.DictReader(open("customers.csv", newline="")))) == 100
print("all checks passed")
```

Output:

```text
{'customer_id': 1, 'name': 'Olivia Bennett', 'kyc_status': 'Verified', 'risk_rating': 'Medium', 'latest_score': 779, 'home_state': 'IL', 'accounts': 1, 'deposits': 12958.72, 'loans': 2, 'principal': 176500.0, 'missed_payments': 1, 'cards': 2, 'card_spend': 2458.45}
all checks passed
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

```python
from collections import Counter, defaultdict
from harborstone_full import CREDIT_SCORES, LOAN_PAYMENTS, LOANS

BANDS = ["<620", "620-679", "680-739", "740+"]

def band(score):
    return "<620" if score < 620 else "620-679" if score < 680 else "680-739" if score < 740 else "740+"

def band_report():
    latest = {}
    for s in CREDIT_SCORES:
        if s["customer_id"] not in latest or s["score_date"] > latest[s["customer_id"]]["score_date"]:
            latest[s["customer_id"]] = s
    pay = defaultdict(Counter)
    for p in LOAN_PAYMENTS:
        pay[p["loan_id"]][p["payment_status"]] += 1
    out = {b: {"loans": 0, "principal": 0.0, "instalments": 0, "late": 0, "missed": 0, "rates": []} for b in BANDS}
    for l in LOANS:
        row = out[band(latest[l["customer_id"]]["score"])]
        row["loans"] += 1
        row["principal"] += l["principal"]
        row["instalments"] += sum(pay[l["loan_id"]].values())
        row["late"] += pay[l["loan_id"]]["Late"]
        row["missed"] += pay[l["loan_id"]]["Missed"]
        row["rates"].append(l["annual_rate"])
    for row in out.values():
        rates = row.pop("rates")
        row["delinquency_pct"] = round(100 * (row["late"] + row["missed"]) / row["instalments"], 1) if row["instalments"] else 0.0
        row["avg_rate"] = round(sum(rates) / len(rates), 2) if rates else None
    return out

report = band_report()
for b, row in report.items():
    print(b, row)

assert list(report) == ["<620", "620-679", "680-739", "740+"]
assert sum(b["loans"] for b in report.values()) == 100
assert sum(b["instalments"] for b in report.values()) == 1133
assert sum(b["late"] + b["missed"] for b in report.values()) == 106
assert (band(619), band(620), band(679), band(680), band(740)) == ("<620", "620-679", "620-679", "680-739", "740+")
print("all checks passed")
```

Output:

```text
<620 {'loans': 17, 'principal': 2402000.0, 'instalments': 204, 'late': 6, 'missed': 7, 'delinquency_pct': 6.4, 'avg_rate': 8.7}
620-679 {'loans': 23, 'principal': 3335000.0, 'instalments': 258, 'late': 19, 'missed': 4, 'delinquency_pct': 8.9, 'avg_rate': 8.44}
680-739 {'loans': 24, 'principal': 3559000.0, 'instalments': 262, 'late': 11, 'missed': 9, 'delinquency_pct': 7.6, 'avg_rate': 8.97}
740+ {'loans': 36, 'principal': 5068000.0, 'instalments': 409, 'late': 38, 'missed': 12, 'delinquency_pct': 12.2, 'avg_rate': 8.6}
all checks passed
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

```python
from collections import defaultdict
from decimal import Decimal
from harborstone_full import LOAN_COLLATERAL, LOAN_PAYMENTS, LOANS

def bucket(principal, appraised):
    ratio = principal / appraised
    return ("<=60%" if ratio <= Decimal("0.60") else "60-80%" if ratio <= Decimal("0.80")
            else "80-95%" if ratio <= Decimal("0.95") else ">95%")

def ltv_report():
    coll = {c["loan_id"]: c for c in LOAN_COLLATERAL}
    arrears = defaultdict(float)
    for p in LOAN_PAYMENTS:
        arrears[p["loan_id"]] += p["amount_due"] - p["amount_paid"]
    out = defaultdict(lambda: {"loans": 0, "principal": Decimal(0), "appraised": Decimal(0), "arrears": 0.0})
    for l in LOANS:
        principal = Decimal(str(l["principal"]))
        c = coll.get(l["loan_id"])
        if c is None:
            key, appraised = ("None", "missing"), Decimal(0)
        else:
            appraised = Decimal(str(c["appraised_value"]))
            key = (c["collateral_type"], bucket(principal, appraised))
        row = out[key]
        row["loans"] += 1
        row["principal"] += principal
        row["appraised"] += appraised
        row["arrears"] += arrears[l["loan_id"]]
    for row in out.values():
        row["weighted_ltv"] = round(float(100 * row["principal"] / row["appraised"]), 1) if row["appraised"] else None
        row["arrears"] = round(row["arrears"], 2)
    return dict(sorted(out.items()))

r = ltv_report()
for k, v in r.items():
    print(k, v["loans"], v["principal"], v["weighted_ltv"], v["arrears"])

assert sum(v["loans"] for v in r.values()) == 100
assert r[("None", "missing")]["loans"] == 5
assert all(v["weighted_ltv"] is None or 0 < v["weighted_ltv"] < 120 for v in r.values())
assert round(sum(v["arrears"] for v in r.values()), 2) == round(sum(p["amount_due"] - p["amount_paid"] for p in LOAN_PAYMENTS), 2)
assert bucket(Decimal("60"), Decimal("100")) == "<=60%" and bucket(Decimal("96"), Decimal("100")) == ">95%"
print("all checks passed")
```

Output:

```text
('None', 'missing') 5 71000.0 None 0.0
('Property', '60-80%') 40 7429000.0 71.1 15850.98
('Property', '<=60%') 28 5370000.0 54.7 16686.99
('Vehicle', '60-80%') 18 951000.0 76.0 8197.99
('Vehicle', '80-95%') 9 543000.0 86.0 6147.06
all checks passed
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

```python
from collections import defaultdict
from harborstone_full import ACCOUNTS, CARD_TRANSACTIONS, CARDS, CUSTOMERS

class FraudCases:
    def __init__(self):
        self.card = {c["card_id"]: c for c in CARDS}
        self.name = {c["customer_id"]: c["customer_name"] for c in CUSTOMERS}
        self.number = {a["account_id"]: a["account_number"] for a in ACCOUNTS}
        self.approved = defaultdict(list)
        self.flags = defaultdict(list)
        for t in CARD_TRANSACTIONS:
            if t["authorization_status"] == "Approved":
                self.approved[t["card_id"]].append(t)
            if t["is_fraud_flagged"]:
                self.flags[t["card_id"]].append(t["transaction_at"])

    def exposure(self, card_id, since):
        return round(sum(t["amount"] for t in self.approved[card_id] if t["transaction_at"] > since), 2)

    def cases(self):
        out = []
        for cid, times in self.flags.items():
            card, first = self.card[cid], min(times)
            later = [t for t in self.approved[cid] if t["transaction_at"] > first]
            out.append({"card_id": cid, "card": card["card_number_masked"], "card_type": card["card_type"],
                        "card_status": card["card_status"], "holder": self.name[card["customer_id"]],
                        "account": self.number[card["account_id"]], "first_flag_at": first, "flags": len(times),
                        "tx_after": len(later), "amount_after": self.exposure(cid, first)})
        return sorted(out, key=lambda c: (-c["amount_after"], c["card"]))

fc = FraudCases()
cases = fc.cases()
for c in cases[:3]:
    print(c)

assert len(cases) == 17 and sum(c["flags"] for c in cases) == 19
assert cases == sorted(cases, key=lambda c: (-c["amount_after"], c["card"]))
assert all(c["tx_after"] >= 0 for c in cases)
c0 = cases[0]
assert fc.exposure(c0["card_id"], c0["first_flag_at"]) == c0["amount_after"]
print("all checks passed")
```

Output:

```text
{'card_id': 99, 'card': '**** **** **** 5257', 'card_type': 'Credit', 'card_status': 'Active', 'holder': 'Ella Patel', 'account': '71020000000083', 'first_flag_at': '2024-02-09T10:00:14', 'flags': 1, 'tx_after': 12, 'amount_after': 2476.01}
{'card_id': 111, 'card': '**** **** **** 4226', 'card_type': 'Debit', 'card_status': 'Active', 'holder': 'James Shah', 'account': '71020000000098', 'first_flag_at': '2024-02-29T00:20:28', 'flags': 2, 'tx_after': 13, 'amount_after': 2065.07}
{'card_id': 67, 'card': '**** **** **** 5366', 'card_type': 'Debit', 'card_status': 'Active', 'holder': 'Sofia Patel', 'account': '71020000000056', 'first_flag_at': '2024-05-23T22:55:50', 'flags': 1, 'tx_after': 10, 'amount_after': 2036.41}
all checks passed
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

```python
from bisect import bisect_right
from collections import defaultdict
from itertools import accumulate
from harborstone_full import ACCOUNT_PROFILES, TRANSACTION_STATUS_HISTORY, TRANSACTIONS

closed_at = {h["transaction_id"]: h["changed_at"] for h in TRANSACTION_STATUS_HISTORY if h["to_status"] == "Closed"}
events = defaultdict(list)                      # account -> [(posted moment, signed amount)]
for t in TRANSACTIONS:
    if t["transaction_id"] in closed_at:
        events[t["account_id"]].append((closed_at[t["transaction_id"]],
                                        t["amount"] if t["transaction_type"] == "A" else -t["amount"]))
index = {}
for acct, evs in events.items():
    evs.sort()
    index[acct] = ([m for m, _ in evs], list(accumulate(a for _, a in evs)))
opening = {a["account_id"]: a["opening_balance"] for a in ACCOUNT_PROFILES}

def balance_on(account_id, moment):
    moments, running = index.get(account_id, ([], []))
    k = bisect_right(moments, moment)
    return round(opening[account_id] + (running[k - 1] if k else 0.0), 2)

start = "2024-01-01T00:00:00"
ends = [f"2024-{m}T23:59:59" for m in ("03-31", "06-30", "09-30", "12-31")]
totals = [round(sum(balance_on(a["account_id"], t) for a in ACCOUNT_PROFILES), 2) for t in ends]
print("opening total", round(sum(opening.values()), 2))
for t, total in zip(ends, totals):
    print(t[:10], f"{total:,.2f}")

assert all(balance_on(a["account_id"], start) == a["opening_balance"] for a in ACCOUNT_PROFILES)
assert all(abs(balance_on(a["account_id"], "2099-12-31T23:59:59") - a["current_balance"]) < 0.005 for a in ACCOUNT_PROFILES)
assert len(set(totals)) == 4
print("all checks passed")
```

Output:

```text
opening total 791674.17
2024-03-31 878,339.46
2024-06-30 944,263.86
2024-09-30 1,015,487.57
2024-12-31 1,043,572.83
all checks passed
```
