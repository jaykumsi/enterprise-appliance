"""Novacrest Pharmaceuticals: SQL questions on the full source system (all 17 tables). Built by full_sql_bank.py."""
B, I, A, E = 'Beginner', 'Intermediate', 'Advanced', 'Expert'

COMPANY = 'Novacrest Pharmaceuticals'
INTRO = ('These questions use the whole Novacrest source system, not only the five course tables: active '
         'ingredients and product formulations, product details and shelf life, warehouse staff, quality-control '
         'tests, QA batch releases and recalls, customers with their sales orders and order lines, weekly warehouse '
         'temperature logs and the batch status history. They are the questions a pharmaceutical quality and supply '
         'team answers every week: is every released batch fully tested, what is quarantined, how much stock is '
         'short-dated, were orders picked first-expired-first-out, which warehouses had temperature excursions. Read '
         'the [full data dictionary](../../lakehouse/README.md) first. Rules the answers rely on: `BatchType` A = '
         'scheduled run, B = contract run, C = small run; `BatchCost` = `PackCount` × the product\'s '
         '`StandardCost`; Closed batches passed all four QC tests and have a QA release signed by a QA Manager; '
         '`ExpiryDate` = `ManufactureDate` + the product\'s `ShelfLifeMonths`, with the day capped at the 28th; only '
         'released batches hold inventory (snapshot of 2025-01-10); recalled stock is quarantined and never picked; '
         'sales orders run from 11 January to 31 March 2025; `IsExcursion` means the temperature was outside 15–25 °C.')

