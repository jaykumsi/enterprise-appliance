from full_python_bank import Topic, B, I, A, E  # noqa: F401

T = Topic("FULL", "59 · Full Source System (all 18 tables)",
          "These questions use the whole Permian Ridge Energy source system: origin sites with their details and "
          "storage capacity, carriers with their vehicles and drivers, the vehicle and driver of every shipment, "
          "products with specs and quarterly list prices, shipment lines, where each shipment was delivered, "
          "customers with their invoices and payments, the inventory snapshot of 1 January 2025, safety incidents "
          "and the shipment status history, about 3,400 rows. You join tables through dict indexes, parse dates, "
          "reconcile money and build report-ready outputs. Use only the standard library.\n\n"
          "Rules the data follows (the questions rely on them):\n\n"
          "- `shipment_type` A = contract delivery, B = spot delivery, C = terminal transfer. Transfers are "
          "delivered to another site (`destination_site_id`), contract and spot shipments to a customer.\n"
          "- `shipment_value` is the sum of the lines (`quantity * price_per_unit`) and `unit_count` the sum of "
          "quantities (containers). Only Closed shipments are delivered.\n"
          "- Each shipment gets the smallest vehicle of its carrier that holds its containers, and a driver of the "
          "same carrier.\n"
          "- List prices change quarterly (`effective_date` 2024-01-01, 04-01, 07-01, 10-01); a line is compared "
          "with the list price **in effect on the ship date**. `PRODUCTS.price_per_unit` is today's price.\n"
          "- Invoices are raised on delivery for customer shipments: `invoice_amount` = `shipment_value`, "
          "`due_date` = `invoice_date` + the customer's `payment_terms_days`. Paid: payments sum to the amount; "
          "PartiallyPaid: less; Unpaid: none.")


# ------------------------------------------------------------------ Beginner

@T.q(B, "Exploring the tables", """
Import the module and print every table name with its row count, largest first, and the total. Use
`vars(permian_full)` and keep only the upper-case names that hold a list.""")
def _():
    import permian_full
    tables = {n: rows for n, rows in vars(permian_full).items() if n.isupper() and isinstance(rows, list)}
    for name, rows in sorted(tables.items(), key=lambda kv: -len(kv[1])):
        print(f"{name:24} {len(rows):>5}")
    print("total", sum(len(r) for r in tables.values()))


@T.q(B, "Lookups by key", """
Build `product_by_code` from PRODUCTS and `spec` from PRODUCT_SPECS (product_id -> row). Print the name, product line,
grade, pack size and current price of `LUBE-00001`, `LUBE-00025` and `LUBE-00050`.""")
def _():
    from permian_full import PRODUCT_SPECS, PRODUCTS
    product_by_code = {p["product_code"]: p for p in PRODUCTS}
    spec = {s["product_id"]: s for s in PRODUCT_SPECS}
    for code in ("LUBE-00001", "LUBE-00025", "LUBE-00050"):
        p = product_by_code[code]
        s = spec[p["product_id"]]
        print(code, p["product_name"], "|", s["product_line"], s["grade"], s["pack_size_litres"], "L |",
              p["price_per_unit"])


@T.q(B, "Counting", """
Count SHIPMENTS per `status` with `collections.Counter`, then per (`status`, `shipment_type`) pair.""")
def _():
    from collections import Counter
    from permian_full import SHIPMENTS
    print(Counter(s["status"] for s in SHIPMENTS).most_common())
    for (status, kind), n in sorted(Counter((s["status"], s["shipment_type"]) for s in SHIPMENTS).items()):
        print(status, kind, n)


@T.q(B, "Code lookups", """
Translate `shipment_type` with `TYPE = {"A": "Contract", "B": "Spot", "C": "Transfer"}` and print, per type name,
the shipments, containers and value.""")
def _():
    from collections import defaultdict
    from permian_full import SHIPMENTS
    TYPE = {"A": "Contract", "B": "Spot", "C": "Transfer"}
    tot = defaultdict(lambda: [0, 0, 0.0])
    for s in SHIPMENTS:
        t = tot[TYPE[s["shipment_type"]]]
        t[0] += 1
        t[1] += s["unit_count"]
        t[2] += s["shipment_value"]
    for name, (n, units, value) in tot.items():
        print(f"{name:9} {n:>4} {units:>6} {value:>13,.2f}")


@T.q(B, "Dates", """
Count the shipments per month of `ship_date` and print each month as `Jan 2024`, ... with `datetime.strptime` and
`strftime("%b %Y")`, in calendar order.""")
def _():
    from collections import Counter
    from datetime import datetime
    from permian_full import SHIPMENTS
    months = Counter(s["ship_date"][:7] for s in SHIPMENTS)
    for m in sorted(months):
        print(datetime.strptime(m, "%Y-%m").strftime("%b %Y"), months[m])


@T.q(B, "One-to-one joins", """
SITE_DETAILS has one row per site. Join it to SITES with a dict and print, per (`region`, `site_type`), the sites and
total storage capacity.""")
def _():
    from collections import defaultdict
    from permian_full import SITE_DETAILS, SITES
    detail = {d["site_id"]: d for d in SITE_DETAILS}
    sites, capacity = defaultdict(int), defaultdict(int)
    for s in SITES:
        key = (s["region"], detail[s["site_id"]]["site_type"])
        sites[key] += 1
        capacity[key] += detail[s["site_id"]]["storage_capacity_containers"]
    for key in sorted(sites):
        print(*key, sites[key], capacity[key])


@T.q(B, "Grouping", """
Per `vehicle_type` in VEHICLES: vehicles, capacity and the average `model_year` (one decimal). Then check that every
carrier has exactly one vehicle of each type.""")
def _():
    from collections import Counter, defaultdict
    from permian_full import VEHICLES
    years = defaultdict(list)
    for v in VEHICLES:
        years[(v["vehicle_type"], v["capacity_containers"])].append(v["model_year"])
    for (kind, cap), ys in sorted(years.items(), key=lambda kv: kv[0][1]):
        print(f"{kind:16} {len(ys)} cap {cap:>3} avg year {sum(ys) / len(ys):.1f}")
    fleets = Counter((v["carrier_id"], v["vehicle_type"]) for v in VEHICLES)
    print("one of each type per carrier:", set(fleets.values()) == {1} and len(fleets) == len(VEHICLES))


@T.q(B, "Booleans", """
For DRIVERS, print per `license_class` the drivers and the share with `hazmat_endorsed` in percent (one decimal).
`sum()` over booleans counts the True values.""")
def _():
    from collections import defaultdict
    from permian_full import DRIVERS
    by_class = defaultdict(list)
    for d in DRIVERS:
        by_class[d["license_class"]].append(d["hazmat_endorsed"])
    for cls, flags in sorted(by_class.items()):
        print(f"{cls} {len(flags)} drivers, hazmat {100 * sum(flags) / len(flags):.1f}%")


@T.q(B, "Text output", """
Print a bar chart of SAFETY_INCIDENTS per `category`: the category, the count, the lost work days and one `*` per
incident, most incidents first.""")
def _():
    from collections import Counter, defaultdict
    from permian_full import SAFETY_INCIDENTS
    counts = Counter(i["category"] for i in SAFETY_INCIDENTS)
    lost = defaultdict(int)
    for i in SAFETY_INCIDENTS:
        lost[i["category"]] += i["lost_work_days"]
    for cat, n in counts.most_common():
        print(f"{cat:10} {n:>2} lost {lost[cat]:>2}  {'*' * n}")


@T.q(B, "Money", """
Per `invoice_status` in INVOICES: invoices and amount, then the total invoiced. Round only when printing.""")
def _():
    from collections import defaultdict
    from permian_full import INVOICES
    n, amount = defaultdict(int), defaultdict(float)
    for i in INVOICES:
        n[i["invoice_status"]] += 1
        amount[i["invoice_status"]] += i["invoice_amount"]
    for s in sorted(amount, key=amount.get, reverse=True):
        print(f"{s:14} {n[s]:>4} {amount[s]:>14,.2f}")
    print(f"{'total':14} {len(INVOICES):>4} {sum(amount.values()):>14,.2f}")


@T.q(B, "Min and max", """
Per `payment_method` in INVOICE_PAYMENTS: payments, total, smallest and largest payment.""")
def _():
    from collections import defaultdict
    from permian_full import INVOICE_PAYMENTS
    amounts = defaultdict(list)
    for p in INVOICE_PAYMENTS:
        amounts[p["payment_method"]].append(p["amount"])
    for m, a in sorted(amounts.items()):
        print(f"{m:6} {len(a):>3} {sum(a):>13,.2f} min {min(a):>10,.2f} max {max(a):>10,.2f}")


