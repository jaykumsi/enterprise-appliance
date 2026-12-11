# Maple & Main Stores: full source system

[Domain guide](../../domain.html) · [Full data dictionary](../../lakehouse/README.md) · [Course table definitions](DOMAIN_GUIDE.md) · [All assignments](README.md)

These questions use the whole Maple & Main source system, not only the five course tables: the 25 stores and their staff, the two-level category tree and product attributes, customer addresses and the loyalty programme, how every order was fulfilled, returns, verified reviews, promotions, the store shelf stock of 1 January 2025 and the order status history. They are the questions a home-goods retailer answers every week: sales that must reconcile with payments, store and carrier performance, returns and reviews, promotion use and shelf stock. Read the [full data dictionary](../../lakehouse/README.md) first. Rules the answers rely on: `SalesChannel` A = web, B = store, C = phone; `OrderTotal` is the sum of its lines; Closed orders are fully paid, Open partly, Pending not at all; store orders (B) are completed in store, web and phone orders ship from a store in the customer's region; line prices are historical and already include any promotion; `PointsBalance` is the whole dollars of the member's Closed order totals and the tier is Gold from 1,000 points, Silver from 400, else Bronze.

**Setup.** Run [`sql/full/schema_solution.sql`](../full/schema_solution.sql) and then [`sql/full/data_setup.sql`](../full/data_setup.sql) in an empty practice database. That creates all 18 tables of the `retail` schema with 3,276 rows. The course tables have the same rows as `sql/data_setup.sql`, so your other assignments still work on it.

Tables added around the course tables: `Stores`, `Employees`, `ProductCategories`, `ProductAttributes`, `CustomerAddresses`, `LoyaltyMembers`, `OrderFulfillments`, `Returns`, `ProductReviews`, `Promotions`, `OrderPromotions`, `StoreInventory`, `OrderStatusHistory`.

**50 questions:** 15 Beginner, 15 Intermediate, 15 Advanced, 5 Expert. Beginner uses one idea, Intermediate combines tables, Advanced needs several steps and care with grain and NULLs, and Expert questions are small projects with the expected result stated, so you can check your own answer.

## Beginner

### RETAIL-FULL-B01: Stores by format and region

*Stores*

Count the stores per `StoreFormat` and `Region`, with the year the oldest one opened. Order by format and region.

### RETAIL-FULL-B02: Staff by job title

*Staff*

Per `JobTitle`: employees, how many are Active, OnLeave and Terminated, and the earliest `HireDate`. Order by employees, most first.

### RETAIL-FULL-B03: The category tree

*Categories*

`ProductCategories` has three departments (`ParentCategoryID` NULL) and their categories. Join each category to its parent and to `ProductAttributes`: per department and category, the number of products. Order by department and category.

### RETAIL-FULL-B04: Orders by status and channel

*Orders*

Count the orders and total `OrderTotal` per `OrderStatus` and channel, with the channel shown as Web (A), Store (B) or Phone (C).

### RETAIL-FULL-B05: Brands and prices

*Products*

Per `Brand` in `ProductAttributes`: products, the cheapest, dearest and average current `UnitPrice` from `Products` (two decimals). Order by products, most first, then brand.

### RETAIL-FULL-B06: Loyalty tiers

*Loyalty*

Per `Tier`: members, the smallest, largest and average `PointsBalance` (whole number) and the first `EnrolledDate`.

### RETAIL-FULL-B07: How orders were fulfilled

*Fulfillment*

Per `FulfillmentType`, `FulfillmentStatus` and `CarrierName` (show `In store` when the carrier is NULL): the number of orders.

### RETAIL-FULL-B08: Why customers return

*Returns*

Per `ReturnReason`: returns, units returned and total `RefundAmount`. Order by refunds, largest first.

### RETAIL-FULL-B09: Rating distribution

*Reviews*

Per `Rating` with its `ReviewTitle`: reviews and their share of all reviews in percent (one decimal).

### RETAIL-FULL-B10: The promotion calendar

*Promotions*

List every promotion with its code, discount, length in days (both ends included) and the number of orders that used it, in start-date order.

### RETAIL-FULL-B11: Addresses per region

