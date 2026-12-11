"""Maple & Main Stores: SQL questions on the full source system (all 18 tables). Built by full_sql_bank.py."""
B, I, A, E = 'Beginner', 'Intermediate', 'Advanced', 'Expert'

COMPANY = 'Maple & Main Stores'
INTRO = ('These questions use the whole Maple & Main source system, not only the five course tables: the 25 stores '
         'and their staff, the two-level category tree and product attributes, customer addresses and the loyalty '
         'programme, how every order was fulfilled, returns, verified reviews, promotions, the store shelf stock of '
         '1 January 2025 and the order status history. They are the questions a home-goods retailer answers every '
         'week: sales that must reconcile with payments, store and carrier performance, returns and reviews, '
         'promotion use and shelf stock. Read the [full data dictionary](../../lakehouse/README.md) first. Rules the '
         'answers rely on: `SalesChannel` A = web, B = store, C = phone; `OrderTotal` is the sum of its lines; Closed '
         'orders are fully paid, Open partly, Pending not at all; store orders (B) are completed in store, web and '
         'phone orders ship from a store in the customer\'s region; line prices are historical and already include '
         'any promotion; `PointsBalance` is the whole dollars of the member\'s Closed order totals and the tier is '
         'Gold from 1,000 points, Silver from 400, else Bronze.')

CHANNEL = "CASE {c} WHEN 'A' THEN 'Web' WHEN 'B' THEN 'Store' ELSE 'Phone' END"

DEPT = '''SELECT a.ProductID, c.CategoryName AS Category, d.CategoryName AS Department
    FROM retail.ProductAttributes a
    JOIN retail.ProductCategories c ON c.CategoryID = a.CategoryID
    JOIN retail.ProductCategories d ON d.CategoryID = c.ParentCategoryID'''

