from full_python_bank import Topic, B, I, A, E  # noqa: F401

T = Topic("FULL", "59 · Full Source System (all 19 tables)",
          "These questions use the whole Harborstone Bank source system: branches and staff with their managers, "
          "customers with KYC profiles, addresses and quarterly credit scores, the product catalog, accounts with "
          "their details and joint holders, transactions and their status history, debit and credit cards with "
          "merchant transactions, and loans with terms, monthly payments and collateral, 5,100 rows in all. You join "
          "tables through dict indexes, parse dates, reconcile balances and build report-ready outputs. Use only the "
          "standard library.\n\n"
          "Rules the data follows (the questions rely on them):\n\n"
          "- `transaction_type` A = credit, B = debit, C = fee. Only **Closed** transactions are posted: "
          "`current_balance = opening_balance + Closed credits - Closed debits - Closed fees` (opening = 2024-01-01).\n"
          "- Each account has one Primary holder (the account's `customer_id`); some add a Joint holder. Ownership "
          "per account sums to 100.\n"
          "- Credit scores are quarterly: use the **latest** `score_date` per customer for current credit.\n"
          "- Loan payments: Late = paid after the due date, Missed = not paid (`paid_date` None, `amount_paid` 0). "
          "Auto loans and mortgages are secured by collateral; personal loans are not. LTV = principal / "
          "appraised value.\n"
          "- Only Approved card transactions are spend; fraud flags appear on approved rows only.\n"
          "- Each branch has one Branch Manager (`manager_employee_id` None); everyone else reports to them.")

LABEL = {"A": "Credit", "B": "Debit", "C": "Fee"}


# ------------------------------------------------------------------ Beginner

@T.q(B, "Exploring the tables", """
Import the module and print every table name with its row count, largest first. Use `vars(harborstone_full)` and keep
only the upper-case names that hold a list.""")
def _():
    import harborstone_full
    tables = {n: rows for n, rows in vars(harborstone_full).items() if n.isupper() and isinstance(rows, list)}
    for name, rows in sorted(tables.items(), key=lambda kv: -len(kv[1])):
        print(f"{name:28} {len(rows):>5}")
    print("total", sum(len(r) for r in tables.values()))


@T.q(B, "Lookups by key", """
Build `product_by_code` from PRODUCTS (product_code -> row) and print the name, category and base rate of `LN-MTG`,
`SAV-HY` and `CRD-CRE`.""")
def _():
    from harborstone_full import PRODUCTS
    product_by_code = {p["product_code"]: p for p in PRODUCTS}
    for code in ("LN-MTG", "SAV-HY", "CRD-CRE"):
        p = product_by_code[code]
        print(code, p["product_name"], p["product_category"], p["base_rate_percent"])


@T.q(B, "Staff", """
Count EMPLOYEES per `job_title` with `collections.Counter`, largest first, and print how many are not Active.""")
def _():
    from collections import Counter
    from harborstone_full import EMPLOYEES
    for title, n in Counter(e["job_title"] for e in EMPLOYEES).most_common():
        print(f"{title:22} {n}")
    print("not active:", sum(e["employment_status"] != "Active" for e in EMPLOYEES))


@T.q(B, "Customer profiles", """
CUSTOMER_PROFILES is one row per customer. Print the names of the customers whose `kyc_status` is not `Verified`,
with their status and risk rating, sorted by name.""")
def _():
    from harborstone_full import CUSTOMER_PROFILES, CUSTOMERS
    name = {c["customer_id"]: c["customer_name"] for c in CUSTOMERS}
    rows = sorted((name[p["customer_id"]], p["kyc_status"], p["risk_rating"])
                  for p in CUSTOMER_PROFILES if p["kyc_status"] != "Verified")
    for r in rows:
        print(*r)
    print(len(rows), "customers to follow up")


