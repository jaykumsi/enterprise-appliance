# Everyday Bazaar: full source system — instructor solutions

[Student questions](../questions/FULL_SYSTEM.md) · [Instructor index](README.md)

Every reference answer below was run against the full data (sql/full/), and the result shown is the real one: the row count and the first rows. Any answer with the same rows is correct; column names and row order only matter where the question asks for them.

## Beginner

### ECOMMERCE-FULL-B01: The category tree

*Reference data*

`Categories` is a tree: the eight departments have no parent, every product category points to its department. List each department with the number of child categories, ordered by department.

**Reference answer**

```sql
SELECT d.CategoryName AS Department, COUNT(c.CategoryID) AS Categories
FROM ecommerce.Categories d
LEFT JOIN ecommerce.Categories c ON c.ParentCategoryID = d.CategoryID
WHERE d.ParentCategoryID IS NULL
GROUP BY d.CategoryName
ORDER BY d.CategoryName;
```

**Result on the full data:** 8 rows; the first 5:

| Department | Categories |
|---|---|
| Beauty | 10 |
| Books | 10 |
| Electronics | 10 |
| Fashion | 10 |
| Grocery | 10 |

### ECOMMERCE-FULL-B02: Sellers per department

*Sellers*

Count the sellers per `Department` and show the first and last `SellerCode` of each. Order by department.

**Reference answer**

```sql
SELECT Department, COUNT(*) AS Sellers, MIN(SellerCode) AS FirstCode, MAX(SellerCode) AS LastCode
FROM ecommerce.Sellers
GROUP BY Department
ORDER BY Department;
```

**Result on the full data:** 8 rows; the first 5:

| Department | Sellers | FirstCode | LastCode |
|---|---|---|---|
| Beauty | 10 | SEL-0004 | SEL-0076 |
| Books | 10 | SEL-0007 | SEL-0079 |
| Electronics | 10 | SEL-0001 | SEL-0073 |
| Fashion | 10 | SEL-0003 | SEL-0075 |
| Grocery | 10 | SEL-0006 | SEL-0078 |

### ECOMMERCE-FULL-B03: Orders by status and channel

*Orders*

Count the orders and total `OrderTotal` per `OrderStatus` and sales channel. Show the channel as a name (A = Mobile app, B = Website, C = Voice assistant). Order by status and channel.

**Reference answer**

```sql
SELECT OrderStatus,
       CASE SalesChannel WHEN 'A' THEN 'Mobile app' WHEN 'B' THEN 'Website' ELSE 'Voice assistant' END AS Channel,
       COUNT(*) AS Orders, SUM(OrderTotal) AS Revenue
FROM ecommerce.Orders
GROUP BY OrderStatus, SalesChannel
ORDER BY OrderStatus, Channel;
```

**Result on the full data:** 9 rows; the first 5:

| OrderStatus | Channel | Orders | Revenue |
|---|---|---|---|
| Closed | Mobile app | 16936 | 1089558.74 |
| Closed | Voice assistant | 2353 | 153077.22 |
| Closed | Website | 9955 | 646010.49 |
| Open | Mobile app | 980 | 67147.16 |
| Open | Voice assistant | 126 | 8959.85 |

### ECOMMERCE-FULL-B04: Payment methods

*Payments*

Per `PaymentMethod`: the number of payments, the amount and the average payment (two decimals). Largest amount first.

**Reference answer**

```sql
SELECT PaymentMethod, COUNT(*) AS Payments, SUM(PaidAmount) AS Amount,
       CAST(AVG(PaidAmount) AS DECIMAL(12,2)) AS AvgPayment
FROM ecommerce.Payments
GROUP BY PaymentMethod
ORDER BY Amount DESC;
```

**Result on the full data:** 4 rows:

| PaymentMethod | Payments | Amount | AvgPayment |
|---|---|---|---|
| Card | 21917 | 1404645.15 | 64.09 |
| Wallet | 7219 | 452321.81 | 62.66 |
| COD | 1680 | 102385.71 | 60.94 |
| GiftCard | 1355 | 35968.44 | 26.54 |

### ECOMMERCE-FULL-B05: The coupon calendar

*Coupons*

List the coupons with `CouponCode`, `Description`, `DiscountPercent`, `StartDate`, `EndDate` and the number of days they run (both ends included). Order by start date.

**Reference answer**

```sql
SELECT CouponCode, Description, DiscountPercent, StartDate, EndDate,
       DATEDIFF(day, StartDate, EndDate) + 1 AS DaysValid
FROM ecommerce.Coupons
ORDER BY StartDate, CouponCode;
```

**Result on the full data:** 10 rows; the first 5:

| CouponCode | Description | DiscountPercent | StartDate | EndDate | DaysValid |
|---|---|---|---|---|---|
| NEWYEAR15 | New year sale | 15 | 2024-01-01 | 2024-01-07 | 7 |
| WELCOME10 | First order discount | 10 | 2024-01-01 | 2024-12-31 | 366 |
| LOVE10 | Valentine gifts | 10 | 2024-02-07 | 2024-02-14 | 8 |
| SPRING12 | Spring refresh | 12 | 2024-03-20 | 2024-04-03 | 15 |
| MOM15 | Mother's Day | 15 | 2024-05-05 | 2024-05-12 | 8 |

### ECOMMERCE-FULL-B06: Address types

*Addresses*

Count the addresses per `AddressType` and `IsPrimary`, and how many have a second address line (`Line2`).

**Reference answer**

```sql
SELECT AddressType, IsPrimary, COUNT(*) AS Addresses, COUNT(Line2) AS WithLine2
FROM ecommerce.CustomerAddresses
GROUP BY AddressType, IsPrimary
ORDER BY AddressType;
```

**Result on the full data:** 2 rows:

| AddressType | IsPrimary | Addresses | WithLine2 |
|---|---|---|---|
| Billing | False | 593 | 169 |
| Shipping | True | 2000 | 496 |

### ECOMMERCE-FULL-B07: Shipments by carrier

*Shipments*

Per `CarrierName` and `DeliveryMethod`: shipments, delivered and still in transit. Order by carrier and method.

**Reference answer**

```sql
SELECT CarrierName, DeliveryMethod, COUNT(*) AS Shipments,
       SUM(CASE WHEN ShipmentStatus = 'Delivered' THEN 1 ELSE 0 END) AS Delivered,
       SUM(CASE WHEN ShipmentStatus = 'InTransit' THEN 1 ELSE 0 END) AS InTransit
FROM ecommerce.Shipments
GROUP BY CarrierName, DeliveryMethod
ORDER BY CarrierName, DeliveryMethod;
```

**Result on the full data:** 9 rows; the first 5:

| CarrierName | DeliveryMethod | Shipments | Delivered | InTransit |
|---|---|---|---|---|
| Bazaar Logistics | Express | 1798 | 1745 | 53 |
| Bazaar Logistics | Locker | 514 | 495 | 19 |
| Bazaar Logistics | Standard | 7647 | 7437 | 210 |
| Harbor Parcel | Express | 1921 | 1866 | 55 |
| Harbor Parcel | Locker | 520 | 502 | 18 |

### ECOMMERCE-FULL-B08: Returns by reason

*Returns*