*Customers*

Per customer `Region`: customers, how many also have a Billing address, and the number of distinct states of their primary (Shipping) address.

### RETAIL-FULL-B12: Shelves below reorder level

*Shelf stock*

From `StoreInventory`: per store, the products ranged, those below their `ReorderLevel` and those at zero. Return the ten stores with the most products below reorder level.

### RETAIL-FULL-B13: Orders per month

*Orders*

Per month of `OrderDate` (its first day, with `DATEFROMPARTS`): orders, total value and the average order value (two decimals).

### RETAIL-FULL-B14: How quickly orders are paid

*Payments*

Join `Payments` to `Orders`: per number of days from `OrderDate` to `PaymentDate`, the payments and the amount.

### RETAIL-FULL-B15: Workflow transitions

*Status history*

Count the rows of `OrderStatusHistory` per transition (`FromStatus` → `ToStatus`, show `(new)` when the from-status is NULL), with the first and last `ChangedAt`.

## Intermediate

### RETAIL-FULL-I01: Order totals against their lines

*Reconciliation*

Aggregate `OrderItems` per order first, then compare with `OrderTotal`. Per `OrderStatus`: orders, the header total, the line total, and the orders whose total differs from their lines.

### RETAIL-FULL-I02: Paid and outstanding

*Payments*

Per `OrderStatus`: orders, value, amount paid, outstanding (value − paid) and orders with no payment. Sum the payments per order before the join.

### RETAIL-FULL-I03: Sales by department

*Categories*

For Closed orders: per department and category, units sold and sales value. Walk `OrderItems` → `ProductAttributes` → category → parent category.

### RETAIL-FULL-I04: Lines sold below today's price

*Prices*

