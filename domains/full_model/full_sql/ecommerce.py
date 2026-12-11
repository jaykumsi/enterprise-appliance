"""Everyday Bazaar: SQL questions on the full source system (all 17 tables). Built by full_sql_bank.py."""
B, I, A, E = 'Beginner', 'Intermediate', 'Advanced', 'Expert'

COMPANY = 'Everyday Bazaar'
INTRO = ('These questions use the whole Everyday Bazaar marketplace, not only the five course tables: the category '
         'tree and product listings, which seller lists which product and its stock, customer addresses, shipments '
         'and carriers, returns and refunds, verified reviews, coupon campaigns and redemptions, monthly seller '
         'payouts and the order status history, about 264,000 rows for 2024. They are the questions a marketplace '
         'data team answers every week: revenue that must reconcile with payments and payouts, delivery SLAs, return '
         'rates, coupon cost, seller scorecards and customer retention. Read the [full data dictionary]'
         '(../../lakehouse/README.md) first. Rules the answers rely on: `SalesChannel` A = mobile app, B = website, '
         'C = voice assistant; `OrderTotal` is the sum of the order\'s lines and is already **after** any coupon '
         '(pre-discount value = `OrderTotal + DiscountAmount`); Closed orders are delivered and paid, Open orders '
         'are in progress (cash-on-delivery ones are unpaid until delivery), Pending orders await payment; '
         '`OrderDate` is the UTC date of `PlacedAt`.')