Per `ReturnReason`: return requests, how many were Refunded, Rejected and still Requested, and the total `RefundAmount`. Most requests first.

**Reference answer**

```sql
SELECT ReturnReason, COUNT(*) AS Requests,
       SUM(CASE WHEN ReturnStatus = 'Refunded' THEN 1 ELSE 0 END) AS Refunded,
       SUM(CASE WHEN ReturnStatus = 'Rejected' THEN 1 ELSE 0 END) AS Rejected,
       SUM(CASE WHEN ReturnStatus = 'Requested' THEN 1 ELSE 0 END) AS Pending,
       SUM(RefundAmount) AS Refunds
FROM ecommerce.Returns
GROUP BY ReturnReason
ORDER BY Requests DESC, ReturnReason;
```

**Result on the full data:** 5 rows:

| ReturnReason | Requests | Refunded | Rejected | Pending | Refunds |
|---|---|---|---|---|---|
| Not as described | 332 | 285 | 18 | 29 | 8888.80 |
| No longer needed | 318 | 272 | 19 | 27 | 8855.74 |
| Arrived late | 299 | 247 | 13 | 39 | 6940.25 |
| Wrong item | 293 | 258 | 14 | 21 | 7266.13 |
| Damaged | 261 | 221 | 14 | 26 | 7274.19 |

### ECOMMERCE-FULL-B09: Rating distribution

*Reviews*

Count the reviews per `Rating` and give each rating's share of all reviews in percent (one decimal).

**Reference answer**

```sql
SELECT Rating, COUNT(*) AS Reviews,
       CAST(100.0 * COUNT(*) / SUM(COUNT(*)) OVER () AS DECIMAL(5,1)) AS Pct
FROM ecommerce.ProductReviews
GROUP BY Rating
ORDER BY Rating;
```

**Result on the full data:** 5 rows:

| Rating | Reviews | Pct |
|---|---|---|
| 1 | 235 | 6.3 |
| 2 | 286 | 7.7 |
| 3 | 437 | 11.7 |
| 4 | 1059 | 28.5 |
| 5 | 1705 | 45.8 |

### ECOMMERCE-FULL-B10: Brands in the catalogue

*Catalogue*

Join `ProductListings` to `Products`: per `Brand`, the number of products, the number of colors and the average list `UnitPrice` (two decimals). The ten brands with the most products, then brand name.

**Reference answer**

```sql
SELECT l.Brand, COUNT(*) AS Products, COUNT(DISTINCT l.Color) AS Colors,
       CAST(AVG(p.UnitPrice) AS DECIMAL(12,2)) AS AvgPrice
FROM ecommerce.ProductListings l
JOIN ecommerce.Products p ON p.ProductID = l.ProductID
GROUP BY l.Brand
ORDER BY Products DESC, l.Brand
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY;
```

**Result on the full data:** 10 rows; the first 5:

| Brand | Products | Colors | AvgPrice |
|---|---|---|---|
| Granite Peak | 40 | 5 | 18.85 |
| Summit Ridge | 30 | 5 | 19.33 |
| Copper Trail | 25 | 5 | 30.38 |
| Maple Ridge | 25 | 5 | 29.57 |
| Willow Brook | 25 | 5 | 24.88 |

### ECOMMERCE-FULL-B11: Stock per seller

*Seller catalogue*

From `SellerProducts`: per seller, the products listed and the total `StockUnits`. The ten sellers with the most stock, with `SellerName` and `Department`.

**Reference answer**

```sql
SELECT s.SellerName, s.Department, COUNT(*) AS Products, SUM(sp.StockUnits) AS StockUnits
FROM ecommerce.SellerProducts sp
JOIN ecommerce.Sellers s ON s.SellerID = sp.SellerID
GROUP BY s.SellerName, s.Department
ORDER BY StockUnits DESC, s.SellerName
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY;
```

**Result on the full data:** 10 rows; the first 5:

| SellerName | Department | Products | StockUnits |
|---|---|---|---|
| Clearwater Traders | Grocery | 50 | 12432 |
| Willow Brook Outlet | Sports & Outdoors | 50 | 12273 |
| Elm Grove Shop | Sports & Outdoors | 50 | 11685 |
| Northstar Hub | Toys & Games | 50 | 11349 |
| Copper Trail Market | Books | 50 | 11336 |

### ECOMMERCE-FULL-B12: Monthly Closed revenue

*Orders*

Per month of `OrderDate` in 2024: the Closed orders and their revenue. Show the month as its first day.

**Reference answer**

```sql
SELECT DATEFROMPARTS(YEAR(OrderDate), MONTH(OrderDate), 1) AS Month, COUNT(*) AS Orders,
       SUM(OrderTotal) AS Revenue
FROM ecommerce.Orders
WHERE OrderStatus = 'Closed'
GROUP BY DATEFROMPARTS(YEAR(OrderDate), MONTH(OrderDate), 1)
ORDER BY Month;
```

**Result on the full data:** 12 rows; the first 5:

| Month | Orders | Revenue |
|---|---|---|
| 2024-01-01 | 2158 | 142748.74 |
| 2024-02-01 | 2093 | 138945.15 |
| 2024-03-01 | 2326 | 152029.11 |
| 2024-04-01 | 2191 | 138380.14 |
| 2024-05-01 | 2320 | 146988.22 |

### ECOMMERCE-FULL-B13: Payouts by department

*Seller payouts*

Join `SellerPayouts` to `Sellers`: per department, the commission rate, total `GrossSales`, `CommissionAmount` and `NetPayout`. Largest gross first.

**Reference answer**

```sql
SELECT s.Department, MAX(p.CommissionPercent) AS CommissionPercent, SUM(p.GrossSales) AS GrossSales,
       SUM(p.CommissionAmount) AS Commission, SUM(p.NetPayout) AS NetPayout
FROM ecommerce.SellerPayouts p
JOIN ecommerce.Sellers s ON s.SellerID = p.SellerID
GROUP BY s.Department
ORDER BY GrossSales DESC;
```

**Result on the full data:** 8 rows; the first 5:

| Department | CommissionPercent | GrossSales | Commission | NetPayout |
|---|---|---|---|---|
| Sports & Outdoors | 12 | 354473.83 | 42536.84 | 311936.99 |
| Electronics | 8 | 348405.43 | 27872.41 | 320533.02 |
| Toys & Games | 12 | 278983.77 | 33477.98 | 245505.79 |
| Fashion | 15 | 260819.81 | 39123.02 | 221696.79 |
| Home & Kitchen | 12 | 230173.84 | 27620.87 | 202552.97 |

### ECOMMERCE-FULL-B14: Status transitions

*Order workflow*

Count the rows of `OrderStatusHistory` per `FromStatus` → `ToStatus`. Show a NULL `FromStatus` as `(new)`.

**Reference answer**

```sql
SELECT ISNULL(FromStatus, '(new)') AS FromStatus, ToStatus, COUNT(*) AS Changes
FROM ecommerce.OrderStatusHistory
GROUP BY FromStatus, ToStatus
ORDER BY Changes DESC;
```

**Result on the full data:** 3 rows:

| FromStatus | ToStatus | Changes |
|---|---|---|
| (new) | Pending | 31973 |
| Pending | Open | 30897 |
| Open | Closed | 29244 |