QUESTIONS = [
    # ------------------------------------------------------------------ Beginner
    dict(level=B, sub='Stores', title='Stores by format and region',
         q='Count the stores per `StoreFormat` and `Region`, with the year the oldest one opened. Order by format and '
           'region.',
         sql='''SELECT StoreFormat, Region, COUNT(*) AS Stores, MIN(YEAR(OpenedDate)) AS FirstOpened
FROM retail.Stores
GROUP BY StoreFormat, Region
ORDER BY StoreFormat, Region''',
         expect=lambda d: len(d) == 11),
    dict(level=B, sub='Staff', title='Staff by job title',
         q='Per `JobTitle`: employees, how many are Active, OnLeave and Terminated, and the earliest `HireDate`. '
           'Order by employees, most first.',
         sql='''SELECT JobTitle, COUNT(*) AS Employees,
       SUM(CASE WHEN EmploymentStatus = 'Active' THEN 1 ELSE 0 END) AS Active,
       SUM(CASE WHEN EmploymentStatus = 'OnLeave' THEN 1 ELSE 0 END) AS OnLeave,
       SUM(CASE WHEN EmploymentStatus = 'Terminated' THEN 1 ELSE 0 END) AS Terminated,
       MIN(HireDate) AS FirstHire
FROM retail.Employees
GROUP BY JobTitle
ORDER BY Employees DESC, JobTitle''',
         expect=lambda d: len(d) == 6),
    dict(level=B, sub='Categories', title='The category tree',
         q='`ProductCategories` has three departments (`ParentCategoryID` NULL) and their categories. Join each '
           'category to its parent and to `ProductAttributes`: per department and category, the number of products. '
           'Order by department and category.',
         sql='''SELECT d.CategoryName AS Department, c.CategoryName AS Category, COUNT(a.ProductID) AS Products
FROM retail.ProductCategories c
JOIN retail.ProductCategories d ON d.CategoryID = c.ParentCategoryID
LEFT JOIN retail.ProductAttributes a ON a.CategoryID = c.CategoryID
GROUP BY d.CategoryName, c.CategoryName
ORDER BY Department, Category''',
         expect=lambda d: len(d) == 9 and d.iloc[:, 2].sum() == 100),
    dict(level=B, sub='Orders', title='Orders by status and channel',
         q='Count the orders and total `OrderTotal` per `OrderStatus` and channel, with the channel shown as Web (A), '
           'Store (B) or Phone (C).',
         sql=f'''SELECT OrderStatus, {CHANNEL.format(c='SalesChannel')} AS Channel, COUNT(*) AS Orders, SUM(OrderTotal) AS Value
FROM retail.Orders
GROUP BY OrderStatus, SalesChannel
ORDER BY OrderStatus, Channel''',
         expect=lambda d: len(d) == 9),
    dict(level=B, sub='Products', title='Brands and prices',
         q='Per `Brand` in `ProductAttributes`: products, the cheapest, dearest and average current `UnitPrice` from '
           '`Products` (two decimals). Order by products, most first, then brand.',
         sql='''SELECT a.Brand, COUNT(*) AS Products, MIN(p.UnitPrice) AS Cheapest, MAX(p.UnitPrice) AS Dearest,
       CAST(AVG(p.UnitPrice) AS DECIMAL(8,2)) AS AvgPrice
FROM retail.ProductAttributes a
JOIN retail.Products p ON p.ProductID = a.ProductID
GROUP BY a.Brand
ORDER BY Products DESC, a.Brand''',
         expect=lambda d: len(d) == 13),
    dict(level=B, sub='Loyalty', title='Loyalty tiers',
         q='Per `Tier`: members, the smallest, largest and average `PointsBalance` (whole number) and the first '
           '`EnrolledDate`.',
         sql='''SELECT Tier, COUNT(*) AS Members, MIN(PointsBalance) AS MinPoints, MAX(PointsBalance) AS MaxPoints,
       AVG(PointsBalance) AS AvgPoints, MIN(EnrolledDate) AS FirstEnrolled
FROM retail.LoyaltyMembers
GROUP BY Tier
ORDER BY MaxPoints DESC''',
         note='There is no Gold member: nobody reached 1,000 points in 2024.',
         expect=lambda d: len(d) == 2),
    dict(level=B, sub='Fulfillment', title='How orders were fulfilled',
         q='Per `FulfillmentType`, `FulfillmentStatus` and `CarrierName` (show `In store` when the carrier is NULL): '
           'the number of orders.',
         sql='''SELECT FulfillmentType, FulfillmentStatus, COALESCE(CarrierName, 'In store') AS Carrier, COUNT(*) AS Orders
FROM retail.OrderFulfillments
GROUP BY FulfillmentType, FulfillmentStatus, COALESCE(CarrierName, 'In store')
ORDER BY FulfillmentType, FulfillmentStatus, Carrier''',
         expect=lambda d: len(d) == 7),
    dict(level=B, sub='Returns', title='Why customers return',
         q='Per `ReturnReason`: returns, units returned and total `RefundAmount`. Order by refunds, largest first.',
         sql='''SELECT ReturnReason, COUNT(*) AS Returns, SUM(ReturnQuantity) AS Units, SUM(RefundAmount) AS Refunded
FROM retail.Returns
GROUP BY ReturnReason
ORDER BY Refunded DESC''',
         expect=lambda d: len(d) == 5),
    dict(level=B, sub='Reviews', title='Rating distribution',
         q='Per `Rating` with its `ReviewTitle`: reviews and their share of all reviews in percent (one decimal).',
         sql='''SELECT Rating, ReviewTitle, COUNT(*) AS Reviews,
       CAST(100.0 * COUNT(*) / (SELECT COUNT(*) FROM retail.ProductReviews) AS DECIMAL(5,1)) AS SharePct
FROM retail.ProductReviews
GROUP BY Rating, ReviewTitle
ORDER BY Rating DESC''',
         expect=lambda d: len(d) == 5),
    dict(level=B, sub='Promotions', title='The promotion calendar',
         q='List every promotion with its code, discount, length in days (both ends included) and the number of '
           'orders that used it, in start-date order.',
         sql='''SELECT p.PromotionCode, p.DiscountPercent, p.StartDate, p.EndDate,
       DATEDIFF(day, p.StartDate, p.EndDate) + 1 AS Days, COUNT(op.OrderID) AS Orders
FROM retail.Promotions p
LEFT JOIN retail.OrderPromotions op ON op.PromotionID = p.PromotionID
GROUP BY p.PromotionCode, p.DiscountPercent, p.StartDate, p.EndDate
ORDER BY p.StartDate, p.PromotionCode''',
         expect=lambda d: len(d) == 12),
    dict(level=B, sub='Customers', title='Addresses per region',
         q='Per customer `Region`: customers, how many also have a Billing address, and the number of distinct '
           'states of their primary (Shipping) address.',
         sql='''SELECT c.Region, COUNT(*) AS Customers,
       SUM(CASE WHEN b.AddressID IS NOT NULL THEN 1 ELSE 0 END) AS WithBilling,
       COUNT(DISTINCT s.State) AS States
FROM retail.Customers c
JOIN retail.CustomerAddresses s ON s.CustomerID = c.CustomerID AND s.IsPrimary = 1
LEFT JOIN retail.CustomerAddresses b ON b.CustomerID = c.CustomerID AND b.AddressType = 'Billing'
GROUP BY c.Region
ORDER BY Customers DESC''',
         expect=lambda d: len(d) == 4 and d.iloc[:, 1].sum() == 100),
    dict(level=B, sub='Shelf stock', title='Shelves below reorder level',
         q='From `StoreInventory`: per store, the products ranged, those below their `ReorderLevel` and those at '
           'zero. Return the ten stores with the most products below reorder level.',
         sql='''SELECT s.StoreName, COUNT(*) AS Ranged,
       SUM(CASE WHEN i.QuantityOnHand < i.ReorderLevel THEN 1 ELSE 0 END) AS BelowReorder,
       SUM(CASE WHEN i.QuantityOnHand = 0 THEN 1 ELSE 0 END) AS Empty
FROM retail.StoreInventory i
JOIN retail.Stores s ON s.StoreID = i.StoreID
GROUP BY s.StoreName
ORDER BY BelowReorder DESC, s.StoreName
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY''',
         expect=lambda d: len(d) == 10),
    dict(level=B, sub='Orders', title='Orders per month',
         q='Per month of `OrderDate` (its first day, with `DATEFROMPARTS`): orders, total value and the average order value (two decimals).',
         sql='''SELECT DATEFROMPARTS(YEAR(OrderDate), MONTH(OrderDate), 1) AS Month, COUNT(*) AS Orders, SUM(OrderTotal) AS Value,
       CAST(AVG(OrderTotal) AS DECIMAL(8,2)) AS AvgOrder
FROM retail.Orders
GROUP BY DATEFROMPARTS(YEAR(OrderDate), MONTH(OrderDate), 1)
ORDER BY Month''',
         expect=lambda d: len(d) == 12),
    dict(level=B, sub='Payments', title='How quickly orders are paid',
         q='Join `Payments` to `Orders`: per number of days from `OrderDate` to `PaymentDate`, the payments and the '
           'amount.',
         sql='''SELECT DATEDIFF(day, o.OrderDate, p.PaymentDate) AS DaysToPay, COUNT(*) AS Payments, SUM(p.PaidAmount) AS Amount
FROM retail.Payments p
JOIN retail.Orders o ON o.OrderID = p.OrderID
GROUP BY DATEDIFF(day, o.OrderDate, p.PaymentDate)
ORDER BY DaysToPay''',
         expect=lambda d: len(d) == 2),
    dict(level=B, sub='Status history', title='Workflow transitions',
         q='Count the rows of `OrderStatusHistory` per transition (`FromStatus` → `ToStatus`, show `(new)` when the '
           'from-status is NULL), with the first and last `ChangedAt`.',
         sql='''SELECT CONCAT(COALESCE(FromStatus, '(new)'), ' -> ', ToStatus) AS Transition, COUNT(*) AS Changes,
       MIN(ChangedAt) AS First, MAX(ChangedAt) AS Last
FROM retail.OrderStatusHistory
GROUP BY COALESCE(FromStatus, '(new)'), ToStatus
ORDER BY Changes DESC''',
         expect=lambda d: len(d) == 3),

    # ------------------------------------------------------------------ Intermediate
    dict(level=I, sub='Reconciliation', title='Order totals against their lines',
         q='Aggregate `OrderItems` per order first, then compare with `OrderTotal`. Per `OrderStatus`: orders, the '
           'header total, the line total, and the orders whose total differs from their lines.',
         sql='''WITH l AS (SELECT OrderID, SUM(Quantity * UnitPrice) AS LineTotal FROM retail.OrderItems GROUP BY OrderID)
SELECT o.OrderStatus, COUNT(*) AS Orders, SUM(o.OrderTotal) AS HeaderTotal, SUM(l.LineTotal) AS LineTotal,
       SUM(CASE WHEN o.OrderTotal <> l.LineTotal THEN 1 ELSE 0 END) AS Mismatches
FROM retail.Orders o
JOIN l ON l.OrderID = o.OrderID
GROUP BY o.OrderStatus
ORDER BY Orders DESC''',
         expect=lambda d: d['Mismatches'].sum() == 0),
    dict(level=I, sub='Payments', title='Paid and outstanding',
         q='Per `OrderStatus`: orders, value, amount paid, outstanding (value − paid) and orders with no payment. '
           'Sum the payments per order before the join.',
         sql='''WITH p AS (SELECT OrderID, SUM(PaidAmount) AS Paid FROM retail.Payments GROUP BY OrderID)
SELECT o.OrderStatus, COUNT(*) AS Orders, SUM(o.OrderTotal) AS Value, SUM(COALESCE(p.Paid, 0)) AS Paid,
       SUM(o.OrderTotal - COALESCE(p.Paid, 0)) AS Outstanding,
       SUM(CASE WHEN p.OrderID IS NULL THEN 1 ELSE 0 END) AS Unpaid
FROM retail.Orders o
LEFT JOIN p ON p.OrderID = o.OrderID
GROUP BY o.OrderStatus
ORDER BY Orders DESC''',
         expect=lambda d: len(d) == 3),
    dict(level=I, sub='Categories', title='Sales by department',
         q='For Closed orders: per department and category, units sold and sales value. Walk `OrderItems` → '
           '`ProductAttributes` → category → parent category.',
         sql=f'''WITH pc AS (
    {DEPT}
)
SELECT pc.Department, pc.Category, SUM(i.Quantity) AS Units, SUM(i.Quantity * i.UnitPrice) AS Sales
FROM retail.OrderItems i
JOIN retail.Orders o ON o.OrderID = i.OrderID
JOIN pc ON pc.ProductID = i.ProductID
WHERE o.OrderStatus = 'Closed'
GROUP BY pc.Department, pc.Category
ORDER BY pc.Department, Sales DESC''',
         expect=lambda d: len(d) == 9),
    dict(level=I, sub='Prices', title='Lines sold below today\'s price',
         q='Order lines keep their historical price; `Products.UnitPrice` is today\'s. Per department: lines, lines '
           'sold below today\'s price, their share in percent (one decimal) and the average price ratio of those '
           'lines (line price / today\'s price, three decimals).',
         sql=f'''WITH pc AS (
    {DEPT}
)
SELECT pc.Department, COUNT(*) AS Lines,
       SUM(CASE WHEN i.UnitPrice < p.UnitPrice THEN 1 ELSE 0 END) AS BelowToday,
       CAST(100.0 * SUM(CASE WHEN i.UnitPrice < p.UnitPrice THEN 1 ELSE 0 END) / COUNT(*) AS DECIMAL(5,1)) AS SharePct,
       CAST(AVG(CASE WHEN i.UnitPrice < p.UnitPrice THEN i.UnitPrice / p.UnitPrice END) AS DECIMAL(5,3)) AS AvgRatio
FROM retail.OrderItems i
JOIN retail.Products p ON p.ProductID = i.ProductID
JOIN pc ON pc.ProductID = i.ProductID
GROUP BY pc.Department
ORDER BY SharePct DESC''',
         note='Every lower price is about 90% of today\'s: the catalogue prices went up by roughly 11% after those '
              'orders.',
         expect=lambda d: len(d) == 3),
    dict(level=I, sub='Customers', title='Customers who never ordered',
         q='List the customers without any order, with region, primary city and whether they gave a Billing address.',
         sql='''SELECT c.CustomerCode, c.CustomerName, c.Region, a.City,
       CASE WHEN b.AddressID IS NULL THEN 'No' ELSE 'Yes' END AS HasBilling
FROM retail.Customers c
JOIN retail.CustomerAddresses a ON a.CustomerID = c.CustomerID AND a.IsPrimary = 1
LEFT JOIN retail.CustomerAddresses b ON b.CustomerID = c.CustomerID AND b.AddressType = 'Billing'
WHERE NOT EXISTS (SELECT 1 FROM retail.Orders o WHERE o.CustomerID = c.CustomerID)
ORDER BY c.CustomerCode''',
         note='None of them is a loyalty member: points are earned on orders, so members always have one.',
         expect=lambda d: len(d) == 11),
    dict(level=I, sub='Carriers', title='Carrier delivery times',
         q='For delivered shipments: per carrier, shipments, the average days from `ShippedDate` to `DeliveredDate` '
           '(two decimals), the longest, and the late ones (more than 5 days) with their share in percent (one '
           'decimal).',
         sql='''SELECT CarrierName, COUNT(*) AS Delivered,
       CAST(AVG(1.0 * DATEDIFF(day, ShippedDate, DeliveredDate)) AS DECIMAL(5,2)) AS AvgDays,
       MAX(DATEDIFF(day, ShippedDate, DeliveredDate)) AS Longest,
       SUM(CASE WHEN DATEDIFF(day, ShippedDate, DeliveredDate) > 5 THEN 1 ELSE 0 END) AS Late,
       CAST(100.0 * SUM(CASE WHEN DATEDIFF(day, ShippedDate, DeliveredDate) > 5 THEN 1 ELSE 0 END) / COUNT(*) AS DECIMAL(5,1)) AS LatePct
FROM retail.OrderFulfillments
WHERE FulfillmentStatus = 'Delivered'
GROUP BY CarrierName
ORDER BY LatePct''',
         expect=lambda d: len(d) == 3),
    dict(level=I, sub='Stores', title='Sales by fulfilling store',
         q='Per store that fulfilled orders: orders, in-store orders, shipped orders and their value. Return the ten '
           'stores with the most value, with their format.',
         sql='''SELECT s.StoreName, s.StoreFormat, COUNT(*) AS Orders,
       SUM(CASE WHEN f.FulfillmentType = 'InStore' THEN 1 ELSE 0 END) AS InStore,
       SUM(CASE WHEN f.FulfillmentType = 'Ship' THEN 1 ELSE 0 END) AS Shipped,
       SUM(o.OrderTotal) AS Value
FROM retail.OrderFulfillments f
JOIN retail.Orders o ON o.OrderID = f.OrderID
JOIN retail.Stores s ON s.StoreID = f.StoreID
GROUP BY s.StoreName, s.StoreFormat
ORDER BY Value DESC, s.StoreName
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY''',
         expect=lambda d: len(d) == 10),
    dict(level=I, sub='Returns', title='Return rate by category',
         q='For Closed orders: per category, units sold, units returned and the return rate in percent (one '
           'decimal). Aggregate the returns per line first. Order by rate, highest first.',
         sql=f'''WITH pc AS (
    {DEPT}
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
ORDER BY ReturnPct DESC, pc.Category''',
         expect=lambda d: len(d) == 9),
    dict(level=I, sub='Promotions', title='Promotion orders against the rest',
         q='Compare orders with a promotion and without: orders, value, average order value and average lines per '
           'order (two decimals). Group by `Yes` / `No`.',
         sql='''WITH l AS (SELECT OrderID, COUNT(*) AS Lines FROM retail.OrderItems GROUP BY OrderID)
SELECT CASE WHEN op.OrderID IS NULL THEN 'No' ELSE 'Yes' END AS Promotion, COUNT(*) AS Orders,
       SUM(o.OrderTotal) AS Value, CAST(AVG(o.OrderTotal) AS DECIMAL(8,2)) AS AvgOrder,
       CAST(AVG(1.0 * l.Lines) AS DECIMAL(5,2)) AS AvgLines
FROM retail.Orders o
JOIN l ON l.OrderID = o.OrderID
LEFT JOIN retail.OrderPromotions op ON op.OrderID = o.OrderID
GROUP BY CASE WHEN op.OrderID IS NULL THEN 'No' ELSE 'Yes' END
ORDER BY Promotion''',
         expect=lambda d: len(d) == 2 and d['Orders'].sum() == 240),
    dict(level=I, sub='Loyalty', title='Checking the loyalty rules',
         q='Recompute every member\'s points (whole dollars of their Closed order totals, `FLOOR`) and tier (Gold ≥ '
           '1,000, Silver ≥ 400, else Bronze). Per stored tier: members, their Closed spend, points mismatches and '
           'tier mismatches.',
         sql='''WITH s AS (SELECT CustomerID, SUM(OrderTotal) AS Spend FROM retail.Orders WHERE OrderStatus = 'Closed' GROUP BY CustomerID),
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
ORDER BY Spend DESC''',
         expect=lambda d: d['PointMismatches'].sum() == 0 and d['TierMismatches'].sum() == 0),
    dict(level=I, sub='Reviews', title='Ratings by brand',
         q='Per brand with at least three reviews: reviews, average rating (two decimals) and the 1- and 2-star '
           'reviews. Order by average rating, lowest first.',
         sql='''SELECT a.Brand, COUNT(*) AS Reviews, CAST(AVG(1.0 * r.Rating) AS DECIMAL(4,2)) AS AvgRating,
       SUM(CASE WHEN r.Rating <= 2 THEN 1 ELSE 0 END) AS LowRatings
FROM retail.ProductReviews r
JOIN retail.ProductAttributes a ON a.ProductID = r.ProductID
GROUP BY a.Brand
HAVING COUNT(*) >= 3
ORDER BY AvgRating, a.Brand'''),
    dict(level=I, sub='Staff', title='Store teams',
         q='Join `Employees` to itself: per Store Manager, the store, the direct reports and how many of them are '
           'Active. Return the stores with the largest teams first (top ten).',
         sql='''SELECT s.StoreName, CONCAT(m.FirstName, ' ', m.LastName) AS Manager, COUNT(e.EmployeeID) AS Reports,
       SUM(CASE WHEN e.EmploymentStatus = 'Active' THEN 1 ELSE 0 END) AS ActiveReports
FROM retail.Employees m
JOIN retail.Stores s ON s.StoreID = m.StoreID
LEFT JOIN retail.Employees e ON e.ManagerEmployeeID = m.EmployeeID
WHERE m.ManagerEmployeeID IS NULL
GROUP BY s.StoreName, m.FirstName, m.LastName
ORDER BY Reports DESC, s.StoreName
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY''',
         expect=lambda d: len(d) == 10),
    dict(level=I, sub='Status history', title='Hours in each status',
         q='Pivot the status history to one row per order (time of Pending, Open and Closed). Per channel, for '
           'Closed orders: orders, average hours Pending → Open and Open → Closed (one decimal).',
         sql=f'''WITH h AS (
    SELECT OrderID,
           MAX(CASE WHEN ToStatus = 'Pending' THEN ChangedAt END) AS PendingAt,
           MAX(CASE WHEN ToStatus = 'Open' THEN ChangedAt END) AS OpenAt,
           MAX(CASE WHEN ToStatus = 'Closed' THEN ChangedAt END) AS ClosedAt
    FROM retail.OrderStatusHistory
    GROUP BY OrderID
)
SELECT {CHANNEL.format(c='o.SalesChannel')} AS Channel, COUNT(*) AS Orders,
       CAST(AVG(DATEDIFF(minute, h.PendingAt, h.OpenAt) / 60.0) AS DECIMAL(6,1)) AS PendingHours,
       CAST(AVG(DATEDIFF(minute, h.OpenAt, h.ClosedAt) / 60.0) AS DECIMAL(6,1)) AS OpenHours
FROM h
JOIN retail.Orders o ON o.OrderID = h.OrderID
WHERE h.ClosedAt IS NOT NULL
GROUP BY o.SalesChannel
ORDER BY Channel''',
         expect=lambda d: len(d) == 3),
    dict(level=I, sub='Shelf stock', title='Reorder needs by region',
         q='For shelves below their reorder level: per store region, the shelves, the units needed to reach the '
           'reorder level and the value of those units at today\'s price.',
         sql='''SELECT s.Region, COUNT(*) AS Shelves, SUM(i.ReorderLevel - i.QuantityOnHand) AS UnitsShort,
       SUM((i.ReorderLevel - i.QuantityOnHand) * p.UnitPrice) AS ValueShort
FROM retail.StoreInventory i
JOIN retail.Stores s ON s.StoreID = i.StoreID
JOIN retail.Products p ON p.ProductID = i.ProductID
WHERE i.QuantityOnHand < i.ReorderLevel
GROUP BY s.Region
ORDER BY UnitsShort DESC''',
         expect=lambda d: d['Shelves'].sum() == 74),
    dict(level=I, sub='Customers', title='How often customers order',
         q='Bucket the customers by their number of orders: `0`, `1`, `2-3`, `4+`. Per bucket: customers and the '
           'value they ordered.',
         sql='''WITH c AS (
    SELECT c.CustomerID, COUNT(o.OrderID) AS Orders, COALESCE(SUM(o.OrderTotal), 0) AS Value
    FROM retail.Customers c
    LEFT JOIN retail.Orders o ON o.CustomerID = c.CustomerID
    GROUP BY c.CustomerID
)
SELECT CASE WHEN Orders = 0 THEN '0' WHEN Orders = 1 THEN '1' WHEN Orders <= 3 THEN '2-3' ELSE '4+' END AS Bucket,
       COUNT(*) AS Customers, SUM(Value) AS Value
FROM c
GROUP BY CASE WHEN Orders = 0 THEN '0' WHEN Orders = 1 THEN '1' WHEN Orders <= 3 THEN '2-3' ELSE '4+' END
ORDER BY Bucket''',
         expect=lambda d: len(d) == 4 and d['Customers'].sum() == 100),

    # ------------------------------------------------------------------ Advanced
    dict(level=A, sub='Audit', title='Loyalty discount used by non-members',
         q='`LOYAL524` is for loyalty members only. List the orders that used it although the customer has no '
           '`LoyaltyMembers` row: reference, date, customer and total.',
         sql='''SELECT o.OrderReference, o.OrderDate, c.CustomerName, o.OrderTotal
FROM retail.OrderPromotions op
JOIN retail.Promotions p ON p.PromotionID = op.PromotionID
JOIN retail.Orders o ON o.OrderID = op.OrderID
JOIN retail.Customers c ON c.CustomerID = o.CustomerID
WHERE p.PromotionCode = 'LOYAL524'
  AND NOT EXISTS (SELECT 1 FROM retail.LoyaltyMembers m WHERE m.CustomerID = o.CustomerID)
ORDER BY o.OrderDate, o.OrderReference''',
         note='A real finding in the data: 14 orders got the member discount without a membership.',
         expect=lambda d: len(d) == 14),
    dict(level=A, sub='Audit', title='Staff hired before their store opened',
         q='Find the employees whose `HireDate` is before their store\'s `OpenedDate`. Per store: such employees and '
           'the largest gap in days. Order by employees, most first.',
         sql='''SELECT s.StoreName, s.OpenedDate, COUNT(*) AS Employees,
       MAX(DATEDIFF(day, e.HireDate, s.OpenedDate)) AS MaxDaysEarly
FROM retail.Employees e
JOIN retail.Stores s ON s.StoreID = e.StoreID
WHERE e.HireDate < s.OpenedDate
GROUP BY s.StoreName, s.OpenedDate
ORDER BY Employees DESC, s.StoreName''',
         note='Either staff moved from another store and kept their first hire date, or the hire dates are wrong: '
              'a question for HR, not something to fix in the query.',
         expect=lambda d: d['Employees'].sum() == 41),
    dict(level=A, sub='Reviews', title='Reviews of returned lines',
         q='Compare the reviews of lines that were returned with the others: reviews, average rating (two decimals) '
           'and 1-star reviews.',
         sql='''SELECT CASE WHEN r.ReturnID IS NULL THEN 'Kept' ELSE 'Returned' END AS Line, COUNT(*) AS Reviews,
       CAST(AVG(1.0 * v.Rating) AS DECIMAL(4,2)) AS AvgRating,
       SUM(CASE WHEN v.Rating = 1 THEN 1 ELSE 0 END) AS OneStar
FROM retail.ProductReviews v
LEFT JOIN retail.Returns r ON r.OrderItemID = v.OrderItemID
GROUP BY CASE WHEN r.ReturnID IS NULL THEN 'Kept' ELSE 'Returned' END
ORDER BY Line''',
         expect=lambda d: len(d) == 2),
    dict(level=A, sub='Ranking', title='Best sellers per department',
         q='For Closed orders, rank the products inside their department by sales value with `ROW_NUMBER` and return '
           'the top three of each department.',
         sql=f'''WITH pc AS (
    {DEPT}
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
ORDER BY Department, Rnk''',
         expect=lambda d: len(d) == 9),
    dict(level=A, sub='Trends', title='Monthly sales with growth',
         q='Per month of 2024: Closed and Open order value, the running total with `SUM() OVER`, and the change from '
           'the previous month in percent with `LAG` (one decimal).',
         sql='''WITH m AS (
    SELECT DATEFROMPARTS(YEAR(OrderDate), MONTH(OrderDate), 1) AS Month, SUM(OrderTotal) AS Value
    FROM retail.Orders
    WHERE OrderStatus IN ('Closed', 'Open')
    GROUP BY DATEFROMPARTS(YEAR(OrderDate), MONTH(OrderDate), 1)
)
SELECT Month, Value, SUM(Value) OVER (ORDER BY Month) AS RunningTotal,
       CAST(100.0 * (Value - LAG(Value) OVER (ORDER BY Month)) / LAG(Value) OVER (ORDER BY Month) AS DECIMAL(6,1)) AS ChangePct
FROM m
ORDER BY Month''',
         expect=lambda d: len(d) == 12),
    dict(level=A, sub='Customers', title='Days between orders',
         q='Use `LAG` to find the days between each customer\'s consecutive orders. Per customer region: customers '
           'with a repeat order, the average gap (one decimal) and the shortest and longest gap.',
         sql='''WITH g AS (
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
ORDER BY AvgGap''',
         expect=lambda d: len(d) == 4),
    dict(level=A, sub='Customers', title='Customer value quartiles',
         q='Split the customers with a Closed order into four groups by their Closed value with `NTILE(4)` (1 = '
           'highest). Per quartile: customers, value, its share of all Closed value in percent (one decimal), the '
           'average orders per customer (two decimals) and the loyalty members.',
         sql='''WITH c AS (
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
ORDER BY q.Quartile''',
         expect=lambda d: len(d) == 4),
    dict(level=A, sub='Baskets', title='Categories bought together',
         q='Join `OrderItems` to itself on the order (the first line\'s category name before the second\'s) and '
           'return the ten category pairs that appear together in the most orders.',
         sql=f'''WITH pc AS (
    {DEPT}
),
l AS (SELECT DISTINCT i.OrderID, pc.Category FROM retail.OrderItems i JOIN pc ON pc.ProductID = i.ProductID)
SELECT a.Category AS CategoryA, b.Category AS CategoryB, COUNT(*) AS Orders
FROM l a
JOIN l b ON b.OrderID = a.OrderID AND a.Category < b.Category
GROUP BY a.Category, b.Category
ORDER BY Orders DESC, CategoryA, CategoryB
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY''',
         expect=lambda d: len(d) == 10),
    dict(level=A, sub='Carriers', title='On-time delivery by quarter',
         q='Per quarter of `ShippedDate` and carrier: delivered shipments and the share delivered within 5 days in '
           'percent (one decimal). Pivot the carriers into columns.',
         sql='''WITH d AS (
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
ORDER BY Quarter''',
         expect=lambda d: len(d) == 4),
    dict(level=A, sub='Promotions', title='Promotions customers missed',
         q='For each seasonal promotion (all but `LOYAL524`), count the orders placed inside its window that did not '
           'use any promotion, and their value. Order by start date.',
         sql='''SELECT p.PromotionCode, p.StartDate, p.EndDate, COUNT(o.OrderID) AS OrdersWithout, COALESCE(SUM(o.OrderTotal), 0) AS Value
FROM retail.Promotions p
LEFT JOIN retail.Orders o ON o.OrderDate >= p.StartDate AND o.OrderDate <= p.EndDate
     AND NOT EXISTS (SELECT 1 FROM retail.OrderPromotions op WHERE op.OrderID = o.OrderID)
WHERE p.PromotionCode <> 'LOYAL524'
GROUP BY p.PromotionCode, p.StartDate, p.EndDate
ORDER BY p.StartDate''',
         expect=lambda d: len(d) == 11),
    dict(level=A, sub='Returns', title='Net sales after refunds',
         q='Per month: Closed sales by order date, refunds by return date and net sales. Aggregate each side '
           'separately and join them on the month.',
         sql='''WITH s AS (
    SELECT DATEFROMPARTS(YEAR(OrderDate), MONTH(OrderDate), 1) AS Month, SUM(OrderTotal) AS Sales
    FROM retail.Orders WHERE OrderStatus = 'Closed' GROUP BY DATEFROMPARTS(YEAR(OrderDate), MONTH(OrderDate), 1)
),
r AS (SELECT DATEFROMPARTS(YEAR(ReturnDate), MONTH(ReturnDate), 1) AS Month, SUM(RefundAmount) AS Refunds FROM retail.Returns GROUP BY DATEFROMPARTS(YEAR(ReturnDate), MONTH(ReturnDate), 1))
SELECT COALESCE(s.Month, r.Month) AS Month, COALESCE(s.Sales, 0) AS Sales, COALESCE(r.Refunds, 0) AS Refunds,
       COALESCE(s.Sales, 0) - COALESCE(r.Refunds, 0) AS NetSales
FROM s
FULL OUTER JOIN r ON r.Month = s.Month
ORDER BY Month'''),
    dict(level=A, sub='Pivot', title='Sales by region and channel',
         q='Pivot the Closed order value by customer `Region` (rows) and channel (columns Web, Store, Phone), with a '
           'row total and the web share in percent (one decimal).',
         sql='''SELECT c.Region,
       SUM(CASE WHEN o.SalesChannel = 'A' THEN o.OrderTotal ELSE 0 END) AS Web,
       SUM(CASE WHEN o.SalesChannel = 'B' THEN o.OrderTotal ELSE 0 END) AS Store,
       SUM(CASE WHEN o.SalesChannel = 'C' THEN o.OrderTotal ELSE 0 END) AS Phone,
       SUM(o.OrderTotal) AS Total,
       CAST(100.0 * SUM(CASE WHEN o.SalesChannel = 'A' THEN o.OrderTotal ELSE 0 END) / SUM(o.OrderTotal) AS DECIMAL(5,1)) AS WebPct
FROM retail.Orders o
JOIN retail.Customers c ON c.CustomerID = o.CustomerID
WHERE o.OrderStatus = 'Closed'
GROUP BY c.Region
ORDER BY Total DESC''',
         expect=lambda d: len(d) == 4),
    dict(level=A, sub='Recursion', title='Category paths',
         q='Use a recursive CTE to build the path of every category (`Home > Bath & Towels`) starting from the '
           'departments, then join the products and their Closed sales. Return the leaf paths with products and '
           'sales.',
         sql='''WITH tree AS (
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
ORDER BY t.Path''',
         expect=lambda d: len(d) == 9),
    dict(level=A, sub='Open orders', title='Open orders at year end',
         q='For every Open order on 2024-12-31: reference, channel, total, paid, outstanding, the carrier (or `In '
           'store`) and the days since it shipped. Order by outstanding, largest first.',
         sql=f'''WITH p AS (SELECT OrderID, SUM(PaidAmount) AS Paid FROM retail.Payments GROUP BY OrderID)
SELECT o.OrderReference, {CHANNEL.format(c='o.SalesChannel')} AS Channel, o.OrderTotal, COALESCE(p.Paid, 0) AS Paid,
       o.OrderTotal - COALESCE(p.Paid, 0) AS Outstanding, COALESCE(f.CarrierName, 'In store') AS Carrier,
       DATEDIFF(day, f.ShippedDate, '2024-12-31') AS DaysSinceShipped
FROM retail.Orders o
JOIN retail.OrderFulfillments f ON f.OrderID = o.OrderID
LEFT JOIN p ON p.OrderID = o.OrderID
WHERE o.OrderStatus = 'Open'
ORDER BY Outstanding DESC, o.OrderReference''',
         expect=lambda d: len(d) == 24),
    dict(level=A, sub='After the sale', title='When reviews and returns arrive',
         q='Measure the days from delivery (`DeliveredDate`; in-store orders are delivered on the day) to each review '
           'and to each return. Stack both with `UNION ALL` and return per event and fulfillment type: events, the '
           'average days (one decimal), the fastest and the slowest, and how many came before delivery (must be 0).',
         sql='''WITH ev AS (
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
ORDER BY ev.Event, f.FulfillmentType''',
         expect=lambda d: d['BeforeDelivery'].sum() == 0 and d['Events'].sum() == 90),

    # ------------------------------------------------------------------ Expert
    dict(level=E, sub='Reporting layer', title='An order fact view',
         q='''Create the view `retail.vw_OrderFacts` with **one row per order**: `OrderID`, `OrderReference`,
`OrderDate`, `Channel`, `OrderStatus`, `CustomerName`, `Region`, `LoyaltyTier` (NULL for non-members), `Lines`,
`Units`, `OrderTotal`, `Paid`, `Outstanding`, `PromotionCode` (NULL when none), `FulfillmentType`, `Store`,
`Carrier`, `DeliveryDays` (NULL when not delivered), `UnitsReturned` and `Refunded`. Aggregate lines, payments and
returns before joining. Then query it: per `Channel`, orders, value, paid, refunded, the average delivery days (two
decimals) and the share of orders with a promotion in percent (one decimal).

Acceptance checks: the view has 240 rows and its `SUM(OrderTotal)` equals the `Orders` total; the query returns
{rows} rows, and the first one is: {first}.''',
         sql=['''CREATE VIEW retail.vw_OrderFacts AS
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
LEFT JOIN retail.Stores s ON s.StoreID = f.StoreID''',
              '''SELECT Channel, COUNT(*) AS Orders, SUM(OrderTotal) AS Value, SUM(Paid) AS Paid, SUM(Refunded) AS Refunded,
       CAST(AVG(1.0 * DeliveryDays) AS DECIMAL(5,2)) AS AvgDeliveryDays,
       CAST(100.0 * SUM(CASE WHEN PromotionCode IS NOT NULL THEN 1 ELSE 0 END) / COUNT(*) AS DECIMAL(5,1)) AS PromoPct
FROM retail.vw_OrderFacts
GROUP BY Channel
ORDER BY Value DESC'''],
         expect=lambda d: d['Orders'].sum() == 240),
    dict(level=E, sub='Stores', title='A store scorecard',
         q='''One row per store (all 25): `StoreName`, `Region`, `StoreFormat`, `OrdersFulfilled`, `Value`,
`ActiveStaff`, `Ranged` (products on the shelf), `ShelfUnits`, `ShelfValue` (at today\'s price), `BelowReorder`,
`LateDeliveries` (shipped from it and delivered after more than 5 days) and a `Flag`: `Restock` when 5 or more
shelves are below reorder level, else `Delivery` with 3 or more late deliveries, else `OK`. Aggregate each source
separately. Return the flagged stores, Restock first, then by value.

Acceptance checks: {rows} rows; the first is {first}.''',
         sql='''WITH f AS (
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
ORDER BY CASE Flag WHEN 'Restock' THEN 1 ELSE 2 END, Value DESC''',
         expect=lambda d: len(d) > 0),
    dict(level=E, sub='Customers', title='Customer 360',
         q='''Create the view `retail.vw_Customer360` with **one row per customer** (all 100): `CustomerCode`,
`CustomerName`, `Region`, `State` (primary address), `HasBilling`, `LoyaltyTier` (`None` for non-members), `Points`,
`Orders`, `ClosedValue`, `OpenValue`, `Outstanding`, `Returns`, `Refunded`, `Reviews`, `AvgRating` (two decimals),
`FirstOrder` and `LastOrder`. Then query it: per `LoyaltyTier`, customers, those without an order, the Closed value,
the average Closed value per ordering customer (two decimals) and the refund rate (refunded / Closed value, in
percent, two decimals).

Acceptance checks: the view has 100 rows and 11 customers have no order; the query returns {rows} rows, and the
first one is: {first}.''',
         sql=['''CREATE VIEW retail.vw_Customer360 AS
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
LEFT JOIN v ON v.CustomerID = c.CustomerID''',
              '''SELECT LoyaltyTier, COUNT(*) AS Customers, SUM(CASE WHEN Orders = 0 THEN 1 ELSE 0 END) AS NoOrders,
       SUM(ClosedValue) AS ClosedValue,
       CAST(SUM(ClosedValue) / NULLIF(SUM(CASE WHEN Orders > 0 THEN 1 ELSE 0 END), 0) AS DECIMAL(10,2)) AS AvgPerBuyer,
       CAST(100.0 * SUM(Refunded) / NULLIF(SUM(ClosedValue), 0) AS DECIMAL(5,2)) AS RefundPct
FROM retail.vw_Customer360
GROUP BY LoyaltyTier
ORDER BY ClosedValue DESC'''],
         expect=lambda d: d['Customers'].sum() == 100 and d['NoOrders'].sum() == 11),
    dict(level=E, sub='Products', title='Product performance review',
         q='''One row per product (all 100): `SKU`, `ProductName`, `Department`, `Brand`, `UnitsSold` (Closed),
`Sales`, `UnitsReturned`, `ReturnPct` (one decimal, NULL when nothing sold), `Reviews`, `AvgRating` (two decimals),
`StoresRanging`, `ShelfUnits` and a `Flag`: `Quality` when the return rate is at least 15% or the average rating is
below 3, else `Slow` when fewer than 3 units sold although at least 3 stores range it, else `OK`. Aggregate each
source separately. Return the flagged products, Quality first, then by sales.

Acceptance checks: {rows} rows; the first is {first}.''',
         sql=f'''WITH pc AS (
    {DEPT}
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
ORDER BY CASE Flag WHEN 'Quality' THEN 1 ELSE 2 END, Sales DESC, SKU''',
         expect=lambda d: len(d) > 0),
    dict(level=E, sub='Cash', title='Monthly cash and receivable bridge',
         q='''Finance wants a month-by-month bridge for 2024: `Ordered` (value of all orders by order date),
`Collected` (payments by payment date), `Refunded` (refunds by return date), `NetCash` (collected − refunded) and
`Receivable` (running total of ordered − collected up to that month). Build a month list from all three sources,
aggregate each source separately, and use `SUM() OVER` for the running balance.

Acceptance checks: {rows} rows; the first is {first}. The last receivable equals the Open and Pending value that is
still unpaid.''',
         sql='''WITH o AS (SELECT DATEFROMPARTS(YEAR(OrderDate), MONTH(OrderDate), 1) AS Month, SUM(OrderTotal) AS Ordered FROM retail.Orders GROUP BY DATEFROMPARTS(YEAR(OrderDate), MONTH(OrderDate), 1)),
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
ORDER BY m.Month'''),
]
