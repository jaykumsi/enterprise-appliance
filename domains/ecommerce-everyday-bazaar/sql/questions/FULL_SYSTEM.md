# Everyday Bazaar: full source system

[Domain guide](../../domain.html) · [Full data dictionary](../../lakehouse/README.md) · [Course table definitions](DOMAIN_GUIDE.md) · [All assignments](README.md)

These questions use the whole Everyday Bazaar marketplace, not only the five course tables: the category tree and product listings, which seller lists which product and its stock, customer addresses, shipments and carriers, returns and refunds, verified reviews, coupon campaigns and redemptions, monthly seller payouts and the order status history, about 264,000 rows for 2024. They are the questions a marketplace data team answers every week: revenue that must reconcile with payments and payouts, delivery SLAs, return rates, coupon cost, seller scorecards and customer retention. Read the [full data dictionary](../../lakehouse/README.md) first. Rules the answers rely on: `SalesChannel` A = mobile app, B = website, C = voice assistant; `OrderTotal` is the sum of the order's lines and is already **after** any coupon (pre-discount value = `OrderTotal + DiscountAmount`); Closed orders are delivered and paid, Open orders are in progress (cash-on-delivery ones are unpaid until delivery), Pending orders await payment; `OrderDate` is the UTC date of `PlacedAt`.

**Setup.** Run [`sql/full/schema_solution.sql`](../full/schema_solution.sql) and then [`sql/full/data_setup.sql`](../full/data_setup.sql) in an empty practice database. That creates all 17 tables of the `ecommerce` schema with 263,700 rows. The course tables have the same rows as `sql/data_setup.sql`, so your other assignments still work on it.

Tables added around the course tables: `Categories`, `ProductListings`, `SellerProducts`, `CustomerAddresses`, `Shipments`, `Returns`, `ProductReviews`, `Coupons`, `OrderCoupons`, `SellerPayouts`, `OrderStatusHistory`.

**50 questions:** 15 Beginner, 15 Intermediate, 15 Advanced, 5 Expert. Beginner uses one idea, Intermediate combines tables, Advanced needs several steps and care with grain and NULLs, and Expert questions are small projects with the expected result stated, so you can check your own answer.

## Beginner

### ECOMMERCE-FULL-B01: The category tree

*Reference data*

`Categories` is a tree: the eight departments have no parent, every product category points to its department. List each department with the number of child categories, ordered by department.

### ECOMMERCE-FULL-B02: Sellers per department

*Sellers*

Count the sellers per `Department` and show the first and last `SellerCode` of each. Order by department.

### ECOMMERCE-FULL-B03: Orders by status and channel

*Orders*

Count the orders and total `OrderTotal` per `OrderStatus` and sales channel. Show the channel as a name (A = Mobile app, B = Website, C = Voice assistant). Order by status and channel.

### ECOMMERCE-FULL-B04: Payment methods

*Payments*

Per `PaymentMethod`: the number of payments, the amount and the average payment (two decimals). Largest amount first.

### ECOMMERCE-FULL-B05: The coupon calendar

*Coupons*

List the coupons with `CouponCode`, `Description`, `DiscountPercent`, `StartDate`, `EndDate` and the number of days they run (both ends included). Order by start date.

### ECOMMERCE-FULL-B06: Address types

*Addresses*

Count the addresses per `AddressType` and `IsPrimary`, and how many have a second address line (`Line2`).

### ECOMMERCE-FULL-B07: Shipments by carrier

*Shipments*

Per `CarrierName` and `DeliveryMethod`: shipments, delivered and still in transit. Order by carrier and method.

### ECOMMERCE-FULL-B08: Returns by reason

*Returns*

Per `ReturnReason`: return requests, how many were Refunded, Rejected and still Requested, and the total `RefundAmount`. Most requests first.

### ECOMMERCE-FULL-B09: Rating distribution

*Reviews*

Count the reviews per `Rating` and give each rating's share of all reviews in percent (one decimal).

### ECOMMERCE-FULL-B10: Brands in the catalogue

*Catalogue*

Join `ProductListings` to `Products`: per `Brand`, the number of products, the number of colors and the average list `UnitPrice` (two decimals). The ten brands with the most products, then brand name.

### ECOMMERCE-FULL-B11: Stock per seller

*Seller catalogue*