### ECOMMERCE-FULL-B15: Order notes

*Orders*

Count the orders per `Note`, showing a missing note as `No note`, most common first.

**Reference answer**

```sql
SELECT ISNULL(Note, 'No note') AS Note, COUNT(*) AS Orders
FROM ecommerce.Orders
GROUP BY ISNULL(Note, 'No note')
ORDER BY Orders DESC;
```

**Result on the full data:** 5 rows:

| Note | Orders |
|---|---|
| Standard delivery | 12829 |
| No note | 9374 |
| Express delivery | 5840 |
| Gift order | 2267 |
| Locker pickup | 1663 |

## Intermediate

### ECOMMERCE-FULL-I01: Headers agree with their lines

*Data quality*

`OrderTotal` must equal the sum of `Quantity * UnitPrice` of the order's lines, and `ItemCount` the sum of `Quantity`. Return the number of orders checked and the number that break each rule.

**Reference answer**

```sql
WITH lines AS (
    SELECT OrderID, SUM(Quantity * UnitPrice) AS LineTotal, SUM(Quantity) AS Units
    FROM ecommerce.OrderItems
    GROUP BY OrderID
)
SELECT COUNT(*) AS Orders,
       SUM(CASE WHEN o.OrderTotal <> l.LineTotal THEN 1 ELSE 0 END) AS TotalMismatches,
       SUM(CASE WHEN o.ItemCount <> l.Units THEN 1 ELSE 0 END) AS ItemCountMismatches
FROM ecommerce.Orders o
JOIN lines l ON l.OrderID = o.OrderID;
```

**Result on the full data:** 1 row:

| Orders | TotalMismatches | ItemCountMismatches |
|---|---|---|
| 31973 | 0 | 0 |

### ECOMMERCE-FULL-I02: Split payments

*Payments*

An order can be split between a gift card and a card. For the orders with more than one payment: how many there are, their total value and the average share paid by gift card in percent (one decimal).

**Reference answer**

```sql
WITH split AS (
    SELECT OrderID, SUM(PaidAmount) AS Paid,
           SUM(CASE WHEN PaymentMethod = 'GiftCard' THEN PaidAmount ELSE 0 END) AS GiftCard
    FROM ecommerce.Payments
    GROUP BY OrderID
    HAVING COUNT(*) > 1
)
SELECT COUNT(*) AS Orders, SUM(Paid) AS Value,
       CAST(AVG(100.0 * GiftCard / Paid) AS DECIMAL(5,1)) AS AvgGiftCardPct
FROM split;
```

**Result on the full data:** 1 row:

| Orders | Value | AvgGiftCardPct |
|---|---|---|
| 1355 | 136281.40 | 33.6 |

### ECOMMERCE-FULL-I03: Unpaid orders

*Payments*

Per `OrderStatus`: the orders with **no** payment at all and their total value. Use `NOT EXISTS`.

**Reference answer**

```sql
SELECT o.OrderStatus, COUNT(*) AS UnpaidOrders, SUM(o.OrderTotal) AS Value
FROM ecommerce.Orders o
WHERE NOT EXISTS (SELECT 1 FROM ecommerce.Payments p WHERE p.OrderID = o.OrderID)
GROUP BY o.OrderStatus
ORDER BY o.OrderStatus;
```

**Result on the full data:** 2 rows:

| OrderStatus | UnpaidOrders | Value |
|---|---|---|
| Open | 81 | 5016.73 |
| Pending | 1076 | 68623.72 |

**Teaching note:** Closed orders are always paid; the Open ones here are cash-on-delivery orders still on their way.

### ECOMMERCE-FULL-I04: Top products with their category

*Products*

The ten products with the highest revenue on Closed orders, with `ProductName`, category name (through `ProductListings` and `Categories`), units sold and revenue.

**Reference answer**

```sql
SELECT p.ProductName, c.CategoryName, SUM(i.Quantity) AS Units, SUM(i.Quantity * i.UnitPrice) AS Revenue
FROM ecommerce.OrderItems i
JOIN ecommerce.Orders o ON o.OrderID = i.OrderID AND o.OrderStatus = 'Closed'
JOIN ecommerce.Products p ON p.ProductID = i.ProductID
JOIN ecommerce.ProductListings l ON l.ProductID = p.ProductID
JOIN ecommerce.Categories c ON c.CategoryID = l.CategoryID
GROUP BY p.ProductName, c.CategoryName
ORDER BY Revenue DESC
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY;
```

**Result on the full data:** 10 rows; the first 5:

| ProductName | CategoryName | Units | Revenue |
|---|---|---|---|
| Tent 2-Person - White | Tent 2-Person | 232 | 22722.68 |
| Tent 2-Person - Gray | Tent 2-Person | 198 | 21041.02 |
| Adjustable Dumbbells - White | Adjustable Dumbbells | 229 | 20031.71 |
| Tent 2-Person - Blue | Tent 2-Person | 195 | 18943.05 |
| Adjustable Dumbbells - Blue | Adjustable Dumbbells | 184 | 17798.36 |

### ECOMMERCE-FULL-I05: Deal discounts by department

*Products*

`OrderItems.UnitPrice` is the price charged; `Products.UnitPrice` is the list price. Per department: lines, lines sold below list price, and the average discount in percent on those lines (one decimal).

**Reference answer**

```sql
SELECT p.Department, COUNT(*) AS Lines,
       SUM(CASE WHEN i.UnitPrice < p.UnitPrice THEN 1 ELSE 0 END) AS DiscountedLines,
       CAST(AVG(CASE WHEN i.UnitPrice < p.UnitPrice THEN 100.0 * (p.UnitPrice - i.UnitPrice) / p.UnitPrice END)
            AS DECIMAL(5,1)) AS AvgDiscountPct
FROM ecommerce.OrderItems i
JOIN ecommerce.Products p ON p.ProductID = i.ProductID
GROUP BY p.Department
ORDER BY p.Department;
```

**Result on the full data:** 8 rows; the first 5:

| Department | Lines | DiscountedLines | AvgDiscountPct |
|---|---|---|---|
| Beauty | 6871 | 1484 | 12.5 |
| Books | 6690 | 1533 | 12.3 |
| Electronics | 7281 | 1688 | 12.7 |
| Fashion | 6678 | 1496 | 11.9 |
| Grocery | 7079 | 1598 | 12.4 |

### ECOMMERCE-FULL-I06: Customers who never ordered

*Customers*

List the customers with no order at all: `CustomerCode`, `CustomerName`, `Region` and their Shipping city.

**Reference answer**

```sql
SELECT c.CustomerCode, c.CustomerName, c.Region, a.City
FROM ecommerce.Customers c
JOIN ecommerce.CustomerAddresses a ON a.CustomerID = c.CustomerID AND a.AddressType = 'Shipping'
WHERE NOT EXISTS (SELECT 1 FROM ecommerce.Orders o WHERE o.CustomerID = c.CustomerID)
ORDER BY c.CustomerCode;
```

**Result on the full data:** 3 rows:

| CustomerCode | CustomerName | Region | City |
|---|---|---|---|
| EBC-000052 | Mason Morgan | South | Nashville |
| EBC-000074 | Wyatt Robinson | East | Baltimore |
| EBC-001973 | Mia Lewis | West | Seattle |

