# Maple & Main Stores: full source system — instructor solutions

[Student questions](../questions/FULL_SYSTEM.md) · [Instructor index](README.md)

Every reference answer below was run against the full data (sql/full/), and the result shown is the real one: the row count and the first rows. Any answer with the same rows is correct; column names and row order only matter where the question asks for them.

## Beginner

### RETAIL-FULL-B01: Stores by format and region

*Stores*

Count the stores per `StoreFormat` and `Region`, with the year the oldest one opened. Order by format and region.

**Reference answer**

```sql
SELECT StoreFormat, Region, COUNT(*) AS Stores, MIN(YEAR(OpenedDate)) AS FirstOpened
FROM retail.Stores
GROUP BY StoreFormat, Region
ORDER BY StoreFormat, Region;
```

**Result on the full data:** 11 rows; the first 5:

| StoreFormat | Region | Stores | FirstOpened |
|---|---|---|---|
| Flagship | North | 1 | 2016 |
| Flagship | South | 1 | 2014 |
| Flagship | West | 1 | 2016 |
| Outlet | East | 1 | 2020 |
| Outlet | North | 4 | 2008 |

### RETAIL-FULL-B02: Staff by job title

*Staff*

Per `JobTitle`: employees, how many are Active, OnLeave and Terminated, and the earliest `HireDate`. Order by employees, most first.

**Reference answer**

```sql
SELECT JobTitle, COUNT(*) AS Employees,
       SUM(CASE WHEN EmploymentStatus = 'Active' THEN 1 ELSE 0 END) AS Active,
       SUM(CASE WHEN EmploymentStatus = 'OnLeave' THEN 1 ELSE 0 END) AS OnLeave,
       SUM(CASE WHEN EmploymentStatus = 'Terminated' THEN 1 ELSE 0 END) AS Terminated,
       MIN(HireDate) AS FirstHire
FROM retail.Employees
GROUP BY JobTitle
ORDER BY Employees DESC, JobTitle;
```

**Result on the full data:** 6 rows; the first 5:

| JobTitle | Employees | Active | OnLeave | Terminated | FirstHire |
|---|---|---|---|---|---|
| Sales Associate | 34 | 30 | 0 | 4 | 2012-07-02 |
| Store Manager | 25 | 25 | 0 | 0 | 2008-07-26 |
| Stock Associate | 18 | 18 | 0 | 0 | 2012-12-29 |
| Visual Merchandiser | 17 | 14 | 1 | 2 | 2012-11-13 |
| Cashier | 16 | 15 | 1 | 0 | 2012-01-07 |

### RETAIL-FULL-B03: The category tree

*Categories*

`ProductCategories` has three departments (`ParentCategoryID` NULL) and their categories. Join each category to its parent and to `ProductAttributes`: per department and category, the number of products. Order by department and category.

**Reference answer**

```sql
SELECT d.CategoryName AS Department, c.CategoryName AS Category, COUNT(a.ProductID) AS Products
FROM retail.ProductCategories c
JOIN retail.ProductCategories d ON d.CategoryID = c.ParentCategoryID
LEFT JOIN retail.ProductAttributes a ON a.CategoryID = c.CategoryID
GROUP BY d.CategoryName, c.CategoryName
ORDER BY Department, Category;
```

**Result on the full data:** 9 rows; the first 5:

| Department | Category | Products |
|---|---|---|
| Home | Bath & Towels | 5 |
| Home | Cleaning | 5 |
| Home | Home Decor | 15 |
| Kitchen | Kitchen & Dining | 30 |
| Lifestyle | Bags & Travel | 20 |

### RETAIL-FULL-B04: Orders by status and channel

*Orders*

Count the orders and total `OrderTotal` per `OrderStatus` and channel, with the channel shown as Web (A), Store (B) or Phone (C).

**Reference answer**

```sql
SELECT OrderStatus, CASE SalesChannel WHEN 'A' THEN 'Web' WHEN 'B' THEN 'Store' ELSE 'Phone' END AS Channel, COUNT(*) AS Orders, SUM(OrderTotal) AS Value
FROM retail.Orders
GROUP BY OrderStatus, SalesChannel
ORDER BY OrderStatus, Channel;
```

**Result on the full data:** 9 rows; the first 5:

| OrderStatus | Channel | Orders | Value |
|---|---|---|---|
| Closed | Phone | 23 | 1778.36 |
| Closed | Store | 56 | 4277.77 |
| Closed | Web | 125 | 7785.18 |
| Open | Phone | 2 | 83.70 |
| Open | Store | 10 | 749.15 |

### RETAIL-FULL-B05: Brands and prices

*Products*

Per `Brand` in `ProductAttributes`: products, the cheapest, dearest and average current `UnitPrice` from `Products` (two decimals). Order by products, most first, then brand.

**Reference answer**

```sql
SELECT a.Brand, COUNT(*) AS Products, MIN(p.UnitPrice) AS Cheapest, MAX(p.UnitPrice) AS Dearest,
       CAST(AVG(p.UnitPrice) AS DECIMAL(8,2)) AS AvgPrice
FROM retail.ProductAttributes a
JOIN retail.Products p ON p.ProductID = a.ProductID
GROUP BY a.Brand
ORDER BY Products DESC, a.Brand;
```

**Result on the full data:** 13 rows; the first 5:

| Brand | Products | Cheapest | Dearest | AvgPrice |
|---|---|---|---|---|
| Prairie Creek | 20 | 6.50 | 21.95 | 14.86 |
| Copper Trail | 10 | 8.95 | 49.95 | 29.45 |
| Juniper Hill | 10 | 17.95 | 39.95 | 28.95 |
| Meadow Glen | 10 | 11.95 | 19.50 | 15.73 |
| Willow Brook | 10 | 14.95 | 24.95 | 19.95 |

### RETAIL-FULL-B06: Loyalty tiers

*Loyalty*

Per `Tier`: members, the smallest, largest and average `PointsBalance` (whole number) and the first `EnrolledDate`.

**Reference answer**

```sql
SELECT Tier, COUNT(*) AS Members, MIN(PointsBalance) AS MinPoints, MAX(PointsBalance) AS MaxPoints,
       AVG(PointsBalance) AS AvgPoints, MIN(EnrolledDate) AS FirstEnrolled
FROM retail.LoyaltyMembers
GROUP BY Tier
ORDER BY MaxPoints DESC;
```

**Result on the full data:** 2 rows:

| Tier | Members | MinPoints | MaxPoints | AvgPoints | FirstEnrolled |
|---|---|---|---|---|---|
| Silver | 2 | 464 | 548 | 506 | 2021-02-18 |
| Bronze | 61 | 12 | 395 | 160.82 | 2020-04-01 |

**Teaching note:** There is no Gold member: nobody reached 1,000 points in 2024.

### RETAIL-FULL-B07: How orders were fulfilled

*Fulfillment*

Per `FulfillmentType`, `FulfillmentStatus` and `CarrierName` (show `In store` when the carrier is NULL): the number of orders.

**Reference answer**

```sql
SELECT FulfillmentType, FulfillmentStatus, COALESCE(CarrierName, 'In store') AS Carrier, COUNT(*) AS Orders
FROM retail.OrderFulfillments
GROUP BY FulfillmentType, FulfillmentStatus, COALESCE(CarrierName, 'In store')
ORDER BY FulfillmentType, FulfillmentStatus, Carrier;
```

**Result on the full data:** 7 rows; the first 5:

| FulfillmentType | FulfillmentStatus | Carrier | Orders |
|---|---|---|---|
| InStore | Completed | In store | 66 |
| Ship | Delivered | Harbor Parcel | 39 |
| Ship | Delivered | Prairie Express | 53 |
| Ship | Delivered | Summit Courier | 56 |
| Ship | InTransit | Harbor Parcel | 6 |

### RETAIL-FULL-B08: Why customers return

*Returns*

Per `ReturnReason`: returns, units returned and total `RefundAmount`. Order by refunds, largest first.

**Reference answer**

```sql
SELECT ReturnReason, COUNT(*) AS Returns, SUM(ReturnQuantity) AS Units, SUM(RefundAmount) AS Refunded
FROM retail.Returns
GROUP BY ReturnReason
ORDER BY Refunded DESC;
```

**Result on the full data:** 5 rows:

| ReturnReason | Returns | Units | Refunded |
|---|---|---|---|
| Not as described | 7 | 9 | 192.16 |
| Defective | 4 | 6 | 168.81 |
| Wrong size | 6 | 8 | 146.25 |
| Changed mind | 3 | 3 | 102.86 |
| Damaged in transit | 2 | 2 | 49.91 |

### RETAIL-FULL-B09: Rating distribution

*Reviews*

Per `Rating` with its `ReviewTitle`: reviews and their share of all reviews in percent (one decimal).

**Reference answer**

```sql
SELECT Rating, ReviewTitle, COUNT(*) AS Reviews,
       CAST(100.0 * COUNT(*) / (SELECT COUNT(*) FROM retail.ProductReviews) AS DECIMAL(5,1)) AS SharePct
FROM retail.ProductReviews
GROUP BY Rating, ReviewTitle
ORDER BY Rating DESC;
```

**Result on the full data:** 5 rows:

| Rating | ReviewTitle | Reviews | SharePct |
|---|---|---|---|
| 5 | Love it | 32 | 47.1 |
| 4 | Very good | 17 | 25 |
| 3 | It is fine | 10 | 14.7 |
| 2 | Disappointed | 3 | 4.4 |
| 1 | Would not buy again | 6 | 8.8 |

### RETAIL-FULL-B10: The promotion calendar

*Promotions*

List every promotion with its code, discount, length in days (both ends included) and the number of orders that used it, in start-date order.

**Reference answer**

```sql
SELECT p.PromotionCode, p.DiscountPercent, p.StartDate, p.EndDate,
       DATEDIFF(day, p.StartDate, p.EndDate) + 1 AS Days, COUNT(op.OrderID) AS Orders
FROM retail.Promotions p
LEFT JOIN retail.OrderPromotions op ON op.PromotionID = p.PromotionID
GROUP BY p.PromotionCode, p.DiscountPercent, p.StartDate, p.EndDate
ORDER BY p.StartDate, p.PromotionCode;
```