@T.q(B, "Addresses", """
Every customer has exactly one primary address. Build `home = {customer_id: "City, ST"}` and print it for customers
1, 2 and 3, then the number of Mailing addresses.""")
def _():
    from harborstone_full import CUSTOMER_ADDRESSES
    home = {a["customer_id"]: f"{a['city']}, {a['state']}" for a in CUSTOMER_ADDRESSES if a["is_primary"]}
    for cid in (1, 2, 3):
        print(cid, home[cid])
    print("mailing addresses:", sum(a["address_type"] == "Mailing" for a in CUSTOMER_ADDRESSES))


@T.q(B, "Accounts", """
Count the accounts per branch **city** (ACCOUNTS.branch_id -> BRANCHES.city) and print the five largest, ties by
city name.""")
def _():
    from collections import Counter
    from harborstone_full import ACCOUNTS, BRANCHES
    city = {b["branch_id"]: b["city"] for b in BRANCHES}
    counts = Counter(city[a["branch_id"]] for a in ACCOUNTS)
    for c, n in sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))[:5]:
        print(c, n)


@T.q(B, "Code lookups", """
`transaction_type` is a code: A = credit, B = debit, C = fee. With a label dict, print per label the number of
transactions and their total amount (2 decimals).""")
def _():
    from harborstone_full import TRANSACTIONS
    label = {"A": "Credit", "B": "Debit", "C": "Fee"}
    for code, name in label.items():
        amounts = [t["amount"] for t in TRANSACTIONS if t["transaction_type"] == code]
        print(f"{name:7} {len(amounts):>4} {sum(amounts):12.2f}")


@T.q(B, "Cards", """
Count CARDS per `(card_type, card_status)` and add up the credit limits of credit cards. Debit cards have no limit
(`credit_limit` is None): skip them instead of crashing.""")
def _():
    from collections import Counter
    from harborstone_full import CARDS
    print(dict(Counter((c["card_type"], c["card_status"]) for c in CARDS)))
    print("total credit limit:", sum(c["credit_limit"] for c in CARDS if c["credit_limit"] is not None))


@T.q(B, "Merchants", """
Group MERCHANTS into `{merchant_category: sorted set of category codes}` and print it.""")
def _():
    from harborstone_full import MERCHANTS
    codes = {}
    for m in MERCHANTS:
        codes.setdefault(m["merchant_category"], set()).add(m["category_code"])
    for cat in sorted(codes):
        print(f"{cat:14} {sorted(codes[cat])}")


@T.q(B, "Card transactions", """
For CARD_TRANSACTIONS print, per `authorization_status`, the count and the total amount, and then how many approved
transactions are fraud-flagged.""")
def _():
    from harborstone_full import CARD_TRANSACTIONS
    for status in ("Approved", "Declined"):
        rows = [c for c in CARD_TRANSACTIONS if c["authorization_status"] == status]
        print(f"{status:9} {len(rows):>5} {sum(c['amount'] for c in rows):11.2f}")
    print("fraud-flagged:", sum(c["is_fraud_flagged"] for c in CARD_TRANSACTIONS))


@T.q(B, "Loan payments", """
Count LOAN_PAYMENTS per `payment_status` and print each with its percentage (1 decimal).""")
def _():
    from collections import Counter
    from harborstone_full import LOAN_PAYMENTS
    counts = Counter(p["payment_status"] for p in LOAN_PAYMENTS)
    for status, n in counts.most_common():
        print(f"{status:7} {n:>5} {100 * n / len(LOAN_PAYMENTS):5.1f}%")


@T.q(B, "Collateral", """
Print the number of collateral items and the average `appraised_value` (whole dollars) per `collateral_type`.""")
def _():
    from harborstone_full import LOAN_COLLATERAL
    for ctype in sorted({c["collateral_type"] for c in LOAN_COLLATERAL}):
        values = [c["appraised_value"] for c in LOAN_COLLATERAL if c["collateral_type"] == ctype]
        print(f"{ctype:9} {len(values):>3} {sum(values) / len(values):12,.0f}")