### ECOMMERCE-FULL-I07: Time to ship and time in transit

*Delivery*

Per `DeliveryMethod`, for delivered shipments: the average hours from `PlacedAt` to `ShippedAt` and from `ShippedAt` to `DeliveredAt` (one decimal), and the longest transit in hours.

**Reference answer**

```sql
SELECT s.DeliveryMethod, COUNT(*) AS Shipments,
       CAST(AVG(DATEDIFF(minute, o.PlacedAt, s.ShippedAt) / 60.0) AS DECIMAL(6,1)) AS HoursToShip,
       CAST(AVG(DATEDIFF(minute, s.ShippedAt, s.DeliveredAt) / 60.0) AS DECIMAL(6,1)) AS HoursInTransit,
       MAX(DATEDIFF(hour, s.ShippedAt, s.DeliveredAt)) AS LongestTransit
FROM ecommerce.Shipments s
JOIN ecommerce.Orders o ON o.OrderID = s.OrderID
WHERE s.ShipmentStatus = 'Delivered'
GROUP BY s.DeliveryMethod
ORDER BY HoursInTransit;
```

**Result on the full data:** 3 rows:

| DeliveryMethod | Shipments | HoursToShip | HoursInTransit | LongestTransit |
|---|---|---|---|---|
| Express | 5361 | 17 | 32.9 | 48 |
| Locker | 1513 | 17.1 | 77.7 | 120 |
| Standard | 22370 | 17 | 78 | 120 |

### ECOMMERCE-FULL-I08: Coupon performance

*Coupons*

Per coupon: redemptions, total `DiscountAmount`, and the average order value before the discount (two decimals). Remember `OrderTotal` is already after the discount. Most discount first.

**Reference answer**

```sql
SELECT c.CouponCode, COUNT(*) AS Redemptions, SUM(oc.DiscountAmount) AS Discount,
       CAST(AVG(o.OrderTotal + oc.DiscountAmount) AS DECIMAL(12,2)) AS AvgPreDiscountValue
FROM ecommerce.OrderCoupons oc
JOIN ecommerce.Coupons c ON c.CouponID = oc.CouponID
JOIN ecommerce.Orders o ON o.OrderID = oc.OrderID
GROUP BY c.CouponCode
ORDER BY Discount DESC;
```

**Result on the full data:** 10 rows; the first 5:

| CouponCode | Redemptions | Discount | AvgPreDiscountValue |
|---|---|---|---|
| HOLIDAY15 | 884 | 10863.08 | 81.92 |
| WELCOME10 | 792 | 5910.89 | 74.63 |
| BAZAAR20 | 329 | 3782.50 | 57.48 |
| SCHOOL10 | 439 | 3128.95 | 71.27 |
| BLACKFRI25 | 179 | 2795.95 | 62.48 |

### ECOMMERCE-FULL-I09: Ratings of returned items

*Reviews*

Compare the reviews of order lines that were returned (any return status) with those that were not: reviews and average rating (two decimals) in each group.

**Reference answer**

```sql
SELECT CASE WHEN r.ReturnID IS NULL THEN 'Kept' ELSE 'Returned' END AS Line, COUNT(*) AS Reviews,
       CAST(AVG(1.0 * v.Rating) AS DECIMAL(4,2)) AS AvgRating
FROM ecommerce.ProductReviews v
LEFT JOIN ecommerce.Returns r ON r.OrderItemID = v.OrderItemID
GROUP BY CASE WHEN r.ReturnID IS NULL THEN 'Kept' ELSE 'Returned' END
ORDER BY Line;
```

**Result on the full data:** 2 rows:

| Line | Reviews | AvgRating |
|---|---|---|
| Kept | 3622 | 4.07 |
| Returned | 100 | 1.46 |

**Teaching note:** AVG of an int column is an integer in SQL Server: AVG(1.0 * Rating) keeps the decimals.

### ECOMMERCE-FULL-I10: Sales by region

*Customers*

Per customer `Region`: customers who placed an order, orders, Closed revenue and the average Closed order value (two decimals).

**Reference answer**

```sql
SELECT c.Region, COUNT(DISTINCT o.CustomerID) AS Customers, COUNT(*) AS Orders,
       SUM(CASE WHEN o.OrderStatus = 'Closed' THEN o.OrderTotal ELSE 0 END) AS ClosedRevenue,
       CAST(AVG(CASE WHEN o.OrderStatus = 'Closed' THEN o.OrderTotal END) AS DECIMAL(12,2)) AS AvgOrder
FROM ecommerce.Orders o
JOIN ecommerce.Customers c ON c.CustomerID = o.CustomerID
GROUP BY c.Region
ORDER BY ClosedRevenue DESC;
```

**Result on the full data:** 4 rows:

| Region | Customers | Orders | ClosedRevenue | AvgOrder |
|---|---|---|---|---|
| South | 719 | 10131 | 596545.71 | 64.76 |
| West | 479 | 9443 | 556962.55 | 64.56 |
| North | 480 | 6730 | 397941.84 | 64.29 |
| East | 319 | 5669 | 337196.35 | 64.65 |

### ECOMMERCE-FULL-I11: Billing in another state

*Addresses*

Find the customers whose Billing address is in a different `State` from their Shipping address. Return how many customers have a Billing address and how many of them bill to another state.

**Reference answer**

```sql
SELECT COUNT(*) AS WithBilling,
       SUM(CASE WHEN b.State <> s.State THEN 1 ELSE 0 END) AS OtherState
FROM ecommerce.CustomerAddresses b
JOIN ecommerce.CustomerAddresses s ON s.CustomerID = b.CustomerID AND s.AddressType = 'Shipping'
WHERE b.AddressType = 'Billing';
```

**Result on the full data:** 1 row:

| WithBilling | OtherState |
|---|---|
| 593 | 567 |

### ECOMMERCE-FULL-I12: The Bazaar Days sale

*Calendar*

Show the daily orders from 13 to 20 July 2024, with revenue and the average discount against list price in percent (one decimal). The sale ran on 16 and 17 July.

**Reference answer**

```sql
SELECT o.OrderDate, COUNT(DISTINCT o.OrderID) AS Orders, SUM(i.Quantity * i.UnitPrice) AS Revenue,
       CAST(AVG(100.0 * (p.UnitPrice - i.UnitPrice) / p.UnitPrice) AS DECIMAL(5,1)) AS AvgDiscountPct
FROM ecommerce.Orders o
JOIN ecommerce.OrderItems i ON i.OrderID = o.OrderID
JOIN ecommerce.Products p ON p.ProductID = i.ProductID
WHERE o.OrderDate BETWEEN '2024-07-13' AND '2024-07-20'
GROUP BY o.OrderDate
ORDER BY o.OrderDate;
```

**Result on the full data:** 8 rows; the first 5:

| OrderDate | Orders | Revenue | AvgDiscountPct |
|---|---|---|---|
| 2024-07-13 | 88 | 5478.01 | 2 |
| 2024-07-14 | 97 | 6839.88 | 1.5 |
| 2024-07-15 | 72 | 4151.63 | 2 |
| 2024-07-16 | 284 | 13633.53 | 24.9 |
| 2024-07-17 | 256 | 12323.25 | 25 |