**Result on the full data:** 12 rows; the first 5:

| PromotionCode | DiscountPercent | StartDate | EndDate | Days | Orders |
|---|---|---|---|---|---|
| LOYAL524 | 5 | 2024-01-01 | 2024-12-31 | 366 | 68 |
| NEWYEAR24 | 10 | 2024-01-01 | 2024-01-14 | 14 | 2 |
| VALENTINE24 | 15 | 2024-02-05 | 2024-02-14 | 10 | 1 |
| SPRING24 | 15 | 2024-03-15 | 2024-04-07 | 24 | 2 |
| MOTHERS24 | 10 | 2024-05-01 | 2024-05-12 | 12 | 3 |

### RETAIL-FULL-B11: Addresses per region

*Customers*

Per customer `Region`: customers, how many also have a Billing address, and the number of distinct states of their primary (Shipping) address.

**Reference answer**

```sql
SELECT c.Region, COUNT(*) AS Customers,
       SUM(CASE WHEN b.AddressID IS NOT NULL THEN 1 ELSE 0 END) AS WithBilling,
       COUNT(DISTINCT s.State) AS States
FROM retail.Customers c
JOIN retail.CustomerAddresses s ON s.CustomerID = c.CustomerID AND s.IsPrimary = 1
LEFT JOIN retail.CustomerAddresses b ON b.CustomerID = c.CustomerID AND b.AddressType = 'Billing'
GROUP BY c.Region
ORDER BY Customers DESC;
```

**Result on the full data:** 4 rows:

| Region | Customers | WithBilling | States |
|---|---|---|---|
| South | 36 | 15 | 6 |
| North | 24 | 6 | 6 |
| West | 24 | 4 | 6 |
| East | 16 | 5 | 4 |

### RETAIL-FULL-B12: Shelves below reorder level

*Shelf stock*

From `StoreInventory`: per store, the products ranged, those below their `ReorderLevel` and those at zero. Return the ten stores with the most products below reorder level.

**Reference answer**

```sql
SELECT s.StoreName, COUNT(*) AS Ranged,
       SUM(CASE WHEN i.QuantityOnHand < i.ReorderLevel THEN 1 ELSE 0 END) AS BelowReorder,
       SUM(CASE WHEN i.QuantityOnHand = 0 THEN 1 ELSE 0 END) AS Empty
FROM retail.StoreInventory i
JOIN retail.Stores s ON s.StoreID = i.StoreID
GROUP BY s.StoreName
ORDER BY BelowReorder DESC, s.StoreName
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY;
```

**Result on the full data:** 10 rows; the first 5:

| StoreName | Ranged | BelowReorder | Empty |
|---|---|---|---|
| Maple & Main Tulsa | 20 | 6 | 1 |
| Maple & Main Dallas | 20 | 5 | 0 |
| Maple & Main Denver | 20 | 5 | 0 |
| Maple & Main Phoenix | 20 | 5 | 1 |
| Maple & Main Boise | 20 | 4 | 1 |

### RETAIL-FULL-B13: Orders per month

*Orders*

Per month of `OrderDate` (its first day, with `DATEFROMPARTS`): orders, total value and the average order value (two decimals).

**Reference answer**

```sql
SELECT DATEFROMPARTS(YEAR(OrderDate), MONTH(OrderDate), 1) AS Month, COUNT(*) AS Orders, SUM(OrderTotal) AS Value,
       CAST(AVG(OrderTotal) AS DECIMAL(8,2)) AS AvgOrder
FROM retail.Orders
GROUP BY DATEFROMPARTS(YEAR(OrderDate), MONTH(OrderDate), 1)
ORDER BY Month;
```

**Result on the full data:** 12 rows; the first 5:

| Month | Orders | Value | AvgOrder |
|---|---|---|---|
| 2024-01-01 | 21 | 1297.92 | 61.81 |
| 2024-02-01 | 19 | 1356.51 | 71.40 |
| 2024-03-01 | 20 | 1218.10 | 60.91 |
| 2024-04-01 | 20 | 1294.45 | 64.72 |
| 2024-05-01 | 20 | 1334.07 | 66.70 |

### RETAIL-FULL-B14: How quickly orders are paid

*Payments*

Join `Payments` to `Orders`: per number of days from `OrderDate` to `PaymentDate`, the payments and the amount.

**Reference answer**

```sql
SELECT DATEDIFF(day, o.OrderDate, p.PaymentDate) AS DaysToPay, COUNT(*) AS Payments, SUM(p.PaidAmount) AS Amount
FROM retail.Payments p
JOIN retail.Orders o ON o.OrderID = p.OrderID
GROUP BY DATEDIFF(day, o.OrderDate, p.PaymentDate)
ORDER BY DaysToPay;
```

**Result on the full data:** 2 rows:

| DaysToPay | Payments | Amount |
|---|---|---|
| 1 | 228 | 13142.88 |
| 2 | 32 | 1362.23 |

### RETAIL-FULL-B15: Workflow transitions

*Status history*

Count the rows of `OrderStatusHistory` per transition (`FromStatus` → `ToStatus`, show `(new)` when the from-status is NULL), with the first and last `ChangedAt`.

**Reference answer**

```sql
SELECT CONCAT(COALESCE(FromStatus, '(new)'), ' -> ', ToStatus) AS Transition, COUNT(*) AS Changes,
       MIN(ChangedAt) AS First, MAX(ChangedAt) AS Last
FROM retail.OrderStatusHistory
GROUP BY COALESCE(FromStatus, '(new)'), ToStatus
ORDER BY Changes DESC;
```

**Result on the full data:** 3 rows:

| Transition | Changes | First | Last |
|---|---|---|---|
| (new) -> Pending | 240 | 2024-01-01 17:06:10 | 2024-12-31 08:39:11 |
| Pending -> Open | 228 | 2024-01-02 19:30:10 | 2024-12-13 11:42:41 |
| Open -> Closed | 204 | 2024-01-03 08:08:10 | 2024-11-07 21:57:23 |

## Intermediate

### RETAIL-FULL-I01: Order totals against their lines

*Reconciliation*

Aggregate `OrderItems` per order first, then compare with `OrderTotal`. Per `OrderStatus`: orders, the header total, the line total, and the orders whose total differs from their lines.

**Reference answer**

```sql
WITH l AS (SELECT OrderID, SUM(Quantity * UnitPrice) AS LineTotal FROM retail.OrderItems GROUP BY OrderID)
SELECT o.OrderStatus, COUNT(*) AS Orders, SUM(o.OrderTotal) AS HeaderTotal, SUM(l.LineTotal) AS LineTotal,
       SUM(CASE WHEN o.OrderTotal <> l.LineTotal THEN 1 ELSE 0 END) AS Mismatches
FROM retail.Orders o
JOIN l ON l.OrderID = o.OrderID
GROUP BY o.OrderStatus
ORDER BY Orders DESC;
```

**Result on the full data:** 3 rows:

| OrderStatus | Orders | HeaderTotal | LineTotal | Mismatches |
|---|---|---|---|---|
| Closed | 204 | 13841.31 | 13841.31 | 0 |
| Open | 24 | 1327.44 | 1327.44 | 0 |
| Pending | 12 | 854.58 | 854.58 | 0 |

### RETAIL-FULL-I02: Paid and outstanding

*Payments*

Per `OrderStatus`: orders, value, amount paid, outstanding (value − paid) and orders with no payment. Sum the payments per order before the join.

**Reference answer**

```sql
WITH p AS (SELECT OrderID, SUM(PaidAmount) AS Paid FROM retail.Payments GROUP BY OrderID)
SELECT o.OrderStatus, COUNT(*) AS Orders, SUM(o.OrderTotal) AS Value, SUM(COALESCE(p.Paid, 0)) AS Paid,
       SUM(o.OrderTotal - COALESCE(p.Paid, 0)) AS Outstanding,
       SUM(CASE WHEN p.OrderID IS NULL THEN 1 ELSE 0 END) AS Unpaid
FROM retail.Orders o
LEFT JOIN p ON p.OrderID = o.OrderID
GROUP BY o.OrderStatus
ORDER BY Orders DESC;
```

**Result on the full data:** 3 rows:

| OrderStatus | Orders | Value | Paid | Outstanding | Unpaid |
|---|---|---|---|---|---|
| Closed | 204 | 13841.31 | 13841.31 | 0 | 0 |
| Open | 24 | 1327.44 | 663.80 | 663.64 | 0 |
| Pending | 12 | 854.58 | 0 | 854.58 | 12 |

### RETAIL-FULL-I03: Sales by department

*Categories*

For Closed orders: per department and category, units sold and sales value. Walk `OrderItems` → `ProductAttributes` → category → parent category.

**Reference answer**

```sql
WITH pc AS (
    SELECT a.ProductID, c.CategoryName AS Category, d.CategoryName AS Department
    FROM retail.ProductAttributes a
    JOIN retail.ProductCategories c ON c.CategoryID = a.CategoryID
    JOIN retail.ProductCategories d ON d.CategoryID = c.ParentCategoryID
)
SELECT pc.Department, pc.Category, SUM(i.Quantity) AS Units, SUM(i.Quantity * i.UnitPrice) AS Sales
FROM retail.OrderItems i
JOIN retail.Orders o ON o.OrderID = i.OrderID
JOIN pc ON pc.ProductID = i.ProductID
WHERE o.OrderStatus = 'Closed'
GROUP BY pc.Department, pc.Category
ORDER BY pc.Department, Sales DESC;
```

**Result on the full data:** 9 rows; the first 5:

| Department | Category | Units | Sales |
|---|---|---|---|
| Home | Home Decor | 104 | 2531.86 |
| Home | Bath & Towels | 27 | 492.10 |
| Home | Cleaning | 38 | 327.64 |
| Kitchen | Kitchen & Dining | 199 | 3912.19 |
| Lifestyle | Bags & Travel | 129 | 3387.34 |

### RETAIL-FULL-I04: Lines sold below today's price

*Prices*