Order lines keep their historical price; `Products.UnitPrice` is today's. Per department: lines, lines sold below today's price, their share in percent (one decimal) and the average price ratio of those lines (line price / today's price, three decimals).

### RETAIL-FULL-I05: Customers who never ordered

*Customers*

List the customers without any order, with region, primary city and whether they gave a Billing address.

### RETAIL-FULL-I06: Carrier delivery times

*Carriers*

For delivered shipments: per carrier, shipments, the average days from `ShippedDate` to `DeliveredDate` (two decimals), the longest, and the late ones (more than 5 days) with their share in percent (one decimal).

### RETAIL-FULL-I07: Sales by fulfilling store

*Stores*

Per store that fulfilled orders: orders, in-store orders, shipped orders and their value. Return the ten stores with the most value, with their format.

### RETAIL-FULL-I08: Return rate by category

*Returns*

For Closed orders: per category, units sold, units returned and the return rate in percent (one decimal). Aggregate the returns per line first. Order by rate, highest first.

### RETAIL-FULL-I09: Promotion orders against the rest

*Promotions*

Compare orders with a promotion and without: orders, value, average order value and average lines per order (two decimals). Group by `Yes` / `No`.

### RETAIL-FULL-I10: Checking the loyalty rules

*Loyalty*

Recompute every member's points (whole dollars of their Closed order totals, `FLOOR`) and tier (Gold ≥ 1,000, Silver ≥ 400, else Bronze). Per stored tier: members, their Closed spend, points mismatches and tier mismatches.

### RETAIL-FULL-I11: Ratings by brand

*Reviews*

Per brand with at least three reviews: reviews, average rating (two decimals) and the 1- and 2-star reviews. Order by average rating, lowest first.

### RETAIL-FULL-I12: Store teams

*Staff*

Join `Employees` to itself: per Store Manager, the store, the direct reports and how many of them are Active. Return the stores with the largest teams first (top ten).

### RETAIL-FULL-I13: Hours in each status

*Status history*

Pivot the status history to one row per order (time of Pending, Open and Closed). Per channel, for Closed orders: orders, average hours Pending → Open and Open → Closed (one decimal).

### RETAIL-FULL-I14: Reorder needs by region

*Shelf stock*

For shelves below their reorder level: per store region, the shelves, the units needed to reach the reorder level and the value of those units at today's price.

### RETAIL-FULL-I15: How often customers order

*Customers*

Bucket the customers by their number of orders: `0`, `1`, `2-3`, `4+`. Per bucket: customers and the value they ordered.

## Advanced

### RETAIL-FULL-A01: Loyalty discount used by non-members

*Audit*

`LOYAL524` is for loyalty members only. List the orders that used it although the customer has no `LoyaltyMembers` row: reference, date, customer and total.

### RETAIL-FULL-A02: Staff hired before their store opened

*Audit*

Find the employees whose `HireDate` is before their store's `OpenedDate`. Per store: such employees and the largest gap in days. Order by employees, most first.

### RETAIL-FULL-A03: Reviews of returned lines

*Reviews*

Compare the reviews of lines that were returned with the others: reviews, average rating (two decimals) and 1-star reviews.

### RETAIL-FULL-A04: Best sellers per department

*Ranking*

For Closed orders, rank the products inside their department by sales value with `ROW_NUMBER` and return the top three of each department.

### RETAIL-FULL-A05: Monthly sales with growth

*Trends*

Per month of 2024: Closed and Open order value, the running total with `SUM() OVER`, and the change from the previous month in percent with `LAG` (one decimal).

### RETAIL-FULL-A06: Days between orders

*Customers*

Use `LAG` to find the days between each customer's consecutive orders. Per customer region: customers with a repeat order, the average gap (one decimal) and the shortest and longest gap.

### RETAIL-FULL-A07: Customer value quartiles

*Customers*

Split the customers with a Closed order into four groups by their Closed value with `NTILE(4)` (1 = highest). Per quartile: customers, value, its share of all Closed value in percent (one decimal), the average orders per customer (two decimals) and the loyalty members.

### RETAIL-FULL-A08: Categories bought together

*Baskets*

Join `OrderItems` to itself on the order (the first line's category name before the second's) and return the ten category pairs that appear together in the most orders.

### RETAIL-FULL-A09: On-time delivery by quarter

*Carriers*

Per quarter of `ShippedDate` and carrier: delivered shipments and the share delivered within 5 days in percent (one decimal). Pivot the carriers into columns.

### RETAIL-FULL-A10: Promotions customers missed

*Promotions*

For each seasonal promotion (all but `LOYAL524`), count the orders placed inside its window that did not use any promotion, and their value. Order by start date.

### RETAIL-FULL-A11: Net sales after refunds

*Returns*

Per month: Closed sales by order date, refunds by return date and net sales. Aggregate each side separately and join them on the month.

### RETAIL-FULL-A12: Sales by region and channel

*Pivot*

Pivot the Closed order value by customer `Region` (rows) and channel (columns Web, Store, Phone), with a row total and the web share in percent (one decimal).

### RETAIL-FULL-A13: Category paths

*Recursion*

Use a recursive CTE to build the path of every category (`Home > Bath & Towels`) starting from the departments, then join the products and their Closed sales. Return the leaf paths with products and sales.

### RETAIL-FULL-A14: Open orders at year end

*Open orders*

For every Open order on 2024-12-31: reference, channel, total, paid, outstanding, the carrier (or `In store`) and the days since it shipped. Order by outstanding, largest first.

### RETAIL-FULL-A15: When reviews and returns arrive

*After the sale*

Measure the days from delivery (`DeliveredDate`; in-store orders are delivered on the day) to each review and to each return. Stack both with `UNION ALL` and return per event and fulfillment type: events, the average days (one decimal), the fastest and the slowest, and how many came before delivery (must be 0).

## Expert

### RETAIL-FULL-E01: An order fact view

*Reporting layer*

Create the view `retail.vw_OrderFacts` with **one row per order**: `OrderID`, `OrderReference`,
`OrderDate`, `Channel`, `OrderStatus`, `CustomerName`, `Region`, `LoyaltyTier` (NULL for non-members), `Lines`,
`Units`, `OrderTotal`, `Paid`, `Outstanding`, `PromotionCode` (NULL when none), `FulfillmentType`, `Store`,
`Carrier`, `DeliveryDays` (NULL when not delivered), `UnitsReturned` and `Refunded`. Aggregate lines, payments and
returns before joining. Then query it: per `Channel`, orders, value, paid, refunded, the average delivery days (two
decimals) and the share of orders with a promotion in percent (one decimal).

Acceptance checks: the view has 240 rows and its `SUM(OrderTotal)` equals the `Orders` total; the query returns
3 rows, and the first one is: Channel = Web, Orders = 147, Value = 9053, Paid = 8032.51, Refunded = 444.38, AvgDeliveryDays = 4.03, PromoPct = 40.1.

### RETAIL-FULL-E02: A store scorecard

*Stores*

One row per store (all 25): `StoreName`, `Region`, `StoreFormat`, `OrdersFulfilled`, `Value`,
`ActiveStaff`, `Ranged` (products on the shelf), `ShelfUnits`, `ShelfValue` (at today's price), `BelowReorder`,
`LateDeliveries` (shipped from it and delivered after more than 5 days) and a `Flag`: `Restock` when 5 or more
shelves are below reorder level, else `Delivery` with 3 or more late deliveries, else `OK`. Aggregate each source
separately. Return the flagged stores, Restock first, then by value.

Acceptance checks: 6 rows; the first is StoreName = Maple & Main Denver, Region = West, StoreFormat = Outlet, OrdersFulfilled = 9, Value = 773.54, ActiveStaff = 5, Ranged = 20, ShelfUnits = 616, ShelfValue = 11983, BelowReorder = 5, LateDeliveries = 2, Flag = Restock.

### RETAIL-FULL-E03: Customer 360

*Customers*

Create the view `retail.vw_Customer360` with **one row per customer** (all 100): `CustomerCode`,
`CustomerName`, `Region`, `State` (primary address), `HasBilling`, `LoyaltyTier` (`None` for non-members), `Points`,
`Orders`, `ClosedValue`, `OpenValue`, `Outstanding`, `Returns`, `Refunded`, `Reviews`, `AvgRating` (two decimals),
`FirstOrder` and `LastOrder`. Then query it: per `LoyaltyTier`, customers, those without an order, the Closed value,
the average Closed value per ordering customer (two decimals) and the refund rate (refunded / Closed value, in
percent, two decimals).

Acceptance checks: the view has 100 rows and 11 customers have no order; the query returns 3 rows, and the
first one is: LoyaltyTier = Bronze, Customers = 61, NoOrders = 0, ClosedValue = 9843.80, AvgPerBuyer = 161.37, RefundPct = 4.59.

### RETAIL-FULL-E04: Product performance review

*Products*

One row per product (all 100): `SKU`, `ProductName`, `Department`, `Brand`, `UnitsSold` (Closed),
`Sales`, `UnitsReturned`, `ReturnPct` (one decimal, NULL when nothing sold), `Reviews`, `AvgRating` (two decimals),
`StoresRanging`, `ShelfUnits` and a `Flag`: `Quality` when the return rate is at least 15% or the average rating is
below 3, else `Slow` when fewer than 3 units sold although at least 3 stores range it, else `OK`. Aggregate each
source separately. Return the flagged products, Quality first, then by sales.

Acceptance checks: 29 rows; the first is SKU = HOME-00040, ProductName = Yoga Mat 6mm - Terracotta, Department = Lifestyle, Brand = Cedar Grove, UnitsSold = 11, Sales = 329.45, UnitsReturned = 2, ReturnPct = 18.2, Reviews = 1, AvgRating = 5, StoresRanging = 5, ShelfUnits = 170, Flag = Quality.

### RETAIL-FULL-E05: Monthly cash and receivable bridge

*Cash*

Finance wants a month-by-month bridge for 2024: `Ordered` (value of all orders by order date),
`Collected` (payments by payment date), `Refunded` (refunds by return date), `NetCash` (collected − refunded) and
`Receivable` (running total of ordered − collected up to that month). Build a month list from all three sources,
aggregate each source separately, and use `SUM() OVER` for the running balance.

Acceptance checks: 12 rows; the first is Month = 2024-01-01, Ordered = 1297.92, Collected = 1272.31, Refunded = 49.90, NetCash = 1222.41, Receivable = 25.61. The last receivable equals the Open and Pending value that is
still unpaid.