QUESTIONS = [
    # ------------------------------------------------------------------ Beginner
    dict(level=B, sub='Reference data', title='The category tree',
         q='`Categories` is a tree: the eight departments have no parent, every product category points to its '
           'department. List each department with the number of child categories, ordered by department.',
         sql='''SELECT d.CategoryName AS Department, COUNT(c.CategoryID) AS Categories
FROM ecommerce.Categories d
LEFT JOIN ecommerce.Categories c ON c.ParentCategoryID = d.CategoryID
WHERE d.ParentCategoryID IS NULL
GROUP BY d.CategoryName
ORDER BY d.CategoryName''',
         expect=lambda d: len(d) == 8),
    dict(level=B, sub='Sellers', title='Sellers per department',
         q='Count the sellers per `Department` and show the first and last `SellerCode` of each. Order by department.',
         sql='''SELECT Department, COUNT(*) AS Sellers, MIN(SellerCode) AS FirstCode, MAX(SellerCode) AS LastCode
FROM ecommerce.Sellers
GROUP BY Department
ORDER BY Department'''),
    dict(level=B, sub='Orders', title='Orders by status and channel',
         q='Count the orders and total `OrderTotal` per `OrderStatus` and sales channel. Show the channel as a name '
           '(A = Mobile app, B = Website, C = Voice assistant). Order by status and channel.',
         sql='''SELECT OrderStatus,
       CASE SalesChannel WHEN 'A' THEN 'Mobile app' WHEN 'B' THEN 'Website' ELSE 'Voice assistant' END AS Channel,
       COUNT(*) AS Orders, SUM(OrderTotal) AS Revenue
FROM ecommerce.Orders
GROUP BY OrderStatus, SalesChannel
ORDER BY OrderStatus, Channel''',
         expect=lambda d: len(d) == 9),
    dict(level=B, sub='Payments', title='Payment methods',
         q='Per `PaymentMethod`: the number of payments, the amount and the average payment (two decimals). Largest '
           'amount first.',
         sql='''SELECT PaymentMethod, COUNT(*) AS Payments, SUM(PaidAmount) AS Amount,
       CAST(AVG(PaidAmount) AS DECIMAL(12,2)) AS AvgPayment
FROM ecommerce.Payments
GROUP BY PaymentMethod
ORDER BY Amount DESC'''),
    dict(level=B, sub='Coupons', title='The coupon calendar',
         q='List the coupons with `CouponCode`, `Description`, `DiscountPercent`, `StartDate`, `EndDate` and the '
           'number of days they run (both ends included). Order by start date.',
         sql='''SELECT CouponCode, Description, DiscountPercent, StartDate, EndDate,
       DATEDIFF(day, StartDate, EndDate) + 1 AS DaysValid
FROM ecommerce.Coupons
ORDER BY StartDate, CouponCode''',
         expect=lambda d: len(d) == 10),
    dict(level=B, sub='Addresses', title='Address types',
         q='Count the addresses per `AddressType` and `IsPrimary`, and how many have a second address line '
           '(`Line2`).',
         sql='''SELECT AddressType, IsPrimary, COUNT(*) AS Addresses, COUNT(Line2) AS WithLine2
FROM ecommerce.CustomerAddresses
GROUP BY AddressType, IsPrimary
ORDER BY AddressType'''),
    dict(level=B, sub='Shipments', title='Shipments by carrier',
         q='Per `CarrierName` and `DeliveryMethod`: shipments, delivered and still in transit. Order by carrier and '
           'method.',
         sql='''SELECT CarrierName, DeliveryMethod, COUNT(*) AS Shipments,
       SUM(CASE WHEN ShipmentStatus = 'Delivered' THEN 1 ELSE 0 END) AS Delivered,
       SUM(CASE WHEN ShipmentStatus = 'InTransit' THEN 1 ELSE 0 END) AS InTransit
FROM ecommerce.Shipments
GROUP BY CarrierName, DeliveryMethod
ORDER BY CarrierName, DeliveryMethod''',
         expect=lambda d: len(d) == 9),
    dict(level=B, sub='Returns', title='Returns by reason',
         q='Per `ReturnReason`: return requests, how many were Refunded, Rejected and still Requested, and the total '
           '`RefundAmount`. Most requests first.',
         sql='''SELECT ReturnReason, COUNT(*) AS Requests,
       SUM(CASE WHEN ReturnStatus = 'Refunded' THEN 1 ELSE 0 END) AS Refunded,
       SUM(CASE WHEN ReturnStatus = 'Rejected' THEN 1 ELSE 0 END) AS Rejected,
       SUM(CASE WHEN ReturnStatus = 'Requested' THEN 1 ELSE 0 END) AS Pending,
       SUM(RefundAmount) AS Refunds
FROM ecommerce.Returns
GROUP BY ReturnReason
ORDER BY Requests DESC, ReturnReason'''),
    dict(level=B, sub='Reviews', title='Rating distribution',
         q='Count the reviews per `Rating` and give each rating\'s share of all reviews in percent (one decimal).',
         sql='''SELECT Rating, COUNT(*) AS Reviews,
       CAST(100.0 * COUNT(*) / SUM(COUNT(*)) OVER () AS DECIMAL(5,1)) AS Pct
FROM ecommerce.ProductReviews
GROUP BY Rating
ORDER BY Rating''',
         expect=lambda d: len(d) == 5),
    dict(level=B, sub='Catalogue', title='Brands in the catalogue',
         q='Join `ProductListings` to `Products`: per `Brand`, the number of products, the number of colors and the '
           'average list `UnitPrice` (two decimals). The ten brands with the most products, then brand name.',
         sql='''SELECT l.Brand, COUNT(*) AS Products, COUNT(DISTINCT l.Color) AS Colors,
       CAST(AVG(p.UnitPrice) AS DECIMAL(12,2)) AS AvgPrice
FROM ecommerce.ProductListings l
JOIN ecommerce.Products p ON p.ProductID = l.ProductID
GROUP BY l.Brand
ORDER BY Products DESC, l.Brand
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY''',
         expect=lambda d: len(d) == 10),
    dict(level=B, sub='Seller catalogue', title='Stock per seller',
         q='From `SellerProducts`: per seller, the products listed and the total `StockUnits`. The ten sellers with '
           'the most stock, with `SellerName` and `Department`.',
         sql='''SELECT s.SellerName, s.Department, COUNT(*) AS Products, SUM(sp.StockUnits) AS StockUnits
FROM ecommerce.SellerProducts sp
JOIN ecommerce.Sellers s ON s.SellerID = sp.SellerID
GROUP BY s.SellerName, s.Department
ORDER BY StockUnits DESC, s.SellerName
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY''',
         expect=lambda d: len(d) == 10),
    dict(level=B, sub='Orders', title='Monthly Closed revenue',
         q='Per month of `OrderDate` in 2024: the Closed orders and their revenue. Show the month as its first day.',
         sql='''SELECT DATEFROMPARTS(YEAR(OrderDate), MONTH(OrderDate), 1) AS Month, COUNT(*) AS Orders,
       SUM(OrderTotal) AS Revenue
FROM ecommerce.Orders
WHERE OrderStatus = 'Closed'
GROUP BY DATEFROMPARTS(YEAR(OrderDate), MONTH(OrderDate), 1)
ORDER BY Month''',
         expect=lambda d: len(d) == 12),
    dict(level=B, sub='Seller payouts', title='Payouts by department',
         q='Join `SellerPayouts` to `Sellers`: per department, the commission rate, total `GrossSales`, '
           '`CommissionAmount` and `NetPayout`. Largest gross first.',
         sql='''SELECT s.Department, MAX(p.CommissionPercent) AS CommissionPercent, SUM(p.GrossSales) AS GrossSales,
       SUM(p.CommissionAmount) AS Commission, SUM(p.NetPayout) AS NetPayout
FROM ecommerce.SellerPayouts p
JOIN ecommerce.Sellers s ON s.SellerID = p.SellerID
GROUP BY s.Department
ORDER BY GrossSales DESC'''),
    dict(level=B, sub='Order workflow', title='Status transitions',
         q='Count the rows of `OrderStatusHistory` per `FromStatus` → `ToStatus`. Show a NULL `FromStatus` as '
           '`(new)`.',
         sql='''SELECT ISNULL(FromStatus, '(new)') AS FromStatus, ToStatus, COUNT(*) AS Changes
FROM ecommerce.OrderStatusHistory
GROUP BY FromStatus, ToStatus
ORDER BY Changes DESC''',
         expect=lambda d: len(d) == 3),
    dict(level=B, sub='Orders', title='Order notes',
         q='Count the orders per `Note`, showing a missing note as `No note`, most common first.',
         sql='''SELECT ISNULL(Note, 'No note') AS Note, COUNT(*) AS Orders
FROM ecommerce.Orders
GROUP BY ISNULL(Note, 'No note')
ORDER BY Orders DESC'''),

    # ------------------------------------------------------------------ Intermediate
    dict(level=I, sub='Data quality', title='Headers agree with their lines',
         q='`OrderTotal` must equal the sum of `Quantity * UnitPrice` of the order\'s lines, and `ItemCount` the sum '
           'of `Quantity`. Return the number of orders checked and the number that break each rule.',
         sql='''WITH lines AS (
    SELECT OrderID, SUM(Quantity * UnitPrice) AS LineTotal, SUM(Quantity) AS Units
    FROM ecommerce.OrderItems
    GROUP BY OrderID
)
SELECT COUNT(*) AS Orders,
       SUM(CASE WHEN o.OrderTotal <> l.LineTotal THEN 1 ELSE 0 END) AS TotalMismatches,
       SUM(CASE WHEN o.ItemCount <> l.Units THEN 1 ELSE 0 END) AS ItemCountMismatches
FROM ecommerce.Orders o
JOIN lines l ON l.OrderID = o.OrderID''',
         expect=lambda d: d.iloc[0, 1] == 0 and d.iloc[0, 2] == 0),
    dict(level=I, sub='Payments', title='Split payments',
         q='An order can be split between a gift card and a card. For the orders with more than one payment: how '
           'many there are, their total value and the average share paid by gift card in percent (one decimal).',
         sql='''WITH split AS (
    SELECT OrderID, SUM(PaidAmount) AS Paid,
           SUM(CASE WHEN PaymentMethod = 'GiftCard' THEN PaidAmount ELSE 0 END) AS GiftCard
    FROM ecommerce.Payments
    GROUP BY OrderID
    HAVING COUNT(*) > 1
)
SELECT COUNT(*) AS Orders, SUM(Paid) AS Value,
       CAST(AVG(100.0 * GiftCard / Paid) AS DECIMAL(5,1)) AS AvgGiftCardPct
FROM split''',
         expect=lambda d: len(d) == 1),
    dict(level=I, sub='Payments', title='Unpaid orders',
         q='Per `OrderStatus`: the orders with **no** payment at all and their total value. Use `NOT EXISTS`.',
         sql='''SELECT o.OrderStatus, COUNT(*) AS UnpaidOrders, SUM(o.OrderTotal) AS Value
FROM ecommerce.Orders o
WHERE NOT EXISTS (SELECT 1 FROM ecommerce.Payments p WHERE p.OrderID = o.OrderID)
GROUP BY o.OrderStatus
ORDER BY o.OrderStatus''',
         note='Closed orders are always paid; the Open ones here are cash-on-delivery orders still on their way.'),
    dict(level=I, sub='Products', title='Top products with their category',
         q='The ten products with the highest revenue on Closed orders, with `ProductName`, category name (through '
           '`ProductListings` and `Categories`), units sold and revenue.',
         sql='''SELECT p.ProductName, c.CategoryName, SUM(i.Quantity) AS Units, SUM(i.Quantity * i.UnitPrice) AS Revenue
FROM ecommerce.OrderItems i
JOIN ecommerce.Orders o ON o.OrderID = i.OrderID AND o.OrderStatus = 'Closed'
JOIN ecommerce.Products p ON p.ProductID = i.ProductID
JOIN ecommerce.ProductListings l ON l.ProductID = p.ProductID
JOIN ecommerce.Categories c ON c.CategoryID = l.CategoryID
GROUP BY p.ProductName, c.CategoryName
ORDER BY Revenue DESC
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY''',
         expect=lambda d: len(d) == 10),
    dict(level=I, sub='Products', title='Deal discounts by department',
         q='`OrderItems.UnitPrice` is the price charged; `Products.UnitPrice` is the list price. Per department: '
           'lines, lines sold below list price, and the average discount in percent on those lines (one decimal).',
         sql='''SELECT p.Department, COUNT(*) AS Lines,
       SUM(CASE WHEN i.UnitPrice < p.UnitPrice THEN 1 ELSE 0 END) AS DiscountedLines,
       CAST(AVG(CASE WHEN i.UnitPrice < p.UnitPrice THEN 100.0 * (p.UnitPrice - i.UnitPrice) / p.UnitPrice END)
            AS DECIMAL(5,1)) AS AvgDiscountPct
FROM ecommerce.OrderItems i
JOIN ecommerce.Products p ON p.ProductID = i.ProductID
GROUP BY p.Department
ORDER BY p.Department''',
         expect=lambda d: len(d) == 8),
    dict(level=I, sub='Customers', title='Customers who never ordered',
         q='List the customers with no order at all: `CustomerCode`, `CustomerName`, `Region` and their Shipping '
           'city.',
         sql='''SELECT c.CustomerCode, c.CustomerName, c.Region, a.City
FROM ecommerce.Customers c
JOIN ecommerce.CustomerAddresses a ON a.CustomerID = c.CustomerID AND a.AddressType = 'Shipping'
WHERE NOT EXISTS (SELECT 1 FROM ecommerce.Orders o WHERE o.CustomerID = c.CustomerID)
ORDER BY c.CustomerCode''',
         expect=lambda d: len(d) == 3),
    dict(level=I, sub='Delivery', title='Time to ship and time in transit',
         q='Per `DeliveryMethod`, for delivered shipments: the average hours from `PlacedAt` to `ShippedAt` and from '
           '`ShippedAt` to `DeliveredAt` (one decimal), and the longest transit in hours.',
         sql='''SELECT s.DeliveryMethod, COUNT(*) AS Shipments,
       CAST(AVG(DATEDIFF(minute, o.PlacedAt, s.ShippedAt) / 60.0) AS DECIMAL(6,1)) AS HoursToShip,
       CAST(AVG(DATEDIFF(minute, s.ShippedAt, s.DeliveredAt) / 60.0) AS DECIMAL(6,1)) AS HoursInTransit,
       MAX(DATEDIFF(hour, s.ShippedAt, s.DeliveredAt)) AS LongestTransit
FROM ecommerce.Shipments s
JOIN ecommerce.Orders o ON o.OrderID = s.OrderID
WHERE s.ShipmentStatus = 'Delivered'
GROUP BY s.DeliveryMethod
ORDER BY HoursInTransit''',
         expect=lambda d: len(d) == 3),
    dict(level=I, sub='Coupons', title='Coupon performance',
         q='Per coupon: redemptions, total `DiscountAmount`, and the average order value before the discount (two '
           'decimals). Remember `OrderTotal` is already after the discount. Most discount first.',
         sql='''SELECT c.CouponCode, COUNT(*) AS Redemptions, SUM(oc.DiscountAmount) AS Discount,
       CAST(AVG(o.OrderTotal + oc.DiscountAmount) AS DECIMAL(12,2)) AS AvgPreDiscountValue
FROM ecommerce.OrderCoupons oc
JOIN ecommerce.Coupons c ON c.CouponID = oc.CouponID
JOIN ecommerce.Orders o ON o.OrderID = oc.OrderID
GROUP BY c.CouponCode
ORDER BY Discount DESC''',
         expect=lambda d: len(d) == 10),
    dict(level=I, sub='Reviews', title='Ratings of returned items',
         q='Compare the reviews of order lines that were returned (any return status) with those that were not: '
           'reviews and average rating (two decimals) in each group.',
         sql='''SELECT CASE WHEN r.ReturnID IS NULL THEN 'Kept' ELSE 'Returned' END AS Line, COUNT(*) AS Reviews,
       CAST(AVG(1.0 * v.Rating) AS DECIMAL(4,2)) AS AvgRating
FROM ecommerce.ProductReviews v
LEFT JOIN ecommerce.Returns r ON r.OrderItemID = v.OrderItemID
GROUP BY CASE WHEN r.ReturnID IS NULL THEN 'Kept' ELSE 'Returned' END
ORDER BY Line''',
         note='AVG of an int column is an integer in SQL Server: AVG(1.0 * Rating) keeps the decimals.',
         expect=lambda d: len(d) == 2),
    dict(level=I, sub='Customers', title='Sales by region',
         q='Per customer `Region`: customers who placed an order, orders, Closed revenue and the average Closed order '
           'value (two decimals).',
         sql='''SELECT c.Region, COUNT(DISTINCT o.CustomerID) AS Customers, COUNT(*) AS Orders,
       SUM(CASE WHEN o.OrderStatus = 'Closed' THEN o.OrderTotal ELSE 0 END) AS ClosedRevenue,
       CAST(AVG(CASE WHEN o.OrderStatus = 'Closed' THEN o.OrderTotal END) AS DECIMAL(12,2)) AS AvgOrder
FROM ecommerce.Orders o
JOIN ecommerce.Customers c ON c.CustomerID = o.CustomerID
GROUP BY c.Region
ORDER BY ClosedRevenue DESC''',
         expect=lambda d: len(d) == 4),
    dict(level=I, sub='Addresses', title='Billing in another state',
         q='Find the customers whose Billing address is in a different `State` from their Shipping address. Return '
           'how many customers have a Billing address and how many of them bill to another state.',
         sql="""SELECT COUNT(*) AS WithBilling,
       SUM(CASE WHEN b.State <> s.State THEN 1 ELSE 0 END) AS OtherState
FROM ecommerce.CustomerAddresses b
JOIN ecommerce.CustomerAddresses s ON s.CustomerID = b.CustomerID AND s.AddressType = 'Shipping'
WHERE b.AddressType = 'Billing'""",
         expect=lambda d: len(d) == 1),
    dict(level=I, sub='Calendar', title='The Bazaar Days sale',
         q='Show the daily orders from 13 to 20 July 2024, with revenue and the average discount against list price '
           'in percent (one decimal). The sale ran on 16 and 17 July.',
         sql='''SELECT o.OrderDate, COUNT(DISTINCT o.OrderID) AS Orders, SUM(i.Quantity * i.UnitPrice) AS Revenue,
       CAST(AVG(100.0 * (p.UnitPrice - i.UnitPrice) / p.UnitPrice) AS DECIMAL(5,1)) AS AvgDiscountPct
FROM ecommerce.Orders o
JOIN ecommerce.OrderItems i ON i.OrderID = o.OrderID
JOIN ecommerce.Products p ON p.ProductID = i.ProductID
WHERE o.OrderDate BETWEEN '2024-07-13' AND '2024-07-20'
GROUP BY o.OrderDate
ORDER BY o.OrderDate''',
         expect=lambda d: len(d) == 8),
    dict(level=I, sub='Calendar', title='Peak hours',
         q='Which hours of the day (UTC, from `PlacedAt`) get the most orders? Return the five busiest hours with '
           'orders and their share in percent (one decimal).',
         sql='''SELECT DATEPART(hour, PlacedAt) AS HourUtc, COUNT(*) AS Orders,
       CAST(100.0 * COUNT(*) / SUM(COUNT(*)) OVER () AS DECIMAL(5,1)) AS Pct
FROM ecommerce.Orders
GROUP BY DATEPART(hour, PlacedAt)
ORDER BY Orders DESC
OFFSET 0 ROWS FETCH NEXT 5 ROWS ONLY''',
         expect=lambda d: len(d) == 5),
    dict(level=I, sub='Seller catalogue', title='Out of stock listings',
         q='List the seller listings with zero `StockUnits`: `SellerName`, `SellerSku`, `ProductName`, and the units '
           'of that product the seller sold on Closed orders. Most sold first.',
         sql='''SELECT s.SellerName, sp.SellerSku, p.ProductName,
       ISNULL((SELECT SUM(i.Quantity) FROM ecommerce.OrderItems i
               JOIN ecommerce.Orders o ON o.OrderID = i.OrderID
               WHERE o.SellerID = sp.SellerID AND i.ProductID = sp.ProductID AND o.OrderStatus = 'Closed'), 0) AS UnitsSold
FROM ecommerce.SellerProducts sp
JOIN ecommerce.Sellers s ON s.SellerID = sp.SellerID
JOIN ecommerce.Products p ON p.ProductID = sp.ProductID
WHERE sp.StockUnits = 0
ORDER BY UnitsSold DESC, sp.SellerSku''',
         expect=lambda d: len(d) == 11),
    dict(level=I, sub='Returns', title='Return rate by department',
         q='Per department, on Closed orders: units sold, units returned (any status) and the return rate in percent '
           '(two decimals). Highest rate first.',
         sql='''SELECT p.Department, SUM(i.Quantity) AS UnitsSold, ISNULL(SUM(r.ReturnQuantity), 0) AS UnitsReturned,
       CAST(100.0 * ISNULL(SUM(r.ReturnQuantity), 0) / SUM(i.Quantity) AS DECIMAL(5,2)) AS ReturnRatePct
FROM ecommerce.OrderItems i
JOIN ecommerce.Orders o ON o.OrderID = i.OrderID AND o.OrderStatus = 'Closed'
JOIN ecommerce.Products p ON p.ProductID = i.ProductID
LEFT JOIN ecommerce.Returns r ON r.OrderItemID = i.OrderItemID
GROUP BY p.Department
ORDER BY ReturnRatePct DESC''',
         expect=lambda d: len(d) == 8),

    # ------------------------------------------------------------------ Advanced
    dict(level=A, sub='Reconciliation', title='Payouts against orders',
         q='Recompute every seller payout from the orders: gross = the seller\'s Closed `OrderTotal` in the payout '
           'month (by `OrderDate`), commission = gross × `CommissionPercent` / 100 rounded to cents, net = gross − '
           'commission. Return the payouts checked and the number whose gross, commission or net differ.',
         sql='''WITH gross AS (
    SELECT SellerID, DATEFROMPARTS(YEAR(OrderDate), MONTH(OrderDate), 1) AS Month, SUM(OrderTotal) AS Gross
    FROM ecommerce.Orders
    WHERE OrderStatus = 'Closed'
    GROUP BY SellerID, DATEFROMPARTS(YEAR(OrderDate), MONTH(OrderDate), 1)
)
SELECT COUNT(*) AS Payouts,
       SUM(CASE WHEN g.Gross IS NULL OR g.Gross <> p.GrossSales THEN 1 ELSE 0 END) AS GrossDiff,
       SUM(CASE WHEN ROUND(p.GrossSales * p.CommissionPercent * 0.01, 2) <> p.CommissionAmount THEN 1 ELSE 0 END)
           AS CommissionDiff,
       SUM(CASE WHEN p.GrossSales - p.CommissionAmount <> p.NetPayout THEN 1 ELSE 0 END) AS NetDiff
FROM ecommerce.SellerPayouts p
LEFT JOIN gross g ON g.SellerID = p.SellerID AND g.Month = p.PayoutMonth''',
         note='Keep the arithmetic in DECIMAL. Seller 75 in January has gross 905.50 at 15%: exactly 135.825, '
              'stored as 135.83. An engine that divides in floating point gets 135.82499... and rounds to 135.82, a '
              'false mismatch.',
         expect=lambda d: d.iloc[0, 1] == 0 and d.iloc[0, 2] == 0 and d.iloc[0, 3] == 0),
    dict(level=A, sub='Customer behaviour', title='Days between orders',
         q='With `LAG`, find the days between each customer\'s consecutive orders (by `PlacedAt`). Put the gaps in '
           'buckets `same day`, `1-7`, `8-30`, `31-90`, `90+` and return the count and share (one decimal) per '
           'bucket, in that order.',
         sql='''WITH gaps AS (
    SELECT DATEDIFF(day, LAG(OrderDate) OVER (PARTITION BY CustomerID ORDER BY PlacedAt, OrderID), OrderDate) AS Days
    FROM ecommerce.Orders
),
b AS (
    SELECT CASE WHEN Days = 0 THEN 1 WHEN Days <= 7 THEN 2 WHEN Days <= 30 THEN 3 WHEN Days <= 90 THEN 4 ELSE 5 END AS k
    FROM gaps
    WHERE Days IS NOT NULL
)
SELECT CASE k WHEN 1 THEN 'same day' WHEN 2 THEN '1-7' WHEN 3 THEN '8-30' WHEN 4 THEN '31-90' ELSE '90+' END AS Gap,
       COUNT(*) AS Gaps, CAST(100.0 * COUNT(*) / SUM(COUNT(*)) OVER () AS DECIMAL(5,1)) AS Pct
FROM b
GROUP BY k
ORDER BY k''',
         expect=lambda d: len(d) == 5),
    dict(level=A, sub='Customer behaviour', title='Second order within 90 days',
         q='Group customers by the month of their first order. Per cohort month: the customers and the share (one '
           'decimal) who placed another order within 90 days of the first one.',
         sql='''WITH first AS (
    SELECT CustomerID, MIN(PlacedAt) AS FirstAt
    FROM ecommerce.Orders
    GROUP BY CustomerID
)
SELECT DATEFROMPARTS(YEAR(f.FirstAt), MONTH(f.FirstAt), 1) AS Cohort, COUNT(*) AS Customers,
       CAST(100.0 * SUM(CASE WHEN EXISTS (SELECT 1 FROM ecommerce.Orders o
                                          WHERE o.CustomerID = f.CustomerID AND o.PlacedAt > f.FirstAt
                                            AND o.PlacedAt <= DATEADD(day, 90, f.FirstAt)) THEN 1 ELSE 0 END)
            / COUNT(*) AS DECIMAL(5,1)) AS RepeatPct
FROM first f
GROUP BY DATEFROMPARTS(YEAR(f.FirstAt), MONTH(f.FirstAt), 1)
ORDER BY Cohort''',
         note='Late cohorts have less than 90 days left in the data, so their rate is understated (right censoring).',
         expect=lambda d: len(d) == 12),
    dict(level=A, sub='Trends', title='Running revenue and month-over-month growth',
         q='Per month: Closed revenue, the running total for the year, and the growth against the previous month in '
           'percent (one decimal; NULL for January).',
         sql='''WITH m AS (
    SELECT DATEFROMPARTS(YEAR(OrderDate), MONTH(OrderDate), 1) AS Month, SUM(OrderTotal) AS Revenue
    FROM ecommerce.Orders
    WHERE OrderStatus = 'Closed'
    GROUP BY DATEFROMPARTS(YEAR(OrderDate), MONTH(OrderDate), 1)
)
SELECT Month, Revenue, SUM(Revenue) OVER (ORDER BY Month ROWS UNBOUNDED PRECEDING) AS RunningRevenue,
       CAST(100.0 * (Revenue - LAG(Revenue) OVER (ORDER BY Month)) / LAG(Revenue) OVER (ORDER BY Month)
            AS DECIMAL(6,1)) AS GrowthPct
FROM m
ORDER BY Month''',
         expect=lambda d: len(d) == 12),
    dict(level=A, sub='Sellers', title='Top two sellers per department',
         q='Rank the sellers inside their department by Closed revenue with `DENSE_RANK` and return the top two of '
           'each department with their revenue and share of the department (one decimal).',
         sql='''WITH s AS (
    SELECT se.Department, se.SellerName, SUM(o.OrderTotal) AS Revenue
    FROM ecommerce.Orders o
    JOIN ecommerce.Sellers se ON se.SellerID = o.SellerID
    WHERE o.OrderStatus = 'Closed'
    GROUP BY se.Department, se.SellerName
),
r AS (
    SELECT *, DENSE_RANK() OVER (PARTITION BY Department ORDER BY Revenue DESC) AS Rnk,
           100.0 * Revenue / SUM(Revenue) OVER (PARTITION BY Department) AS Share
    FROM s
)
SELECT Department, Rnk, SellerName, Revenue, CAST(Share AS DECIMAL(5,1)) AS SharePct
FROM r
WHERE Rnk <= 2
ORDER BY Department, Rnk''',
         expect=lambda d: len(d) == 16),
    dict(level=A, sub='Category tree', title='Category paths with a recursive CTE',
         q='Walk the category tree with a recursive CTE to build each category\'s path (`Electronics > Wireless '
           'Earbuds`). Return the ten categories with the most Closed revenue, with their path and revenue.',
         sql='''WITH tree AS (
    SELECT CategoryID, CAST(CategoryName AS VARCHAR(200)) AS Path
    FROM ecommerce.Categories
    WHERE ParentCategoryID IS NULL
    UNION ALL
    SELECT c.CategoryID, CAST(CONCAT(t.Path, ' > ', c.CategoryName) AS VARCHAR(200))
    FROM ecommerce.Categories c
    JOIN tree t ON t.CategoryID = c.ParentCategoryID
)
SELECT t.Path, SUM(i.Quantity * i.UnitPrice) AS Revenue
FROM tree t
JOIN ecommerce.ProductListings l ON l.CategoryID = t.CategoryID
JOIN ecommerce.OrderItems i ON i.ProductID = l.ProductID
JOIN ecommerce.Orders o ON o.OrderID = i.OrderID AND o.OrderStatus = 'Closed'
GROUP BY t.Path
ORDER BY Revenue DESC
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY''',
         expect=lambda d: len(d) == 10 and ' > ' in d.iloc[0, 0]),
    dict(level=A, sub='Order workflow', title='Time in each status',
         q='Pivot `OrderStatusHistory` to one row per order with the time it became Pending, Open and Closed. Per '
           'sales channel: the average hours Pending → Open and Open → Closed (one decimal), on Closed orders.',
         sql='''WITH h AS (
    SELECT OrderID,
           MAX(CASE WHEN ToStatus = 'Pending' THEN ChangedAt END) AS PendingAt,
           MAX(CASE WHEN ToStatus = 'Open' THEN ChangedAt END) AS OpenAt,
           MAX(CASE WHEN ToStatus = 'Closed' THEN ChangedAt END) AS ClosedAt
    FROM ecommerce.OrderStatusHistory
    GROUP BY OrderID
)
SELECT o.SalesChannel, COUNT(*) AS Orders,
       CAST(AVG(DATEDIFF(minute, h.PendingAt, h.OpenAt) / 60.0) AS DECIMAL(6,1)) AS HoursPending,
       CAST(AVG(DATEDIFF(minute, h.OpenAt, h.ClosedAt) / 60.0) AS DECIMAL(6,1)) AS HoursOpen
FROM h
JOIN ecommerce.Orders o ON o.OrderID = h.OrderID
WHERE h.ClosedAt IS NOT NULL
GROUP BY o.SalesChannel
ORDER BY o.SalesChannel''',
         expect=lambda d: len(d) == 3),
    dict(level=A, sub='Delivery', title='Late deliveries and late-arrival returns',
         q='The delivery promise is 48 hours from shipping for Express and 96 hours for Standard and Locker. Per '
           'carrier: delivered shipments, the late ones and the late share (one decimal), and the number of '
           '`Arrived late` returns on late and on on-time shipments.',
         sql='''WITH s AS (
    SELECT ShipmentID, OrderID, CarrierName,
           CASE WHEN DATEDIFF(minute, ShippedAt, DeliveredAt)
                     > 60 * CASE WHEN DeliveryMethod = 'Express' THEN 48 ELSE 96 END THEN 1 ELSE 0 END AS Late
    FROM ecommerce.Shipments
    WHERE ShipmentStatus = 'Delivered'
),
lr AS (
    SELECT i.OrderID, COUNT(*) AS LateReturns
    FROM ecommerce.Returns r
    JOIN ecommerce.OrderItems i ON i.OrderItemID = r.OrderItemID
    WHERE r.ReturnReason = 'Arrived late'
    GROUP BY i.OrderID
)
SELECT s.CarrierName, COUNT(*) AS Delivered, SUM(s.Late) AS Late,
       CAST(100.0 * SUM(s.Late) / COUNT(*) AS DECIMAL(5,1)) AS LatePct,
       SUM(CASE WHEN s.Late = 1 THEN ISNULL(lr.LateReturns, 0) ELSE 0 END) AS LateReturnsOnLate,
       SUM(CASE WHEN s.Late = 0 THEN ISNULL(lr.LateReturns, 0) ELSE 0 END) AS LateReturnsOnTime
FROM s
LEFT JOIN lr ON lr.OrderID = s.OrderID
GROUP BY s.CarrierName
ORDER BY LatePct DESC''',
         expect=lambda d: len(d) == 3),
    dict(level=A, sub='Coupons', title='Coupon rule audit',
         q='Audit the redemptions: (1) the order date is inside the coupon\'s `StartDate`–`EndDate`; (2) WELCOME10 is '
           'only used on the customer\'s first order; (3) `DiscountAmount` = `DiscountPercent` % of the pre-discount '
           'value, rounded to cents. Return the redemptions checked and the breaks of each rule.',
         sql='''WITH first AS (
    SELECT CustomerID, MIN(PlacedAt) AS FirstAt FROM ecommerce.Orders GROUP BY CustomerID
)
SELECT COUNT(*) AS Redemptions,
       SUM(CASE WHEN o.OrderDate < c.StartDate OR o.OrderDate > c.EndDate THEN 1 ELSE 0 END) AS OutsideWindow,
       SUM(CASE WHEN c.CouponCode = 'WELCOME10' AND o.PlacedAt > f.FirstAt THEN 1 ELSE 0 END) AS WelcomeNotFirst,
       SUM(CASE WHEN ROUND((o.OrderTotal + oc.DiscountAmount) * c.DiscountPercent * 0.01, 2) <> oc.DiscountAmount
                THEN 1 ELSE 0 END) AS WrongAmount
FROM ecommerce.OrderCoupons oc
JOIN ecommerce.Coupons c ON c.CouponID = oc.CouponID
JOIN ecommerce.Orders o ON o.OrderID = oc.OrderID
JOIN first f ON f.CustomerID = o.CustomerID''',
         expect=lambda d: d.iloc[0, 0] == 3583 and d.iloc[0, 1:].sum() == 0),
    dict(level=A, sub='Basket analysis', title='Products bought together',
         q='Find the pairs of products that appear in the same order most often. Self-join `OrderItems` (keep each '
           'pair once with `a.ProductID < b.ProductID`) and return the ten most frequent pairs with both product '
           'names and the number of orders.',
         sql='''SELECT pa.ProductName AS ProductA, pb.ProductName AS ProductB, COUNT(*) AS Orders
FROM ecommerce.OrderItems a
JOIN ecommerce.OrderItems b ON b.OrderID = a.OrderID AND a.ProductID < b.ProductID
JOIN ecommerce.Products pa ON pa.ProductID = a.ProductID
JOIN ecommerce.Products pb ON pb.ProductID = b.ProductID
GROUP BY pa.ProductName, pb.ProductName
ORDER BY Orders DESC, ProductA, ProductB
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY''',
         expect=lambda d: len(d) == 10),
    dict(level=A, sub='Customer behaviour', title='RFM segments',
         q='As of 2025-01-01, segment the customers who ordered: `Champion` (10+ Closed orders and last order within '
           '30 days), `Loyal` (10+ Closed orders), `At risk` (last order more than 90 days ago), `Regular` '
           '(everyone else). Per segment: customers, average orders and average Closed spend (two decimals).',
         sql='''WITH c AS (
    SELECT CustomerID, SUM(CASE WHEN OrderStatus = 'Closed' THEN 1 ELSE 0 END) AS ClosedOrders,
           SUM(CASE WHEN OrderStatus = 'Closed' THEN OrderTotal ELSE 0 END) AS Spend,
           DATEDIFF(day, MAX(OrderDate), '2025-01-01') AS DaysSince
    FROM ecommerce.Orders
    GROUP BY CustomerID
),
s AS (
    SELECT *, CASE WHEN ClosedOrders >= 10 AND DaysSince <= 30 THEN 'Champion'
                   WHEN ClosedOrders >= 10 THEN 'Loyal'
                   WHEN DaysSince > 90 THEN 'At risk'
                   ELSE 'Regular' END AS Segment
    FROM c
)
SELECT Segment, COUNT(*) AS Customers, CAST(AVG(1.0 * ClosedOrders) AS DECIMAL(8,2)) AS AvgOrders,
       CAST(AVG(Spend) AS DECIMAL(12,2)) AS AvgSpend
FROM s
GROUP BY Segment
ORDER BY AvgSpend DESC''',
         note='The order of the CASE branches is the segmentation rule: the first true branch wins.',
         expect=lambda d: d['Customers'].sum() == 1997),
    dict(level=A, sub='Data quality', title='Shipments go to the right address',
         q='Every shipment must go to a Shipping address of the order\'s own customer. Return the shipments checked, '
           'those whose address belongs to another customer and those sent to a non-Shipping address.',
         sql='''SELECT COUNT(*) AS Shipments,
       SUM(CASE WHEN a.CustomerID <> o.CustomerID THEN 1 ELSE 0 END) AS OtherCustomer,
       SUM(CASE WHEN a.AddressType <> 'Shipping' THEN 1 ELSE 0 END) AS NotShipping
FROM ecommerce.Shipments s
JOIN ecommerce.Orders o ON o.OrderID = s.OrderID
JOIN ecommerce.CustomerAddresses a ON a.AddressID = s.AddressID''',
         expect=lambda d: d.iloc[0, 1] == 0 and d.iloc[0, 2] == 0),
    dict(level=A, sub='Risk', title='Orders flagged for fraud review',
         q='`BackupNote` = `Flagged for fraud review` marks orders sent to the fraud team. Per sales channel: the '
           'flagged orders, their share of the channel\'s orders (two decimals), their value, and how many of them '
           'have a return request.',
         sql='''SELECT o.SalesChannel, COUNT(*) AS Orders,
       SUM(CASE WHEN o.BackupNote = 'Flagged for fraud review' THEN 1 ELSE 0 END) AS Flagged,
       CAST(100.0 * SUM(CASE WHEN o.BackupNote = 'Flagged for fraud review' THEN 1 ELSE 0 END) / COUNT(*)
            AS DECIMAL(5,2)) AS FlaggedPct,
       SUM(CASE WHEN o.BackupNote = 'Flagged for fraud review' THEN o.OrderTotal ELSE 0 END) AS FlaggedValue,
       SUM(CASE WHEN o.BackupNote = 'Flagged for fraud review'
                 AND EXISTS (SELECT 1 FROM ecommerce.OrderItems i JOIN ecommerce.Returns r ON r.OrderItemID = i.OrderItemID
                             WHERE i.OrderID = o.OrderID) THEN 1 ELSE 0 END) AS FlaggedWithReturn
FROM ecommerce.Orders o
GROUP BY o.SalesChannel
ORDER BY o.SalesChannel''',
         expect=lambda d: len(d) == 3),
    dict(level=A, sub='Sellers', title='Refunds against sales per seller',
         q='Per seller: Closed revenue, refunds paid (Refunded returns on its order lines) and refunds as a percent '
           'of revenue (two decimals). The ten sellers with the highest refund percent.',
         sql='''WITH rev AS (
    SELECT SellerID, SUM(OrderTotal) AS Revenue FROM ecommerce.Orders WHERE OrderStatus = 'Closed' GROUP BY SellerID
),
ref AS (
    SELECT o.SellerID, SUM(r.RefundAmount) AS Refunds
    FROM ecommerce.Returns r
    JOIN ecommerce.OrderItems i ON i.OrderItemID = r.OrderItemID
    JOIN ecommerce.Orders o ON o.OrderID = i.OrderID
    WHERE r.ReturnStatus = 'Refunded'
    GROUP BY o.SellerID
)
SELECT s.SellerName, s.Department, rev.Revenue, ISNULL(ref.Refunds, 0) AS Refunds,
       CAST(100.0 * ISNULL(ref.Refunds, 0) / rev.Revenue AS DECIMAL(5,2)) AS RefundPct
FROM ecommerce.Sellers s
JOIN rev ON rev.SellerID = s.SellerID
LEFT JOIN ref ON ref.SellerID = s.SellerID
ORDER BY RefundPct DESC, s.SellerName
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY''',
         note='Aggregate refunds and revenue in separate CTEs: joining Returns into the order rows first would repeat '
              'each OrderTotal once per returned line.',
         expect=lambda d: len(d) == 10),
    dict(level=A, sub='Reviews', title='Weakest categories by rating',
         q='Per product category (through `ProductListings`): reviews and average rating (two decimals). Only '
           'categories with at least 30 reviews; the ten lowest averages, with the department.',
         sql='''SELECT c.CategoryName, c.Department, COUNT(*) AS Reviews, CAST(AVG(1.0 * v.Rating) AS DECIMAL(4,2)) AS AvgRating
FROM ecommerce.ProductReviews v
JOIN ecommerce.ProductListings l ON l.ProductID = v.ProductID
JOIN ecommerce.Categories c ON c.CategoryID = l.CategoryID
GROUP BY c.CategoryName, c.Department
HAVING COUNT(*) >= 30
ORDER BY AvgRating, c.CategoryName
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY''',
         expect=lambda d: len(d) == 10),

    # ------------------------------------------------------------------ Expert
    dict(level=E, sub='Reporting layer', title='An order fact view',
         q='''Create the view `ecommerce.vw_OrderFacts` with **one row per order**: `OrderID`, `OrderDate`, `Channel`
(`SalesChannel`), `OrderStatus`, `CustomerID`, `Region`, `SellerID`, `Department`, `Lines`, `Units`, `OrderTotal`,
`Discount` (coupon discount, 0 when none), `Paid` (sum of payments, 0 when none), `GiftCardPaid`, `DeliveryMethod`,
`HoursToDeliver` (shipped → delivered, NULL when not delivered), `Refunds` (Refunded returns) and `Rating` (average
review rating of the order's lines, NULL when none). Aggregate every child table **before** joining it, so no order
is counted twice. Then query it: per `Department`, orders, revenue of Closed orders, discount given, refunds and the
average rating (two decimals).

Acceptance checks: the view has exactly 31,973 rows and `SUM(Paid)` equals `SUM(PaidAmount)` of `Payments`; the query
returns {rows} rows, and the first one is: {first}.''',
         sql=['''CREATE VIEW ecommerce.vw_OrderFacts AS
WITH li AS (SELECT OrderID, COUNT(*) AS Lines, SUM(Quantity) AS Units FROM ecommerce.OrderItems GROUP BY OrderID),
pay AS (SELECT OrderID, SUM(PaidAmount) AS Paid,
               SUM(CASE WHEN PaymentMethod = 'GiftCard' THEN PaidAmount ELSE 0 END) AS GiftCardPaid
        FROM ecommerce.Payments GROUP BY OrderID),
ref AS (SELECT i.OrderID, SUM(r.RefundAmount) AS Refunds
        FROM ecommerce.Returns r JOIN ecommerce.OrderItems i ON i.OrderItemID = r.OrderItemID
        WHERE r.ReturnStatus = 'Refunded' GROUP BY i.OrderID),
rv AS (SELECT i.OrderID, AVG(1.0 * v.Rating) AS Rating
       FROM ecommerce.ProductReviews v JOIN ecommerce.OrderItems i ON i.OrderItemID = v.OrderItemID
       GROUP BY i.OrderID)
SELECT o.OrderID, o.OrderDate, o.SalesChannel AS Channel, o.OrderStatus, o.CustomerID, c.Region, o.SellerID,
       se.Department, li.Lines, li.Units, o.OrderTotal, ISNULL(oc.DiscountAmount, 0) AS Discount,
       ISNULL(pay.Paid, 0) AS Paid, ISNULL(pay.GiftCardPaid, 0) AS GiftCardPaid, s.DeliveryMethod,
       CASE WHEN s.DeliveredAt IS NOT NULL THEN DATEDIFF(minute, s.ShippedAt, s.DeliveredAt) / 60.0 END AS HoursToDeliver,
       ISNULL(ref.Refunds, 0) AS Refunds, rv.Rating
FROM ecommerce.Orders o
JOIN ecommerce.Customers c ON c.CustomerID = o.CustomerID
JOIN ecommerce.Sellers se ON se.SellerID = o.SellerID
JOIN li ON li.OrderID = o.OrderID
LEFT JOIN ecommerce.OrderCoupons oc ON oc.OrderID = o.OrderID
LEFT JOIN pay ON pay.OrderID = o.OrderID
LEFT JOIN ecommerce.Shipments s ON s.OrderID = o.OrderID
LEFT JOIN ref ON ref.OrderID = o.OrderID
LEFT JOIN rv ON rv.OrderID = o.OrderID''',
              '''SELECT Department, COUNT(*) AS Orders,
       SUM(CASE WHEN OrderStatus = 'Closed' THEN OrderTotal ELSE 0 END) AS ClosedRevenue,
       SUM(Discount) AS Discount, SUM(Refunds) AS Refunds, CAST(AVG(Rating) AS DECIMAL(4,2)) AS AvgRating,
       (SELECT COUNT(*) FROM ecommerce.vw_OrderFacts) AS ViewRows,
       (SELECT SUM(Paid) FROM ecommerce.vw_OrderFacts) - (SELECT SUM(PaidAmount) FROM ecommerce.Payments) AS PaidCheck
FROM ecommerce.vw_OrderFacts
GROUP BY Department
ORDER BY ClosedRevenue DESC'''],
         note='ViewRows and PaidCheck are the acceptance checks folded into the result: 31,973 and 0.',
         expect=lambda d: len(d) == 8 and d['ViewRows'].iloc[0] == 31973 and d['PaidCheck'].iloc[0] == 0),
    dict(level=E, sub='Sellers', title='A seller scorecard',
         q='''Build one row per seller with: `Orders`, `ClosedRevenue`, `OnTimePct` (delivered shipments inside the
promise: 48 hours Express, 96 hours otherwise, one decimal), `ReturnRatePct` (returned units / units sold on Closed
orders, two decimals), `AvgRating` (two decimals), `NetPayout` (sum from `SellerPayouts`), `Listings` and
`OutOfStock` (listings with zero stock). Rank the sellers with a score = `OnTimePct` − 10 × `ReturnRatePct` +
10 × `AvgRating` and return the ten best, best first.

Acceptance checks: {rows} rows; the first is {first}.''',
         sql='''WITH o AS (
    SELECT SellerID, COUNT(*) AS Orders, SUM(CASE WHEN OrderStatus = 'Closed' THEN OrderTotal ELSE 0 END) AS ClosedRevenue
    FROM ecommerce.Orders GROUP BY SellerID
),
d AS (
    SELECT o.SellerID,
           100.0 * SUM(CASE WHEN DATEDIFF(minute, s.ShippedAt, s.DeliveredAt)
                                 <= 60 * CASE WHEN s.DeliveryMethod = 'Express' THEN 48 ELSE 96 END THEN 1 ELSE 0 END)
                 / COUNT(*) AS OnTimePct
    FROM ecommerce.Shipments s JOIN ecommerce.Orders o ON o.OrderID = s.OrderID
    WHERE s.ShipmentStatus = 'Delivered'
    GROUP BY o.SellerID
),
u AS (
    SELECT o.SellerID, 100.0 * ISNULL(SUM(r.ReturnQuantity), 0) / SUM(i.Quantity) AS ReturnRatePct
    FROM ecommerce.OrderItems i
    JOIN ecommerce.Orders o ON o.OrderID = i.OrderID AND o.OrderStatus = 'Closed'
    LEFT JOIN ecommerce.Returns r ON r.OrderItemID = i.OrderItemID
    GROUP BY o.SellerID
),
rv AS (
    SELECT o.SellerID, AVG(1.0 * v.Rating) AS AvgRating
    FROM ecommerce.ProductReviews v
    JOIN ecommerce.OrderItems i ON i.OrderItemID = v.OrderItemID
    JOIN ecommerce.Orders o ON o.OrderID = i.OrderID
    GROUP BY o.SellerID
),
p AS (SELECT SellerID, SUM(NetPayout) AS NetPayout FROM ecommerce.SellerPayouts GROUP BY SellerID),
l AS (SELECT SellerID, COUNT(*) AS Listings, SUM(CASE WHEN StockUnits = 0 THEN 1 ELSE 0 END) AS OutOfStock
      FROM ecommerce.SellerProducts GROUP BY SellerID),
card AS (
    SELECT s.SellerName, s.Department, o.Orders, o.ClosedRevenue, d.OnTimePct, u.ReturnRatePct, rv.AvgRating,
           p.NetPayout, l.Listings, l.OutOfStock,
           d.OnTimePct - 10 * u.ReturnRatePct + 10 * rv.AvgRating AS Score
    FROM ecommerce.Sellers s
    JOIN o ON o.SellerID = s.SellerID
    JOIN d ON d.SellerID = s.SellerID
    JOIN u ON u.SellerID = s.SellerID
    JOIN rv ON rv.SellerID = s.SellerID
    JOIN p ON p.SellerID = s.SellerID
    JOIN l ON l.SellerID = s.SellerID
)
SELECT SellerName, Department, Orders, ClosedRevenue, CAST(OnTimePct AS DECIMAL(5,1)) AS OnTimePct,
       CAST(ReturnRatePct AS DECIMAL(5,2)) AS ReturnRatePct, CAST(AvgRating AS DECIMAL(4,2)) AS AvgRating,
       NetPayout, Listings, OutOfStock, CAST(Score AS DECIMAL(8,2)) AS Score
FROM card
ORDER BY Score DESC, SellerName
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY''',
         expect=lambda d: len(d) == 10),
    dict(level=E, sub='Finance', title='Month-end cash bridge',
         q='''Finance wants one row per month (from the first to the last month that has any of these events) with:
`ClosedSales` (Closed `OrderTotal` by `OrderDate`), `CouponDiscount` (by order date, all statuses), `CashIn`
(payments by `PaidAt` month), `Refunds` (Refunded returns by `RequestedAt` month), `Commission` (from `SellerPayouts`
by `PayoutMonth`) and `PaidToSellers` (`NetPayout` by `PaidDate` month). Missing values are 0. Each measure has its
own date: aggregate each one by its month separately and join on a list of months.

Acceptance checks: {rows} rows; the first is {first}.''',
         sql='''WITH sales AS (
    SELECT DATEFROMPARTS(YEAR(OrderDate), MONTH(OrderDate), 1) AS M, SUM(OrderTotal) AS ClosedSales
    FROM ecommerce.Orders WHERE OrderStatus = 'Closed'
    GROUP BY DATEFROMPARTS(YEAR(OrderDate), MONTH(OrderDate), 1)
),
disc AS (
    SELECT DATEFROMPARTS(YEAR(o.OrderDate), MONTH(o.OrderDate), 1) AS M, SUM(oc.DiscountAmount) AS CouponDiscount
    FROM ecommerce.OrderCoupons oc JOIN ecommerce.Orders o ON o.OrderID = oc.OrderID
    GROUP BY DATEFROMPARTS(YEAR(o.OrderDate), MONTH(o.OrderDate), 1)
),
cash AS (
    SELECT DATEFROMPARTS(YEAR(PaidAt), MONTH(PaidAt), 1) AS M, SUM(PaidAmount) AS CashIn
    FROM ecommerce.Payments GROUP BY DATEFROMPARTS(YEAR(PaidAt), MONTH(PaidAt), 1)
),
refunds AS (
    SELECT DATEFROMPARTS(YEAR(RequestedAt), MONTH(RequestedAt), 1) AS M, SUM(RefundAmount) AS Refunds
    FROM ecommerce.Returns WHERE ReturnStatus = 'Refunded'
    GROUP BY DATEFROMPARTS(YEAR(RequestedAt), MONTH(RequestedAt), 1)
),
comm AS (
    SELECT PayoutMonth AS M, SUM(CommissionAmount) AS Commission FROM ecommerce.SellerPayouts GROUP BY PayoutMonth
),
paid AS (
    SELECT DATEFROMPARTS(YEAR(PaidDate), MONTH(PaidDate), 1) AS M, SUM(NetPayout) AS PaidToSellers
    FROM ecommerce.SellerPayouts GROUP BY DATEFROMPARTS(YEAR(PaidDate), MONTH(PaidDate), 1)
),
months AS (
    SELECT M FROM sales UNION SELECT M FROM disc UNION SELECT M FROM cash
    UNION SELECT M FROM refunds UNION SELECT M FROM comm UNION SELECT M FROM paid
)
SELECT m.M AS Month, ISNULL(sales.ClosedSales, 0) AS ClosedSales, ISNULL(disc.CouponDiscount, 0) AS CouponDiscount,
       ISNULL(cash.CashIn, 0) AS CashIn, ISNULL(refunds.Refunds, 0) AS Refunds,
       ISNULL(comm.Commission, 0) AS Commission, ISNULL(paid.PaidToSellers, 0) AS PaidToSellers
FROM months m
LEFT JOIN sales ON sales.M = m.M
LEFT JOIN disc ON disc.M = m.M
LEFT JOIN cash ON cash.M = m.M
LEFT JOIN refunds ON refunds.M = m.M
LEFT JOIN comm ON comm.M = m.M
LEFT JOIN paid ON paid.M = m.M
ORDER BY m.M''',
         note='The months run past December: cash-on-delivery orders placed in late December are paid in January '
              'and December payouts are paid on 15 January 2025.'),
    dict(level=E, sub='Reporting layer', title='A customer 360 view',
         q='''Create the view `ecommerce.vw_Customer360` with **one row per customer** (including customers who never
ordered): `CustomerID`, `CustomerName`, `Region`, `HomeState` (Shipping address), `HasBilling` (1/0), `Orders`,
`ClosedSpend`, `FirstOrder`, `LastOrder` (dates), `CouponsUsed`, `ReturnRequests`, `RefundsReceived`, `Reviews` and
`AvgRatingGiven` (two decimals). Then query it: per `Region`, customers, customers with no order, total Closed spend
and the average number of orders per customer who ordered (two decimals).

Acceptance checks: the view has exactly 2,000 rows; the query returns {rows} rows, and the first one is: {first}.''',
         sql=['''CREATE VIEW ecommerce.vw_Customer360 AS
WITH o AS (
    SELECT CustomerID, COUNT(*) AS Orders, SUM(CASE WHEN OrderStatus = 'Closed' THEN OrderTotal ELSE 0 END) AS ClosedSpend,
           MIN(OrderDate) AS FirstOrder, MAX(OrderDate) AS LastOrder
    FROM ecommerce.Orders GROUP BY CustomerID
),
cp AS (
    SELECT o.CustomerID, COUNT(*) AS CouponsUsed
    FROM ecommerce.OrderCoupons oc JOIN ecommerce.Orders o ON o.OrderID = oc.OrderID GROUP BY o.CustomerID
),
rt AS (
    SELECT o.CustomerID, COUNT(*) AS ReturnRequests, ISNULL(SUM(r.RefundAmount), 0) AS RefundsReceived
    FROM ecommerce.Returns r
    JOIN ecommerce.OrderItems i ON i.OrderItemID = r.OrderItemID
    JOIN ecommerce.Orders o ON o.OrderID = i.OrderID
    GROUP BY o.CustomerID
),
rv AS (
    SELECT CustomerID, COUNT(*) AS Reviews, AVG(1.0 * Rating) AS AvgRatingGiven
    FROM ecommerce.ProductReviews GROUP BY CustomerID
)
SELECT c.CustomerID, c.CustomerName, c.Region, sh.State AS HomeState,
       CASE WHEN EXISTS (SELECT 1 FROM ecommerce.CustomerAddresses b
                         WHERE b.CustomerID = c.CustomerID AND b.AddressType = 'Billing') THEN 1 ELSE 0 END AS HasBilling,
       ISNULL(o.Orders, 0) AS Orders, ISNULL(o.ClosedSpend, 0) AS ClosedSpend, o.FirstOrder, o.LastOrder,
       ISNULL(cp.CouponsUsed, 0) AS CouponsUsed, ISNULL(rt.ReturnRequests, 0) AS ReturnRequests,
       ISNULL(rt.RefundsReceived, 0) AS RefundsReceived, ISNULL(rv.Reviews, 0) AS Reviews,
       CAST(rv.AvgRatingGiven AS DECIMAL(4,2)) AS AvgRatingGiven
FROM ecommerce.Customers c
JOIN ecommerce.CustomerAddresses sh ON sh.CustomerID = c.CustomerID AND sh.AddressType = 'Shipping'
LEFT JOIN o ON o.CustomerID = c.CustomerID
LEFT JOIN cp ON cp.CustomerID = c.CustomerID
LEFT JOIN rt ON rt.CustomerID = c.CustomerID
LEFT JOIN rv ON rv.CustomerID = c.CustomerID''',
              '''SELECT Region, COUNT(*) AS Customers, SUM(CASE WHEN Orders = 0 THEN 1 ELSE 0 END) AS NeverOrdered,
       SUM(ClosedSpend) AS ClosedSpend,
       CAST(AVG(CASE WHEN Orders > 0 THEN 1.0 * Orders END) AS DECIMAL(8,2)) AS AvgOrders,
       (SELECT COUNT(*) FROM ecommerce.vw_Customer360) AS ViewRows
FROM ecommerce.vw_Customer360
GROUP BY Region
ORDER BY ClosedSpend DESC'''],
         expect=lambda d: len(d) == 4 and d['ViewRows'].iloc[0] == 2000 and d['NeverOrdered'].sum() == 3),
    dict(level=E, sub='Customer behaviour', title='A cohort retention matrix',
         q='''Build the classic retention matrix. A customer's cohort is the month of their first order. For each cohort
return the cohort size and, for months 0 to 5 after the cohort month, the percent of the cohort (one decimal) who
placed at least one order in that month (`M0` is always 100). Use `DATEDIFF(month, ...)` for the month offset and
count each customer once per month.

Acceptance checks: {rows} rows; the first is {first}.''',
         sql='''WITH first AS (
    SELECT CustomerID, DATEFROMPARTS(YEAR(MIN(OrderDate)), MONTH(MIN(OrderDate)), 1) AS Cohort
    FROM ecommerce.Orders GROUP BY CustomerID
),
active AS (
    SELECT DISTINCT o.CustomerID, f.Cohort, DATEDIFF(month, f.Cohort, o.OrderDate) AS k
    FROM ecommerce.Orders o JOIN first f ON f.CustomerID = o.CustomerID
),
sizes AS (SELECT Cohort, COUNT(*) AS Customers FROM first GROUP BY Cohort)
SELECT s.Cohort, s.Customers,
       CAST(100.0 * SUM(CASE WHEN a.k = 0 THEN 1 ELSE 0 END) / s.Customers AS DECIMAL(5,1)) AS M0,
       CAST(100.0 * SUM(CASE WHEN a.k = 1 THEN 1 ELSE 0 END) / s.Customers AS DECIMAL(5,1)) AS M1,
       CAST(100.0 * SUM(CASE WHEN a.k = 2 THEN 1 ELSE 0 END) / s.Customers AS DECIMAL(5,1)) AS M2,
       CAST(100.0 * SUM(CASE WHEN a.k = 3 THEN 1 ELSE 0 END) / s.Customers AS DECIMAL(5,1)) AS M3,
       CAST(100.0 * SUM(CASE WHEN a.k = 4 THEN 1 ELSE 0 END) / s.Customers AS DECIMAL(5,1)) AS M4,
       CAST(100.0 * SUM(CASE WHEN a.k = 5 THEN 1 ELSE 0 END) / s.Customers AS DECIMAL(5,1)) AS M5
FROM sizes s
JOIN active a ON a.Cohort = s.Cohort
GROUP BY s.Cohort, s.Customers
ORDER BY s.Cohort''',
         note='Cohorts from August on cannot have all six months yet: their later columns are 0 because the months '
              'have not happened, not because customers left.',
         expect=lambda d: len(d) == 12 and (d['M0'] == 100).all()),
]
