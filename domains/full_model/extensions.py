"""Extra tables that grow each course domain from 5 tables to about 17.

The course tables are never changed. Every extra table is generated from the
course rows (same seed, same keys), so foreign keys always resolve and the
amounts reconcile. Rules that students can check are written into each table's
`purpose` text, which becomes the README description.

Each domain function takes the course model and returns a list of tables in the
same shape as the course tables: name, key, columns, rows, fks, unique, checks.
"""
from __future__ import annotations

import math
import re
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from random import Random

from realistic_data import BRANDS, CITIES, FIRST, LAST, REGIONS  # curriculum module

STATE = dict(zip(CITIES, 'IL TX WA MA GA CO AZ OR TX FL MI OH TN NC FL NC WI ID NE OK KS VA CA MD PA'.split()))
ZIP3 = dict(zip(CITIES, '606 752 981 021 303 802 850 972 787 331 482 432 372 282 336 276 537 837 681 741 672 232 958 212 152'.split()))
REGION_OF = dict(zip(CITIES, REGIONS))
CITIES_IN = defaultdict(list)
for _c, _r in zip(CITIES, REGIONS):
    CITIES_IN[_r].append(_c)
STREETS = ['Maple', 'Oak', 'Cedar', 'Pine', 'Elm', 'Lake', 'Hill', 'Park', 'River', 'Washington', 'Lincoln',
           'Jefferson', 'Madison', 'Franklin', 'Main', 'Church', 'Mill', 'Spring', 'Ridge', 'Highland', 'Sunset', 'Meadow']
SUFFIXES = ['St', 'Ave', 'Rd', 'Blvd', 'Ln', 'Dr', 'Ct', 'Way']
D2024 = date(2024, 1, 1)


# ---------------------------------------------------------------------------
# Small helpers
# ---------------------------------------------------------------------------
def col(spec):
    parts = spec.split()
    return {'name': parts[0], 'type': parts[1], 'rule': 'NULL' if parts[-1] == '?' else 'NOT NULL'}


def norm(v):
    if isinstance(v, datetime):
        return v.isoformat(timespec='milliseconds')
    if isinstance(v, date):
        return v.isoformat()
    if isinstance(v, float):
        return round(v, 4)
    return v


def tbl(name, key, specs, rows, fks=(), unique=(), checks=(), purpose=''):
    cols = [col(s) for s in specs]
    out = []
    for r in rows:
        assert len(r) == len(cols), (name, r)
        out.append([norm(v) for v in r])
    return dict(name=name, key=key, columns=cols, rows=out,
                fks=[dict(column=c, parent=p, key=k) for c, p, k in fks],
                unique=list(unique), checks=list(checks), purpose=purpose, extension=True)


def rows(model, name):
    t = next(t for t in model['tables'] if t['name'] == name)
    names = [c['name'] for c in t['columns']]
    return [dict(zip(names, r)) for r in t['rows']]


def d(s):
    s = str(s)
    return date(int(s[:4]), int(s[4:6]), int(s[6:8])) if '-' not in s else date.fromisoformat(s[:10])


def ts(s):
    return datetime.fromisoformat(str(s)[:19])


def money(x):
    return round(x + 1e-9, 2)


def rand_date(rng, start, end):
    return start + timedelta(days=rng.randint(0, (end - start).days))


def city_in(name):
    return next(c for c in sorted(CITIES, key=len, reverse=True) if name.startswith(c))


def add_months(dt, n):
    y, m = divmod(dt.month - 1 + n, 12)
    return date(dt.year + y, m + 1, min(dt.day, 28))


def words(name):
    """StockMovements -> 'stock movements'."""
    return re.sub(r'(?<=[a-z])(?=[A-Z])', ' ', name).lower()


def singular(name):
    """Branches -> 'branch', Batches -> 'batch', Warehouses -> 'warehouse', TradeOrders -> 'trade order'."""
    w = words(name)
    if w.endswith(('ches', 'shes', 'sses')):
        return w[:-2]
    if w.endswith('ies'):
        return w[:-3] + 'y'
    return w[:-1] if w.endswith('s') else w


def person_name(rng):
    return rng.choice(FIRST), rng.choice(LAST)


def addresses(rng, name, party_key, parent, city_of, types=('Home', 'Mailing'), second=0.3):
    out, i = [], 0
    for pid, city in city_of.items():
        for j in range(2 if rng.random() < second else 1):
            i += 1
            c = city if j == 0 else rng.choice(CITIES)
            out.append([i, pid, types[j], f'{rng.randint(10, 9899)} {rng.choice(STREETS)} {rng.choice(SUFFIXES)}',
                        f'Apt {rng.randint(1, 40)}' if rng.random() < 0.25 else None,
                        c, STATE[c], f'{ZIP3[c]}{rng.randint(0, 99):02d}', 'US', j == 0])
    return tbl(name, 'AddressID',
               ['AddressID int', f'{party_key} int', 'AddressType varchar(20)', 'Line1 nvarchar(100)',
                'Line2 nvarchar(50) ?', 'City nvarchar(50)', 'State varchar(2)', 'PostalCode varchar(10)',
                'CountryCode varchar(2)', 'IsPrimary bit'],
               out, fks=[(party_key, parent, party_key)], unique=[f'{party_key}, AddressType'],
               purpose=f'Postal addresses. Each {singular(parent)} has exactly one primary address '
                       f'({types[0]}); about 30% also have a {types[1]} address.')


def employees(rng, name, loc_key, loc_parent, loc_ids, manager_title, staff_titles, per_loc=(3, 5),
              company='example.com', purpose=''):
    out, i = [], 0
    for loc in loc_ids:
        mgr = None
        for j in range(1 + rng.randint(*per_loc)):
            i += 1
            first, last = person_name(rng)
            hire = rand_date(rng, date(2008, 1, 1), date(2019, 12, 31)) if j == 0 else \
                rand_date(rng, date(2012, 1, 1), date(2024, 10, 31))
            roll = rng.random()
            status = 'Active' if roll < 0.9 or j == 0 else 'OnLeave' if roll < 0.94 else 'Terminated'
            term = rand_date(rng, max(hire, date(2024, 1, 1)), date(2024, 12, 31)) if status == 'Terminated' else None
            out.append([i, loc, mgr, first, last, manager_title if j == 0 else rng.choice(staff_titles),
                        f'{first}.{last}.{i}@{company}'.lower(), hire, term, status])
            if j == 0:
                mgr = i
    return tbl(name, 'EmployeeID',
               ['EmployeeID int', f'{loc_key} int', 'ManagerEmployeeID int ?', 'FirstName nvarchar(40)',
                'LastName nvarchar(40)', 'JobTitle varchar(40)', 'Email varchar(100)', 'HireDate date',
                'TerminationDate date ?', 'EmploymentStatus varchar(12)'],
               out, fks=[(loc_key, loc_parent, loc_key), ('ManagerEmployeeID', name, 'EmployeeID')],
               unique=['Email'],
               checks=["EmploymentStatus IN ('Active','OnLeave','Terminated')",
                       'TerminationDate IS NULL OR TerminationDate >= HireDate',
                       'ManagerEmployeeID IS NULL OR ManagerEmployeeID <> EmployeeID'],
               purpose=purpose or f'Staff. Each {singular(loc_parent)} has one {manager_title} '
                                  f'(manager_employee_id NULL) and the rest report to them.')