From `SellerProducts`: per seller, the products listed and the total `StockUnits`. The ten sellers with the most stock, with `SellerName` and `Department`.

### ECOMMERCE-FULL-B12: Monthly Closed revenue

*Orders*

Per month of `OrderDate` in 2024: the Closed orders and their revenue. Show the month as its first day.

### ECOMMERCE-FULL-B13: Payouts by department

*Seller payouts*

Join `SellerPayouts` to `Sellers`: per department, the commission rate, total `GrossSales`, `CommissionAmount` and `NetPayout`. Largest gross first.

### ECOMMERCE-FULL-B14: Status transitions

*Order workflow*

Count the rows of `OrderStatusHistory` per `FromStatus` → `ToStatus`. Show a NULL `FromStatus` as `(new)`.

### ECOMMERCE-FULL-B15: Order notes

*Orders*

Count the orders per `Note`, showing a missing note as `No note`, most common first.

## Intermediate

### ECOMMERCE-FULL-I01: Headers agree with their lines

*Data quality*

`OrderTotal` must equal the sum of `Quantity * UnitPrice` of the order's lines, and `ItemCount` the sum of `Quantity`. Return the number of orders checked and the number that break each rule.

### ECOMMERCE-FULL-I02: Split payments

*Payments*

An order can be split between a gift card and a card. For the orders with more than one payment: how many there are, their total value and the average share paid by gift card in percent (one decimal).

### ECOMMERCE-FULL-I03: Unpaid orders

*Payments*

Per `OrderStatus`: the orders with **no** payment at all and their total value. Use `NOT EXISTS`.

### ECOMMERCE-FULL-I04: Top products with their category

*Products*

The ten products with the highest revenue on Closed orders, with `ProductName`, category name (through `ProductListings` and `Categories`), units sold and revenue.

### ECOMMERCE-FULL-I05: Deal discounts by department

*Products*

`OrderItems.UnitPrice` is the price charged; `Products.UnitPrice` is the list price. Per department: lines, lines sold below list price, and the average discount in percent on those lines (one decimal).

### ECOMMERCE-FULL-I06: Customers who never ordered

*Customers*

List the customers with no order at all: `CustomerCode`, `CustomerName`, `Region` and their Shipping city.

### ECOMMERCE-FULL-I07: Time to ship and time in transit

*Delivery*

Per `DeliveryMethod`, for delivered shipments: the average hours from `PlacedAt` to `ShippedAt` and from `ShippedAt` to `DeliveredAt` (one decimal), and the longest transit in hours.

### ECOMMERCE-FULL-I08: Coupon performance

*Coupons*

Per coupon: redemptions, total `DiscountAmount`, and the average order value before the discount (two decimals). Remember `OrderTotal` is already after the discount. Most discount first.

### ECOMMERCE-FULL-I09: Ratings of returned items

*Reviews*

Compare the reviews of order lines that were returned (any return status) with those that were not: reviews and average rating (two decimals) in each group.

### ECOMMERCE-FULL-I10: Sales by region

*Customers*

Per customer `Region`: customers who placed an order, orders, Closed revenue and the average Closed order value (two decimals).

### ECOMMERCE-FULL-I11: Billing in another state

*Addresses*

Find the customers whose Billing address is in a different `State` from their Shipping address. Return how many customers have a Billing address and how many of them bill to another state.

### ECOMMERCE-FULL-I12: The Bazaar Days sale

*Calendar*

Show the daily orders from 13 to 20 July 2024, with revenue and the average discount against list price in percent (one decimal). The sale ran on 16 and 17 July.

### ECOMMERCE-FULL-I13: Peak hours

*Calendar*

Which hours of the day (UTC, from `PlacedAt`) get the most orders? Return the five busiest hours with orders and their share in percent (one decimal).

### ECOMMERCE-FULL-I14: Out of stock listings

*Seller catalogue*

List the seller listings with zero `StockUnits`: `SellerName`, `SellerSku`, `ProductName`, and the units of that product the seller sold on Closed orders. Most sold first.

### ECOMMERCE-FULL-I15: Return rate by department

*Returns*

Per department, on Closed orders: units sold, units returned (any status) and the return rate in percent (two decimals). Highest rate first.

## Advanced

### ECOMMERCE-FULL-A01: Payouts against orders

*Reconciliation*