@T.q(B, "Dates and times", """
CREDIT_SCORES has one score per customer per quarter. Parse `score_date` with `date.fromisoformat`, label it `Q1` to
`Q4` from the month, and print the average score per quarter (whole number).""")
def _():
    from collections import defaultdict
    from datetime import date
    from harborstone_full import CREDIT_SCORES
    by_q = defaultdict(list)
    for s in CREDIT_SCORES:
        d = date.fromisoformat(s["score_date"])
        by_q[f"Q{(d.month - 1) // 3 + 1}"].append(s["score"])
    for q in sorted(by_q):
        print(q, len(by_q[q]), round(sum(by_q[q]) / len(by_q[q])))


@T.q(B, "Staff", """
Count the employees hired per year (from `hire_date`) and print the years in order.""")
def _():
    from collections import Counter
    from harborstone_full import EMPLOYEES
    for year, n in sorted(Counter(e["hire_date"][:4] for e in EMPLOYEES).items()):
        print(year, n)


@T.q(B, "Status history", """
Count the rows of TRANSACTION_STATUS_HISTORY per `(from_status, to_status)` pair.""")
def _():
    from collections import Counter
    from harborstone_full import TRANSACTION_STATUS_HISTORY
    for (a, b), n in Counter((h["from_status"], h["to_status"]) for h in TRANSACTION_STATUS_HISTORY).items():
        print(f"{str(a):8} -> {b:8} {n}")


# ------------------------------------------------------------------ Intermediate

@T.q(I, "Credit scores", """
Build `latest = {customer_id: score row}` keeping the row with the largest `score_date` per customer (one pass, no
sorting of the whole list). Print the five customers with the lowest latest score.""")
def _():
    from harborstone_full import CREDIT_SCORES, CUSTOMERS
    latest = {}
    for s in CREDIT_SCORES:
        cur = latest.get(s["customer_id"])
        if cur is None or s["score_date"] > cur["score_date"]:
            latest[s["customer_id"]] = s
    name = {c["customer_id"]: c["customer_name"] for c in CUSTOMERS}
    for s in sorted(latest.values(), key=lambda s: (s["score"], name[s["customer_id"]]))[:5]:
        print(f"{name[s['customer_id']]:20} {s['score']} {s['bureau']}")


@T.q(I, "Dates and times", """
Write `age_on(dob, day)` (whole years; subtract one if the birthday has not come yet) and count customers per band on
2024-12-31: `18-29`, `30-44`, `45-64`, `65+`.""")
def _():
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


@T.q(I, "Account holders", """
With `defaultdict(list)` list the holders of every account. Print the joint accounts (more than one holder) as
`account_number: [(name, role, percent), ...]` for the first three, and check that ownership sums to 100 for every
account.""")
def _():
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


@T.q(I, "Staff", """
Map every employee to their manager's name (`manager_employee_id`). Print the five managers with the most **active**
direct reports, and check that every non-manager has a manager in the same branch.""")
def _():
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


@T.q(I, "Card transactions", """
Approved card spend per merchant category: transactions, total and average ticket (2 decimals), largest total first.
Declined authorizations are not spend.""")
def _():
    from collections import defaultdict
    from harborstone_full import CARD_TRANSACTIONS, MERCHANTS
    cat = {m["merchant_id"]: m["merchant_category"] for m in MERCHANTS}
    spend = defaultdict(list)
    for c in CARD_TRANSACTIONS:
        if c["authorization_status"] == "Approved":
            spend[cat[c["merchant_id"]]].append(c["amount"])
    for k, v in sorted(spend.items(), key=lambda kv: -sum(kv[1])):
        print(f"{k:14} {len(v):>4} {sum(v):10.2f} {sum(v) / len(v):8.2f}")


@T.q(I, "Card transactions", """
Approved spend per month (`transaction_at[:7]`) split into debit and credit cards. Print a table with one line per
month.""")
def _():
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


@T.q(I, "Loan payments", """
Delinquency rate per loan product (LOAN_PAYMENTS -> LOAN_TERMS.product_id -> PRODUCTS): instalments, Late or Missed,
and the rate in percent (1 decimal), highest first.""")
def _():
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


