# Novacrest Pharmaceuticals: full source system — instructor solutions

[Student questions](../questions/FULL_SYSTEM.md) · [Instructor index](README.md)

Every reference answer below was run against the full data (sql/full/), and the result shown is the real one: the row count and the first rows. Any answer with the same rows is correct; column names and row order only matter where the question asks for them.

## Beginner

### PHARMA-FULL-B01: Suppliers per region

*Suppliers*

Count the suppliers per `Region`, largest first.

**Reference answer**

```sql
SELECT Region, COUNT(*) AS Suppliers
FROM pharma.Suppliers
GROUP BY Region
ORDER BY Suppliers DESC, Region;
```

**Result on the full data:** 4 rows:

| Region | Suppliers |
|---|---|
| South | 18 |
| North | 12 |
| West | 12 |
| East | 8 |

### PHARMA-FULL-B02: Warehouse capacity

*Warehouses*

Return the number of warehouses, their total `Capacity` and the smallest, largest and average capacity (no decimals).

**Reference answer**

```sql
SELECT COUNT(*) AS Warehouses, SUM(Capacity) AS TotalCapacity, MIN(Capacity) AS Smallest,
       MAX(Capacity) AS Largest, AVG(Capacity) AS Average
FROM pharma.Warehouses;
```

**Result on the full data:** 1 row:

| Warehouses | TotalCapacity | Smallest | Largest | Average |
|---|---|---|---|---|
| 50 | 2025000 | 20000 | 60000 | 40500 |

### PHARMA-FULL-B03: Batches by status and type

*Batches*

Per `Status` and `BatchType` (A = Scheduled, B = Contract, C = Small): batches, packs and cost.

**Reference answer**

```sql
SELECT Status, CASE BatchType WHEN 'A' THEN 'Scheduled' WHEN 'B' THEN 'Contract' ELSE 'Small' END AS RunType,
       COUNT(*) AS Batches, SUM(PackCount) AS Packs, SUM(BatchCost) AS Cost
FROM pharma.Batches
GROUP BY Status, BatchType
ORDER BY Status, RunType;
```

**Result on the full data:** 6 rows; the first 5:

| Status | RunType | Batches | Packs | Cost |
|---|---|---|---|---|
| Closed | Contract | 59 | 47760 | 209952 |
| Closed | Scheduled | 145 | 130320 | 610128 |
| Open | Contract | 7 | 6960 | 23256 |
| Open | Scheduled | 17 | 10800 | 47808 |
| Pending | Contract | 5 | 6240 | 35928 |

**Teaching note:** No small run (C) was made in 2024.

### PHARMA-FULL-B04: Therapeutic classes

*Ingredients*

Per `TherapeuticClass` in `ActiveIngredients`: ingredients and whether they need a prescription. Order by class.

**Reference answer**

```sql
SELECT TherapeuticClass, COUNT(*) AS Ingredients,
       CASE WHEN MAX(CAST(RequiresPrescription AS INT)) = 1 THEN 'Rx' ELSE 'OTC' END AS Supply
FROM pharma.ActiveIngredients
GROUP BY TherapeuticClass
ORDER BY TherapeuticClass;
```

**Result on the full data:** 10 rows; the first 5:

| TherapeuticClass | Ingredients | Supply |
|---|---|---|
| Acid Reducer | 3 | OTC |
| Analgesic | 3 | OTC |
| Antidepressant | 2 | Rx |
| Antidiabetic | 1 | Rx |
| Antihistamine | 2 | OTC |

### PHARMA-FULL-B05: Strengths per ingredient

*Formulations*

Join `ProductFormulations` to `ActiveIngredients`: per ingredient, the number of products and the strengths offered (`STRING_AGG` of `StrengthValue` and `StrengthUnit`, smallest first). Ingredients with more than one product.

**Reference answer**

```sql
SELECT ai.IngredientName, COUNT(*) AS Products,
       STRING_AGG(CONCAT(CAST(CAST(f.StrengthValue AS DECIMAL(10,1)) AS VARCHAR(20)), ' ', f.StrengthUnit), ', ')
           WITHIN GROUP (ORDER BY f.StrengthValue) AS Strengths
FROM pharma.ProductFormulations f
JOIN pharma.ActiveIngredients ai ON ai.IngredientID = f.IngredientID
GROUP BY ai.IngredientName
HAVING COUNT(*) > 1
ORDER BY Products DESC, ai.IngredientName;
```

**Result on the full data:** 25 rows; the first 5:

| IngredientName | Products | Strengths |
|---|---|---|
| Acetaminophen | 2 | 325.0 mg, 500.0 mg |
| Amlodipine | 2 | 2.5 mg, 5.0 mg |
| Atorvastatin | 2 | 10.0 mg, 20.0 mg |
| Calcium Carbonate | 2 | 500.0 mg, 750.0 mg |
| Cetirizine | 2 | 5.0 mg, 10.0 mg |

### PHARMA-FULL-B06: Shelf life

*Products*

Count the products per `ShelfLifeMonths` in `ProductDetails`, with their average `StandardCost` (two decimals).

**Reference answer**

```sql
SELECT d.ShelfLifeMonths, COUNT(*) AS Products, CAST(AVG(p.StandardCost) AS DECIMAL(10,2)) AS AvgCost
FROM pharma.ProductDetails d
JOIN pharma.Products p ON p.ProductID = d.ProductID
GROUP BY d.ShelfLifeMonths
ORDER BY d.ShelfLifeMonths;
```

**Result on the full data:** 2 rows:

| ShelfLifeMonths | Products | AvgCost |
|---|---|---|
| 24 | 26 | 4.83 |
| 36 | 24 | 4.54 |

### PHARMA-FULL-B07: Staff by job title

*Staff*

Count the employees per `JobTitle` and `EmploymentStatus`.

**Reference answer**

```sql
SELECT JobTitle, EmploymentStatus, COUNT(*) AS Employees
FROM pharma.Employees
GROUP BY JobTitle, EmploymentStatus
ORDER BY JobTitle, EmploymentStatus;
```

**Result on the full data:** 10 rows; the first 5:

| JobTitle | EmploymentStatus | Employees |
|---|---|---|
| Inventory Controller | Active | 30 |
| Inventory Controller | Terminated | 4 |
| QA Analyst | Active | 61 |
| QA Analyst | Terminated | 2 |
| QA Manager | Active | 29 |

### PHARMA-FULL-B08: QC tests by type

*Quality*

Per `TestType`: tests, passes, failures, the unit and the specification limits.

**Reference answer**

```sql
SELECT TestType, COUNT(*) AS Tests, SUM(CASE WHEN TestResult = 'Pass' THEN 1 ELSE 0 END) AS Passed,
       SUM(CASE WHEN TestResult = 'Fail' THEN 1 ELSE 0 END) AS Failed, MAX(Unit) AS Unit,
       MIN(LowerLimit) AS LowerLimit, MAX(UpperLimit) AS UpperLimit
FROM pharma.QualityTests
GROUP BY TestType
ORDER BY TestType;
```

**Result on the full data:** 4 rows:

| TestType | Tests | Passed | Failed | Unit | LowerLimit | UpperLimit |
|---|---|---|---|---|---|---|
| Assay | 237 | 237 | 0 | % | 95 | 105 |
| Content Uniformity | 220 | 216 | 4 | AV | 0 | 15 |
| Dissolution | 228 | 227 | 1 | % | 80 | 100 |
| Microbial Limits | 210 | 210 | 0 | cfu/g | 0 | 1000 |

### PHARMA-FULL-B09: The recall register

*Recalls*