@T.q(B, "Strings", """
`invoice_number` looks like `INV-2024-00001` and `shipment_reference` like `OIL-20240101-00001`. Check that the
invoice number's sequence equals `invoice_id` and that the reference's date part equals `ship_date`. Print the rows
checked and the mismatches of each.""")
def _():
    from permian_full import INVOICES, SHIPMENTS
    bad_inv = sum(int(i["invoice_number"].rsplit("-", 1)[1]) != i["invoice_id"] for i in INVOICES)
    bad_ref = sum(s["shipment_reference"].split("-")[1] != s["ship_date"].replace("-", "") for s in SHIPMENTS)
    print("invoices", len(INVOICES), "mismatches", bad_inv)
    print("shipments", len(SHIPMENTS), "mismatches", bad_ref)


@T.q(B, "Filtering", """
List the CARRIERS whose `active` flag is False, with their code, and count their vehicles and drivers.""")
def _():
    from collections import Counter
    from permian_full import CARRIERS, DRIVERS, VEHICLES
    vehicles = Counter(v["carrier_id"] for v in VEHICLES)
    drivers = Counter(d["carrier_id"] for d in DRIVERS)
    for c in CARRIERS:
        if not c["active"]:
            print(c["carrier_code"], c["carrier_name"], vehicles[c["carrier_id"]], "vehicles",
                  drivers[c["carrier_id"]], "drivers")


@T.q(B, "Sets", """
From PRODUCT_SPECS: per `product_line`, the set of grades and the set of pack sizes (sorted).""")
def _():
    from collections import defaultdict
    from permian_full import PRODUCT_SPECS
    grades, packs = defaultdict(set), defaultdict(set)
    for s in PRODUCT_SPECS:
        grades[s["product_line"]].add(s["grade"])
        packs[s["product_line"]].add(s["pack_size_litres"])
    for line in sorted(grades):
        print(f"{line:18} {sorted(grades[line])} {sorted(packs[line])}")


@T.q(B, "Summing by key", """
From SITE_INVENTORY (snapshot of 2025-01-01): containers on hand per site; print the five sites with the most, with
their names, and the grand total.""")
def _():
    from collections import Counter
    from permian_full import SITE_INVENTORY, SITES
    on_hand = Counter()
    for r in SITE_INVENTORY:
        on_hand[r["site_id"]] += r["quantity_containers"]
    name = {s["site_id"]: s["site_name"] for s in SITES}
    for sid, n in on_hand.most_common(5):
        print(f"{name[sid]:36} {n:>5,}")
    print("total", f"{sum(on_hand.values()):,}")


# ------------------------------------------------------------------ Intermediate

@T.q(I, "Reconciling headers and lines", """
Check that every shipment's `shipment_value` equals the sum of its lines (to the cent) and `unit_count` the sum of
quantities. Print the shipments checked and the mismatches of each kind.""")
def _():
    from collections import defaultdict
    from permian_full import SHIPMENT_ITEMS, SHIPMENTS
    value, units = defaultdict(float), defaultdict(int)
    for i in SHIPMENT_ITEMS:
        value[i["shipment_id"]] += i["quantity"] * i["price_per_unit"]
        units[i["shipment_id"]] += i["quantity"]
    bad_value = sum(abs(s["shipment_value"] - value[s["shipment_id"]]) >= 0.005 for s in SHIPMENTS)
    bad_units = sum(s["unit_count"] != units[s["shipment_id"]] for s in SHIPMENTS)
    print("checked", len(SHIPMENTS), "value mismatches", bad_value, "unit mismatches", bad_units)


@T.q(I, "Joining through indexes", """
Per `product_line`: containers shipped, litres (`quantity * pack_size_litres`) and value, most litres first.""")
def _():
    from collections import defaultdict
    from permian_full import PRODUCT_SPECS, SHIPMENT_ITEMS
    spec = {s["product_id"]: s for s in PRODUCT_SPECS}
    tot = defaultdict(lambda: [0, 0.0, 0.0])
    for i in SHIPMENT_ITEMS:
        s = spec[i["product_id"]]
        t = tot[s["product_line"]]
        t[0] += i["quantity"]
        t[1] += i["quantity"] * s["pack_size_litres"]
        t[2] += i["quantity"] * i["price_per_unit"]
    for line, (c, l, v) in sorted(tot.items(), key=lambda kv: -kv[1][1]):
        print(f"{line:18} {c:>5} {l:>9,.0f} L {v:>12,.2f}")


@T.q(I, "Set differences", """
Which carriers carried nothing in 2024? Use a set difference between all carrier ids and those in SHIPMENTS, and
print each with its `active` flag.""")
def _():
    from permian_full import CARRIERS, SHIPMENTS
    used = {s["carrier_id"] for s in SHIPMENTS}
    idle = {c["carrier_id"] for c in CARRIERS} - used
    for c in CARRIERS:
        if c["carrier_id"] in idle:
            print(c["carrier_code"], c["carrier_name"], "active" if c["active"] else "inactive")


@T.q(I, "Business rules", """
Check SHIPMENT_DELIVERIES against the rules: transfers (C) go to a site, contract and spot shipments to a customer;
exactly one of `customer_id` and `destination_site_id` is set; only Closed shipments have `delivered_at`. Print the
deliveries checked and the breaks of each rule.""")
def _():
    from permian_full import SHIPMENT_DELIVERIES, SHIPMENTS
    shipment = {s["shipment_id"]: s for s in SHIPMENTS}
    breaks = {"wrong destination": 0, "not exactly one": 0, "delivered but not Closed": 0, "Closed not delivered": 0}
    for d in SHIPMENT_DELIVERIES:
        s = shipment[d["shipment_id"]]
        to_site = d["destination_site_id"] is not None
        breaks["wrong destination"] += to_site != (s["shipment_type"] == "C")
        breaks["not exactly one"] += (d["customer_id"] is None) == (d["destination_site_id"] is None)
        breaks["delivered but not Closed"] += d["delivered_at"] is not None and s["status"] != "Closed"
        breaks["Closed not delivered"] += d["delivered_at"] is None and s["status"] == "Closed"
    print("checked", len(SHIPMENT_DELIVERIES), breaks)


@T.q(I, "Datetimes", """
For delivered shipments, compute per type the average, shortest and longest hours from `dispatched_at` to
`delivered_at` with `datetime.fromisoformat`.""")
def _():
    from collections import defaultdict
    from datetime import datetime
    from permian_full import SHIPMENT_DELIVERIES, SHIPMENTS
    TYPE = {"A": "Contract", "B": "Spot", "C": "Transfer"}
    dispatched = {s["shipment_id"]: (s["shipment_type"], datetime.fromisoformat(s["dispatched_at"])) for s in SHIPMENTS}
    hours = defaultdict(list)
    for d in SHIPMENT_DELIVERIES:
        if d["delivered_at"]:
            kind, start = dispatched[d["shipment_id"]]
            hours[TYPE[kind]].append((datetime.fromisoformat(d["delivered_at"]) - start).total_seconds() / 3600)
    for kind, h in hours.items():
        print(f"{kind:9} n={len(h):>3} avg {sum(h) / len(h):5.1f} h  min {min(h):5.1f}  max {max(h):5.1f}")


@T.q(I, "Top N", """
The five customers with the highest invoiced amount: name, industry, credit limit, invoices and amount.""")
def _():
    from collections import defaultdict
    from permian_full import CUSTOMERS, INVOICES
    amount, n = defaultdict(float), defaultdict(int)
    for i in INVOICES:
        amount[i["customer_id"]] += i["invoice_amount"]
        n[i["customer_id"]] += 1
    customer = {c["customer_id"]: c for c in CUSTOMERS}
    for cid in sorted(amount, key=amount.get, reverse=True)[:5]:
        c = customer[cid]
        print(f"{c['customer_name']:38} {c['industry']:14} {c['credit_limit']:>9,.0f} {n[cid]} {amount[cid]:>11,.2f}")


@T.q(I, "Aggregate before you join", """
Per `invoice_status`: invoices, invoiced, paid (sum INVOICE_PAYMENTS per invoice **first**) and the open balance.""")
def _():
    from collections import defaultdict
    from permian_full import INVOICE_PAYMENTS, INVOICES
    paid = defaultdict(float)
    for p in INVOICE_PAYMENTS:
        paid[p["invoice_id"]] += p["amount"]
    tot = defaultdict(lambda: [0, 0.0, 0.0])
    for i in INVOICES:
        t = tot[i["invoice_status"]]
        t[0] += 1
        t[1] += i["invoice_amount"]
        t[2] += paid[i["invoice_id"]]
    for s, (n, inv, p) in tot.items():
        print(f"{s:14} {n:>4} invoiced {inv:>13,.2f} paid {p:>13,.2f} open {inv - p:>11,.2f}")