### ECOMMERCE-FULL-I13: Peak hours

*Calendar*

Which hours of the day (UTC, from `PlacedAt`) get the most orders? Return the five busiest hours with orders and their share in percent (one decimal).

**Reference answer**

```sql
SELECT DATEPART(hour, PlacedAt) AS HourUtc, COUNT(*) AS Orders,
       CAST(100.0 * COUNT(*) / SUM(COUNT(*)) OVER () AS DECIMAL(5,1)) AS Pct
FROM ecommerce.Orders
GROUP BY DATEPART(hour, PlacedAt)
ORDER BY Orders DESC
OFFSET 0 ROWS FETCH NEXT 5 ROWS ONLY;
```

**Result on the full data:** 5 rows:

| HourUtc | Orders | Pct |
|---|---|---|
| 20 | 2954 | 9.2 |
| 19 | 2872 | 9 |
| 21 | 2572 | 8 |
| 18 | 2221 | 6.9 |
| 12 | 1956 | 6.1 |

### ECOMMERCE-FULL-I14: Out of stock listings

*Seller catalogue*

List the seller listings with zero `StockUnits`: `SellerName`, `SellerSku`, `ProductName`, and the units of that product the seller sold on Closed orders. Most sold first.

**Reference answer**

```sql
SELECT s.SellerName, sp.SellerSku, p.ProductName,
       ISNULL((SELECT SUM(i.Quantity) FROM ecommerce.OrderItems i
               JOIN ecommerce.Orders o ON o.OrderID = i.OrderID
               WHERE o.SellerID = sp.SellerID AND i.ProductID = sp.ProductID AND o.OrderStatus = 'Closed'), 0) AS UnitsSold
FROM ecommerce.SellerProducts sp
JOIN ecommerce.Sellers s ON s.SellerID = sp.SellerID
JOIN ecommerce.Products p ON p.ProductID = sp.ProductID
WHERE sp.StockUnits = 0
ORDER BY UnitsSold DESC, sp.SellerSku;
```

**Result on the full data:** 11 rows; the first 5:

| SellerName | SellerSku | ProductName | UnitsSold |
|---|---|---|---|
| Blue Heron Outlet | S007-P0313 | Science Fiction Novel - Blue | 74 |
| Maple Ridge Market | S038-P0276 | Basmati Rice 5kg - Black | 23 |
| Pine Valley Depot | S041-P0035 | Wireless Mouse - Green | 12 |
| Juniper Hill Depot | S043-P0102 | Crew Neck T-Shirt - White | 12 |
| Sage Valley Store | S049-P0026 | HD Webcam - Black | 11 |

### ECOMMERCE-FULL-I15: Return rate by department

*Returns*

Per department, on Closed orders: units sold, units returned (any status) and the return rate in percent (two decimals). Highest rate first.

**Reference answer**

```sql
SELECT p.Department, SUM(i.Quantity) AS UnitsSold, ISNULL(SUM(r.ReturnQuantity), 0) AS UnitsReturned,
       CAST(100.0 * ISNULL(SUM(r.ReturnQuantity), 0) / SUM(i.Quantity) AS DECIMAL(5,2)) AS ReturnRatePct
FROM ecommerce.OrderItems i
JOIN ecommerce.Orders o ON o.OrderID = i.OrderID AND o.OrderStatus = 'Closed'
JOIN ecommerce.Products p ON p.ProductID = i.ProductID
LEFT JOIN ecommerce.Returns r ON r.OrderItemID = i.OrderItemID
GROUP BY p.Department
ORDER BY ReturnRatePct DESC;
```

**Result on the full data:** 8 rows; the first 5:

| Department | UnitsSold | UnitsReturned | ReturnRatePct |
|---|---|---|---|
| Beauty | 8831 | 230 | 2.60 |
| Toys & Games | 10678 | 277 | 2.59 |
| Sports & Outdoors | 10050 | 259 | 2.58 |
| Books | 8632 | 206 | 2.39 |
| Grocery | 9180 | 215 | 2.34 |

## Advanced

### ECOMMERCE-FULL-A01: Payouts against orders

*Reconciliation*

Recompute every seller payout from the orders: gross = the seller's Closed `OrderTotal` in the payout month (by `OrderDate`), commission = gross × `CommissionPercent` / 100 rounded to cents, net = gross − commission. Return the payouts checked and the number whose gross, commission or net differ.

**Reference answer**

```sql
WITH gross AS (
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
LEFT JOIN gross g ON g.SellerID = p.SellerID AND g.Month = p.PayoutMonth;
```

**Result on the full data:** 1 row:

| Payouts | GrossDiff | CommissionDiff | NetDiff |
|---|---|---|---|
| 960 | 0 | 0 | 0 |

**Teaching note:** Keep the arithmetic in DECIMAL. Seller 75 in January has gross 905.50 at 15%: exactly 135.825, stored as 135.83. An engine that divides in floating point gets 135.82499... and rounds to 135.82, a false mismatch.

### ECOMMERCE-FULL-A02: Days between orders

*Customer behaviour*

With `LAG`, find the days between each customer's consecutive orders (by `PlacedAt`). Put the gaps in buckets `same day`, `1-7`, `8-30`, `31-90`, `90+` and return the count and share (one decimal) per bucket, in that order.

**Reference answer**

```sql
WITH gaps AS (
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
ORDER BY k;
```

**Result on the full data:** 5 rows:

| Gap | Gaps | Pct |
|---|---|---|
| same day | 4245 | 14.2 |
| 1-7 | 12085 | 40.3 |
| 8-30 | 8082 | 27 |
| 31-90 | 4351 | 14.5 |
| 90+ | 1213 | 4 |

### ECOMMERCE-FULL-A03: Second order within 90 days

*Customer behaviour*

Group customers by the month of their first order. Per cohort month: the customers and the share (one decimal) who placed another order within 90 days of the first one.

**Reference answer**

```sql
WITH first AS (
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
ORDER BY Cohort;
```

**Result on the full data:** 12 rows; the first 5:

| Cohort | Customers | RepeatPct |
|---|---|---|
| 2024-01-01 | 973 | 87.7 |
| 2024-02-01 | 408 | 81.6 |
| 2024-03-01 | 263 | 78.3 |
| 2024-04-01 | 129 | 69.8 |
| 2024-05-01 | 86 | 80.2 |

**Teaching note:** Late cohorts have less than 90 days left in the data, so their rate is understated (right censoring).

### ECOMMERCE-FULL-A04: Running revenue and month-over-month growth

*Trends*

Per month: Closed revenue, the running total for the year, and the growth against the previous month in percent (one decimal; NULL for January).

**Reference answer**

```sql
WITH m AS (
    SELECT DATEFROMPARTS(YEAR(OrderDate), MONTH(OrderDate), 1) AS Month, SUM(OrderTotal) AS Revenue
    FROM ecommerce.Orders
    WHERE OrderStatus = 'Closed'
    GROUP BY DATEFROMPARTS(YEAR(OrderDate), MONTH(OrderDate), 1)
)
SELECT Month, Revenue, SUM(Revenue) OVER (ORDER BY Month ROWS UNBOUNDED PRECEDING) AS RunningRevenue,
       CAST(100.0 * (Revenue - LAG(Revenue) OVER (ORDER BY Month)) / LAG(Revenue) OVER (ORDER BY Month)
            AS DECIMAL(6,1)) AS GrowthPct
FROM m
ORDER BY Month;
```