List the recalls with the `BatchCode`, product name, `RecallDate`, `RecallClass`, `Reason` and `RecallStatus`, oldest first.

**Reference answer**

```sql
SELECT b.BatchCode, p.ProductName, r.RecallDate, r.RecallClass, r.Reason, r.RecallStatus
FROM pharma.Recalls r
JOIN pharma.Batches b ON b.BatchID = r.BatchID
JOIN pharma.Products p ON p.ProductID = b.ProductID
ORDER BY r.RecallDate;
```

**Result on the full data:** 4 rows:

| BatchCode | ProductName | RecallDate | RecallClass | Reason | RecallStatus |
|---|---|---|---|---|---|
| PHA-20240821-00154 | Ibuprofen 400mg tablet - 30 count | 2024-10-21 | III | Out-of-specification stability result | Ongoing |
| PHA-20240904-00163 | Vitamin D3 1000IU tablet - 30 count | 2024-11-04 | III | Foreign particulate complaint | Completed |
| PHA-20240517-00091 | Folic Acid 400mcg tablet - 30 count | 2024-12-02 | II | Label misprint on carton | Completed |
| PHA-20241004-00183 | Levothyroxine 25mcg tablet - 30 count | 2024-12-30 | II | Seal integrity defect | Ongoing |

### PHARMA-FULL-B10: Customers by type

*Customers*

Count the customers per `CustomerType` and the number of states they are in.

**Reference answer**

```sql
SELECT CustomerType, COUNT(*) AS Customers, COUNT(DISTINCT State) AS States
FROM pharma.Customers
GROUP BY CustomerType
ORDER BY CustomerType;
```

**Result on the full data:** 4 rows:

| CustomerType | Customers | States |
|---|---|---|
| Clinic | 20 | 19 |
| Hospital | 20 | 18 |
| Pharmacy | 20 | 18 |
| Wholesaler | 20 | 18 |

### PHARMA-FULL-B11: Orders per month and status

*Sales*

Count the sales orders per month of `OrderDate` and `OrderStatus`.

**Reference answer**

```sql
SELECT DATEFROMPARTS(YEAR(OrderDate), MONTH(OrderDate), 1) AS Month, OrderStatus, COUNT(*) AS Orders
FROM pharma.SalesOrders
GROUP BY DATEFROMPARTS(YEAR(OrderDate), MONTH(OrderDate), 1), OrderStatus
ORDER BY Month, OrderStatus;
```

**Result on the full data:** 9 rows; the first 5:

| Month | OrderStatus | Orders |
|---|---|---|
| 2025-01-01 | Cancelled | 4 |
| 2025-01-01 | Open | 15 |
| 2025-01-01 | Shipped | 62 |
| 2025-02-01 | Cancelled | 5 |
| 2025-02-01 | Open | 11 |

### PHARMA-FULL-B12: Temperature excursions per month

*Cold chain*

Per month of `ReadingAt` in 2024: readings, excursions, and the lowest and highest temperature.

**Reference answer**

```sql
SELECT DATEFROMPARTS(YEAR(ReadingAt), MONTH(ReadingAt), 1) AS Month, COUNT(*) AS Readings,
       SUM(CASE WHEN IsExcursion = 1 THEN 1 ELSE 0 END) AS Excursions,
       MIN(TemperatureC) AS MinTemp, MAX(TemperatureC) AS MaxTemp
FROM pharma.TemperatureLogs
GROUP BY DATEFROMPARTS(YEAR(ReadingAt), MONTH(ReadingAt), 1)
ORDER BY Month;
```

**Result on the full data:** 12 rows; the first 5:

| Month | Readings | Excursions | MinTemp | MaxTemp |
|---|---|---|---|---|
| 2024-01-01 | 250 | 1 | 15.6 | 25.8 |
| 2024-02-01 | 200 | 1 | 12.7 | 24.9 |
| 2024-03-01 | 200 | 2 | 12 | 26.7 |
| 2024-04-01 | 200 | 2 | 11.9 | 24.8 |
| 2024-05-01 | 250 | 4 | 16.5 | 27 |

### PHARMA-FULL-B13: Status transitions

*Workflow*

Count the rows of `BatchStatusHistory` per `FromStatus` → `ToStatus`, with NULL shown as `(new)`.

**Reference answer**

```sql
SELECT ISNULL(FromStatus, '(new)') AS FromStatus, ToStatus, COUNT(*) AS Changes
FROM pharma.BatchStatusHistory
GROUP BY FromStatus, ToStatus
ORDER BY Changes DESC;
```

**Result on the full data:** 3 rows:

| FromStatus | ToStatus | Changes |
|---|---|---|
| (new) | Pending | 240 |
| Pending | Open | 228 |
| Open | Closed | 204 |

### PHARMA-FULL-B14: Stock per warehouse

*Inventory*

From the `Inventory` snapshot: the ten warehouses holding the most packs, with the number of batches held.

**Reference answer**

```sql
SELECT w.WarehouseName, COUNT(*) AS Batches, SUM(i.QuantityOnHand) AS Packs
FROM pharma.Inventory i
JOIN pharma.Warehouses w ON w.WarehouseID = i.WarehouseID
GROUP BY w.WarehouseName
ORDER BY Packs DESC, w.WarehouseName
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY;
```

**Result on the full data:** 10 rows; the first 5:

| WarehouseName | Batches | Packs |
|---|---|---|
| Tampa Regional Medicine Depot | 8 | 2873 |
| Charlotte Regional Medicine Depot | 8 | 2726 |
| Nashville Regional Medicine Depot | 8 | 2628 |
| Detroit Pharma Distribution | 8 | 2482 |
| Chicago Pharma Distribution | 9 | 2422 |

### PHARMA-FULL-B15: Releases per month

*Releases*

Count the QA releases per month of `ReleaseDate`, with the earliest and latest expiry date released.

**Reference answer**

```sql
SELECT DATEFROMPARTS(YEAR(ReleaseDate), MONTH(ReleaseDate), 1) AS Month, COUNT(*) AS Releases,
       MIN(ExpiryDate) AS EarliestExpiry, MAX(ExpiryDate) AS LatestExpiry
FROM pharma.BatchReleases
GROUP BY DATEFROMPARTS(YEAR(ReleaseDate), MONTH(ReleaseDate), 1)
ORDER BY Month;
```

**Result on the full data:** 11 rows; the first 5:

| Month | Releases | EarliestExpiry | LatestExpiry |
|---|---|---|---|
| 2024-01-01 | 16 | 2026-01-02 | 2027-01-23 |
| 2024-02-01 | 19 | 2026-01-25 | 2027-02-21 |
| 2024-03-01 | 21 | 2026-02-24 | 2027-03-21 |
| 2024-04-01 | 19 | 2026-03-26 | 2027-04-23 |
| 2024-05-01 | 19 | 2026-04-24 | 2027-05-22 |

## Intermediate

### PHARMA-FULL-I01: Batch cost

*Data quality*

`BatchCost` must equal `PackCount` × the product's `StandardCost`. Return the batches checked and the number that differ.

**Reference answer**

```sql
SELECT COUNT(*) AS Batches, SUM(CASE WHEN b.BatchCost <> b.PackCount * p.StandardCost THEN 1 ELSE 0 END) AS Mismatches
FROM pharma.Batches b
JOIN pharma.Products p ON p.ProductID = b.ProductID;
```

**Result on the full data:** 1 row:

| Batches | Mismatches |
|---|---|
| 240 | 0 |

### PHARMA-FULL-I02: Order value by customer type

*Sales*