@T.q(I, "Ratios", """
Join SHIPMENT_ASSIGNMENTS to VEHICLES and SHIPMENTS. Per `vehicle_type`: shipments, average containers and average
fill rate (`unit_count / capacity_containers`) in percent.""")
def _():
    from collections import defaultdict
    from permian_full import SHIPMENT_ASSIGNMENTS, SHIPMENTS, VEHICLES
    vehicle = {v["vehicle_id"]: v for v in VEHICLES}
    units = {s["shipment_id"]: s["unit_count"] for s in SHIPMENTS}
    rows = defaultdict(list)
    for a in SHIPMENT_ASSIGNMENTS:
        v = vehicle[a["vehicle_id"]]
        rows[v["vehicle_type"]].append((units[a["shipment_id"]], v["capacity_containers"]))
    for kind, r in sorted(rows.items()):
        print(f"{kind:10} {len(r):>3} avg {sum(u for u, _ in r) / len(r):5.1f} containers, "
              f"fill {sum(100 * u / c for u, c in r) / len(r):.1f}%")


@T.q(I, "Formatting names", """
The five drivers with the most shipments: `First Last`, carrier, licence class and shipments. Break ties by name.""")
def _():
    from collections import Counter
    from permian_full import CARRIERS, DRIVERS, SHIPMENT_ASSIGNMENTS
    trips = Counter(a["driver_id"] for a in SHIPMENT_ASSIGNMENTS)
    driver = {d["driver_id"]: d for d in DRIVERS}
    carrier = {c["carrier_id"]: c["carrier_name"] for c in CARRIERS}

    def full_name(d):
        return f"{d['first_name']} {d['last_name']}"

    for did in sorted(trips, key=lambda k: (-trips[k], full_name(driver[k])))[:5]:
        d = driver[did]
        print(f"{full_name(d):18} {carrier[d['carrier_id']]:32} {d['license_class']} {trips[did]}")


@T.q(I, "Including zeros", """
Per `site_type`: sites, sites with incidents, incidents, lost days and incidents per site. Start from SITE_DETAILS so
sites without incidents still count.""")
def _():
    from collections import Counter, defaultdict
    from permian_full import SAFETY_INCIDENTS, SITE_DETAILS
    incidents = Counter(i["site_id"] for i in SAFETY_INCIDENTS)
    lost = defaultdict(int)
    for i in SAFETY_INCIDENTS:
        lost[i["site_id"]] += i["lost_work_days"]
    by_type = defaultdict(list)
    for d in SITE_DETAILS:
        by_type[d["site_type"]].append(d["site_id"])
    for kind, ids in sorted(by_type.items()):
        n = sum(incidents[s] for s in ids)
        print(f"{kind:9} sites {len(ids)} with incidents {sum(incidents[s] > 0 for s in ids)} incidents {n} "
              f"lost {sum(lost[s] for s in ids)} per site {n / len(ids):.2f}")


@T.q(I, "Status history", """
Pivot SHIPMENT_STATUS_HISTORY into `{shipment_id: {status: changed_at}}` and, for Closed shipments, print per type the
average hours Pending → Open and Open → Closed.""")
def _():
    from collections import defaultdict
    from datetime import datetime
    from permian_full import SHIPMENT_STATUS_HISTORY, SHIPMENTS
    when = defaultdict(dict)
    for h in SHIPMENT_STATUS_HISTORY:
        when[h["shipment_id"]][h["to_status"]] = datetime.fromisoformat(h["changed_at"])
    pending, open_ = defaultdict(list), defaultdict(list)
    for s in SHIPMENTS:
        w = when[s["shipment_id"]]
        if "Closed" in w:
            pending[s["shipment_type"]].append((w["Open"] - w["Pending"]).total_seconds() / 3600)
            open_[s["shipment_type"]].append((w["Closed"] - w["Open"]).total_seconds() / 3600)
    for kind in sorted(pending):
        print(f"{kind} n={len(pending[kind]):>3} pending {sum(pending[kind]) / len(pending[kind]):.1f} h  "
              f"open {sum(open_[kind]) / len(open_[kind]):.1f} h")


@T.q(I, "Counting pairs", """
For terminal transfers, count the flows per (origin region, destination region) with a Counter keyed by tuples and
print them, most frequent first, with the containers moved.""")
def _():
    from collections import Counter
    from permian_full import SHIPMENT_DELIVERIES, SHIPMENTS, SITES
    region = {s["site_id"]: s["region"] for s in SITES}
    dest = {d["shipment_id"]: d["destination_site_id"] for d in SHIPMENT_DELIVERIES}
    flows, containers = Counter(), Counter()
    for s in SHIPMENTS:
        if s["shipment_type"] == "C":
            key = (region[s["site_id"]], region[dest[s["shipment_id"]]])
            flows[key] += 1
            containers[key] += s["unit_count"]
    for (a, b), n in sorted(flows.items(), key=lambda kv: (-kv[1], kv[0])):
        print(f"{a:5} -> {b:5} {n:>2} transfers {containers[(a, b)]:>4} containers")


@T.q(I, "Comparing periods", """
Per `product_line`: the average list price on 2024-01-01 and on 2024-10-01 from PRODUCT_PRICE_HISTORY and the change
in percent (one decimal).""")
def _():
    from collections import defaultdict
    from permian_full import PRODUCT_PRICE_HISTORY, PRODUCT_SPECS
    line = {s["product_id"]: s["product_line"] for s in PRODUCT_SPECS}
    prices = defaultdict(lambda: defaultdict(list))
    for h in PRODUCT_PRICE_HISTORY:
        prices[line[h["product_id"]]][h["effective_date"]].append(h["list_price_per_unit"])
    for name in sorted(prices):
        jan = sum(prices[name]["2024-01-01"]) / len(prices[name]["2024-01-01"])
        oct_ = sum(prices[name]["2024-10-01"]) / len(prices[name]["2024-10-01"])
        print(f"{name:18} {jan:8.2f} -> {oct_:8.2f} {100 * (oct_ - jan) / jan:+.1f}%")


@T.q(I, "Capacity checks", """
Compare each site's containers on hand (SITE_INVENTORY) with its `storage_capacity_containers`. Print the sites over
capacity with their fill in percent, fullest first, and how many there are.""")
def _():
    from collections import Counter
    from permian_full import SITE_DETAILS, SITE_INVENTORY, SITES
    on_hand = Counter()
    for r in SITE_INVENTORY:
        on_hand[r["site_id"]] += r["quantity_containers"]
    name = {s["site_id"]: s["site_name"] for s in SITES}
    over = [(100 * on_hand[d["site_id"]] / d["storage_capacity_containers"], d) for d in SITE_DETAILS
            if on_hand[d["site_id"]] > d["storage_capacity_containers"]]
    for fill, d in sorted(over, key=lambda x: -x[0])[:5]:
        print(f"{name[d['site_id']]:36} {on_hand[d['site_id']]:>5} / {d['storage_capacity_containers']:>5} {fill:.1f}%")
    print("sites over capacity:", len(over))