@T.q(I, "Dates and times", """
For Late instalments compute the days between `due_date` and `paid_date`, then print the count, mean (1 decimal),
median and maximum with the `statistics` module. Missed instalments have no paid date: leave them out.""")
def _():
    from datetime import date
    from statistics import mean, median
    from harborstone_full import LOAN_PAYMENTS
    days = [(date.fromisoformat(p["paid_date"]) - date.fromisoformat(p["due_date"])).days
            for p in LOAN_PAYMENTS if p["payment_status"] == "Late"]
    print(f"n={len(days)} mean={mean(days):.1f} median={median(days)} max={max(days)}")


@T.q(I, "Collateral", """
Loan-to-value = principal / appraised value. Join LOANS and LOAN_COLLATERAL and print the loans above 80% LTV (loan
reference, collateral type, LTV in percent with 1 decimal), highest first. How many loans have no collateral, and of
which product?""")
def _():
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


@T.q(I, "Status history", """
For each transaction take the latest status-history row and compare its `to_status` with the transaction's
`status`. Print how many were checked and how many disagree.""")
def _():
    from harborstone_full import TRANSACTION_STATUS_HISTORY, TRANSACTIONS
    latest = {}
    for h in TRANSACTION_STATUS_HISTORY:
        cur = latest.get(h["transaction_id"])
        if cur is None or h["changed_at"] > cur["changed_at"]:
            latest[h["transaction_id"]] = h
    bad = [t["transaction_id"] for t in TRANSACTIONS if latest[t["transaction_id"]]["to_status"] != t["status"]]
    print("checked", len(latest), "mismatches", len(bad))


@T.q(I, "Addresses", """
For customers with a Mailing address, build `{name: {"Home": "City, ST", "Mailing": "City, ST"}}`. Print the first
three and how many receive mail in a different state.""")
def _():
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


@T.q(I, "Transactions", """
Net flow per month of the **Closed** transactions: credits, debits plus fees, and net (credits minus the rest).
Print one line per month.""")
def _():
    from collections import defaultdict
    from harborstone_full import TRANSACTIONS
    flow = defaultdict(lambda: [0.0, 0.0])
    for t in TRANSACTIONS:
        if t["status"] == "Closed":
            flow[t["transaction_date"][:7]][t["transaction_type"] != "A"] += t["amount"]
    for m in sorted(flow):
        credits, debits = flow[m]
        print(f"{m} {credits:10.2f} {debits:10.2f} {credits - debits:10.2f}")


@T.q(I, "Files", """
Write a branch directory to `branches.csv` with `csv.DictWriter`: branch code, name, city, number of accounts and
active staff. Read it back with `csv.DictReader` and print the row count and the first row.""")
def _():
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


@T.q(I, "Credit scores", """
For each customer compare the first and the last score of the year (by `score_date`). Count customers whose score
went up, down or stayed the same, and print the five biggest drops.""")
def _():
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


@T.q(I, "Credit scores", """
Compare the KYC `risk_rating` with the latest credit score: per rating print the customers, the average latest score
(whole number) and how many are below 620.""")
def _():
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


# ------------------------------------------------------------------ Advanced

@T.q(A, "Reconciliation", """
Reconcile every account: `opening_balance + Closed credits - Closed debits - Closed fees` must equal
`current_balance`. Use `Decimal` (convert floats through `str`) so cents add up exactly. Print the accounts checked,
the number that differ and the number of accounts with no transactions at all (their balance must equal the
opening balance).""")
def _():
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


@T.q(A, "Running totals", """
Rebuild each account's running balance through the year with `itertools.accumulate`, starting from
`opening_balance` and applying Closed transactions in `posted_at` order. Print the five accounts whose balance went
lowest (account number, opening, lowest, closing) and confirm every closing balance equals `current_balance`.""")
def _():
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


@T.q(A, "Loan payments", """
Collections watch loans that are delinquent (Late or Missed) two months **in a row**. Sort each loan's instalments by
`due_date`, compare neighbours with `itertools.pairwise`, and print every back-to-back pair (loan reference, both
due dates and statuses).""")
def _():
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