QUESTIONS = [
    # ------------------------------------------------------------------ Beginner
    dict(level=B, sub='Suppliers', title='Suppliers per region',
         q='Count the suppliers per `Region`, largest first.',
         sql='''SELECT Region, COUNT(*) AS Suppliers
FROM pharma.Suppliers
GROUP BY Region
ORDER BY Suppliers DESC, Region''',
         expect=lambda d: len(d) == 4),
    dict(level=B, sub='Warehouses', title='Warehouse capacity',
         q='Return the number of warehouses, their total `Capacity` and the smallest, largest and average capacity '
           '(no decimals).',
         sql='''SELECT COUNT(*) AS Warehouses, SUM(Capacity) AS TotalCapacity, MIN(Capacity) AS Smallest,
       MAX(Capacity) AS Largest, AVG(Capacity) AS Average
FROM pharma.Warehouses''',
         expect=lambda d: len(d) == 1),
    dict(level=B, sub='Batches', title='Batches by status and type',
         q='Per `Status` and `BatchType` (A = Scheduled, B = Contract, C = Small): batches, packs and cost.',
         sql='''SELECT Status, CASE BatchType WHEN 'A' THEN 'Scheduled' WHEN 'B' THEN 'Contract' ELSE 'Small' END AS RunType,
       COUNT(*) AS Batches, SUM(PackCount) AS Packs, SUM(BatchCost) AS Cost
FROM pharma.Batches
GROUP BY Status, BatchType
ORDER BY Status, RunType''',
         note='No small run (C) was made in 2024.'),
    dict(level=B, sub='Ingredients', title='Therapeutic classes',
         q='Per `TherapeuticClass` in `ActiveIngredients`: ingredients and whether they need a prescription. Order by '
           'class.',
         sql='''SELECT TherapeuticClass, COUNT(*) AS Ingredients,
       CASE WHEN MAX(CAST(RequiresPrescription AS INT)) = 1 THEN 'Rx' ELSE 'OTC' END AS Supply
FROM pharma.ActiveIngredients
GROUP BY TherapeuticClass
ORDER BY TherapeuticClass''',
         expect=lambda d: len(d) == 10),
    dict(level=B, sub='Formulations', title='Strengths per ingredient',
         q='Join `ProductFormulations` to `ActiveIngredients`: per ingredient, the number of products and the '
           'strengths offered (`STRING_AGG` of `StrengthValue` and `StrengthUnit`, smallest first). Ingredients with '
           'more than one product.',
         sql='''SELECT ai.IngredientName, COUNT(*) AS Products,
       STRING_AGG(CONCAT(CAST(CAST(f.StrengthValue AS DECIMAL(10,1)) AS VARCHAR(20)), ' ', f.StrengthUnit), ', ')
           WITHIN GROUP (ORDER BY f.StrengthValue) AS Strengths
FROM pharma.ProductFormulations f
JOIN pharma.ActiveIngredients ai ON ai.IngredientID = f.IngredientID
GROUP BY ai.IngredientName
HAVING COUNT(*) > 1
ORDER BY Products DESC, ai.IngredientName'''),
    dict(level=B, sub='Products', title='Shelf life',
         q='Count the products per `ShelfLifeMonths` in `ProductDetails`, with their average `StandardCost` (two '
           'decimals).',
         sql='''SELECT d.ShelfLifeMonths, COUNT(*) AS Products, CAST(AVG(p.StandardCost) AS DECIMAL(10,2)) AS AvgCost
FROM pharma.ProductDetails d
JOIN pharma.Products p ON p.ProductID = d.ProductID
GROUP BY d.ShelfLifeMonths
ORDER BY d.ShelfLifeMonths''',
         expect=lambda d: len(d) == 2),
    dict(level=B, sub='Staff', title='Staff by job title',
         q='Count the employees per `JobTitle` and `EmploymentStatus`.',
         sql='''SELECT JobTitle, EmploymentStatus, COUNT(*) AS Employees
FROM pharma.Employees
GROUP BY JobTitle, EmploymentStatus
ORDER BY JobTitle, EmploymentStatus'''),
    dict(level=B, sub='Quality', title='QC tests by type',
         q='Per `TestType`: tests, passes, failures, the unit and the specification limits.',
         sql='''SELECT TestType, COUNT(*) AS Tests, SUM(CASE WHEN TestResult = 'Pass' THEN 1 ELSE 0 END) AS Passed,
       SUM(CASE WHEN TestResult = 'Fail' THEN 1 ELSE 0 END) AS Failed, MAX(Unit) AS Unit,
       MIN(LowerLimit) AS LowerLimit, MAX(UpperLimit) AS UpperLimit
FROM pharma.QualityTests
GROUP BY TestType
ORDER BY TestType''',
         expect=lambda d: len(d) == 4),
    dict(level=B, sub='Recalls', title='The recall register',
         q='List the recalls with the `BatchCode`, product name, `RecallDate`, `RecallClass`, `Reason` and '
           '`RecallStatus`, oldest first.',
         sql='''SELECT b.BatchCode, p.ProductName, r.RecallDate, r.RecallClass, r.Reason, r.RecallStatus
FROM pharma.Recalls r
JOIN pharma.Batches b ON b.BatchID = r.BatchID
JOIN pharma.Products p ON p.ProductID = b.ProductID
ORDER BY r.RecallDate''',
         expect=lambda d: len(d) == 4),
    dict(level=B, sub='Customers', title='Customers by type',
         q='Count the customers per `CustomerType` and the number of states they are in.',
         sql='''SELECT CustomerType, COUNT(*) AS Customers, COUNT(DISTINCT State) AS States
FROM pharma.Customers
GROUP BY CustomerType
ORDER BY CustomerType''',
         expect=lambda d: len(d) == 4),
    dict(level=B, sub='Sales', title='Orders per month and status',
         q='Count the sales orders per month of `OrderDate` and `OrderStatus`.',
         sql='''SELECT DATEFROMPARTS(YEAR(OrderDate), MONTH(OrderDate), 1) AS Month, OrderStatus, COUNT(*) AS Orders
FROM pharma.SalesOrders
GROUP BY DATEFROMPARTS(YEAR(OrderDate), MONTH(OrderDate), 1), OrderStatus
ORDER BY Month, OrderStatus'''),
    dict(level=B, sub='Cold chain', title='Temperature excursions per month',
         q='Per month of `ReadingAt` in 2024: readings, excursions, and the lowest and highest temperature.',
         sql='''SELECT DATEFROMPARTS(YEAR(ReadingAt), MONTH(ReadingAt), 1) AS Month, COUNT(*) AS Readings,
       SUM(CASE WHEN IsExcursion = 1 THEN 1 ELSE 0 END) AS Excursions,
       MIN(TemperatureC) AS MinTemp, MAX(TemperatureC) AS MaxTemp
FROM pharma.TemperatureLogs
GROUP BY DATEFROMPARTS(YEAR(ReadingAt), MONTH(ReadingAt), 1)
ORDER BY Month''',
         expect=lambda d: len(d) == 12),
    dict(level=B, sub='Workflow', title='Status transitions',
         q='Count the rows of `BatchStatusHistory` per `FromStatus` → `ToStatus`, with NULL shown as `(new)`.',
         sql='''SELECT ISNULL(FromStatus, '(new)') AS FromStatus, ToStatus, COUNT(*) AS Changes
FROM pharma.BatchStatusHistory
GROUP BY FromStatus, ToStatus
ORDER BY Changes DESC''',
         expect=lambda d: len(d) == 3),
    dict(level=B, sub='Inventory', title='Stock per warehouse',
         q='From the `Inventory` snapshot: the ten warehouses holding the most packs, with the number of batches '
           'held.',
         sql='''SELECT w.WarehouseName, COUNT(*) AS Batches, SUM(i.QuantityOnHand) AS Packs
FROM pharma.Inventory i
JOIN pharma.Warehouses w ON w.WarehouseID = i.WarehouseID
GROUP BY w.WarehouseName
ORDER BY Packs DESC, w.WarehouseName
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY''',
         expect=lambda d: len(d) == 10),
    dict(level=B, sub='Releases', title='Releases per month',
         q='Count the QA releases per month of `ReleaseDate`, with the earliest and latest expiry date released.',
         sql='''SELECT DATEFROMPARTS(YEAR(ReleaseDate), MONTH(ReleaseDate), 1) AS Month, COUNT(*) AS Releases,
       MIN(ExpiryDate) AS EarliestExpiry, MAX(ExpiryDate) AS LatestExpiry
FROM pharma.BatchReleases
GROUP BY DATEFROMPARTS(YEAR(ReleaseDate), MONTH(ReleaseDate), 1)
ORDER BY Month'''),

    # ------------------------------------------------------------------ Intermediate
    dict(level=I, sub='Data quality', title='Batch cost',
         q='`BatchCost` must equal `PackCount` × the product\'s `StandardCost`. Return the batches checked and the '
           'number that differ.',
         sql='''SELECT COUNT(*) AS Batches, SUM(CASE WHEN b.BatchCost <> b.PackCount * p.StandardCost THEN 1 ELSE 0 END) AS Mismatches
FROM pharma.Batches b
JOIN pharma.Products p ON p.ProductID = b.ProductID''',
         expect=lambda d: d.iloc[0, 1] == 0),
    dict(level=I, sub='Sales', title='Order value by customer type',
         q='Per `CustomerType`: orders, lines, packs and value (`QuantityPacks * UnitPrice`) of Shipped orders.',
         sql='''SELECT c.CustomerType, COUNT(DISTINCT o.SalesOrderID) AS Orders, COUNT(*) AS Lines,
       SUM(l.QuantityPacks) AS Packs, SUM(l.QuantityPacks * l.UnitPrice) AS Value
FROM pharma.SalesOrderLines l
JOIN pharma.SalesOrders o ON o.SalesOrderID = l.SalesOrderID
JOIN pharma.Customers c ON c.CustomerID = o.CustomerID
WHERE o.OrderStatus = 'Shipped'
GROUP BY c.CustomerType
ORDER BY Value DESC''',
         expect=lambda d: len(d) == 4),
    dict(level=I, sub='Releases', title='Batches not released',
         q='Use `NOT EXISTS` to count the batches without a QA release per `Status`, with their packs.',
         sql='''SELECT b.Status, COUNT(*) AS Batches, SUM(b.PackCount) AS Packs
FROM pharma.Batches b
WHERE NOT EXISTS (SELECT 1 FROM pharma.BatchReleases r WHERE r.BatchID = b.BatchID)
GROUP BY b.Status
ORDER BY b.Status''',
         note='Only Open and Pending batches appear: every Closed batch was released.',
         expect=lambda d: set(d['Status']) == {'Open', 'Pending'}),
    dict(level=I, sub='Quality', title='Failed tests',
         q='List the failed QC tests with `BatchCode`, product, `TestType`, `ResultValue`, the limits and how far '
           'outside the limits the result is (positive number).',
         sql='''SELECT b.BatchCode, p.ProductName, q.TestType, q.ResultValue, q.LowerLimit, q.UpperLimit,
       CASE WHEN q.ResultValue > q.UpperLimit THEN q.ResultValue - q.UpperLimit ELSE q.LowerLimit - q.ResultValue END AS OutBy
FROM pharma.QualityTests q
JOIN pharma.Batches b ON b.BatchID = q.BatchID
JOIN pharma.Products p ON p.ProductID = b.ProductID
WHERE q.TestResult = 'Fail'
ORDER BY OutBy DESC''',
         expect=lambda d: len(d) == 5),
    dict(level=I, sub='Releases', title='Manufacture to release',
         q='For released batches, per run type: batches and the average, shortest and longest days from '
           '`ManufactureDate` to `ReleaseDate`.',
         sql='''SELECT CASE b.BatchType WHEN 'A' THEN 'Scheduled' WHEN 'B' THEN 'Contract' ELSE 'Small' END AS RunType,
       COUNT(*) AS Batches, CAST(AVG(1.0 * DATEDIFF(day, b.ManufactureDate, r.ReleaseDate)) AS DECIMAL(5,1)) AS AvgDays,
       MIN(DATEDIFF(day, b.ManufactureDate, r.ReleaseDate)) AS MinDays, MAX(DATEDIFF(day, b.ManufactureDate, r.ReleaseDate)) AS MaxDays
FROM pharma.BatchReleases r
JOIN pharma.Batches b ON b.BatchID = r.BatchID
GROUP BY b.BatchType
ORDER BY RunType''',
         expect=lambda d: len(d) == 2),
    dict(level=I, sub='Inventory', title='Stock by therapeutic class',
         q='Per `TherapeuticClass`: packs on hand and their value at standard cost. Join `Inventory` → `Batches` → '
           '`ProductFormulations` → `ActiveIngredients`.',
         sql='''SELECT ai.TherapeuticClass, SUM(i.QuantityOnHand) AS Packs, SUM(i.QuantityOnHand * p.StandardCost) AS ValueAtCost
FROM pharma.Inventory i
JOIN pharma.Batches b ON b.BatchID = i.BatchID
JOIN pharma.Products p ON p.ProductID = b.ProductID
JOIN pharma.ProductFormulations f ON f.ProductID = b.ProductID
JOIN pharma.ActiveIngredients ai ON ai.IngredientID = f.IngredientID
GROUP BY ai.TherapeuticClass
ORDER BY ValueAtCost DESC''',
         expect=lambda d: len(d) == 10),
    dict(level=I, sub='Sales', title='Prescription and OTC sales by customer type',
         q='Pivot the value of Shipped order lines by `CustomerType` (rows) into `Rx` and `OTC` columns (from '
           '`RequiresPrescription`) with conditional aggregation, plus the Rx share in percent (one decimal).',
         sql='''SELECT c.CustomerType,
       SUM(CASE WHEN ai.RequiresPrescription = 1 THEN l.QuantityPacks * l.UnitPrice ELSE 0 END) AS Rx,
       SUM(CASE WHEN ai.RequiresPrescription = 0 THEN l.QuantityPacks * l.UnitPrice ELSE 0 END) AS OTC,
       CAST(100.0 * SUM(CASE WHEN ai.RequiresPrescription = 1 THEN l.QuantityPacks * l.UnitPrice ELSE 0 END)
            / SUM(l.QuantityPacks * l.UnitPrice) AS DECIMAL(5,1)) AS RxPct
FROM pharma.SalesOrderLines l
JOIN pharma.SalesOrders o ON o.SalesOrderID = l.SalesOrderID AND o.OrderStatus = 'Shipped'
JOIN pharma.Customers c ON c.CustomerID = o.CustomerID
JOIN pharma.Batches b ON b.BatchID = l.BatchID
JOIN pharma.ProductFormulations f ON f.ProductID = b.ProductID
JOIN pharma.ActiveIngredients ai ON ai.IngredientID = f.IngredientID
GROUP BY c.CustomerType
ORDER BY RxPct DESC''',
         expect=lambda d: len(d) == 4),
    dict(level=I, sub='Warehouses', title='Warehouse fill',
         q='Per warehouse: packs on hand, `Capacity` and fill in percent (two decimals). The ten fullest.',
         sql='''SELECT w.WarehouseName, SUM(i.QuantityOnHand) AS Packs, w.Capacity,
       CAST(100.0 * SUM(i.QuantityOnHand) / w.Capacity AS DECIMAL(6,2)) AS FillPct
FROM pharma.Inventory i
JOIN pharma.Warehouses w ON w.WarehouseID = i.WarehouseID
GROUP BY w.WarehouseName, w.Capacity
ORDER BY FillPct DESC
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY''',
         expect=lambda d: len(d) == 10),
    dict(level=I, sub='Cold chain', title='Warehouses with repeated excursions',
         q='List the warehouses with two or more temperature excursions in 2024, with the excursions, the lowest and '
           'highest temperature recorded and the date of the last excursion.',
         sql='''SELECT w.WarehouseName, SUM(CASE WHEN t.IsExcursion = 1 THEN 1 ELSE 0 END) AS Excursions,
       MIN(t.TemperatureC) AS MinTemp, MAX(t.TemperatureC) AS MaxTemp,
       CAST(MAX(CASE WHEN t.IsExcursion = 1 THEN t.ReadingAt END) AS DATE) AS LastExcursion
FROM pharma.TemperatureLogs t
JOIN pharma.Warehouses w ON w.WarehouseID = t.WarehouseID
GROUP BY w.WarehouseName
HAVING SUM(CASE WHEN t.IsExcursion = 1 THEN 1 ELSE 0 END) >= 2
ORDER BY Excursions DESC, w.WarehouseName'''),
    dict(level=I, sub='Staff', title='Site directors and their teams',
         q='Join `Employees` to itself: per Site Director, the warehouse, the number of direct reports and how many '
           'of them are QA staff (`JobTitle` starting with `QA`). The ten largest teams.',
         sql='''SELECT CONCAT(m.FirstName, ' ', m.LastName) AS Director, w.WarehouseName, COUNT(e.EmployeeID) AS Reports,
       SUM(CASE WHEN e.JobTitle LIKE 'QA%' THEN 1 ELSE 0 END) AS QAStaff
FROM pharma.Employees m
JOIN pharma.Warehouses w ON w.WarehouseID = m.WarehouseID
LEFT JOIN pharma.Employees e ON e.ManagerEmployeeID = m.EmployeeID
WHERE m.ManagerEmployeeID IS NULL
GROUP BY m.EmployeeID, m.FirstName, m.LastName, w.WarehouseName
ORDER BY Reports DESC, Director
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY''',
         expect=lambda d: len(d) == 10),
    dict(level=I, sub='Sales', title='Gross margin by product',
         q='For Shipped lines, per product: packs, revenue, cost at `StandardCost` and the gross margin in percent '
           '(one decimal). The ten products with the most revenue.',
         sql='''SELECT p.ProductName, SUM(l.QuantityPacks) AS Packs, SUM(l.QuantityPacks * l.UnitPrice) AS Revenue,
       SUM(l.QuantityPacks * p.StandardCost) AS Cost,
       CAST(100.0 * SUM(l.QuantityPacks * (l.UnitPrice - p.StandardCost)) / SUM(l.QuantityPacks * l.UnitPrice) AS DECIMAL(5,1)) AS MarginPct
FROM pharma.SalesOrderLines l
JOIN pharma.SalesOrders o ON o.SalesOrderID = l.SalesOrderID AND o.OrderStatus = 'Shipped'
JOIN pharma.Batches b ON b.BatchID = l.BatchID
JOIN pharma.Products p ON p.ProductID = b.ProductID
GROUP BY p.ProductName
ORDER BY Revenue DESC
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY''',
         expect=lambda d: len(d) == 10),
    dict(level=I, sub='Suppliers', title='Supplier activity',
         q='The ten suppliers with the most batches: region, batches, packs, cost and released batches.',
         sql='''SELECT s.SupplierName, s.Region, COUNT(*) AS Batches, SUM(b.PackCount) AS Packs, SUM(b.BatchCost) AS Cost,
       SUM(CASE WHEN EXISTS (SELECT 1 FROM pharma.BatchReleases r WHERE r.BatchID = b.BatchID) THEN 1 ELSE 0 END) AS Released
FROM pharma.Batches b
JOIN pharma.Suppliers s ON s.SupplierID = b.SupplierID
GROUP BY s.SupplierName, s.Region
ORDER BY Batches DESC, Cost DESC
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY''',
         expect=lambda d: len(d) == 10),
    dict(level=I, sub='Sales', title='Cancelled orders',
         q='Per `CustomerType`: orders, cancelled orders, the cancellation rate in percent (one decimal) and the '
           'value of the cancelled lines.',
         sql='''WITH v AS (SELECT SalesOrderID, SUM(QuantityPacks * UnitPrice) AS Value FROM pharma.SalesOrderLines GROUP BY SalesOrderID)
SELECT c.CustomerType, COUNT(*) AS Orders, SUM(CASE WHEN o.OrderStatus = 'Cancelled' THEN 1 ELSE 0 END) AS Cancelled,
       CAST(100.0 * SUM(CASE WHEN o.OrderStatus = 'Cancelled' THEN 1 ELSE 0 END) / COUNT(*) AS DECIMAL(5,1)) AS CancelPct,
       SUM(CASE WHEN o.OrderStatus = 'Cancelled' THEN v.Value ELSE 0 END) AS CancelledValue
FROM pharma.SalesOrders o
JOIN pharma.Customers c ON c.CustomerID = o.CustomerID
JOIN v ON v.SalesOrderID = o.SalesOrderID
GROUP BY c.CustomerType
ORDER BY CancelPct DESC''',
         expect=lambda d: len(d) == 4),
    dict(level=I, sub='Expiry', title='Short-dated sales',
         q='Customers dislike stock with little shelf life left. Per `CustomerType`: order lines, and the lines whose '
           'batch expires less than 12 months after the order date, with their share (one decimal).',
         sql='''SELECT c.CustomerType, COUNT(*) AS Lines,
       SUM(CASE WHEN r.ExpiryDate < DATEADD(month, 12, o.OrderDate) THEN 1 ELSE 0 END) AS ShortDated,
       CAST(100.0 * SUM(CASE WHEN r.ExpiryDate < DATEADD(month, 12, o.OrderDate) THEN 1 ELSE 0 END) / COUNT(*) AS DECIMAL(5,1)) AS ShortPct
FROM pharma.SalesOrderLines l
JOIN pharma.SalesOrders o ON o.SalesOrderID = l.SalesOrderID
JOIN pharma.Customers c ON c.CustomerID = o.CustomerID
JOIN pharma.BatchReleases r ON r.BatchID = l.BatchID
GROUP BY c.CustomerType
ORDER BY ShortPct DESC''',
         expect=lambda d: len(d) == 4),
    dict(level=I, sub='Cold chain', title='Cold and hot excursions by quarter',
         q='Per quarter of 2024 (`DATEPART(quarter, ...)`): readings, excursions below 15 °C, excursions above 25 °C, '
           'the average temperature and the average humidity (one decimal each).',
         sql='''SELECT DATEPART(quarter, ReadingAt) AS Quarter, COUNT(*) AS Readings,
       SUM(CASE WHEN TemperatureC < 15 THEN 1 ELSE 0 END) AS TooCold,
       SUM(CASE WHEN TemperatureC > 25 THEN 1 ELSE 0 END) AS TooHot,
       CAST(AVG(TemperatureC) AS DECIMAL(5,1)) AS AvgTemp, CAST(AVG(HumidityPercent) AS DECIMAL(5,1)) AS AvgHumidity
FROM pharma.TemperatureLogs
GROUP BY DATEPART(quarter, ReadingAt)
ORDER BY Quarter''',
         note='TooCold + TooHot equals the IsExcursion count: the flag follows the 15-25 C rule exactly.',
         expect=lambda d: len(d) == 4 and int((d['TooCold'] + d['TooHot']).sum()) == 41),

    # ------------------------------------------------------------------ Advanced
    dict(level=A, sub='Quality', title='Release audit',
         q='Audit every QA release: (1) the batch passed all four test types, with no failed test; (2) the release '
           'date is on or after the last test; (3) the signer is a QA Manager. Return the releases checked and the '
           'breaks of each rule.',
         sql='''WITH t AS (
    SELECT BatchID, COUNT(DISTINCT CASE WHEN TestResult = 'Pass' THEN TestType END) AS PassedTypes,
           SUM(CASE WHEN TestResult = 'Fail' THEN 1 ELSE 0 END) AS Failures, MAX(TestedAt) AS LastTest
    FROM pharma.QualityTests
    GROUP BY BatchID
)
SELECT COUNT(*) AS Releases,
       SUM(CASE WHEN ISNULL(t.PassedTypes, 0) < 4 OR t.Failures > 0 THEN 1 ELSE 0 END) AS NotFullyTested,
       SUM(CASE WHEN r.ReleaseDate < CAST(t.LastTest AS DATE) THEN 1 ELSE 0 END) AS BeforeLastTest,
       SUM(CASE WHEN e.JobTitle <> 'QA Manager' THEN 1 ELSE 0 END) AS NotQAManager
FROM pharma.BatchReleases r
LEFT JOIN t ON t.BatchID = r.BatchID
JOIN pharma.Employees e ON e.EmployeeID = r.ReleasedByEmployeeID''',
         expect=lambda d: d.iloc[0, 0] == 204 and d.iloc[0, 1:].sum() == 0),
    dict(level=A, sub='Expiry', title='Expiry date rule',
         q='`ExpiryDate` is `ManufactureDate` + `ShelfLifeMonths`, with the day of the month capped at 28. Count the '
           'releases whose expiry differs from (a) the plain `DATEADD(month, ...)` and (b) the capped rule, built with '
           '`DATEFROMPARTS`.',
         sql='''WITH x AS (
    SELECT r.ExpiryDate, CAST(DATEADD(month, d.ShelfLifeMonths, b.ManufactureDate) AS DATE) AS Plain,
           DATEFROMPARTS(YEAR(DATEADD(month, d.ShelfLifeMonths, b.ManufactureDate)),
                         MONTH(DATEADD(month, d.ShelfLifeMonths, b.ManufactureDate)),
                         CASE WHEN DAY(b.ManufactureDate) > 28 THEN 28 ELSE DAY(b.ManufactureDate) END) AS Capped
    FROM pharma.BatchReleases r
    JOIN pharma.Batches b ON b.BatchID = r.BatchID
    JOIN pharma.ProductDetails d ON d.ProductID = b.ProductID
)
SELECT COUNT(*) AS Releases, SUM(CASE WHEN ExpiryDate <> Plain THEN 1 ELSE 0 END) AS DifferFromPlain,
       SUM(CASE WHEN ExpiryDate <> Capped THEN 1 ELSE 0 END) AS DifferFromRule
FROM x''',
         note='The 17 batches made on the 29th to 31st of a month expire on the 28th: a common rule that avoids '
              'month-end dates that do not exist in every month.',
         expect=lambda d: d.iloc[0, 1] == 17 and d.iloc[0, 2] == 0),
    dict(level=A, sub='Data quality', title='Tests by analysts not employed at the time',
         q='A QC result is only valid if the analyst was employed on the test date. Find the tests run before the '
           'analyst\'s `HireDate` or after their `TerminationDate`. Per analyst with such tests: name, hire and '
           'termination dates, tests before hire and tests after termination.',
         sql='''SELECT CONCAT(e.FirstName, ' ', e.LastName) AS Analyst, e.HireDate, e.TerminationDate,
       SUM(CASE WHEN CAST(q.TestedAt AS DATE) < e.HireDate THEN 1 ELSE 0 END) AS BeforeHire,
       SUM(CASE WHEN CAST(q.TestedAt AS DATE) > e.TerminationDate THEN 1 ELSE 0 END) AS AfterTermination
FROM pharma.QualityTests q
JOIN pharma.Employees e ON e.EmployeeID = q.AnalystEmployeeID
GROUP BY e.EmployeeID, e.FirstName, e.LastName, e.HireDate, e.TerminationDate
HAVING SUM(CASE WHEN CAST(q.TestedAt AS DATE) < e.HireDate OR CAST(q.TestedAt AS DATE) > e.TerminationDate THEN 1 ELSE 0 END) > 0
ORDER BY BeforeHire + AfterTermination DESC, Analyst''',
         note='This is a real finding in the source data: 42 test results would have to be re-reviewed. A NULL '
              'TerminationDate makes the comparison unknown, so active staff are never counted as terminated.',
         expect=lambda d: int(d['BeforeHire'].sum()) == 32 and int(d['AfterTermination'].sum()) == 10),
    dict(level=A, sub='Recalls', title='Quarantined stock',
         q='For each recall: the warehouses still holding the batch, the packs quarantined, their value at standard '
           'cost, and the order lines that picked the batch (must be 0).',
         sql='''SELECT b.BatchCode, r.RecallClass, r.RecallStatus, COUNT(i.InventoryID) AS Warehouses,
       ISNULL(SUM(i.QuantityOnHand), 0) AS PacksQuarantined, ISNULL(SUM(i.QuantityOnHand * p.StandardCost), 0) AS ValueAtCost,
       (SELECT COUNT(*) FROM pharma.SalesOrderLines l WHERE l.BatchID = r.BatchID) AS LinesPicked
FROM pharma.Recalls r
JOIN pharma.Batches b ON b.BatchID = r.BatchID
JOIN pharma.Products p ON p.ProductID = b.ProductID
LEFT JOIN pharma.Inventory i ON i.BatchID = r.BatchID
GROUP BY b.BatchCode, r.RecallClass, r.RecallStatus, r.BatchID
ORDER BY PacksQuarantined DESC''',
         expect=lambda d: len(d) == 4 and d['LinesPicked'].sum() == 0),
    dict(level=A, sub='Inventory', title='Allocated against counted stock',
         q='Shipped and Open order lines draw on the counted stock of the batch at the order\'s warehouse. Per batch '
           'and warehouse with orders: on hand, allocated (Shipped + Open packs), remaining. Return the number of '
           'batch-warehouse pairs, those over-allocated (must be 0) and those fully used up, and the total remaining.',
         sql='''WITH a AS (
    SELECT l.BatchID, o.WarehouseID, SUM(l.QuantityPacks) AS Allocated
    FROM pharma.SalesOrderLines l
    JOIN pharma.SalesOrders o ON o.SalesOrderID = l.SalesOrderID
    WHERE o.OrderStatus IN ('Shipped', 'Open')
    GROUP BY l.BatchID, o.WarehouseID
)
SELECT COUNT(*) AS Pairs, SUM(CASE WHEN a.Allocated > i.QuantityOnHand THEN 1 ELSE 0 END) AS OverAllocated,
       SUM(CASE WHEN a.Allocated = i.QuantityOnHand THEN 1 ELSE 0 END) AS UsedUp,
       SUM(i.QuantityOnHand - a.Allocated) AS Remaining
FROM a
JOIN pharma.Inventory i ON i.BatchID = a.BatchID AND i.WarehouseID = a.WarehouseID''',
         expect=lambda d: d.iloc[0, 1] == 0),
    dict(level=A, sub='Expiry', title='Stock by months to expiry',
         q='As of the count date 2025-01-10, put the packs on hand into buckets by months left to expiry: `< 12`, '
           '`12-17`, `18-23`, `24+` (use `DATEDIFF(month, ...)`). Exclude recalled batches. Per bucket: batches, '
           'packs and value at cost, in bucket order.',
         sql='''WITH s AS (
    SELECT i.BatchID, i.QuantityOnHand * p.StandardCost AS Value, i.QuantityOnHand AS Packs,
           DATEDIFF(month, '2025-01-10', r.ExpiryDate) AS MonthsLeft
    FROM pharma.Inventory i
    JOIN pharma.BatchReleases r ON r.BatchID = i.BatchID
    JOIN pharma.Batches b ON b.BatchID = i.BatchID
    JOIN pharma.Products p ON p.ProductID = b.ProductID
    WHERE NOT EXISTS (SELECT 1 FROM pharma.Recalls rc WHERE rc.BatchID = i.BatchID)
),
k AS (SELECT *, CASE WHEN MonthsLeft < 12 THEN 1 WHEN MonthsLeft < 18 THEN 2 WHEN MonthsLeft < 24 THEN 3 ELSE 4 END AS k FROM s)
SELECT CASE k WHEN 1 THEN '< 12' WHEN 2 THEN '12-17' WHEN 3 THEN '18-23' ELSE '24+' END AS MonthsToExpiry,
       COUNT(DISTINCT BatchID) AS Batches, SUM(Packs) AS Packs, SUM(Value) AS ValueAtCost
FROM k
GROUP BY k
ORDER BY k'''),
    dict(level=A, sub='Cold chain', title='Stock exposed to excursions',
         q='Quality must review stock held in a warehouse that had a temperature excursion in the fourth quarter of '
           '2024. Per such warehouse: excursions in Q4, batches held, packs and value at cost. Aggregate the '
           'excursions and the stock separately.',
         sql='''WITH x AS (
    SELECT WarehouseID, COUNT(*) AS Excursions
    FROM pharma.TemperatureLogs
    WHERE IsExcursion = 1 AND ReadingAt >= '2024-10-01' AND ReadingAt < '2025-01-01'
    GROUP BY WarehouseID
),
s AS (
    SELECT i.WarehouseID, COUNT(*) AS Batches, SUM(i.QuantityOnHand) AS Packs, SUM(i.QuantityOnHand * p.StandardCost) AS Value
    FROM pharma.Inventory i
    JOIN pharma.Batches b ON b.BatchID = i.BatchID
    JOIN pharma.Products p ON p.ProductID = b.ProductID
    GROUP BY i.WarehouseID
)
SELECT w.WarehouseName, x.Excursions, s.Batches, s.Packs, s.Value AS ValueAtCost
FROM x
JOIN pharma.Warehouses w ON w.WarehouseID = x.WarehouseID
JOIN s ON s.WarehouseID = x.WarehouseID
ORDER BY ValueAtCost DESC''',
         note='A half-open range (>= 1 October and < 1 January) keeps the readings of 31 December afternoon that a '
              'BETWEEN ... AND \'2024-12-31\' would drop.'),
    dict(level=A, sub='Workflow', title='Time in each status',
         q='Pivot `BatchStatusHistory` to one row per batch. For Closed batches, per run type: the average hours '
           'Pending → Open and Open → Closed (one decimal).',
         sql='''WITH h AS (
    SELECT BatchID,
           MAX(CASE WHEN ToStatus = 'Pending' THEN ChangedAt END) AS PendingAt,
           MAX(CASE WHEN ToStatus = 'Open' THEN ChangedAt END) AS OpenAt,
           MAX(CASE WHEN ToStatus = 'Closed' THEN ChangedAt END) AS ClosedAt
    FROM pharma.BatchStatusHistory
    GROUP BY BatchID
)
SELECT CASE b.BatchType WHEN 'A' THEN 'Scheduled' WHEN 'B' THEN 'Contract' ELSE 'Small' END AS RunType, COUNT(*) AS Batches,
       CAST(AVG(DATEDIFF(minute, h.PendingAt, h.OpenAt) / 60.0) AS DECIMAL(6,1)) AS HoursPending,
       CAST(AVG(DATEDIFF(minute, h.OpenAt, h.ClosedAt) / 60.0) AS DECIMAL(6,1)) AS HoursOpen
FROM h
JOIN pharma.Batches b ON b.BatchID = h.BatchID
WHERE h.ClosedAt IS NOT NULL
GROUP BY b.BatchType
ORDER BY RunType''',
         expect=lambda d: d['Batches'].sum() == 204),
    dict(level=A, sub='Sales', title='Weekly shipped value with a running total',
         q='Number the weeks of Q1 2025 from Monday 30 December 2024 (week 1 = 30 Dec to 5 Jan): week = '
           "`FLOOR(DATEDIFF(day, '2024-12-30', OrderDate) / 7.0) + 1`. Per week: the first order day, Shipped order "
           'value and the running total for the quarter.',
         sql='''WITH w AS (
    SELECT CAST(FLOOR(DATEDIFF(day, '2024-12-30', o.OrderDate) / 7.0) + 1 AS INT) AS Week, o.OrderDate,
           l.QuantityPacks * l.UnitPrice AS Value
    FROM pharma.SalesOrders o
    JOIN pharma.SalesOrderLines l ON l.SalesOrderID = o.SalesOrderID
    WHERE o.OrderStatus = 'Shipped'
),
g AS (SELECT Week, MIN(OrderDate) AS FirstDay, SUM(Value) AS Value FROM w GROUP BY Week)
SELECT Week, FirstDay, Value, SUM(Value) OVER (ORDER BY Week ROWS UNBOUNDED PRECEDING) AS RunningValue
FROM g
ORDER BY Week''',
         note='DATEPART(week, ...) is not portable: SQL Server counts weeks from 1 January with a Sunday start, '
              'other engines use ISO weeks. Counting days from a fixed Monday gives the same answer everywhere.',
         expect=lambda d: len(d) == 13),
    dict(level=A, sub='Sales', title='Top two products per therapeutic class',
         q='Rank the products inside their `TherapeuticClass` by Shipped value with `DENSE_RANK` and return the top '
           'two of each class.',
         sql='''WITH v AS (
    SELECT ai.TherapeuticClass, p.ProductName, SUM(l.QuantityPacks * l.UnitPrice) AS Value
    FROM pharma.SalesOrderLines l
    JOIN pharma.SalesOrders o ON o.SalesOrderID = l.SalesOrderID AND o.OrderStatus = 'Shipped'
    JOIN pharma.Batches b ON b.BatchID = l.BatchID
    JOIN pharma.Products p ON p.ProductID = b.ProductID
    JOIN pharma.ProductFormulations f ON f.ProductID = p.ProductID
    JOIN pharma.ActiveIngredients ai ON ai.IngredientID = f.IngredientID
    GROUP BY ai.TherapeuticClass, p.ProductName
),
r AS (SELECT *, DENSE_RANK() OVER (PARTITION BY TherapeuticClass ORDER BY Value DESC) AS Rnk FROM v)
SELECT TherapeuticClass, Rnk, ProductName, Value
FROM r
WHERE Rnk <= 2
ORDER BY TherapeuticClass, Rnk'''),
    dict(level=A, sub='Customers', title='Days between orders',
         q='With `LAG`, the days between consecutive orders of the same customer (any status). Per `CustomerType`: '
           'customers with two or more orders, the average gap (one decimal) and the shortest gap.',
         sql='''WITH g AS (
    SELECT o.CustomerID, DATEDIFF(day, LAG(o.OrderDate) OVER (PARTITION BY o.CustomerID ORDER BY o.OrderDate, o.SalesOrderID),
                                  o.OrderDate) AS Gap
    FROM pharma.SalesOrders o
)
SELECT c.CustomerType, COUNT(DISTINCT g.CustomerID) AS Customers, CAST(AVG(1.0 * g.Gap) AS DECIMAL(5,1)) AS AvgGap,
       MIN(g.Gap) AS ShortestGap
FROM g
JOIN pharma.Customers c ON c.CustomerID = g.CustomerID
WHERE g.Gap IS NOT NULL
GROUP BY c.CustomerType
ORDER BY AvgGap''',
         expect=lambda d: len(d) == 4),
    dict(level=A, sub='Quality', title='Near misses',
         q='A passing result close to a limit is a warning sign. The margin is the distance to the limit as a percent '
           'of the specification width (`UpperLimit - LowerLimit`). Tests with `LowerLimit = 0` (Content Uniformity, '
           'Microbial Limits) are one-sided: lower is better, so only the upper limit counts; the others use the '
           'nearest limit. Return the ten passed tests with the smallest margin, with batch, test type, result and '
           'margin (two decimals).',
         sql='''WITH m AS (
    SELECT q.BatchID, q.TestType, q.ResultValue, q.LowerLimit, q.UpperLimit,
           100.0 * CASE WHEN q.LowerLimit > 0 AND q.ResultValue - q.LowerLimit < q.UpperLimit - q.ResultValue
                        THEN q.ResultValue - q.LowerLimit ELSE q.UpperLimit - q.ResultValue END
                 / (q.UpperLimit - q.LowerLimit) AS MarginPct
    FROM pharma.QualityTests q
    WHERE q.TestResult = 'Pass'
)
SELECT b.BatchCode, m.TestType, m.ResultValue, m.LowerLimit, m.UpperLimit, CAST(m.MarginPct AS DECIMAL(6,2)) AS MarginPct
FROM m
JOIN pharma.Batches b ON b.BatchID = m.BatchID
ORDER BY m.MarginPct, b.BatchCode
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY''',
         expect=lambda d: len(d) == 10),
    dict(level=A, sub='Staff', title='The reporting chain with a recursive CTE',
         q='Walk the management chain with a recursive CTE, starting from the Site Directors (level 1). Per level: '
           'employees and the job titles found there (`STRING_AGG` of distinct titles via a grouped subquery).',
         sql='''WITH chain AS (
    SELECT EmployeeID, JobTitle, 1 AS Lvl FROM pharma.Employees WHERE ManagerEmployeeID IS NULL
    UNION ALL
    SELECT e.EmployeeID, e.JobTitle, c.Lvl + 1
    FROM pharma.Employees e
    JOIN chain c ON c.EmployeeID = e.ManagerEmployeeID
),
t AS (SELECT Lvl, JobTitle, COUNT(*) AS n FROM chain GROUP BY Lvl, JobTitle)
SELECT Lvl, SUM(n) AS Employees, STRING_AGG(JobTitle, ', ') WITHIN GROUP (ORDER BY JobTitle) AS Titles
FROM t
GROUP BY Lvl
ORDER BY Lvl''',
         expect=lambda d: int(d['Employees'].sum()) == 205),
    dict(level=A, sub='Inventory', title='Thinnest stock after Q1 orders',
         q='Per warehouse and product that received orders: packs counted (non-recalled batches of the product at '
           'that warehouse), packs taken by Shipped and Open orders, packs left and the share left in percent (one '
           'decimal). Aggregate stock and orders separately at the warehouse-product level. Return the ten pairs with '
           'the smallest share left.',
         sql='''WITH st AS (
    SELECT i.WarehouseID, b.ProductID, SUM(i.QuantityOnHand) AS Counted
    FROM pharma.Inventory i
    JOIN pharma.Batches b ON b.BatchID = i.BatchID
    WHERE NOT EXISTS (SELECT 1 FROM pharma.Recalls rc WHERE rc.BatchID = i.BatchID)
    GROUP BY i.WarehouseID, b.ProductID
),
dm AS (
    SELECT o.WarehouseID, b.ProductID, SUM(l.QuantityPacks) AS Taken
    FROM pharma.SalesOrderLines l
    JOIN pharma.SalesOrders o ON o.SalesOrderID = l.SalesOrderID
    JOIN pharma.Batches b ON b.BatchID = l.BatchID
    WHERE o.OrderStatus IN ('Shipped', 'Open')
    GROUP BY o.WarehouseID, b.ProductID
)
SELECT w.WarehouseName, p.ProductName, st.Counted, dm.Taken, st.Counted - dm.Taken AS PacksLeft,
       CAST(100.0 * (st.Counted - dm.Taken) / st.Counted AS DECIMAL(5,1)) AS LeftPct
FROM dm
JOIN st ON st.WarehouseID = dm.WarehouseID AND st.ProductID = dm.ProductID
JOIN pharma.Warehouses w ON w.WarehouseID = dm.WarehouseID
JOIN pharma.Products p ON p.ProductID = dm.ProductID
ORDER BY LeftPct, w.WarehouseName, p.ProductName
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY''',
         expect=lambda d: len(d) == 10 and d['PacksLeft'].min() >= 0),
    dict(level=A, sub='Inventory', title='First-expired-first-out (FEFO)',
         q='Warehouses should pick the batch that expires first. For each order line, check whether the same '
           'warehouse held another non-recalled batch of the **same product** that expires earlier. Per order status: '
           'lines and lines that broke FEFO, with the share (one decimal).',
         sql='''WITH line AS (
    SELECT l.SalesOrderLineID, o.OrderStatus, o.WarehouseID, b.ProductID, r.ExpiryDate
    FROM pharma.SalesOrderLines l
    JOIN pharma.SalesOrders o ON o.SalesOrderID = l.SalesOrderID
    JOIN pharma.Batches b ON b.BatchID = l.BatchID
    JOIN pharma.BatchReleases r ON r.BatchID = l.BatchID
)
SELECT ln.OrderStatus, COUNT(*) AS Lines,
       SUM(CASE WHEN EXISTS (
               SELECT 1 FROM pharma.Inventory i
               JOIN pharma.Batches b2 ON b2.BatchID = i.BatchID
               JOIN pharma.BatchReleases r2 ON r2.BatchID = i.BatchID
               WHERE i.WarehouseID = ln.WarehouseID AND b2.ProductID = ln.ProductID AND i.QuantityOnHand > 0
                 AND r2.ExpiryDate < ln.ExpiryDate
                 AND NOT EXISTS (SELECT 1 FROM pharma.Recalls rc WHERE rc.BatchID = i.BatchID)) THEN 1 ELSE 0 END) AS NotFEFO,
       CAST(100.0 * SUM(CASE WHEN EXISTS (
               SELECT 1 FROM pharma.Inventory i
               JOIN pharma.Batches b2 ON b2.BatchID = i.BatchID
               JOIN pharma.BatchReleases r2 ON r2.BatchID = i.BatchID
               WHERE i.WarehouseID = ln.WarehouseID AND b2.ProductID = ln.ProductID AND i.QuantityOnHand > 0
                 AND r2.ExpiryDate < ln.ExpiryDate
                 AND NOT EXISTS (SELECT 1 FROM pharma.Recalls rc WHERE rc.BatchID = i.BatchID)) THEN 1 ELSE 0 END)
            / COUNT(*) AS DECIMAL(5,1)) AS NotFEFOPct
FROM line ln
GROUP BY ln.OrderStatus
ORDER BY ln.OrderStatus''',
         note='A simplification: it ignores whether the earlier batch still had unallocated packs on the order date.',
         expect=lambda d: len(d) == 3),

    # ------------------------------------------------------------------ Expert
    dict(level=E, sub='Reporting layer', title='A batch fact view',
         q='''Create the view `pharma.vw_BatchFacts` with **one row per batch**: `BatchID`, `BatchCode`, `Product`,
`Ingredient`, `TherapeuticClass`, `Rx` (1/0), `Supplier`, `RunType`, `Status`, `PackCount`, `BatchCost`, `Tests`,
`FailedTests`, `ReleaseDate`, `ExpiryDate`, `Recalled` (1/0), `PacksOnHand`, `Warehouses`, `PacksSold` (Shipped
lines), `Revenue` and `PacksAllocated` (Open lines). Aggregate each child table first. Then query it: per
`TherapeuticClass`, batches, packs made, packs on hand, packs sold, revenue and failed tests.

Acceptance checks: the view has 240 rows and its `SUM(PacksOnHand)` equals the `Inventory` total; the query returns
{rows} rows, and the first one is: {first}.''',
         sql=['''CREATE VIEW pharma.vw_BatchFacts AS
WITH t AS (SELECT BatchID, COUNT(*) AS Tests, SUM(CASE WHEN TestResult = 'Fail' THEN 1 ELSE 0 END) AS Failed
           FROM pharma.QualityTests GROUP BY BatchID),
inv AS (SELECT BatchID, SUM(QuantityOnHand) AS OnHand, COUNT(*) AS Warehouses FROM pharma.Inventory GROUP BY BatchID),
sl AS (SELECT l.BatchID, SUM(CASE WHEN o.OrderStatus = 'Shipped' THEN l.QuantityPacks ELSE 0 END) AS Sold,
              SUM(CASE WHEN o.OrderStatus = 'Shipped' THEN l.QuantityPacks * l.UnitPrice ELSE 0 END) AS Revenue,
              SUM(CASE WHEN o.OrderStatus = 'Open' THEN l.QuantityPacks ELSE 0 END) AS Allocated
       FROM pharma.SalesOrderLines l JOIN pharma.SalesOrders o ON o.SalesOrderID = l.SalesOrderID GROUP BY l.BatchID)
SELECT b.BatchID, b.BatchCode, p.ProductName AS Product, ai.IngredientName AS Ingredient, ai.TherapeuticClass,
       CASE WHEN ai.RequiresPrescription = 1 THEN 1 ELSE 0 END AS Rx, s.SupplierName AS Supplier,
       CASE b.BatchType WHEN 'A' THEN 'Scheduled' WHEN 'B' THEN 'Contract' ELSE 'Small' END AS RunType, b.Status,
       b.PackCount, b.BatchCost, ISNULL(t.Tests, 0) AS Tests, ISNULL(t.Failed, 0) AS FailedTests, r.ReleaseDate,
       r.ExpiryDate, CASE WHEN rc.RecallID IS NULL THEN 0 ELSE 1 END AS Recalled, ISNULL(inv.OnHand, 0) AS PacksOnHand,
       ISNULL(inv.Warehouses, 0) AS Warehouses, ISNULL(sl.Sold, 0) AS PacksSold, ISNULL(sl.Revenue, 0) AS Revenue,
       ISNULL(sl.Allocated, 0) AS PacksAllocated
FROM pharma.Batches b
JOIN pharma.Products p ON p.ProductID = b.ProductID
JOIN pharma.ProductFormulations f ON f.ProductID = b.ProductID
JOIN pharma.ActiveIngredients ai ON ai.IngredientID = f.IngredientID
JOIN pharma.Suppliers s ON s.SupplierID = b.SupplierID
LEFT JOIN t ON t.BatchID = b.BatchID
LEFT JOIN pharma.BatchReleases r ON r.BatchID = b.BatchID
LEFT JOIN pharma.Recalls rc ON rc.BatchID = b.BatchID
LEFT JOIN inv ON inv.BatchID = b.BatchID
LEFT JOIN sl ON sl.BatchID = b.BatchID''',
              '''SELECT TherapeuticClass, COUNT(*) AS Batches, SUM(PackCount) AS PacksMade, SUM(PacksOnHand) AS PacksOnHand,
       SUM(PacksSold) AS PacksSold, SUM(Revenue) AS Revenue, SUM(FailedTests) AS FailedTests,
       (SELECT COUNT(*) FROM pharma.vw_BatchFacts) AS ViewRows,
       (SELECT SUM(PacksOnHand) FROM pharma.vw_BatchFacts) - (SELECT SUM(QuantityOnHand) FROM pharma.Inventory) AS StockCheck
FROM pharma.vw_BatchFacts
GROUP BY TherapeuticClass
ORDER BY Revenue DESC'''],
         expect=lambda d: len(d) == 10 and d['ViewRows'].iloc[0] == 240 and d['StockCheck'].iloc[0] == 0),
    dict(level=E, sub='Warehouses', title='A warehouse scorecard',
         q='''One row per warehouse (all 50): `Capacity`, `PacksOnHand`, `FillPct` (two decimals), `Excursions` (2024),
`MaxTempC`, `ActiveStaff`, `QAStaff` (active QA Analysts and QA Managers), `OrdersShipped`, `ShippedValue`,
`QuarantinedPacks` (stock of recalled batches) and a `Flag`: `Quarantine` when it holds recalled stock, else
`Cold chain` with 2 or more excursions, else `No QA` without active QA staff, else `OK`. Return the flagged
warehouses, in flag order, then by shipped value.

Acceptance checks: {rows} rows; the first is {first}.''',
         sql='''WITH inv AS (
    SELECT i.WarehouseID, SUM(i.QuantityOnHand) AS OnHand,
           SUM(CASE WHEN EXISTS (SELECT 1 FROM pharma.Recalls r WHERE r.BatchID = i.BatchID) THEN i.QuantityOnHand ELSE 0 END) AS Quarantined
    FROM pharma.Inventory i GROUP BY i.WarehouseID
),
tl AS (SELECT WarehouseID, SUM(CASE WHEN IsExcursion = 1 THEN 1 ELSE 0 END) AS Excursions, MAX(TemperatureC) AS MaxTemp
       FROM pharma.TemperatureLogs GROUP BY WarehouseID),
st AS (SELECT WarehouseID, SUM(CASE WHEN EmploymentStatus = 'Active' THEN 1 ELSE 0 END) AS ActiveStaff,
              SUM(CASE WHEN EmploymentStatus = 'Active' AND JobTitle LIKE 'QA%' THEN 1 ELSE 0 END) AS QAStaff
       FROM pharma.Employees GROUP BY WarehouseID),
so AS (SELECT o.WarehouseID, COUNT(DISTINCT o.SalesOrderID) AS Orders, SUM(l.QuantityPacks * l.UnitPrice) AS Value
       FROM pharma.SalesOrders o JOIN pharma.SalesOrderLines l ON l.SalesOrderID = o.SalesOrderID
       WHERE o.OrderStatus = 'Shipped' GROUP BY o.WarehouseID),
card AS (
    SELECT w.WarehouseName, w.Capacity, ISNULL(inv.OnHand, 0) AS PacksOnHand,
           100.0 * ISNULL(inv.OnHand, 0) / w.Capacity AS Fill, ISNULL(tl.Excursions, 0) AS Excursions, tl.MaxTemp,
           ISNULL(st.ActiveStaff, 0) AS ActiveStaff, ISNULL(st.QAStaff, 0) AS QAStaff, ISNULL(so.Orders, 0) AS OrdersShipped,
           ISNULL(so.Value, 0) AS ShippedValue, ISNULL(inv.Quarantined, 0) AS QuarantinedPacks
    FROM pharma.Warehouses w
    LEFT JOIN inv ON inv.WarehouseID = w.WarehouseID
    LEFT JOIN tl ON tl.WarehouseID = w.WarehouseID
    LEFT JOIN st ON st.WarehouseID = w.WarehouseID
    LEFT JOIN so ON so.WarehouseID = w.WarehouseID
),
f AS (
    SELECT *, CASE WHEN QuarantinedPacks > 0 THEN 1 WHEN Excursions >= 2 THEN 2 WHEN QAStaff = 0 THEN 3 ELSE 4 END AS k
    FROM card
)
SELECT WarehouseName, Capacity, PacksOnHand, CAST(Fill AS DECIMAL(6,2)) AS FillPct, Excursions, MaxTemp AS MaxTempC,
       ActiveStaff, QAStaff, OrdersShipped, ShippedValue, QuarantinedPacks,
       CASE k WHEN 1 THEN 'Quarantine' WHEN 2 THEN 'Cold chain' WHEN 3 THEN 'No QA' ELSE 'OK' END AS Flag
FROM f
WHERE k < 4
ORDER BY k, ShippedValue DESC''',
         expect=lambda d: len(d) > 0),
    dict(level=E, sub='Suppliers', title='Supplier quality ranking',
         q='''Rank the suppliers by quality. Per supplier: `Batches`, `TestedBatches`, `FirstPassYield` (percent of
tested batches with no failed test, one decimal), `FailedTests`, `AvgDaysToRelease` (one decimal), `Recalls` and
`NearMisses` (passed tests within 10% of the specification width from a limit, upper limit only for one-sided
tests). Score = `FirstPassYield` − 20 ×
`Recalls` − 2 × `NearMisses`. Return the ten **worst** suppliers, worst first.

Acceptance checks: {rows} rows; the first is {first}.''',
         sql='''WITH bt AS (
    SELECT q.BatchID, SUM(CASE WHEN q.TestResult = 'Fail' THEN 1 ELSE 0 END) AS Failed,
           SUM(CASE WHEN q.TestResult = 'Pass'
                     AND ((q.LowerLimit > 0 AND q.ResultValue - q.LowerLimit < 0.10 * (q.UpperLimit - q.LowerLimit))
                          OR q.UpperLimit - q.ResultValue < 0.10 * (q.UpperLimit - q.LowerLimit)) THEN 1 ELSE 0 END) AS Near
    FROM pharma.QualityTests q GROUP BY q.BatchID
),
s AS (
    SELECT b.SupplierID, COUNT(*) AS Batches, COUNT(bt.BatchID) AS TestedBatches,
           SUM(CASE WHEN bt.BatchID IS NOT NULL AND bt.Failed = 0 THEN 1 ELSE 0 END) AS CleanBatches,
           ISNULL(SUM(bt.Failed), 0) AS FailedTests, ISNULL(SUM(bt.Near), 0) AS NearMisses,
           AVG(1.0 * DATEDIFF(day, b.ManufactureDate, r.ReleaseDate)) AS AvgDaysToRelease,
           SUM(CASE WHEN rc.RecallID IS NOT NULL THEN 1 ELSE 0 END) AS Recalls
    FROM pharma.Batches b
    LEFT JOIN bt ON bt.BatchID = b.BatchID
    LEFT JOIN pharma.BatchReleases r ON r.BatchID = b.BatchID
    LEFT JOIN pharma.Recalls rc ON rc.BatchID = b.BatchID
    GROUP BY b.SupplierID
),
k AS (
    SELECT sp.SupplierName, s.*, 100.0 * s.CleanBatches / NULLIF(s.TestedBatches, 0) AS FPY
    FROM s JOIN pharma.Suppliers sp ON sp.SupplierID = s.SupplierID
)
SELECT SupplierName, Batches, TestedBatches, CAST(FPY AS DECIMAL(5,1)) AS FirstPassYield, FailedTests,
       CAST(AvgDaysToRelease AS DECIMAL(5,1)) AS AvgDaysToRelease, Recalls, NearMisses,
       CAST(ISNULL(FPY, 100) - 20 * Recalls - 2 * NearMisses AS DECIMAL(6,1)) AS Score
FROM k
ORDER BY Score, SupplierName
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY''',
         expect=lambda d: len(d) == 10),
    dict(level=E, sub='Inventory', title='Available to promise',
         q='''Sales wants to know what can still be promised. Per product: `OnHand` (released, non-recalled stock in the
snapshot), `Quarantined` (recalled stock), `Shipped` and `OpenAllocated` (order packs from the non-recalled stock),
`Available` = `OnHand` − `Shipped` − `OpenAllocated`, the Q1 2025 shipping rate per month (shipped / 3, one decimal)
and `MonthsOfSupply` = `Available` / rate (one decimal, NULL when nothing shipped). Return the ten products with the
least supply (NULLs last).

Acceptance checks: {rows} rows; the first is {first}.''',
         sql='''WITH st AS (
    SELECT b.ProductID,
           SUM(CASE WHEN rc.RecallID IS NULL THEN i.QuantityOnHand ELSE 0 END) AS OnHand,
           SUM(CASE WHEN rc.RecallID IS NOT NULL THEN i.QuantityOnHand ELSE 0 END) AS Quarantined
    FROM pharma.Inventory i
    JOIN pharma.Batches b ON b.BatchID = i.BatchID
    LEFT JOIN pharma.Recalls rc ON rc.BatchID = i.BatchID
    GROUP BY b.ProductID
),
dm AS (
    SELECT b.ProductID, SUM(CASE WHEN o.OrderStatus = 'Shipped' THEN l.QuantityPacks ELSE 0 END) AS Shipped,
           SUM(CASE WHEN o.OrderStatus = 'Open' THEN l.QuantityPacks ELSE 0 END) AS OpenAllocated
    FROM pharma.SalesOrderLines l
    JOIN pharma.SalesOrders o ON o.SalesOrderID = l.SalesOrderID
    JOIN pharma.Batches b ON b.BatchID = l.BatchID
    GROUP BY b.ProductID
)
SELECT p.ProductCode, p.ProductName, st.OnHand, st.Quarantined, ISNULL(dm.Shipped, 0) AS Shipped,
       ISNULL(dm.OpenAllocated, 0) AS OpenAllocated,
       st.OnHand - ISNULL(dm.Shipped, 0) - ISNULL(dm.OpenAllocated, 0) AS Available,
       CAST(ISNULL(dm.Shipped, 0) / 3.0 AS DECIMAL(8,1)) AS ShippedPerMonth,
       CAST((st.OnHand - ISNULL(dm.Shipped, 0) - ISNULL(dm.OpenAllocated, 0)) / NULLIF(dm.Shipped / 3.0, 0) AS DECIMAL(8,1)) AS MonthsOfSupply
FROM st
JOIN pharma.Products p ON p.ProductID = st.ProductID
LEFT JOIN dm ON dm.ProductID = st.ProductID
ORDER BY CASE WHEN dm.Shipped > 0 THEN 0 ELSE 1 END, MonthsOfSupply, p.ProductCode
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY''',
         expect=lambda d: len(d) == 10),
    dict(level=E, sub='Customers', title='A customer 360 view',
         q='''Create the view `pharma.vw_Customer360` with **one row per customer** (all 80): `CustomerName`,
`CustomerType`, `State`, `Orders`, `ShippedOrders`, `ShippedValue`, `OpenValue`, `CancelledOrders`, `RxShare` (percent
of shipped value that is prescription, one decimal), `Products` (distinct products ordered), `ShortDatedLines` (lines
with less than 12 months to expiry at order date), `FirstOrder` and `LastOrder`. Then query it: per `CustomerType`,
customers, customers without an order, shipped value, open value and the average Rx share.

Acceptance checks: the view has 80 rows; the query returns {rows} rows, and the first one is: {first}.''',
         sql=['''CREATE VIEW pharma.vw_Customer360 AS
WITH ln AS (
    SELECT o.CustomerID, o.SalesOrderID, o.OrderStatus, o.OrderDate, b.ProductID, l.QuantityPacks * l.UnitPrice AS Value,
           CASE WHEN ai.RequiresPrescription = 1 THEN 1 ELSE 0 END AS Rx,
           CASE WHEN r.ExpiryDate < DATEADD(month, 12, o.OrderDate) THEN 1 ELSE 0 END AS Short
    FROM pharma.SalesOrders o
    JOIN pharma.SalesOrderLines l ON l.SalesOrderID = o.SalesOrderID
    JOIN pharma.Batches b ON b.BatchID = l.BatchID
    JOIN pharma.ProductFormulations f ON f.ProductID = b.ProductID
    JOIN pharma.ActiveIngredients ai ON ai.IngredientID = f.IngredientID
    JOIN pharma.BatchReleases r ON r.BatchID = l.BatchID
),
agg AS (
    SELECT CustomerID, COUNT(DISTINCT SalesOrderID) AS Orders,
           COUNT(DISTINCT CASE WHEN OrderStatus = 'Shipped' THEN SalesOrderID END) AS ShippedOrders,
           SUM(CASE WHEN OrderStatus = 'Shipped' THEN Value ELSE 0 END) AS ShippedValue,
           SUM(CASE WHEN OrderStatus = 'Open' THEN Value ELSE 0 END) AS OpenValue,
           COUNT(DISTINCT CASE WHEN OrderStatus = 'Cancelled' THEN SalesOrderID END) AS CancelledOrders,
           100.0 * SUM(CASE WHEN OrderStatus = 'Shipped' AND Rx = 1 THEN Value ELSE 0 END)
                 / NULLIF(SUM(CASE WHEN OrderStatus = 'Shipped' THEN Value ELSE 0 END), 0) AS RxShare,
           COUNT(DISTINCT ProductID) AS Products, SUM(Short) AS ShortDatedLines,
           MIN(OrderDate) AS FirstOrder, MAX(OrderDate) AS LastOrder
    FROM ln GROUP BY CustomerID
)
SELECT c.CustomerID, c.CustomerName, c.CustomerType, c.State, ISNULL(a.Orders, 0) AS Orders,
       ISNULL(a.ShippedOrders, 0) AS ShippedOrders, ISNULL(a.ShippedValue, 0) AS ShippedValue,
       ISNULL(a.OpenValue, 0) AS OpenValue, ISNULL(a.CancelledOrders, 0) AS CancelledOrders,
       CAST(a.RxShare AS DECIMAL(5,1)) AS RxShare, ISNULL(a.Products, 0) AS Products,
       ISNULL(a.ShortDatedLines, 0) AS ShortDatedLines, a.FirstOrder, a.LastOrder
FROM pharma.Customers c
LEFT JOIN agg a ON a.CustomerID = c.CustomerID''',
              '''SELECT CustomerType, COUNT(*) AS Customers, SUM(CASE WHEN Orders = 0 THEN 1 ELSE 0 END) AS NoOrders,
       SUM(ShippedValue) AS ShippedValue, SUM(OpenValue) AS OpenValue, CAST(AVG(RxShare) AS DECIMAL(5,1)) AS AvgRxShare,
       (SELECT COUNT(*) FROM pharma.vw_Customer360) AS ViewRows
FROM pharma.vw_Customer360
GROUP BY CustomerType
ORDER BY ShippedValue DESC'''],
         expect=lambda d: len(d) == 4 and d['ViewRows'].iloc[0] == 80),
]