**Result on the full data:** 12 rows; the first 5:

| Month | Revenue | RunningRevenue | GrowthPct |
|---|---|---|---|
| 2024-01-01 | 142748.74 | 142748.74 | NULL |
| 2024-02-01 | 138945.15 | 281693.89 | -2.7 |
| 2024-03-01 | 152029.11 | 433723 | 9.4 |
| 2024-04-01 | 138380.14 | 572103.14 | -9 |
| 2024-05-01 | 146988.22 | 719091.36 | 6.2 |

### ECOMMERCE-FULL-A05: Top two sellers per department

*Sellers*

Rank the sellers inside their department by Closed revenue with `DENSE_RANK` and return the top two of each department with their revenue and share of the department (one decimal).

**Reference answer**

```sql
WITH s AS (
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
ORDER BY Department, Rnk;
```

**Result on the full data:** 16 rows; the first 5:

| Department | Rnk | SellerName | Revenue | SharePct |
|---|---|---|---|---|
| Beauty | 1 | Summit Ridge Outlet | 49234.94 | 29.7 |
| Beauty | 2 | Clearwater Direct | 26905.49 | 16.2 |
| Books | 1 | Blue Heron Outlet | 41706.83 | 30.3 |
| Books | 2 | Stonebridge Direct | 23759.34 | 17.3 |
| Electronics | 1 | Cedar Grove Outlet | 109569.57 | 31.4 |

### ECOMMERCE-FULL-A06: Category paths with a recursive CTE

*Category tree*

Walk the category tree with a recursive CTE to build each category's path (`Electronics > Wireless Earbuds`). Return the ten categories with the most Closed revenue, with their path and revenue.

**Reference answer**

```sql
WITH tree AS (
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
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY;
```

**Result on the full data:** 10 rows; the first 5:

| Path | Revenue |
|---|---|
| Sports & Outdoors > Tent 2-Person | 95786.96 |
| Sports & Outdoors > Adjustable Dumbbells | 87926.22 |
| Electronics > Mechanical Keyboard | 72017.94 |
| Fashion > Running Sneakers | 54794.67 |
| Electronics > Wireless Earbuds | 53260.04 |

### ECOMMERCE-FULL-A07: Time in each status

*Order workflow*

Pivot `OrderStatusHistory` to one row per order with the time it became Pending, Open and Closed. Per sales channel: the average hours Pending → Open and Open → Closed (one decimal), on Closed orders.

**Reference answer**

```sql
WITH h AS (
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
ORDER BY o.SalesChannel;
```

**Result on the full data:** 3 rows:

| SalesChannel | Orders | HoursPending | HoursOpen |
|---|---|---|---|
| A | 16936 | 43.5 | 43.3 |
| B | 9955 | 43.2 | 43.4 |
| C | 2353 | 44 | 42.8 |

### ECOMMERCE-FULL-A08: Late deliveries and late-arrival returns

*Delivery*

The delivery promise is 48 hours from shipping for Express and 96 hours for Standard and Locker. Per carrier: delivered shipments, the late ones and the late share (one decimal), and the number of `Arrived late` returns on late and on on-time shipments.

**Reference answer**

```sql
WITH s AS (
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
ORDER BY LatePct DESC;
```

**Result on the full data:** 3 rows:

| CarrierName | Delivered | Late | LatePct | LateReturnsOnLate | LateReturnsOnTime |
|---|---|---|---|---|---|
| Harbor Parcel | 9839 | 2268 | 23.1 | 31 | 79 |
| Summit Courier | 9728 | 2245 | 23.1 | 17 | 67 |
| Bazaar Logistics | 9677 | 2207 | 22.8 | 25 | 80 |

### ECOMMERCE-FULL-A09: Coupon rule audit

*Coupons*

Audit the redemptions: (1) the order date is inside the coupon's `StartDate`–`EndDate`; (2) WELCOME10 is only used on the customer's first order; (3) `DiscountAmount` = `DiscountPercent` % of the pre-discount value, rounded to cents. Return the redemptions checked and the breaks of each rule.

**Reference answer**

```sql
WITH first AS (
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
JOIN first f ON f.CustomerID = o.CustomerID;
```

**Result on the full data:** 1 row:

| Redemptions | OutsideWindow | WelcomeNotFirst | WrongAmount |
|---|---|---|---|
| 3583 | 0 | 0 | 0 |

### ECOMMERCE-FULL-A10: Products bought together

*Basket analysis*

Find the pairs of products that appear in the same order most often. Self-join `OrderItems` (keep each pair once with `a.ProductID < b.ProductID`) and return the ten most frequent pairs with both product names and the number of orders.

**Reference answer**

```sql
SELECT pa.ProductName AS ProductA, pb.ProductName AS ProductB, COUNT(*) AS Orders
FROM ecommerce.OrderItems a
JOIN ecommerce.OrderItems b ON b.OrderID = a.OrderID AND a.ProductID < b.ProductID
JOIN ecommerce.Products pa ON pa.ProductID = a.ProductID
JOIN ecommerce.Products pb ON pb.ProductID = b.ProductID
GROUP BY pa.ProductName, pb.ProductName
ORDER BY Orders DESC, ProductA, ProductB
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY;
```

**Result on the full data:** 10 rows; the first 5:

| ProductA | ProductB | Orders |
|---|---|---|
| Plush Bear 30cm - Green | Kids Scooter - Blue | 15 |
| Jigsaw Puzzle 1000pc - Black | Kids Scooter - Black | 14 |
| USB-C Charger 65W - Blue | Wireless Mouse - White | 14 |
| Yoga Mat 6mm - Blue | Cycling Gloves - Gray | 14 |
| Building Blocks 500pc - Gray | Science Kit - Black | 13 |

### ECOMMERCE-FULL-A11: RFM segments

*Customer behaviour*

As of 2025-01-01, segment the customers who ordered: `Champion` (10+ Closed orders and last order within 30 days), `Loyal` (10+ Closed orders), `At risk` (last order more than 90 days ago), `Regular` (everyone else). Per segment: customers, average orders and average Closed spend (two decimals).

**Reference answer**

```sql
WITH c AS (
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
ORDER BY AvgSpend DESC;
```

**Result on the full data:** 4 rows:

| Segment | Customers | AvgOrders | AvgSpend |
|---|---|---|---|
| Champion | 653 | 32.60 | 2113.59 |
| Loyal | 92 | 12.14 | 739.59 |
| Regular | 1069 | 5.72 | 369.02 |
| At risk | 183 | 3.97 | 251.07 |

**Teaching note:** The order of the CASE branches is the segmentation rule: the first true branch wins.

### ECOMMERCE-FULL-A12: Shipments go to the right address

*Data quality*

Every shipment must go to a Shipping address of the order's own customer. Return the shipments checked, those whose address belongs to another customer and those sent to a non-Shipping address.

**Reference answer**