Per `CustomerType`: orders, lines, packs and value (`QuantityPacks * UnitPrice`) of Shipped orders.

**Reference answer**

```sql
SELECT c.CustomerType, COUNT(DISTINCT o.SalesOrderID) AS Orders, COUNT(*) AS Lines,
       SUM(l.QuantityPacks) AS Packs, SUM(l.QuantityPacks * l.UnitPrice) AS Value
FROM pharma.SalesOrderLines l
JOIN pharma.SalesOrders o ON o.SalesOrderID = l.SalesOrderID
JOIN pharma.Customers c ON c.CustomerID = o.CustomerID
WHERE o.OrderStatus = 'Shipped'
GROUP BY c.CustomerType
ORDER BY Value DESC;
```

**Result on the full data:** 4 rows:

| CustomerType | Orders | Lines | Packs | Value |
|---|---|---|---|---|
| Pharmacy | 61 | 120 | 5746 | 43222.21 |
| Wholesaler | 62 | 111 | 5479 | 42019.10 |
| Clinic | 63 | 123 | 5132 | 40774.03 |
| Hospital | 60 | 113 | 5137 | 37563.87 |

### PHARMA-FULL-I03: Batches not released

*Releases*

Use `NOT EXISTS` to count the batches without a QA release per `Status`, with their packs.

**Reference answer**

```sql
SELECT b.Status, COUNT(*) AS Batches, SUM(b.PackCount) AS Packs
FROM pharma.Batches b
WHERE NOT EXISTS (SELECT 1 FROM pharma.BatchReleases r WHERE r.BatchID = b.BatchID)
GROUP BY b.Status
ORDER BY b.Status;
```

**Result on the full data:** 2 rows:

| Status | Batches | Packs |
|---|---|---|
| Open | 24 | 17760 |
| Pending | 12 | 11520 |

**Teaching note:** Only Open and Pending batches appear: every Closed batch was released.

### PHARMA-FULL-I04: Failed tests

*Quality*

List the failed QC tests with `BatchCode`, product, `TestType`, `ResultValue`, the limits and how far outside the limits the result is (positive number).

**Reference answer**

```sql
SELECT b.BatchCode, p.ProductName, q.TestType, q.ResultValue, q.LowerLimit, q.UpperLimit,
       CASE WHEN q.ResultValue > q.UpperLimit THEN q.ResultValue - q.UpperLimit ELSE q.LowerLimit - q.ResultValue END AS OutBy
FROM pharma.QualityTests q
JOIN pharma.Batches b ON b.BatchID = q.BatchID
JOIN pharma.Products p ON p.ProductID = b.ProductID
WHERE q.TestResult = 'Fail'
ORDER BY OutBy DESC;
```

**Result on the full data:** 5 rows:

| BatchCode | ProductName | TestType | ResultValue | LowerLimit | UpperLimit | OutBy |
|---|---|---|---|---|---|---|
| PHA-20241124-00216 | Vitamin C 500mg tablet - 30 count | Content Uniformity | 18.45 | 0 | 15 | 3.45 |
| PHA-20241116-00211 | Famotidine 10mg tablet - 30 count | Content Uniformity | 17.92 | 0 | 15 | 2.92 |
| PHA-20241119-00213 | Vitamin D3 1000IU tablet - 30 count | Dissolution | 77.83 | 80 | 100 | 2.17 |
| PHA-20241201-00221 | Metformin 500mg tablet - 30 count | Content Uniformity | 17.04 | 0 | 15 | 2.04 |
| PHA-20241118-00212 | Famotidine 20mg tablet - 30 count | Content Uniformity | 16.78 | 0 | 15 | 1.78 |

### PHARMA-FULL-I05: Manufacture to release

*Releases*

For released batches, per run type: batches and the average, shortest and longest days from `ManufactureDate` to `ReleaseDate`.

**Reference answer**

```sql
SELECT CASE b.BatchType WHEN 'A' THEN 'Scheduled' WHEN 'B' THEN 'Contract' ELSE 'Small' END AS RunType,
       COUNT(*) AS Batches, CAST(AVG(1.0 * DATEDIFF(day, b.ManufactureDate, r.ReleaseDate)) AS DECIMAL(5,1)) AS AvgDays,
       MIN(DATEDIFF(day, b.ManufactureDate, r.ReleaseDate)) AS MinDays, MAX(DATEDIFF(day, b.ManufactureDate, r.ReleaseDate)) AS MaxDays
FROM pharma.BatchReleases r
JOIN pharma.Batches b ON b.BatchID = r.BatchID
GROUP BY b.BatchType
ORDER BY RunType;
```

**Result on the full data:** 2 rows:

| RunType | Batches | AvgDays | MinDays | MaxDays |
|---|---|---|---|---|
| Contract | 59 | 7.7 | 4 | 12 |
| Scheduled | 145 | 7.6 | 4 | 12 |

### PHARMA-FULL-I06: Stock by therapeutic class

*Inventory*

Per `TherapeuticClass`: packs on hand and their value at standard cost. Join `Inventory` → `Batches` → `ProductFormulations` → `ActiveIngredients`.

**Reference answer**

```sql
SELECT ai.TherapeuticClass, SUM(i.QuantityOnHand) AS Packs, SUM(i.QuantityOnHand * p.StandardCost) AS ValueAtCost
FROM pharma.Inventory i
JOIN pharma.Batches b ON b.BatchID = i.BatchID
JOIN pharma.Products p ON p.ProductID = b.ProductID
JOIN pharma.ProductFormulations f ON f.ProductID = b.ProductID
JOIN pharma.ActiveIngredients ai ON ai.IngredientID = f.IngredientID
GROUP BY ai.TherapeuticClass
ORDER BY ValueAtCost DESC;
```

**Result on the full data:** 10 rows; the first 5:

| TherapeuticClass | Packs | ValueAtCost |
|---|---|---|
| Acid Reducer | 9308 | 68822.10 |
| Supplement | 19904 | 61171.20 |
| Antidepressant | 9107 | 47810.10 |
| Statin | 7497 | 43435.50 |
| Analgesic | 11852 | 40678.80 |

### PHARMA-FULL-I07: Prescription and OTC sales by customer type

*Sales*

Pivot the value of Shipped order lines by `CustomerType` (rows) into `Rx` and `OTC` columns (from `RequiresPrescription`) with conditional aggregation, plus the Rx share in percent (one decimal).

**Reference answer**

```sql
SELECT c.CustomerType,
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
ORDER BY RxPct DESC;
```

**Result on the full data:** 4 rows:

| CustomerType | Rx | OTC | RxPct |
|---|---|---|---|
| Hospital | 22371.83 | 15192.04 | 59.6 |
| Clinic | 23065.70 | 17708.33 | 56.6 |
| Wholesaler | 19740.89 | 22278.21 | 47 |
| Pharmacy | 17870.64 | 25351.57 | 41.3 |

### PHARMA-FULL-I08: Warehouse fill

*Warehouses*

Per warehouse: packs on hand, `Capacity` and fill in percent (two decimals). The ten fullest.

**Reference answer**

```sql
SELECT w.WarehouseName, SUM(i.QuantityOnHand) AS Packs, w.Capacity,
       CAST(100.0 * SUM(i.QuantityOnHand) / w.Capacity AS DECIMAL(6,2)) AS FillPct
FROM pharma.Inventory i
JOIN pharma.Warehouses w ON w.WarehouseID = i.WarehouseID
GROUP BY w.WarehouseName, w.Capacity
ORDER BY FillPct DESC
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY;
```

**Result on the full data:** 10 rows; the first 5:

| WarehouseName | Packs | Capacity | FillPct |
|---|---|---|---|
| Charlotte Regional Medicine Depot | 2726 | 25000 | 10.90 |
| Wichita Pharma Distribution | 2185 | 21000 | 10.40 |
| Detroit Regional Medicine Depot | 1927 | 21000 | 9.18 |
| Madison Pharma Distribution | 1799 | 20000 | 8.99 |
| Madison Regional Medicine Depot | 1996 | 24000 | 8.32 |

### PHARMA-FULL-I09: Warehouses with repeated excursions

*Cold chain*

List the warehouses with two or more temperature excursions in 2024, with the excursions, the lowest and highest temperature recorded and the date of the last excursion.

**Reference answer**

```sql
SELECT w.WarehouseName, SUM(CASE WHEN t.IsExcursion = 1 THEN 1 ELSE 0 END) AS Excursions,
       MIN(t.TemperatureC) AS MinTemp, MAX(t.TemperatureC) AS MaxTemp,
       CAST(MAX(CASE WHEN t.IsExcursion = 1 THEN t.ReadingAt END) AS DATE) AS LastExcursion
FROM pharma.TemperatureLogs t
JOIN pharma.Warehouses w ON w.WarehouseID = t.WarehouseID
GROUP BY w.WarehouseName
HAVING SUM(CASE WHEN t.IsExcursion = 1 THEN 1 ELSE 0 END) >= 2
ORDER BY Excursions DESC, w.WarehouseName;
```

**Result on the full data:** 9 rows; the first 5:

| WarehouseName | Excursions | MinTemp | MaxTemp | LastExcursion |
|---|---|---|---|---|
| Austin Pharma Distribution | 3 | 11.6 | 26.1 | 2024-10-23 |
| Columbus Pharma Distribution | 3 | 11.9 | 27.5 | 2024-12-25 |
| Phoenix Regional Medicine Depot | 3 | 11.9 | 27.7 | 2024-10-16 |
| Atlanta Regional Medicine Depot | 2 | 13 | 27.6 | 2024-12-25 |
| Boston Pharma Distribution | 2 | 12.6 | 28.2 | 2024-09-25 |

### PHARMA-FULL-I10: Site directors and their teams

*Staff*

Join `Employees` to itself: per Site Director, the warehouse, the number of direct reports and how many of them are QA staff (`JobTitle` starting with `QA`). The ten largest teams.

**Reference answer**

```sql
SELECT CONCAT(m.FirstName, ' ', m.LastName) AS Director, w.WarehouseName, COUNT(e.EmployeeID) AS Reports,
       SUM(CASE WHEN e.JobTitle LIKE 'QA%' THEN 1 ELSE 0 END) AS QAStaff
FROM pharma.Employees m
JOIN pharma.Warehouses w ON w.WarehouseID = m.WarehouseID
LEFT JOIN pharma.Employees e ON e.ManagerEmployeeID = m.EmployeeID
WHERE m.ManagerEmployeeID IS NULL
GROUP BY m.EmployeeID, m.FirstName, m.LastName, w.WarehouseName
ORDER BY Reports DESC, Director
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY;
```

**Result on the full data:** 10 rows; the first 5:

| Director | WarehouseName | Reports | QAStaff |
|---|---|---|---|
| Alexander Singh | Columbus Pharma Distribution | 4 | 3 |
| Amelia Kim | Tampa Regional Medicine Depot | 4 | 2 |
| Amelia Reed | Atlanta Pharma Distribution | 4 | 3 |
| Avery Brooks | Wichita Regional Medicine Depot | 4 | 3 |
| Benjamin Singh | Sacramento Regional Medicine Depot | 4 | 3 |

### PHARMA-FULL-I11: Gross margin by product

*Sales*

For Shipped lines, per product: packs, revenue, cost at `StandardCost` and the gross margin in percent (one decimal). The ten products with the most revenue.

**Reference answer**

```sql
SELECT p.ProductName, SUM(l.QuantityPacks) AS Packs, SUM(l.QuantityPacks * l.UnitPrice) AS Revenue,
       SUM(l.QuantityPacks * p.StandardCost) AS Cost,
       CAST(100.0 * SUM(l.QuantityPacks * (l.UnitPrice - p.StandardCost)) / SUM(l.QuantityPacks * l.UnitPrice) AS DECIMAL(5,1)) AS MarginPct
FROM pharma.SalesOrderLines l
JOIN pharma.SalesOrders o ON o.SalesOrderID = l.SalesOrderID AND o.OrderStatus = 'Shipped'
JOIN pharma.Batches b ON b.BatchID = l.BatchID
JOIN pharma.Products p ON p.ProductID = b.ProductID
GROUP BY p.ProductName
ORDER BY Revenue DESC
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY;
```

**Result on the full data:** 10 rows; the first 5:

| ProductName | Packs | Revenue | Cost | MarginPct |
|---|---|---|---|---|
| Montelukast 5mg tablet - 30 count | 1177 | 11095.49 | 7062 | 36.4 |
| Omeprazole 20mg tablet - 30 count | 597 | 9127.54 | 5552.10 | 39.2 |
| Escitalopram 10mg tablet - 30 count | 770 | 7421.06 | 4851 | 34.6 |
| Pravastatin 40mg tablet - 30 count | 677 | 7207.42 | 4468.20 | 38 |
| Pantoprazole 40mg tablet - 30 count | 511 | 6870.29 | 4139.10 | 39.8 |

### PHARMA-FULL-I12: Supplier activity

*Suppliers*

The ten suppliers with the most batches: region, batches, packs, cost and released batches.

**Reference answer**

```sql
SELECT s.SupplierName, s.Region, COUNT(*) AS Batches, SUM(b.PackCount) AS Packs, SUM(b.BatchCost) AS Cost,
       SUM(CASE WHEN EXISTS (SELECT 1 FROM pharma.BatchReleases r WHERE r.BatchID = b.BatchID) THEN 1 ELSE 0 END) AS Released
FROM pharma.Batches b
JOIN pharma.Suppliers s ON s.SupplierID = b.SupplierID
GROUP BY s.SupplierName, s.Region
ORDER BY Batches DESC, Cost DESC
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY;
```

**Result on the full data:** 10 rows; the first 5:

| SupplierName | Region | Batches | Packs | Cost | Released |
|---|---|---|---|---|---|
| Granite Peak Health Distribution | South | 5 | 5520 | 41400 | 4 |
| Stonebridge Health Distribution | South | 5 | 5280 | 41184 | 4 |
| Maple Ridge Health Distribution | South | 5 | 6240 | 39312 | 4 |
| Meadow Glen Pharmaceuticals | South | 5 | 3360 | 31248 | 4 |
| Oak Harbor Health Distribution | South | 5 | 5040 | 30240 | 4 |

### PHARMA-FULL-I13: Cancelled orders

*Sales*

Per `CustomerType`: orders, cancelled orders, the cancellation rate in percent (one decimal) and the value of the cancelled lines.

**Reference answer**

```sql
WITH v AS (SELECT SalesOrderID, SUM(QuantityPacks * UnitPrice) AS Value FROM pharma.SalesOrderLines GROUP BY SalesOrderID)
SELECT c.CustomerType, COUNT(*) AS Orders, SUM(CASE WHEN o.OrderStatus = 'Cancelled' THEN 1 ELSE 0 END) AS Cancelled,
       CAST(100.0 * SUM(CASE WHEN o.OrderStatus = 'Cancelled' THEN 1 ELSE 0 END) / COUNT(*) AS DECIMAL(5,1)) AS CancelPct,
       SUM(CASE WHEN o.OrderStatus = 'Cancelled' THEN v.Value ELSE 0 END) AS CancelledValue
FROM pharma.SalesOrders o
JOIN pharma.Customers c ON c.CustomerID = o.CustomerID
JOIN v ON v.SalesOrderID = o.SalesOrderID
GROUP BY c.CustomerType
ORDER BY CancelPct DESC;
```