Order lines keep their historical price; `Products.UnitPrice` is today's. Per department: lines, lines sold below today's price, their share in percent (one decimal) and the average price ratio of those lines (line price / today's price, three decimals).

**Reference answer**

```sql
WITH pc AS (
    SELECT a.ProductID, c.CategoryName AS Category, d.CategoryName AS Department
    FROM retail.ProductAttributes a
    JOIN retail.ProductCategories c ON c.CategoryID = a.CategoryID
    JOIN retail.ProductCategories d ON d.CategoryID = c.ParentCategoryID
)
SELECT pc.Department, COUNT(*) AS Lines,
       SUM(CASE WHEN i.UnitPrice < p.UnitPrice THEN 1 ELSE 0 END) AS BelowToday,
       CAST(100.0 * SUM(CASE WHEN i.UnitPrice < p.UnitPrice THEN 1 ELSE 0 END) / COUNT(*) AS DECIMAL(5,1)) AS SharePct,
       CAST(AVG(CASE WHEN i.UnitPrice < p.UnitPrice THEN i.UnitPrice / p.UnitPrice END) AS DECIMAL(5,3)) AS AvgRatio
FROM retail.OrderItems i
JOIN retail.Products p ON p.ProductID = i.ProductID
JOIN pc ON pc.ProductID = i.ProductID
GROUP BY pc.Department
ORDER BY SharePct DESC;
```

**Result on the full data:** 3 rows:

| Department | Lines | BelowToday | SharePct | AvgRatio |
|---|---|---|---|---|
| Kitchen | 171 | 50 | 29.2 | 0.900 |
| Lifestyle | 227 | 57 | 25.1 | 0.900 |
| Home | 126 | 28 | 22.2 | 0.900 |

**Teaching note:** Every lower price is about 90% of today's: the catalogue prices went up by roughly 11% after those orders.

### RETAIL-FULL-I05: Customers who never ordered

*Customers*

List the customers without any order, with region, primary city and whether they gave a Billing address.

**Reference answer**

```sql
SELECT c.CustomerCode, c.CustomerName, c.Region, a.City,
       CASE WHEN b.AddressID IS NULL THEN 'No' ELSE 'Yes' END AS HasBilling
FROM retail.Customers c
JOIN retail.CustomerAddresses a ON a.CustomerID = c.CustomerID AND a.IsPrimary = 1
LEFT JOIN retail.CustomerAddresses b ON b.CustomerID = c.CustomerID AND b.AddressType = 'Billing'
WHERE NOT EXISTS (SELECT 1 FROM retail.Orders o WHERE o.CustomerID = c.CustomerID)
ORDER BY c.CustomerCode;
```

**Result on the full data:** 11 rows; the first 5:

| CustomerCode | CustomerName | Region | City | HasBilling |
|---|---|---|---|---|
| CUS-000002 | Liam Shah | South | Tulsa | No |
| CUS-000005 | Amelia Kim | South | Tampa | No |
| CUS-000018 | Benjamin Davis | West | Seattle | No |
| CUS-000045 | Evelyn Nguyen | South | Tulsa | No |
| CUS-000047 | Harper Clark | East | Richmond | No |

**Teaching note:** None of them is a loyalty member: points are earned on orders, so members always have one.

### RETAIL-FULL-I06: Carrier delivery times

*Carriers*

For delivered shipments: per carrier, shipments, the average days from `ShippedDate` to `DeliveredDate` (two decimals), the longest, and the late ones (more than 5 days) with their share in percent (one decimal).

**Reference answer**

```sql
SELECT CarrierName, COUNT(*) AS Delivered,
       CAST(AVG(1.0 * DATEDIFF(day, ShippedDate, DeliveredDate)) AS DECIMAL(5,2)) AS AvgDays,
       MAX(DATEDIFF(day, ShippedDate, DeliveredDate)) AS Longest,
       SUM(CASE WHEN DATEDIFF(day, ShippedDate, DeliveredDate) > 5 THEN 1 ELSE 0 END) AS Late,
       CAST(100.0 * SUM(CASE WHEN DATEDIFF(day, ShippedDate, DeliveredDate) > 5 THEN 1 ELSE 0 END) / COUNT(*) AS DECIMAL(5,1)) AS LatePct
FROM retail.OrderFulfillments
WHERE FulfillmentStatus = 'Delivered'
GROUP BY CarrierName
ORDER BY LatePct;
```

**Result on the full data:** 3 rows:

| CarrierName | Delivered | AvgDays | Longest | Late | LatePct |
|---|---|---|---|---|---|
| Harbor Parcel | 39 | 3.85 | 6 | 3 | 7.7 |
| Prairie Express | 53 | 4.02 | 6 | 10 | 18.9 |
| Summit Courier | 56 | 4.20 | 6 | 15 | 26.8 |

### RETAIL-FULL-I07: Sales by fulfilling store

*Stores*

Per store that fulfilled orders: orders, in-store orders, shipped orders and their value. Return the ten stores with the most value, with their format.

**Reference answer**

```sql
SELECT s.StoreName, s.StoreFormat, COUNT(*) AS Orders,
       SUM(CASE WHEN f.FulfillmentType = 'InStore' THEN 1 ELSE 0 END) AS InStore,
       SUM(CASE WHEN f.FulfillmentType = 'Ship' THEN 1 ELSE 0 END) AS Shipped,
       SUM(o.OrderTotal) AS Value
FROM retail.OrderFulfillments f
JOIN retail.Orders o ON o.OrderID = f.OrderID
JOIN retail.Stores s ON s.StoreID = f.StoreID
GROUP BY s.StoreName, s.StoreFormat
ORDER BY Value DESC, s.StoreName
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY;
```

**Result on the full data:** 10 rows; the first 5:

| StoreName | StoreFormat | Orders | InStore | Shipped | Value |
|---|---|---|---|---|---|
| Maple & Main Austin | Outlet | 18 | 10 | 8 | 1503.72 |
| Maple & Main Portland | Outlet | 16 | 4 | 12 | 983.91 |
| Maple & Main Columbus | Outlet | 13 | 6 | 7 | 778.05 |
| Maple & Main Denver | Outlet | 9 | 3 | 6 | 773.54 |
| Maple & Main Charlotte | Standard | 9 | 3 | 6 | 749.09 |

### RETAIL-FULL-I08: Return rate by category

*Returns*

For Closed orders: per category, units sold, units returned and the return rate in percent (one decimal). Aggregate the returns per line first. Order by rate, highest first.

**Reference answer**

```sql
WITH pc AS (
    SELECT a.ProductID, c.CategoryName AS Category, d.CategoryName AS Department
    FROM retail.ProductAttributes a
    JOIN retail.ProductCategories c ON c.CategoryID = a.CategoryID
    JOIN retail.ProductCategories d ON d.CategoryID = c.ParentCategoryID
),
r AS (SELECT OrderItemID, SUM(ReturnQuantity) AS Returned FROM retail.Returns GROUP BY OrderItemID)
SELECT pc.Category, SUM(i.Quantity) AS Sold, SUM(COALESCE(r.Returned, 0)) AS Returned,
       CAST(100.0 * SUM(COALESCE(r.Returned, 0)) / SUM(i.Quantity) AS DECIMAL(5,1)) AS ReturnPct
FROM retail.OrderItems i
JOIN retail.Orders o ON o.OrderID = i.OrderID
JOIN pc ON pc.ProductID = i.ProductID
LEFT JOIN r ON r.OrderItemID = i.OrderItemID
WHERE o.OrderStatus = 'Closed'
GROUP BY pc.Category
ORDER BY ReturnPct DESC, pc.Category;
```

**Result on the full data:** 9 rows; the first 5:

| Category | Sold | Returned | ReturnPct |
|---|---|---|---|
| Fitness | 32 | 4 | 12.5 |
| Bath & Towels | 27 | 2 | 7.4 |
| Garden | 29 | 2 | 6.9 |
| Kitchen & Dining | 199 | 12 | 6 |
| Cleaning | 38 | 2 | 5.3 |

### RETAIL-FULL-I09: Promotion orders against the rest

*Promotions*

Compare orders with a promotion and without: orders, value, average order value and average lines per order (two decimals). Group by `Yes` / `No`.

**Reference answer**

```sql
WITH l AS (SELECT OrderID, COUNT(*) AS Lines FROM retail.OrderItems GROUP BY OrderID)
SELECT CASE WHEN op.OrderID IS NULL THEN 'No' ELSE 'Yes' END AS Promotion, COUNT(*) AS Orders,
       SUM(o.OrderTotal) AS Value, CAST(AVG(o.OrderTotal) AS DECIMAL(8,2)) AS AvgOrder,
       CAST(AVG(1.0 * l.Lines) AS DECIMAL(5,2)) AS AvgLines
FROM retail.Orders o
JOIN l ON l.OrderID = o.OrderID
LEFT JOIN retail.OrderPromotions op ON op.OrderID = o.OrderID
GROUP BY CASE WHEN op.OrderID IS NULL THEN 'No' ELSE 'Yes' END
ORDER BY Promotion;
```

**Result on the full data:** 2 rows:

| Promotion | Orders | Value | AvgOrder | AvgLines |
|---|---|---|---|---|
| No | 145 | 9959.38 | 68.69 | 2.27 |
| Yes | 95 | 6063.95 | 63.83 | 2.05 |

### RETAIL-FULL-I10: Checking the loyalty rules

*Loyalty*

Recompute every member's points (whole dollars of their Closed order totals, `FLOOR`) and tier (Gold ≥ 1,000, Silver ≥ 400, else Bronze). Per stored tier: members, their Closed spend, points mismatches and tier mismatches.

**Reference answer**

```sql
WITH s AS (SELECT CustomerID, SUM(OrderTotal) AS Spend FROM retail.Orders WHERE OrderStatus = 'Closed' GROUP BY CustomerID),
m AS (
    SELECT m.Tier, m.PointsBalance, COALESCE(s.Spend, 0) AS Spend, FLOOR(COALESCE(s.Spend, 0)) AS Points
    FROM retail.LoyaltyMembers m
    LEFT JOIN s ON s.CustomerID = m.CustomerID
)
SELECT Tier, COUNT(*) AS Members, SUM(Spend) AS Spend,
       SUM(CASE WHEN PointsBalance <> Points THEN 1 ELSE 0 END) AS PointMismatches,
       SUM(CASE WHEN Tier <> CASE WHEN Points >= 1000 THEN 'Gold' WHEN Points >= 400 THEN 'Silver' ELSE 'Bronze' END
                THEN 1 ELSE 0 END) AS TierMismatches
FROM m
GROUP BY Tier
ORDER BY Spend DESC;
```

**Result on the full data:** 2 rows:

| Tier | Members | Spend | PointMismatches | TierMismatches |
|---|---|---|---|---|
| Bronze | 61 | 9843.80 | 0 | 0 |
| Silver | 2 | 1013.02 | 0 | 0 |

### RETAIL-FULL-I11: Ratings by brand

*Reviews*

Per brand with at least three reviews: reviews, average rating (two decimals) and the 1- and 2-star reviews. Order by average rating, lowest first.

**Reference answer**

```sql
SELECT a.Brand, COUNT(*) AS Reviews, CAST(AVG(1.0 * r.Rating) AS DECIMAL(4,2)) AS AvgRating,
       SUM(CASE WHEN r.Rating <= 2 THEN 1 ELSE 0 END) AS LowRatings
FROM retail.ProductReviews r
JOIN retail.ProductAttributes a ON a.ProductID = r.ProductID
GROUP BY a.Brand
HAVING COUNT(*) >= 3
ORDER BY AvgRating, a.Brand;
```

**Result on the full data:** 11 rows; the first 5:

| Brand | Reviews | AvgRating | LowRatings |
|---|---|---|---|
| Laurel Creek | 5 | 3.20 | 1 |
| Juniper Hill | 7 | 3.57 | 2 |
| Prairie Creek | 12 | 3.67 | 3 |
| Aspen Crest | 3 | 4 | 0 |
| Copper Trail | 8 | 4 | 1 |

### RETAIL-FULL-I12: Store teams

*Staff*

Join `Employees` to itself: per Store Manager, the store, the direct reports and how many of them are Active. Return the stores with the largest teams first (top ten).

**Reference answer**

```sql
SELECT s.StoreName, CONCAT(m.FirstName, ' ', m.LastName) AS Manager, COUNT(e.EmployeeID) AS Reports,
       SUM(CASE WHEN e.EmploymentStatus = 'Active' THEN 1 ELSE 0 END) AS ActiveReports
FROM retail.Employees m
JOIN retail.Stores s ON s.StoreID = m.StoreID
LEFT JOIN retail.Employees e ON e.ManagerEmployeeID = m.EmployeeID
WHERE m.ManagerEmployeeID IS NULL
GROUP BY s.StoreName, m.FirstName, m.LastName
ORDER BY Reports DESC, s.StoreName
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY;
```

**Result on the full data:** 10 rows; the first 5:

| StoreName | Manager | Reports | ActiveReports |
|---|---|---|---|
| Maple & Main Atlanta | Evelyn Robinson | 5 | 4 |
| Maple & Main Austin | Olivia Robinson | 5 | 5 |
| Maple & Main Boise | Evelyn Singh | 5 | 4 |
| Maple & Main Charlotte | Isabella Foster | 5 | 5 |
| Maple & Main Columbus | Charlotte Hughes | 5 | 5 |

### RETAIL-FULL-I13: Hours in each status

*Status history*

Pivot the status history to one row per order (time of Pending, Open and Closed). Per channel, for Closed orders: orders, average hours Pending → Open and Open → Closed (one decimal).

**Reference answer**

```sql
WITH h AS (
    SELECT OrderID,
           MAX(CASE WHEN ToStatus = 'Pending' THEN ChangedAt END) AS PendingAt,
           MAX(CASE WHEN ToStatus = 'Open' THEN ChangedAt END) AS OpenAt,
           MAX(CASE WHEN ToStatus = 'Closed' THEN ChangedAt END) AS ClosedAt
    FROM retail.OrderStatusHistory
    GROUP BY OrderID
)
SELECT CASE o.SalesChannel WHEN 'A' THEN 'Web' WHEN 'B' THEN 'Store' ELSE 'Phone' END AS Channel, COUNT(*) AS Orders,
       CAST(AVG(DATEDIFF(minute, h.PendingAt, h.OpenAt) / 60.0) AS DECIMAL(6,1)) AS PendingHours,
       CAST(AVG(DATEDIFF(minute, h.OpenAt, h.ClosedAt) / 60.0) AS DECIMAL(6,1)) AS OpenHours
FROM h
JOIN retail.Orders o ON o.OrderID = h.OrderID
WHERE h.ClosedAt IS NOT NULL
GROUP BY o.SalesChannel
ORDER BY Channel;
```

**Result on the full data:** 3 rows:

| Channel | Orders | PendingHours | OpenHours |
|---|---|---|---|
| Phone | 23 | 19.2 | 19.4 |
| Store | 56 | 19 | 17.2 |
| Web | 125 | 18.1 | 16.7 |

### RETAIL-FULL-I14: Reorder needs by region

*Shelf stock*

For shelves below their reorder level: per store region, the shelves, the units needed to reach the reorder level and the value of those units at today's price.

**Reference answer**

```sql
SELECT s.Region, COUNT(*) AS Shelves, SUM(i.ReorderLevel - i.QuantityOnHand) AS UnitsShort,
       SUM((i.ReorderLevel - i.QuantityOnHand) * p.UnitPrice) AS ValueShort
FROM retail.StoreInventory i
JOIN retail.Stores s ON s.StoreID = i.StoreID
JOIN retail.Products p ON p.ProductID = i.ProductID
WHERE i.QuantityOnHand < i.ReorderLevel
GROUP BY s.Region
ORDER BY UnitsShort DESC;
```

**Result on the full data:** 4 rows:

| Region | Shelves | UnitsShort | ValueShort |
|---|---|---|---|
| South | 29 | 227 | 5379.80 |
| West | 24 | 184 | 3993.80 |
| North | 13 | 73 | 1861.30 |
| East | 8 | 50 | 803.95 |

### RETAIL-FULL-I15: How often customers order

*Customers*

Bucket the customers by their number of orders: `0`, `1`, `2-3`, `4+`. Per bucket: customers and the value they ordered.

**Reference answer**

```sql
WITH c AS (
    SELECT c.CustomerID, COUNT(o.OrderID) AS Orders, COALESCE(SUM(o.OrderTotal), 0) AS Value
    FROM retail.Customers c
    LEFT JOIN retail.Orders o ON o.CustomerID = c.CustomerID
    GROUP BY c.CustomerID
)
SELECT CASE WHEN Orders = 0 THEN '0' WHEN Orders = 1 THEN '1' WHEN Orders <= 3 THEN '2-3' ELSE '4+' END AS Bucket,
       COUNT(*) AS Customers, SUM(Value) AS Value
FROM c
GROUP BY CASE WHEN Orders = 0 THEN '0' WHEN Orders = 1 THEN '1' WHEN Orders <= 3 THEN '2-3' ELSE '4+' END
ORDER BY Bucket;
```

**Result on the full data:** 4 rows:

| Bucket | Customers | Value |
|---|---|---|
| 0 | 11 | 0 |
| 1 | 20 | 911.06 |
| 2-3 | 47 | 7688.53 |
| 4+ | 22 | 7423.74 |

## Advanced

### RETAIL-FULL-A01: Loyalty discount used by non-members

*Audit*

`LOYAL524` is for loyalty members only. List the orders that used it although the customer has no `LoyaltyMembers` row: reference, date, customer and total.

**Reference answer**

```sql
SELECT o.OrderReference, o.OrderDate, c.CustomerName, o.OrderTotal
FROM retail.OrderPromotions op
JOIN retail.Promotions p ON p.PromotionID = op.PromotionID
JOIN retail.Orders o ON o.OrderID = op.OrderID
JOIN retail.Customers c ON c.CustomerID = o.CustomerID
WHERE p.PromotionCode = 'LOYAL524'
  AND NOT EXISTS (SELECT 1 FROM retail.LoyaltyMembers m WHERE m.CustomerID = o.CustomerID)
ORDER BY o.OrderDate, o.OrderReference;
```

**Result on the full data:** 14 rows; the first 5:

| OrderReference | OrderDate | CustomerName | OrderTotal |
|---|---|---|---|
| RET-20240107-00005 | 2024-01-07 | Samuel Singh | 74 |
| RET-20240303-00042 | 2024-03-03 | Charlotte Brooks | 82.45 |
| RET-20240309-00046 | 2024-03-09 | Scarlett Lewis | 30 |
| RET-20240312-00048 | 2024-03-12 | Grace Wilson | 17.55 |
| RET-20240601-00101 | 2024-06-01 | Scarlett Lewis | 73.45 |

**Teaching note:** A real finding in the data: 14 orders got the member discount without a membership.

### RETAIL-FULL-A02: Staff hired before their store opened

*Audit*

Find the employees whose `HireDate` is before their store's `OpenedDate`. Per store: such employees and the largest gap in days. Order by employees, most first.

**Reference answer**

```sql
SELECT s.StoreName, s.OpenedDate, COUNT(*) AS Employees,
       MAX(DATEDIFF(day, e.HireDate, s.OpenedDate)) AS MaxDaysEarly
FROM retail.Employees e
JOIN retail.Stores s ON s.StoreID = e.StoreID
WHERE e.HireDate < s.OpenedDate
GROUP BY s.StoreName, s.OpenedDate
ORDER BY Employees DESC, s.StoreName;
```

**Result on the full data:** 18 rows; the first 5:

| StoreName | OpenedDate | Employees | MaxDaysEarly |
|---|---|---|---|
| Maple & Main Baltimore | 2020-12-02 | 5 | 2345 |
| Maple & Main Portland | 2020-02-18 | 4 | 2787 |
| Maple & Main Seattle | 2016-09-22 | 4 | 2089 |
| Maple & Main Tulsa | 2017-07-09 | 4 | 1444 |
| Maple & Main Detroit | 2019-12-28 | 3 | 3748 |

**Teaching note:** Either staff moved from another store and kept their first hire date, or the hire dates are wrong: a question for HR, not something to fix in the query.

### RETAIL-FULL-A03: Reviews of returned lines

*Reviews*

Compare the reviews of lines that were returned with the others: reviews, average rating (two decimals) and 1-star reviews.

**Reference answer**

```sql
SELECT CASE WHEN r.ReturnID IS NULL THEN 'Kept' ELSE 'Returned' END AS Line, COUNT(*) AS Reviews,
       CAST(AVG(1.0 * v.Rating) AS DECIMAL(4,2)) AS AvgRating,
       SUM(CASE WHEN v.Rating = 1 THEN 1 ELSE 0 END) AS OneStar
FROM retail.ProductReviews v
LEFT JOIN retail.Returns r ON r.OrderItemID = v.OrderItemID
GROUP BY CASE WHEN r.ReturnID IS NULL THEN 'Kept' ELSE 'Returned' END
ORDER BY Line;
```

**Result on the full data:** 2 rows:

| Line | Reviews | AvgRating | OneStar |
|---|---|---|---|
| Kept | 64 | 4.13 | 3 |
| Returned | 4 | 1.50 | 3 |

### RETAIL-FULL-A04: Best sellers per department

*Ranking*

For Closed orders, rank the products inside their department by sales value with `ROW_NUMBER` and return the top three of each department.

**Reference answer**

```sql
WITH pc AS (
    SELECT a.ProductID, c.CategoryName AS Category, d.CategoryName AS Department
    FROM retail.ProductAttributes a
    JOIN retail.ProductCategories c ON c.CategoryID = a.CategoryID
    JOIN retail.ProductCategories d ON d.CategoryID = c.ParentCategoryID
),
s AS (
    SELECT pc.Department, p.ProductName, SUM(i.Quantity * i.UnitPrice) AS Sales
    FROM retail.OrderItems i
    JOIN retail.Orders o ON o.OrderID = i.OrderID
    JOIN retail.Products p ON p.ProductID = i.ProductID
    JOIN pc ON pc.ProductID = i.ProductID
    WHERE o.OrderStatus = 'Closed'
    GROUP BY pc.Department, p.ProductName
),
r AS (SELECT *, ROW_NUMBER() OVER (PARTITION BY Department ORDER BY Sales DESC, ProductName) AS Rnk FROM s)
SELECT Department, Rnk, ProductName, Sales
FROM r
WHERE Rnk <= 3
ORDER BY Department, Rnk;
```

**Result on the full data:** 9 rows; the first 5:

| Department | Rnk | ProductName | Sales |
|---|---|---|---|
| Home | 1 | Fleece Throw 150cm - Sage | 514.05 |
| Home | 2 | Fleece Throw 150cm - Slate | 345 |
| Home | 3 | Linen Cushion Cover 45cm - Sage | 250.87 |
| Kitchen | 1 | Lunch Tote 8L - Sand | 263.95 |
| Kitchen | 2 | Lunch Tote 8L - Sage | 241 |

### RETAIL-FULL-A05: Monthly sales with growth

*Trends*

Per month of 2024: Closed and Open order value, the running total with `SUM() OVER`, and the change from the previous month in percent with `LAG` (one decimal).

**Reference answer**

```sql
WITH m AS (
    SELECT DATEFROMPARTS(YEAR(OrderDate), MONTH(OrderDate), 1) AS Month, SUM(OrderTotal) AS Value
    FROM retail.Orders
    WHERE OrderStatus IN ('Closed', 'Open')
    GROUP BY DATEFROMPARTS(YEAR(OrderDate), MONTH(OrderDate), 1)
)
SELECT Month, Value, SUM(Value) OVER (ORDER BY Month) AS RunningTotal,
       CAST(100.0 * (Value - LAG(Value) OVER (ORDER BY Month)) / LAG(Value) OVER (ORDER BY Month) AS DECIMAL(6,1)) AS ChangePct
FROM m
ORDER BY Month;
```

**Result on the full data:** 12 rows; the first 5:

| Month | Value | RunningTotal | ChangePct |
|---|---|---|---|
| 2024-01-01 | 1297.92 | 1297.92 | NULL |
| 2024-02-01 | 1356.51 | 2654.43 | 4.5 |
| 2024-03-01 | 1218.10 | 3872.53 | -10.2 |
| 2024-04-01 | 1294.45 | 5166.98 | 6.3 |
| 2024-05-01 | 1334.07 | 6501.05 | 3.1 |

### RETAIL-FULL-A06: Days between orders

*Customers*

Use `LAG` to find the days between each customer's consecutive orders. Per customer region: customers with a repeat order, the average gap (one decimal) and the shortest and longest gap.

**Reference answer**

```sql
WITH g AS (
    SELECT CustomerID,
           DATEDIFF(day, LAG(OrderDate) OVER (PARTITION BY CustomerID ORDER BY OrderDate, OrderID), OrderDate) AS Gap
    FROM retail.Orders
)
SELECT c.Region, COUNT(DISTINCT g.CustomerID) AS Customers, CAST(AVG(1.0 * g.Gap) AS DECIMAL(6,1)) AS AvgGap,
       MIN(g.Gap) AS Shortest, MAX(g.Gap) AS Longest
FROM g
JOIN retail.Customers c ON c.CustomerID = g.CustomerID
WHERE g.Gap IS NOT NULL
GROUP BY c.Region
ORDER BY AvgGap;
```

**Result on the full data:** 4 rows:

| Region | Customers | AvgGap | Shortest | Longest |
|---|---|---|---|---|
| West | 16 | 72.4 | 2 | 281 |
| North | 18 | 76.3 | 5 | 284 |
| East | 10 | 76.7 | 5 | 243 |
| South | 25 | 87.6 | 2 | 320 |

### RETAIL-FULL-A07: Customer value quartiles

*Customers*

Split the customers with a Closed order into four groups by their Closed value with `NTILE(4)` (1 = highest). Per quartile: customers, value, its share of all Closed value in percent (one decimal), the average orders per customer (two decimals) and the loyalty members.

**Reference answer**

```sql
WITH c AS (
    SELECT CustomerID, COUNT(*) AS Orders, SUM(OrderTotal) AS Value
    FROM retail.Orders WHERE OrderStatus = 'Closed' GROUP BY CustomerID
),
q AS (SELECT *, NTILE(4) OVER (ORDER BY Value DESC, CustomerID) AS Quartile FROM c)
SELECT q.Quartile, COUNT(*) AS Customers, SUM(q.Value) AS Value,
       CAST(100.0 * SUM(q.Value) / (SELECT SUM(Value) FROM c) AS DECIMAL(5,1)) AS SharePct,
       CAST(AVG(1.0 * q.Orders) AS DECIMAL(5,2)) AS AvgOrders,
       COUNT(m.LoyaltyID) AS Members
FROM q
LEFT JOIN retail.LoyaltyMembers m ON m.CustomerID = q.CustomerID
GROUP BY q.Quartile
ORDER BY q.Quartile;
```

**Result on the full data:** 4 rows:

| Quartile | Customers | Value | SharePct | AvgOrders | Members |
|---|---|---|---|---|---|
| 1 | 22 | 7107.44 | 51.3 | 3.82 | 19 |
| 2 | 22 | 3719.75 | 26.9 | 2.55 | 17 |
| 3 | 21 | 2147.60 | 15.5 | 1.90 | 12 |
| 4 | 21 | 866.52 | 6.3 | 1.14 | 15 |

### RETAIL-FULL-A08: Categories bought together

*Baskets*

Join `OrderItems` to itself on the order (the first line's category name before the second's) and return the ten category pairs that appear together in the most orders.

**Reference answer**

```sql
WITH pc AS (
    SELECT a.ProductID, c.CategoryName AS Category, d.CategoryName AS Department
    FROM retail.ProductAttributes a
    JOIN retail.ProductCategories c ON c.CategoryID = a.CategoryID
    JOIN retail.ProductCategories d ON d.CategoryID = c.ParentCategoryID
),
l AS (SELECT DISTINCT i.OrderID, pc.Category FROM retail.OrderItems i JOIN pc ON pc.ProductID = i.ProductID)
SELECT a.Category AS CategoryA, b.Category AS CategoryB, COUNT(*) AS Orders
FROM l a
JOIN l b ON b.OrderID = a.OrderID AND a.Category < b.Category
GROUP BY a.Category, b.Category
ORDER BY Orders DESC, CategoryA, CategoryB
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY;
```

**Result on the full data:** 10 rows; the first 5:

| CategoryA | CategoryB | Orders |
|---|---|---|
| Bags & Travel | Kitchen & Dining | 36 |
| Home Decor | Kitchen & Dining | 35 |
| Bags & Travel | Home Decor | 26 |
| Kitchen & Dining | Office & Lighting | 19 |
| Garden | Kitchen & Dining | 12 |

### RETAIL-FULL-A09: On-time delivery by quarter

*Carriers*

Per quarter of `ShippedDate` and carrier: delivered shipments and the share delivered within 5 days in percent (one decimal). Pivot the carriers into columns.

**Reference answer**

```sql
WITH d AS (
    SELECT CONCAT('Q', DATEPART(quarter, ShippedDate)) AS Quarter, CarrierName,
           CASE WHEN DATEDIFF(day, ShippedDate, DeliveredDate) <= 5 THEN 1.0 ELSE 0.0 END AS OnTime
    FROM retail.OrderFulfillments
    WHERE FulfillmentStatus = 'Delivered'
)
SELECT Quarter, COUNT(*) AS Delivered,
       CAST(100 * AVG(CASE WHEN CarrierName = 'Harbor Parcel' THEN OnTime END) AS DECIMAL(5,1)) AS HarborParcel,
       CAST(100 * AVG(CASE WHEN CarrierName = 'Prairie Express' THEN OnTime END) AS DECIMAL(5,1)) AS PrairieExpress,
       CAST(100 * AVG(CASE WHEN CarrierName = 'Summit Courier' THEN OnTime END) AS DECIMAL(5,1)) AS SummitCourier
FROM d
GROUP BY Quarter
ORDER BY Quarter;
```

**Result on the full data:** 4 rows:

| Quarter | Delivered | HarborParcel | PrairieExpress | SummitCourier |
|---|---|---|---|---|
| Q1 | 44 | 100 | 92.9 | 76.2 |
| Q2 | 45 | 100 | 70.6 | 66.7 |
| Q3 | 42 | 90.9 | 76.9 | 83.3 |
| Q4 | 17 | 66.7 | 88.9 | 0 |

### RETAIL-FULL-A10: Promotions customers missed

*Promotions*

For each seasonal promotion (all but `LOYAL524`), count the orders placed inside its window that did not use any promotion, and their value. Order by start date.

**Reference answer**

```sql
SELECT p.PromotionCode, p.StartDate, p.EndDate, COUNT(o.OrderID) AS OrdersWithout, COALESCE(SUM(o.OrderTotal), 0) AS Value
FROM retail.Promotions p
LEFT JOIN retail.Orders o ON o.OrderDate >= p.StartDate AND o.OrderDate <= p.EndDate
     AND NOT EXISTS (SELECT 1 FROM retail.OrderPromotions op WHERE op.OrderID = o.OrderID)
WHERE p.PromotionCode <> 'LOYAL524'
GROUP BY p.PromotionCode, p.StartDate, p.EndDate
ORDER BY p.StartDate;
```

**Result on the full data:** 11 rows; the first 5:

| PromotionCode | StartDate | EndDate | OrdersWithout | Value |
|---|---|---|---|---|
| NEWYEAR24 | 2024-01-01 | 2024-01-14 | 7 | 512.41 |
| VALENTINE24 | 2024-02-05 | 2024-02-14 | 5 | 395.88 |
| SPRING24 | 2024-03-15 | 2024-04-07 | 11 | 453.88 |
| MOTHERS24 | 2024-05-01 | 2024-05-12 | 3 | 300.31 |
| SUMMER24 | 2024-06-15 | 2024-07-07 | 9 | 1063.44 |

### RETAIL-FULL-A11: Net sales after refunds

*Returns*

Per month: Closed sales by order date, refunds by return date and net sales. Aggregate each side separately and join them on the month.

**Reference answer**

```sql
WITH s AS (
    SELECT DATEFROMPARTS(YEAR(OrderDate), MONTH(OrderDate), 1) AS Month, SUM(OrderTotal) AS Sales
    FROM retail.Orders WHERE OrderStatus = 'Closed' GROUP BY DATEFROMPARTS(YEAR(OrderDate), MONTH(OrderDate), 1)
),
r AS (SELECT DATEFROMPARTS(YEAR(ReturnDate), MONTH(ReturnDate), 1) AS Month, SUM(RefundAmount) AS Refunds FROM retail.Returns GROUP BY DATEFROMPARTS(YEAR(ReturnDate), MONTH(ReturnDate), 1))
SELECT COALESCE(s.Month, r.Month) AS Month, COALESCE(s.Sales, 0) AS Sales, COALESCE(r.Refunds, 0) AS Refunds,
       COALESCE(s.Sales, 0) - COALESCE(r.Refunds, 0) AS NetSales
FROM s
FULL OUTER JOIN r ON r.Month = s.Month
ORDER BY Month;
```

**Result on the full data:** 11 rows; the first 5:

| Month | Sales | Refunds | NetSales |
|---|---|---|---|
| 2024-01-01 | 1297.92 | 49.90 | 1248.02 |
| 2024-02-01 | 1356.51 | 117.45 | 1239.06 |
| 2024-03-01 | 1218.10 | 26.96 | 1191.14 |
| 2024-04-01 | 1294.45 | 81.40 | 1213.05 |
| 2024-05-01 | 1334.07 | 62.40 | 1271.67 |

### RETAIL-FULL-A12: Sales by region and channel

*Pivot*

Pivot the Closed order value by customer `Region` (rows) and channel (columns Web, Store, Phone), with a row total and the web share in percent (one decimal).

**Reference answer**

```sql
SELECT c.Region,
       SUM(CASE WHEN o.SalesChannel = 'A' THEN o.OrderTotal ELSE 0 END) AS Web,
       SUM(CASE WHEN o.SalesChannel = 'B' THEN o.OrderTotal ELSE 0 END) AS Store,
       SUM(CASE WHEN o.SalesChannel = 'C' THEN o.OrderTotal ELSE 0 END) AS Phone,
       SUM(o.OrderTotal) AS Total,
       CAST(100.0 * SUM(CASE WHEN o.SalesChannel = 'A' THEN o.OrderTotal ELSE 0 END) / SUM(o.OrderTotal) AS DECIMAL(5,1)) AS WebPct
FROM retail.Orders o
JOIN retail.Customers c ON c.CustomerID = o.CustomerID
WHERE o.OrderStatus = 'Closed'
GROUP BY c.Region
ORDER BY Total DESC;
```

**Result on the full data:** 4 rows:

| Region | Web | Store | Phone | Total | WebPct |
|---|---|---|---|---|---|
| South | 3067.53 | 1755.20 | 411.43 | 5234.16 | 58.6 |
| North | 1974.20 | 917.14 | 573.81 | 3465.15 | 57 |
| West | 1574.57 | 1174.08 | 332.22 | 3080.87 | 51.1 |
| East | 1168.88 | 431.35 | 460.90 | 2061.13 | 56.7 |

### RETAIL-FULL-A13: Category paths

*Recursion*

Use a recursive CTE to build the path of every category (`Home > Bath & Towels`) starting from the departments, then join the products and their Closed sales. Return the leaf paths with products and sales.

**Reference answer**

```sql
WITH tree AS (
    SELECT CategoryID, CAST(CategoryName AS VARCHAR(200)) AS Path, 1 AS Depth
    FROM retail.ProductCategories WHERE ParentCategoryID IS NULL
    UNION ALL
    SELECT c.CategoryID, CAST(CONCAT(t.Path, ' > ', c.CategoryName) AS VARCHAR(200)), t.Depth + 1
    FROM retail.ProductCategories c
    JOIN tree t ON t.CategoryID = c.ParentCategoryID
),
s AS (
    SELECT i.ProductID, SUM(i.Quantity * i.UnitPrice) AS Sales
    FROM retail.OrderItems i JOIN retail.Orders o ON o.OrderID = i.OrderID
    WHERE o.OrderStatus = 'Closed' GROUP BY i.ProductID
)
SELECT t.Path, COUNT(a.ProductID) AS Products, SUM(COALESCE(s.Sales, 0)) AS Sales
FROM tree t
JOIN retail.ProductAttributes a ON a.CategoryID = t.CategoryID
LEFT JOIN s ON s.ProductID = a.ProductID
WHERE t.Depth = 2
GROUP BY t.Path
ORDER BY t.Path;
```

**Result on the full data:** 9 rows; the first 5:

| Path | Products | Sales |
|---|---|---|
| Home > Bath & Towels | 5 | 492.10 |
| Home > Cleaning | 5 | 327.64 |
| Home > Home Decor | 15 | 2531.86 |
| Kitchen > Kitchen & Dining | 30 | 3912.19 |
| Lifestyle > Bags & Travel | 20 | 3387.34 |

### RETAIL-FULL-A14: Open orders at year end

*Open orders*

For every Open order on 2024-12-31: reference, channel, total, paid, outstanding, the carrier (or `In store`) and the days since it shipped. Order by outstanding, largest first.

**Reference answer**

```sql
WITH p AS (SELECT OrderID, SUM(PaidAmount) AS Paid FROM retail.Payments GROUP BY OrderID)
SELECT o.OrderReference, CASE o.SalesChannel WHEN 'A' THEN 'Web' WHEN 'B' THEN 'Store' ELSE 'Phone' END AS Channel, o.OrderTotal, COALESCE(p.Paid, 0) AS Paid,
       o.OrderTotal - COALESCE(p.Paid, 0) AS Outstanding, COALESCE(f.CarrierName, 'In store') AS Carrier,
       DATEDIFF(day, f.ShippedDate, '2024-12-31') AS DaysSinceShipped
FROM retail.Orders o
JOIN retail.OrderFulfillments f ON f.OrderID = o.OrderID
LEFT JOIN p ON p.OrderID = o.OrderID
WHERE o.OrderStatus = 'Open'
ORDER BY Outstanding DESC, o.OrderReference;
```

**Result on the full data:** 24 rows; the first 5:

| OrderReference | Channel | OrderTotal | Paid | Outstanding | Carrier | DaysSinceShipped |
|---|---|---|---|---|---|---|
| RET-20241112-00208 | Store | 122.85 | 61.43 | 61.42 | In store | 49 |
| RET-20241121-00214 | Store | 117.83 | 58.92 | 58.91 | In store | 40 |
| RET-20241115-00210 | Web | 91.91 | 45.96 | 45.95 | Prairie Express | 44 |
| RET-20241127-00218 | Store | 84.45 | 42.23 | 42.22 | In store | 34 |
| RET-20241212-00228 | Web | 78.30 | 39.15 | 39.15 | Summit Courier | 17 |

### RETAIL-FULL-A15: When reviews and returns arrive

*After the sale*

Measure the days from delivery (`DeliveredDate`; in-store orders are delivered on the day) to each review and to each return. Stack both with `UNION ALL` and return per event and fulfillment type: events, the average days (one decimal), the fastest and the slowest, and how many came before delivery (must be 0).

**Reference answer**

```sql
WITH ev AS (
    SELECT 'Review' AS Event, i.OrderID, v.ReviewDate AS EventDate FROM retail.ProductReviews v
    JOIN retail.OrderItems i ON i.OrderItemID = v.OrderItemID
    UNION ALL
    SELECT 'Return', i.OrderID, r.ReturnDate FROM retail.Returns r
    JOIN retail.OrderItems i ON i.OrderItemID = r.OrderItemID
)
SELECT ev.Event, f.FulfillmentType, COUNT(*) AS Events,
       CAST(AVG(1.0 * DATEDIFF(day, f.DeliveredDate, ev.EventDate)) AS DECIMAL(5,1)) AS AvgDays,
       MIN(DATEDIFF(day, f.DeliveredDate, ev.EventDate)) AS Fastest,
       MAX(DATEDIFF(day, f.DeliveredDate, ev.EventDate)) AS Slowest,
       SUM(CASE WHEN ev.EventDate < f.DeliveredDate THEN 1 ELSE 0 END) AS BeforeDelivery
FROM ev
JOIN retail.OrderFulfillments f ON f.OrderID = ev.OrderID
GROUP BY ev.Event, f.FulfillmentType
ORDER BY ev.Event, f.FulfillmentType;
```

**Result on the full data:** 4 rows:

| Event | FulfillmentType | Events | AvgDays | Fastest | Slowest | BeforeDelivery |
|---|---|---|---|---|---|---|
| Return | InStore | 7 | 16.9 | 7 | 25 | 0 |
| Return | Ship | 15 | 17.4 | 8 | 28 | 0 |
| Review | InStore | 20 | 17.9 | 1 | 36 | 0 |
| Review | Ship | 48 | 21.5 | 1 | 40 | 0 |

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

**Reference answer**

```sql
CREATE VIEW retail.vw_OrderFacts AS
WITH l AS (SELECT OrderID, COUNT(*) AS Lines, SUM(Quantity) AS Units FROM retail.OrderItems GROUP BY OrderID),
p AS (SELECT OrderID, SUM(PaidAmount) AS Paid FROM retail.Payments GROUP BY OrderID),
r AS (
    SELECT i.OrderID, SUM(r.ReturnQuantity) AS UnitsReturned, SUM(r.RefundAmount) AS Refunded
    FROM retail.Returns r JOIN retail.OrderItems i ON i.OrderItemID = r.OrderItemID
    GROUP BY i.OrderID
)
SELECT o.OrderID, o.OrderReference, o.OrderDate,
       CASE o.SalesChannel WHEN 'A' THEN 'Web' WHEN 'B' THEN 'Store' ELSE 'Phone' END AS Channel,
       o.OrderStatus, c.CustomerName, c.Region, m.Tier AS LoyaltyTier, l.Lines, l.Units, o.OrderTotal,
       COALESCE(p.Paid, 0) AS Paid, o.OrderTotal - COALESCE(p.Paid, 0) AS Outstanding,
       pr.PromotionCode, f.FulfillmentType, s.StoreName AS Store, f.CarrierName AS Carrier,
       DATEDIFF(day, f.ShippedDate, f.DeliveredDate) AS DeliveryDays,
       COALESCE(r.UnitsReturned, 0) AS UnitsReturned, COALESCE(r.Refunded, 0) AS Refunded
FROM retail.Orders o
JOIN retail.Customers c ON c.CustomerID = o.CustomerID
JOIN l ON l.OrderID = o.OrderID
LEFT JOIN p ON p.OrderID = o.OrderID
LEFT JOIN r ON r.OrderID = o.OrderID
LEFT JOIN retail.LoyaltyMembers m ON m.CustomerID = o.CustomerID
LEFT JOIN retail.OrderPromotions op ON op.OrderID = o.OrderID
LEFT JOIN retail.Promotions pr ON pr.PromotionID = op.PromotionID
LEFT JOIN retail.OrderFulfillments f ON f.OrderID = o.OrderID
LEFT JOIN retail.Stores s ON s.StoreID = f.StoreID;
GO
SELECT Channel, COUNT(*) AS Orders, SUM(OrderTotal) AS Value, SUM(Paid) AS Paid, SUM(Refunded) AS Refunded,
       CAST(AVG(1.0 * DeliveryDays) AS DECIMAL(5,2)) AS AvgDeliveryDays,
       CAST(100.0 * SUM(CASE WHEN PromotionCode IS NOT NULL THEN 1 ELSE 0 END) / COUNT(*) AS DECIMAL(5,1)) AS PromoPct
FROM retail.vw_OrderFacts
GROUP BY Channel
ORDER BY Value DESC;
```

**Result on the full data:** 3 rows:

| Channel | Orders | Value | Paid | Refunded | AvgDeliveryDays | PromoPct |
|---|---|---|---|---|---|---|
| Web | 147 | 9053 | 8032.51 | 444.38 | 4.03 | 40.1 |
| Store | 67 | 5071.37 | 4652.39 | 215.61 | 0 | 40.3 |
| Phone | 26 | 1898.96 | 1820.21 | 0 | 4.09 | 34.6 |

### RETAIL-FULL-E02: A store scorecard

*Stores*

One row per store (all 25): `StoreName`, `Region`, `StoreFormat`, `OrdersFulfilled`, `Value`,
`ActiveStaff`, `Ranged` (products on the shelf), `ShelfUnits`, `ShelfValue` (at today's price), `BelowReorder`,
`LateDeliveries` (shipped from it and delivered after more than 5 days) and a `Flag`: `Restock` when 5 or more
shelves are below reorder level, else `Delivery` with 3 or more late deliveries, else `OK`. Aggregate each source
separately. Return the flagged stores, Restock first, then by value.

Acceptance checks: 6 rows; the first is StoreName = Maple & Main Denver, Region = West, StoreFormat = Outlet, OrdersFulfilled = 9, Value = 773.54, ActiveStaff = 5, Ranged = 20, ShelfUnits = 616, ShelfValue = 11983, BelowReorder = 5, LateDeliveries = 2, Flag = Restock.

**Reference answer**

```sql
WITH f AS (
    SELECT f.StoreID, COUNT(*) AS OrdersFulfilled, SUM(o.OrderTotal) AS Value,
           SUM(CASE WHEN DATEDIFF(day, f.ShippedDate, f.DeliveredDate) > 5 THEN 1 ELSE 0 END) AS LateDeliveries
    FROM retail.OrderFulfillments f JOIN retail.Orders o ON o.OrderID = f.OrderID
    GROUP BY f.StoreID
),
e AS (SELECT StoreID, COUNT(*) AS ActiveStaff FROM retail.Employees WHERE EmploymentStatus = 'Active' GROUP BY StoreID),
i AS (
    SELECT i.StoreID, COUNT(*) AS Ranged, SUM(i.QuantityOnHand) AS ShelfUnits, SUM(i.QuantityOnHand * p.UnitPrice) AS ShelfValue,
           SUM(CASE WHEN i.QuantityOnHand < i.ReorderLevel THEN 1 ELSE 0 END) AS BelowReorder
    FROM retail.StoreInventory i JOIN retail.Products p ON p.ProductID = i.ProductID
    GROUP BY i.StoreID
),
card AS (
    SELECT s.StoreName, s.Region, s.StoreFormat, COALESCE(f.OrdersFulfilled, 0) AS OrdersFulfilled,
           COALESCE(f.Value, 0) AS Value, COALESCE(e.ActiveStaff, 0) AS ActiveStaff, i.Ranged, i.ShelfUnits,
           i.ShelfValue, i.BelowReorder, COALESCE(f.LateDeliveries, 0) AS LateDeliveries,
           CASE WHEN i.BelowReorder >= 5 THEN 'Restock'
                WHEN COALESCE(f.LateDeliveries, 0) >= 3 THEN 'Delivery' ELSE 'OK' END AS Flag
    FROM retail.Stores s
    LEFT JOIN f ON f.StoreID = s.StoreID
    LEFT JOIN e ON e.StoreID = s.StoreID
    LEFT JOIN i ON i.StoreID = s.StoreID
)
SELECT *
FROM card
WHERE Flag <> 'OK'
ORDER BY CASE Flag WHEN 'Restock' THEN 1 ELSE 2 END, Value DESC;
```

**Result on the full data:** 6 rows; the first 5:

| StoreName | Region | StoreFormat | OrdersFulfilled | Value | ActiveStaff | Ranged | ShelfUnits | ShelfValue | BelowReorder | LateDeliveries | Flag |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Maple & Main Denver | West | Outlet | 9 | 773.54 | 5 | 20 | 616 | 11983 | 5 | 2 | Restock |
| Maple & Main Dallas | South | Flagship | 11 | 622.79 | 5 | 20 | 657 | 14561.10 | 5 | 1 | Restock |
| Maple & Main Tulsa | South | Standard | 10 | 545.53 | 6 | 20 | 667 | 14524.70 | 6 | 0 | Restock |
| Maple & Main Phoenix | West | Standard | 8 | 217.79 | 3 | 20 | 692 | 16784.70 | 5 | 1 | Restock |
| Maple & Main Atlanta | South | Standard | 10 | 527.73 | 5 | 20 | 798 | 17811 | 1 | 3 | Delivery |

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

**Reference answer**

```sql
CREATE VIEW retail.vw_Customer360 AS
WITH o AS (
    SELECT CustomerID, COUNT(*) AS Orders,
           SUM(CASE WHEN OrderStatus = 'Closed' THEN OrderTotal ELSE 0 END) AS ClosedValue,
           SUM(CASE WHEN OrderStatus = 'Open' THEN OrderTotal ELSE 0 END) AS OpenValue,
           MIN(OrderDate) AS FirstOrder, MAX(OrderDate) AS LastOrder
    FROM retail.Orders GROUP BY CustomerID
),
p AS (
    SELECT o.CustomerID, SUM(p.PaidAmount) AS Paid
    FROM retail.Payments p JOIN retail.Orders o ON o.OrderID = p.OrderID GROUP BY o.CustomerID
),
r AS (
    SELECT o.CustomerID, COUNT(*) AS Returns, SUM(r.RefundAmount) AS Refunded
    FROM retail.Returns r
    JOIN retail.OrderItems i ON i.OrderItemID = r.OrderItemID
    JOIN retail.Orders o ON o.OrderID = i.OrderID
    GROUP BY o.CustomerID
),
v AS (SELECT CustomerID, COUNT(*) AS Reviews, AVG(1.0 * Rating) AS AvgRating FROM retail.ProductReviews GROUP BY CustomerID)
SELECT c.CustomerCode, c.CustomerName, c.Region, a.State,
       CASE WHEN EXISTS (SELECT 1 FROM retail.CustomerAddresses b WHERE b.CustomerID = c.CustomerID AND b.AddressType = 'Billing')
            THEN 1 ELSE 0 END AS HasBilling,
       COALESCE(m.Tier, 'None') AS LoyaltyTier, COALESCE(m.PointsBalance, 0) AS Points,
       COALESCE(o.Orders, 0) AS Orders, COALESCE(o.ClosedValue, 0) AS ClosedValue, COALESCE(o.OpenValue, 0) AS OpenValue,
       COALESCE(o.ClosedValue, 0) + COALESCE(o.OpenValue, 0) - COALESCE(p.Paid, 0) AS Outstanding,
       COALESCE(r.Returns, 0) AS Returns, COALESCE(r.Refunded, 0) AS Refunded,
       COALESCE(v.Reviews, 0) AS Reviews, CAST(v.AvgRating AS DECIMAL(4,2)) AS AvgRating,
       o.FirstOrder, o.LastOrder
FROM retail.Customers c
JOIN retail.CustomerAddresses a ON a.CustomerID = c.CustomerID AND a.IsPrimary = 1
LEFT JOIN retail.LoyaltyMembers m ON m.CustomerID = c.CustomerID
LEFT JOIN o ON o.CustomerID = c.CustomerID
LEFT JOIN p ON p.CustomerID = c.CustomerID
LEFT JOIN r ON r.CustomerID = c.CustomerID
LEFT JOIN v ON v.CustomerID = c.CustomerID;
GO
SELECT LoyaltyTier, COUNT(*) AS Customers, SUM(CASE WHEN Orders = 0 THEN 1 ELSE 0 END) AS NoOrders,
       SUM(ClosedValue) AS ClosedValue,
       CAST(SUM(ClosedValue) / NULLIF(SUM(CASE WHEN Orders > 0 THEN 1 ELSE 0 END), 0) AS DECIMAL(10,2)) AS AvgPerBuyer,
       CAST(100.0 * SUM(Refunded) / NULLIF(SUM(ClosedValue), 0) AS DECIMAL(5,2)) AS RefundPct
FROM retail.vw_Customer360
GROUP BY LoyaltyTier
ORDER BY ClosedValue DESC;
```

**Result on the full data:** 3 rows:

| LoyaltyTier | Customers | NoOrders | ClosedValue | AvgPerBuyer | RefundPct |
|---|---|---|---|---|---|
| Bronze | 61 | 0 | 9843.80 | 161.37 | 4.59 |
| None | 37 | 11 | 2984.49 | 114.79 | 6.21 |
| Silver | 2 | 0 | 1013.02 | 506.51 | 2.22 |

### RETAIL-FULL-E04: Product performance review

*Products*

One row per product (all 100): `SKU`, `ProductName`, `Department`, `Brand`, `UnitsSold` (Closed),
`Sales`, `UnitsReturned`, `ReturnPct` (one decimal, NULL when nothing sold), `Reviews`, `AvgRating` (two decimals),
`StoresRanging`, `ShelfUnits` and a `Flag`: `Quality` when the return rate is at least 15% or the average rating is
below 3, else `Slow` when fewer than 3 units sold although at least 3 stores range it, else `OK`. Aggregate each
source separately. Return the flagged products, Quality first, then by sales.

Acceptance checks: 29 rows; the first is SKU = HOME-00040, ProductName = Yoga Mat 6mm - Terracotta, Department = Lifestyle, Brand = Cedar Grove, UnitsSold = 11, Sales = 329.45, UnitsReturned = 2, ReturnPct = 18.2, Reviews = 1, AvgRating = 5, StoresRanging = 5, ShelfUnits = 170, Flag = Quality.

**Reference answer**

```sql
WITH pc AS (
    SELECT a.ProductID, c.CategoryName AS Category, d.CategoryName AS Department
    FROM retail.ProductAttributes a
    JOIN retail.ProductCategories c ON c.CategoryID = a.CategoryID
    JOIN retail.ProductCategories d ON d.CategoryID = c.ParentCategoryID
),
s AS (
    SELECT i.ProductID, SUM(i.Quantity) AS UnitsSold, SUM(i.Quantity * i.UnitPrice) AS Sales
    FROM retail.OrderItems i JOIN retail.Orders o ON o.OrderID = i.OrderID
    WHERE o.OrderStatus = 'Closed' GROUP BY i.ProductID
),
r AS (
    SELECT i.ProductID, SUM(r.ReturnQuantity) AS UnitsReturned
    FROM retail.Returns r JOIN retail.OrderItems i ON i.OrderItemID = r.OrderItemID GROUP BY i.ProductID
),
v AS (SELECT ProductID, COUNT(*) AS Reviews, AVG(1.0 * Rating) AS AvgRating FROM retail.ProductReviews GROUP BY ProductID),
sh AS (SELECT ProductID, COUNT(*) AS StoresRanging, SUM(QuantityOnHand) AS ShelfUnits FROM retail.StoreInventory GROUP BY ProductID),
card AS (
    SELECT p.SKU, p.ProductName, pc.Department, a.Brand, COALESCE(s.UnitsSold, 0) AS UnitsSold, COALESCE(s.Sales, 0) AS Sales,
           COALESCE(r.UnitsReturned, 0) AS UnitsReturned,
           CAST(100.0 * COALESCE(r.UnitsReturned, 0) / NULLIF(s.UnitsSold, 0) AS DECIMAL(5,1)) AS ReturnPct,
           COALESCE(v.Reviews, 0) AS Reviews, CAST(v.AvgRating AS DECIMAL(4,2)) AS AvgRating,
           COALESCE(sh.StoresRanging, 0) AS StoresRanging, COALESCE(sh.ShelfUnits, 0) AS ShelfUnits
    FROM retail.Products p
    JOIN retail.ProductAttributes a ON a.ProductID = p.ProductID
    JOIN pc ON pc.ProductID = p.ProductID
    LEFT JOIN s ON s.ProductID = p.ProductID
    LEFT JOIN r ON r.ProductID = p.ProductID
    LEFT JOIN v ON v.ProductID = p.ProductID
    LEFT JOIN sh ON sh.ProductID = p.ProductID
),
flagged AS (
    SELECT *, CASE WHEN ReturnPct >= 15 OR AvgRating < 3 THEN 'Quality'
                   WHEN UnitsSold < 3 AND StoresRanging >= 3 THEN 'Slow' ELSE 'OK' END AS Flag
    FROM card
)
SELECT *
FROM flagged
WHERE Flag <> 'OK'
ORDER BY CASE Flag WHEN 'Quality' THEN 1 ELSE 2 END, Sales DESC, SKU;
```

**Result on the full data:** 29 rows; the first 5:

| SKU | ProductName | Department | Brand | UnitsSold | Sales | UnitsReturned | ReturnPct | Reviews | AvgRating | StoresRanging | ShelfUnits | Flag |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| HOME-00040 | Yoga Mat 6mm - Terracotta | Lifestyle | Cedar Grove | 11 | 329.45 | 2 | 18.2 | 1 | 5 | 5 | 170 | Quality |
| HOME-00030 | LED Desk Lamp - Terracotta | Lifestyle | Juniper Hill | 8 | 307.63 | 0 | 0 | 1 | 2 | 4 | 230 | Quality |
| HOME-00073 | Laptop Sleeve 14in - Sand | Lifestyle | Redwood | 10 | 270.75 | 2 | 20 | 2 | 4.50 | 1 | 51 | Quality |
| HOME-00048 | Lunch Tote 8L - Sand | Kitchen | Laurel Creek | 12 | 263.95 | 1 | 8.3 | 2 | 2.50 | 6 | 222 | Quality |
| HOME-00010 | Insulated Water Bottle 750ml - Terracotta | Kitchen | Willow Brook | 9 | 219.57 | 3 | 33.3 | 0 | NULL | 9 | 307 | Quality |

### RETAIL-FULL-E05: Monthly cash and receivable bridge

*Cash*

Finance wants a month-by-month bridge for 2024: `Ordered` (value of all orders by order date),
`Collected` (payments by payment date), `Refunded` (refunds by return date), `NetCash` (collected − refunded) and
`Receivable` (running total of ordered − collected up to that month). Build a month list from all three sources,
aggregate each source separately, and use `SUM() OVER` for the running balance.

Acceptance checks: 12 rows; the first is Month = 2024-01-01, Ordered = 1297.92, Collected = 1272.31, Refunded = 49.90, NetCash = 1222.41, Receivable = 25.61. The last receivable equals the Open and Pending value that is
still unpaid.

**Reference answer**

```sql
WITH o AS (SELECT DATEFROMPARTS(YEAR(OrderDate), MONTH(OrderDate), 1) AS Month, SUM(OrderTotal) AS Ordered FROM retail.Orders GROUP BY DATEFROMPARTS(YEAR(OrderDate), MONTH(OrderDate), 1)),
p AS (SELECT DATEFROMPARTS(YEAR(PaymentDate), MONTH(PaymentDate), 1) AS Month, SUM(PaidAmount) AS Collected FROM retail.Payments GROUP BY DATEFROMPARTS(YEAR(PaymentDate), MONTH(PaymentDate), 1)),
r AS (SELECT DATEFROMPARTS(YEAR(ReturnDate), MONTH(ReturnDate), 1) AS Month, SUM(RefundAmount) AS Refunded FROM retail.Returns GROUP BY DATEFROMPARTS(YEAR(ReturnDate), MONTH(ReturnDate), 1)),
m AS (SELECT Month FROM o UNION SELECT Month FROM p UNION SELECT Month FROM r)
SELECT m.Month, COALESCE(o.Ordered, 0) AS Ordered, COALESCE(p.Collected, 0) AS Collected,
       COALESCE(r.Refunded, 0) AS Refunded, COALESCE(p.Collected, 0) - COALESCE(r.Refunded, 0) AS NetCash,
       SUM(COALESCE(o.Ordered, 0) - COALESCE(p.Collected, 0)) OVER (ORDER BY m.Month) AS Receivable
FROM m
LEFT JOIN o ON o.Month = m.Month
LEFT JOIN p ON p.Month = m.Month
LEFT JOIN r ON r.Month = m.Month
ORDER BY m.Month;
```

**Result on the full data:** 12 rows; the first 5:

| Month | Ordered | Collected | Refunded | NetCash | Receivable |
|---|---|---|---|---|---|
| 2024-01-01 | 1297.92 | 1272.31 | 49.90 | 1222.41 | 25.61 |
| 2024-02-01 | 1356.51 | 1290.87 | 117.45 | 1173.42 | 91.25 |
| 2024-03-01 | 1218.10 | 1285.85 | 26.96 | 1258.89 | 23.50 |
| 2024-04-01 | 1294.45 | 1195.10 | 81.40 | 1113.70 | 122.85 |
| 2024-05-01 | 1334.07 | 1394.06 | 62.40 | 1331.66 | 62.86 |