@T.q(A, "Loan payments", """
Arrears = amount due minus amount paid. Per loan, sum the arrears and count the Missed instalments; print the five
loans with the highest arrears with the borrower's name.""")
def _():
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


@T.q(A, "Functions and tests", """
Write `monthly_payment(principal, annual_rate, months)` for the standard amortised payment
`P * r / (1 - (1 + r) ** -n)` with `r = annual_rate / 1200` (handle a 0% rate: `P / n`). Check it against
`monthly_payment` in LOAN_TERMS (within one dollar) for every loan, and test the 0% case.""")
def _():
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


@T.q(A, "Card transactions", """
Credit utilization: for each credit card and month, approved spend / credit limit. Print the five highest
utilizations (masked number, month, spend, limit, percent with 1 decimal).""")
def _():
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


@T.q(A, "Avoiding fan-out", """
Build a per-customer exposure dict: deposits (sum of `current_balance` of their accounts), loan principal, cards and
approved card spend, each counted from its own table. Print the five customers with the most principal. Then show
the wrong total principal you get by adding the principal once per (loan, card) pair, as a join of LOANS and CARDS
on the customer would.""",
      note="A customer with two loans and three cards appears six times after joining both tables, so every loan is "
           "counted three times. Aggregate each table to the customer first.")
def _():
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


@T.q(A, "Recursion", """
Write a recursive function `chain(employee_id)` that returns the list of names from an employee up to the top of
their management chain. Print the chain of three employees, then the maximum chain depth per job title.""")
def _():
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


@T.q(A, "Nested JSON", """
Write `customer_360(customer_id)` returning a nested dict: name, KYC status and risk rating, latest credit score,
home address, accounts (number, product, role, balance), loans (reference, principal, status counts of payments) and
cards (type, status, approved spend). Print it for customer 1 with `json.dumps(..., indent=2)`.""")
def _():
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


@T.q(A, "Data validation", """
Write a small data-quality framework: `{rule name: function returning the offending keys}` and a runner that prints
each rule, its count and up to three examples. Cover: one primary address per customer; ownership sums to 100; the
Primary holder is the account's customer; loans use the borrower's own account; card holders hold the card's account;
declined card transactions are never fraud-flagged; `customer_since` = earliest account `opened_date`; terminated
employees have a termination date.""")
def _():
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


@T.q(A, "Dataclasses", """
Turn LOANS + LOAN_TERMS + LOAN_COLLATERAL into frozen, slotted `Loan` dataclasses with `Decimal` money, `date`
origination, an optional `appraised_value`, and an `ltv` property (None when there is no collateral). Print the five
highest-LTV loans and the number without collateral.""")
def _():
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


@T.q(A, "Ranking with ties", """
Fraud rate per merchant category (flagged / approved transactions). Rank the categories with **dense ranking** (equal
rates share a rank) and print rank, category, approved, flagged and the rate (2 decimals).""")
def _():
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


@T.q(A, "Reconciliation", """
Open and Pending transactions are not posted yet. For each account that has any, print the current balance, the
pending credits, the pending debits and fees, and the projected balance. Show the five lowest projected balances.""")
def _():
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


@T.q(A, "Status history", """
Hours from a transaction's first status row to its Closed row (its posting). Per transaction label (credit, debit,
fee), print the count, average and slowest hours (1 decimal).""")
def _():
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


@T.q(A, "Sets", """
Use set operations to answer three questions at once: which customers have a loan but no card, which have a credit
card but a latest credit score under 620, and which joint holders also own an account of their own (Primary somewhere)?
Print the counts and up to three names each.""")
def _():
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


# ------------------------------------------------------------------ Expert

@T.q(E, "Reporting layer: a customer 360 table", """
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
```""")
def _():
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


@T.q(E, "Credit risk: delinquency by score band", """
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
```""")
def _():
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


@T.q(E, "Collateral coverage report", """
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
```""")
def _():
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


@T.q(E, "Fraud case report", """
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
```""")
def _():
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


@T.q(E, "Event replay: balance as of any moment", """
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
```""")
def _():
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