Recompute every seller payout from the orders: gross = the seller's Closed `OrderTotal` in the payout month (by `OrderDate`), commission = gross × `CommissionPercent` / 100 rounded to cents, net = gross − commission. Return the payouts checked and the number whose gross, commission or net differ.

### ECOMMERCE-FULL-A02: Days between orders

*Customer behaviour*

With `LAG`, find the days between each customer's consecutive orders (by `PlacedAt`). Put the gaps in buckets `same day`, `1-7`, `8-30`, `31-90`, `90+` and return the count and share (one decimal) per bucket, in that order.

### ECOMMERCE-FULL-A03: Second order within 90 days

*Customer behaviour*

Group customers by the month of their first order. Per cohort month: the customers and the share (one decimal) who placed another order within 90 days of the first one.

### ECOMMERCE-FULL-A04: Running revenue and month-over-month growth

*Trends*

Per month: Closed revenue, the running total for the year, and the growth against the previous month in percent (one decimal; NULL for January).

### ECOMMERCE-FULL-A05: Top two sellers per department

*Sellers*

Rank the sellers inside their department by Closed revenue with `DENSE_RANK` and return the top two of each department with their revenue and share of the department (one decimal).

### ECOMMERCE-FULL-A06: Category paths with a recursive CTE

*Category tree*

Walk the category tree with a recursive CTE to build each category's path (`Electronics > Wireless Earbuds`). Return the ten categories with the most Closed revenue, with their path and revenue.

### ECOMMERCE-FULL-A07: Time in each status

*Order workflow*

Pivot `OrderStatusHistory` to one row per order with the time it became Pending, Open and Closed. Per sales channel: the average hours Pending → Open and Open → Closed (one decimal), on Closed orders.

### ECOMMERCE-FULL-A08: Late deliveries and late-arrival returns

*Delivery*

The delivery promise is 48 hours from shipping for Express and 96 hours for Standard and Locker. Per carrier: delivered shipments, the late ones and the late share (one decimal), and the number of `Arrived late` returns on late and on on-time shipments.

### ECOMMERCE-FULL-A09: Coupon rule audit

*Coupons*

Audit the redemptions: (1) the order date is inside the coupon's `StartDate`–`EndDate`; (2) WELCOME10 is only used on the customer's first order; (3) `DiscountAmount` = `DiscountPercent` % of the pre-discount value, rounded to cents. Return the redemptions checked and the breaks of each rule.

### ECOMMERCE-FULL-A10: Products bought together

*Basket analysis*

Find the pairs of products that appear in the same order most often. Self-join `OrderItems` (keep each pair once with `a.ProductID < b.ProductID`) and return the ten most frequent pairs with both product names and the number of orders.

### ECOMMERCE-FULL-A11: RFM segments

*Customer behaviour*

As of 2025-01-01, segment the customers who ordered: `Champion` (10+ Closed orders and last order within 30 days), `Loyal` (10+ Closed orders), `At risk` (last order more than 90 days ago), `Regular` (everyone else). Per segment: customers, average orders and average Closed spend (two decimals).

### ECOMMERCE-FULL-A12: Shipments go to the right address

*Data quality*

Every shipment must go to a Shipping address of the order's own customer. Return the shipments checked, those whose address belongs to another customer and those sent to a non-Shipping address.

### ECOMMERCE-FULL-A13: Orders flagged for fraud review

*Risk*

`BackupNote` = `Flagged for fraud review` marks orders sent to the fraud team. Per sales channel: the flagged orders, their share of the channel's orders (two decimals), their value, and how many of them have a return request.

### ECOMMERCE-FULL-A14: Refunds against sales per seller

*Sellers*

Per seller: Closed revenue, refunds paid (Refunded returns on its order lines) and refunds as a percent of revenue (two decimals). The ten sellers with the highest refund percent.

### ECOMMERCE-FULL-A15: Weakest categories by rating

*Reviews*

Per product category (through `ProductListings`): reviews and average rating (two decimals). Only categories with at least 30 reviews; the ten lowest averages, with the department.

## Expert

### ECOMMERCE-FULL-E01: An order fact view

*Reporting layer*