**Result on the full data:** 4 rows:

| CustomerType | Orders | Cancelled | CancelPct | CancelledValue |
|---|---|---|---|---|
| Wholesaler | 78 | 7 | 9 | 3627.21 |
| Hospital | 80 | 6 | 7.5 | 3979.78 |
| Clinic | 73 | 5 | 6.8 | 1567.97 |
| Pharmacy | 68 | 2 | 2.9 | 1907.10 |

### PHARMA-FULL-I14: Short-dated sales

*Expiry*

Customers dislike stock with little shelf life left. Per `CustomerType`: order lines, and the lines whose batch expires less than 12 months after the order date, with their share (one decimal).

**Reference answer**

```sql
SELECT c.CustomerType, COUNT(*) AS Lines,
       SUM(CASE WHEN r.ExpiryDate < DATEADD(month, 12, o.OrderDate) THEN 1 ELSE 0 END) AS ShortDated,
       CAST(100.0 * SUM(CASE WHEN r.ExpiryDate < DATEADD(month, 12, o.OrderDate) THEN 1 ELSE 0 END) / COUNT(*) AS DECIMAL(5,1)) AS ShortPct
FROM pharma.SalesOrderLines l
JOIN pharma.SalesOrders o ON o.SalesOrderID = l.SalesOrderID
JOIN pharma.Customers c ON c.CustomerID = o.CustomerID
JOIN pharma.BatchReleases r ON r.BatchID = l.BatchID
GROUP BY c.CustomerType
ORDER BY ShortPct DESC;
```

**Result on the full data:** 4 rows:

| CustomerType | Lines | ShortDated | ShortPct |
|---|---|---|---|
| Wholesaler | 141 | 14 | 9.9 |
| Pharmacy | 135 | 13 | 9.6 |
| Hospital | 147 | 13 | 8.8 |
| Clinic | 138 | 10 | 7.2 |

### PHARMA-FULL-I15: Cold and hot excursions by quarter

*Cold chain*

Per quarter of 2024 (`DATEPART(quarter, ...)`): readings, excursions below 15 °C, excursions above 25 °C, the average temperature and the average humidity (one decimal each).

**Reference answer**

```sql
SELECT DATEPART(quarter, ReadingAt) AS Quarter, COUNT(*) AS Readings,
       SUM(CASE WHEN TemperatureC < 15 THEN 1 ELSE 0 END) AS TooCold,
       SUM(CASE WHEN TemperatureC > 25 THEN 1 ELSE 0 END) AS TooHot,
       CAST(AVG(TemperatureC) AS DECIMAL(5,1)) AS AvgTemp, CAST(AVG(HumidityPercent) AS DECIMAL(5,1)) AS AvgHumidity
FROM pharma.TemperatureLogs
GROUP BY DATEPART(quarter, ReadingAt)
ORDER BY Quarter;
```

**Result on the full data:** 4 rows:

| Quarter | Readings | TooCold | TooHot | AvgTemp | AvgHumidity |
|---|---|---|---|---|---|
| 1 | 650 | 2 | 2 | 20.6 | 45.2 |
| 2 | 650 | 3 | 6 | 20.4 | 44.9 |
| 3 | 650 | 6 | 8 | 20.4 | 45.1 |
| 4 | 650 | 9 | 5 | 20.4 | 45.4 |

**Teaching note:** TooCold + TooHot equals the IsExcursion count: the flag follows the 15-25 C rule exactly.

## Advanced

### PHARMA-FULL-A01: Release audit

*Quality*

Audit every QA release: (1) the batch passed all four test types, with no failed test; (2) the release date is on or after the last test; (3) the signer is a QA Manager. Return the releases checked and the breaks of each rule.

**Reference answer**

```sql
WITH t AS (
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
JOIN pharma.Employees e ON e.EmployeeID = r.ReleasedByEmployeeID;
```

**Result on the full data:** 1 row:

| Releases | NotFullyTested | BeforeLastTest | NotQAManager |
|---|---|---|---|
| 204 | 0 | 0 | 0 |

### PHARMA-FULL-A02: Expiry date rule

*Expiry*

`ExpiryDate` is `ManufactureDate` + `ShelfLifeMonths`, with the day of the month capped at 28. Count the releases whose expiry differs from (a) the plain `DATEADD(month, ...)` and (b) the capped rule, built with `DATEFROMPARTS`.

**Reference answer**

```sql
WITH x AS (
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
FROM x;
```

**Result on the full data:** 1 row:

| Releases | DifferFromPlain | DifferFromRule |
|---|---|---|
| 204 | 17 | 0 |

**Teaching note:** The 17 batches made on the 29th to 31st of a month expire on the 28th: a common rule that avoids month-end dates that do not exist in every month.

### PHARMA-FULL-A03: Tests by analysts not employed at the time

*Data quality*

A QC result is only valid if the analyst was employed on the test date. Find the tests run before the analyst's `HireDate` or after their `TerminationDate`. Per analyst with such tests: name, hire and termination dates, tests before hire and tests after termination.

**Reference answer**

```sql
SELECT CONCAT(e.FirstName, ' ', e.LastName) AS Analyst, e.HireDate, e.TerminationDate,
       SUM(CASE WHEN CAST(q.TestedAt AS DATE) < e.HireDate THEN 1 ELSE 0 END) AS BeforeHire,
       SUM(CASE WHEN CAST(q.TestedAt AS DATE) > e.TerminationDate THEN 1 ELSE 0 END) AS AfterTermination
FROM pharma.QualityTests q
JOIN pharma.Employees e ON e.EmployeeID = q.AnalystEmployeeID
GROUP BY e.EmployeeID, e.FirstName, e.LastName, e.HireDate, e.TerminationDate
HAVING SUM(CASE WHEN CAST(q.TestedAt AS DATE) < e.HireDate OR CAST(q.TestedAt AS DATE) > e.TerminationDate THEN 1 ELSE 0 END) > 0
ORDER BY BeforeHire + AfterTermination DESC, Analyst;
```

**Result on the full data:** 8 rows; the first 5:

| Analyst | HireDate | TerminationDate | BeforeHire | AfterTermination |
|---|---|---|---|---|
| Sophia Brooks | 2024-10-19 | NULL | 13 | 0 |
| Leo Reed | 2013-10-05 | 2024-07-06 | 0 | 8 |
| Sofia Walker | 2024-06-11 | NULL | 6 | 0 |
| Chloe Rivera | 2024-10-29 | NULL | 5 | 0 |
| Elijah Walker | 2024-03-14 | NULL | 4 | 0 |

**Teaching note:** This is a real finding in the source data: 42 test results would have to be re-reviewed. A NULL TerminationDate makes the comparison unknown, so active staff are never counted as terminated.

### PHARMA-FULL-A04: Quarantined stock

*Recalls*

For each recall: the warehouses still holding the batch, the packs quarantined, their value at standard cost, and the order lines that picked the batch (must be 0).

**Reference answer**