```sql
SELECT COUNT(*) AS Shipments,
       SUM(CASE WHEN a.CustomerID <> o.CustomerID THEN 1 ELSE 0 END) AS OtherCustomer,
       SUM(CASE WHEN a.AddressType <> 'Shipping' THEN 1 ELSE 0 END) AS NotShipping
FROM ecommerce.Shipments s
JOIN ecommerce.Orders o ON o.OrderID = s.OrderID
JOIN ecommerce.CustomerAddresses a ON a.AddressID = s.AddressID;
```

**Result on the full data:** 1 row:

| Shipments | OtherCustomer | NotShipping |
|---|---|---|
| 30082 | 0 | 0 |

### ECOMMERCE-FULL-A13: Orders flagged for fraud review

*Risk*

`BackupNote` = `Flagged for fraud review` marks orders sent to the fraud team. Per sales channel: the flagged orders, their share of the channel's orders (two decimals), their value, and how many of them have a return request.

**Reference answer**

```sql
SELECT o.SalesChannel, COUNT(*) AS Orders,
       SUM(CASE WHEN o.BackupNote = 'Flagged for fraud review' THEN 1 ELSE 0 END) AS Flagged,
       CAST(100.0 * SUM(CASE WHEN o.BackupNote = 'Flagged for fraud review' THEN 1 ELSE 0 END) / COUNT(*)
            AS DECIMAL(5,2)) AS FlaggedPct,
       SUM(CASE WHEN o.BackupNote = 'Flagged for fraud review' THEN o.OrderTotal ELSE 0 END) AS FlaggedValue,
       SUM(CASE WHEN o.BackupNote = 'Flagged for fraud review'
                 AND EXISTS (SELECT 1 FROM ecommerce.OrderItems i JOIN ecommerce.Returns r ON r.OrderItemID = i.OrderItemID
                             WHERE i.OrderID = o.OrderID) THEN 1 ELSE 0 END) AS FlaggedWithReturn
FROM ecommerce.Orders o
GROUP BY o.SalesChannel
ORDER BY o.SalesChannel;
```

**Result on the full data:** 3 rows:

| SalesChannel | Orders | Flagged | FlaggedPct | FlaggedValue | FlaggedWithReturn |
|---|---|---|---|---|---|
| A | 18541 | 185 | 1 | 12193.94 | 7 |
| B | 10873 | 124 | 1.14 | 7065.81 | 3 |
| C | 2559 | 20 | 0.78 | 649.14 | 0 |

### ECOMMERCE-FULL-A14: Refunds against sales per seller

*Sellers*

Per seller: Closed revenue, refunds paid (Refunded returns on its order lines) and refunds as a percent of revenue (two decimals). The ten sellers with the highest refund percent.

**Reference answer**

```sql
WITH rev AS (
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
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY;
```

**Result on the full data:** 10 rows; the first 5:

| SellerName | Department | Revenue | Refunds | RefundPct |
|---|---|---|---|---|
| Clearwater Traders | Grocery | 5196.32 | 200.05 | 3.85 |
| Silver Birch Traders | Toys & Games | 14433.53 | 543.39 | 3.76 |
| Aspen Crest Shop | Toys & Games | 12067.42 | 448.94 | 3.72 |
| Maple Ridge Traders | Books | 6946.81 | 241.84 | 3.48 |
| Lakeview Depot | Sports & Outdoors | 22369.45 | 749.77 | 3.35 |

**Teaching note:** Aggregate refunds and revenue in separate CTEs: joining Returns into the order rows first would repeat each OrderTotal once per returned line.

### ECOMMERCE-FULL-A15: Weakest categories by rating

*Reviews*

Per product category (through `ProductListings`): reviews and average rating (two decimals). Only categories with at least 30 reviews; the ten lowest averages, with the department.

**Reference answer**

```sql
SELECT c.CategoryName, c.Department, COUNT(*) AS Reviews, CAST(AVG(1.0 * v.Rating) AS DECIMAL(4,2)) AS AvgRating
FROM ecommerce.ProductReviews v
JOIN ecommerce.ProductListings l ON l.ProductID = v.ProductID
JOIN ecommerce.Categories c ON c.CategoryID = l.CategoryID
GROUP BY c.CategoryName, c.Department
HAVING COUNT(*) >= 30
ORDER BY AvgRating, c.CategoryName
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY;
```

**Result on the full data:** 10 rows; the first 5:

| CategoryName | Department | Reviews | AvgRating |
|---|---|---|---|
| Wireless Earbuds | Electronics | 41 | 3.59 |
| Basmati Rice 5kg | Grocery | 52 | 3.63 |
| Rain Jacket | Fashion | 38 | 3.71 |
| French Press 1L | Home & Kitchen | 46 | 3.72 |
| Yoga Mat 6mm | Sports & Outdoors | 50 | 3.74 |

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

**Reference answer**

```sql
CREATE VIEW ecommerce.vw_OrderFacts AS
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
LEFT JOIN rv ON rv.OrderID = o.OrderID;
GO
SELECT Department, COUNT(*) AS Orders,
       SUM(CASE WHEN OrderStatus = 'Closed' THEN OrderTotal ELSE 0 END) AS ClosedRevenue,
       SUM(Discount) AS Discount, SUM(Refunds) AS Refunds, CAST(AVG(Rating) AS DECIMAL(4,2)) AS AvgRating,
       (SELECT COUNT(*) FROM ecommerce.vw_OrderFacts) AS ViewRows,
       (SELECT SUM(Paid) FROM ecommerce.vw_OrderFacts) - (SELECT SUM(PaidAmount) FROM ecommerce.Payments) AS PaidCheck
FROM ecommerce.vw_OrderFacts
GROUP BY Department
ORDER BY ClosedRevenue DESC;
```

**Result on the full data:** 8 rows; the first 5:

| Department | Orders | ClosedRevenue | Discount | Refunds | AvgRating | ViewRows | PaidCheck |
|---|---|---|---|---|---|---|---|
| Sports & Outdoors | 4322 | 354473.83 | 6414.60 | 7870.54 | 4.07 | 31973 | 0 |
| Electronics | 4100 | 348405.43 | 7612.63 | 6824.40 | 3.94 | 31973 | 0 |
| Toys & Games | 4668 | 278983.77 | 5874.81 | 6609.35 | 4.02 | 31973 | 0 |
| Fashion | 3706 | 260819.81 | 4016.31 | 5008.87 | 3.93 | 31973 | 0 |
| Home & Kitchen | 3811 | 230173.84 | 3901.35 | 4433.86 | 3.92 | 31973 | 0 |

**Teaching note:** ViewRows and PaidCheck are the acceptance checks folded into the result: 31,973 and 0.

### ECOMMERCE-FULL-E02: A seller scorecard

*Sellers*

Build one row per seller with: `Orders`, `ClosedRevenue`, `OnTimePct` (delivered shipments inside the
promise: 48 hours Express, 96 hours otherwise, one decimal), `ReturnRatePct` (returned units / units sold on Closed
orders, two decimals), `AvgRating` (two decimals), `NetPayout` (sum from `SellerPayouts`), `Listings` and
`OutOfStock` (listings with zero stock). Rank the sellers with a score = `OnTimePct` − 10 × `ReturnRatePct` +
10 × `AvgRating` and return the ten best, best first.