Create the view `ecommerce.vw_OrderFacts` with **one row per order**: `OrderID`, `OrderDate`, `Channel`
(`SalesChannel`), `OrderStatus`, `CustomerID`, `Region`, `SellerID`, `Department`, `Lines`, `Units`, `OrderTotal`,
`Discount` (coupon discount, 0 when none), `Paid` (sum of payments, 0 when none), `GiftCardPaid`, `DeliveryMethod`,
`HoursToDeliver` (shipped → delivered, NULL when not delivered), `Refunds` (Refunded returns) and `Rating` (average
review rating of the order's lines, NULL when none). Aggregate every child table **before** joining it, so no order
is counted twice. Then query it: per `Department`, orders, revenue of Closed orders, discount given, refunds and the
average rating (two decimals).

Acceptance checks: the view has exactly 31,973 rows and `SUM(Paid)` equals `SUM(PaidAmount)` of `Payments`; the query
returns 8 rows, and the first one is: Department = Sports & Outdoors, Orders = 4322, ClosedRevenue = 354473.83, Discount = 6414.60, Refunds = 7870.54, AvgRating = 4.07, ViewRows = 31973, PaidCheck = 0.

### ECOMMERCE-FULL-E02: A seller scorecard

*Sellers*

Build one row per seller with: `Orders`, `ClosedRevenue`, `OnTimePct` (delivered shipments inside the
promise: 48 hours Express, 96 hours otherwise, one decimal), `ReturnRatePct` (returned units / units sold on Closed
orders, two decimals), `AvgRating` (two decimals), `NetPayout` (sum from `SellerPayouts`), `Listings` and
`OutOfStock` (listings with zero stock). Rank the sellers with a score = `OnTimePct` − 10 × `ReturnRatePct` +
10 × `AvgRating` and return the ten best, best first.

Acceptance checks: 10 rows; the first is SellerName = Summit Ridge Hub, Department = Books, Orders = 156, ClosedRevenue = 5583.67, OnTimePct = 78.6, ReturnRatePct = 0.85, AvgRating = 3.81, NetPayout = 4746.11, Listings = 50, OutOfStock = 0, Score = 108.14.

### ECOMMERCE-FULL-E03: Month-end cash bridge

*Finance*

Finance wants one row per month (from the first to the last month that has any of these events) with:
`ClosedSales` (Closed `OrderTotal` by `OrderDate`), `CouponDiscount` (by order date, all statuses), `CashIn`
(payments by `PaidAt` month), `Refunds` (Refunded returns by `RequestedAt` month), `Commission` (from `SellerPayouts`
by `PayoutMonth`) and `PaidToSellers` (`NetPayout` by `PaidDate` month). Missing values are 0. Each measure has its
own date: aggregate each one by its month separately and join on a list of months.

Acceptance checks: 13 rows; the first is Month = 2024-01-01, ClosedSales = 142748.74, CouponDiscount = 4110.42, CashIn = 145301.20, Refunds = 1410.43, Commission = 16904.62, PaidToSellers = 0.

### ECOMMERCE-FULL-E04: A customer 360 view

*Reporting layer*

Create the view `ecommerce.vw_Customer360` with **one row per customer** (including customers who never
ordered): `CustomerID`, `CustomerName`, `Region`, `HomeState` (Shipping address), `HasBilling` (1/0), `Orders`,
`ClosedSpend`, `FirstOrder`, `LastOrder` (dates), `CouponsUsed`, `ReturnRequests`, `RefundsReceived`, `Reviews` and
`AvgRatingGiven` (two decimals). Then query it: per `Region`, customers, customers with no order, total Closed spend
and the average number of orders per customer who ordered (two decimals).

Acceptance checks: the view has exactly 2,000 rows; the query returns 4 rows, and the first one is: Region = South, Customers = 720, NeverOrdered = 1, ClosedSpend = 596545.71, AvgOrders = 14.09, ViewRows = 2000.

### ECOMMERCE-FULL-E05: A cohort retention matrix

*Customer behaviour*

Build the classic retention matrix. A customer's cohort is the month of their first order. For each cohort
return the cohort size and, for months 0 to 5 after the cohort month, the percent of the cohort (one decimal) who
placed at least one order in that month (`M0` is always 100). Use `DATEDIFF(month, ...)` for the month offset and
count each customer once per month.

Acceptance checks: 12 rows; the first is Cohort = 2024-01-01, Customers = 973, M0 = 100, M1 = 56.8, M2 = 61.7, M3 = 58.6, M4 = 60.7, M5 = 60.