```sql
SELECT b.BatchCode, r.RecallClass, r.RecallStatus, COUNT(i.InventoryID) AS Warehouses,
       ISNULL(SUM(i.QuantityOnHand), 0) AS PacksQuarantined, ISNULL(SUM(i.QuantityOnHand * p.StandardCost), 0) AS ValueAtCost,
       (SELECT COUNT(*) FROM pharma.SalesOrderLines l WHERE l.BatchID = r.BatchID) AS LinesPicked
FROM pharma.Recalls r
JOIN pharma.Batches b ON b.BatchID = r.BatchID
JOIN pharma.Products p ON p.ProductID = b.ProductID
LEFT JOIN pharma.Inventory i ON i.BatchID = r.BatchID
GROUP BY b.BatchCode, r.RecallClass, r.RecallStatus, r.BatchID
ORDER BY PacksQuarantined DESC;
```

**Result on the full data:** 4 rows:

| BatchCode | RecallClass | RecallStatus | Warehouses | PacksQuarantined | ValueAtCost | LinesPicked |
|---|---|---|---|---|---|---|
| PHA-20240821-00154 | III | Ongoing | 2 | 820 | 3198 | 0 |
| PHA-20240904-00163 | III | Completed | 2 | 778 | 2100.60 | 0 |
| PHA-20240517-00091 | II | Completed | 2 | 174 | 313.20 | 0 |
| PHA-20241004-00183 | II | Ongoing | 2 | 104 | 592.80 | 0 |

### PHARMA-FULL-A05: Allocated against counted stock

*Inventory*

Shipped and Open order lines draw on the counted stock of the batch at the order's warehouse. Per batch and warehouse with orders: on hand, allocated (Shipped + Open packs), remaining. Return the number of batch-warehouse pairs, those over-allocated (must be 0) and those fully used up, and the total remaining.

**Reference answer**

```sql
WITH a AS (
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
JOIN pharma.Inventory i ON i.BatchID = a.BatchID AND i.WarehouseID = a.WarehouseID;
```

**Result on the full data:** 1 row:

| Pairs | OverAllocated | UsedUp | Remaining |
|---|---|---|---|
| 301 | 0 | 18 | 42343 |

### PHARMA-FULL-A06: Stock by months to expiry

*Expiry*

As of the count date 2025-01-10, put the packs on hand into buckets by months left to expiry: `< 12`, `12-17`, `18-23`, `24+` (use `DATEDIFF(month, ...)`). Exclude recalled batches. Per bucket: batches, packs and value at cost, in bucket order.

**Reference answer**

```sql
WITH s AS (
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
ORDER BY k;
```

**Result on the full data:** 3 rows:

| MonthsToExpiry | Batches | Packs | ValueAtCost |
|---|---|---|---|
| 12-17 | 67 | 27470 | 134984.10 |
| 18-23 | 38 | 16128 | 82476 |
| 24+ | 95 | 41661 | 178008 |

### PHARMA-FULL-A07: Stock exposed to excursions

*Cold chain*

Quality must review stock held in a warehouse that had a temperature excursion in the fourth quarter of 2024. Per such warehouse: excursions in Q4, batches held, packs and value at cost. Aggregate the excursions and the stock separately.

**Reference answer**

```sql
WITH x AS (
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
ORDER BY ValueAtCost DESC;
```

**Result on the full data:** 11 rows; the first 5:

| WarehouseName | Excursions | Batches | Packs | ValueAtCost |
|---|---|---|---|---|
| Miami Pharma Distribution | 1 | 8 | 1777 | 15268.20 |
| Raleigh Regional Medicine Depot | 1 | 8 | 2372 | 13083.60 |
| Detroit Regional Medicine Depot | 1 | 8 | 1927 | 9311.40 |
| Columbus Pharma Distribution | 3 | 8 | 1440 | 8879.40 |
| Austin Pharma Distribution | 1 | 8 | 1221 | 8230.50 |

**Teaching note:** A half-open range (>= 1 October and < 1 January) keeps the readings of 31 December afternoon that a BETWEEN ... AND '2024-12-31' would drop.

### PHARMA-FULL-A08: Time in each status

*Workflow*

Pivot `BatchStatusHistory` to one row per batch. For Closed batches, per run type: the average hours Pending → Open and Open → Closed (one decimal).

**Reference answer**

```sql
WITH h AS (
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
ORDER BY RunType;
```

**Result on the full data:** 2 rows:

| RunType | Batches | HoursPending | HoursOpen |
|---|---|---|---|
| Contract | 59 | 18.3 | 19.2 |
| Scheduled | 145 | 18 | 19.2 |

### PHARMA-FULL-A09: Weekly shipped value with a running total

*Sales*

Number the weeks of Q1 2025 from Monday 30 December 2024 (week 1 = 30 Dec to 5 Jan): week = `FLOOR(DATEDIFF(day, '2024-12-30', OrderDate) / 7.0) + 1`. Per week: the first order day, Shipped order value and the running total for the quarter.

**Reference answer**

```sql
WITH w AS (
    SELECT CAST(FLOOR(DATEDIFF(day, '2024-12-30', o.OrderDate) / 7.0) + 1 AS INT) AS Week, o.OrderDate,
           l.QuantityPacks * l.UnitPrice AS Value
    FROM pharma.SalesOrders o
    JOIN pharma.SalesOrderLines l ON l.SalesOrderID = o.SalesOrderID
    WHERE o.OrderStatus = 'Shipped'
),
g AS (SELECT Week, MIN(OrderDate) AS FirstDay, SUM(Value) AS Value FROM w GROUP BY Week)
SELECT Week, FirstDay, Value, SUM(Value) OVER (ORDER BY Week ROWS UNBOUNDED PRECEDING) AS RunningValue
FROM g
ORDER BY Week;
```

**Result on the full data:** 13 rows; the first 5:

| Week | FirstDay | Value | RunningValue |
|---|---|---|---|
| 2 | 2025-01-11 | 1898.76 | 1898.76 |
| 3 | 2025-01-13 | 14360.49 | 16259.25 |
| 4 | 2025-01-20 | 10618.86 | 26878.11 |
| 5 | 2025-01-27 | 15915.10 | 42793.21 |
| 6 | 2025-02-03 | 11204.69 | 53997.90 |

**Teaching note:** DATEPART(week, ...) is not portable: SQL Server counts weeks from 1 January with a Sunday start, other engines use ISO weeks. Counting days from a fixed Monday gives the same answer everywhere.

### PHARMA-FULL-A10: Top two products per therapeutic class

*Sales*

Rank the products inside their `TherapeuticClass` by Shipped value with `DENSE_RANK` and return the top two of each class.

**Reference answer**

```sql
WITH v AS (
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
ORDER BY TherapeuticClass, Rnk;
```

**Result on the full data:** 20 rows; the first 5:

| TherapeuticClass | Rnk | ProductName | Value |
|---|---|---|---|
| Acid Reducer | 1 | Omeprazole 20mg tablet - 30 count | 9127.54 |
| Acid Reducer | 2 | Pantoprazole 40mg tablet - 30 count | 6870.29 |
| Analgesic | 1 | Acetaminophen 500mg tablet - 30 count | 4225.06 |
| Analgesic | 2 | Ibuprofen 200mg tablet - 30 count | 2509.53 |
| Antidepressant | 1 | Escitalopram 10mg tablet - 30 count | 7421.06 |

### PHARMA-FULL-A11: Days between orders

*Customers*

With `LAG`, the days between consecutive orders of the same customer (any status). Per `CustomerType`: customers with two or more orders, the average gap (one decimal) and the shortest gap.

**Reference answer**

```sql
WITH g AS (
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
ORDER BY AvgGap;
```

**Result on the full data:** 4 rows:

| CustomerType | Customers | AvgGap | ShortestGap |
|---|---|---|---|
| Wholesaler | 19 | 13.5 | 0 |
| Hospital | 18 | 15 | 0 |
| Clinic | 17 | 15.1 | 1 |
| Pharmacy | 19 | 16.7 | 0 |

### PHARMA-FULL-A12: Near misses

*Quality*

A passing result close to a limit is a warning sign. The margin is the distance to the limit as a percent of the specification width (`UpperLimit - LowerLimit`). Tests with `LowerLimit = 0` (Content Uniformity, Microbial Limits) are one-sided: lower is better, so only the upper limit counts; the others use the nearest limit. Return the ten passed tests with the smallest margin, with batch, test type, result and margin (two decimals).

**Reference answer**

```sql
WITH m AS (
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
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY;
```

**Result on the full data:** 10 rows; the first 5:

| BatchCode | TestType | ResultValue | LowerLimit | UpperLimit | MarginPct |
|---|---|---|---|---|---|
| PHA-20240502-00081 | Dissolution | 98.95 | 80 | 100 | 5.25 |
| PHA-20241122-00215 | Dissolution | 98.93 | 80 | 100 | 5.35 |
| PHA-20240302-00041 | Dissolution | 98.89 | 80 | 100 | 5.55 |
| PHA-20241017-00191 | Dissolution | 98.87 | 80 | 100 | 5.65 |
| PHA-20240810-00147 | Dissolution | 98.80 | 80 | 100 | 6 |

### PHARMA-FULL-A13: The reporting chain with a recursive CTE

*Staff*

Walk the management chain with a recursive CTE, starting from the Site Directors (level 1). Per level: employees and the job titles found there (`STRING_AGG` of distinct titles via a grouped subquery).

**Reference answer**

```sql
WITH chain AS (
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
ORDER BY Lvl;
```

**Result on the full data:** 2 rows:

| Lvl | Employees | Titles |
|---|---|---|
| 1 | 50 | Site Director |
| 2 | 155 | Inventory Controller, QA Analyst, QA Manager, Warehouse Associate |

### PHARMA-FULL-A14: Thinnest stock after Q1 orders

*Inventory*

Per warehouse and product that received orders: packs counted (non-recalled batches of the product at that warehouse), packs taken by Shipped and Open orders, packs left and the share left in percent (one decimal). Aggregate stock and orders separately at the warehouse-product level. Return the ten pairs with the smallest share left.

**Reference answer**

```sql
WITH st AS (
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
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY;
```

**Result on the full data:** 10 rows; the first 5:

| WarehouseName | ProductName | Counted | Taken | PacksLeft | LeftPct |
|---|---|---|---|---|---|
| Baltimore Regional Medicine Depot | Pantoprazole 40mg tablet - 30 count | 673 | 626 | 47 | 7 |
| Portland Regional Medicine Depot | Rosuvastatin 10mg tablet - 30 count | 416 | 355 | 61 | 14.7 |
| Pittsburgh Regional Medicine Depot | Pravastatin 20mg tablet - 30 count | 408 | 307 | 101 | 24.8 |
| Sacramento Pharma Distribution | Amlodipine 2.5mg tablet - 30 count | 583 | 389 | 194 | 33.3 |
| Boise Pharma Distribution | Calcium Carbonate 750mg tablet - 30 count | 427 | 266 | 161 | 37.7 |

### PHARMA-FULL-A15: First-expired-first-out (FEFO)

*Inventory*

Warehouses should pick the batch that expires first. For each order line, check whether the same warehouse held another non-recalled batch of the **same product** that expires earlier. Per order status: lines and lines that broke FEFO, with the share (one decimal).

**Reference answer**

```sql
WITH line AS (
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
ORDER BY ln.OrderStatus;
```

**Result on the full data:** 3 rows:

| OrderStatus | Lines | NotFEFO | NotFEFOPct |
|---|---|---|---|
| Cancelled | 32 | 19 | 59.4 |
| Open | 62 | 47 | 75.8 |
| Shipped | 467 | 353 | 75.6 |

**Teaching note:** A simplification: it ignores whether the earlier batch still had unallocated packs on the order date.

## Expert

### PHARMA-FULL-E01: A batch fact view

*Reporting layer*

Create the view `pharma.vw_BatchFacts` with **one row per batch**: `BatchID`, `BatchCode`, `Product`,
`Ingredient`, `TherapeuticClass`, `Rx` (1/0), `Supplier`, `RunType`, `Status`, `PackCount`, `BatchCost`, `Tests`,
`FailedTests`, `ReleaseDate`, `ExpiryDate`, `Recalled` (1/0), `PacksOnHand`, `Warehouses`, `PacksSold` (Shipped
lines), `Revenue` and `PacksAllocated` (Open lines). Aggregate each child table first. Then query it: per
`TherapeuticClass`, batches, packs made, packs on hand, packs sold, revenue and failed tests.

Acceptance checks: the view has 240 rows and its `SUM(PacksOnHand)` equals the `Inventory` total; the query returns
10 rows, and the first one is: TherapeuticClass = Acid Reducer, Batches = 28, PacksMade = 18960, PacksOnHand = 9308, PacksSold = 2538, Revenue = 30881.36, FailedTests = 2, ViewRows = 240, StockCheck = 0.

**Reference answer**

```sql
CREATE VIEW pharma.vw_BatchFacts AS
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
LEFT JOIN sl ON sl.BatchID = b.BatchID;
GO
SELECT TherapeuticClass, COUNT(*) AS Batches, SUM(PackCount) AS PacksMade, SUM(PacksOnHand) AS PacksOnHand,
       SUM(PacksSold) AS PacksSold, SUM(Revenue) AS Revenue, SUM(FailedTests) AS FailedTests,
       (SELECT COUNT(*) FROM pharma.vw_BatchFacts) AS ViewRows,
       (SELECT SUM(PacksOnHand) FROM pharma.vw_BatchFacts) - (SELECT SUM(QuantityOnHand) FROM pharma.Inventory) AS StockCheck
FROM pharma.vw_BatchFacts
GROUP BY TherapeuticClass
ORDER BY Revenue DESC;
```

**Result on the full data:** 10 rows; the first 5:

| TherapeuticClass | Batches | PacksMade | PacksOnHand | PacksSold | Revenue | FailedTests | ViewRows | StockCheck |
|---|---|---|---|---|---|---|---|---|
| Acid Reducer | 28 | 18960 | 9308 | 2538 | 30881.36 | 2 | 240 | 0 |
| Supplement | 56 | 46800 | 19904 | 4138 | 20993.65 | 2 | 240 | 0 |
| Antidepressant | 20 | 21120 | 9107 | 2337 | 19488.85 | 0 | 240 | 0 |
| Statin | 28 | 22800 | 7497 | 2020 | 19360.66 | 0 | 240 | 0 |
| Analgesic | 28 | 24480 | 11852 | 2816 | 15114.51 | 0 | 240 | 0 |

### PHARMA-FULL-E02: A warehouse scorecard

*Warehouses*

One row per warehouse (all 50): `Capacity`, `PacksOnHand`, `FillPct` (two decimals), `Excursions` (2024),
`MaxTempC`, `ActiveStaff`, `QAStaff` (active QA Analysts and QA Managers), `OrdersShipped`, `ShippedValue`,
`QuarantinedPacks` (stock of recalled batches) and a `Flag`: `Quarantine` when it holds recalled stock, else
`Cold chain` with 2 or more excursions, else `No QA` without active QA staff, else `OK`. Return the flagged
warehouses, in flag order, then by shipped value.