@T.q(I, "CSV files", """
Write the Open shipments to `open_shipments.csv` (`reference`, `site`, `carrier`, `value`, `days_open` as of
2025-01-01) with `csv.writer`, then read it back and print the number of rows and the oldest one.""")
def _():
    import csv
    from datetime import date
    from permian_full import CARRIERS, SHIPMENTS, SITES
    site = {s["site_id"]: s["site_name"] for s in SITES}
    carrier = {c["carrier_id"]: c["carrier_name"] for c in CARRIERS}
    with open("open_shipments.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["reference", "site", "carrier", "value", "days_open"])
        for s in SHIPMENTS:
            if s["status"] == "Open":
                days = (date(2025, 1, 1) - date.fromisoformat(s["dispatched_at"][:10])).days
                w.writerow([s["shipment_reference"], site[s["site_id"]], carrier[s["carrier_id"]],
                            s["shipment_value"], days])
    with open("open_shipments.csv", newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    oldest = max(rows, key=lambda r: int(r["days_open"]))
    print(len(rows), "open shipments; oldest:", oldest)


# ------------------------------------------------------------------ Advanced

@T.q(A, "As-of lookups with bisect", """
Price realization: compare each line's `price_per_unit` with the list price **in effect on the ship date**. Build per
product a sorted list of effective dates and prices, find the right one with `bisect.bisect_right`, and print per
product line the lines at, below and above list and the average deviation in percent.""",
      note="bisect_right(dates, ship_date) - 1 is the index of the last effective date on or before the ship date; "
           "ISO date strings sort like dates, so no parsing is needed.")
def _():
    from bisect import bisect_right
    from collections import defaultdict
    from permian_full import PRODUCT_PRICE_HISTORY, PRODUCT_SPECS, SHIPMENT_ITEMS, SHIPMENTS
    history = defaultdict(list)
    for h in sorted(PRODUCT_PRICE_HISTORY, key=lambda h: h["effective_date"]):
        history[h["product_id"]].append((h["effective_date"], h["list_price_per_unit"]))

    def list_price(product_id, day):
        rows = history[product_id]
        k = bisect_right([d for d, _ in rows], day) - 1
        return rows[k][1]

    ship_date = {s["shipment_id"]: s["ship_date"] for s in SHIPMENTS}
    line = {s["product_id"]: s["product_line"] for s in PRODUCT_SPECS}
    stats = defaultdict(lambda: {"at": 0, "below": 0, "above": 0, "dev": []})
    for i in SHIPMENT_ITEMS:
        lp = list_price(i["product_id"], ship_date[i["shipment_id"]])
        s = stats[line[i["product_id"]]]
        s["at" if i["price_per_unit"] == lp else "below" if i["price_per_unit"] < lp else "above"] += 1
        s["dev"].append(100 * (i["price_per_unit"] - lp) / lp)
    for name, s in sorted(stats.items()):
        print(f"{name:18} at {s['at']:>2} below {s['below']:>2} above {s['above']:>2} "
              f"avg {sum(s['dev']) / len(s['dev']):+.2f}%")


@T.q(A, "Functions and tests", """
Write `smallest_vehicle(fleet, containers)` that returns the smallest vehicle of a fleet able to hold the containers
(None if none can). Test it with asserts, then audit SHIPMENT_ASSIGNMENTS: the vehicle and driver belong to the
shipment's carrier and the vehicle is the one `smallest_vehicle` picks. Print the assignments checked and the breaks.""")
def _():
    from collections import defaultdict
    from permian_full import DRIVERS, SHIPMENT_ASSIGNMENTS, SHIPMENTS, VEHICLES

    def smallest_vehicle(fleet, containers):
        fits = [v for v in fleet if v["capacity_containers"] >= containers]
        return min(fits, key=lambda v: v["capacity_containers"]) if fits else None

    fleet_test = [{"id": 1, "capacity_containers": 60}, {"id": 2, "capacity_containers": 120}]
    assert smallest_vehicle(fleet_test, 60)["id"] == 1 and smallest_vehicle(fleet_test, 61)["id"] == 2
    assert smallest_vehicle(fleet_test, 121) is None

    fleets = defaultdict(list)
    for v in VEHICLES:
        fleets[v["carrier_id"]].append(v)
    vehicle = {v["vehicle_id"]: v for v in VEHICLES}
    driver_carrier = {d["driver_id"]: d["carrier_id"] for d in DRIVERS}
    shipment = {s["shipment_id"]: s for s in SHIPMENTS}
    breaks = defaultdict(int)
    for a in SHIPMENT_ASSIGNMENTS:
        s, v = shipment[a["shipment_id"]], vehicle[a["vehicle_id"]]
        breaks["vehicle other carrier"] += v["carrier_id"] != s["carrier_id"]
        breaks["driver other carrier"] += driver_carrier[a["driver_id"]] != s["carrier_id"]
        breaks["not the smallest"] += smallest_vehicle(fleets[s["carrier_id"]], s["unit_count"]) is not v
    print("checked", len(SHIPMENT_ASSIGNMENTS), dict(breaks))


@T.q(A, "Exact money with Decimal", """
Derive each invoice's status from INVOICE_PAYMENTS (Paid when the payments cover the amount, PartiallyPaid when they
cover part, Unpaid when there are none) using `Decimal` sums, and compare with `invoice_status`. Print a table of
stored vs derived status counts.""")
def _():
    from collections import Counter, defaultdict
    from decimal import Decimal
    from permian_full import INVOICE_PAYMENTS, INVOICES
    paid = defaultdict(Decimal)
    for p in INVOICE_PAYMENTS:
        paid[p["invoice_id"]] += Decimal(str(p["amount"]))

    def derived(i):
        if i["invoice_id"] not in paid:
            return "Unpaid"
        return "Paid" if paid[i["invoice_id"]] >= Decimal(str(i["invoice_amount"])) else "PartiallyPaid"

    for (stored, d), n in sorted(Counter((i["invoice_status"], derived(i)) for i in INVOICES).items()):
        print(f"{stored:14} {d:14} {n}")


@T.q(A, "Date arithmetic", """
Audit the due dates (`due_date` = `invoice_date` + the customer's `payment_terms_days`, with `timedelta`), then find,
for Paid invoices, the date of the last payment and print per industry the paid invoices, the late ones and the
average days late.""")
def _():
    from collections import defaultdict
    from datetime import date, timedelta
    from permian_full import CUSTOMERS, INVOICE_PAYMENTS, INVOICES
    customer = {c["customer_id"]: c for c in CUSTOMERS}
    wrong = sum(date.fromisoformat(i["invoice_date"]) + timedelta(days=customer[i["customer_id"]]["payment_terms_days"])
                != date.fromisoformat(i["due_date"]) for i in INVOICES)
    print("wrong due dates:", wrong)
    last = {}
    for p in INVOICE_PAYMENTS:
        last[p["invoice_id"]] = max(last.get(p["invoice_id"], ""), p["payment_date"])
    stats = defaultdict(list)
    for i in INVOICES:
        if i["invoice_status"] == "Paid":
            late = (date.fromisoformat(last[i["invoice_id"]]) - date.fromisoformat(i["due_date"])).days
            stats[customer[i["customer_id"]]["industry"]].append(late)
    for ind, days in sorted(stats.items(), key=lambda kv: -sum(d > 0 for d in kv[1]) / len(kv[1])):
        late = [d for d in days if d > 0]
        print(f"{ind:14} paid {len(days):>2} late {len(late):>2} avg days late {sum(late) / len(late):.1f}")


@T.q(A, "Bucketing with tests", """
Write `aging_bucket(days_past_due)` returning `Not due`, `1-30`, `31-60`, `61-90` or `90+`; test the edges with asserts.
Then print, as of 2024-12-31, the invoices and open balance per bucket in bucket order.""")
def _():
    from collections import defaultdict
    from datetime import date
    from permian_full import INVOICE_PAYMENTS, INVOICES
    ORDER = ["Not due", "1-30", "31-60", "61-90", "90+"]

    def aging_bucket(days):
        if days <= 0:
            return "Not due"
        for limit, name in ((30, "1-30"), (60, "31-60"), (90, "61-90")):
            if days <= limit:
                return name
        return "90+"

    assert [aging_bucket(d) for d in (0, 1, 30, 31, 60, 61, 90, 91)] == \
        ["Not due", "1-30", "1-30", "31-60", "31-60", "61-90", "61-90", "90+"]
    paid = defaultdict(float)
    for p in INVOICE_PAYMENTS:
        paid[p["invoice_id"]] += p["amount"]
    n, balance = defaultdict(int), defaultdict(float)
    for i in INVOICES:
        open_ = round(i["invoice_amount"] - paid[i["invoice_id"]], 2)
        if open_ > 0:
            b = aging_bucket((date(2024, 12, 31) - date.fromisoformat(i["due_date"])).days)
            n[b] += 1
            balance[b] += open_
    for b in ORDER:
        print(f"{b:8} {n[b]:>3} {balance[b]:>12,.2f}")


@T.q(A, "Heaps", """
Credit exposure: per customer, the open balance (invoiced − paid) as a share of `credit_limit`. Print the five highest
utilizations with `heapq.nlargest` and the number of customers with any open balance.""")
def _():
    import heapq
    from collections import defaultdict
    from permian_full import CUSTOMERS, INVOICE_PAYMENTS, INVOICES
    paid = defaultdict(float)
    for p in INVOICE_PAYMENTS:
        paid[p["invoice_id"]] += p["amount"]
    open_ = defaultdict(float)
    for i in INVOICES:
        open_[i["customer_id"]] += i["invoice_amount"] - paid[i["invoice_id"]]
    customer = {c["customer_id"]: c for c in CUSTOMERS}
    exposed = {cid: v for cid, v in open_.items() if round(v, 2) > 0}
    util = {cid: 100 * v / customer[cid]["credit_limit"] for cid, v in exposed.items()}
    for cid in heapq.nlargest(5, util, key=util.get):
        c = customer[cid]
        print(f"{c['customer_name']:38} open {exposed[cid]:>10,.2f} limit {c['credit_limit']:>9,.0f} {util[cid]:5.1f}%")
    print("customers with an open balance:", len(exposed))


@T.q(A, "Running totals", """
Per `site_type`: the value shipped per month and the running total with `itertools.accumulate`.""")
def _():
    from collections import defaultdict
    from itertools import accumulate
    from permian_full import SHIPMENTS, SITE_DETAILS
    kind = {d["site_id"]: d["site_type"] for d in SITE_DETAILS}
    value = defaultdict(lambda: defaultdict(float))
    for s in SHIPMENTS:
        value[kind[s["site_id"]]][s["ship_date"][:7]] += s["shipment_value"]
    for k in sorted(value):
        months = sorted(value[k])
        running = list(accumulate(value[k][m] for m in months))
        print(k, ", ".join(f"{m[5:]}:{r / 1000:,.0f}k" for m, r in zip(months, running)))


@T.q(A, "Pairs in sequence", """
For each customer with two or more deliveries, sort the delivery dates and use `itertools.pairwise` to get the days
between consecutive deliveries. Print per industry the customers, the average gap and the longest gap.""")
def _():
    from collections import defaultdict
    from datetime import date
    from itertools import pairwise
    from permian_full import CUSTOMERS, SHIPMENT_DELIVERIES
    days = defaultdict(list)
    for d in SHIPMENT_DELIVERIES:
        if d["customer_id"] and d["delivered_at"]:
            days[d["customer_id"]].append(date.fromisoformat(d["delivered_at"][:10]))
    industry = {c["customer_id"]: c["industry"] for c in CUSTOMERS}
    gaps, customers = defaultdict(list), defaultdict(set)
    for cid, ds in days.items():
        for a, b in pairwise(sorted(ds)):
            gaps[industry[cid]].append((b - a).days)
            customers[industry[cid]].add(cid)
    for ind in sorted(gaps, key=lambda k: sum(gaps[k]) / len(gaps[k])):
        g = gaps[ind]
        print(f"{ind:14} customers {len(customers[ind]):>2} avg gap {sum(g) / len(g):5.1f} longest {max(g)}")


@T.q(A, "Avoiding fan-out", """
Incident rate per region = incidents per 100 shipments. First compute it the wrong way: loop over the shipments and,
for each one, add the incidents of its site (as a join would). Then the right way, counting each side separately.
Print both, per region.""")
def _():
    from collections import Counter
    from permian_full import SAFETY_INCIDENTS, SHIPMENTS, SITES
    region = {s["site_id"]: s["region"] for s in SITES}
    site_incidents = Counter(i["site_id"] for i in SAFETY_INCIDENTS)
    shipments = Counter(region[s["site_id"]] for s in SHIPMENTS)
    wrong = Counter()
    for s in SHIPMENTS:
        wrong[region[s["site_id"]]] += site_incidents[s["site_id"]]
    right = Counter(region[i["site_id"]] for i in SAFETY_INCIDENTS)
    for r in sorted(shipments):
        print(f"{r:5} shipments {shipments[r]:>3} incidents joined {wrong[r]:>3} vs real {right[r]:>2} -> "
              f"{100 * right[r] / shipments[r]:.2f} per 100")


@T.q(A, "Dataclasses", """
Define `@dataclass Invoice` with `invoice_number`, `customer`, `amount`, `due` (a date) and a `payments` list, and the
properties `paid`, `open_balance` and `days_overdue(as_of)`. Build them from INVOICES and INVOICE_PAYMENTS and print
the five invoices with the largest open balance as of 2024-12-31.""")
def _():
    from dataclasses import dataclass, field
    from datetime import date
    from permian_full import CUSTOMERS, INVOICE_PAYMENTS, INVOICES

    @dataclass
    class Invoice:
        invoice_number: str
        customer: str
        amount: float
        due: date
        payments: list = field(default_factory=list)

        @property
        def paid(self):
            return round(sum(self.payments), 2)

        @property
        def open_balance(self):
            return round(self.amount - self.paid, 2)

        def days_overdue(self, as_of):
            return max(0, (as_of - self.due).days) if self.open_balance > 0 else 0

    name = {c["customer_id"]: c["customer_name"] for c in CUSTOMERS}
    invoices = {i["invoice_id"]: Invoice(i["invoice_number"], name[i["customer_id"]], i["invoice_amount"],
                                         date.fromisoformat(i["due_date"])) for i in INVOICES}
    for p in INVOICE_PAYMENTS:
        invoices[p["invoice_id"]].payments.append(p["amount"])
    for inv in sorted(invoices.values(), key=lambda i: -i.open_balance)[:5]:
        print(f"{inv.invoice_number} {inv.customer:36} open {inv.open_balance:>10,.2f} "
              f"overdue {inv.days_overdue(date(2024, 12, 31))} days")


@T.q(A, "Generators", """
Write a generator `priced_lines()` that yields each shipment line with its ship date, product line, charged value and
value at the list price in effect (use the as-of lookup from bisect). Sum it per month with a `defaultdict` and print
the realization (charged / list) per month.""")
def _():
    from bisect import bisect_right
    from collections import defaultdict
    from permian_full import PRODUCT_PRICE_HISTORY, PRODUCT_SPECS, SHIPMENT_ITEMS, SHIPMENTS
    dates, prices = defaultdict(list), defaultdict(list)
    for h in sorted(PRODUCT_PRICE_HISTORY, key=lambda h: h["effective_date"]):
        dates[h["product_id"]].append(h["effective_date"])
        prices[h["product_id"]].append(h["list_price_per_unit"])
    ship_date = {s["shipment_id"]: s["ship_date"] for s in SHIPMENTS}
    line = {s["product_id"]: s["product_line"] for s in PRODUCT_SPECS}

    def priced_lines():
        for i in SHIPMENT_ITEMS:
            day, pid = ship_date[i["shipment_id"]], i["product_id"]
            lp = prices[pid][bisect_right(dates[pid], day) - 1]
            yield day, line[pid], i["quantity"] * i["price_per_unit"], i["quantity"] * lp

    charged, at_list = defaultdict(float), defaultdict(float)
    for day, _, c, l in priced_lines():
        charged[day[:7]] += c
        at_list[day[:7]] += l
    for m in sorted(charged):
        print(f"{m} charged {charged[m]:>11,.2f} at list {at_list[m]:>11,.2f} {100 * charged[m] / at_list[m]:6.2f}%")


@T.q(A, "Nested JSON", """
Write `shipment_document(shipment_id)` returning one shipment as a nested dict: reference, type, status, origin site,
carrier, vehicle and driver, `lines` (product name, quantity, price), `delivery` (customer or destination site, time,
condition) and `invoice` (with its payments). Dump the most valuable Closed customer shipment to `shipment.json`,
load it back and check its line values add up to the invoice amount.""")
def _():
    import json
    from collections import defaultdict
    from permian_full import (CARRIERS, CUSTOMERS, DRIVERS, INVOICE_PAYMENTS, INVOICES, PRODUCTS, SHIPMENT_ASSIGNMENTS,
                              SHIPMENT_DELIVERIES, SHIPMENT_ITEMS, SHIPMENTS, SITES, VEHICLES)
    shipment = {s["shipment_id"]: s for s in SHIPMENTS}
    site = {s["site_id"]: s["site_name"] for s in SITES}
    carrier = {c["carrier_id"]: c["carrier_name"] for c in CARRIERS}
    assign = {a["shipment_id"]: a for a in SHIPMENT_ASSIGNMENTS}
    vehicle = {v["vehicle_id"]: v for v in VEHICLES}
    driver = {d["driver_id"]: d for d in DRIVERS}
    product = {p["product_id"]: p["product_name"] for p in PRODUCTS}
    customer = {c["customer_id"]: c["customer_name"] for c in CUSTOMERS}
    lines, pays = defaultdict(list), defaultdict(list)
    for i in SHIPMENT_ITEMS:
        lines[i["shipment_id"]].append(i)
    for p in INVOICE_PAYMENTS:
        pays[p["invoice_id"]].append({"date": p["payment_date"], "amount": p["amount"], "method": p["payment_method"]})
    delivery = {d["shipment_id"]: d for d in SHIPMENT_DELIVERIES}
    invoice = {i["shipment_id"]: i for i in INVOICES}

    def shipment_document(sid):
        s, a, d, inv = shipment[sid], assign[sid], delivery[sid], invoice.get(sid)
        dr = driver[a["driver_id"]]
        return {"reference": s["shipment_reference"], "type": s["shipment_type"], "status": s["status"],
                "origin": site[s["site_id"]], "carrier": carrier[s["carrier_id"]],
                "vehicle": vehicle[a["vehicle_id"]]["plate_number"], "driver": f"{dr['first_name']} {dr['last_name']}",
                "lines": [{"product": product[i["product_id"]], "quantity": i["quantity"],
                           "price": i["price_per_unit"]} for i in lines[sid]],
                "delivery": {"to": customer.get(d["customer_id"]) or site.get(d["destination_site_id"]),
                             "at": d["delivered_at"], "condition": d["delivery_condition"]},
                "invoice": inv and {"number": inv["invoice_number"], "amount": inv["invoice_amount"],
                                    "status": inv["invoice_status"], "payments": pays[inv["invoice_id"]]}}

    best = max((s for s in SHIPMENTS if s["shipment_id"] in invoice), key=lambda s: s["shipment_value"])
    with open("shipment.json", "w", encoding="utf-8") as f:
        json.dump(shipment_document(best["shipment_id"]), f, indent=2)
    with open("shipment.json", encoding="utf-8") as f:
        doc = json.load(f)
    print(doc["reference"], doc["origin"], "->", doc["delivery"]["to"], doc["invoice"]["status"])
    assert abs(sum(l["quantity"] * l["price"] for l in doc["lines"]) - doc["invoice"]["amount"]) < 0.005
    print(json.dumps(doc["lines"]))


@T.q(A, "Data validation", """
Write `validate_shipment(s)` that returns a list of problems for one shipment: value or units not matching the lines,
a Closed shipment with no delivery time, an Open or Pending shipment with one, a status history whose last status is
not the current status, or a customer shipment delivered but not invoiced. Run it on all shipments and print the
problems counted by kind.""")
def _():
    from collections import Counter, defaultdict
    from permian_full import INVOICES, SHIPMENT_DELIVERIES, SHIPMENT_ITEMS, SHIPMENT_STATUS_HISTORY, SHIPMENTS
    value, units = defaultdict(float), defaultdict(int)
    for i in SHIPMENT_ITEMS:
        value[i["shipment_id"]] += i["quantity"] * i["price_per_unit"]
        units[i["shipment_id"]] += i["quantity"]
    delivery = {d["shipment_id"]: d for d in SHIPMENT_DELIVERIES}
    last_status = {}
    for h in sorted(SHIPMENT_STATUS_HISTORY, key=lambda h: h["changed_at"]):
        last_status[h["shipment_id"]] = h["to_status"]
    invoiced = {i["shipment_id"] for i in INVOICES}

    def validate_shipment(s):
        sid, d, problems = s["shipment_id"], delivery[s["shipment_id"]], []
        if abs(value[sid] - s["shipment_value"]) >= 0.005 or units[sid] != s["unit_count"]:
            problems.append("lines do not match")
        if s["status"] == "Closed" and d["delivered_at"] is None:
            problems.append("Closed but not delivered")
        if s["status"] != "Closed" and d["delivered_at"] is not None:
            problems.append("delivered but not Closed")
        if last_status[sid] != s["status"]:
            problems.append("history disagrees")
        if d["delivered_at"] and d["customer_id"] and sid not in invoiced:
            problems.append("not invoiced")
        return problems

    problems = Counter(p for s in SHIPMENTS for p in validate_shipment(s))
    print("shipments checked", len(SHIPMENTS), "problems", dict(problems))


@T.q(A, "Pivot tables", """
Build a pivot as a dict of dicts: origin region (rows) × product line (columns) of value shipped. Print it as an
aligned table with row and column totals.""")
def _():
    from collections import defaultdict
    from permian_full import PRODUCT_SPECS, SHIPMENT_ITEMS, SHIPMENTS, SITES
    region = {s["site_id"]: s["region"] for s in SITES}
    origin = {s["shipment_id"]: region[s["site_id"]] for s in SHIPMENTS}
    line = {s["product_id"]: s["product_line"].split()[0] for s in PRODUCT_SPECS}
    pivot = defaultdict(lambda: defaultdict(float))
    for i in SHIPMENT_ITEMS:
        pivot[origin[i["shipment_id"]]][line[i["product_id"]]] += i["quantity"] * i["price_per_unit"]
    cols = sorted({c for row in pivot.values() for c in row})
    print(f"{'':6}" + "".join(f"{c:>13}" for c in cols) + f"{'Total':>13}")
    for r in sorted(pivot, key=lambda r: -sum(pivot[r].values())):
        print(f"{r:6}" + "".join(f"{pivot[r][c]:>13,.0f}" for c in cols) + f"{sum(pivot[r].values()):>13,.0f}")
    print(f"{'Total':6}" + "".join(f"{sum(pivot[r][c] for r in pivot):>13,.0f}" for c in cols)
          + f"{sum(sum(row.values()) for row in pivot.values()):>13,.0f}")


@T.q(A, "Time zones", """
`dispatched_at` is a naive UTC string and `recorded_at` an aware one. Make `dispatched_at` aware with
`.replace(tzinfo=timezone.utc)`, compute the recording lag in seconds and print the min, max and average lag, and the
shipments whose lag exceeded 60 seconds.""")
def _():
    from datetime import datetime, timezone
    from permian_full import SHIPMENTS
    lags = {}
    for s in SHIPMENTS:
        dispatched = datetime.fromisoformat(s["dispatched_at"]).replace(tzinfo=timezone.utc)
        lags[s["shipment_reference"]] = (datetime.fromisoformat(s["recorded_at"]) - dispatched).total_seconds()
    v = list(lags.values())
    print(f"lag seconds min {min(v):.0f} max {max(v):.0f} avg {sum(v) / len(v):.1f}")
    slow = sorted((r for r, s in lags.items() if s > 60), key=lags.get, reverse=True)
    print(len(slow), "over 60 s:", [(r, int(lags[r])) for r in slow[:5]])


# ------------------------------------------------------------------ Expert

@T.q(E, "Reporting layer: a shipment fact table", """
Build `shipment_facts()` returning **one dict per shipment** with: `shipment_id`, `ship_date`, `type`, `status`,
`origin`, `region`, `site_type`, `carrier`, `vehicle_type`, `driver`, `lines`, `containers`, `litres`, `value`,
`list_value` (lines at the list price in effect on the ship date), `customer` (None for transfers),
`destination_site` (None for customer shipments), `transit_hours` (None when not delivered), `condition`,
`invoiced` and `paid`. Build every lookup once. Write it to `shipment_facts.csv` and print per type the shipments,
value, list value and realization.

Acceptance checks:

```python
rows = shipment_facts()
assert len(rows) == 240
assert round(sum(r["value"] for r in rows), 2) == round(sum(s["shipment_value"] for s in SHIPMENTS), 2)
assert round(sum(r["list_value"] for r in rows), 2) == 3942950.97
assert round(sum(r["paid"] for r in rows), 2) == round(sum(p["amount"] for p in INVOICE_PAYMENTS), 2)
assert sum(r["customer"] is None for r in rows) == 61 and sum(r["transit_hours"] is not None for r in rows) == 204
```""")
def _():
    import csv
    from bisect import bisect_right
    from collections import defaultdict
    from datetime import datetime
    from permian_full import (CARRIERS, CUSTOMERS, DRIVERS, INVOICE_PAYMENTS, INVOICES, PRODUCT_PRICE_HISTORY,
                              PRODUCT_SPECS, SHIPMENT_ASSIGNMENTS, SHIPMENT_DELIVERIES, SHIPMENT_ITEMS, SHIPMENTS,
                              SITE_DETAILS, SITES, VEHICLES)
    TYPE = {"A": "Contract", "B": "Spot", "C": "Transfer"}

    def shipment_facts():
        site = {s["site_id"]: s for s in SITES}
        kind = {d["site_id"]: d["site_type"] for d in SITE_DETAILS}
        carrier = {c["carrier_id"]: c["carrier_name"] for c in CARRIERS}
        assign = {a["shipment_id"]: a for a in SHIPMENT_ASSIGNMENTS}
        vehicle = {v["vehicle_id"]: v["vehicle_type"] for v in VEHICLES}
        driver = {d["driver_id"]: f"{d['first_name']} {d['last_name']}" for d in DRIVERS}
        customer = {c["customer_id"]: c["customer_name"] for c in CUSTOMERS}
        delivery = {d["shipment_id"]: d for d in SHIPMENT_DELIVERIES}
        pack = {s["product_id"]: s["pack_size_litres"] for s in PRODUCT_SPECS}
        dates, prices = defaultdict(list), defaultdict(list)
        for h in sorted(PRODUCT_PRICE_HISTORY, key=lambda h: h["effective_date"]):
            dates[h["product_id"]].append(h["effective_date"])
            prices[h["product_id"]].append(h["list_price_per_unit"])
        ship_date = {s["shipment_id"]: s["ship_date"] for s in SHIPMENTS}
        agg = defaultdict(lambda: [0, 0, 0.0, 0.0])
        for i in SHIPMENT_ITEMS:
            pid, a = i["product_id"], agg[i["shipment_id"]]
            lp = prices[pid][bisect_right(dates[pid], ship_date[i["shipment_id"]]) - 1]
            a[0] += 1
            a[1] += i["quantity"]
            a[2] += i["quantity"] * pack[pid]
            a[3] += i["quantity"] * lp
        paid = defaultdict(float)
        for p in INVOICE_PAYMENTS:
            paid[p["invoice_id"]] += p["amount"]
        inv = {i["shipment_id"]: (i["invoice_amount"], paid[i["invoice_id"]]) for i in INVOICES}
        rows = []
        for s in SHIPMENTS:
            sid, d, a = s["shipment_id"], delivery[s["shipment_id"]], assign[s["shipment_id"]]
            lines, containers, litres, list_value = agg[sid]
            transit = None
            if d["delivered_at"]:
                transit = (datetime.fromisoformat(d["delivered_at"])
                           - datetime.fromisoformat(s["dispatched_at"])).total_seconds() / 3600
            invoiced, cash = inv.get(sid, (0.0, 0.0))
            rows.append({"shipment_id": sid, "ship_date": s["ship_date"], "type": TYPE[s["shipment_type"]],
                         "status": s["status"], "origin": site[s["site_id"]]["site_name"],
                         "region": site[s["site_id"]]["region"], "site_type": kind[s["site_id"]],
                         "carrier": carrier[s["carrier_id"]], "vehicle_type": vehicle[a["vehicle_id"]],
                         "driver": driver[a["driver_id"]], "lines": lines, "containers": containers,
                         "litres": litres, "value": s["shipment_value"], "list_value": round(list_value, 2),
                         "customer": customer.get(d["customer_id"]),
                         "destination_site": d["destination_site_id"] and site[d["destination_site_id"]]["site_name"],
                         "transit_hours": transit, "condition": d["delivery_condition"],
                         "invoiced": invoiced, "paid": round(cash, 2)})
        return rows

    rows = shipment_facts()
    with open("shipment_facts.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    per = defaultdict(lambda: [0, 0.0, 0.0])
    for r in rows:
        p = per[r["type"]]
        p[0] += 1
        p[1] += r["value"]
        p[2] += r["list_value"]
    for t, (n, v, l) in sorted(per.items(), key=lambda kv: -kv[1][1]):
        print(f"{t:9} {n:>3} value {v:>13,.2f} list {l:>13,.2f} realization {100 * v / l:.2f}%")

    assert len(rows) == 240
    assert round(sum(r["value"] for r in rows), 2) == round(sum(s["shipment_value"] for s in SHIPMENTS), 2)
    assert round(sum(r["list_value"] for r in rows), 2) == 3942950.97
    assert round(sum(r["paid"] for r in rows), 2) == round(sum(p["amount"] for p in INVOICE_PAYMENTS), 2)
    assert sum(r["customer"] is None for r in rows) == 61 and sum(r["transit_hours"] is not None for r in rows) == 204
    print("all checks passed")


@T.q(E, "Customer statement as of year end", """
Build `statement(as_of)` returning **one dict per customer** (all 80): `customer`, `industry`, `credit_limit`,
`invoices`, `invoiced`, `paid`, `open_balance`, `over_90` (open balance of invoices more than 90 days past due on
`as_of`), `oldest_open_due` and `paid_late` (invoices whose last payment came after the due date). Use `Decimal` for
the money. Print per industry the customers, open balance, the balance over 90 days and its share of open.

Acceptance checks:

```python
rows = statement(date(2024, 12, 31))
assert len(rows) == 80
assert sum(r["open_balance"] for r in rows) == Decimal("150791.75")
assert sum(r["over_90"] for r in rows if r["industry"] == "Mining") == Decimal("33128.90")
assert sum(r["paid_late"] for r in rows) == 64
assert sum(r["invoices"] == 0 for r in rows) == 9
```""")
def _():
    from collections import defaultdict
    from datetime import date
    from decimal import Decimal
    from permian_full import CUSTOMERS, INVOICE_PAYMENTS, INVOICES

    def statement(as_of):
        paid, last = defaultdict(Decimal), {}
        for p in INVOICE_PAYMENTS:
            paid[p["invoice_id"]] += Decimal(str(p["amount"]))
            last[p["invoice_id"]] = max(last.get(p["invoice_id"], ""), p["payment_date"])
        by_customer = defaultdict(list)
        for i in INVOICES:
            by_customer[i["customer_id"]].append(i)
        rows = []
        for c in CUSTOMERS:
            invs = by_customer[c["customer_id"]]
            invoiced = sum((Decimal(str(i["invoice_amount"])) for i in invs), Decimal("0"))
            cash = sum((paid[i["invoice_id"]] for i in invs), Decimal("0"))
            open_invs = [i for i in invs if Decimal(str(i["invoice_amount"])) > paid[i["invoice_id"]]]
            over_90 = sum((Decimal(str(i["invoice_amount"])) - paid[i["invoice_id"]] for i in open_invs
                           if (as_of - date.fromisoformat(i["due_date"])).days > 90), Decimal("0"))
            rows.append({"customer": c["customer_name"], "industry": c["industry"], "credit_limit": c["credit_limit"],
                         "invoices": len(invs), "invoiced": invoiced, "paid": cash, "open_balance": invoiced - cash,
                         "over_90": over_90,
                         "oldest_open_due": min((i["due_date"] for i in open_invs), default=None),
                         "paid_late": sum(last.get(i["invoice_id"], "") > i["due_date"] for i in invs)})
        return rows

    rows = statement(date(2024, 12, 31))
    per = defaultdict(lambda: [0, Decimal("0"), Decimal("0")])
    for r in rows:
        p = per[r["industry"]]
        p[0] += 1
        p[1] += r["open_balance"]
        p[2] += r["over_90"]
    for ind, (n, o, o90) in sorted(per.items(), key=lambda kv: -kv[1][1]):
        print(f"{ind:14} {n:>2} open {o:>10,} over 90 {o90:>10,} {100 * o90 / o if o else 0:5.1f}%")

    assert len(rows) == 80
    assert sum(r["open_balance"] for r in rows) == Decimal("150791.75")
    assert sum(r["over_90"] for r in rows if r["industry"] == "Mining") == Decimal("33128.90")
    assert sum(r["paid_late"] for r in rows) == 64
    assert sum(r["invoices"] == 0 for r in rows) == 9
    print("all checks passed")


@T.q(E, "Carrier scorecard", """
Write `scorecard()` returning one dict per carrier that carried shipments, with `shipments`, `value`,
`avg_transit_hours` (delivered; None if none), `damage_pct` (Minor damage / delivered), `fill_pct` (average
`unit_count / capacity_containers`), `drivers_used`, `vehicles_used`, `fleet_size` and `score = fill_pct -
2 * avg_transit_hours / 10 - 5 * damage_pct` (treat a missing transit time or damage rate as 0). Print the ten best.

Acceptance checks:

```python
cards = scorecard()
assert len(cards) == 47 and sum(c["shipments"] for c in cards) == 240
best = max(cards, key=lambda c: c["score"])
assert best["carrier"] == "Juniper Hill Bulk Transport" and round(best["score"], 2) == 70.93
assert sum(c["fleet_size"] for c in cards) == 141
```""")
def _():
    from collections import Counter, defaultdict
    from datetime import datetime
    from permian_full import CARRIERS, SHIPMENT_ASSIGNMENTS, SHIPMENT_DELIVERIES, SHIPMENTS, VEHICLES

    def scorecard():
        delivery = {d["shipment_id"]: d for d in SHIPMENT_DELIVERIES}
        assign = {a["shipment_id"]: a for a in SHIPMENT_ASSIGNMENTS}
        capacity = {v["vehicle_id"]: v["capacity_containers"] for v in VEHICLES}
        fleet = Counter(v["carrier_id"] for v in VEHICLES)
        name = {c["carrier_id"]: c["carrier_name"] for c in CARRIERS}
        acc = defaultdict(lambda: {"n": 0, "value": 0.0, "transit": [], "damaged": 0, "fill": [], "drivers": set(),
                                   "vehicles": set()})
        for s in SHIPMENTS:
            a, d, x = assign[s["shipment_id"]], delivery[s["shipment_id"]], acc[s["carrier_id"]]
            x["n"] += 1
            x["value"] += s["shipment_value"]
            if d["delivered_at"]:
                x["transit"].append((datetime.fromisoformat(d["delivered_at"])
                                     - datetime.fromisoformat(s["dispatched_at"])).total_seconds() / 3600)
                x["damaged"] += d["delivery_condition"] == "Minor damage"
            x["fill"].append(100 * s["unit_count"] / capacity[a["vehicle_id"]])
            x["drivers"].add(a["driver_id"])
            x["vehicles"].add(a["vehicle_id"])
        cards = []
        for cid, x in acc.items():
            transit = sum(x["transit"]) / len(x["transit"]) if x["transit"] else None
            damage = 100 * x["damaged"] / len(x["transit"]) if x["transit"] else None
            fill = sum(x["fill"]) / len(x["fill"])
            cards.append({"carrier": name[cid], "shipments": x["n"], "value": round(x["value"], 2),
                          "avg_transit_hours": transit, "damage_pct": damage, "fill_pct": fill,
                          "drivers_used": len(x["drivers"]), "vehicles_used": len(x["vehicles"]),
                          "fleet_size": fleet[cid],
                          "score": fill - 2 * (transit or 0) / 10 - 5 * (damage or 0)})
        return cards

    cards = scorecard()
    for c in sorted(cards, key=lambda c: (-c["score"], c["carrier"]))[:10]:
        transit = "-" if c["avg_transit_hours"] is None else f"{c['avg_transit_hours']:.1f} h"
        print(f"{c['carrier']:32} {c['shipments']:>2} fill {c['fill_pct']:5.1f}% transit {transit:>7} "
              f"damage {c['damage_pct'] or 0:4.1f}% score {c['score']:.2f}")

    assert len(cards) == 47 and sum(c["shipments"] for c in cards) == 240
    best = max(cards, key=lambda c: c["score"])
    assert best["carrier"] == "Juniper Hill Bulk Transport" and round(best["score"], 2) == 70.93
    assert sum(c["fleet_size"] for c in cards) == 141
    print("all checks passed")


@T.q(E, "Site 360 with flags", """
Build `site_360()` with one dict per site (all 50): `site`, `region`, `site_type`, `shipments_out`, `value_out`,
`transfers_in` (delivered transfers to it), `on_hand`, `capacity`, `fill_pct`, `incidents`, `lost_days` and `flag`:
`Over capacity` when on hand exceeds capacity, else `Safety review` with 2 or more incidents, else `OK`. Write a
function `flag(site)` and test it. Print the flagged sites, over capacity first, then by fill.

Acceptance checks:

```python
sites = site_360()
assert len(sites) == 50 and sum(s["shipments_out"] for s in sites) == 240
assert sum(s["flag"] == "Over capacity" for s in sites) == 17
assert sum(s["transfers_in"] for s in sites) == 50 and sum(s["incidents"] for s in sites) == 40
assert flag({"on_hand": 10, "capacity": 5, "incidents": 3}) == "Over capacity"
assert flag({"on_hand": 1, "capacity": 5, "incidents": 2}) == "Safety review"
```""")
def _():
    from collections import Counter, defaultdict
    from permian_full import SAFETY_INCIDENTS, SHIPMENT_DELIVERIES, SHIPMENTS, SITE_DETAILS, SITE_INVENTORY, SITES

    def flag(site):
        if site["on_hand"] > site["capacity"]:
            return "Over capacity"
        if site["incidents"] >= 2:
            return "Safety review"
        return "OK"

    def site_360():
        detail = {d["site_id"]: d for d in SITE_DETAILS}
        out_n, out_v = Counter(), defaultdict(float)
        for s in SHIPMENTS:
            out_n[s["site_id"]] += 1
            out_v[s["site_id"]] += s["shipment_value"]
        transfers_in = Counter(d["destination_site_id"] for d in SHIPMENT_DELIVERIES
                               if d["destination_site_id"] and d["delivered_at"])
        on_hand = Counter()
        for r in SITE_INVENTORY:
            on_hand[r["site_id"]] += r["quantity_containers"]
        incidents = Counter(i["site_id"] for i in SAFETY_INCIDENTS)
        lost = Counter()
        for i in SAFETY_INCIDENTS:
            lost[i["site_id"]] += i["lost_work_days"]
        rows = []
        for s in SITES:
            sid, d = s["site_id"], detail[s["site_id"]]
            row = {"site": s["site_name"], "region": s["region"], "site_type": d["site_type"],
                   "shipments_out": out_n[sid], "value_out": round(out_v[sid], 2), "transfers_in": transfers_in[sid],
                   "on_hand": on_hand[sid], "capacity": d["storage_capacity_containers"],
                   "fill_pct": 100 * on_hand[sid] / d["storage_capacity_containers"],
                   "incidents": incidents[sid], "lost_days": lost[sid]}
            row["flag"] = flag(row)
            rows.append(row)
        return rows

    sites = site_360()
    flagged = [s for s in sites if s["flag"] != "OK"]
    for s in sorted(flagged, key=lambda s: (s["flag"] != "Over capacity", -s["fill_pct"])):
        print(f"{s['site']:36} {s['flag']:13} fill {s['fill_pct']:6.1f}% incidents {s['incidents']}")

    assert len(sites) == 50 and sum(s["shipments_out"] for s in sites) == 240
    assert sum(s["flag"] == "Over capacity" for s in sites) == 17
    assert sum(s["transfers_in"] for s in sites) == 50 and sum(s["incidents"] for s in sites) == 40
    assert flag({"on_hand": 10, "capacity": 5, "incidents": 3}) == "Over capacity"
    assert flag({"on_hand": 1, "capacity": 5, "incidents": 2}) == "Safety review"
    print("all checks passed")


@T.q(E, "Monthly price realization", """
Write `realization()` returning `{product_line: {month: (charged, at_list)}}` using the as-of list price, then
`worst_month(report)` returning, per product line, the month with the lowest charged / at-list ratio. Print the worst
month of every line, worst first, with the variance and the realization in percent.

Acceptance checks:

```python
report = realization()
worst = worst_month(report)
total = sum(i["quantity"] * i["price_per_unit"] for i in SHIPMENT_ITEMS)
assert len(report) == 6
assert round(sum(c for months in report.values() for c, _ in months.values()), 2) == round(total, 2)
assert worst["Gear Oil"][0] == "2024-11" and round(100 * worst["Gear Oil"][1] / worst["Gear Oil"][2], 2) == 95.20
```""")
def _():
    from bisect import bisect_right
    from collections import defaultdict
    from permian_full import PRODUCT_PRICE_HISTORY, PRODUCT_SPECS, SHIPMENT_ITEMS, SHIPMENTS

    def realization():
        dates, prices = defaultdict(list), defaultdict(list)
        for h in sorted(PRODUCT_PRICE_HISTORY, key=lambda h: h["effective_date"]):
            dates[h["product_id"]].append(h["effective_date"])
            prices[h["product_id"]].append(h["list_price_per_unit"])
        ship_date = {s["shipment_id"]: s["ship_date"] for s in SHIPMENTS}
        line = {s["product_id"]: s["product_line"] for s in PRODUCT_SPECS}
        acc = defaultdict(lambda: defaultdict(lambda: [0.0, 0.0]))
        for i in SHIPMENT_ITEMS:
            pid, day = i["product_id"], ship_date[i["shipment_id"]]
            lp = prices[pid][bisect_right(dates[pid], day) - 1]
            cell = acc[line[pid]][day[:7]]
            cell[0] += i["quantity"] * i["price_per_unit"]
            cell[1] += i["quantity"] * lp
        return {ln: {m: tuple(v) for m, v in months.items()} for ln, months in acc.items()}

    def worst_month(report):
        return {ln: min(((m, c, l) for m, (c, l) in months.items()), key=lambda x: (x[1] / x[2], x[0]))
                for ln, months in report.items()}

    report = realization()
    worst = worst_month(report)
    for ln, (m, c, l) in sorted(worst.items(), key=lambda kv: kv[1][1] / kv[1][2]):
        print(f"{ln:18} {m} charged {c:>11,.2f} list {l:>11,.2f} variance {c - l:>10,.2f} {100 * c / l:6.2f}%")

    total = sum(i["quantity"] * i["price_per_unit"] for i in SHIPMENT_ITEMS)
    assert len(report) == 6
    assert round(sum(c for months in report.values() for c, _ in months.values()), 2) == round(total, 2)
    assert worst["Gear Oil"][0] == "2024-11" and round(100 * worst["Gear Oil"][1] / worst["Gear Oil"][2], 2) == 95.20
    print("all checks passed")