Acceptance checks: 10 rows; the first is SellerName = Summit Ridge Hub, Department = Books, Orders = 156, ClosedRevenue = 5583.67, OnTimePct = 78.6, ReturnRatePct = 0.85, AvgRating = 3.81, NetPayout = 4746.11, Listings = 50, OutOfStock = 0, Score = 108.14.

**Reference answer**

```sql
WITH o AS (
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
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY;
```

**Result on the full data:** 10 rows; the first 5:

| SellerName | Department | Orders | ClosedRevenue | OnTimePct | ReturnRatePct | AvgRating | NetPayout | Listings | OutOfStock | Score |
|---|---|---|---|---|---|---|---|---|---|---|
| Summit Ridge Hub | Books | 156 | 5583.67 | 78.6 | 0.85 | 3.81 | 4746.11 | 50 | 0 | 108.14 |
| Sage Valley Hub | Home & Kitchen | 145 | 8776.98 | 79.9 | 1.43 | 4.23 | 7723.75 | 50 | 0 | 107.83 |
| Stonebridge Shop | Electronics | 166 | 13915.85 | 83.7 | 1.62 | 3.91 | 12802.58 | 50 | 0 | 106.57 |
| Aspen Crest Depot | Beauty | 235 | 10118.19 | 81.2 | 1.70 | 4.04 | 8904.01 | 50 | 1 | 104.58 |
| Granite Peak Traders | Fashion | 177 | 10902 | 82.5 | 1.85 | 4 | 9266.70 | 50 | 0 | 104.03 |

### ECOMMERCE-FULL-E03: Month-end cash bridge

*Finance*

Finance wants one row per month (from the first to the last month that has any of these events) with:
`ClosedSales` (Closed `OrderTotal` by `OrderDate`), `CouponDiscount` (by order date, all statuses), `CashIn`
(payments by `PaidAt` month), `Refunds` (Refunded returns by `RequestedAt` month), `Commission` (from `SellerPayouts`
by `PayoutMonth`) and `PaidToSellers` (`NetPayout` by `PaidDate` month). Missing values are 0. Each measure has its
own date: aggregate each one by its month separately and join on a list of months.

Acceptance checks: 13 rows; the first is Month = 2024-01-01, ClosedSales = 142748.74, CouponDiscount = 4110.42, CashIn = 145301.20, Refunds = 1410.43, Commission = 16904.62, PaidToSellers = 0.

**Reference answer**

```sql
WITH sales AS (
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
ORDER BY m.M;
```

**Result on the full data:** 13 rows; the first 5:

| Month | ClosedSales | CouponDiscount | CashIn | Refunds | Commission | PaidToSellers |
|---|---|---|---|---|---|---|
| 2024-01-01 | 142748.74 | 4110.42 | 145301.20 | 1410.43 | 16904.62 | 0 |
| 2024-02-01 | 138945.15 | 2295.74 | 141618.84 | 2791.02 | 16416.42 | 125844.12 |
| 2024-03-01 | 152029.11 | 2849.19 | 156864.58 | 2734.53 | 17866.97 | 122528.73 |
| 2024-04-01 | 138380.14 | 804.30 | 141398.56 | 2414.29 | 16539.68 | 134162.14 |
| 2024-05-01 | 146988.22 | 1964.06 | 150162.09 | 3528.85 | 17424.41 | 121840.46 |

**Teaching note:** The months run past December: cash-on-delivery orders placed in late December are paid in January and December payouts are paid on 15 January 2025.

### ECOMMERCE-FULL-E04: A customer 360 view

*Reporting layer*

Create the view `ecommerce.vw_Customer360` with **one row per customer** (including customers who never
ordered): `CustomerID`, `CustomerName`, `Region`, `HomeState` (Shipping address), `HasBilling` (1/0), `Orders`,
`ClosedSpend`, `FirstOrder`, `LastOrder` (dates), `CouponsUsed`, `ReturnRequests`, `RefundsReceived`, `Reviews` and
`AvgRatingGiven` (two decimals). Then query it: per `Region`, customers, customers with no order, total Closed spend
and the average number of orders per customer who ordered (two decimals).

Acceptance checks: the view has exactly 2,000 rows; the query returns 4 rows, and the first one is: Region = South, Customers = 720, NeverOrdered = 1, ClosedSpend = 596545.71, AvgOrders = 14.09, ViewRows = 2000.

**Reference answer**

```sql
CREATE VIEW ecommerce.vw_Customer360 AS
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
LEFT JOIN rv ON rv.CustomerID = c.CustomerID;
GO
SELECT Region, COUNT(*) AS Customers, SUM(CASE WHEN Orders = 0 THEN 1 ELSE 0 END) AS NeverOrdered,
       SUM(ClosedSpend) AS ClosedSpend,
       CAST(AVG(CASE WHEN Orders > 0 THEN 1.0 * Orders END) AS DECIMAL(8,2)) AS AvgOrders,
       (SELECT COUNT(*) FROM ecommerce.vw_Customer360) AS ViewRows
FROM ecommerce.vw_Customer360
GROUP BY Region
ORDER BY ClosedSpend DESC;
```

**Result on the full data:** 4 rows:

| Region | Customers | NeverOrdered | ClosedSpend | AvgOrders | ViewRows |
|---|---|---|---|---|---|
| South | 720 | 1 | 596545.71 | 14.09 | 2000 |
| West | 480 | 1 | 556962.55 | 19.71 | 2000 |
| North | 480 | 0 | 397941.84 | 14.02 | 2000 |
| East | 320 | 1 | 337196.35 | 17.77 | 2000 |

### ECOMMERCE-FULL-E05: A cohort retention matrix

*Customer behaviour*

Build the classic retention matrix. A customer's cohort is the month of their first order. For each cohort
return the cohort size and, for months 0 to 5 after the cohort month, the percent of the cohort (one decimal) who
placed at least one order in that month (`M0` is always 100). Use `DATEDIFF(month, ...)` for the month offset and
count each customer once per month.

Acceptance checks: 12 rows; the first is Cohort = 2024-01-01, Customers = 973, M0 = 100, M1 = 56.8, M2 = 61.7, M3 = 58.6, M4 = 60.7, M5 = 60.

**Reference answer**

```sql
WITH first AS (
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
ORDER BY s.Cohort;
```

**Result on the full data:** 12 rows; the first 5:

| Cohort | Customers | M0 | M1 | M2 | M3 | M4 | M5 |
|---|---|---|---|---|---|---|---|
| 2024-01-01 | 973 | 100 | 56.8 | 61.7 | 58.6 | 60.7 | 60 |
| 2024-02-01 | 408 | 100 | 49.3 | 42.4 | 47.5 | 49.3 | 51.5 |
| 2024-03-01 | 263 | 100 | 39.5 | 38.8 | 43.7 | 49.8 | 44.5 |
| 2024-04-01 | 129 | 100 | 38 | 40.3 | 43.4 | 34.9 | 41.9 |
| 2024-05-01 | 86 | 100 | 34.9 | 44.2 | 38.4 | 36 | 41.9 |

**Teaching note:** Cohorts from August on cannot have all six months yet: their later columns are 0 because the months have not happened, not because customers left.