Acceptance checks: 19 rows; the first is WarehouseName = Portland Regional Medicine Depot, Capacity = 30000, PacksOnHand = 1452, FillPct = 4.84, Excursions = 1, MaxTempC = 23.4, ActiveStaff = 4, QAStaff = 0, OrdersShipped = 8, ShippedValue = 7162.55, QuarantinedPacks = 52, Flag = Quarantine.

**Reference answer**

```sql
WITH inv AS (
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
ORDER BY k, ShippedValue DESC;
```

**Result on the full data:** 19 rows; the first 5:

| WarehouseName | Capacity | PacksOnHand | FillPct | Excursions | MaxTempC | ActiveStaff | QAStaff | OrdersShipped | ShippedValue | QuarantinedPacks | Flag |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Portland Regional Medicine Depot | 30000 | 1452 | 4.84 | 1 | 23.4 | 4 | 0 | 8 | 7162.55 | 52 | Quarantine |
| Austin Regional Medicine Depot | 46000 | 2010 | 4.37 | 1 | 25.8 | 4 | 2 | 3 | 5887.30 | 52 | Quarantine |
| Boston Pharma Distribution | 59000 | 1689 | 2.86 | 2 | 28.2 | 4 | 1 | 6 | 2964.07 | 410 | Quarantine |
| Madison Regional Medicine Depot | 24000 | 1996 | 8.32 | 1 | 25.3 | 4 | 1 | 8 | 2408.79 | 87 | Quarantine |
| Nashville Pharma Distribution | 47000 | 1005 | 2.14 | 0 | 24.2 | 3 | 1 | 5 | 1645.20 | 389 | Quarantine |

### PHARMA-FULL-E03: Supplier quality ranking

*Suppliers*

Rank the suppliers by quality. Per supplier: `Batches`, `TestedBatches`, `FirstPassYield` (percent of
tested batches with no failed test, one decimal), `FailedTests`, `AvgDaysToRelease` (one decimal), `Recalls` and
`NearMisses` (passed tests within 10% of the specification width from a limit, upper limit only for one-sided
tests). Score = `FirstPassYield` − 20 ×
`Recalls` − 2 × `NearMisses`. Return the ten **worst** suppliers, worst first.

Acceptance checks: 10 rows; the first is SupplierName = Maple Ridge Pharmaceuticals, Batches = 5, TestedBatches = 5, FirstPassYield = 80, FailedTests = 1, AvgDaysToRelease = 8.5, Recalls = 1, NearMisses = 1, Score = 58.

**Reference answer**

```sql
WITH bt AS (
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
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY;
```

**Result on the full data:** 10 rows; the first 5:

| SupplierName | Batches | TestedBatches | FirstPassYield | FailedTests | AvgDaysToRelease | Recalls | NearMisses | Score |
|---|---|---|---|---|---|---|---|---|
| Maple Ridge Pharmaceuticals | 5 | 5 | 80 | 1 | 8.5 | 1 | 1 | 58 |
| Pine Valley Health Distribution | 4 | 4 | 100 | 0 | 9.3 | 1 | 2 | 76 |
| Clearwater Pharmaceuticals | 5 | 5 | 80 | 1 | 8.5 | 0 | 0 | 80 |
| Pine Valley Pharmaceuticals | 5 | 5 | 80 | 1 | 8.5 | 0 | 0 | 80 |
| Redwood Pharmaceuticals | 5 | 5 | 80 | 1 | 8.3 | 0 | 0 | 80 |

### PHARMA-FULL-E04: Available to promise

*Inventory*

Sales wants to know what can still be promised. Per product: `OnHand` (released, non-recalled stock in the
snapshot), `Quarantined` (recalled stock), `Shipped` and `OpenAllocated` (order packs from the non-recalled stock),
`Available` = `OnHand` − `Shipped` − `OpenAllocated`, the Q1 2025 shipping rate per month (shipped / 3, one decimal)
and `MonthsOfSupply` = `Available` / rate (one decimal, NULL when nothing shipped). Return the ten products with the
least supply (NULLs last).

Acceptance checks: 10 rows; the first is ProductCode = PH-00032, ProductName = Rosuvastatin 10mg tablet - 30 count, OnHand = 829, Quarantined = 0, Shipped = 478, OpenAllocated = 123, Available = 228, ShippedPerMonth = 159.3, MonthsOfSupply = 1.4.

**Reference answer**

```sql
WITH st AS (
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
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY;
```

**Result on the full data:** 10 rows; the first 5:

| ProductCode | ProductName | OnHand | Quarantined | Shipped | OpenAllocated | Available | ShippedPerMonth | MonthsOfSupply |
|---|---|---|---|---|---|---|---|---|
| PH-00032 | Rosuvastatin 10mg tablet - 30 count | 829 | 0 | 478 | 123 | 228 | 159.3 | 1.4 |
| PH-00049 | Pravastatin 20mg tablet - 30 count | 813 | 0 | 346 | 199 | 268 | 115.3 | 2.3 |
| PH-00006 | Cetirizine 10mg tablet - 30 count | 913 | 0 | 498 | 3 | 412 | 166 | 2.5 |
| PH-00048 | Pantoprazole 40mg tablet - 30 count | 1344 | 0 | 511 | 373 | 460 | 170.3 | 2.7 |
| PH-00009 | Omeprazole 10mg tablet - 30 count | 1197 | 0 | 606 | 5 | 586 | 202 | 2.9 |

### PHARMA-FULL-E05: A customer 360 view

*Customers*

Create the view `pharma.vw_Customer360` with **one row per customer** (all 80): `CustomerName`,
`CustomerType`, `State`, `Orders`, `ShippedOrders`, `ShippedValue`, `OpenValue`, `CancelledOrders`, `RxShare` (percent
of shipped value that is prescription, one decimal), `Products` (distinct products ordered), `ShortDatedLines` (lines
with less than 12 months to expiry at order date), `FirstOrder` and `LastOrder`. Then query it: per `CustomerType`,
customers, customers without an order, shipped value, open value and the average Rx share.

Acceptance checks: the view has 80 rows; the query returns 4 rows, and the first one is: CustomerType = Pharmacy, Customers = 20, NoOrders = 0, ShippedValue = 43222.21, OpenValue = 4087.74, AvgRxShare = 39.9, ViewRows = 80.

**Reference answer**

```sql
CREATE VIEW pharma.vw_Customer360 AS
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
LEFT JOIN agg a ON a.CustomerID = c.CustomerID;
GO
SELECT CustomerType, COUNT(*) AS Customers, SUM(CASE WHEN Orders = 0 THEN 1 ELSE 0 END) AS NoOrders,
       SUM(ShippedValue) AS ShippedValue, SUM(OpenValue) AS OpenValue, CAST(AVG(RxShare) AS DECIMAL(5,1)) AS AvgRxShare,
       (SELECT COUNT(*) FROM pharma.vw_Customer360) AS ViewRows
FROM pharma.vw_Customer360
GROUP BY CustomerType
ORDER BY ShippedValue DESC;
```

**Result on the full data:** 4 rows:

| CustomerType | Customers | NoOrders | ShippedValue | OpenValue | AvgRxShare | ViewRows |
|---|---|---|---|---|---|---|
| Pharmacy | 20 | 0 | 43222.21 | 4087.74 | 39.9 | 80 |
| Wholesaler | 20 | 1 | 42019.10 | 6497.18 | 52 | 80 |
| Clinic | 20 | 1 | 40774.03 | 3018.19 | 54.6 | 80 |
| Hospital | 20 | 0 | 37563.87 | 7507.97 | 57.5 | 80 |