def status_history(rng, name, event_parent, key, events, status_col, ts_col, times=None, meaning=''):
    """Workflow history consistent with the event's current status:
    Pending -> Open -> Closed. `times(e)` may return exact times per status."""
    path = {'Pending': ['Pending'], 'Open': ['Pending', 'Open'], 'Closed': ['Pending', 'Open', 'Closed']}
    out, i = [], 0
    for e in events:
        exact = {k: v for k, v in (times(e) if times else {}).items() if v}
        steps = path[e[status_col]]
        t, prev = ts(e[ts_col]), None
        for n, s in enumerate(steps):
            if s in exact:
                t = max(exact[s], t + timedelta(seconds=1)) if prev else exact[s]
            elif prev is not None:
                later = [exact[x] for x in steps[n + 1:] if x in exact]
                if later and later[0] > t:
                    # Fit an unpinned step between its neighbours so the history stays in order.
                    t = t + (later[0] - t) * rng.uniform(0.2, 0.8)
                else:
                    t = t + timedelta(minutes=rng.randint(20, 60 * 36))
            i += 1
            out.append([i, e[key], prev, s, t.replace(microsecond=(t.microsecond // 1000) * 1000)])
            prev = s
    return tbl(name, 'StatusHistoryID',
               ['StatusHistoryID int', f'{key} int', 'FromStatus varchar(10) ?', 'ToStatus varchar(10)',
                'ChangedAt datetime2(3)'],
               out, fks=[(key, event_parent, key)], unique=[f'{key}, ToStatus'],
               checks=["ToStatus IN ('Pending','Open','Closed')", "FromStatus IS NULL OR FromStatus IN ('Pending','Open')"],
               purpose=f'Workflow history of {words(event_parent)}: Pending → Open → Closed. The latest row per '
                       f'{singular(event_parent)} matches its current status. {meaning}'.strip())


# ---------------------------------------------------------------------------
# Retail: Maple & Main Stores
# ---------------------------------------------------------------------------
def retail(m, rng):
    cust, prod = rows(m, 'Customers'), rows(m, 'Products')
    orders, items = rows(m, 'Orders'), rows(m, 'OrderItems')
    out = []

    stores = []
    for i, c in enumerate(CITIES, 1):
        fmt = 'Flagship' if i <= 3 else rng.choice(['Standard', 'Standard', 'Outlet'])
        stores.append([i, f'Maple & Main {c}', f'ST-{i:03d}', c, STATE[c], REGION_OF[c], fmt,
                       rand_date(rng, date(2008, 1, 1), date(2021, 12, 31))])
    out.append(tbl('Stores', 'StoreID', ['StoreID int', 'StoreName nvarchar(80)', 'StoreCode varchar(10)',
                                         'City nvarchar(50)', 'State varchar(2)', 'Region varchar(10)',
                                         'StoreFormat varchar(10)', 'OpenedDate date'], stores,
                   unique=['StoreCode'], checks=["StoreFormat IN ('Flagship','Standard','Outlet')"],
                   purpose='Physical stores, one per city. In-store orders are fulfilled by a store in the customer region.'))
    stores_in = defaultdict(list)
    for s in stores:
        stores_in[s[5]].append(s[0])
    out.append(employees(rng, 'Employees', 'StoreID', 'Stores', [s[0] for s in stores], 'Store Manager',
                         ['Sales Associate', 'Sales Associate', 'Cashier', 'Stock Associate', 'Assistant Manager',
                          'Visual Merchandiser'], company='maplemain.example.com'))

    groups = [('Home', None), ('Kitchen', None), ('Lifestyle', None)]
    leaves = {'Bath & Towels': 1, 'Home Decor': 1, 'Cleaning': 1, 'Kitchen & Dining': 2, 'Bags & Travel': 3,
              'Office & Lighting': 3, 'Fitness': 3, 'Garden': 3, 'Pet': 3}
    base_cat = {'Cotton Bath Towel': 'Bath & Towels', 'Insulated Water Bottle 750ml': 'Kitchen & Dining',
                'Canvas Daypack 20L': 'Bags & Travel', 'Ceramic Coffee Mug 350ml': 'Kitchen & Dining',
                'Linen Cushion Cover 45cm': 'Home Decor', 'LED Desk Lamp': 'Office & Lighting',
                'A5 Hardcover Notebook': 'Office & Lighting', 'Yoga Mat 6mm': 'Fitness', 'Fleece Throw 150cm': 'Home Decor',
                'Lunch Tote 8L': 'Kitchen & Dining', 'Cotton Apron': 'Kitchen & Dining', 'Travel Organizer': 'Bags & Travel',
                'Woven Storage Basket': 'Home Decor', 'Silicone Spatula Set': 'Kitchen & Dining',
                'Laptop Sleeve 14in': 'Bags & Travel', 'Garden Tool Pouch': 'Garden',
                'Microfiber Cleaning Cloth Set': 'Cleaning', 'Reusable Shopping Bag': 'Bags & Travel',
                'Pet Travel Bowl': 'Pet', 'Cotton Table Runner': 'Kitchen & Dining'}
    cats = [[i, n, p] for i, (n, p) in enumerate(groups, 1)]
    cat_id = {}
    for n, p in leaves.items():
        cats.append([len(cats) + 1, n, p])
        cat_id[n] = len(cats)
    out.append(tbl('ProductCategories', 'CategoryID', ['CategoryID int', 'CategoryName nvarchar(50)',
                                                       'ParentCategoryID int ?'], cats,
                   fks=[('ParentCategoryID', 'ProductCategories', 'CategoryID')], unique=['CategoryName'],
                   purpose='Two-level category tree: three departments (parent NULL) and their categories.'))
    brand = {b: rng.choice(BRANDS) for b in base_cat}
    attrs = []
    for p in prod:
        base, color = p['ProductName'].rsplit(' - ', 1)
        attrs.append([p['ProductID'], cat_id[base_cat.get(base, 'Home Decor')], brand.get(base, 'Maple & Main'),
                      color, rand_date(rng, date(2019, 1, 1), date(2023, 12, 31)), True])
    out.append(tbl('ProductAttributes', 'ProductID', ['ProductID int', 'CategoryID int', 'Brand nvarchar(40)',
                                                      'Color varchar(20)', 'LaunchDate date', 'IsActive bit'], attrs,
                   fks=[('ProductID', 'Products', 'ProductID'), ('CategoryID', 'ProductCategories', 'CategoryID')],
                   purpose='One row per product (1:1 with products): category, brand, color and launch date.'))

    cust_city = {c['CustomerID']: rng.choice(CITIES_IN[c['Region']]) for c in cust}
    out.append(addresses(rng, 'CustomerAddresses', 'CustomerID', 'Customers', cust_city, ('Shipping', 'Billing')))

    closed_total = defaultdict(float)
    first_order = {}
    for o in orders:
        first_order[o['CustomerID']] = min(first_order.get(o['CustomerID'], d(o['OrderDate'])), d(o['OrderDate']))
        if o['OrderStatus'] == 'Closed':
            closed_total[o['CustomerID']] += o['OrderTotal']
    loyalty = []
    for cid in sorted(closed_total):
        if rng.random() < 0.75:
            pts = int(closed_total[cid])
            tier = 'Gold' if pts >= 1000 else 'Silver' if pts >= 400 else 'Bronze'
            loyalty.append([len(loyalty) + 1, cid, f'MM{700000 + cid:07d}', tier, pts,
                            first_order[cid] - timedelta(days=rng.randint(30, 1500))])
    out.append(tbl('LoyaltyMembers', 'LoyaltyID', ['LoyaltyID int', 'CustomerID int', 'LoyaltyNumber varchar(12)',
                                                   'Tier varchar(10)', 'PointsBalance int', 'EnrolledDate date'],
                   loyalty, fks=[('CustomerID', 'Customers', 'CustomerID')], unique=['CustomerID', 'LoyaltyNumber'],
                   checks=["Tier IN ('Bronze','Silver','Gold')", 'PointsBalance >= 0'],
                   purpose='Loyalty programme. points_balance = whole dollars of the member\'s Closed 2024 order totals; '
                           'tier Gold ≥ 1000, Silver ≥ 400, else Bronze.'))

    carriers = ['Harbor Parcel', 'Summit Courier', 'Prairie Express']
    ful, delivered = [], {}
    for o in orders:
        if o['OrderStatus'] == 'Pending':
            continue
        od = d(o['OrderDate'])
        store = rng.choice(stores_in[REGION_OF[cust_city[o['CustomerID']]]])
        if o['SalesChannel'] == 'B':
            ful.append([len(ful) + 1, o['OrderID'], store, 'InStore', None, None, od, od, 'Completed'])
            delivered[o['OrderID']] = od
        else:
            ship = od + timedelta(days=rng.randint(0, 2))
            done = ship + timedelta(days=rng.randint(2, 6)) if o['OrderStatus'] == 'Closed' else None
            ful.append([len(ful) + 1, o['OrderID'], store, 'Ship', rng.choice(carriers),
                        f'1MM{o["OrderID"]:09d}', ship, done, 'Delivered' if done else 'InTransit'])
            if done:
                delivered[o['OrderID']] = done
    out.append(tbl('OrderFulfillments', 'FulfillmentID',
                   ['FulfillmentID int', 'OrderID int', 'StoreID int', 'FulfillmentType varchar(10)',
                    'CarrierName varchar(30) ?', 'TrackingNumber varchar(20) ?', 'ShippedDate date',
                    'DeliveredDate date ?', 'FulfillmentStatus varchar(12)'], ful,
                   fks=[('OrderID', 'Orders', 'OrderID'), ('StoreID', 'Stores', 'StoreID')], unique=['OrderID'],
                   checks=["FulfillmentType IN ('InStore','Ship')", "FulfillmentStatus IN ('Completed','Delivered','InTransit')",
                           'DeliveredDate IS NULL OR DeliveredDate >= ShippedDate'],
                   purpose='How each non-Pending order was fulfilled. Store orders (channel B) are completed in store; '
                           'web and phone orders ship from a store. Closed shipped orders are delivered, Open ones in transit.'))

    order_of = {o['OrderID']: o for o in orders}
    reasons = ['Damaged in transit', 'Wrong size', 'Changed mind', 'Not as described', 'Defective']
    rets, reviews = [], []
    titles = {5: 'Love it', 4: 'Very good', 3: 'It is fine', 2: 'Disappointed', 1: 'Would not buy again'}
    for it in items:
        o = order_of[it['OrderID']]
        if o['OrderStatus'] != 'Closed':
            continue
        got = delivered[o['OrderID']]
        returned = rng.random() < 0.06
        if returned:
            q = rng.randint(1, it['Quantity'])
            rets.append([len(rets) + 1, it['OrderItemID'], got + timedelta(days=rng.randint(2, 30)), q,
                         rng.choice(reasons), money(q * it['UnitPrice'])])
        if rng.random() < 0.15:
            r = rng.choice([1, 2, 3]) if returned else rng.choices([5, 4, 3, 2, 1], [45, 30, 13, 7, 5])[0]
            reviews.append([len(reviews) + 1, it['OrderItemID'], it['ProductID'], o['CustomerID'], r, titles[r],
                            got + timedelta(days=rng.randint(1, 40))])
    out.append(tbl('Returns', 'ReturnID', ['ReturnID int', 'OrderItemID int', 'ReturnDate date', 'ReturnQuantity int',
                                           'ReturnReason varchar(30)', 'RefundAmount decimal(12,2)'], rets,
                   fks=[('OrderItemID', 'OrderItems', 'OrderItemID')], unique=['OrderItemID'],
                   checks=['ReturnQuantity > 0', 'RefundAmount >= 0'],
                   purpose='Returned order lines (Closed orders only). refund_amount = return_quantity × the line unit_price; '
                           'return_quantity never exceeds the line quantity.'))
    out.append(tbl('ProductReviews', 'ReviewID', ['ReviewID int', 'OrderItemID int', 'ProductID int', 'CustomerID int',
                                                  'Rating int', 'ReviewTitle nvarchar(60)', 'ReviewDate date'], reviews,
                   fks=[('OrderItemID', 'OrderItems', 'OrderItemID'), ('ProductID', 'Products', 'ProductID'),
                        ('CustomerID', 'Customers', 'CustomerID')], unique=['OrderItemID'],
                   checks=['Rating BETWEEN 1 AND 5'],
                   purpose='Verified-purchase reviews: product_id and customer_id always match the reviewed order line.'))

    promos = [('NEWYEAR', 'New Year Refresh', 10, date(2024, 1, 1), date(2024, 1, 14)),
              ('VALENTINE', 'Valentine Gifts', 15, date(2024, 2, 5), date(2024, 2, 14)),
              ('SPRING', 'Spring Home Event', 15, date(2024, 3, 15), date(2024, 4, 7)),
              ('MOTHERS', 'Mother\'s Day', 10, date(2024, 5, 1), date(2024, 5, 12)),
              ('SUMMER', 'Summer Living', 20, date(2024, 6, 15), date(2024, 7, 7)),
              ('BTS', 'Back to School', 15, date(2024, 8, 1), date(2024, 8, 31)),
              ('LABORDAY', 'Labor Day Weekend', 20, date(2024, 8, 30), date(2024, 9, 2)),
              ('FALL', 'Fall Favorites', 10, date(2024, 10, 1), date(2024, 10, 20)),
              ('BLACKFRI', 'Black Friday', 25, date(2024, 11, 29), date(2024, 12, 2)),
              ('HOLIDAY', 'Holiday Gifting', 15, date(2024, 12, 5), date(2024, 12, 24)),
              ('CLEARANCE', 'Year-End Clearance', 30, date(2024, 12, 26), date(2024, 12, 31)),
              ('LOYAL5', 'Loyalty Member Thank You', 5, date(2024, 1, 1), date(2024, 12, 31))]
    out.append(tbl('Promotions', 'PromotionID', ['PromotionID int', 'PromotionCode varchar(20)',
                                                 'PromotionName nvarchar(60)', 'DiscountPercent decimal(5,2)',
                                                 'StartDate date', 'EndDate date'],
                   [[i, f'{c}24', n, float(p), s, e] for i, (c, n, p, s, e) in enumerate(promos, 1)],
                   unique=['PromotionCode'], checks=['DiscountPercent BETWEEN 0 AND 100', 'EndDate >= StartDate'],
                   purpose='Marketing promotions. Order prices already include the discount.'))
    op = []
    for o in orders:
        od = d(o['OrderDate'])
        live = [i for i, p in enumerate(promos, 1) if p[3] <= od <= p[4]]
        if live and rng.random() < 0.35:
            op.append([len(op) + 1, o['OrderID'], rng.choice(live)])
    out.append(tbl('OrderPromotions', 'OrderPromotionID', ['OrderPromotionID int', 'OrderID int', 'PromotionID int'], op,
                   fks=[('OrderID', 'Orders', 'OrderID'), ('PromotionID', 'Promotions', 'PromotionID')], unique=['OrderID'],
                   purpose='Promotion applied to an order (at most one). The order date always falls inside the promotion window.'))

    inv = []
    for s in stores:
        for p in rng.sample(prod, 20):
            inv.append([len(inv) + 1, s[0], p['ProductID'], rng.randint(0, 80), rng.randint(5, 20), date(2025, 1, 1)])
    out.append(tbl('StoreInventory', 'InventoryID', ['InventoryID int', 'StoreID int', 'ProductID int',
                                                     'QuantityOnHand int', 'ReorderLevel int', 'SnapshotDate date'], inv,
                   fks=[('StoreID', 'Stores', 'StoreID'), ('ProductID', 'Products', 'ProductID')],
                   unique=['StoreID, ProductID'], checks=['QuantityOnHand >= 0', 'ReorderLevel >= 0'],
                   purpose='Store shelf stock on 2025-01-01. Each store ranges 20 of the 100 products.'))
    out.append(status_history(rng, 'OrderStatusHistory', 'Orders', 'OrderID', orders, 'OrderStatus', 'PlacedAt'))
    return out


# ---------------------------------------------------------------------------
# Banking: Harborstone Bank
# ---------------------------------------------------------------------------
def banking(m, rng):
    branches, cust, accts = rows(m, 'Branches'), rows(m, 'Customers'), rows(m, 'Accounts')
    txns, loans = rows(m, 'Transactions'), rows(m, 'Loans')
    out = []
    out.append(employees(rng, 'Employees', 'BranchID', 'Branches', [b['BranchID'] for b in branches], 'Branch Manager',
                         ['Personal Banker', 'Teller', 'Teller', 'Loan Officer', 'Relationship Manager',
                          'Operations Associate'], per_loc=(3, 5), company='harborstone.example.com'))
    branch_city = {b['BranchID']: b['City'] for b in branches}
    home = {}
    for a in sorted(accts, key=lambda a: a['AccountID']):
        home.setdefault(a['CustomerID'], a['BranchID'])
    opened = {a['AccountID']: rand_date(rng, date(2010, 1, 1), date(2023, 6, 30)) for a in accts}
    since = defaultdict(lambda: date(2023, 6, 30))
    for a in accts:
        since[a['CustomerID']] = min(since[a['CustomerID']], opened[a['AccountID']])
    prof = []
    for c in cust:
        dob = rand_date(rng, date(1950, 1, 1), date(2003, 12, 31))
        k = rng.choices(['Verified', 'Pending', 'Review'], [92, 5, 3])[0]
        prof.append([c['CustomerID'], dob, f'+1-555-{rng.randint(1000, 9999)}', f'***-**-{rng.randint(1000, 9999)}',
                     k, rng.choices(['Low', 'Medium', 'High'], [60, 30, 10])[0], since[c['CustomerID']]])
    out.append(tbl('CustomerProfiles', 'CustomerID', ['CustomerID int', 'DateOfBirth date', 'Phone varchar(20)',
                                                      'TaxIdMasked varchar(11)', 'KycStatus varchar(10)',
                                                      'RiskRating varchar(10)', 'CustomerSince date'], prof,
                   fks=[('CustomerID', 'Customers', 'CustomerID')],
                   checks=["KycStatus IN ('Verified','Pending','Review')", "RiskRating IN ('Low','Medium','High')"],
                   purpose='Know-your-customer details, one row per customer (1:1). customer_since = the earliest account opened_date.'))
    out.append(addresses(rng, 'CustomerAddresses', 'CustomerID', 'Customers',
                         {c['CustomerID']: branch_city[home[c['CustomerID']]] for c in cust}))
    scores = []
    bureaus = ['Keystone Credit', 'Meridian Data', 'Northfield Bureau']
    for c in cust:
        base = rng.randint(560, 820)
        for q in range(4):
            base = max(300, min(850, base + rng.randint(-25, 25)))
            scores.append([len(scores) + 1, c['CustomerID'], date(2024, 3 * q + 1, 15), bureaus[q % 3], base, 'FICO-like 8'])
    out.append(tbl('CreditScores', 'CreditScoreID', ['CreditScoreID int', 'CustomerID int', 'ScoreDate date',
                                                     'Bureau varchar(30)', 'Score int', 'ScoreModel varchar(20)'], scores,
                   fks=[('CustomerID', 'Customers', 'CustomerID')], unique=['CustomerID, ScoreDate'],
                   checks=['Score BETWEEN 300 AND 850'],
                   purpose='Quarterly credit-bureau scores for 2024. Use the latest score_date per customer for current credit.'))
    products = [(1, 'CHK-STD', 'Everyday Checking', 'Deposit', 0.05, False), (2, 'CHK-PRM', 'Premier Checking', 'Deposit', 0.25, False),
                (3, 'SAV-STD', 'Standard Savings', 'Deposit', 0.50, False), (4, 'SAV-HY', 'High-Yield Savings', 'Deposit', 4.10, False),
                (5, 'LN-PER', 'Personal Loan', 'Loan', 11.50, False), (6, 'LN-AUTO', 'Auto Loan', 'Loan', 6.90, True),
                (7, 'LN-MTG', 'Home Mortgage', 'Loan', 6.60, True), (8, 'CRD-DEB', 'Debit Card', 'Card', 0, False),
                (9, 'CRD-CRE', 'Rewards Credit Card', 'Card', 21.90, False)]
    out.append(tbl('Products', 'ProductID', ['ProductID int', 'ProductCode varchar(10)', 'ProductName nvarchar(50)',
                                             'ProductCategory varchar(10)', 'BaseRatePercent decimal(5,2)', 'IsSecured bit'],
                   [list(p) for p in products], unique=['ProductCode'],
                   checks=["ProductCategory IN ('Deposit','Loan','Card')", 'BaseRatePercent BETWEEN 0 AND 100'],
                   purpose='Bank product catalog for accounts, loans and cards.'))
    sign = {'A': 1, 'B': -1, 'C': -1}
    net, low = defaultdict(float), defaultdict(float)
    for t in sorted(txns, key=lambda t: t['PostedAt']):
        if t['Status'] == 'Closed':
            net[t['AccountID']] += sign[t['TransactionType']] * t['Amount']
            low[t['AccountID']] = min(low[t['AccountID']], net[t['AccountID']])
    ap = []
    for a in accts:
        kind = a['AccountName'].rsplit(' - ', 1)[1]
        pid = rng.choice([1, 1, 2]) if kind == 'Checking' else rng.choice([3, 4])
        opening = money(-low[a['AccountID']] + rng.uniform(500, 15000))
        ap.append([a['AccountID'], pid, opened[a['AccountID']], 'Active', 'USD', opening,
                   money(opening + net[a['AccountID']]), 500.0 if pid == 2 else 0.0])
    out.append(tbl('AccountProfiles', 'AccountID', ['AccountID int', 'ProductID int', 'OpenedDate date',
                                                    'AccountStatus varchar(10)', 'CurrencyCode varchar(3)',
                                                    'OpeningBalance decimal(14,2)', 'CurrentBalance decimal(14,2)',
                                                    'OverdraftLimit decimal(12,2)'], ap,
                   fks=[('AccountID', 'Accounts', 'AccountID'), ('ProductID', 'Products', 'ProductID')],
                   checks=['OpeningBalance >= 0', 'CurrentBalance >= 0', 'OverdraftLimit >= 0'],
                   purpose='Account details (1:1 with accounts). opening_balance is the balance on 2024-01-01; '
                           'current_balance = opening_balance + Closed credits (type A) − Closed debits (B) − Closed fees (C). '
                           'Open and Pending transactions are not yet posted.'))
    holders = []
    acct_of = {a['AccountID']: a for a in accts}
    for a in accts:
        holders.append([len(holders) + 1, a['AccountID'], a['CustomerID'], 'Primary', 100.0])
    joint = {}
    for a in accts:
        if a['AccountName'].endswith('Checking') and rng.random() < 0.25:
            other = rng.choice([c['CustomerID'] for c in cust if c['CustomerID'] != a['CustomerID']])
            holders[a['AccountID'] - 1][4] = 50.0
            holders.append([len(holders) + 1, a['AccountID'], other, 'Joint', 50.0])
            joint[a['AccountID']] = other
    out.append(tbl('AccountHolders', 'AccountHolderID', ['AccountHolderID int', 'AccountID int', 'CustomerID int',
                                                         'HolderRole varchar(10)', 'OwnershipPercent decimal(5,2)'], holders,
                   fks=[('AccountID', 'Accounts', 'AccountID'), ('CustomerID', 'Customers', 'CustomerID')],
                   unique=['AccountID, CustomerID'],
                   checks=["HolderRole IN ('Primary','Joint')", 'OwnershipPercent > 0 AND OwnershipPercent <= 100'],
                   purpose='Who holds each account. The Primary holder is the accounts.customer_id; about a quarter of '
                           'checking accounts add a Joint holder. Ownership per account sums to 100.'))
    cards = []
    for a in accts:
        if not a['AccountName'].endswith('Checking'):
            continue
        people = [a['CustomerID']] + ([joint[a['AccountID']]] if a['AccountID'] in joint else [])
        for who in people:
            issued = rand_date(rng, max(opened[a['AccountID']], date(2020, 1, 1)), date(2023, 12, 31))
            cards.append([len(cards) + 1, a['AccountID'], who, 'Debit', f'**** **** **** {rng.randint(1000, 9999)}',
                          None, issued, add_months(issued, 48), 'Active'])
        if rng.random() < 0.4:
            issued = rand_date(rng, date(2019, 1, 1), date(2023, 12, 31))
            cards.append([len(cards) + 1, a['AccountID'], a['CustomerID'], 'Credit',
                          f'**** **** **** {rng.randint(1000, 9999)}', float(rng.choice([2000, 5000, 7500, 10000, 15000])),
                          issued, add_months(issued, 60), rng.choices(['Active', 'Blocked'], [95, 5])[0]])
    out.append(tbl('Cards', 'CardID', ['CardID int', 'AccountID int', 'CustomerID int', 'CardType varchar(10)',
                                       'CardNumberMasked varchar(19)', 'CreditLimit decimal(12,2) ?', 'IssuedDate date',
                                       'ExpiryDate date', 'CardStatus varchar(10)'], cards,
                   fks=[('AccountID', 'Accounts', 'AccountID'), ('CustomerID', 'Customers', 'CustomerID')],
                   checks=["CardType IN ('Debit','Credit')", "CardStatus IN ('Active','Blocked')", 'ExpiryDate > IssuedDate',
                           "(CardType = 'Credit' AND CreditLimit > 0) OR (CardType = 'Debit' AND CreditLimit IS NULL)"],
                   purpose='Debit cards for every checking account holder, plus credit cards for about 40% of checking '
                           'customers. The card holder is always a holder of the linked account.'))
    mcats = [('Grocery', '5411', 20, 180), ('Restaurants', '5812', 12, 120), ('Fuel', '5541', 25, 90),
             ('Travel', '4511', 120, 900), ('Online Retail', '5942', 15, 300), ('Utilities', '4900', 40, 250),
             ('Healthcare', '8011', 30, 400), ('Entertainment', '7832', 10, 80)]
    kinds = {'Grocery': 'Market', 'Restaurants': 'Bistro', 'Fuel': 'Fuel Stop', 'Travel': 'Air', 'Online Retail': 'Online',
             'Utilities': 'Power & Light', 'Healthcare': 'Clinic', 'Entertainment': 'Cinemas'}
    merch = []
    for i in range(60):
        cat = mcats[i % len(mcats)]
        merch.append([i + 1, f'{BRANDS[i % len(BRANDS)]} {kinds[cat[0]]}', cat[0], cat[1], rng.choice(CITIES)])
    out.append(tbl('Merchants', 'MerchantID', ['MerchantID int', 'MerchantName nvarchar(60)', 'MerchantCategory varchar(20)',
                                               'CategoryCode varchar(4)', 'City nvarchar(50)'], merch,
                   unique=['MerchantName'], purpose='Card merchants with a four-digit merchant category code.'))
    ctx = []
    rng_of = {c[0]: c for c in mcats}
    for c in cards:
        if c[8] != 'Active':
            continue
        for _ in range(rng.randint(6, 16)):
            mm = rng.choice(merch)
            lo, hi = rng_of[mm[2]][2], rng_of[mm[2]][3]
            when = datetime(2024, 1, 1) + timedelta(seconds=rng.randint(0, 366 * 86400 - 1))
            ok = rng.random() < 0.96
            ctx.append([0, c[0], mm[0], when, money(rng.uniform(lo, hi)), 'Approved' if ok else 'Declined',
                        ok and rng.random() < 0.01])
    ctx.sort(key=lambda r: r[3])
    for i, r in enumerate(ctx, 1):
        r[0] = i
    out.append(tbl('CardTransactions', 'CardTransactionID', ['CardTransactionID int', 'CardID int', 'MerchantID int',
                                                             'TransactionAt datetime2(3)', 'Amount decimal(12,2)',
                                                             'AuthorizationStatus varchar(10)', 'IsFraudFlagged bit'], ctx,
                   fks=[('CardID', 'Cards', 'CardID'), ('MerchantID', 'Merchants', 'MerchantID')],
                   checks=['Amount > 0', "AuthorizationStatus IN ('Approved','Declined')"],
                   purpose='Card authorisations in 2024 on Active cards. Only Approved rows are spend; fraud flags appear on '
                           'approved rows only.'))
    terms, pays, coll = [], [], []
    for ln in loans:
        p = ln['Principal']
        pid, n = (5, rng.choice([36, 60])) if p < 30000 else (6, rng.choice([60, 72])) if p < 90000 else (7, rng.choice([180, 360]))
        orig = rand_date(rng, date(2018, 1, 1), date(2023, 10, 31))
        r = ln['AnnualRate'] / 1200
        pmt = money(p * r / (1 - (1 + r) ** -n)) if r else money(p / n)
        terms.append([ln['LoanID'], pid, orig, n, pmt, add_months(orig, n), 'Active'])
        for k in range(1, 400):
            due = add_months(orig, k)
            if due.year < 2024:
                continue
            if due.year > 2024 or k > n:
                break
            roll = rng.random()
            if roll < 0.92:
                paid, amt, st = due - timedelta(days=rng.randint(0, 3)), pmt, 'OnTime'
            elif roll < 0.97:
                paid, amt, st = due + timedelta(days=rng.randint(5, 40)), pmt, 'Late'
            else:
                paid, amt, st = None, 0.0, 'Missed'
            pays.append([len(pays) + 1, ln['LoanID'], due, pmt, paid, amt, st])
        if pid in (6, 7):
            f = rng.uniform(1.1, 1.4) if pid == 6 else rng.uniform(1.25, 2.0)
            coll.append([len(coll) + 1, ln['LoanID'], 'Vehicle' if pid == 6 else 'Property',
                         'Passenger vehicle' if pid == 6 else 'Single-family home', money(p * f),
                         orig - timedelta(days=rng.randint(5, 30))])
    out.append(tbl('LoanTerms', 'LoanID', ['LoanID int', 'ProductID int', 'OriginationDate date', 'TermMonths int',
                                           'MonthlyPayment decimal(12,2)', 'MaturityDate date', 'LoanStatus varchar(10)'], terms,
                   fks=[('LoanID', 'Loans', 'LoanID'), ('ProductID', 'Products', 'ProductID')],
                   checks=['TermMonths > 0', 'MonthlyPayment > 0', 'MaturityDate > OriginationDate'],
                   purpose='Loan terms (1:1 with loans). Product by principal: under 30,000 personal, under 90,000 auto, '
                           'else mortgage. monthly_payment is the standard amortised payment.'))
    out.append(tbl('LoanPayments', 'LoanPaymentID', ['LoanPaymentID int', 'LoanID int', 'DueDate date',
                                                     'AmountDue decimal(12,2)', 'PaidDate date ?', 'AmountPaid decimal(12,2)',
                                                     'PaymentStatus varchar(10)'], pays,
                   fks=[('LoanID', 'Loans', 'LoanID')], unique=['LoanID, DueDate'],
                   checks=["PaymentStatus IN ('OnTime','Late','Missed')", 'AmountDue > 0', 'AmountPaid >= 0',
                           "(PaymentStatus = 'Missed' AND PaidDate IS NULL) OR (PaymentStatus <> 'Missed' AND PaidDate IS NOT NULL)"],
                   purpose='Monthly 2024 instalments. Late = paid more than a few days after due_date; Missed = not paid.'))
    out.append(tbl('LoanCollateral', 'CollateralID', ['CollateralID int', 'LoanID int', 'CollateralType varchar(10)',
                                                      'Description nvarchar(60)', 'AppraisedValue decimal(14,2)',
                                                      'AppraisalDate date'], coll,
                   fks=[('LoanID', 'Loans', 'LoanID')], unique=['LoanID'],
                   checks=["CollateralType IN ('Vehicle','Property')", 'AppraisedValue > 0'],
                   purpose='Collateral for secured loans (auto and mortgage). Personal loans have none. '
                           'Loan-to-value = principal / appraised_value.'))
    out.append(status_history(rng, 'TransactionStatusHistory', 'Transactions', 'TransactionID', txns, 'Status', 'PostedAt',
                              meaning='Closed means posted to the balance.'))
    return out


# ---------------------------------------------------------------------------
# Pharma: Novacrest Pharmaceuticals
# ---------------------------------------------------------------------------
def pharma(m, rng):
    sup, prod, wh = rows(m, 'Suppliers'), rows(m, 'Products'), rows(m, 'Warehouses')
    batches, inv = rows(m, 'Batches'), rows(m, 'Inventory')
    out = []
    klass = {'Acetaminophen': 'Analgesic', 'Ibuprofen': 'Analgesic', 'Naproxen': 'Analgesic', 'Cetirizine': 'Antihistamine',
             'Loratadine': 'Antihistamine', 'Montelukast': 'Respiratory', 'Omeprazole': 'Acid Reducer',
             'Famotidine': 'Acid Reducer', 'Pantoprazole': 'Acid Reducer', 'Metformin': 'Antidiabetic',
             'Amlodipine': 'Antihypertensive', 'Lisinopril': 'Antihypertensive', 'Losartan': 'Antihypertensive',
             'Atorvastatin': 'Statin', 'Rosuvastatin': 'Statin', 'Pravastatin': 'Statin', 'Levothyroxine': 'Thyroid',
             'Sertraline': 'Antidepressant', 'Escitalopram': 'Antidepressant'}
    otc = {'Analgesic', 'Antihistamine', 'Acid Reducer', 'Supplement'}
    parsed = {}
    for p in prod:
        mm = re.match(r'^(.*?) ([\d.]+)(mg|mcg|IU) (\w+) - (\d+) count$', p['ProductName'])
        parsed[p['ProductID']] = mm.groups() if mm else (p['ProductName'], '1', 'mg', 'tablet', '30')
    ingr = sorted({g[0] for g in parsed.values()})
    ing_id = {n: i for i, n in enumerate(ingr, 1)}
    cls = {n: klass.get(n, 'Supplement') for n in ingr}
    out.append(tbl('ActiveIngredients', 'IngredientID', ['IngredientID int', 'IngredientName nvarchar(50)',
                                                         'TherapeuticClass varchar(30)', 'RequiresPrescription bit'],
                   [[ing_id[n], n, cls[n], cls[n] not in otc] for n in ingr], unique=['IngredientName'],
                   purpose='Active pharmaceutical ingredients and their therapeutic class.'))
    out.append(tbl('ProductFormulations', 'FormulationID', ['FormulationID int', 'ProductID int', 'IngredientID int',
                                                            'StrengthValue decimal(10,2)', 'StrengthUnit varchar(5)'],
                   [[i, pid, ing_id[g[0]], float(g[1]), g[2]] for i, (pid, g) in enumerate(sorted(parsed.items()), 1)],
                   fks=[('ProductID', 'Products', 'ProductID'), ('IngredientID', 'ActiveIngredients', 'IngredientID')],
                   unique=['ProductID, IngredientID'], checks=['StrengthValue > 0'],
                   purpose='Recipe of each product: one active ingredient and its strength per tablet.'))
    shelf = {pid: rng.choice([24, 36]) for pid in parsed}
    out.append(tbl('ProductDetails', 'ProductID', ['ProductID int', 'DosageForm varchar(20)', 'TabletsPerPack int',
                                                   'StorageCondition varchar(30)', 'ShelfLifeMonths int'],
                   [[pid, g[3].capitalize(), int(g[4]), 'Store at 15-25 C', shelf[pid]] for pid, g in sorted(parsed.items())],
                   fks=[('ProductID', 'Products', 'ProductID')], checks=['TabletsPerPack > 0', 'ShelfLifeMonths > 0'],
                   purpose='Packaging and storage details (1:1 with products).'))
    emp = employees(rng, 'Employees', 'WarehouseID', 'Warehouses', [w['WarehouseID'] for w in wh], 'Site Director',
                    ['QA Analyst', 'QA Analyst', 'QA Manager', 'Warehouse Associate', 'Inventory Controller'],
                    per_loc=(2, 4), company='novacrest.example.com')
    out.append(emp)
    analysts = [e[0] for e in emp['rows'] if e[5] == 'QA Analyst'] or [1]
    managers = [e[0] for e in emp['rows'] if e[5] == 'QA Manager'] or [1]
    tests = [('Assay', 95, 105, '%'), ('Dissolution', 80, 100, '%'), ('Content Uniformity', 0, 15, 'AV'),
             ('Microbial Limits', 0, 1000, 'cfu/g')]
    qt, rel, last_test = [], [], {}
    for b in batches:
        t0 = ts(b['ProducedAt'])
        n = 4 if b['Status'] == 'Closed' else rng.randint(2, 4) if b['Status'] == 'Open' else rng.randint(0, 1)
        fail_one = b['Status'] == 'Open' and rng.random() < 0.3
        when = t0
        for k, (tt, lo, hi, unit) in enumerate(tests[:n]):
            when = when + timedelta(hours=rng.randint(6, 60))
            fail = fail_one and k == n - 1
            if tt == 'Assay':
                v = rng.uniform(96.5, 103.5) if not fail else rng.choice([rng.uniform(90, 94.5), rng.uniform(105.5, 108)])
            elif tt == 'Dissolution':
                v = rng.uniform(84, 99) if not fail else rng.uniform(70, 79)
            elif tt == 'Content Uniformity':
                v = rng.uniform(2, 12) if not fail else rng.uniform(15.5, 20)
            else:
                v = float(rng.randint(10, 600)) if not fail else float(rng.randint(1100, 2500))
            qt.append([len(qt) + 1, b['BatchID'], tt, round(v, 2), float(lo), float(hi), unit, 'Fail' if fail else 'Pass',
                       when, rng.choice(analysts)])
        last_test[b['BatchID']] = when
    out.append(tbl('QualityTests', 'QualityTestID', ['QualityTestID int', 'BatchID int', 'TestType varchar(20)',
                                                     'ResultValue decimal(10,2)', 'LowerLimit decimal(10,2)',
                                                     'UpperLimit decimal(10,2)', 'Unit varchar(6)', 'TestResult varchar(4)',
                                                     'TestedAt datetime2(3)', 'AnalystEmployeeID int'], qt,
                   fks=[('BatchID', 'Batches', 'BatchID'), ('AnalystEmployeeID', 'Employees', 'EmployeeID')],
                   unique=['BatchID, TestType'],
                   checks=["TestResult IN ('Pass','Fail')", 'UpperLimit >= LowerLimit',
                           "(TestResult = 'Pass' AND ResultValue BETWEEN LowerLimit AND UpperLimit) OR "
                           "(TestResult = 'Fail' AND (ResultValue < LowerLimit OR ResultValue > UpperLimit))"],
                   purpose='Quality-control results. Closed batches passed all four tests; Open batches are mid-testing '
                           '(some with a failure under investigation); Pending batches have at most one test.'))
    for b in batches:
        if b['Status'] == 'Closed':
            r = last_test[b['BatchID']].date() + timedelta(days=rng.randint(1, 3))
            rel.append([len(rel) + 1, b['BatchID'], r, rng.choice(managers),
                        add_months(d(b['ManufactureDate']), shelf[b['ProductID']])])
    out.append(tbl('BatchReleases', 'ReleaseID', ['ReleaseID int', 'BatchID int', 'ReleaseDate date',
                                                  'ReleasedByEmployeeID int', 'ExpiryDate date'], rel,
                   fks=[('BatchID', 'Batches', 'BatchID'), ('ReleasedByEmployeeID', 'Employees', 'EmployeeID')],
                   unique=['BatchID'], checks=['ExpiryDate > ReleaseDate'],
                   purpose='QA release of Closed batches, signed by a QA Manager after the last test. '
                           'expiry_date = manufacture_date + the product shelf life. Only released batches hold inventory.'))
    released = [r[1] for r in rel]
    recalled = set(rng.sample(released, 4))
    reasons = ['Label misprint on carton', 'Out-of-specification stability result', 'Foreign particulate complaint',
               'Seal integrity defect']
    out.append(tbl('Recalls', 'RecallID', ['RecallID int', 'BatchID int', 'RecallDate date', 'RecallClass varchar(3)',
                                           'Reason nvarchar(80)', 'RecallStatus varchar(10)'],
                   [[i, b, rand_date(rng, date(2024, 10, 1), date(2025, 1, 5)), rng.choice(['II', 'III']), reasons[i - 1],
                     rng.choice(['Ongoing', 'Completed'])] for i, b in enumerate(sorted(recalled), 1)],
                   fks=[('BatchID', 'Batches', 'BatchID')], unique=['BatchID'],
                   checks=["RecallClass IN ('I','II','III')", "RecallStatus IN ('Ongoing','Completed')"],
                   purpose='Voluntary batch recalls. Stock of a recalled batch is quarantined and never sold.'))
    kinds = [('Pharmacy', '{b} Pharmacy'), ('Hospital', '{c} General Hospital'), ('Wholesaler', '{b} Health Wholesale'),
             ('Clinic', '{b} Family Clinic')]
    custs = []
    for i in range(1, 81):
        kind, pat = kinds[i % 4]
        c = CITIES[(i * 7) % len(CITIES)]
        name = pat.format(b=BRANDS[(i * 3) % len(BRANDS)], c=c)
        if any(x[1] == name for x in custs):
            name = f'{name} {c}'
        custs.append([i, name, kind, c, STATE[c], f'PL-{40000 + i * 37}'])
    out.append(tbl('Customers', 'CustomerID', ['CustomerID int', 'CustomerName nvarchar(80)', 'CustomerType varchar(12)',
                                               'City nvarchar(50)', 'State varchar(2)', 'LicenseNumber varchar(12)'], custs,
                   unique=['CustomerName', 'LicenseNumber'],
                   checks=["CustomerType IN ('Pharmacy','Hospital','Wholesaler','Clinic')"],
                   purpose='Licensed buyers of finished product.'))
    stock = defaultdict(dict)
    for r in inv:
        if r['BatchID'] not in recalled and r['QuantityOnHand'] > 0:
            stock[r['WarehouseID']][r['BatchID']] = r['QuantityOnHand']
    cost = {p['ProductID']: p['StandardCost'] for p in prod}
    prod_of = {b['BatchID']: b['ProductID'] for b in batches}
    so, sol = [], []
    for i in range(1, 301):
        w = rng.choice([w for w in stock if stock[w]])
        st = rng.choices(['Shipped', 'Open', 'Cancelled'], [85, 10, 5])[0]
        so.append([i, rng.randint(1, 80), w, f'SO-2025-{i:05d}', rand_date(rng, date(2025, 1, 11), date(2025, 3, 31)), st])
        for b in rng.sample(sorted(stock[w]), min(len(stock[w]), rng.randint(1, 3))):
            left = stock[w][b]
            if left <= 0:
                continue
            q = rng.randint(1, min(left, 120))
            if st != 'Cancelled':
                stock[w][b] -= q
            sol.append([len(sol) + 1, i, b, q, money(cost[prod_of[b]] * rng.uniform(1.4, 1.8))])
    have = {l[1] for l in sol}
    so = [s for s in so if s[0] in have]
    out.append(tbl('SalesOrders', 'SalesOrderID', ['SalesOrderID int', 'CustomerID int', 'WarehouseID int',
                                                   'OrderReference varchar(15)', 'OrderDate date', 'OrderStatus varchar(10)'], so,
                   fks=[('CustomerID', 'Customers', 'CustomerID'), ('WarehouseID', 'Warehouses', 'WarehouseID')],
                   unique=['OrderReference'], checks=["OrderStatus IN ('Shipped','Open','Cancelled')"],
                   purpose='Customer orders placed after the 2025-01-10 inventory count, shipped from one warehouse.'))
    out.append(tbl('SalesOrderLines', 'SalesOrderLineID', ['SalesOrderLineID int', 'SalesOrderID int', 'BatchID int',
                                                           'QuantityPacks int', 'UnitPrice decimal(12,2)'], sol,
                   fks=[('SalesOrderID', 'SalesOrders', 'SalesOrderID'), ('BatchID', 'Batches', 'BatchID')],
                   unique=['SalesOrderID, BatchID'], checks=['QuantityPacks > 0', 'UnitPrice > 0'],
                   purpose='Order lines pick a specific batch held at the order warehouse. Shipped and Open quantities per '
                           'batch and warehouse never exceed the counted quantity_on_hand; recalled batches are never picked.'))
    logs = []
    for w in wh:
        for k in range(52):
            when = datetime(2024, 1, 3, 6, 0) + timedelta(days=7 * k, minutes=rng.randint(0, 600))
            t = round(rng.gauss(20.5, 1.6), 1)
            if rng.random() < 0.012:
                t = round(rng.choice([rng.uniform(26, 29), rng.uniform(11, 14)]), 1)
            logs.append([len(logs) + 1, w['WarehouseID'], when, t, float(rng.randint(30, 60)), t < 15 or t > 25])
    out.append(tbl('TemperatureLogs', 'TemperatureLogID', ['TemperatureLogID int', 'WarehouseID int',
                                                           'ReadingAt datetime2(3)', 'TemperatureC decimal(5,1)',
                                                           'HumidityPercent decimal(5,1)', 'IsExcursion bit'], logs,
                   fks=[('WarehouseID', 'Warehouses', 'WarehouseID')], unique=['WarehouseID, ReadingAt'],
                   purpose='Weekly warehouse readings for 2024. is_excursion is true when the temperature is outside 15-25 C.'))
    out.append(status_history(rng, 'BatchStatusHistory', 'Batches', 'BatchID', batches, 'Status', 'ProducedAt',
                              meaning='Closed means released by QA.'))
    return out


# ---------------------------------------------------------------------------
# Healthcare: AmeriMed Healthcare
# ---------------------------------------------------------------------------
def healthcare(m, rng):
    pats, docs, encs = rows(m, 'Patients'), rows(m, 'Doctors'), rows(m, 'Encounters')
    out = []
    clinics = [[i, f'AmeriMed {c} Family Clinic', f'CL-{i:03d}', c, STATE[c], REGION_OF[c],
                rand_date(rng, date(2005, 1, 1), date(2020, 12, 31))] for i, c in enumerate(CITIES, 1)]
    out.append(tbl('Clinics', 'ClinicID', ['ClinicID int', 'ClinicName nvarchar(80)', 'ClinicCode varchar(10)',
                                           'City nvarchar(50)', 'State varchar(2)', 'Region varchar(10)', 'OpenedDate date'],
                   clinics, unique=['ClinicCode'], purpose='Primary-care clinics, one per city.'))
    clinics_in = defaultdict(list)
    for c in clinics:
        clinics_in[c[5]].append(c[0])
    region = {p['PatientID']: p['Region'] for p in pats}
    doc_regions = defaultdict(Counter)
    for e in encs:
        doc_regions[e['DoctorID']][region[e['PatientID']]] += 1
    assign, doc_clinics = [], defaultdict(list)
    for doc in docs:
        reg = doc_regions[doc['DoctorID']].most_common(1)[0][0] if doc_regions[doc['DoctorID']] else 'North'
        primary = rng.choice(clinics_in[reg])
        assign.append([len(assign) + 1, doc['DoctorID'], primary, rand_date(rng, date(2012, 1, 1), date(2022, 12, 31)), True])
        doc_clinics[doc['DoctorID']].append(primary)
        if rng.random() < 0.3:
            extra = rng.choice([c for c in clinics_in[reg] if c != primary] or [c[0] for c in clinics if c[0] != primary])
            assign.append([len(assign) + 1, doc['DoctorID'], extra, rand_date(rng, date(2018, 1, 1), date(2023, 12, 31)), False])
            doc_clinics[doc['DoctorID']].append(extra)
    out.append(tbl('DoctorClinicAssignments', 'AssignmentID', ['AssignmentID int', 'DoctorID int', 'ClinicID int',
                                                               'StartDate date', 'IsPrimary bit'], assign,
                   fks=[('DoctorID', 'Doctors', 'DoctorID'), ('ClinicID', 'Clinics', 'ClinicID')],
                   unique=['DoctorID, ClinicID'],
                   purpose='Where doctors practise. Every doctor has one primary clinic; about 30% also cover a second.'))
    demo, age = [], {}
    for p in pats:
        dob = rand_date(rng, date(1938, 1, 1), date(2010, 12, 31))
        age[p['PatientID']] = 2024 - dob.year
        demo.append([p['PatientID'], dob, rng.choice(['Female', 'Male']),
                     rng.choices(['English', 'Spanish', 'Vietnamese', 'Mandarin'], [84, 11, 3, 2])[0],
                     f'+1-555-{rng.randint(1000, 9999)}'])
    out.append(tbl('PatientDemographics', 'PatientID', ['PatientID int', 'DateOfBirth date', 'Sex varchar(6)',
                                                        'PreferredLanguage varchar(12)', 'Phone varchar(20)'], demo,
                   fks=[('PatientID', 'Patients', 'PatientID')], checks=["Sex IN ('Female','Male')"],
                   purpose='Patient demographics (1:1 with patients). All synthetic.'))
    out.append(addresses(rng, 'PatientAddresses', 'PatientID', 'Patients',
                         {p['PatientID']: rng.choice(CITIES_IN[p['Region']]) for p in pats}))
    payers = [(1, 'Summit Health Plan', 'Commercial'), (2, 'Blue Heron Health', 'Commercial'),
              (3, 'Prairie Care Plan', 'Commercial'), (4, 'Granite Mutual Health', 'Commercial'),
              (5, 'Medicare', 'Government'), (6, 'Medicaid', 'Government'), (7, 'Lakeview Medicare Advantage', 'Commercial')]
    out.append(tbl('InsurancePayers', 'PayerID', ['PayerID int', 'PayerName nvarchar(60)', 'PayerType varchar(12)'],
                   [list(p) for p in payers], unique=['PayerName'], checks=["PayerType IN ('Commercial','Government')"],
                   purpose='Insurers. Medicare and Medicaid are government programmes; the rest are fictional plans.'))
    cov = []
    for p in pats:
        if rng.random() < 0.08:
            continue                                      # uninsured: self-pay
        pid = p['PatientID']
        plan = rng.choice([5, 7]) if age[pid] >= 65 else rng.choices([1, 2, 3, 4, 6], [25, 25, 20, 15, 15])[0]
        start = rand_date(rng, date(2016, 1, 1), date(2023, 6, 30))
        if rng.random() < 0.1 and age[pid] < 65:
            cov.append([len(cov) + 1, pid, plan, f'M{rng.randint(10 ** 8, 10 ** 9 - 1)}', start, date(2024, 6, 30)])
            plan = rng.choice([x for x in (1, 2, 3, 4) if x != plan])
            start = date(2024, 7, 1)
        cov.append([len(cov) + 1, pid, plan, f'M{rng.randint(10 ** 8, 10 ** 9 - 1)}', start, None])
    out.append(tbl('PatientCoverages', 'CoverageID', ['CoverageID int', 'PatientID int', 'PayerID int',
                                                      'MemberNumber varchar(12)', 'StartDate date', 'EndDate date ?'], cov,
                   fks=[('PatientID', 'Patients', 'PatientID'), ('PayerID', 'InsurancePayers', 'PayerID')],
                   unique=['MemberNumber'], checks=['EndDate IS NULL OR EndDate >= StartDate'],
                   purpose='Insurance coverage periods. About 8% of patients are uninsured (self-pay). Some switched plan '
                           'on 2024-07-01, so match coverage to the encounter date.'))
    appts, enc_clinic = [], {}
    for e in encs:
        c = rng.choice(doc_clinics[e['DoctorID']])
        enc_clinic[e['EncounterID']] = c
        appts.append([0, e['PatientID'], e['DoctorID'], c, ts(e['StartedAt']) - timedelta(minutes=rng.randint(0, 20)),
                      'Telehealth' if e['EncounterType'] == 'C' else 'InPerson', 'Completed', e['EncounterID']])
    for _ in range(75):
        dname = rng.choice(docs)['DoctorID']
        when = datetime(2024, 1, 2, 8) + timedelta(days=rng.randint(0, 360), minutes=15 * rng.randint(0, 36))
        appts.append([0, rng.choice(pats)['PatientID'], dname, rng.choice(doc_clinics[dname]), when,
                      rng.choice(['InPerson', 'InPerson', 'Telehealth']), rng.choice(['NoShow', 'Cancelled']), None])
    appts.sort(key=lambda a: a[4])
    for i, a in enumerate(appts, 1):
        a[0] = i
    out.append(tbl('Appointments', 'AppointmentID', ['AppointmentID int', 'PatientID int', 'DoctorID int', 'ClinicID int',
                                                     'ScheduledAt datetime2(3)', 'VisitMode varchar(10)',
                                                     'AppointmentStatus varchar(10)', 'EncounterID int ?'], appts,
                   fks=[('PatientID', 'Patients', 'PatientID'), ('DoctorID', 'Doctors', 'DoctorID'),
                        ('ClinicID', 'Clinics', 'ClinicID'), ('EncounterID', 'Encounters', 'EncounterID')],
                   checks=["AppointmentStatus IN ('Completed','NoShow','Cancelled')", "VisitMode IN ('InPerson','Telehealth')",
                           "(AppointmentStatus = 'Completed' AND EncounterID IS NOT NULL) OR "
                           "(AppointmentStatus <> 'Completed' AND EncounterID IS NULL)"],
                   purpose='Scheduled visits. Every encounter has exactly one Completed appointment at one of the doctor\'s '
                           'clinics; NoShow and Cancelled appointments have no encounter.'))
    dx = [('Z00.00', 'General adult medical exam', 'Preventive'), ('I10', 'Essential hypertension', 'Cardiovascular'),
          ('E11.9', 'Type 2 diabetes without complications', 'Endocrine'), ('E78.5', 'Hyperlipidemia, unspecified', 'Endocrine'),
          ('J06.9', 'Acute upper respiratory infection', 'Respiratory'), ('J45.909', 'Asthma, uncomplicated', 'Respiratory'),
          ('J30.9', 'Allergic rhinitis', 'Respiratory'), ('M54.50', 'Low back pain', 'Musculoskeletal'),
          ('M25.561', 'Pain in right knee', 'Musculoskeletal'), ('F41.1', 'Generalized anxiety disorder', 'Mental Health'),
          ('F32.A', 'Depression, unspecified', 'Mental Health'), ('K21.9', 'Gastro-esophageal reflux disease', 'Digestive'),
          ('N39.0', 'Urinary tract infection', 'Genitourinary'), ('E03.9', 'Hypothyroidism, unspecified', 'Endocrine'),
          ('E66.9', 'Obesity, unspecified', 'Endocrine'), ('G47.00', 'Insomnia, unspecified', 'Neurological'),
          ('R51.9', 'Headache, unspecified', 'Neurological'), ('L30.9', 'Dermatitis, unspecified', 'Skin'),
          ('H10.9', 'Conjunctivitis, unspecified', 'Eye'), ('Z23', 'Encounter for immunization', 'Preventive')]
    out.append(tbl('Diagnoses', 'DiagnosisID', ['DiagnosisID int', 'DiagnosisCode varchar(8)', 'Description nvarchar(60)',
                                                'BodySystem varchar(20)'],
                   [[i, *x] for i, x in enumerate(dx, 1)], unique=['DiagnosisCode'],
                   purpose='Common outpatient diagnoses with ICD-10-CM codes.'))
    ed = []
    for e in encs:
        picks = rng.sample(range(1, len(dx) + 1), rng.choices([1, 2, 3], [50, 35, 15])[0])
        for rank, dxid in enumerate(picks, 1):
            ed.append([len(ed) + 1, e['EncounterID'], dxid, rank])
    out.append(tbl('EncounterDiagnoses', 'EncounterDiagnosisID', ['EncounterDiagnosisID int', 'EncounterID int',
                                                                  'DiagnosisID int', 'DiagnosisRank int'], ed,
                   fks=[('EncounterID', 'Encounters', 'EncounterID'), ('DiagnosisID', 'Diagnoses', 'DiagnosisID')],
                   unique=['EncounterID, DiagnosisID', 'EncounterID, DiagnosisRank'], checks=['DiagnosisRank BETWEEN 1 AND 3'],
                   purpose='One to three coded diagnoses per encounter; rank 1 is the primary diagnosis.'))
    vit = []
    for e in encs:
        if e['EncounterType'] != 'C':
            sbp = rng.randint(104, 158)
            vit.append([len(vit) + 1, e['EncounterID'], ts(e['StartedAt']) + timedelta(minutes=rng.randint(3, 12)), sbp,
                        rng.randint(62, min(98, sbp - 30)), rng.randint(56, 102), round(rng.uniform(36.2, 37.6), 1),
                        round(rng.uniform(48, 120), 1)])
    out.append(tbl('Vitals', 'VitalID', ['VitalID int', 'EncounterID int', 'RecordedAt datetime2(3)', 'SystolicBp int',
                                         'DiastolicBp int', 'HeartRate int', 'TemperatureC decimal(4,1)', 'WeightKg decimal(5,1)'],
                   vit, fks=[('EncounterID', 'Encounters', 'EncounterID')], unique=['EncounterID'],
                   checks=['SystolicBp > DiastolicBp', 'HeartRate BETWEEN 30 AND 220'],
                   purpose='Vital signs taken at in-person encounters (types A and B). Telehealth (C) has none.'))
    claims = []
    by_patient = defaultdict(list)
    for c in cov:
        by_patient[c[1]].append(c)
    for e in encs:
        if e['Status'] != 'Closed':
            continue
        day = d(e['EncounterDate'])
        live = [c for c in by_patient[e['PatientID']] if c[4] <= day and (c[5] is None or day <= c[5])]
        if not live:
            continue
        c = live[0]
        sub = day + timedelta(days=rng.randint(1, 5))
        st = rng.choices(['Paid', 'Denied', 'Submitted'], [88, 6, 6])[0]
        charge = e['Charge']
        if st == 'Paid':
            allowed = money(charge * rng.uniform(0.55, 0.85))
            resp = 0.0 if c[2] == 6 else money(min(allowed, rng.choice([20, 25, 30, 40])))
            claims.append([0, e['EncounterID'], c[0], f'CLM-{e["EncounterID"]:07d}', charge, allowed, money(allowed - resp),
                           resp, st, sub, sub + timedelta(days=rng.randint(7, 30))])
        elif st == 'Denied':
            claims.append([0, e['EncounterID'], c[0], f'CLM-{e["EncounterID"]:07d}', charge, 0.0, 0.0, charge, st, sub,
                           sub + timedelta(days=rng.randint(7, 30))])
        else:
            claims.append([0, e['EncounterID'], c[0], f'CLM-{e["EncounterID"]:07d}', charge, None, None, None, st, sub, None])
    for i, c in enumerate(claims, 1):
        c[0] = i
    out.append(tbl('Claims', 'ClaimID', ['ClaimID int', 'EncounterID int', 'CoverageID int', 'ClaimNumber varchar(12)',
                                         'BilledAmount decimal(12,2)', 'AllowedAmount decimal(12,2) ?',
                                         'PaidAmount decimal(12,2) ?', 'PatientResponsibility decimal(12,2) ?',
                                         'ClaimStatus varchar(10)', 'SubmittedDate date', 'AdjudicatedDate date ?'], claims,
                   fks=[('EncounterID', 'Encounters', 'EncounterID'), ('CoverageID', 'PatientCoverages', 'CoverageID')],
                   unique=['EncounterID', 'ClaimNumber'],
                   checks=["ClaimStatus IN ('Paid','Denied','Submitted')", 'BilledAmount >= 0',
                           'AllowedAmount IS NULL OR AllowedAmount <= BilledAmount',
                           'AdjudicatedDate IS NULL OR AdjudicatedDate >= SubmittedDate'],
                   purpose='Insurance claims for Closed encounters of insured patients, using the coverage active on the '
                           'encounter date. billed_amount = the encounter charge. Paid: allowed = paid + patient_responsibility. '
                           'Denied: the patient owes the full charge. Submitted: not yet adjudicated.'))
    out.append(status_history(rng, 'EncounterStatusHistory', 'Encounters', 'EncounterID', encs, 'Status', 'StartedAt',
                              meaning='Closed means documented and coded.'))
    return out


# ---------------------------------------------------------------------------
# Oil & Gas: Permian Ridge Energy
# ---------------------------------------------------------------------------
def oil(m, rng):
    sites, carriers, prod = rows(m, 'Sites'), rows(m, 'Carriers'), rows(m, 'Products')
    ships, items = rows(m, 'Shipments'), rows(m, 'ShipmentItems')
    out = []
    sd = []
    for s in sites:
        c = city_in(s['SiteName'])
        kind = 'Terminal' if s['SiteName'].endswith('Terminal') else 'Depot'
        sd.append([s['SiteID'], c, STATE[c], kind, rng.randint(4000, 20000) if kind == 'Terminal' else rng.randint(1500, 6000),
                   rand_date(rng, date(1995, 1, 1), date(2019, 12, 31))])
    out.append(tbl('SiteDetails', 'SiteID', ['SiteID int', 'City nvarchar(50)', 'State varchar(2)', 'SiteType varchar(10)',
                                             'StorageCapacityContainers int', 'OpenedDate date'], sd,
                   fks=[('SiteID', 'Sites', 'SiteID')], checks=["SiteType IN ('Terminal','Depot')",
                                                                'StorageCapacityContainers > 0'],
                   purpose='Location and capacity of each site (1:1 with sites).'))
    kinds = [('Manufacturing', 'Manufacturing'), ('Fleet Services', 'Transportation'), ('Construction', 'Construction'),
             ('Farm Co-op', 'Agriculture'), ('Mining', 'Mining'), ('Machine Works', 'Manufacturing')]
    custs = []
    for i in range(1, 81):
        k = kinds[i % len(kinds)]
        c = CITIES[(i * 11) % len(CITIES)]
        custs.append([i, f'{BRANDS[(i * 7) % len(BRANDS)]} {k[0]} {c}', k[1], c, STATE[c],
                      float(rng.choice([50000, 100000, 250000, 500000])), rng.choice([30, 45, 60])])
    out.append(tbl('Customers', 'CustomerID', ['CustomerID int', 'CustomerName nvarchar(80)', 'Industry varchar(20)',
                                               'City nvarchar(50)', 'State varchar(2)', 'CreditLimit decimal(12,2)',
                                               'PaymentTermsDays int'], custs, unique=['CustomerName'],
                   checks=['CreditLimit > 0', 'PaymentTermsDays IN (30, 45, 60)'],
                   purpose='Industrial buyers of packaged lubricants.'))
    dl, delivered, cust_of = [], {}, {}
    names = [f'{f} {l}' for f in FIRST for l in LAST]
    for s in ships:
        dispatched = ts(s['DispatchedAt'])
        dest, cust = None, None
        if s['ShipmentType'] == 'C':
            dest = rng.choice([x['SiteID'] for x in sites if x['SiteID'] != s['SiteID']])
        else:
            cust = rng.randint(1, 80)
            cust_of[s['ShipmentID']] = cust
        when = dispatched + timedelta(hours=rng.randint(10, 96)) if s['Status'] == 'Closed' else None
        if when:
            delivered[s['ShipmentID']] = when
        dl.append([len(dl) + 1, s['ShipmentID'], cust, dest, when, rng.choice(names) if when else None,
                   (rng.choices(['Good', 'Minor damage'], [96, 4])[0]) if when else None])
    out.append(tbl('ShipmentDeliveries', 'DeliveryID', ['DeliveryID int', 'ShipmentID int', 'CustomerID int ?',
                                                        'DestinationSiteID int ?', 'DeliveredAt datetime2(3) ?',
                                                        'ReceivedBy nvarchar(60) ?', 'DeliveryCondition varchar(15) ?'], dl,
                   fks=[('ShipmentID', 'Shipments', 'ShipmentID'), ('CustomerID', 'Customers', 'CustomerID'),
                        ('DestinationSiteID', 'Sites', 'SiteID')], unique=['ShipmentID'],
                   checks=['(CustomerID IS NULL AND DestinationSiteID IS NOT NULL) OR (CustomerID IS NOT NULL AND DestinationSiteID IS NULL)'],
                   purpose='Where each shipment goes. Terminal transfers (type C) go to another site; contract (A) and '
                           'spot (B) deliveries go to a customer. Only Closed shipments are delivered.'))
    vehicles, drivers = [], []
    caps = {'Box Truck': 60, 'Flatbed': 120, 'Tractor-Trailer': 400}
    for c in carriers:
        for vt in ['Box Truck', 'Flatbed', 'Tractor-Trailer']:
            vehicles.append([len(vehicles) + 1, c['CarrierID'], f'{rng.choice(list(STATE.values()))}-{rng.randint(1000, 9999)}-'
                             f'{chr(65 + rng.randint(0, 25))}{chr(65 + rng.randint(0, 25))}', vt, caps[vt], rng.randint(2014, 2024)])
        for _ in range(3):
            f, l = person_name(rng)
            drivers.append([len(drivers) + 1, c['CarrierID'], f, l, rng.choice(['CDL-A', 'CDL-B']), rng.random() < 0.6,
                            rand_date(rng, date(2010, 1, 1), date(2023, 12, 31))])
    out.append(tbl('Vehicles', 'VehicleID', ['VehicleID int', 'CarrierID int', 'PlateNumber varchar(12)',
                                             'VehicleType varchar(16)', 'CapacityContainers int', 'ModelYear int'], vehicles,
                   fks=[('CarrierID', 'Carriers', 'CarrierID')], unique=['PlateNumber'], checks=['CapacityContainers > 0'],
                   purpose='Carrier fleet: each carrier runs a box truck, a flatbed and a tractor-trailer.'))
    out.append(tbl('Drivers', 'DriverID', ['DriverID int', 'CarrierID int', 'FirstName nvarchar(40)', 'LastName nvarchar(40)',
                                           'LicenseClass varchar(6)', 'HazmatEndorsed bit', 'HireDate date'], drivers,
                   fks=[('CarrierID', 'Carriers', 'CarrierID')], checks=["LicenseClass IN ('CDL-A','CDL-B')"],
                   purpose='Carrier drivers.'))
    veh_of, drv_of = defaultdict(list), defaultdict(list)
    for v in vehicles:
        veh_of[v[1]].append(v)
    for dr in drivers:
        drv_of[dr[1]].append(dr[0])
    sa = []
    for s in ships:
        fits = [v for v in veh_of[s['CarrierID']] if v[4] >= s['UnitCount']]
        sa.append([len(sa) + 1, s['ShipmentID'], min(fits, key=lambda v: v[4])[0], rng.choice(drv_of[s['CarrierID']])])
    out.append(tbl('ShipmentAssignments', 'AssignmentID', ['AssignmentID int', 'ShipmentID int', 'VehicleID int',
                                                           'DriverID int'], sa,
                   fks=[('ShipmentID', 'Shipments', 'ShipmentID'), ('VehicleID', 'Vehicles', 'VehicleID'),
                        ('DriverID', 'Drivers', 'DriverID')], unique=['ShipmentID'],
                   purpose='Vehicle and driver for each shipment, always from the shipment\'s carrier. The vehicle is the '
                           'smallest one whose capacity covers the unit_count.'))
    specs = []
    for p in prod:
        base, pack = p['ProductName'].rsplit(' - ', 1)
        line = next(x for x in ['Compressor Oil', 'Engine Oil', 'Gear Oil', 'Hydraulic Oil', 'Transmission Fluid',
                                'Turbine Oil'] if base.startswith(x))
        specs.append([p['ProductID'], line, base[len(line):].strip(), float(pack.rstrip('L')), 'Not regulated'])
    out.append(tbl('ProductSpecs', 'ProductID', ['ProductID int', 'ProductLine varchar(20)', 'Grade varchar(16)',
                                                 'PackSizeLitres decimal(8,2)', 'HazmatClass varchar(16)'], specs,
                   fks=[('ProductID', 'Products', 'ProductID')], checks=['PackSizeLitres > 0'],
                   purpose='Product line, viscosity grade and pack size (1:1 with products).'))
    ph = []
    for p in prod:
        price = p['PricePerUnit']
        for q, eff in enumerate([date(2024, 1, 1), date(2024, 4, 1), date(2024, 7, 1), date(2024, 10, 1)]):
            ph.append([len(ph) + 1, p['ProductID'], eff, price if q == 3 else money(price * rng.uniform(0.92, 1.03))])
    out.append(tbl('ProductPriceHistory', 'PriceID', ['PriceID int', 'ProductID int', 'EffectiveDate date',
                                                      'ListPricePerUnit decimal(12,2)'], ph,
                   fks=[('ProductID', 'Products', 'ProductID')], unique=['ProductID, EffectiveDate'],
                   checks=['ListPricePerUnit > 0'],
                   purpose='Quarterly list prices for 2024. The 2024-10-01 price equals the current products.price_per_unit. '
                           'Shipment lines keep the price actually charged, which can differ from list.'))
    si = []
    for s in sites:
        for p in rng.sample(prod, 10):
            si.append([len(si) + 1, s['SiteID'], p['ProductID'], rng.randint(0, 900), date(2025, 1, 1)])
    out.append(tbl('SiteInventory', 'SiteInventoryID', ['SiteInventoryID int', 'SiteID int', 'ProductID int',
                                                        'QuantityContainers int', 'SnapshotDate date'], si,
                   fks=[('SiteID', 'Sites', 'SiteID'), ('ProductID', 'Products', 'ProductID')],
                   unique=['SiteID, ProductID'], checks=['QuantityContainers >= 0'],
                   purpose='Containers on hand per site and product on 2025-01-01.'))
    terms = {c[0]: c[6] for c in custs}
    inv, pay = [], []
    for s in ships:
        if s['ShipmentID'] not in cust_of or s['ShipmentID'] not in delivered:
            continue
        cid = cust_of[s['ShipmentID']]
        idate = delivered[s['ShipmentID']].date()
        due = idate + timedelta(days=terms[cid])
        amt = s['ShipmentValue']
        roll = rng.random()
        iid = len(inv) + 1
        if roll < 0.85:
            parts = [amt] if rng.random() < 0.8 else [money(amt * 0.5), money(amt - money(amt * 0.5))]
            status = 'Paid'
        elif roll < 0.93:
            parts, status = [money(amt * rng.uniform(0.3, 0.7))], 'PartiallyPaid'
        else:
            parts, status = [], 'Unpaid'
        for k, a in enumerate(parts):
            pay.append([len(pay) + 1, iid, idate + timedelta(days=rng.randint(10, terms[cid] + 20) + 7 * k), a,
                        rng.choice(['ACH', 'Wire', 'Check'])])
        inv.append([iid, s['ShipmentID'], cid, f'INV-{idate.year}-{iid:05d}', idate, due, amt, status])
    out.append(tbl('Invoices', 'InvoiceID', ['InvoiceID int', 'ShipmentID int', 'CustomerID int', 'InvoiceNumber varchar(15)',
                                             'InvoiceDate date', 'DueDate date', 'InvoiceAmount decimal(12,2)',
                                             'InvoiceStatus varchar(14)'], inv,
                   fks=[('ShipmentID', 'Shipments', 'ShipmentID'), ('CustomerID', 'Customers', 'CustomerID')],
                   unique=['ShipmentID', 'InvoiceNumber'],
                   checks=["InvoiceStatus IN ('Paid','PartiallyPaid','Unpaid')", 'DueDate >= InvoiceDate', 'InvoiceAmount >= 0'],
                   purpose='Customer invoices for delivered (Closed) customer shipments. invoice_amount = shipment_value; '
                           'due_date = invoice_date + the customer payment terms. Status follows the payments received.'))
    out.append(tbl('InvoicePayments', 'PaymentID', ['PaymentID int', 'InvoiceID int', 'PaymentDate date',
                                                    'Amount decimal(12,2)', 'PaymentMethod varchar(6)'], pay,
                   fks=[('InvoiceID', 'Invoices', 'InvoiceID')], checks=['Amount > 0', "PaymentMethod IN ('ACH','Wire','Check')"],
                   purpose='Cash received. Paid invoices: payments sum to invoice_amount. PartiallyPaid: less. Unpaid: none.'))
    cats = [('Spill', 'Container leak during loading'), ('Slip/Trip', 'Wet floor in warehouse aisle'),
            ('Vehicle', 'Forklift contact with racking'), ('Equipment', 'Pump seal failure'), ('Near Miss', 'Unsecured pallet spotted')]
    inc = []
    for i in range(1, 41):
        c = rng.choice(cats)
        sev = 'Low' if c[0] == 'Near Miss' else rng.choices(['Low', 'Medium', 'High'], [60, 30, 10])[0]
        inc.append([i, rng.choice(sites)['SiteID'], rand_date(rng, D2024, date(2024, 12, 31)), c[0], sev,
                    0 if sev == 'Low' else rng.randint(0, 3) if sev == 'Medium' else rng.randint(2, 15), c[1]])
    out.append(tbl('SafetyIncidents', 'IncidentID', ['IncidentID int', 'SiteID int', 'IncidentDate date', 'Category varchar(12)',
                                                     'Severity varchar(6)', 'LostWorkDays int', 'Description nvarchar(80)'], inc,
                   fks=[('SiteID', 'Sites', 'SiteID')], checks=["Severity IN ('Low','Medium','High')", 'LostWorkDays >= 0'],
                   purpose='Health, safety and environment incidents at sites in 2024.'))
    out.append(status_history(rng, 'ShipmentStatusHistory', 'Shipments', 'ShipmentID', ships, 'Status', 'DispatchedAt',
                              times=lambda s: {'Closed': delivered.get(s['ShipmentID'])},
                              meaning='Closed is the delivery time.'))
    return out


# ---------------------------------------------------------------------------
# Retail Supply Chain: Maple & Main Supply Chain
# ---------------------------------------------------------------------------
def retail_supply_chain(m, rng):
    wh, sup, prod = rows(m, 'Warehouses'), rows(m, 'Suppliers'), rows(m, 'Products')
    moves, bal = rows(m, 'StockMovements'), rows(m, 'StockBalances')
    out = []
    emp = employees(rng, 'Employees', 'WarehouseID', 'Warehouses', [w['WarehouseID'] for w in wh], 'Warehouse Manager',
                    ['Inventory Clerk', 'Forklift Operator', 'Picker', 'Receiving Clerk', 'Shift Supervisor'],
                    per_loc=(2, 4), company='maplemain-sc.example.com')
    out.append(emp)
    staff = defaultdict(list)
    for e in emp['rows']:
        staff[e[1]].append(e[0])
    lead = {s['SupplierID']: s['LeadTimeDays'] for s in sup}
    cost = {p['ProductID']: p['UnitCost'] for p in prod}
    bought = [p['ProductID'] for p in prod if p['Sourcing'] == 'Bought']
    po, pol, qi = [], [], []
    for mv in sorted(moves, key=lambda x: x['MovementID']):
        if not (mv['MovementCategory'] == 'A' and mv['SupplierID'] != 50):
            continue
        md = d(mv['MovementDate'])
        od = md - timedelta(days=lead[mv['SupplierID']] + rng.randint(0, 3))
        pid = len(po) + 1
        received = mv['Status'] == 'Closed'
        po.append([pid, mv['SupplierID'], mv['WarehouseID'], f'PO-24-{pid:05d}', od, od + timedelta(days=lead[mv['SupplierID']]),
                   'Received' if received else 'Shipped'])
        unit = money(mv['MovementValue'] / mv['MovedUnits'])
        pol.append([len(pol) + 1, pid, mv['ProductID'], mv['MovedUnits'], unit, mv['MovedUnits'] if received else 0,
                    mv['MovementID']])
        if received:
            defects = rng.choices([0, 0, 0, 1, 2, 5], k=1)[0]
            qi.append([len(qi) + 1, pid, md, min(mv['MovedUnits'], 20), defects, 'Accepted' if defects == 0 else 'AcceptedWithDefects',
                       rng.choice(staff[mv['WarehouseID']])])
    for _ in range(25):
        s = rng.choice([x['SupplierID'] for x in sup if x['SupplierID'] != 50])
        w = rng.choice(wh)['WarehouseID']
        od = rand_date(rng, date(2024, 12, 1), date(2024, 12, 31))
        pid = len(po) + 1
        po.append([pid, s, w, f'PO-24-{pid:05d}', od, od + timedelta(days=lead[s]), 'Confirmed'])
        for p in rng.sample(bought, rng.randint(1, 3)):
            pol.append([len(pol) + 1, pid, p, rng.choice([24, 48, 60, 96, 120]), cost[p], 0, None])
    out.append(tbl('PurchaseOrders', 'PurchaseOrderID', ['PurchaseOrderID int', 'SupplierID int', 'WarehouseID int',
                                                         'PoNumber varchar(12)', 'OrderDate date', 'ExpectedDate date',
                                                         'PoStatus varchar(10)'], po,
                   fks=[('SupplierID', 'Suppliers', 'SupplierID'), ('WarehouseID', 'Warehouses', 'WarehouseID')],
                   unique=['PoNumber'], checks=["PoStatus IN ('Confirmed','Shipped','Received')", 'ExpectedDate >= OrderDate'],
                   purpose='Purchase orders to outside suppliers (never the company plant, supplier 50). '
                           'expected_date = order_date + supplier lead_time_days. Received POs match a Closed supplier receipt.'))
    out.append(tbl('PurchaseOrderLines', 'PoLineID', ['PoLineID int', 'PurchaseOrderID int', 'ProductID int',
                                                      'OrderedUnits int', 'UnitCost decimal(12,2)', 'ReceivedUnits int',
                                                      'ReceiptMovementID int ?'], pol,
                   fks=[('PurchaseOrderID', 'PurchaseOrders', 'PurchaseOrderID'), ('ProductID', 'Products', 'ProductID'),
                        ('ReceiptMovementID', 'StockMovements', 'MovementID')],
                   unique=['PurchaseOrderID, ProductID'],
                   checks=['OrderedUnits > 0', 'ReceivedUnits >= 0', 'ReceivedUnits <= OrderedUnits', 'UnitCost > 0'],
                   purpose='PO lines. receipt_movement_id links a line to the stock movement that received it; '
                           'December 2024 POs are still open and have no receipt.'))
    out.append(tbl('QualityInspections', 'InspectionID', ['InspectionID int', 'PurchaseOrderID int', 'InspectionDate date',
                                                          'SampleSize int', 'DefectsFound int', 'InspectionResult varchar(20)',
                                                          'InspectorEmployeeID int'], qi,
                   fks=[('PurchaseOrderID', 'PurchaseOrders', 'PurchaseOrderID'),
                        ('InspectorEmployeeID', 'Employees', 'EmployeeID')], unique=['PurchaseOrderID'],
                   checks=['SampleSize > 0', 'DefectsFound >= 0', 'DefectsFound <= SampleSize',
                           "InspectionResult IN ('Accepted','AcceptedWithDefects')"],
                   purpose='Goods-in inspection of each received PO by staff at the receiving warehouse.'))
    sp, seen = [], set()
    for line in pol:
        s = po[line[1] - 1][1]
        if (s, line[2]) not in seen:
            seen.add((s, line[2]))
            sp.append([len(sp) + 1, s, line[2], f'S{s:02d}-{line[2]:05d}', money(cost[line[2]] * rng.uniform(0.95, 1.0)),
                       rng.choice([12, 24, 48])])
    out.append(tbl('SupplierProducts', 'SupplierProductID', ['SupplierProductID int', 'SupplierID int', 'ProductID int',
                                                             'SupplierSku varchar(12)', 'ContractUnitCost decimal(12,2)',
                                                             'MinOrderUnits int'], sp,
                   fks=[('SupplierID', 'Suppliers', 'SupplierID'), ('ProductID', 'Products', 'ProductID')],
                   unique=['SupplierID, ProductID', 'SupplierSku'], checks=['ContractUnitCost > 0', 'MinOrderUnits > 0'],
                   purpose='Approved supplier catalogue: which outside supplier sells which Bought product, and at what contract cost.'))
    stores = []
    for i, c in enumerate(CITIES * 2, 1):
        stores.append([i, f'Maple & Main {c} #{1 + (i - 1) // len(CITIES)}', f'ST-{i:03d}', c, REGION_OF[c]])
    out.append(tbl('Stores', 'StoreID', ['StoreID int', 'StoreName nvarchar(80)', 'StoreCode varchar(10)',
                                         'City nvarchar(50)', 'Region varchar(10)'], stores, unique=['StoreCode'],
                   purpose='Maple & Main stores supplied by the warehouses.'))
    reg = {w['WarehouseID']: w['Region'] for w in wh}
    stores_in = defaultdict(list)
    for s in stores:
        stores_in[s[4]].append(s[0])
    dd = [[mv['MovementID'], rng.choice(stores_in[reg[mv['WarehouseID']]])] for mv in moves if mv['MovementCategory'] == 'B']
    out.append(tbl('DispatchDestinations', 'MovementID', ['MovementID int', 'StoreID int'], dd,
                   fks=[('MovementID', 'StockMovements', 'MovementID'), ('StoreID', 'Stores', 'StoreID')],
                   purpose='Destination store of every dispatch movement (category B), always in the warehouse region.'))
    cc = []
    for b in rng.sample(bal, 60):
        sysq = b['QuantityOnHand']
        counted = sysq if rng.random() < 0.7 else max(0, sysq + rng.choice([-3, -2, -1, 1, 2]))
        cc.append([len(cc) + 1, b['WarehouseID'], b['ProductID'], rand_date(rng, date(2025, 1, 2), date(2025, 1, 20)),
                   sysq, counted, rng.choice(staff[b['WarehouseID']])])
    out.append(tbl('CycleCounts', 'CycleCountID', ['CycleCountID int', 'WarehouseID int', 'ProductID int', 'CountDate date',
                                                   'SystemQuantity int', 'CountedQuantity int', 'CountedByEmployeeID int'], cc,
                   fks=[('WarehouseID', 'Warehouses', 'WarehouseID'), ('ProductID', 'Products', 'ProductID'),
                        ('CountedByEmployeeID', 'Employees', 'EmployeeID')], unique=['WarehouseID, ProductID'],
                   checks=['SystemQuantity >= 0', 'CountedQuantity >= 0'],
                   purpose='January 2025 physical counts. system_quantity = stock_balances.quantity_on_hand; '
                           'variance = counted_quantity − system_quantity.'))
    out.append(status_history(rng, 'StockMovementStatusHistory', 'StockMovements', 'MovementID', moves, 'Status', 'MovedAt',
                              meaning='Only Closed movements affect balances.'))
    return out


# ---------------------------------------------------------------------------
# Retail Logistics: Maple & Main Distribution
# ---------------------------------------------------------------------------
def retail_logistics(m, rng):
    cust, carriers = rows(m, 'Customers'), rows(m, 'Carriers')
    ships, pkgs, scans = rows(m, 'Shipments'), rows(m, 'ShipmentPackages'), rows(m, 'TrackingEvents')
    out = []
    locs = sorted({e['LocationName'] for e in scans if e['LocationName'] != 'Recipient address'})
    hubs = []
    for c in CITIES:
        for kind, label in (('Pickup', 'pickup station'), ('Sort', 'sorting hub')):
            hubs.append([len(hubs) + 1, f'{c} {label}', f'{"PU" if kind == "Pickup" else "SH"}-{CITIES.index(c) + 1:03d}',
                         c, STATE[c], REGION_OF[c], kind])
    assert set(locs) <= {h[1] for h in hubs}
    hub_id = {h[1]: h[0] for h in hubs}
    out.append(tbl('Hubs', 'HubID', ['HubID int', 'HubName nvarchar(60)', 'HubCode varchar(8)', 'City nvarchar(50)',
                                     'State varchar(2)', 'Region varchar(10)', 'HubType varchar(8)'], hubs,
                   unique=['HubName', 'HubCode'], checks=["HubType IN ('Pickup','Sort')"],
                   purpose='Pickup stations and sorting hubs. hub_name matches tracking_events.location_name '
                           '(except "Recipient address"), so scans join to hubs by name.'))
    addr = addresses(rng, 'CustomerAddresses', 'CustomerID', 'Customers',
                     {c['CustomerID']: rng.choice(CITIES_IN[c['Region']]) for c in cust}, ('Delivery', 'Billing'))
    out.append(addr)
    deliv_addr = {r[1]: r[0] for r in addr['rows'] if r[2] == 'Delivery'}
    scans_of = defaultdict(list)
    for e in sorted(scans, key=lambda e: e['ScanTime']):
        scans_of[e['PackageID']].append(e)
    pk_of = defaultdict(list)
    for p in pkgs:
        pk_of[p['ShipmentID']].append(p)
    dest = []
    for s in ships:
        first = scans_of[pk_of[s['ShipmentID']][0]['PackageID']][0]['LocationName'] if pk_of[s['ShipmentID']] else None
        dest.append([s['ShipmentID'], hub_id.get(first, 1), deliv_addr[s['CustomerID']]])
    out.append(tbl('ShipmentDestinations', 'ShipmentID', ['ShipmentID int', 'OriginHubID int', 'DeliveryAddressID int'], dest,
                   fks=[('ShipmentID', 'Shipments', 'ShipmentID'), ('OriginHubID', 'Hubs', 'HubID'),
                        ('DeliveryAddressID', 'CustomerAddresses', 'AddressID')],
                   purpose='Route of each shipment (1:1): origin = the pickup station of its first scan; destination = '
                           'the customer\'s Delivery address.'))
    vehicles, drivers = [], []
    for c in carriers:
        for vt, cap in (('Van', 900), ('Box Truck', 4000), ('Tractor-Trailer', 18000)):
            vehicles.append([len(vehicles) + 1, c['CarrierID'], f'LG-{len(vehicles) + 1:05d}', vt, float(cap)])
        for _ in range(3):
            f, l = person_name(rng)
            drivers.append([len(drivers) + 1, c['CarrierID'], f, l, rand_date(rng, date(2012, 1, 1), date(2023, 12, 31))])
    out.append(tbl('Vehicles', 'VehicleID', ['VehicleID int', 'CarrierID int', 'FleetNumber varchar(10)',
                                             'VehicleType varchar(16)', 'CapacityKg decimal(10,2)'], vehicles,
                   fks=[('CarrierID', 'Carriers', 'CarrierID')], unique=['FleetNumber'], checks=['CapacityKg > 0'],
                   purpose='Carrier vehicles: a van, a box truck and a tractor-trailer per carrier.'))
    out.append(tbl('Drivers', 'DriverID', ['DriverID int', 'CarrierID int', 'FirstName nvarchar(40)', 'LastName nvarchar(40)',
                                           'HireDate date'], drivers, fks=[('CarrierID', 'Carriers', 'CarrierID')],
                   purpose='Carrier drivers.'))
    drv = defaultdict(list)
    for dr in drivers:
        drv[dr[1]].append(dr[0])
    ship_of = {s['ShipmentID']: s for s in ships}
    att = []
    for p in pkgs:
        sc = scans_of[p['PackageID']]
        done = [e for e in sc if e['EventStatus'] == 'Delivered']
        if not done:
            continue
        dt = ts(done[0]['ScanTime'])
        prior = ts(sc[sc.index(done[0]) - 1]['ScanTime']) if sc.index(done[0]) else dt - timedelta(days=2)
        car = ship_of[p['ShipmentID']]['CarrierID']
        if rng.random() < 0.12 and dt - timedelta(days=1) > prior:
            att.append([0, p['PackageID'], rng.choice(drv[car]), dt - timedelta(days=1),
                        rng.choice(['CustomerAbsent', 'NoAccess'])])
        att.append([0, p['PackageID'], rng.choice(drv[car]), dt, 'Delivered'])
    att.sort(key=lambda a: (a[3], a[1]))
    for i, a in enumerate(att, 1):
        a[0] = i
    out.append(tbl('DeliveryAttempts', 'AttemptID', ['AttemptID int', 'PackageID int', 'DriverID int',
                                                     'AttemptAt datetime2(3)', 'AttemptOutcome varchar(16)'], att,
                   fks=[('PackageID', 'ShipmentPackages', 'PackageID'), ('DriverID', 'Drivers', 'DriverID')],
                   unique=['PackageID, AttemptAt'], checks=["AttemptOutcome IN ('Delivered','CustomerAbsent','NoAccess')"],
                   purpose='Doorstep attempts for delivered packages, by a driver of the shipment\'s carrier. The Delivered '
                           'attempt time equals the first Delivered scan; about 12% had a failed attempt the day before.'))
    rates = []
    for c in carriers:
        mult = {'Ground': 1.0, 'Express': 1.6, 'Freight': 0.8}[c['ServiceLevel']]
        for lo, hi, base, per in ((0, 10, 6.5, 0.9), (10, 30, 9.0, 0.75), (30, 1000, 14.0, 0.6)):
            rates.append([len(rates) + 1, c['CarrierID'], float(lo), float(hi), money(base * mult), money(per * mult), D2024])
    out.append(tbl('CarrierRates', 'RateID', ['RateID int', 'CarrierID int', 'WeightFromKg decimal(8,2)',
                                              'WeightToKg decimal(8,2)', 'BaseCharge decimal(10,2)', 'PerKgCharge decimal(10,2)',
                                              'EffectiveDate date'], rates,
                   fks=[('CarrierID', 'Carriers', 'CarrierID')], unique=['CarrierID, WeightFromKg'],
                   checks=['WeightToKg > WeightFromKg', 'BaseCharge >= 0', 'PerKgCharge >= 0'],
                   purpose='Carrier rate card for 2024 by weight band (from inclusive, to exclusive). '
                           'Rated cost of a package = base_charge + per_kg_charge × weight_kg.'))
    month_tot = defaultdict(lambda: [0, 0.0])
    for s in ships:
        if s['Status'] == 'Closed':
            k = (s['CarrierID'], d(s['ShipDate']).replace(day=1))
            month_tot[k][0] += 1
            month_tot[k][1] += s['FreightCharge']
    ci = [[i, c, mo, f'CI-{c:03d}-{mo:%Y%m}', n, money(t)] for i, ((c, mo), (n, t)) in enumerate(sorted(month_tot.items()), 1)]
    out.append(tbl('CarrierInvoices', 'CarrierInvoiceID', ['CarrierInvoiceID int', 'CarrierID int', 'InvoiceMonth date',
                                                           'InvoiceNumber varchar(16)', 'ShipmentCount int',
                                                           'InvoiceAmount decimal(12,2)'], ci,
                   fks=[('CarrierID', 'Carriers', 'CarrierID')], unique=['CarrierID, InvoiceMonth', 'InvoiceNumber'],
                   checks=['ShipmentCount > 0', 'InvoiceAmount >= 0'],
                   purpose='Monthly carrier bills. shipment_count and invoice_amount = count and sum of freight_charge of '
                           'the carrier\'s Closed shipments by ship_date month.'))
    claims = []
    for p in rng.sample(pkgs, 30):
        sc = scans_of[p['PackageID']]
        done = [e for e in sc if e['EventStatus'] == 'Delivered']
        if done:
            late = ts(done[0]['ScanTime']).date() > d(p['PromisedDate'])
            ctype = 'Late' if late and rng.random() < 0.6 else 'Damaged'
            when = ts(done[0]['ScanTime']).date() + timedelta(days=rng.randint(1, 10))
        else:
            ctype, when = 'Lost', d(p['PromisedDate']) + timedelta(days=rng.randint(7, 20))
        amount = money(rng.uniform(15, 40)) if ctype == 'Late' else money(p['WeightKg'] * rng.uniform(4, 12))
        claims.append([len(claims) + 1, p['PackageID'], when, ctype, amount,
                       rng.choices(['Approved', 'Rejected', 'Open'], [60, 20, 20])[0]])
    out.append(tbl('PackageClaims', 'ClaimID', ['ClaimID int', 'PackageID int', 'ClaimDate date', 'ClaimType varchar(8)',
                                                'ClaimAmount decimal(10,2)', 'ClaimStatus varchar(8)'], claims,
                   fks=[('PackageID', 'ShipmentPackages', 'PackageID')], unique=['PackageID'],
                   checks=["ClaimType IN ('Late','Damaged','Lost')", "ClaimStatus IN ('Approved','Rejected','Open')", 'ClaimAmount > 0'],
                   purpose='Customer claims. Lost claims are only on packages with no Delivered scan; Late claims only on '
                           'packages delivered after promised_date.'))
    last_done = {}
    for s in ships:
        times = [ts(e['ScanTime']) for p in pk_of[s['ShipmentID']] for e in scans_of[p['PackageID']] if e['EventStatus'] == 'Delivered']
        if times:
            last_done[s['ShipmentID']] = max(times)
    comments = {5: 'Arrived early, great service', 4: 'On time, no issues', 3: 'Fine', 2: 'Box was dented', 1: 'Very late'}
    ratings = []
    for s in ships:
        if s['ShipmentID'] in last_done and rng.random() < 0.35:
            r = rng.choices([5, 4, 3, 2, 1], [40, 35, 12, 8, 5])[0]
            ratings.append([len(ratings) + 1, s['ShipmentID'], r, comments[r],
                            last_done[s['ShipmentID']] + timedelta(hours=rng.randint(2, 72))])
    out.append(tbl('DeliveryRatings', 'RatingID', ['RatingID int', 'ShipmentID int', 'Rating int', 'RatingComment nvarchar(60)',
                                                   'RatedAt datetime2(3)'], ratings,
                   fks=[('ShipmentID', 'Shipments', 'ShipmentID')], unique=['ShipmentID'], checks=['Rating BETWEEN 1 AND 5'],
                   purpose='Customer ratings left after delivery (about a third of delivered shipments).'))

    def times(s):
        all_scans = sorted((ts(e['ScanTime']), e['EventStatus']) for p in pk_of[s['ShipmentID']] for e in scans_of[p['PackageID']])
        transit = [t for t, st in all_scans if st == 'InTransit']
        return {'Pending': ts(s['DispatchedAt']), 'Open': transit[0] if transit else None,
                'Closed': last_done.get(s['ShipmentID'])}
    out.append(status_history(rng, 'ShipmentStatusHistory', 'Shipments', 'ShipmentID', ships, 'Status', 'DispatchedAt',
                              times=times, meaning='Open starts at the first InTransit scan; Closed at the last Delivered scan.'))
    return out


# ---------------------------------------------------------------------------
# E-commerce: Everyday Bazaar
# ---------------------------------------------------------------------------
def ecommerce(m, rng):
    cust, sellers, prod = rows(m, 'Customers'), rows(m, 'Sellers'), rows(m, 'Products')
    orders, items = rows(m, 'Orders'), rows(m, 'OrderItems')
    out = []
    depts = sorted({p['Department'] for p in prod})
    cats = [[i, dname, dname, None] for i, dname in enumerate(depts, 1)]
    leaf = {}
    for p in prod:
        base = p['ProductName'].rsplit(' - ', 1)[0]
        if base not in leaf:
            cats.append([len(cats) + 1, base, p['Department'], depts.index(p['Department']) + 1])
            leaf[base] = len(cats)
    out.append(tbl('Categories', 'CategoryID', ['CategoryID int', 'CategoryName nvarchar(60)', 'Department varchar(20)',
                                                'ParentCategoryID int ?'], cats,
                   fks=[('ParentCategoryID', 'Categories', 'CategoryID')], unique=['CategoryName'],
                   purpose='Category tree: eight departments (parent NULL), each with ten product categories.'))
    brand = {b: rng.choice(BRANDS) for b in leaf}
    out.append(tbl('ProductListings', 'ProductID', ['ProductID int', 'CategoryID int', 'Brand nvarchar(40)', 'Color varchar(10)',
                                                    'ListedDate date', 'IsActive bit'],
                   [[p['ProductID'], leaf[p['ProductName'].rsplit(' - ', 1)[0]], brand[p['ProductName'].rsplit(' - ', 1)[0]],
                     p['ProductName'].rsplit(' - ', 1)[1], rand_date(rng, date(2021, 1, 1), date(2023, 12, 31)), True]
                    for p in prod],
                   fks=[('ProductID', 'Products', 'ProductID'), ('CategoryID', 'Categories', 'CategoryID')],
                   purpose='Catalogue details (1:1 with products): category, brand, color and listing date.'))
    order_of = {o['OrderID']: o for o in orders}
    pairs = sorted({(order_of[i['OrderID']]['SellerID'], i['ProductID']) for i in items})
    out.append(tbl('SellerProducts', 'SellerProductID', ['SellerProductID int', 'SellerID int', 'ProductID int',
                                                         'SellerSku varchar(16)', 'StockUnits int'],
                   [[k, s, p, f'S{s:03d}-P{p:04d}', rng.randint(0, 400)] for k, (s, p) in enumerate(pairs, 1)],
                   fks=[('SellerID', 'Sellers', 'SellerID'), ('ProductID', 'Products', 'ProductID')],
                   unique=['SellerID, ProductID', 'SellerSku'], checks=['StockUnits >= 0'],
                   purpose='Which seller lists which product. Every order line\'s product is listed by the order\'s seller, '
                           'and sellers only list products from their own department.'))
    addr = addresses(rng, 'CustomerAddresses', 'CustomerID', 'Customers',
                     {c['CustomerID']: rng.choice(CITIES_IN[c['Region']]) for c in cust}, ('Shipping', 'Billing'))
    out.append(addr)
    ship_addr = {r[1]: r[0] for r in addr['rows'] if r[2] == 'Shipping'}
    carriers = ['Bazaar Logistics', 'Harbor Parcel', 'Summit Courier']
    shp, delivered = [], {}
    for o in orders:
        if o['OrderStatus'] == 'Pending' or (o['OrderStatus'] == 'Open' and rng.random() < 0.5):
            continue
        placed = ts(o['PlacedAt'])
        method = 'Locker' if o['Note'] == 'Locker pickup' else 'Express' if o['Note'] == 'Express delivery' else 'Standard'
        shipped = placed + timedelta(hours=rng.randint(4, 30))
        done = shipped + timedelta(hours=rng.randint(18, 48) if method == 'Express' else rng.randint(36, 120)) \
            if o['OrderStatus'] == 'Closed' else None
        if done:
            delivered[o['OrderID']] = done
        shp.append([len(shp) + 1, o['OrderID'], ship_addr[o['CustomerID']], rng.choice(carriers), method, shipped, done,
                    'Delivered' if done else 'InTransit'])
    out.append(tbl('Shipments', 'ShipmentID', ['ShipmentID int', 'OrderID int', 'AddressID int', 'CarrierName varchar(20)',
                                               'DeliveryMethod varchar(10)', 'ShippedAt datetime2(3)',
                                               'DeliveredAt datetime2(3) ?', 'ShipmentStatus varchar(10)'], shp,
                   fks=[('OrderID', 'Orders', 'OrderID'), ('AddressID', 'CustomerAddresses', 'AddressID')],
                   unique=['OrderID'],
                   checks=["DeliveryMethod IN ('Standard','Express','Locker')", "ShipmentStatus IN ('Delivered','InTransit')",
                           'DeliveredAt IS NULL OR DeliveredAt > ShippedAt'],
                   purpose='Order shipments to the customer\'s Shipping address. Closed orders are delivered; about half '
                           'of Open orders have shipped; Pending orders have not.'))
    rets, revs = [], []
    titles = {5: 'Excellent', 4: 'Good value', 3: 'Okay', 2: 'Not great', 1: 'Poor quality'}
    for it in items:
        o = order_of[it['OrderID']]
        if o['OrderStatus'] != 'Closed':
            continue
        got = delivered[o['OrderID']]
        returned = rng.random() < 0.03
        if returned:
            q = rng.randint(1, it['Quantity'])
            st = rng.choices(['Refunded', 'Rejected', 'Requested'], [85, 5, 10])[0]
            rets.append([len(rets) + 1, it['OrderItemID'], got + timedelta(hours=rng.randint(12, 24 * 30)), q,
                         rng.choice(['Damaged', 'Wrong item', 'No longer needed', 'Not as described', 'Arrived late']),
                         st, money(q * it['UnitPrice']) if st == 'Refunded' else None])
        if rng.random() < 0.07:
            r = rng.choice([1, 2]) if returned else rng.choices([5, 4, 3, 2, 1], [48, 28, 12, 7, 5])[0]
            revs.append([len(revs) + 1, it['OrderItemID'], it['ProductID'], o['CustomerID'], r, titles[r],
                         (got + timedelta(days=rng.randint(1, 45))).date()])
    out.append(tbl('Returns', 'ReturnID', ['ReturnID int', 'OrderItemID int', 'RequestedAt datetime2(3)', 'ReturnQuantity int',
                                           'ReturnReason varchar(20)', 'ReturnStatus varchar(10)', 'RefundAmount decimal(12,2) ?'],
                   rets, fks=[('OrderItemID', 'OrderItems', 'OrderItemID')], unique=['OrderItemID'],
                   checks=['ReturnQuantity > 0', "ReturnStatus IN ('Refunded','Rejected','Requested')",
                           "(ReturnStatus = 'Refunded' AND RefundAmount IS NOT NULL) OR (ReturnStatus <> 'Refunded' AND RefundAmount IS NULL)"],
                   purpose='Return requests on delivered order lines. Refunded: refund_amount = return_quantity × line unit_price.'))
    out.append(tbl('ProductReviews', 'ReviewID', ['ReviewID int', 'OrderItemID int', 'ProductID int', 'CustomerID int',
                                                  'Rating int', 'ReviewTitle nvarchar(40)', 'ReviewDate date'], revs,
                   fks=[('OrderItemID', 'OrderItems', 'OrderItemID'), ('ProductID', 'Products', 'ProductID'),
                        ('CustomerID', 'Customers', 'CustomerID')], unique=['OrderItemID'],
                   checks=['Rating BETWEEN 1 AND 5'],
                   purpose='Verified-purchase reviews; product and customer always match the reviewed line.'))
    coupons = [('WELCOME10', 'First order discount', 10, date(2024, 1, 1), date(2024, 12, 31)),
               ('NEWYEAR15', 'New year sale', 15, date(2024, 1, 1), date(2024, 1, 7)),
               ('LOVE10', 'Valentine gifts', 10, date(2024, 2, 7), date(2024, 2, 14)),
               ('SPRING12', 'Spring refresh', 12, date(2024, 3, 20), date(2024, 4, 3)),
               ('MOM15', 'Mother\'s Day', 15, date(2024, 5, 5), date(2024, 5, 12)),
               ('BAZAAR20', 'Bazaar Days sale', 20, date(2024, 7, 16), date(2024, 7, 17)),
               ('SCHOOL10', 'Back to school', 10, date(2024, 8, 5), date(2024, 8, 25)),
               ('FALL10', 'Fall favourites', 10, date(2024, 10, 1), date(2024, 10, 14)),
               ('BLACKFRI25', 'Black Friday weekend', 25, date(2024, 11, 29), date(2024, 12, 2)),
               ('HOLIDAY15', 'Holiday rush', 15, date(2024, 12, 3), date(2024, 12, 24))]
    out.append(tbl('Coupons', 'CouponID', ['CouponID int', 'CouponCode varchar(12)', 'Description nvarchar(40)',
                                           'DiscountPercent decimal(5,2)', 'StartDate date', 'EndDate date'],
                   [[i, c, n, float(p), s, e] for i, (c, n, p, s, e) in enumerate(coupons, 1)], unique=['CouponCode'],
                   checks=['DiscountPercent BETWEEN 0 AND 100', 'EndDate >= StartDate'],
                   purpose='Coupon campaigns. WELCOME10 applies only to a customer\'s first order.'))
    first = {}
    for o in sorted(orders, key=lambda o: o['PlacedAt']):
        first.setdefault(o['CustomerID'], o['OrderID'])
    oc = []
    for o in orders:
        od = d(o['OrderDate'])
        live = [i for i, c in enumerate(coupons, 1) if i > 1 and c[3] <= od <= c[4]]
        pick = None
        if first[o['CustomerID']] == o['OrderID'] and rng.random() < 0.4:
            pick = 1
        elif live and rng.random() < (0.6 if 6 in live else 0.25):
            pick = rng.choice(live)
        if pick:
            pct = coupons[pick - 1][2] / 100
            oc.append([len(oc) + 1, o['OrderID'], pick, money(o['OrderTotal'] * pct / (1 - pct))])
    out.append(tbl('OrderCoupons', 'OrderCouponID', ['OrderCouponID int', 'OrderID int', 'CouponID int',
                                                     'DiscountAmount decimal(12,2)'], oc,
                   fks=[('OrderID', 'Orders', 'OrderID'), ('CouponID', 'Coupons', 'CouponID')], unique=['OrderID'],
                   checks=['DiscountAmount >= 0'],
                   purpose='Coupon redeemed on an order (at most one). order_total is already after the discount, so '
                           'pre-discount value = order_total + discount_amount.'))
    rate = {'Electronics': 0.08, 'Books': 0.15, 'Fashion': 0.15, 'Beauty': 0.12, 'Grocery': 0.10,
            'Home & Kitchen': 0.12, 'Sports & Outdoors': 0.12, 'Toys & Games': 0.12}
    dept = {s['SellerID']: s['Department'] for s in sellers}
    gross = defaultdict(float)
    for o in orders:
        if o['OrderStatus'] == 'Closed':
            gross[(o['SellerID'], d(o['OrderDate']).replace(day=1))] += o['OrderTotal']
    po = []
    for (s, mo), g in sorted(gross.items()):
        g = money(g)
        fee = money(g * rate[dept[s]])
        po.append([len(po) + 1, s, mo, g, float(rate[dept[s]] * 100), fee, money(g - fee), add_months(mo, 1).replace(day=15)])
    out.append(tbl('SellerPayouts', 'PayoutID', ['PayoutID int', 'SellerID int', 'PayoutMonth date', 'GrossSales decimal(14,2)',
                                                 'CommissionPercent decimal(5,2)', 'CommissionAmount decimal(12,2)',
                                                 'NetPayout decimal(14,2)', 'PaidDate date'], po,
                   fks=[('SellerID', 'Sellers', 'SellerID')], unique=['SellerID, PayoutMonth'],
                   checks=['GrossSales >= 0', 'CommissionAmount >= 0'],
                   purpose='Monthly marketplace settlements. gross_sales = sum of the seller\'s Closed order_total by order '
                           'month; commission = gross × department rate; net_payout = gross_sales − commission_amount.'))
    out.append(status_history(rng, 'OrderStatusHistory', 'Orders', 'OrderID', orders, 'OrderStatus', 'PlacedAt',
                              times=lambda o: {'Closed': delivered.get(o['OrderID'])},
                              meaning='Closed is the delivery time.'))
    return out


# ---------------------------------------------------------------------------
# Brokerage: Ridgeline Securities
# ---------------------------------------------------------------------------
def brokerage(m, rng):
    clients, secs, accts = rows(m, 'Clients'), rows(m, 'Securities'), rows(m, 'BrokerageAccounts')
    orders, execs = rows(m, 'TradeOrders'), rows(m, 'Executions')
    out = []
    region = {}
    for a in accts:
        region.setdefault(a['ClientID'], a['Region'])
    opened = {a['AccountID']: rand_date(rng, date(2012, 1, 1), date(2023, 9, 30)) for a in accts}
    since = defaultdict(lambda: date(2023, 9, 30))
    for a in accts:
        since[a['ClientID']] = min(since[a['ClientID']], opened[a['AccountID']])
    cp = []
    for c in clients:
        cp.append([c['ClientID'], rand_date(rng, date(1950, 1, 1), date(2002, 12, 31)), f'+1-555-{rng.randint(1000, 9999)}',
                   f'***-**-{rng.randint(1000, 9999)}', 'Verified', rng.choice(['Conservative', 'Moderate', 'Moderate', 'Aggressive']),
                   rng.choice(['Income', 'Growth', 'Balanced', 'Retirement']),
                   rng.choice(['Under 50k', '50k-100k', '100k-250k', 'Over 250k']), since[c['ClientID']]])
    out.append(tbl('ClientProfiles', 'ClientID', ['ClientID int', 'DateOfBirth date', 'Phone varchar(20)',
                                                  'TaxIdMasked varchar(11)', 'KycStatus varchar(10)', 'RiskTolerance varchar(12)',
                                                  'InvestmentObjective varchar(12)', 'AnnualIncomeBand varchar(12)',
                                                  'ClientSince date'], cp,
                   fks=[('ClientID', 'Clients', 'ClientID')],
                   checks=["RiskTolerance IN ('Conservative','Moderate','Aggressive')"],
                   purpose='Suitability profile (1:1 with clients). client_since = the earliest account opened_date.'))
    out.append(addresses(rng, 'ClientAddresses', 'ClientID', 'Clients',
                         {c['ClientID']: rng.choice(CITIES_IN[region.get(c['ClientID'], 'North')]) for c in clients}))
    advisors = []
    for i, r in enumerate(['North', 'South', 'West', 'East'] * 5, 1):
        f, l = person_name(rng)
        advisors.append([i, f, l, r, f'CRD{5000000 + i * 1371}', rand_date(rng, date(2005, 1, 1), date(2020, 12, 31))])
    out.append(tbl('Advisors', 'AdvisorID', ['AdvisorID int', 'FirstName nvarchar(40)', 'LastName nvarchar(40)',
                                             'Region varchar(10)', 'LicenseNumber varchar(12)', 'HireDate date'], advisors,
                   unique=['LicenseNumber'], purpose='Financial advisors, five per region.'))
    adv_in = defaultdict(list)
    for a in advisors:
        adv_in[a[3]].append(a[0])
    aa = []
    for a in accts:
        first = rng.choice(adv_in[a['Region']])
        if rng.random() < 0.15:
            aa.append([len(aa) + 1, a['AccountID'], first, opened[a['AccountID']], date(2024, 6, 30)])
            first = rng.choice([x for x in adv_in[a['Region']] if x != first])
            aa.append([len(aa) + 1, a['AccountID'], first, date(2024, 7, 1), None])
        else:
            aa.append([len(aa) + 1, a['AccountID'], first, opened[a['AccountID']], None])
    out.append(tbl('AccountAdvisors', 'AccountAdvisorID', ['AccountAdvisorID int', 'AccountID int', 'AdvisorID int',
                                                           'StartDate date', 'EndDate date ?'], aa,
                   fks=[('AccountID', 'BrokerageAccounts', 'AccountID'), ('AdvisorID', 'Advisors', 'AdvisorID')],
                   unique=['AccountID, StartDate'], checks=['EndDate IS NULL OR EndDate >= StartDate'],
                   purpose='Advisor assignment history (type-2 style). The current advisor has end_date NULL; about 15% '
                           'of accounts changed advisor on 2024-07-01. Advisors serve their own region.'))
    out.append(tbl('AccountDetails', 'AccountID', ['AccountID int', 'AccountType varchar(12)', 'OpenedDate date',
                                                   'AccountStatus varchar(10)', 'MarginEnabled bit', 'TaxTreatment varchar(12)'],
                   [[a['AccountID'], a['AccountName'].rsplit(' - ', 1)[1], opened[a['AccountID']], 'Active',
                     a['AccountName'].endswith('Individual') and rng.random() < 0.3,
                     'Taxable' if a['AccountName'].endswith('Individual') else 'TaxDeferred'] for a in accts],
                   fks=[('AccountID', 'BrokerageAccounts', 'AccountID')],
                   checks=["AccountType IN ('Individual','Retirement')", "TaxTreatment IN ('Taxable','TaxDeferred')"],
                   purpose='Account details (1:1). Retirement accounts are tax-deferred and never margin-enabled.'))
    sectors = ['Technology', 'Healthcare', 'Financials', 'Industrials', 'Consumer', 'Energy', 'Utilities', 'Materials']
    etf_kinds = ['Broad Market', 'Bond', 'Dividend', 'International']
    sd = []
    for s in secs:
        etf = s['AssetClass'] == 'ETF'
        sd.append([s['SecurityID'], rng.choice(etf_kinds) if etf else rng.choice(sectors), 'RDX', 'USD',
                   rand_date(rng, date(1990, 1, 1), date(2018, 12, 31)), money(rng.uniform(0.03, 0.6)) if etf else None])
    out.append(tbl('SecurityDetails', 'SecurityID', ['SecurityID int', 'Sector varchar(16)', 'ExchangeCode varchar(5)',
                                                     'CurrencyCode varchar(3)', 'ListingDate date',
                                                     'ExpenseRatioPercent decimal(5,2) ?'], sd,
                   fks=[('SecurityID', 'Securities', 'SecurityID')],
                   purpose='Sector and listing details (1:1 with securities). Only ETFs have an expense ratio. RDX is a '
                           'fictional exchange.'))
    ex_by = defaultdict(lambda: defaultdict(list))
    order_of = {o['OrderID']: o for o in orders}
    for e in execs:
        o = order_of[e['OrderID']]
        ex_by[o['SecurityID']][ts(e['ExecutedAt']).date()].append(e['ExecutionPrice'])
    prices, close = [], {}
    for s in secs:
        sid = s['SecurityID']
        allp = [p for v in ex_by[sid].values() for p in v] or [50.0]
        base = sorted(allp)[len(allp) // 2]
        px = base
        for k in range(366):
            day = D2024 + timedelta(days=k)
            px = max(1.0, px * math.exp(rng.gauss(0, 0.012)) * (base / px) ** 0.08)
            o_, c_ = px * (1 + rng.gauss(0, 0.004)), px
            hi = max(o_, c_) * (1 + abs(rng.gauss(0, 0.006)))
            lo = min(o_, c_) * (1 - abs(rng.gauss(0, 0.006)))
            if ex_by[sid].get(day):
                hi, lo = max(hi, max(ex_by[sid][day])), min(lo, min(ex_by[sid][day]))
            prices.append([len(prices) + 1, sid, day, round(o_, 4), round(hi, 4), round(lo, 4), round(c_, 4),
                           rng.randint(20000, 900000)])
            close[(sid, day)] = round(c_, 4)
    out.append(tbl('DailyPrices', 'PriceID', ['PriceID int', 'SecurityID int', 'PriceDate date', 'OpenPrice decimal(12,4)',
                                              'HighPrice decimal(12,4)', 'LowPrice decimal(12,4)', 'ClosePrice decimal(12,4)',
                                              'Volume int'], prices,
                   fks=[('SecurityID', 'Securities', 'SecurityID')], unique=['SecurityID, PriceDate'],
                   checks=['LowPrice > 0', 'HighPrice >= LowPrice', 'OpenPrice BETWEEN LowPrice AND HighPrice',
                           'ClosePrice BETWEEN LowPrice AND HighPrice', 'Volume >= 0'],
                   purpose='Daily OHLC prices for every calendar day of 2024 (this fictional market trades daily). Every '
                           'execution price lies between that day\'s low_price and high_price.'))
    comm = []
    for e in execs:
        o = order_of[e['OrderID']]
        etf = next(s for s in secs if s['SecurityID'] == o['SecurityID'])['AssetClass'] == 'ETF'
        notional = e['ExecutedQuantity'] * e['ExecutionPrice']
        comm.append([len(comm) + 1, e['ExecutionID'], 0.0 if etf else money(max(1.0, notional * 0.0005)),
                     money(notional * 0.0000278)])
    out.append(tbl('Commissions', 'CommissionID', ['CommissionID int', 'ExecutionID int', 'CommissionAmount decimal(10,2)',
                                                   'RegulatoryFee decimal(10,2)'], comm,
                   fks=[('ExecutionID', 'Executions', 'ExecutionID')], unique=['ExecutionID'],
                   checks=['CommissionAmount >= 0', 'RegulatoryFee >= 0'],
                   purpose='Charges per execution: ETFs trade commission-free; stocks pay 0.05% of notional with a 1.00 '
                           'minimum. Execution prices exclude these charges.'))
    hold = defaultdict(lambda: [0.0, 0.0])
    events = []
    for e in sorted(execs, key=lambda e: e['ExecutedAt']):
        o = order_of[e['OrderID']]
        events.append((ts(e['ExecutedAt']).date(), o['AccountID'], o['SecurityID'], e['ExecutedQuantity'], e['ExecutionPrice']))
        h = hold[(o['AccountID'], o['SecurityID'])]
        h[0] += e['ExecutedQuantity']
        h[1] += e['ExecutedQuantity'] * e['ExecutionPrice']
    pos = []
    for (a, s), (q, cst) in sorted(hold.items()):
        pos.append([len(pos) + 1, a, s, date(2024, 12, 31), round(q, 4), round(cst / q, 4), money(q * close[(s, date(2024, 12, 31))])])
    out.append(tbl('Positions', 'PositionID', ['PositionID int', 'AccountID int', 'SecurityID int', 'AsOfDate date',
                                               'Quantity decimal(14,4)', 'AverageCost decimal(12,4)',
                                               'MarketValue decimal(14,2)'], pos,
                   fks=[('AccountID', 'BrokerageAccounts', 'AccountID'), ('SecurityID', 'Securities', 'SecurityID')],
                   unique=['AccountID, SecurityID, AsOfDate'], checks=['Quantity > 0', 'AverageCost > 0'],
                   purpose='Holdings on 2024-12-31. quantity = sum of executed quantity per account and security (all '
                           'orders are buys); average_cost = the quantity-weighted execution price; market_value = '
                           'quantity × the 2024-12-31 close.'))
    divs = []
    for s in secs:
        if s['AssetClass'] == 'Stock' and rng.random() < 0.6:
            y = rng.uniform(0.01, 0.04)
            for q in range(4):
                ex = date(2024, 3 * q + 2, rng.randint(5, 25))
                divs.append([len(divs) + 1, s['SecurityID'], ex, ex + timedelta(days=14),
                             round(close[(s['SecurityID'], ex)] * y / 4, 4)])
    out.append(tbl('Dividends', 'DividendID', ['DividendID int', 'SecurityID int', 'ExDate date', 'PayDate date',
                                               'AmountPerShare decimal(10,4)'], divs,
                   fks=[('SecurityID', 'Securities', 'SecurityID')], unique=['SecurityID, ExDate'],
                   checks=['AmountPerShare > 0', 'PayDate > ExDate'],
                   purpose='Quarterly cash dividends declared by dividend-paying stocks.'))
    cash = []
    spent = defaultdict(float)
    first_trade = {}
    for dt, a, s, q, p in events:
        spent[a] += q * p
        first_trade.setdefault(a, dt)
    for a in accts:
        aid = a['AccountID']
        if aid in first_trade:
            cash.append([0, aid, first_trade[aid] - timedelta(days=rng.randint(3, 20)), 'Deposit',
                         money(spent[aid] * rng.uniform(1.15, 1.6) + 200), 'Funding deposit', None])
        if a['AccountName'].endswith('Retirement'):
            for mo in range(1, 13):
                cash.append([0, aid, date(2024, mo, 1), 'Deposit', 250.0, 'Monthly retirement contribution', None])
        for q in range(4):
            cash.append([0, aid, date(2024, 3 * q + 3, 28), 'AdvisoryFee', money(rng.uniform(15, 60)), 'Quarterly advisory fee', None])
    for dv in divs:
        for (a, s), _ in hold.items():
            if s != dv[1]:
                continue
            q = sum(x[3] for x in events if x[1] == a and x[2] == s and x[0] < dv[2])
            if q > 0:
                cash.append([0, a, dv[3], 'Dividend', money(q * dv[4]), 'Cash dividend', s])
    cash.sort(key=lambda r: (r[2], r[1]))
    for i, r in enumerate(cash, 1):
        r[0] = i
    out.append(tbl('CashTransactions', 'CashTransactionID', ['CashTransactionID int', 'AccountID int', 'TransactionDate date',
                                                             'TransactionType varchar(12)', 'Amount decimal(14,2)',
                                                             'Description nvarchar(40)', 'SecurityID int ?'], cash,
                   fks=[('AccountID', 'BrokerageAccounts', 'AccountID'), ('SecurityID', 'Securities', 'SecurityID')],
                   checks=["TransactionType IN ('Deposit','AdvisoryFee','Dividend')", 'Amount > 0',
                           "(TransactionType = 'Dividend' AND SecurityID IS NOT NULL) OR (TransactionType <> 'Dividend' AND SecurityID IS NULL)"],
                   purpose='Cash movements. Accounts are funded before their first trade. Dividend amount = shares held '
                           'before the ex_date × amount_per_share, paid on pay_date. Amounts are unsigned: deposits and '
                           'dividends add cash, fees remove it.'))
    ben = []
    rels = ['Spouse', 'Child', 'Sibling', 'Parent']
    for a in accts:
        if a['AccountName'].endswith('Retirement'):
            n = rng.choice([1, 2])
            shares = [100.0] if n == 1 else [60.0, 40.0]
            for sh in shares:
                f, l = person_name(rng)
                ben.append([len(ben) + 1, a['AccountID'], f'{f} {l}', rng.choice(rels), sh])
    out.append(tbl('AccountBeneficiaries', 'BeneficiaryID', ['BeneficiaryID int', 'AccountID int', 'FullName nvarchar(80)',
                                                             'Relationship varchar(10)', 'SharePercent decimal(5,2)'], ben,
                   fks=[('AccountID', 'BrokerageAccounts', 'AccountID')],
                   checks=['SharePercent > 0 AND SharePercent <= 100'],
                   purpose='Beneficiaries of retirement accounts. Shares per account sum to 100.'))
    out.append(status_history(rng, 'TradeOrderStatusHistory', 'TradeOrders', 'OrderID', orders, 'WorkflowStatus', 'SubmittedAt',
                              meaning='This is the administrative workflow; derive fill status from executed quantities.'))
    return out


EXTEND = {'retail': retail, 'banking': banking, 'pharma': pharma, 'healthcare': healthcare, 'oil': oil,
          'retail_supply_chain': retail_supply_chain, 'retail_logistics': retail_logistics,
          'ecommerce': ecommerce, 'brokerage': brokerage}


def extend(model):
    """Return the extra tables for a course model (deterministic per domain)."""
    rng = Random(20260101 + sum(map(ord, model['slug'])))
    return EXTEND[model['slug']](model, rng)
